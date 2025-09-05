# StickerBot 🎨

A Discord bot for creating custom stickers with automatic background removal and resizing.

## Features ✨

- **Create stickers from files or Discord URLs** - Upload images from your computer OR paste Discord image links
- **Automatic background removal** - AI-powered background removal for clean stickers
- **Auto-resizing** - Images automatically optimized to Discord sticker size (320x320 max)
- **Works everywhere** - Use your stickers in any server, DM, or group chat where the bot is present
- **Completely FREE** - No costs, limits, or premium features
- **Simple commands** - Just 3 easy commands to manage your sticker collection

## Commands 🎯

### `/upload_sticker`
Create a new sticker from a file upload or Discord URL.
- **Parameters:**
  - `name` - Name for your sticker (letters/numbers only)
  - `image` - Upload an image file (optional if using URL)
  - `url` - Discord image URL (optional if uploading file)

**Examples:**
- `/upload_sticker name:my_cat image:[upload file]`
- `/upload_sticker name:reaction url:https://media.discordapp.net/...`

### `/mysticker`
Use a sticker from your collection or view all available stickers.
- **Parameters:**
  - `name` - Name of sticker to use (optional - leave empty to see all)

**Examples:**
- `/mysticker` - View all your stickers
- `/mysticker name:my_cat` - Post the "my_cat" sticker

### `/delete_sticker`
Remove a sticker from your collection.
- **Parameters:**
  - `name` - Name of sticker to delete

## Setup 🚀

### 1. Create Discord Application
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to "Bot" section and create a bot
4. Copy the bot token

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
1. Copy `.env.example` to `.env`
2. Add your bot token to the `.env` file:
```
DISCORD_TOKEN=your_bot_token_here
```

### 4. Invite Bot to Server
1. Go to OAuth2 > URL Generator in Discord Developer Portal
2. Select:
   - **Scopes:** `bot`, `applications.commands`
   - **Bot Permissions:** `Send Messages`, `Use Slash Commands`, `Attach Files`
3. Use the generated URL to invite the bot

### 5. Run Bot
```bash
python app.py
```

## Supported Image Sources 📷

### File Uploads
- PNG, JPG, JPEG, GIF
- Maximum 8MB file size
- Any image format supported by Discord

### Discord URLs
- `https://cdn.discordapp.com/`
- `https://media.discordapp.net/`
- `https://images-ext-1.discordapp.net/`
- `https://images-ext-2.discordapp.net/`

## Image Processing 🖼️

All uploaded images are automatically:
- **Background removed** using AI (rembg library)
- **Resized** to optimal Discord sticker dimensions (max 320x320)
- **Optimized** for quality and file size
- **Converted** to PNG with transparency support

## Data Storage 💾

User sticker collections are stored locally in `user_stickers.json`. This file contains:
- User IDs
- Sticker names and URLs
- No personal information is stored

## Privacy & Security 🔒

- Only sticker names and Discord image URLs are stored
- No personal information collected
- Images are processed locally and uploaded to Discord
- Bot works in DMs for private sticker creation

## Troubleshooting 🔧

### Bot not responding to commands
- Make sure bot has proper permissions in the server
- Check that slash commands are synced (restart bot if needed)
- Verify bot token is correct in `.env` file

### Image processing errors
- Try smaller image files (under 8MB)
- Use supported image formats (PNG, JPG, GIF)
- Check Discord URL format for URL uploads

### Permission errors
- Bot needs `Send Messages`, `Use Slash Commands`, and `Attach Files` permissions
- For DM usage, users need to have DMs enabled

## Contributing 🤝

This bot is designed to be simple and focused. Feature requests and bug reports are welcome!

## License 📄

This project is open source. Feel free to use and modify as needed.