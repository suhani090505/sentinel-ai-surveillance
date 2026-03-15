# verify_labels.py
import os

valid_classes = set(range(12))  # 0-11
errors = 0

for split in ['train', 'valid', 'test']:
    label_dir = f'dataset/{split}/labels'
    for fname in os.listdir(label_dir):
        if not fname.endswith('.txt'): continue
        with open(f'{label_dir}/{fname}') as f:
            for line in f:
                cls = int(line.split()[0])
                if cls not in valid_classes:
                    print(f"❌ Invalid class {cls} in {fname}")
                    errors += 1

print(f"✅ Verification done. Errors found: {errors}")