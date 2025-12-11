# Quick Command Reference

## Installation

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/snapchat-media-organizer.git
cd snapchat-media-organizer
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\\Scripts\\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running Scripts

### Full Workflow (Recommended Order)

#### Step 1: Configure Paths
Edit the source and destination paths in each script before running:

```bash
# Open and edit cleanup_script.py
# Change SOURCE_DIRS and DEST_DIR to your paths
```

#### Step 2: Cleanup & Organize by Date
```bash
python cleanup_script.py
```

**Progress Output:**
```
Processing files: 15234it [2:15, 112.4it/s]

===== SNAPCHAT CLEANUP SUMMARY =====
Source folders: ['E:\\SnapChat\\2-chat_media', ...]
Destination: E:\SnapChat_Cleaned_hamza
Total files scanned: 15234
Images moved: 11709
Videos moved: 2456
Image duplicates skipped: 890
Video duplicates skipped: 145
Files with unknown date: 34
Errors: 0
====================================
```

#### Step 3: Recover Duplicates (Optional)
```bash
python duplicate_recovery.py
```

**Output:**
```
Total Image Duplicates: 890
Total Video Duplicates: 145
Duplicates have been moved to:
Images: E:\SnapChat_Cleaned_hamza\Duplicates\Images
Videos: E:\SnapChat_Cleaned_hamza\Duplicates\Videos
```

#### Step 4: Organize by Face Recognition
```bash
python face_sorter_fast.py
```

**Progress Output:**
```
=== FACE RECOGNITION IMAGE SORTER ===

Found 11709 images to process

Processing: 11709it [45:23, 4.31img/s]

Organizing images into folders...

==================================================
SORTING COMPLETE!
==================================================
Total faces/people detected: 47
Images without faces: 234

Photos per person:
  person_000: 32 photos
  person_001: 28 photos
  person_002: 45 photos
  ...
  00_unknown: 234 photos
```

## Individual Script Commands

### Cleanup Script Only
```bash
python cleanup_script.py
```

**Configuration Options (edit in script):**
```python
SOURCE_DIRS = [r"E:\SnapChat\2-chat_media"]
DEST_DIR = r"E:\SnapChat_Cleaned_hamza"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".heic", ".gif", ".webp")
VIDEO_EXTS = (".mp4", ".mov", ".avi", ".mkv", ".webm")
```

### Duplicate Recovery Only
```bash
python duplicate_recovery.py
```

**Note:** Requires cleanup_log.txt from cleanup_script.py

### Face Sorter Only
```bash
python face_sorter_fast.py
```

**Configuration Options (edit in script):**
```python
INPUT_FOLDER = r"E:\SnapChat_Cleaned_hamza\Images"
OUTPUT_FOLDER = r"E:\SnapChat_Cleaned_hamza\Organized_By_Face"
NUM_THREADS = 6      # Increase for faster processing
TOLERANCE = 0.6      # 0.5=strict, 0.6=default, 0.7=loose
MODEL = "hog"        # "hog"=fast, "cnn"=accurate
```

## Advanced Configuration

### Speed Optimization
```python
# For fast processing (multi-threaded):
NUM_THREADS = 8      # Use 8 for quad-core CPU
NUM_THREADS = 4      # Use 4 for dual-core CPU
MODEL = "hog"        # Use HOG for CPU (faster)
```

### Accuracy Tuning
```python
# For stricter face matching:
TOLERANCE = 0.5      # Only very close matches

# For more lenient matching:
TOLERANCE = 0.7      # Groups similar-looking people
```

### Add More Source Directories
```python
SOURCE_DIRS = [
    r"E:\SnapChat\2-chat_media",
    r"E:\SnapChat\3-chat_media",
    r"E:\SnapChat\4-chat_media",
    r"E:\SnapChat\5-chat_media",
]
```

## Troubleshooting Commands

### Check Python Version
```bash
python --version
```

**Required:** Python 3.8 or higher

### Check Virtual Environment (Windows)
```bash
venv\\Scripts\\activate
```

Expected output: `(venv)` prefix in terminal

### Check Virtual Environment (Mac/Linux)
```bash
source venv/bin/activate
```

Expected output: `(venv)` prefix in terminal

### Verify Dependencies Installed
```bash
pip list
```

Should show: Pillow, pillow-heif, imagehash, face-recognition, opencv-python, numpy, tqdm

### Reinstall All Dependencies
```bash
pip install --force-reinstall -r requirements.txt
```

### Check Disk Space (Windows)
```bash
wmic logicaldisk get name,freespace
```

## Performance Benchmarks

### Cleanup & Deduplication
- **11,700 images**: 10-20 minutes
- **2,500 videos**: 5-10 minutes

### Face Recognition
- **11,700 images**: 30-60 minutes (6 threads)
- **First run**: Slower (learning phase)
- **Subsequent runs**: 15-30 minutes

### Duplicate Recovery
- **890 image duplicates**: 2-3 minutes
- **145 video duplicates**: 1-2 minutes

## Common Command Sequences

### One-Time Complete Organization
```bash
pip install -r requirements.txt
python cleanup_script.py
python duplicate_recovery.py
python face_sorter_fast.py
```

### Re-organize with Updated Photos
```bash
python cleanup_script.py
python face_sorter_fast.py
```

### Just Remove Duplicates (No Face Recognition)
```bash
python cleanup_script.py
python duplicate_recovery.py
```

### Just Sort by Faces (Skip Deduplication)
```bash
python face_sorter_fast.py
```

## Deactivate Virtual Environment
```bash
deactivate
```

## Delete Virtual Environment (if needed)
```bash
# Windows
rmdir /s venv

# Mac/Linux
rm -rf venv
```

## Getting Help

### View cleanup log
```bash
type E:\SnapChat_Cleaned_hamza\cleanup_log.txt

# Mac/Linux:
cat /path/to/cleanup_log.txt
```

### Verify Output Structure
```bash
# Windows - show directory tree
tree E:\SnapChat_Cleaned_hamza

# Mac/Linux:
find /path/to/SnapChat_Cleaned_hamza -type d | head -20
```

---

Need more help? Check README.md or open an Issue on GitHub!
