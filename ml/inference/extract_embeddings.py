import os
import json
from pathlib import Path

import torch
import torch.nn as nn
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader
import numpy as np

SPLIT_DIR = "/home/parzival/Documents/ear_biometric/ml/datasets/split"
MODEL_PATH = "/home/parzival/Documents/ear_biometric/ml/saved_models/ear_resnet18_best.pth"
OUTPUT_DIR = "/home/parzival/Documents/ear_biometric/ml/embeddings"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "ear_embeddings.npz")
LABELS_FILE = os.path.join(OUTPUT_DIR, "class_names.json")

IMAGE_SIZE = 224
BATCH_SIZE = 32
NUM_WORKERS = 4


def get_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def get_transform():
    return transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])


def build_model(num_classes, device):
    weights = models.ResNet18_Weights.DEFAULT
    model = models.resnet18(weights=weights)

    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, num_classes)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))

    feature_extractor = nn.Sequential(*list(model.children())[:-1])
    feature_extractor = feature_extractor.to(device)
    feature_extractor.eval()

    return feature_extractor


def main():
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

    device = get_device()
    print(f"Using device: {device}")

    dataset = datasets.ImageFolder(
        os.path.join(SPLIT_DIR, "train"),
        transform=get_transform()
    )

    loader = DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS,
        pin_memory=True
    )

    class_names = dataset.classes
    num_classes = len(class_names)

    with open(LABELS_FILE, "w") as f:
        json.dump(class_names, f, indent=2)

    model = build_model(num_classes, device)

    all_embeddings = []
    all_labels = []
    all_paths = []

    samples = dataset.samples

    sample_index = 0

    with torch.no_grad():
        for inputs, labels in loader:
            inputs = inputs.to(device)

            outputs = model(inputs)
            outputs = outputs.view(outputs.size(0), -1)
            outputs = torch.nn.functional.normalize(outputs, p=2, dim=1)

            embeddings = outputs.cpu().numpy()
            labels_np = labels.numpy()

            batch_size = embeddings.shape[0]

            for i in range(batch_size):
                all_embeddings.append(embeddings[i])
                all_labels.append(labels_np[i])
                all_paths.append(samples[sample_index][0])
                sample_index += 1

    np.savez_compressed(
        OUTPUT_FILE,
        embeddings=np.array(all_embeddings),
        labels=np.array(all_labels),
        paths=np.array(all_paths, dtype=object)
    )

    print(f"Saved embeddings to: {OUTPUT_FILE}")
    print(f"Saved class names to: {LABELS_FILE}")
    print(f"Total embeddings: {len(all_embeddings)}")


if __name__ == "__main__":
    main()