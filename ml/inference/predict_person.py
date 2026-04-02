import os
import json
import argparse
from collections import defaultdict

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


def predict_person(image_path, top_k_people=3):
    device = get_device()
    embeddings_db, labels_db, paths_db, class_names = load_database()
    model = build_feature_extractor(len(class_names), device)

    query_embedding = extract_embedding(image_path, model, device)

    similarities = cosine_similarity(
        query_embedding.reshape(1, -1),
        embeddings_db
    )[0]

    grouped = defaultdict(list)

    for sim, label_idx, img_path in zip(similarities, labels_db, paths_db):
        person_name = class_names[int(label_idx)]
        grouped[person_name].append({
            "similarity": float(sim),
            "image_path": str(img_path)
        })

    person_results = []
    for person_name, matches in grouped.items():
        matches = sorted(matches, key=lambda x: x["similarity"], reverse=True)

        best_similarity = matches[0]["similarity"]
        avg_top3 = np.mean([m["similarity"] for m in matches[:3]])

        person_results.append({
            "person_name": person_name,
            "best_similarity": best_similarity,
            "avg_top3_similarity": float(avg_top3),
            "best_image_path": matches[0]["image_path"]
        })

    person_results = sorted(
        person_results,
        key=lambda x: x["best_similarity"],
        reverse=True
    )

    return person_results[:top_k_people]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=str, required=True, help="Path to query image")
    parser.add_argument("--top_k_people", type=int, default=3, help="Top persons to show")
    args = parser.parse_args()

    if not os.path.exists(args.image):
        raise FileNotFoundError(f"Image not found: {args.image}")

    results = predict_person(args.image, args.top_k_people)

    print("\nTop Person Matches:")
    print("-" * 70)
    for rank, result in enumerate(results, start=1):
        print(f"{rank}. Person            : {result['person_name']}")
        print(f"   Best Similarity   : {result['best_similarity']:.4f}")
        print(f"   Avg Top-3 Sim     : {result['avg_top3_similarity']:.4f}")
        print(f"   Best Image Path   : {result['best_image_path']}")
        print("-" * 70)