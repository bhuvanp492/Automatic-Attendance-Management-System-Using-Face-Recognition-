import numpy as np
import faiss
from typing import List, Tuple, Optional, Dict
from sqlalchemy.orm import Session
from app.models.models import Embedding, Student
from app.core.security import decrypt_embedding
from app.core.config import settings

class FAISSIndexManager:
    """
    High-performance FAISS Vector Index Manager for sub-millisecond 512D face similarity lookup.
    """

    def __init__(self, dimension: int = 512):
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(self.dimension) # Inner product for cosine similarity (on L2 normalized vectors)
        self.student_id_map: List[int] = [] # Maps FAISS index row to Database Student ID
        self.is_built = False

    def build_index(self, db: Session):
        """
        Loads all student face embeddings from DB, decrypts AES-256 vectors, and updates FAISS index.
        """
        embeddings_db = db.query(Embedding).join(Student).filter(Student.is_active == True).all()
        
        self.index.reset()
        self.student_id_map = []
        
        vectors = []
        for record in embeddings_db:
            try:
                decrypted_vector = decrypt_embedding(record.encrypted_vector, dimension=record.vector_dimension)
                # Ensure L2 norm
                norm = np.linalg.norm(decrypted_vector)
                if norm > 0:
                    decrypted_vector = decrypted_vector / norm
                vectors.append(decrypted_vector)
                self.student_id_map.append(record.student_id)
            except Exception as e:
                print(f"Error decrypting embedding for student_id {record.student_id}: {e}")

        if len(vectors) > 0:
            matrix = np.array(vectors, dtype=np.float32)
            self.index.add(matrix)
            self.is_built = True
        else:
            self.is_built = False

    def search_similar_student(
        self, query_embedding: np.ndarray, threshold: float = 0.65
    ) -> Tuple[bool, Optional[int], float]:
        """
        Searches FAISS index for matching student vector above similarity threshold.
        Returns (is_match, student_id, confidence_score).
        """
        if not self.is_built or self.index.ntotal == 0:
            return False, None, 0.0

        query_vec = query_embedding.reshape(1, -1).astype(np.float32)
        norm = np.linalg.norm(query_vec)
        if norm > 0:
            query_vec = query_vec / norm

        # Search 1 nearest neighbor
        distances, indices = self.index.search(query_vec, k=1)
        
        confidence = float(distances[0][0])
        best_idx = indices[0][0]

        if best_idx != -1 and confidence >= threshold:
            student_id = self.student_id_map[best_idx]
            return True, student_id, confidence
        
        return False, None, confidence

faiss_manager = FAISSIndexManager()
