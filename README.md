# SnapChat Media Organizer

A comprehensive Python toolkit for organizing, cleaning, and sorting your Snapchat media exports by date, face recognition, and duplicate detection.

## 🎯 Features

### 1. **Media Cleanup & Organization** (`cleanup_script.py`)
- Scans multiple source directories recursively
- Separates images and videos into organized folder structures
- Organizes files by Year → Month → Media Type
- Detects and removes duplicate images using perceptual hashing (pHash)
- Detects and removes duplicate videos using MD5 checksums
- Converts all images to normalized JPEG format (RGB mode)
- Supports HEIC format (iPhone images) with automatic conversion
- Generates detailed cleanup log with statistics

### 2. **Duplicate Recovery** (`duplicate_recovery.py`)
- Reads cleanup log to identify all skipped duplicates
- Moves duplicates to organized "Duplicates" folder
- Handles filename conflicts automatically
- Preserves original file integrity

### 3. **Face Recognition Sorter** (`face_sorter_fast.py`)
- Multi-threaded face detection using face_recognition library
- Groups images by detected faces/persons
- Learns face patterns across multiple runs
- Handles images without faces (00_unknown folder)
- Supports tolerance adjustment for strict/loose matching
- Progress tracking with tqdm progress bars

## 📁 Repository Structure

```
snapchat-media-organizer/
├── cleanup_script.py           # Main cleanup and organization
├── duplicate_recovery.py       # Duplicate file recovery
├── face_sorter_fast.py        # Face-based image organization
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── COMMANDS.md                 # Quick command reference
└── .gitignore                  # Git ignore rules
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows/Mac/Linux
- At least 1GB free disk space

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/snapchat-media-organizer.git
cd snapchat-media-organizer
```

2. **Create virtual environment**
```bash
python -m venv venv
# On Windows:
venv\\Scripts\\activate
# On Mac/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

## 📋 Usage

### Step 1: Configure Paths
Edit the source and destination paths in each script:

```python
# In cleanup_script.py
SOURCE_DIRS = [
    r"E:\SnapChat\2-chat_media",
    r"E:\SnapChat\3-chat_media",
]
DEST_DIR = r"E:\SnapChat_Cleaned_hamza"
```

### Step 2: Clean & Organize Media by Date
```bash
python cleanup_script.py
```

**Output:**
```
E:\SnapChat_Cleaned_hamza/
├── Images/
│   ├── 2024/
│   │   ├── 01_January/
│   │   ├── 02_February/
│   │   └── ...
│   └── 2025/
└── Videos/
    ├── 2024/
    └── 2025/
```

### Step 3: Recover Skipped Duplicates (Optional)
```bash
python duplicate_recovery.py
```

### Step 4: Organize by Face Recognition
```bash
python face_sorter_fast.py
```

**Output:**
```
E:\SnapChat_Cleaned_hamza\Organized_By_Face/
├── person_000/     (32 photos)
├── person_001/     (28 photos)
├── person_002/     (45 photos)
└── 00_unknown/     (15 photos)
```

## ⚙️ Configuration

### cleanup_script.py
```python
SOURCE_DIRS = [r"E:\SnapChat\2-chat_media"]  # Add all source folders
DEST_DIR = r"E:\SnapChat_Cleaned_hamza"
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".heic", ".gif", ".webp")
VIDEO_EXTS = (".mp4", ".mov", ".avi", ".mkv", ".webm")
```

### face_sorter_fast.py
```python
INPUT_FOLDER = r"E:\SnapChat_Cleaned_hamza\Images"
OUTPUT_FOLDER = r"E:\SnapChat_Cleaned_hamza\Organized_By_Face"
NUM_THREADS = 6      # Increase to 8 for faster processing
TOLERANCE = 0.6      # Lower (0.5) = stricter, Higher (0.7) = looser
MODEL = "hog"        # "hog" = fast CPU, "cnn" = slow but accurate
```

## 📊 Performance

| Task | Time (11,700 images) | Notes |
|------|----------------------|-------|
| Cleanup & Dedup | 10-20 min | Depends on disk speed |
| Face Recognition | 30-60 min | Multi-threaded (6 threads) |
| Duplicate Recovery | 2-5 min | Quick file move |

**Optimization Tips:**
- Increase NUM_THREADS to 8 if you have 8+ CPU cores
- Use SSD for faster disk I/O
- First run of face sorter is slower (learning phase)

## 🔐 Privacy & Safety

- All processing is local (no cloud upload)
- Original files are preserved (copies only)
- Face encodings stored locally in known_faces.pkl
- Detailed logs for audit trail

## 🛠️ Dependencies

```
Pillow>=10.0.0            # Image processing
pillow-heif>=0.11.0       # HEIC format support
imagehash>=4.3.1          # Duplicate detection
face-recognition>=1.3.5   # Face detection
opencv-python>=4.8.0      # Computer vision
numpy>=1.24.0             # Numerical computing
tqdm>=4.66.0              # Progress bars
```

## 🐛 Troubleshooting

### Module not found errors
```bash
pip install --force-reinstall -r requirements.txt
```

### Face recognition is slow
- Reduce NUM_THREADS if system overheats
- Use MODEL = "hog" instead of "cnn"
- Process images in batches

### Paths not found
Use raw strings (prefix with `r`) and verify paths exist:
```python
SOURCE_DIRS = [r"E:\SnapChat\2-chat_media"]  # Correct
SOURCE_DIRS = ["E:\\SnapChat\\2-chat_media"]  # Needs escaping
```

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Fork the repository, create a feature branch, and submit a pull request.

## 📊 Use Cases

- Organize personal photo archives
- Group photos by people/faces
- Remove duplicates from large collections
- Organize media by date/timeline
- Separate and convert images and videos
- Generate media statistics

---

**Made with ❤️ for photo organization enthusiasts**
