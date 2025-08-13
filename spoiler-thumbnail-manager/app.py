from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import shutil
import json
from pathlib import Path
import mimetypes
from directory_picker import DirectoryPicker

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.mpeg', '.mpg', '.m4v'}
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}

# Store applied thumbnails for undo functionality
applied_thumbnails = []

# Default hidden image path
DEFAULT_HIDDEN_IMAGE = os.path.join(os.path.dirname(__file__), 'assets', 'hidden.png')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/browse_directory', methods=['POST'])
def browse_directory():
    print("=== BROWSE DIRECTORY REQUEST ===")
    picker = DirectoryPicker()
    print("Created DirectoryPicker, about to call pick_directory()")
    directory = picker.pick_directory()
    print(f"DirectoryPicker returned: {directory}")
    
    if not directory:
        return jsonify({'error': 'No directory selected'}), 400
    
    if not os.path.exists(directory):
        return jsonify({'error': 'Directory does not exist'}), 400
    
    video_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if Path(file).suffix.lower() in VIDEO_EXTENSIONS:
                full_path = os.path.join(root, file)
                relative_path = os.path.relpath(full_path, directory)
                video_files.append({
                    'path': full_path,
                    'relative': relative_path,
                    'name': file
                })
    
    return jsonify({
        'directory': directory,
        'video_count': len(video_files),
        'videos': video_files[:100]  # Limit preview to first 100
    })


@app.route('/apply_thumbnails', methods=['POST'])
def apply_thumbnails():
    print("=== APPLY THUMBNAILS REQUEST ===")
    print(f"Request method: {request.method}")
    print(f"Request content type: {request.content_type}")
    print(f"Request data: {request.data}")
    
    data = request.json
    print(f"Parsed JSON data: {data}")
    
    directory = data.get('directory', '') if data else ''
    custom_image = data.get('custom_image', None) if data else None
    dry_run = data.get('dry_run', False) if data else False
    
    print(f"Directory: {directory}")
    print(f"Custom image: {custom_image}")
    print(f"Dry run: {dry_run}")
    
    if not directory:
        print("ERROR: No directory provided")
        return jsonify({'error': 'No directory provided'}), 400
    
    if not os.path.exists(directory):
        print(f"ERROR: Directory does not exist: {directory}")
        return jsonify({'error': 'Directory does not exist'}), 400
    
    # Determine which image to use
    source_image = custom_image if custom_image else DEFAULT_HIDDEN_IMAGE
    print(f"Source image: {source_image}")
    
    if not os.path.exists(source_image):
        print(f"ERROR: Source image does not exist: {source_image}")
        return jsonify({'error': f'Source image does not exist: {source_image}'}), 400
    
    # Get image extension
    image_ext = Path(source_image).suffix
    
    processed = []
    errors = []
    
    # Clear previous applied thumbnails if not dry run
    if not dry_run:
        applied_thumbnails.clear()
    
    video_count = 0
    for root, dirs, files in os.walk(directory):
        for file in files:
            if Path(file).suffix.lower() in VIDEO_EXTENSIONS:
                video_count += 1
                video_path = os.path.join(root, file)
                video_name = Path(file).stem
                thumbnail_path = os.path.join(root, f"{video_name}{image_ext}")
                
                print(f"Processing video #{video_count}: {file}")
                print(f"  Video path: {video_path}")
                print(f"  Thumbnail path: {thumbnail_path}")
                
                try:
                    if not dry_run:
                        # Check if thumbnail already exists
                        thumbnail_exists = os.path.exists(thumbnail_path)
                        print(f"  Thumbnail exists: {thumbnail_exists}")
                        
                        # Copy the image
                        print(f"  Copying {source_image} to {thumbnail_path}")
                        shutil.copy2(source_image, thumbnail_path)
                        print(f"  Copy successful!")
                        
                        # Track for undo
                        applied_thumbnails.append({
                            'path': thumbnail_path,
                            'existed': thumbnail_exists
                        })
                    else:
                        print(f"  DRY RUN: Would copy to {thumbnail_path}")
                    
                    processed.append({
                        'video': os.path.relpath(video_path, directory),
                        'thumbnail': os.path.relpath(thumbnail_path, directory)
                    })
                    
                except Exception as e:
                    print(f"  ERROR: {str(e)}")
                    errors.append({
                        'video': os.path.relpath(video_path, directory),
                        'error': str(e)
                    })
    
    print(f"Total videos found: {video_count}")
    print(f"Successfully processed: {len(processed)}")
    print(f"Errors: {len(errors)}")
    
    return jsonify({
        'processed': len(processed),
        'errors': len(errors),
        'details': {
            'processed': processed[:50],  # Limit response size
            'errors': errors
        }
    })

@app.route('/undo_thumbnails', methods=['POST'])
def undo_thumbnails():
    print("=== UNDO THUMBNAILS REQUEST ===")
    print(f"Applied thumbnails list has {len(applied_thumbnails)} items")
    
    removed = 0
    errors = []
    
    for i, thumbnail in enumerate(applied_thumbnails):
        print(f"Processing thumbnail {i+1}: {thumbnail}")
        try:
            path = thumbnail['path']
            existed_before = thumbnail['existed']
            file_exists_now = os.path.exists(path)
            
            print(f"  Path: {path}")
            print(f"  Existed before: {existed_before}")
            print(f"  Exists now: {file_exists_now}")
            
            if not existed_before and file_exists_now:
                print(f"  Removing file: {path}")
                os.remove(path)
                removed += 1
                print(f"  Successfully removed")
            else:
                print(f"  Skipping (existed before or doesn't exist now)")
                
        except Exception as e:
            print(f"  ERROR removing {thumbnail['path']}: {str(e)}")
            errors.append({
                'path': thumbnail['path'],
                'error': str(e)
            })
    
    applied_thumbnails.clear()
    print(f"Undo complete: removed {removed} files, {len(errors)} errors")
    
    return jsonify({
        'removed': removed,
        'errors': len(errors),
        'error_details': errors
    })

@app.route('/upload_image', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Check file extension
    if Path(file.filename).suffix.lower() not in IMAGE_EXTENSIONS:
        return jsonify({'error': 'Invalid image format'}), 400
    
    # Save uploaded file
    upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, 'custom_thumbnail' + Path(file.filename).suffix)
    file.save(file_path)
    
    return jsonify({'path': file_path})

if __name__ == '__main__':
    app.run(debug=True, port=8080)