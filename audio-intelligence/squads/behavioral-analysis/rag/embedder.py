"""
Embedder module for generating vector embeddings using HuggingFace Sentence Transformers.

This module provides efficient embedding generation with:
- Lazy model loading
- Batch processing for performance
- Embedding caching
- Device management (CPU/GPU)
- Error handling for edge cases
"""

import logging
import hashlib
from typing import List, Dict, Optional, Tuple, Union
import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    raise ImportError(
        "sentence-transformers not found. "
        "Install with: pip install sentence-transformers"
    )

logger = logging.getLogger(__name__)


class Embedder:
    """
    Generates vector embeddings using HuggingFace Sentence Transformers.

    Features:
    - Multi-language support (including Portuguese)
    - Lazy model loading
    - Batch processing for efficiency
    - Optional caching of embeddings
    - Automatic device selection
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        cache_embeddings: bool = True,
        device: Optional[str] = None,
    ):
        """
        Initialize the Embedder.

        Args:
            model_name: HuggingFace model identifier
            cache_embeddings: Whether to cache computed embeddings
            device: Device to use ("cpu", "cuda", "mps", or None for auto-detect)
        """
        self.model_name = model_name
        self.cache_embeddings = cache_embeddings
        self.device = device or self._auto_detect_device()
        self.model = None
        self.embedding_cache: Dict[str, np.ndarray] = {}

        logger.info(f"Embedder initialized with model: {model_name}")
        logger.info(f"Device: {self.device}")

    def _auto_detect_device(self) -> str:
        """Auto-detect best available device."""
        try:
            import torch
            if torch.cuda.is_available():
                return "cuda"
            elif torch.backends.mps.is_available():
                return "mps"
        except ImportError:
            pass
        return "cpu"

    def _load_model(self) -> None:
        """Lazy load the model on first use."""
        if self.model is None:
            logger.info(f"Loading model: {self.model_name}")
            try:
                self.model = SentenceTransformer(self.model_name, device=self.device)
                logger.info(f"Model loaded successfully. Embedding dimension: {self.model.get_sentence_embedding_dimension()}")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                raise

    def _get_cache_key(self, text: str) -> str:
        """Generate a cache key for text."""
        return hashlib.md5(text.encode()).hexdigest()

    def embed_text(self, text: str) -> np.ndarray:
        """
        Embed a single text string.

        Args:
            text: Text to embed

        Returns:
            numpy array of shape (384,) or model's embedding dimension

        Raises:
            ValueError: If text is empty
        """
        if not text or not isinstance(text, str):
            raise ValueError("Input text must be a non-empty string")

        text = text.strip()
        if not text:
            raise ValueError("Input text cannot be empty after stripping")

        # Check cache
        if self.cache_embeddings:
            cache_key = self._get_cache_key(text)
            if cache_key in self.embedding_cache:
                return self.embedding_cache[cache_key]

        # Load model if needed
        if self.model is None:
            self._load_model()

        try:
            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                show_progress_bar=False,
            )

            # Cache the result
            if self.cache_embeddings:
                self.embedding_cache[cache_key] = embedding

            return embedding

        except Exception as e:
            logger.error(f"Error embedding text: {e}")
            raise

    def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = False,
    ) -> np.ndarray:
        """
        Embed multiple texts efficiently.

        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            show_progress: Show progress bar

        Returns:
            numpy array of shape (len(texts), embedding_dim)

        Raises:
            ValueError: If texts list is empty or contains invalid items
        """
        if not texts:
            raise ValueError("Texts list cannot be empty")

        # Filter out empty texts and validate
        valid_texts = []
        text_map = {}  # Track which texts are valid

        for i, text in enumerate(texts):
            if isinstance(text, str) and text.strip():
                valid_text = text.strip()
                valid_texts.append(valid_text)
                text_map[len(valid_texts) - 1] = i
            else:
                logger.warning(f"Skipping invalid text at index {i}")

        if not valid_texts:
            raise ValueError("No valid texts found in batch")

        # Check cache first
        uncached_texts = []
        uncached_indices = []
        embeddings_dict = {}

        if self.cache_embeddings:
            for idx, text in enumerate(valid_texts):
                cache_key = self._get_cache_key(text)
                if cache_key in self.embedding_cache:
                    embeddings_dict[idx] = self.embedding_cache[cache_key]
                else:
                    uncached_texts.append(text)
                    uncached_indices.append(idx)
        else:
            uncached_texts = valid_texts
            uncached_indices = list(range(len(valid_texts)))

        # Embed uncached texts
        if uncached_texts:
            if self.model is None:
                self._load_model()

            try:
                batch_embeddings = self.model.encode(
                    uncached_texts,
                    batch_size=batch_size,
                    convert_to_numpy=True,
                    show_progress_bar=show_progress,
                )

                # Store in cache
                for idx, embedding in zip(uncached_indices, batch_embeddings):
                    embeddings_dict[idx] = embedding

                    if self.cache_embeddings:
                        cache_key = self._get_cache_key(valid_texts[idx])
                        self.embedding_cache[cache_key] = embedding

            except Exception as e:
                logger.error(f"Error embedding batch: {e}")
                raise

        # Reconstruct embeddings in original order
        embeddings = np.array([
            embeddings_dict[i] for i in range(len(valid_texts))
        ])

        return embeddings

    def embed_chunks(
        self,
        chunks: List[Dict],
        batch_size: int = 32,
    ) -> List[Tuple[Dict, np.ndarray]]:
        """
        Embed a list of chunk dictionaries.

        Args:
            chunks: List of chunk dicts with 'text' key
            batch_size: Batch size for processing

        Returns:
            List of (chunk, embedding) tuples

        Raises:
            ValueError: If chunks format is invalid
        """
        if not chunks:
            raise ValueError("Chunks list cannot be empty")

        # Extract texts
        texts = []
        valid_indices = []

        for idx, chunk in enumerate(chunks):
            if isinstance(chunk, dict) and "text" in chunk:
                text = chunk["text"]
                if isinstance(text, str) and text.strip():
                    texts.append(text)
                    valid_indices.append(idx)
            else:
                logger.warning(f"Invalid chunk format at index {idx}")

        if not texts:
            raise ValueError("No valid chunks with 'text' key found")

        # Embed texts
        embeddings = self.embed_batch(texts, batch_size=batch_size)

        # Pair chunks with embeddings
        result = []
        for valid_idx, embedding in zip(valid_indices, embeddings):
            result.append((chunks[valid_idx], embedding))

        return result

    def get_embedding_dimension(self) -> int:
        """
        Get the embedding dimension.

        Returns:
            Dimension of embeddings (e.g., 384 for all-MiniLM-L6-v2)
        """
        if self.model is None:
            self._load_model()

        return self.model.get_sentence_embedding_dimension()

    def clear_cache(self) -> None:
        """Clear the embedding cache."""
        self.embedding_cache.clear()
        logger.info("Embedding cache cleared")

    def get_cache_size(self) -> int:
        """Get the number of cached embeddings."""
        return len(self.embedding_cache)

    def unload_model(self) -> None:
        """Unload the model to free memory."""
        if self.model is not None:
            del self.model
            self.model = None
            logger.info("Model unloaded")
