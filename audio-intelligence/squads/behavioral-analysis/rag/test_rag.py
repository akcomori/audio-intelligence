"""
Comprehensive test suite for RAG system.

Tests:
1. Embedder functionality
2. Text chunking
3. Vector store operations
4. Semantic retrieval
5. Person memory management
6. End-to-end pipeline
"""

import unittest
import logging
import tempfile
import os
import json
import numpy as np
from datetime import datetime

from embedder import Embedder
from chunker import TextChunker
from vector_store import VectorStore
from retriever import Retriever
from memory_manager import PersonMemory
from rag_pipeline import RAGPipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestEmbedder(unittest.TestCase):
    """Test Embedder functionality."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.embedder = Embedder(cache_embeddings=True)

    def test_embedding_dimension(self):
        """Test embedding dimension matches expected."""
        dim = self.embedder.get_embedding_dimension()
        self.assertEqual(dim, 384, "Embedding dimension should be 384")

    def test_embed_single_text(self):
        """Test embedding a single text."""
        text = "This is a test sentence."
        embedding = self.embedder.embed_text(text)

        self.assertIsInstance(embedding, np.ndarray)
        self.assertEqual(embedding.shape, (384,))
        self.assertTrue(np.all(np.isfinite(embedding)))

    def test_embed_batch(self):
        """Test batch embedding."""
        texts = [
            "First sentence.",
            "Second sentence.",
            "Third sentence.",
        ]
        embeddings = self.embedder.embed_batch(texts)

        self.assertEqual(embeddings.shape, (3, 384))
        self.assertEqual(embeddings.dtype, np.float32)

    def test_embed_chunks(self):
        """Test embedding chunks."""
        chunks = [
            {"text": "Chunk one"},
            {"text": "Chunk two"},
            {"text": "Chunk three"},
        ]
        results = self.embedder.embed_chunks(chunks)

        self.assertEqual(len(results), 3)
        for chunk, embedding in results:
            self.assertIsInstance(chunk, dict)
            self.assertEqual(embedding.shape, (384,))

    def test_caching(self):
        """Test embedding caching."""
        text = "Cache test sentence"
        cache_size_before = self.embedder.get_cache_size()

        self.embedder.embed_text(text)
        cache_size_after = self.embedder.get_cache_size()

        self.assertGreater(cache_size_after, cache_size_before)

    def test_invalid_input(self):
        """Test error handling for invalid input."""
        with self.assertRaises(ValueError):
            self.embedder.embed_text("")

        with self.assertRaises(ValueError):
            self.embedder.embed_batch([])


class TestTextChunker(unittest.TestCase):
    """Test TextChunker functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.chunker = TextChunker(chunk_size=300, overlap=100)

    def test_chunk_text(self):
        """Test text chunking."""
        text = (
            "This is the first sentence. This is the second sentence. "
            "This is the third sentence. " * 10
        )
        chunks = self.chunker.chunk_text(text)

        self.assertGreater(len(chunks), 0)
        for chunk in chunks:
            self.assertIn("text", chunk)
            self.assertIn("chunk_id", chunk)
            self.assertIn("source", chunk)

    def test_chunk_metadata(self):
        """Test chunk metadata."""
        text = "Test sentence for metadata."
        chunks = self.chunker.chunk_text(
            text,
            source="transcription",
            person_id="test_person",
            metadata={"session": "1"},
        )

        self.assertTrue(len(chunks) > 0)
        chunk = chunks[0]
        self.assertEqual(chunk["source"], "transcription")
        self.assertEqual(chunk["person_id"], "test_person")

    def test_chunk_analysis(self):
        """Test chunking analysis data."""
        analysis_data = {
            "analysis": "This is the main analysis text.",
            "insights": ["Insight 1", "Insight 2"],
            "patterns": {"pattern1": "value1"},
        }
        chunks = self.chunker.chunk_analysis(analysis_data)

        self.assertGreater(len(chunks), 0)

    def test_sentence_aware_chunking(self):
        """Test sentence-aware chunking."""
        text = "First sentence. Second sentence. Third sentence."
        chunks = self.chunker.chunk_text(text, source="test")

        # Each chunk should end with or contain a complete sentence
        for chunk in chunks:
            text_content = chunk["text"]
            # Should not end mid-word
            self.assertFalse(text_content.endswith(" "))


