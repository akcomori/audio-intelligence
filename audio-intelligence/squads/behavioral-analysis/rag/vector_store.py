"""
Vector store management using FAISS.

This module provides:
- Per-person vector indices
- Efficient semantic search
- Metadata tracking
- Persistence (save/load)
- Memory-efficient indexing
"""

import logging
import os
import pickle
import json
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import numpy as np

try:
    import faiss
except ImportError:
    raise ImportError(
        "faiss-cpu not found. Install with: pip install faiss-cpu"
    )

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Manages FAISS vector indices for person profiles.

    Features:
    - Per-person vector indices
    - Automatic index management
    - Metadata tracking
    - Efficient similarity search
    - Persistence to disk
    """

    def __init__(
        self,
        embeddings_dim: int = 384,
        index_type: str = "flat_l2",
        use_gpu: bool = False,
    ):
        """
        Initialize the VectorStore.

        Args:
            embeddings_dim: Dimension of embeddings
            index_type: Type of FAISS index (flat_l2, hnsw)
            use_gpu: Whether to use GPU (if available)
        """
        self.embeddings_dim = embeddings_dim
        self.index_type = index_type
        self.use_gpu = use_gpu

        # Store indices per person
        self.indices: Dict[str, faiss.IndexFlatL2] = {}
        self.metadata: Dict[str, List[Dict]] = {}
        self.chunk_embeddings: Dict[str, np.ndarray] = {}

        logger.info(
            f"VectorStore initialized: dim={embeddings_dim}, "
            f"index_type={index_type}, use_gpu={use_gpu}"
        )

    def create_person_store(self, person_id: str) -> None:
        """
        Create a new vector index for a person.

        Args:
            person_id: Unique person identifier

        Raises:
            ValueError: If person_id is empty
        """
        if not person_id or not isinstance(person_id, str):
            raise ValueError("person_id must be a non-empty string")

        if person_id in self.indices:
            logger.warning(f"Index for person {person_id} already exists")
            return

        try:
            # Create appropriate index type
            if self.index_type == "flat_l2":
                index = faiss.IndexFlatL2(self.embeddings_dim)
            elif self.index_type == "hnsw":
                index = faiss.IndexHNSWFlat(self.embeddings_dim, 32)
            else:
                logger.warning(f"Unknown index type {self.index_type}, using flat_l2")
                index = faiss.IndexFlatL2(self.embeddings_dim)

            # Use GPU if requested
            if self.use_gpu:
                try:
                    res = faiss.StandardGpuResources()
                    index = faiss.index_cpu_to_gpu(res, 0, index)
                except Exception as e:
                    logger.warning(f"GPU not available, using CPU: {e}")

            self.indices[person_id] = index
            self.metadata[person_id] = []
            self.chunk_embeddings[person_id] = np.empty(
                (0, self.embeddings_dim), dtype=np.float32
            )

            logger.info(f"Created vector store for person: {person_id}")

        except Exception as e:
            logger.error(f"Error creating person store for {person_id}: {e}")
            raise

    def add_documents(
        self,
        person_id: str,
        chunks: List[Dict],
        embeddings: np.ndarray,
    ) -> None:
        """
        Add documents (chunks + embeddings) to a person's store.

        Args:
            person_id: Person identifier
            chunks: List of chunk dictionaries
            embeddings: Array of shape (len(chunks), embedding_dim)

        Raises:
            ValueError: If inputs are invalid
            KeyError: If person store doesn't exist
        """
        if person_id not in self.indices:
            raise KeyError(f"No index found for person {person_id}")

        if len(chunks) != len(embeddings):
            raise ValueError(
                f"chunks and embeddings must have same length: "
                f"{len(chunks)} != {len(embeddings)}"
            )

        if embeddings.dtype != np.float32:
            embeddings = embeddings.astype(np.float32)

        if embeddings.shape[1] != self.embeddings_dim:
            raise ValueError(
                f"Embedding dimension mismatch: "
                f"{embeddings.shape[1]} != {self.embeddings_dim}"
            )

        try:
            # Add to FAISS index
            index = self.indices[person_id]
            index.add(embeddings)

            # Store metadata
            for i, chunk in enumerate(chunks):
                metadata_entry = {
                    "chunk_id": chunk.get("chunk_id", f"chunk_{i}"),
                    "text": chunk.get("text", ""),
                    "source": chunk.get("source", "unknown"),
                    "timestamp": chunk.get("timestamp", datetime.now().isoformat()),
                    "metadata": chunk.get("metadata", {}),
                    "embedding_index": len(self.metadata[person_id]),
                }
                self.metadata[person_id].append(metadata_entry)

            # Store embeddings for later use
            self.chunk_embeddings[person_id] = np.vstack([
                self.chunk_embeddings[person_id],
                embeddings,
            ])

            logger.info(
                f"Added {len(chunks)} documents to {person_id} "
                f"(total: {index.ntotal})"
            )

        except Exception as e:
            logger.error(f"Error adding documents for {person_id}: {e}")
            raise

    def search(
        self,
        person_id: str,
        query_embedding: np.ndarray,
        k: int = 5,
    ) -> List[Tuple[Dict, float]]:
        """
        Search for similar documents in a person's store.

        Args:
            person_id: Person identifier
            query_embedding: Query embedding (1D array of shape (embedding_dim,))
            k: Number of results to return

        Returns:
            List of (metadata, distance) tuples, sorted by similarity

        Raises:
            KeyError: If person store doesn't exist
            ValueError: If query embedding is invalid
        """
        if person_id not in self.indices:
            raise KeyError(f"No index found for person {person_id}")

        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        if query_embedding.dtype != np.float32:
            query_embedding = query_embedding.astype(np.float32)

        if query_embedding.shape[1] != self.embeddings_dim:
            raise ValueError(
                f"Query embedding dimension mismatch: "
                f"{query_embedding.shape[1]} != {self.embeddings_dim}"
            )

        try:
            index = self.indices[person_id]

            # Return empty if index is empty
            if index.ntotal == 0:
                return []

            # Ensure k doesn't exceed index size
            k = min(k, index.ntotal)

            # Search
            distances, indices = index.search(query_embedding, k)

            # Format results
            results = []
            for distance, idx in zip(distances[0], indices[0]):
                if idx >= 0 and idx < len(self.metadata[person_id]):
                    metadata = self.metadata[person_id][idx]
                    results.append((metadata, float(distance)))

            return results

        except Exception as e:
            logger.error(f"Error searching index for {person_id}: {e}")
            raise

    def delete_person(self, person_id: str) -> None:
        """
        Delete all data for a person.

        Args:
            person_id: Person identifier
        """
        if person_id in self.indices:
            del self.indices[person_id]
            del self.metadata[person_id]
            del self.chunk_embeddings[person_id]
            logger.info(f"Deleted store for person: {person_id}")

    def get_person_stats(self, person_id: str) -> Dict:
        """
        Get statistics about a person's store.

        Args:
            person_id: Person identifier

        Returns:
            Dictionary with statistics

        Raises:
            KeyError: If person store doesn't exist
        """
        if person_id not in self.indices:
            raise KeyError(f"No index found for person {person_id}")

        index = self.indices[person_id]
        metadata = self.metadata[person_id]

        # Calculate statistics
        sources = {}
        for entry in metadata:
            source = entry.get("source", "unknown")
            sources[source] = sources.get(source, 0) + 1

        return {
            "person_id": person_id,
            "total_documents": index.ntotal,
            "embedding_dimension": self.embeddings_dim,
            "sources": sources,
            "created_at": datetime.now().isoformat(),
        }

    def save(self, path: str) -> None:
        """
        Save the entire vector store to disk.

        Args:
            path: Directory path to save to

        Raises:
            OSError: If directory cannot be created
        """
        try:
            os.makedirs(path, exist_ok=True)

            # Save metadata and embeddings separately for each person
            for person_id in self.indices:
                person_dir = os.path.join(path, person_id)
                os.makedirs(person_dir, exist_ok=True)

                # Save FAISS index
                index_path = os.path.join(person_dir, "index.faiss")
                faiss.write_index(self.indices[person_id], index_path)

                # Save metadata
                metadata_path = os.path.join(person_dir, "metadata.json")
                with open(metadata_path, "w") as f:
                    json.dump(self.metadata[person_id], f, indent=2)

                # Save embeddings
                embeddings_path = os.path.join(person_dir, "embeddings.npy")
                np.save(embeddings_path, self.chunk_embeddings[person_id])

                logger.info(f"Saved store for {person_id} to {person_dir}")

            # Save configuration
            config_path = os.path.join(path, "config.json")
            config = {
                "embeddings_dim": self.embeddings_dim,
                "index_type": self.index_type,
                "use_gpu": self.use_gpu,
                "persons": list(self.indices.keys()),
            }
            with open(config_path, "w") as f:
                json.dump(config, f, indent=2)

            logger.info(f"Vector store saved to {path}")

        except Exception as e:
            logger.error(f"Error saving vector store to {path}: {e}")
            raise

    def load(self, path: str) -> None:
        """
        Load vector store from disk.

        Args:
            path: Directory path to load from

        Raises:
            OSError: If path doesn't exist or is invalid
        """
        if not os.path.exists(path):
            raise OSError(f"Path does not exist: {path}")

        try:
            # Load configuration
            config_path = os.path.join(path, "config.json")
            if os.path.exists(config_path):
                with open(config_path, "r") as f:
                    config = json.load(f)
                    self.embeddings_dim = config.get("embeddings_dim", 384)
                    self.index_type = config.get("index_type", "flat_l2")

            # Load each person's data
            for person_dir in os.listdir(path):
                person_path = os.path.join(path, person_dir)

                if not os.path.isdir(person_path) or person_dir == "config.json":
                    continue

                try:
                    # Load FAISS index
                    index_path = os.path.join(person_path, "index.faiss")
                    if os.path.exists(index_path):
                        self.indices[person_dir] = faiss.read_index(index_path)

                        # Load metadata
                        metadata_path = os.path.join(person_path, "metadata.json")
                        if os.path.exists(metadata_path):
                            with open(metadata_path, "r") as f:
                                self.metadata[person_dir] = json.load(f)

                        # Load embeddings
                        embeddings_path = os.path.join(person_path, "embeddings.npy")
                        if os.path.exists(embeddings_path):
                            self.chunk_embeddings[person_dir] = np.load(
                                embeddings_path
                            )

                        logger.info(f"Loaded store for {person_dir}")

                except Exception as e:
                    logger.error(f"Error loading store for {person_dir}: {e}")

            logger.info(f"Vector store loaded from {path}")

        except Exception as e:
            logger.error(f"Error loading vector store from {path}: {e}")
            raise

    def list_persons(self) -> List[str]:
        """Get list of all persons in the store."""
        return list(self.indices.keys())

    def clear(self) -> None:
        """Clear all data from the store."""
        self.indices.clear()
        self.metadata.clear()
        self.chunk_embeddings.clear()
        logger.info("Vector store cleared")
