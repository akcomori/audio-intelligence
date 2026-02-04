"""
RAG Pipeline orchestration module.

This module provides:
- End-to-end RAG workflow
- Context augmentation
- Prompt preparation
- Pipeline configuration management
"""

import logging
import os
import yaml
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

from .embedder import Embedder
from .chunker import TextChunker
from .vector_store import VectorStore
from .retriever import Retriever
from .memory_manager import PersonMemory

logger = logging.getLogger(__name__)


class RAGPipeline:
    """
    Orchestrates the complete RAG workflow.

    Workflow:
    1. Load/create person's vector store
    2. Chunk new documents
    3. Generate embeddings
    4. Index in vector store
    5. Retrieve relevant context
    6. Augment user queries with context
    7. Format for language model
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize RAGPipeline.

        Args:
            config_path: Path to YAML configuration file

        Raises:
            FileNotFoundError: If config file not found
        """
        self.config = self._load_config(config_path)
        self._initialize_components()

        logger.info("RAGPipeline initialized")

    def _load_config(self, config_path: Optional[str]) -> Dict:
        """Load configuration from file or use defaults."""
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                    config = yaml.safe_load(f)
                    logger.info(f"Loaded config from {config_path}")
                    return config
            except Exception as e:
                logger.warning(f"Error loading config from {config_path}: {e}")

        # Default configuration
        return {
            "embedding": {
                "model": "sentence-transformers/all-MiniLM-L6-v2",
                "dimension": 384,
                "batch_size": 32,
                "device": "cpu",
            },
            "chunking": {
                "chunk_size": 300,
                "overlap": 100,
                "sentence_aware": True,
            },
            "retrieval": {
                "k": 5,
                "similarity_threshold": 0.5,
                "recency_weight": 0.3,
            },
            "storage": {
                "path": "data/vector-stores/",
                "format": "faiss",
                "persist": True,
            },
            "performance": {
                "cache_embeddings": True,
                "batch_process": True,
                "max_memory_mb": 2048,
            },
        }

    def _initialize_components(self) -> None:
        """Initialize RAG components."""
        try:
            # Initialize embedder
            embedding_config = self.config.get("embedding", {})
            self.embedder = Embedder(
                model_name=embedding_config.get(
                    "model",
                    "sentence-transformers/all-MiniLM-L6-v2"
                ),
                cache_embeddings=self.config.get("performance", {}).get(
                    "cache_embeddings", True
                ),
                device=embedding_config.get("device", "cpu"),
            )

            # Initialize chunker
            chunking_config = self.config.get("chunking", {})
            self.chunker = TextChunker(
                chunk_size=chunking_config.get("chunk_size", 300),
                overlap=chunking_config.get("overlap", 100),
                sentence_aware=chunking_config.get("sentence_aware", True),
            )

            # Initialize vector store
            storage_config = self.config.get("storage", {})
            self.vector_store = VectorStore(
                embeddings_dim=embedding_config.get("dimension", 384),
                index_type="flat_l2",
            )

            # Initialize retriever
            retrieval_config = self.config.get("retrieval", {})
            self.retriever = Retriever(
                vector_store=self.vector_store,
                embedder=self.embedder,
                k=retrieval_config.get("k", 5),
                similarity_threshold=retrieval_config.get("similarity_threshold", 0.5),
                recency_weight=retrieval_config.get("recency_weight", 0.3),
            )

            # Initialize memory stores
            self.memory_stores: Dict[str, PersonMemory] = {}

            logger.info("RAG components initialized successfully")

        except Exception as e:
            logger.error(f"Error initializing RAG components: {e}")
            raise

    def ingest_documents(
        self,
        person_id: str,
        documents: Dict[str, str],
        force_re_index: bool = False,
    ) -> Dict[str, Any]:
        """
        Ingest documents for a person.

        Args:
            person_id: Person identifier
            documents: Dictionary with document types as keys and content as values
                      Expected keys: transcription, analysis, profile
            force_re_index: Force re-indexing even if person exists

        Returns:
            Dictionary with ingestion statistics

        Raises:
            ValueError: If person_id or documents are invalid
        """
        if not person_id:
            raise ValueError("person_id cannot be empty")

        if not documents or not isinstance(documents, dict):
            raise ValueError("documents must be a non-empty dictionary")

        try:
            # Create or get person's vector store
            if force_re_index and person_id in self.vector_store.indices:
                self.vector_store.delete_person(person_id)

            if person_id not in self.vector_store.indices:
                self.vector_store.create_person_store(person_id)

            # Initialize person memory
            if person_id not in self.memory_stores:
                self.memory_stores[person_id] = PersonMemory(person_id)

            stats = {
                "person_id": person_id,
                "timestamp": datetime.now().isoformat(),
                "documents_processed": 0,
                "chunks_created": 0,
                "chunks_indexed": 0,
            }

            # Process each document type
            for doc_type, content in documents.items():
                if not content or not isinstance(content, str):
                    logger.warning(f"Skipping empty/invalid {doc_type}")
                    continue

                # Chunk based on type
                if doc_type == "transcription":
                    chunks = self.chunker.chunk_text(
                        content, source="transcription", person_id=person_id
                    )
                elif doc_type == "analysis":
                    # Try to parse as JSON, otherwise treat as string
                    try:
                        analysis_dict = json.loads(content)
                        chunks = self.chunker.chunk_analysis(
                            analysis_dict, person_id=person_id
                        )
                    except json.JSONDecodeError:
                        chunks = self.chunker.chunk_text(
                            content, source="analysis", person_id=person_id
                        )
                elif doc_type == "profile":
                    # Try to parse as YAML/JSON, otherwise treat as string
                    try:
                        profile_dict = yaml.safe_load(content)
                        if isinstance(profile_dict, dict):
                            chunks = self.chunker.chunk_profile(
                                profile_dict, person_id=person_id
                            )
                        else:
                            chunks = self.chunker.chunk_text(
                                content, source="profile", person_id=person_id
                            )
                    except yaml.YAMLError:
                        chunks = self.chunker.chunk_text(
                            content, source="profile", person_id=person_id
                        )
                else:
                    chunks = self.chunker.chunk_text(
                        content, source=doc_type, person_id=person_id
                    )

                if chunks:
                    # Generate embeddings
                    chunk_embeddings = self.embedder.embed_batch(
                        [chunk["text"] for chunk in chunks],
                        batch_size=self.config.get("embedding", {}).get("batch_size", 32),
                    )

                    # Add to vector store
                    self.vector_store.add_documents(
                        person_id, chunks, chunk_embeddings
                    )

                    stats["documents_processed"] += 1
                    stats["chunks_created"] += len(chunks)
                    stats["chunks_indexed"] += len(chunks)

            # Persist if configured
            if self.config.get("storage", {}).get("persist", True):
                storage_path = self.config.get("storage", {}).get("path", "data/vector-stores/")
                self._save_store(person_id, storage_path)

            logger.info(f"Ingested documents for {person_id}: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Error ingesting documents for {person_id}: {e}")
            raise

    def prepare_context(
        self,
        person_id: str,
        query: str,
        k: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Prepare augmented context for a query.

        Args:
            person_id: Person identifier
            query: User query or current analysis
            k: Number of results to retrieve

        Returns:
            Dictionary with context and metadata

        Raises:
            KeyError: If person not found
            ValueError: If query is empty
        """
        if person_id not in self.vector_store.indices:
            raise KeyError(f"No vector store found for {person_id}")

        if not query or not isinstance(query, str):
            raise ValueError("Query must be non-empty string")

        try:
            k = k or self.config.get("retrieval", {}).get("k", 5)

            # Retrieve relevant context
            results = self.retriever.retrieve_context(person_id, query, k=k)

            # Format context
            context = {
                "person_id": person_id,
                "query": query,
                "timestamp": datetime.now().isoformat(),
                "retrieved_chunks": len(results),
                "context_text": self._format_context(results),
                "detailed_results": results,
            }

            return context

        except Exception as e:
            logger.error(f"Error preparing context for {person_id}: {e}")
            raise

    def retrieve_and_augment(
        self,
        person_id: str,
        analysis: Dict,
    ) -> Dict[str, Any]:
        """
        Retrieve context and augment analysis.

        Args:
            person_id: Person identifier
            analysis: Current analysis dictionary

        Returns:
            Augmented analysis with context

        Raises:
            KeyError: If person not found
        """
        if person_id not in self.vector_store.indices:
            raise KeyError(f"No vector store found for {person_id}")

        try:
            # Extract query from analysis
            query = analysis.get("summary", analysis.get("analysis", ""))

            if not query:
                query = json.dumps(analysis)[:500]

            # Get context
            context_data = self.prepare_context(person_id, query)

            # Augment analysis
            augmented = analysis.copy()
            augmented["historical_context"] = {
                "retrieved_chunks": context_data["retrieved_chunks"],
                "context_summary": context_data["context_text"],
                "sources": [
                    {
                        "chunk_id": r["chunk_id"],
                        "source": r["source"],
                        "similarity": r["similarity"],
                    }
                    for r in context_data["detailed_results"]
                ],
            }

            return augmented

        except Exception as e:
            logger.error(f"Error retrieving and augmenting for {person_id}: {e}")
            raise

    def _format_context(self, results: List[Dict]) -> str:
        """Format retrieved results as context text."""
        if not results:
            return "No historical context found."

        formatted = []
        for i, result in enumerate(results, 1):
            text = result.get("text", "")
            source = result.get("source", "unknown")
            similarity = result.get("similarity", 0)

            formatted.append(
                f"[{i}] ({source}, similarity: {similarity:.2f})\n{text}"
            )

        return "\n\n".join(formatted)

    def generate_rag_prompt(
        self,
        person_id: str,
        user_query: str,
        system_role: str = "behavioral_analyst",
    ) -> str:
        """
        Generate a RAG-augmented prompt for the LLM.

        Args:
            person_id: Person identifier
            user_query: User's query or analysis request
            system_role: Role for the system prompt

        Returns:
            Complete augmented prompt

        Raises:
            KeyError: If person not found
        """
        if person_id not in self.vector_store.indices:
            raise KeyError(f"No vector store found for {person_id}")

        try:
            # Get context
            context_data = self.prepare_context(person_id, user_query)

            # Build prompt
            prompt = f"""# Behavioral Analysis Request

## Person Profile
Person ID: {person_id}
Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Historical Context
{context_data['context_text']}

## Current Analysis Request
{user_query}

## Instructions
- Consider the historical context when providing analysis
- Reference relevant past insights where applicable
- Maintain consistency with established patterns
- Provide specific, actionable recommendations based on all available information
"""

            return prompt

        except Exception as e:
            logger.error(f"Error generating RAG prompt for {person_id}: {e}")
            raise

    def _save_store(self, person_id: str, storage_path: str) -> None:
        """Save vector store to disk."""
        try:
            os.makedirs(storage_path, exist_ok=True)
            person_path = os.path.join(storage_path, person_id)
            self.vector_store.save(person_path)
            logger.info(f"Saved vector store for {person_id} to {person_path}")
        except Exception as e:
            logger.error(f"Error saving vector store: {e}")

    def load_person_store(self, person_id: str, storage_path: Optional[str] = None) -> bool:
        """
        Load a person's vector store from disk.

        Args:
            person_id: Person identifier
            storage_path: Path to storage directory

        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            storage_path = storage_path or self.config.get("storage", {}).get("path", "data/vector-stores/")
            person_path = os.path.join(storage_path, person_id)

            if not os.path.exists(person_path):
                logger.warning(f"No stored data found for {person_id}")
                return False

            self.vector_store.load(person_path)
            logger.info(f"Loaded vector store for {person_id}")
            return True

        except Exception as e:
            logger.error(f"Error loading vector store for {person_id}: {e}")
            return False

    def get_pipeline_stats(self, person_id: Optional[str] = None) -> Dict:
        """
        Get pipeline statistics.

        Args:
            person_id: If specified, get stats for one person

        Returns:
            Statistics dictionary
        """
        if person_id:
            try:
                return {
                    "person_id": person_id,
                    "vector_store_stats": self.vector_store.get_person_stats(person_id),
                    "retriever_stats": self.retriever.get_retrieval_stats(person_id),
                    "embedder_cache_size": self.embedder.get_cache_size(),
                }
            except Exception as e:
                logger.error(f"Error getting stats for {person_id}: {e}")
                return {}
        else:
            return {
                "persons_in_store": self.vector_store.list_persons(),
                "total_persons": len(self.vector_store.indices),
                "embedder_cache_size": self.embedder.get_cache_size(),
                "config": self.config,
            }
