import os
import re
import shutil
import hashlib
from collections import defaultdict
from datetime import datetime
from tqdm import tqdm

from PIL import Image, UnidentifiedImageError
import imagehash
from pillow_heif import register_heif_opener

# Register HEIC support
register_heif_opener()

# --------- CONFIG ----------
SOURCE_DIRS = [
    "input_folder_1",
    "input_folder_2",
    "another_input_folders"
]

DEST_DIR = r"output_cleaned_snaps_folder_path"
IMAGES_DIRNAME = "Images"
VIDEOS_DIRNAME = "Videos"
LOG_PATH = os.path.join(DEST_DIR, "cleanup_log.txt")

# Recognized extensions
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".heic", ".gif", ".webp")
VIDEO_EXTS = (".mp4", ".mov", ".avi", ".mkv", ".webm")
SKIP_PATTERNS = (".zip.nomedia", ".nomedia")
# ---------------------------

# Regex to extract YYYY-MM-DD from filename
date_re = re.compile(r'(\d{4}-\d{2}-\d{2})')


def find_date_in_filename(filename: str):
    """Return datetime.date object or None if not found."""
    m = date_re.search(filename)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y-%m-%d").date()
    except:
        return None


def md5_file(path, block_size=65536):
    """Return MD5 hash of file for duplicate detection."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block_size), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_make_dir(path):
    os.makedirs(path, exist_ok=True)
    return path


def month_folder_name(dt):
    return f"{dt.month:02d}_{dt.strftime('%B')}"


def normalized_image_save(img: Image.Image, dest_path):
    """Convert image to RGB & save as JPEG."""
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.save(dest_path, "JPEG", quality=85, optimize=True)


def process():
    # Prepare destination folders
    safe_make_dir(DEST_DIR)
    images_root = os.path.join(DEST_DIR, IMAGES_DIRNAME)
    videos_root = os.path.join(DEST_DIR, VIDEOS_DIRNAME)
    safe_make_dir(images_root)
    safe_make_dir(videos_root)

    # Collect all files from multiple folders
    all_files = []
    for src in SOURCE_DIRS:
        for root, _, files in os.walk(src):
            for f in files:
                fp = os.path.join(root, f)
                if any(sp in f.lower() for sp in SKIP_PATTERNS):
                    continue
                all_files.append(fp)

    # Track duplicates and counts
    seen_image_hashes = set()
    seen_video_hashes = set()
    date_counters_images = defaultdict(int)
    date_counters_videos = defaultdict(int)

    stats = {
        "total_found": len(all_files),
        "images_moved": 0,
        "videos_moved": 0,
        "images_skipped_duplicates": 0,
        "videos_skipped_duplicates": 0,
        "unknown_date": 0,
        "errors": 0
    }
    log_lines = []

    pbar = tqdm(all_files, desc="Processing files", unit="file")
    for fp in pbar:
        try:
            fname = os.path.basename(fp)
            ext = os.path.splitext(fname)[1].lower()

            is_image = ext in IMAGE_EXTS
            is_video = ext in VIDEO_EXTS

            if not (is_image or is_video):
                continue

            # Extract date from filename
            dt = find_date_in_filename(fname)
            if dt is None:
                stats["unknown_date"] += 1
                year = "Unknown"
                month_folder = "Unknown"
                date_key = "Unknown"
            else:
                year = str(dt.year)
                month_folder = month_folder_name(dt)
                date_key = dt.strftime("%Y%m%d")

            if is_image:
                # Open image and compute perceptual hash
                try:
                    img = Image.open(fp)
                except UnidentifiedImageError:
                    log_lines.append(f"ERROR: Cannot open image: {fp}")
                    stats["errors"] += 1
                    continue

                try:
                    ph = str(imagehash.phash(img))
                except:
                    ph = "MD5:" + md5_file(fp)

                if ph in seen_image_hashes:
                    stats["images_skipped_duplicates"] += 1
                    log_lines.append(f"DUP_IMG_SKIPPED: {fp}")
                    continue
                seen_image_hashes.add(ph)

                # Destination folder
                dest_folder = os.path.join(images_root, year, month_folder)
                safe_make_dir(dest_folder)

                # Generate new filename
                date_for_name = date_key if date_key != "Unknown" else datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y%m%d")
                date_counters_images[date_for_name] += 1
                seq = date_counters_images[date_for_name]
                new_name = f"Snap_{date_for_name}_{seq:03d}.jpg"
                dest_path = os.path.join(dest_folder, new_name)

                try:
                    normalized_image_save(img, dest_path)
                    stats["images_moved"] += 1
                    log_lines.append(f"MOVED_IMG: {fp} -> {dest_path}")
                except Exception as e:
                    stats["errors"] += 1
                    log_lines.append(f"ERROR_SAVE_IMG: {fp} -> {dest_path} ; {e}")
                    continue

            elif is_video:
                # Compute MD5 hash for duplicates
                try:
                    vhash = md5_file(fp)
                except Exception as e:
                    stats["errors"] += 1
                    log_lines.append(f"ERROR_MD5_VIDEO: {fp} ; {e}")
                    continue

                if vhash in seen_video_hashes:
                    stats["videos_skipped_duplicates"] += 1
                    log_lines.append(f"DUP_VIDEO_SKIPPED: {fp}")
                    continue
                seen_video_hashes.add(vhash)

                dest_folder = os.path.join(videos_root, year, month_folder)
                safe_make_dir(dest_folder)

                date_for_name = date_key if date_key != "Unknown" else datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y%m%d")
                date_counters_videos[date_for_name] += 1
                seq = date_counters_videos[date_for_name]
                new_name = f"Snap_{date_for_name}_{seq:03d}{ext}"
                dest_path = os.path.join(dest_folder, new_name)

                try:
                    shutil.copy2(fp, dest_path)
                    stats["videos_moved"] += 1
                    log_lines.append(f"MOVED_VIDEO: {fp} -> {dest_path}")
                except Exception as e:
                    stats["errors"] += 1
                    log_lines.append(f"ERROR_MOVE_VIDEO: {fp} -> {dest_path} ; {e}")
                    continue

        except Exception as e:
            stats["errors"] += 1
            log_lines.append(f"ERROR_GENERAL: {fp} ; {e}")
            continue

    # Write log
    summary = [
        "===== SNAPCHAT CLEANUP SUMMARY =====",
        f"Source folders: {SOURCE_DIRS}",
        f"Destination: {DEST_DIR}",
        f"Total files scanned: {stats['total_found']}",
        f"Images moved: {stats['images_moved']}",
        f"Videos moved: {stats['videos_moved']}",
        f"Image duplicates skipped: {stats['images_skipped_duplicates']}",
        f"Video duplicates skipped: {stats['videos_skipped_duplicates']}",
        f"Files with unknown date: {stats['unknown_date']}",
        f"Errors: {stats['errors']}",
        "====================================",
        ""
    ]

    try:
        safe_make_dir(DEST_DIR)
        with open(LOG_PATH, "w", encoding="utf-8") as lf:
            lf.write("\n".join(summary))
            lf.write("\n".join(log_lines))
        print("\n".join(summary))
        print(f"Detailed log saved to: {LOG_PATH}")
    except Exception as e:
        print("Could not write log:", e)
        print("\n".join(summary))


if __name__ == "__main__":
    print("Starting Snapchat cleanup & normalization...\n")
    process()
    print("\nFinished.")
