import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

EMBEDDINGS_FILE = "/home/parzival/Documents/ear_biometric/ml/embeddings/ear_embeddings.npz"
CLASS_NAMES_FILE = "/home/parzival/Documents/ear_biometric/ml/embeddings/class_names.json"


class EarMatcher:
    def __init__(self):
        data = np.load(EMBEDDINGS_FILE, allow_pickle=True)
        self.embeddings = data["embeddings"]
        self.labels = data["labels"]
        self.paths = data["paths"]

        with open(CLASS_NAMES_FILE, "r") as f:
            self.class_names = json.load(f)

    def match(self, query_embedding, top_k=5):
        sims = cosine_similarity(
            query_embedding.reshape(1, -1),
            self.embeddings
        )[0]

        top_indices = np.argsort(sims)[::-1][:top_k]

        results = []
        for idx in top_indices:
            label_idx = int(self.labels[idx])
            results.append({
                "class_name": self.class_names[label_idx],
                "similarity": float(sims[idx]),
                "image_path": str(self.paths[idx])
            })

        return results