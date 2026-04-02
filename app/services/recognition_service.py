import os
import numpy as np
from collections import defaultdict
from sklearn.metrics.pairwise import cosine_similarity


class RecognitionService:
    def recognize(self, query_embedding: np.ndarray, enrolled_records: list):
        """
        enrolled_records = [
            {
                "student_id": 1,
                "student_name": "Namith",
                "embedding_path": "app/uploads/students/1/embeddings/ear_1.npy"
            },
            ...
        ]
        """

        if not enrolled_records:
            return {
                "student_id": None,
                "student_name": None,
                "confidence": 0.0,
                "status": "unknown",
                "top_candidates": []
            }

        grouped = defaultdict(list)

        for record in enrolled_records:
            if not os.path.exists(record["embedding_path"]):
                continue

            enrolled_embedding = np.load(record["embedding_path"])
            score = cosine_similarity(
                query_embedding.reshape(1, -1),
                enrolled_embedding.reshape(1, -1)
            )[0][0]

            key = (record["student_id"], record["student_name"])
            grouped[key].append(float(score))

        if not grouped:
            return {
                "student_id": None,
                "student_name": None,
                "confidence": 0.0,
                "status": "unknown",
                "top_candidates": []
            }

        student_scores = []

        for (student_id, student_name), scores in grouped.items():
            scores = sorted(scores, reverse=True)
            best_similarity = scores[0]
            avg_top3_similarity = float(np.mean(scores[:3]))

            final_score = max(best_similarity, avg_top3_similarity)

            student_scores.append({
                "student_id": student_id,
                "student_name": student_name,
                "best_similarity": best_similarity,
                "avg_top3_similarity": avg_top3_similarity,
                "final_score": final_score
            })

        student_scores.sort(key=lambda x: x["final_score"], reverse=True)

        best_match = student_scores[0]
        best_score = best_match["final_score"]

        if best_score >= 0.85:
            status = "marked"
        elif best_score >= 0.80:
            status = "review"
        else:
            status = "unknown"

        if status == "unknown":
            matched_student_id = None
            matched_student_name = None
        else:
            matched_student_id = best_match["student_id"]
            matched_student_name = best_match["student_name"]

        return {
            "student_id": matched_student_id,
            "student_name": matched_student_name,
            "confidence": float(best_score),
            "status": status,
            "top_candidates": student_scores[:3]
        }