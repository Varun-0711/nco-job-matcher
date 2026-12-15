"""
Semantic search model for NCO job matching using sentence transformers
"""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer
import faiss
from typing import List, Tuple, Dict
import pickle
import os


class NCOSemanticMatcher:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self.index = None
        self.job_data = []
        self.embeddings = None

    def load_model(self):
        """Load the sentence transformer model"""
        try:
            self.model = SentenceTransformer(self.model_name)
            print(f"Loaded model: {self.model_name}")
        except Exception as e:
            print(f"Error loading model: {e}")
            # Fallback to a simpler approach if model loading fails
            self.model = None

    def prepare_data(self, job_data: Dict):
        """Prepare job data for semantic search using input data"""
        self.job_data = []

        # Validate input
        if not job_data:
            raise ValueError("Input data is empty or None")

        # Add data as source of truth
        for nco_code, data in job_data.items():
            # Validate required fields
            if not data.get('job_title'):
                print(f"Warning: NCO code {nco_code} missing job title, skipping")
                continue
                
            self.job_data.append({
                'nco_code': nco_code,
                'job_title': data['job_title'],
                'description': data.get('description', data['job_title']),  # Fallback to title if no description
                'source': 'TXT',
                'group_code': data.get('group_code', ''),
                'group_title': data.get('group_title', '')
            })

        if not self.job_data:
            raise ValueError("No valid job entries found in provided data")

        print(f"Prepared {len(self.job_data)} job entries for matching")

    def create_embeddings(self):
        """Create embeddings for all job data"""
        if not self.model:
            print("Model not loaded, using fallback matching")
            return

        if not self.job_data:
            print("No job data prepared")
            return

        # Combine title and description for better matching
        texts = []
        for job in self.job_data:
            combined_text = f"{job['job_title']} {job['description']}"
            texts.append(combined_text)

        try:
            self.embeddings = self.model.encode(texts)
            print(f"Created embeddings: {self.embeddings.shape}")

            # Create FAISS index for efficient similarity search
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity

            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(self.embeddings)
            self.index.add(self.embeddings)

            print("Created FAISS index for fast search")
        except Exception as e:
            print(f"Error creating embeddings: {e}")
            self.embeddings = None

    def prepare_keywords(self):
        self.vectorizer = TfidfVectorizer(stop_words="english", sublinear_tf=True,
                                          dtype=np.float32)
        titles = [job["job_title"] for job in self.job_data]
        descriptions = [job["description"] for job in self.job_data]
        self.vectorizer.fit(titles + descriptions)
        self.keywords = self.vectorizer.transform(descriptions)
        self.title_terms = self.vectorizer.transform(titles)
        # Shared character sequences match inflections such as "repair" and "repairing".
        self.chars = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                     min_df=2, sublinear_tf=True, dtype=np.float32)
        self.fragments = self.chars.fit_transform(descriptions)

    def search_batch(self, queries, top_k=5, semantic_weight=0.45, rerank=True):
        """Blend normalized encoder and TF-IDF similarities, not probabilities."""
        if not hasattr(self, "keywords"):
            self.prepare_keywords()
        if self.index.ntotal != len(self.job_data):
            raise ValueError("Index and occupation catalog are out of sync")
        vectors = self.model.encode(queries, normalize_embeddings=True)
        # Score the complete small catalog so strong lexical matches can enter the top k.
        scores, ids = self.index.search(vectors, len(self.job_data))
        terms = self.vectorizer.transform(queries)
        titles = (terms @ self.title_terms.T).toarray()
        words = (terms @ self.keywords.T).toarray()
        fragments = (self.chars.transform(queries) @ self.fragments.T).toarray()
        # Short title lookups carry more title evidence than descriptions of duties.
        title_weight = np.array([0.55 if len(q.split()) <= 4 else 0.05
                                 for q in queries])[:, None]
        lexical = title_weight * titles + (1 - title_weight) * (0.5 * words + 0.5 * fragments)
        batches = []
        for query, dense, indices, words in zip(queries, scores, ids, lexical):
            combined = semantic_weight * dense + (1 - semantic_weight) * words[indices]
            limit = max(20, top_k) if rerank and hasattr(self, "reranker") else top_k
            order = np.argsort(-combined)[:limit] if query.strip() else []
            batches.append([
                dict(self.job_data[indices[i]], similarity_score=float(combined[i]), rank=rank)
                for rank, i in enumerate(order, 1)
            ])
        if rerank and hasattr(self, "reranker"):
            return self.rerank(queries, batches, top_k)
        return batches

    def rerank(self, queries, batches, top_k=5):
        """Score each query and candidate jointly, retaining retrieval evidence."""
        import torch
        pairs = [(query, job["job_title"] + ". " + job["description"])
                 for query, jobs in zip(queries, batches) for job in jobs]
        if not pairs:
            return batches
        logits = self.reranker.predict(pairs, batch_size=16, show_progress_bar=False,
                                        activation_fn=torch.nn.Identity())
        scores = iter(np.asarray(logits).reshape(-1))
        results = []
        for jobs in batches:
            ranked = []
            for job in jobs:
                # Scale raw relevance logits before combining with cosine similarity.
                relevance = float(1 / (1 + np.exp(-float(next(scores)) / 4)))
                score = 0.55 * relevance + 0.45 * job["similarity_score"]
                ranked.append(dict(job, similarity_score=score))
            ranked.sort(key=lambda job: job["similarity_score"], reverse=True)
            results.append([dict(job, rank=i) for i, job in enumerate(ranked[:top_k], 1)])
        return results

    def search_similar_jobs(self, query: str, top_k: int = 5) -> List[Dict]:
        if self.model is None or self.index is None:
            return self._fallback_search(query, top_k)
        return self.search_batch([query], top_k)[0]

    def _fallback_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Fallback search using simple text matching"""
        if not self.job_data:
            return []

        query_lower = query.lower()
        scored_jobs = []

        for job in self.job_data:
            title_lower = job['job_title'].lower()
            desc_lower = job['description'].lower()

            # Simple scoring based on keyword matches
            score = 0
            query_words = query_lower.split()

            for word in query_words:
                if word in title_lower:
                    score += 2  # Title matches are weighted more
                if word in desc_lower:
                    score += 1

            if score > 0:
                job_with_score = job.copy()
                job_with_score['similarity_score'] = score
                scored_jobs.append(job_with_score)

        # Sort by score and return top_k
        scored_jobs.sort(key=lambda x: x['similarity_score'], reverse=True)

        for i, job in enumerate(scored_jobs[:top_k]):
            job['rank'] = i + 1

        return scored_jobs[:top_k]

    def save_model_data(self, filepath: str):
        """Legacy method - save using new format to index_cache"""
        # Extract directory from filepath or use default
        directory = os.path.dirname(filepath)
        if not directory:
            directory = "models/index_cache"
        return self.save_index(directory)

    def save_index(self, directory: str = "models/index_cache"):
        """Save embeddings and FAISS index to disk"""
        if not os.path.exists(directory):
            os.makedirs(directory)
            
        if self.embeddings is not None and self.job_data:
            # Save job data
            with open(os.path.join(directory, "job_data.pkl"), "wb") as f:
                pickle.dump(self.job_data, f)
                
            # Save embeddings
            with open(os.path.join(directory, "embeddings.pkl"), "wb") as f:
                pickle.dump(self.embeddings, f)
                
            # Save FAISS index
            if self.index:
                faiss.write_index(self.index, os.path.join(directory, "faiss.index"))
                
            print(f"Saved index and data to {directory}")
            return True
        return False

    def load_index(self, directory: str = "models/index_cache"):
        """Load embeddings and FAISS index from disk"""
        try:
            if not os.path.exists(os.path.join(directory, "job_data.pkl")):
                return False
                
            print(f"Loading cached index from {directory}...")
            
            # Load job data
            with open(os.path.join(directory, "job_data.pkl"), "rb") as f:
                self.job_data = pickle.load(f)
                
            # Load embeddings
            with open(os.path.join(directory, "embeddings.pkl"), "rb") as f:
                self.embeddings = pickle.load(f)
                
            # Load FAISS index
            index_path = os.path.join(directory, "faiss.index")
            if os.path.exists(index_path):
                self.index = faiss.read_index(index_path)
            else:
                # Recreate index if missing
                print("FAISS index file missing, recreating from embeddings...")
                dimension = self.embeddings.shape[1]
                self.index = faiss.IndexFlatIP(dimension)
                faiss.normalize_L2(self.embeddings)
                self.index.add(self.embeddings)
                
            print(f"Successfully loaded {len(self.job_data)} jobs from cache")
            return True
            
        except Exception as e:
            print(f"Error loading cached index: {e}")
            return False

    def load_model_data(self, filepath: str):
        """Legacy method - kept for backward compatibility"""
        return self.load_index()

    def fine_tune_with_feedback(self, query: str, selected_job_idx: int):
        """Basic feedback mechanism for model improvement"""
        # This is a placeholder for future fine-tuning capabilities
        # In a full implementation, this would collect feedback and retrain
        print(f"Feedback recorded: Query '{query}' -> Job index {selected_job_idx}")

        # Could implement techniques like:
        # - Hard negative mining
        # - Contrastive learning
        # - User feedback-based reranking
        pass
