# Face Sorter - Optimized for Nested Year/Month Folder Structure
# Works with Snapchat data organized as: Images\2022\10_October\, Images\2025\10_October\, etc.

import face_recognition
import os
import shutil
import pickle
import numpy as np
from pathlib import Path
from PIL import Image
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
import threading

# ===== CONFIGURATION =====
INPUT_FOLDER = r"Folder_path"  # Your cleaned images folder
OUTPUT_FOLDER = r"Folder_to_save_sorted_faces"
KNOWN_FACES_FILE = os.path.join(OUTPUT_FOLDER, "known_faces.pkl")

NUM_THREADS = 6  # Increase to 8 for faster processing (adjust based on CPU cores)
TOLERANCE = 0.6  # Lower = stricter matching (0.6 default, try 0.5 for stricter)
MODEL = "hog"    # "hog" = fast CPU, "cnn" = slow but accurate (use only if GPU available)

SUPPORTED_FORMATS = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp")
# =======================

known_faces = {}
face_lock = threading.Lock()

def load_known_faces():
    """Load previously identified faces from pickle file."""
    global known_faces
    if os.path.exists(KNOWN_FACES_FILE):
        with open(KNOWN_FACES_FILE, "rb") as f:
            known_faces = pickle.load(f)
        print(f"✓ Loaded {len(known_faces)} known faces")
    else:
        print("No previous face data found - starting fresh")

def save_known_faces():
    """Save identified faces to pickle file."""
    with open(KNOWN_FACES_FILE, "wb") as f:
        pickle.dump(known_faces, f)

def get_face_encodings(image_path):
    """Extract face encodings from an image."""
    try:
        image = face_recognition.load_image_file(image_path)
        encodings = face_recognition.face_encodings(image)
        return encodings
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return []

def find_best_match(encoding, known_encodings, tolerance=0.6):
    """Find the best matching known face for an encoding."""
    if not known_encodings:
        return None
    
    distances = face_recognition.face_distance(known_encodings, encoding)
    min_distance = np.min(distances)
    
    if min_distance < tolerance:
        return np.argmin(distances)
    return None

def assign_person_id(encoding):
    """Assign an encoding to a known person or create new person."""
    known_encodings_list = list(known_faces.values())
    match_idx = find_best_match(encoding, known_encodings_list, tolerance=TOLERANCE)
    
    if match_idx is not None:
        person_id = list(known_faces.keys())[match_idx]
    else:
        person_id = f"person_{len(known_faces):03d}"
        known_faces[person_id] = [encoding]
    
    return person_id

def process_image(image_path):
    """Process a single image and return person assignments."""
    encodings = get_face_encodings(image_path)
    
    if not encodings:
        return image_path, ["00_unknown"]
    
    person_ids = []
    with face_lock:
        for encoding in encodings:
            person_id = assign_person_id(encoding)
            person_ids.append(person_id)
    
    return image_path, person_ids

def organize_images():
    """Main function to organize images by detected faces."""
    print("\n=== FACE RECOGNITION IMAGE SORTER ===\n")
    
    # Create output directory
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    
    # Load any previously known faces
    load_known_faces()
    
    # Collect all images from nested folder structure
    all_images = []
    for root, dirs, files in os.walk(INPUT_FOLDER):
        for file in files:
            if any(file.lower().endswith(ext) for ext in SUPPORTED_FORMATS):
                all_images.append(os.path.join(root, file))
    
    print(f"📊 Found {len(all_images)} images to process\n")
    
    if not all_images:
        print("❌ No images found in the specified folder!")
        return
    
    # Process images with multi-threading
    image_assignments = {}
    with ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
        futures = {executor.submit(process_image, img): img for img in all_images}
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Processing", unit="img"):
            image_path, person_ids = future.result()
            image_assignments[image_path] = person_ids
    
    # Save updated face data
    save_known_faces()
    
    # Copy images to organized folders
    print("\n📁 Organizing images into folders...\n")
    
    for image_path, person_ids in image_assignments.items():
        for person_id in person_ids:
            person_folder = os.path.join(OUTPUT_FOLDER, person_id)
            os.makedirs(person_folder, exist_ok=True)
            
            filename = os.path.basename(image_path)
            dest_path = os.path.join(person_folder, filename)
            
            try:
                shutil.copy2(image_path, dest_path)
            except Exception as e:
                print(f"Error copying {image_path}: {e}")
    
    # Print summary
    print("\n" + "="*50)
    print("✅ SORTING COMPLETE!")
    print("="*50)
    print(f"Total faces/people detected: {len(known_faces)}")
    print(f"Images without faces: {sum(1 for ids in image_assignments.values() if '00_unknown' in ids)}")
    print(f"\nOutput folder: {OUTPUT_FOLDER}\n")
    
    # Show person summaries
    person_counts = {}
    for root, dirs, files in os.walk(OUTPUT_FOLDER):
        person = os.path.basename(root)
        if person != os.path.basename(OUTPUT_FOLDER):
            person_counts[person] = len(files)
    
    print("📊 Photos per person:")
    for person in sorted(person_counts.keys()):
        print(f"  {person}: {person_counts[person]} photos")

if __name__ == "__main__":
    organize_images()
