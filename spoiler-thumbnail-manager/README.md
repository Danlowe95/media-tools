# Spoiler Thumbnail Manager

A simple web app to protect yourself from TV show spoilers by replacing video thumbnails with a spoiler-safe image.

## Features

- **Easy to use** - Just drag and drop a folder or browse to select
- **Preview mode** - See what will happen before making changes (dry run)
- **Custom images** - Use your own spoiler thumbnail or the default "Hidden for spoilers" image
- **Undo** - Easily remove thumbnails you just added
- **Progress tracking** - See real-time progress as files are processed
- **Cross-platform** - Works on Windows, Mac, and Linux

## How to Use

### Starting the App

**Option 1: Double-click to start (Mac)**
- Double-click `start.command`

**Option 2: Command line**
- Run `python3 start.py`

The app will automatically:
1. Install Flask if needed
2. Start the web server
3. Open your browser to http://localhost:5000

### Using the App

1. **Select a directory** - Click the drop zone and browse to your TV show folder
2. **Preview mode** - Keep "Preview mode" checked to see what will happen without making changes
3. **Apply thumbnails** - Click "Apply Spoiler Thumbnails" to add hidden.png next to each video
4. **Custom image** (optional) - Click "Use Custom Image" to use your own thumbnail
5. **Undo** - Click "Undo Last Operation" to remove thumbnails you just added

### How It Works

The app finds all video files (mp4, mkv, avi, etc.) in your selected folder and its subfolders. For each video, it creates a copy of the spoiler thumbnail with the same name as the video file. Your media server will then use these images as thumbnails instead of frame captures from the videos.

Example:
- `Episode01.mp4` → creates `Episode01.png`
- `Episode02.mkv` → creates `Episode02.png`

## Requirements

- Python 3.6 or higher
- Flask (automatically installed when you run the app)