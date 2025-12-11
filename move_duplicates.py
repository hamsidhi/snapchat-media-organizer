import os
import shutil

# Paths
CLEANED_DIR = r"Folder_path" # Your cleaned snaps folder
LOG_PATH = os.path.join(CLEANED_DIR, "cleanup_log.txt")
DUP_DIR = os.path.join(CLEANED_DIR, "Duplicates")

# Ensure duplicate folders exist
IMG_DUP_DIR = os.path.join(DUP_DIR, "Images")
VID_DUP_DIR = os.path.join(DUP_DIR, "Videos")
os.makedirs(IMG_DUP_DIR, exist_ok=True)
os.makedirs(VID_DUP_DIR, exist_ok=True)

# Read the log
with open(LOG_PATH, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Filter duplicates
dup_imgs = [x.strip().split(": ",1)[1] for x in lines if "DUP_IMG_SKIPPED" in x]
dup_vids = [x.strip().split(": ",1)[1] for x in lines if "DUP_VIDEO_SKIPPED" in x]

print(f"Total Image Duplicates: {len(dup_imgs)}")
print(f"Total Video Duplicates: {len(dup_vids)}")

# Move duplicates
def move_files(file_list, target_dir):
    for fp in file_list:
        if os.path.exists(fp):
            fname = os.path.basename(fp)
            dest = os.path.join(target_dir, fname)
            # handle potential name conflicts
            count = 1
            base, ext = os.path.splitext(fname)
            while os.path.exists(dest):
                dest = os.path.join(target_dir, f"{base}_{count}{ext}")
                count += 1
            shutil.move(fp, dest)

move_files(dup_imgs, IMG_DUP_DIR)
move_files(dup_vids, VID_DUP_DIR)

print("Duplicates have been moved to:")
print(f"Images: {IMG_DUP_DIR}")
print(f"Videos: {VID_DUP_DIR}")