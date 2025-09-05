# StickerBot - Discord Sticker Creation Bot
import discord
from discord import app_commands
from discord.ext import commands
import json
import os
import asyncio
from dotenv import load_dotenv
import io
from PIL import Image, ImageOps
from rembg import remove
import requests

#===================================
# CONFIGURATION
#===================================
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# Bot setup with intents
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Data file for user sticker collections
DATA_FILE = "user_stickers.json"

#===================================
# DATA MANAGEMENT
#===================================

def load_data():
    """Load user data from JSON file"""
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print(f"Warning: {DATA_FILE} is corrupted. Starting fresh.")
        return {}

def save_data():
    """Save user data to JSON file"""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(user_data, f, indent=2)
    except Exception as e:
        print(f"Error saving data: {e}")

def initialize_user(user_id):
    """Initialize user data if not exists"""
    if user_id not in user_data:
        user_data[user_id] = {
            "stickers": {}
        }

# Load user data on startup
user_data = load_data()

#===================================
# IMAGE PROCESSING FUNCTIONS
#===================================

def process_sticker_image(image_bytes, resize=True, max_size=320):
    """Process uploaded image: resize and optimize for Discord stickers"""
    try:
        # Open the image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGBA if not already (for transparency support)
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        
        if resize:
            # Resize while maintaining aspect ratio
            # Discord stickers are typically 320x320 max
            image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        # Save to bytes
        output = io.BytesIO()
        image.save(output, format='PNG', optimize=True)
        output.seek(0)
        
        return output.getvalue()
        
    except Exception as e:
        print(f"Error processing image: {e}")
        return None

def remove_background_from_image(image_bytes):
    """Remove background from image using rembg"""
    try:
        # Remove background
        output_bytes = remove(image_bytes)
        
        # Process the result to ensure it's optimized
        processed = process_sticker_image(output_bytes, resize=True)
        
        return processed
        
    except Exception as e:
        print(f"Error removing background: {e}")
        return None

#===================================
# BOT EVENTS
#===================================

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'StickerBot is ready to create stickers! 🎨')
    
    try:
        synced = await bot.tree.sync()
        print(f'Synced {len(synced)} command(s)')
    except Exception as e:
        print(f'Failed to sync commands: {e}')

#===================================
# STICKER COMMANDS
#===================================

