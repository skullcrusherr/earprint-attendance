import os
import random
import shutil

SOURCE_DIR = "/home/parzival/Documents/ear_biometric/ml/datasets/processed"
OUTPUT_DIR = "/home/parzival/Documents/ear_biometric/ml/datasets/split"

TRAIN_RATIO = 0.8
VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

random.seed(42)


def clear_output():
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(os.path.join(OUTPUT_DIR, "train"), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "val"), exist_ok=True)


def split_dataset():
    clear_output()

    persons = [p for p in os.listdir(SOURCE_DIR)
               if os.path.isdir(os.path.join(SOURCE_DIR, p))]

    for person in persons:
        person_dir = os.path.join(SOURCE_DIR, person)
        images = [f for f in os.listdir(person_dir)
                  if f.lower().endswith(VALID_EXTENSIONS)]

        if len(images) < 2:
            print(f"Skipping {person}, not enough images")
            continue

        random.shuffle(images)
        split_index = int(len(images) * TRAIN_RATIO)

        train_images = images[:split_index]
        val_images = images[split_index:]

        train_person_dir = os.path.join(OUTPUT_DIR, "train", person)
        val_person_dir = os.path.join(OUTPUT_DIR, "val", person)

        os.makedirs(train_person_dir, exist_ok=True)
        os.makedirs(val_person_dir, exist_ok=True)

        for img in train_images:
            shutil.copy2(
                os.path.join(person_dir, img),
                os.path.join(train_person_dir, img)
            )

        for img in val_images:
            shutil.copy2(
                os.path.join(person_dir, img),
                os.path.join(val_person_dir, img)
            )

    print("Train/validation split complete.")


if __name__ == "__main__":
    split_dataset()