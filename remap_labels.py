# remap_labels.py
import os

# Old class index → New class index
# Based on alphabetical order Roboflow assigns:
# 0:Face mask, 1:Gun, 2:Hammer, 3:Ladder, 4:Person,
# 5:axe, 6:bike, 7:car, 8:cricket bat, 9:explosion,
# 10:extra large truck, 11:grenade, 12:handgun,
# 13:jeepney, 14:knife, 15:large bus, 16:large truck,
# 17:medium truck, 18:mobile, 19:motorcycle,
# 20:person, 21:sickle, 22:small bus, 23:small truck,
# 24:suspicious package, 25:tricycle

REMAP = {
    0:  1,   # Face mask      → person_masked
    1:  6,   # Gun            → weapon
    2:  None, # Hammer        → DELETE
    3:  10,  # Ladder         → ladder
    4:  0,   # Person         → person
    5:  None, # axe           → DELETE
    6:  3,   # bike           → motorcycle
    7:  2,   # car            → car
    8:  None, # cricket bat   → DELETE
    9:  9,   # explosion      → suspicious_package
    10: 4,   # extra large truck → truck
    11: 9,   # grenade        → suspicious_package
    12: 6,   # handgun        → weapon
    13: 5,   # jeepney        → van
    14: 6,   # knife          → weapon
    15: 5,   # large bus      → van
    16: 4,   # large truck    → truck
    17: 4,   # medium truck   → truck
    18: None, # mobile        → DELETE
    19: 3,   # motorcycle     → motorcycle
    20: 0,   # person         → person
    21: None, # sickle        → DELETE
    22: 5,   # small bus      → van
    23: 4,   # small truck    → truck
    24: 9,   # suspicious package → suspicious_package
    25: 3,   # tricycle       → motorcycle
}

def remap_labels(folder):
    skipped, remapped, deleted_lines = 0, 0, 0
    for split in ['train', 'valid', 'test']:
        label_dir = os.path.join(folder, split, 'labels')
        if not os.path.exists(label_dir):
            continue
        for fname in os.listdir(label_dir):
            if not fname.endswith('.txt'):
                continue
            fpath = os.path.join(label_dir, fname)
            with open(fpath, 'r') as f:
                lines = f.readlines()
            new_lines = []
            for line in lines:
                parts = line.strip().split()
                if not parts:
                    continue
                old_cls = int(parts[0])
                new_cls = REMAP.get(old_cls, None)
                if new_cls is None:
                    deleted_lines += 1
                    continue  # DELETE this annotation
                parts[0] = str(new_cls)
                new_lines.append(' '.join(parts) + '\n')
            with open(fpath, 'w') as f:
                f.writelines(new_lines)
            remapped += 1

    print(f"✅ Done! Files processed: {remapped}")
    print(f"🗑️  Annotation lines deleted (irrelevant classes): {deleted_lines}")

remap_labels('dataset')