@bot.tree.command(name="upload_sticker", description="Create a sticker from file or Discord URL (FREE!)")
@app_commands.describe(
    name="Name for your sticker (letters/numbers only, no spaces)",
    image="Upload image file (optional if using url)",
    url="Discord image URL (optional if uploading file)"
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def upload_sticker(interaction: discord.Interaction, name: str, image: discord.Attachment = None, url: str = None):
    """Create stickers from file upload or Discord URL with automatic background removal"""
    user_id = str(interaction.user.id)
    initialize_user(user_id)
    
    # Validate that either image or url is provided
    if not image and not url:
        await interaction.response.send_message(
            "❌ Please either upload an image file OR provide a Discord image URL!",
            ephemeral=True
        )
        return
    
    if image and url:
        await interaction.response.send_message(
            "❌ Please use either file upload OR URL, not both!",
            ephemeral=True
        )
        return
    
    # Validate sticker name
    if not name.replace("_", "").replace("-", "").isalnum():
        await interaction.response.send_message(
            "❌ Sticker name can only contain letters, numbers, hyphens, and underscores!",
            ephemeral=True
        )
        return
    
    if len(name) > 30:
        await interaction.response.send_message(
            "❌ Sticker name must be 30 characters or less!",
            ephemeral=True
        )
        return
    
    # Validate input based on type
    if image:
        # Validate uploaded file
        if not image.content_type or not image.content_type.startswith('image/'):
            await interaction.response.send_message(
                "❌ Please upload a valid image file (PNG, JPG, or GIF)!",
                ephemeral=True
            )
            return
        
        if image.size > 8 * 1024 * 1024:  # 8MB limit
            await interaction.response.send_message(
                "❌ Image must be smaller than 8MB!",
                ephemeral=True
            )
            return
    
    elif url:
        # Validate Discord URL (support all Discord media domains)
        discord_domains = [
            'https://cdn.discordapp.com/',
            'https://media.discordapp.net/',
            'https://images-ext-1.discordapp.net/',
            'https://images-ext-2.discordapp.net/'
        ]
        
        if not any(url.startswith(domain) for domain in discord_domains):
            await interaction.response.send_message(
                "❌ Please provide a valid Discord image URL (cdn.discordapp.com, media.discordapp.net, etc.)!",
                ephemeral=True
            )
            return
    
    # Check if user already has a sticker with this name
    if name.lower() in [k.lower() for k in user_data[user_id]["stickers"].keys()]:
        await interaction.response.send_message(
            f"❌ You already have a sticker named '{name}'! Choose a different name.",
            ephemeral=True
        )
        return
    
    await interaction.response.defer()
    
    try:
        # Get image bytes from either file or URL
        if image:
            image_bytes = await image.read()
        else:  # url
            try:
                response = requests.get(url)
                response.raise_for_status()
                image_bytes = response.content
            except Exception as e:
                await interaction.followup.send(
                    "❌ Failed to download image from URL. Please check the link!",
                    ephemeral=True
                )
                return
        
        # Process the image (remove background, resize and optimize)
        processed_image = remove_background_from_image(image_bytes)
        
        if not processed_image:
            await interaction.followup.send(
                "❌ Failed to process your image. Please try a different image or URL!",
                ephemeral=True
            )
            return
        
        # Create file object from processed image
        processed_file = discord.File(
            io.BytesIO(processed_image), 
            filename=f"{name}_sticker.png"
        )
        
        # Upload the processed sticker and get URL
        sticker_message = await interaction.followup.send(
            f"🎨 **{name}** sticker created!", 
            file=processed_file
        )
        
        if not sticker_message.attachments:
            await interaction.followup.send(
                "❌ Failed to upload sticker. Please try again!",
                ephemeral=True
            )
            return
        
        sticker_url = sticker_message.attachments[0].url
        
        # Add sticker to user's collection
        user_data[user_id]["stickers"][name] = sticker_url
        save_data()
        
        # Success message
        source_text = "file upload" if image else "Discord URL"
        embed = discord.Embed(
            title="🎨 Sticker Created!",
            description=f"Successfully created **{name}** from {source_text}!",
            color=discord.Color.green()
        )
        embed.add_field(
            name="🆓 Cost",
            value="Free!",
            inline=True
        )
        embed.add_field(
            name="✨ Processing",
            value="Auto-resized & background removed!",
            inline=True
        )
        embed.add_field(
            name="🎯 Usage",
            value=f"Use `/mysticker {name}` anywhere!",
            inline=True
        )
        embed.set_thumbnail(url=sticker_url)
        embed.set_footer(text="Your sticker works in any Discord server where StickerBot is present!")
        
        await interaction.followup.send(embed=embed, ephemeral=True)
        
    except Exception as e:
        print(f"Error uploading sticker: {e}")
        await interaction.followup.send(
            "❌ An error occurred while creating your sticker. Please try again!",
            ephemeral=True
        )

@bot.tree.command(name="mysticker", description="Use a sticker from your collection")
@app_commands.describe(
    name="Name of the sticker to use (leave empty to see all stickers)"
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def mysticker(interaction: discord.Interaction, name: str = None):
    """Use stickers from your collection"""
    user_id = str(interaction.user.id)
    initialize_user(user_id)
    
    sticker_collection = user_data[user_id]["stickers"]
    
    # If no name provided, show available stickers
    if not name:
        if not sticker_collection:
            await interaction.response.send_message(
                "❌ You don't have any stickers yet! Use `/upload_sticker` to create some.",
                ephemeral=True
            )
            return
        
        sticker_list = "\n".join([f"• {sticker_name}" for sticker_name in sticker_collection.keys()])
        
        embed = discord.Embed(
            title="🎨 Your Stickers",
            description=f"**Available stickers:**\n{sticker_list}",
            color=discord.Color.purple()
        )
        embed.set_footer(text="Use /mysticker <name> to post a sticker!")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return
    
    # Try to get the specific sticker
    sticker_url = sticker_collection.get(name)
    
    if not sticker_url:
        # Try case-insensitive search
        for sticker_name, url in sticker_collection.items():
            if sticker_name.lower() == name.lower():
                sticker_url = url
                break
    
    if not sticker_url:
        available_stickers = ", ".join(sticker_collection.keys())
        await interaction.response.send_message(
            f"❌ Sticker '{name}' not found! Available: {available_stickers}",
            ephemeral=True
        )
        return
    
    # Post the sticker
    try:
        await interaction.response.send_message(
            f"🎨 {interaction.user.mention} used a sticker:\n-# {sticker_url}"
        )
    except Exception as e:
        print(f"Error posting sticker: {e}")
        await interaction.response.send_message(
            "❌ Failed to post sticker. Please try again!",
            ephemeral=True
        )

@bot.tree.command(name="delete_sticker", description="Delete a sticker from your collection")
@app_commands.describe(
    name="Name of the sticker to delete"
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def delete_sticker(interaction: discord.Interaction, name: str):
    """Delete a sticker from user's collection"""
    user_id = str(interaction.user.id)
    initialize_user(user_id)
    
    sticker_collection = user_data[user_id]["stickers"]
    
    if name not in sticker_collection:
        # Try case-insensitive search
        found_name = None
        for sticker_name in sticker_collection.keys():
            if sticker_name.lower() == name.lower():
                found_name = sticker_name
                break
        
        if not found_name:
            available_stickers = ", ".join(sticker_collection.keys()) if sticker_collection else "None"
            await interaction.response.send_message(
                f"❌ Sticker '{name}' not found! Available: {available_stickers}",
                ephemeral=True
            )
            return
        name = found_name
    
    # Delete the sticker
    del user_data[user_id]["stickers"][name]
    save_data()
    
    embed = discord.Embed(
        title="🗑️ Sticker Deleted",
        description=f"Successfully deleted **{name}** from your collection!",
        color=discord.Color.red()
    )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

#===================================
# ERROR HANDLING
#===================================

@bot.event
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"⏰ Command on cooldown. Try again in {error.retry_after:.2f} seconds.",
            ephemeral=True
        )
    else:
        print(f"Command error: {error}")
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "❌ An error occurred. Please try again!",
                ephemeral=True
            )

#===================================
# RUN BOT
#===================================

if __name__ == "__main__":
    if not TOKEN:
        print("Error: DISCORD_TOKEN not found in environment variables!")
        print("Please create a .env file with your bot token.")
    else:
        bot.run(TOKEN)