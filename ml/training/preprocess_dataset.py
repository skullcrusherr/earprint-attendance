import os
import cv2
from tqdm import tqdm

RAW_DATASET_PATH = "/home/parzival/Documents/ear_biometric/Dataset/Images"
PROCESSED_PATH = "/home/parzival/Documents/ear_biometric/ml/datasets/processed"

IMG_SIZE = 224
VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def preprocess_image(img_path):
    img = cv2.imread(img_path)

    if img is None:
        return None

    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
    return img


def process_dataset():
    os.makedirs(PROCESSED_PATH, exist_ok=True)

    persons = [p for p in os.listdir(RAW_DATASET_PATH)
               if os.path.isdir(os.path.join(RAW_DATASET_PATH, p))]

    print(f"Found {len(persons)} person folders")

    for person in persons:
        person_path = os.path.join(RAW_DATASET_PATH, person)
        save_person_path = os.path.join(PROCESSED_PATH, person)
        os.makedirs(save_person_path, exist_ok=True)

        image_files = [
            f for f in os.listdir(person_path)
            if f.lower().endswith(VALID_EXTENSIONS)
        ]

        for img_name in tqdm(image_files, desc=f"Processing {person}"):
            img_path = os.path.join(person_path, img_name)
            img = preprocess_image(img_path)

            if img is None:
                print(f"Skipped unreadable image: {img_path}")
                continue

            save_path = os.path.join(save_person_path, img_name)
            cv2.imwrite(save_path, img)

    print("Preprocessing complete.")


if __name__ == "__main__":
    process_dataset()