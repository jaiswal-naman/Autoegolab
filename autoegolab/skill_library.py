from db.lance_client import LanceDBClient
import numpy as np

class SkillLibrary:
    def __init__(self):
        self.lance_client = LanceDBClient()

    def search_skills(self, query: str, limit: int = 5):
        # MOCK Text Embedding generation
        # In production this would use an embedding model like sentence-transformers
        # e.g. embedding = model.encode(query)
        mock_embedding = np.random.rand(384).astype(np.float32).tolist()

        # We need to make sure the table has been initialized / has data
        try:
            results = self.lance_client.search(mock_embedding, limit=limit)

            formatted_results = []
            for r in results:
                formatted_results.append({
                    "skill_name": r["skill_name"],
                    "task": r["task"],
                    "category": r["category"],
                    "source_video": r["source_video"],
                    "confidence": r["confidence"],
                })
            return formatted_results
        except Exception as e:
            print(f"Skill library search failed: {e}")
            return []