class TestVectorStore(unittest.TestCase):
    """Test VectorStore functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.vector_store = VectorStore(embeddings_dim=384)
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_create_person_store(self):
        """Test creating a person store."""
        self.vector_store.create_person_store("person_1")
        self.assertIn("person_1", self.vector_store.indices)

    def test_add_documents(self):
        """Test adding documents to store."""
        person_id = "person_1"
        self.vector_store.create_person_store(person_id)

        chunks = [
            {"text": "Chunk 1", "chunk_id": "c1", "source": "test"},
            {"text": "Chunk 2", "chunk_id": "c2", "source": "test"},
        ]
        embeddings = np.random.randn(2, 384).astype(np.float32)

        self.vector_store.add_documents(person_id, chunks, embeddings)

        index = self.vector_store.indices[person_id]
        self.assertEqual(index.ntotal, 2)

    def test_search(self):
        """Test searching the vector store."""
        person_id = "person_1"
        self.vector_store.create_person_store(person_id)

        chunks = [
            {"text": f"Chunk {i}", "chunk_id": f"c{i}", "source": "test"}
            for i in range(5)
        ]
        embeddings = np.random.randn(5, 384).astype(np.float32)
        self.vector_store.add_documents(person_id, chunks, embeddings)

        query_embedding = np.random.randn(384).astype(np.float32)
        results = self.vector_store.search(person_id, query_embedding, k=3)

        self.assertEqual(len(results), 3)
        for metadata, distance in results:
            self.assertIsInstance(distance, float)

    def test_delete_person(self):
        """Test deleting a person's store."""
        person_id = "person_1"
        self.vector_store.create_person_store(person_id)
        self.vector_store.delete_person(person_id)

        self.assertNotIn(person_id, self.vector_store.indices)

    def test_persistence(self):
        """Test save and load."""
        person_id = "person_1"
        self.vector_store.create_person_store(person_id)

        chunks = [
            {"text": "Test", "chunk_id": "c1", "source": "test"},
        ]
        embeddings = np.random.randn(1, 384).astype(np.float32)
        self.vector_store.add_documents(person_id, chunks, embeddings)

        # Save
        self.vector_store.save(self.temp_dir)
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir, person_id)))

        # Load
        new_store = VectorStore()
        new_store.load(self.temp_dir)
        self.assertIn(person_id, new_store.indices)


class TestRetriever(unittest.TestCase):
    """Test Retriever functionality."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.embedder = Embedder()
        cls.vector_store = VectorStore()
        cls.retriever = Retriever(
            vector_store=cls.vector_store,
            embedder=cls.embedder,
        )

    def setUp(self):
        """Set up for each test."""
        person_id = "test_person"
        self.vector_store.create_person_store(person_id)

        # Add some test data
        test_texts = [
            "The cat is sleeping on the mat.",
            "Dogs are loyal animals.",
            "Birds can fly in the sky.",
            "Fish swim in water.",
            "Elephants are large mammals.",
        ]

        chunks = [
            {"text": text, "chunk_id": f"c{i}", "source": "test"}
            for i, text in enumerate(test_texts)
        ]

        embeddings = self.embedder.embed_batch(test_texts)
        self.vector_store.add_documents(person_id, chunks, embeddings)

    def test_retrieve_context(self):
        """Test context retrieval."""
        results = self.retriever.retrieve_context(
            "test_person", "What about cats?", k=2
        )

        self.assertLessEqual(len(results), 2)
        for result in results:
            self.assertIn("text", result)
            self.assertIn("similarity", result)

    def test_retrieve_by_source(self):
        """Test retrieval by source."""
        results = self.retriever.retrieve_by_source("test_person", "test")

        self.assertGreater(len(results), 0)


class TestPersonMemory(unittest.TestCase):
    """Test PersonMemory functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.memory = PersonMemory("test_person")

    def test_initialization(self):
        """Test memory initialization."""
        self.assertEqual(self.memory.person_id, "test_person")
        self.assertEqual(len(self.memory.sessions), 0)
        self.assertEqual(len(self.memory.insights), 0)

    def test_add_session(self):
        """Test adding a session."""
        transcription = "This is test transcription."
        analysis = {"key": "value"}

        session_id = self.memory.add_session(
            "2026-02-03", transcription, analysis
        )

        self.assertIsNotNone(session_id)
        self.assertEqual(len(self.memory.sessions), 1)

    def test_get_sessions(self):
        """Test getting sessions."""
        self.memory.add_session(
            "2026-02-03", "Transcription 1", {"analysis": 1}
        )
        self.memory.add_session(
            "2026-02-02", "Transcription 2", {"analysis": 2}
        )

        sessions = self.memory.get_sessions(limit=10)
        self.assertEqual(len(sessions), 2)

    def test_add_insight(self):
        """Test adding insights."""
        insight_id = self.memory.add_insight("Test insight", category="behavior")

        self.assertIsNotNone(insight_id)
        self.assertEqual(len(self.memory.insights), 1)

    def test_profile_export(self):
        """Test profile export."""
        self.memory.add_session(
            "2026-02-03", "Test", {"behaviors": ["test"]}
        )

        yaml_export = self.memory.export_profile(format="yaml")
        self.assertIsInstance(yaml_export, str)
        self.assertIn("test_person", yaml_export)


