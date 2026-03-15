# rename_files.py
import os
import hashlib

def rename_long_files(base_dir):
    renamed = 0
    errors = 0
    
    for split in ['train', 'valid', 'test']:
        for subfolder in ['images', 'labels']:
            folder = os.path.join(base_dir, split, subfolder)
            if not os.path.exists(folder):
                continue
                
            for filename in os.listdir(folder):
                filepath = os.path.join(folder, filename)
                
                # Check byte length
                if len(filename.encode('utf-8')) > 200:
                    # Get extension
                    ext = os.path.splitext(filename)[1]
                    
                    # Create short name using hash
                    short_name = hashlib.md5(
                        filename.encode()
                    ).hexdigest()[:16] + ext
                    
                    new_path = os.path.join(folder, short_name)
                    
                    try:
                        os.rename(filepath, new_path)
                        renamed += 1
                    except Exception as e:
                        errors += 1
    
    print(f"✅ Renamed: {renamed} files")
    print(f"❌ Errors: {errors}")

rename_long_files('dataset')