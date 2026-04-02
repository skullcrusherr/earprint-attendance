import os
import json
import argparse

import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms, models
from sklearn.metrics.pairwise import cosine_similarity

MODEL_PATH = "/home/parzival/Documents/ear_biometric/ml/saved_models/ear_resnet18_best.pth"
EMBEDDINGS_FILE = "/home/parzival/Documents/ear_biometric/ml/embeddings/ear_embeddings.npz"
CLASS_NAMES_FILE = "/home/parzival/Documents/ear_biometric/ml/embeddings/class_names.json"

IMAGE_SIZE = 224


def get_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def get_transform():
    return transforms.Compose([
        transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])


def build_feature_extractor(num_classes, device):
    weights = models.ResNet18_Weights.DEFAULT
    model = models.resnet18(weights=weights)

    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, num_classes)

    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model = model.to(device)
    model.eval()

    feature_extractor = nn.Sequential(*list(model.children())[:-1])
    feature_extractor = feature_extractor.to(device)
    feature_extractor.eval()

    return feature_extractor


def load_database():
    data = np.load(EMBEDDINGS_FILE, allow_pickle=True)

    embeddings = data["embeddings"]
    labels = data["labels"]
    paths = data["paths"]

    with open(CLASS_NAMES_FILE, "r") as f:
        class_names = json.load(f)

    return embeddings, labels, paths, class_names


def extract_embedding(image_path, model, device):
    transform = get_transform()

    image = Image.open(image_path).convert("RGB")
    image = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        output = model(image)
        output = output.view(output.size(0), -1)
        output = torch.nn.functional.normalize(output, p=2, dim=1)

    return output.cpu().numpy()[0]


def predict(image_path, top_k=5):
    device = get_device()

    embeddings_db, labels_db, paths_db, class_names = load_database()
    num_classes = len(class_names)

    model = build_feature_extractor(num_classes, device)
    query_embedding = extract_embedding(image_path, model, device)

    similarities = cosine_similarity(
        query_embedding.reshape(1, -1),
        embeddings_db
    )[0]

    top_indices = np.argsort(similarities)[::-1][:top_k]

    results = []
    for idx in top_indices:
        label_idx = int(labels_db[idx])
        results.append({
            "predicted_person": class_names[label_idx],
            "similarity": float(similarities[idx]),
            "matched_image": str(paths_db[idx]),
        })

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=str, required=True, help="Path to test image")
    parser.add_argument("--top_k", type=int, default=5, help="Top matches to return")
    args = parser.parse_args()

    if not os.path.exists(args.image):
        raise FileNotFoundError(f"Image not found: {args.image}")

    matches = predict(args.image, top_k=args.top_k)

    print("\nTop Matches:")
    print("-" * 60)
    for rank, match in enumerate(matches, start=1):
        print(f"{rank}. Person     : {match['predicted_person']}")
        print(f"   Similarity : {match['similarity']:.4f}")
        print(f"   Image Path : {match['matched_image']}")
        print("-" * 60)