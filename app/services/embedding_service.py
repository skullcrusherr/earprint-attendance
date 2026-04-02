import os
import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms, models

MODEL_PATH = "/home/parzival/Documents/ear_biometric/ml/saved_models/ear_resnet18_best.pth"
CLASS_NAMES_FILE = "/home/parzival/Documents/ear_biometric/ml/embeddings/class_names.json"
IMAGE_SIZE = 224
NUM_CLASSES = 164  # from your trained EarVN model


class EmbeddingService:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.transform = transforms.Compose([
            transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225]),
        ])
        self.model = self._load_model()

    def _load_model(self):
        model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        in_features = model.fc.in_features
        model.fc = nn.Linear(in_features, NUM_CLASSES)
        model.load_state_dict(torch.load(MODEL_PATH, map_location=self.device))
        feature_extractor = nn.Sequential(*list(model.children())[:-1])
        feature_extractor = feature_extractor.to(self.device)
        feature_extractor.eval()
        return feature_extractor

    def extract_embedding(self, image_path: str) -> np.ndarray:
        image = Image.open(image_path).convert("RGB")
        image = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            output = self.model(image)
            output = output.view(output.size(0), -1)
            output = torch.nn.functional.normalize(output, p=2, dim=1)

        return output.cpu().numpy()[0]

    def save_embedding(self, embedding: np.ndarray, save_path: str):
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        np.save(save_path, embedding)