class TestRAGPipeline(unittest.TestCase):
    """Test end-to-end RAG pipeline."""

    def setUp(self):
        """Set up test fixtures."""
        self.pipeline = RAGPipeline()
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_ingest_documents(self):
        """Test document ingestion."""
        documents = {
            "transcription": "This is a test transcription. " * 50,
            "analysis": json.dumps({
                "analysis": "Test analysis",
                "insights": ["Insight 1"],
            }),
        }

        stats = self.pipeline.ingest_documents("test_person", documents)

        self.assertEqual(stats["documents_processed"], 2)
        self.assertGreater(stats["chunks_indexed"], 0)

    def test_prepare_context(self):
        """Test context preparation."""
        documents = {
            "transcription": "This is a test. " * 50,
        }
        self.pipeline.ingest_documents("test_person", documents)

        context = self.pipeline.prepare_context(
            "test_person", "What is this about?"
        )

        self.assertEqual(context["person_id"], "test_person")
        self.assertGreater(len(context["context_text"]), 0)

    def test_generate_rag_prompt(self):
        """Test RAG prompt generation."""
        documents = {
            "transcription": "Sample text. " * 50,
        }
        self.pipeline.ingest_documents("test_person", documents)

        prompt = self.pipeline.generate_rag_prompt(
            "test_person", "Analyze this."
        )

        self.assertIn("test_person", prompt)
        self.assertIn("Historical Context", prompt)
        self.assertIn("Analyze this", prompt)


class TestIntegration(unittest.TestCase):
    """Integration tests."""

    def test_full_workflow(self):
        """Test complete RAG workflow."""
        # Initialize pipeline
        pipeline = RAGPipeline()

        # Ingest documents
        documents = {
            "transcription": (
                "The client expressed concerns about work-life balance. "
                "They mentioned struggling with delegation. " * 10
            ),
            "analysis": json.dumps({
                "analysis": "Client shows signs of stress",
                "insights": ["Needs delegation training"],
                "patterns": {"stress": "high"},
            }),
        }

        person_id = "integration_test_person"
        stats = pipeline.ingest_documents(person_id, documents)
        logger.info(f"Ingestion stats: {stats}")
        self.assertGreater(stats["chunks_indexed"], 0)

        # Prepare context
        context = pipeline.prepare_context(
            person_id, "How is the client doing with stress?"
        )
        logger.info(f"Retrieved {context['retrieved_chunks']} chunks")
        self.assertGreater(context["retrieved_chunks"], 0)

        # Generate prompt
        prompt = pipeline.generate_rag_prompt(
            person_id, "Provide stress management recommendations"
        )
        self.assertIn("Behavioral Analysis Request", prompt)


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestEmbedder))
    suite.addTests(loader.loadTestsFromTestCase(TestTextChunker))
    suite.addTests(loader.loadTestsFromTestCase(TestVectorStore))
    suite.addTests(loader.loadTestsFromTestCase(TestRetriever))
    suite.addTests(loader.loadTestsFromTestCase(TestPersonMemory))
    suite.addTests(loader.loadTestsFromTestCase(TestRAGPipeline))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == "__main__":
    result = run_tests()
    exit(0 if result.wasSuccessful() else 1)
