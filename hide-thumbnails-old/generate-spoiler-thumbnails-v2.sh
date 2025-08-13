#!/bin/bash

# Usage: ./generate_thumbnails.sh /path/to/image.jpg

# Check for argument
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 /path/to/image.jpg"
    exit 1
fi

SOURCE_IMAGE="$1"

# Check if source image exists
if [ ! -f "$SOURCE_IMAGE" ]; then
    echo "Error: Image file '$SOURCE_IMAGE' does not exist."
    exit 1
fi

# Get image extension
EXT="${SOURCE_IMAGE##*.}"

# Array of common video file extensions
VIDEO_EXTENSIONS=("mp4" "mkv" "avi" "mov" "wmv" "flv" "webm" "mpeg" "mpg" "m4v")

# Loop through each extension and find matching files
for extension in "${VIDEO_EXTENSIONS[@]}"; do
    find . -type f -iname "*.${extension}" | while read -r mediafile; do
        DIR="$(dirname "$mediafile")"
        BASENAME="$(basename "$mediafile" .${extension})"
        DEST_IMAGE="$DIR/$BASENAME.$EXT"
        cp "$SOURCE_IMAGE" "$DEST_IMAGE"
        echo "Created: $DEST_IMAGE"
    done
done
