"""
RAG System for Behavioral Analysis
Provides Retrieval Augmented Generation capabilities using FAISS + HuggingFace Sentence Transformers.

This module provides:
- Vector embeddings via HuggingFace Sentence Transformers
- FAISS-based semantic search
- Intelligent text chunking
- Person-specific memory management
- End-to-end RAG pipeline orchestration

All operations are 100% offline and local - no external API calls.
"""

from .embedder import Embedder
from .chunker import TextChunker
from .vector_store import VectorStore
from .retriever import Retriever
from .memory_manager import PersonMemory
from .rag_pipeline import RAGPipeline

__version__ = "1.0.0"
__all__ = [
    "Embedder",
    "TextChunker",
    "VectorStore",
    "Retriever",
    "PersonMemory",
    "RAGPipeline",
]
