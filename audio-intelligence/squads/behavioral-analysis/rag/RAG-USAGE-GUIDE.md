# RAG System Usage Guide

## Installation

### Step 1: Install Dependencies

```bash
cd /squads/behavioral-analysis/rag

# Install from requirements file
pip install -r requirements-rag.txt

# Or install individually
pip install faiss-cpu sentence-transformers torch transformers numpy scipy pyyaml
```

### Step 2: Verify Installation

```bash
python -c "from sentence_transformers import SentenceTransformer; print('OK')"
python -c "import faiss; print('OK')"
```

## Quick Start

### Basic Usage

```python
from rag_pipeline import RAGPipeline

# Initialize pipeline
pipeline = RAGPipeline()

# Ingest documents for a person
documents = {
    "transcription": "Transcribed conversation text...",
    "analysis": '{"analysis": "...", "insights": [...]}',
    "profile": "Person profile data..."
}

stats = pipeline.ingest_documents("john_doe", documents)
print(f"Indexed {stats['chunks_indexed']} chunks")

# Prepare context for a query
context = pipeline.prepare_context(
    "john_doe",
    "How does this person handle stress?"
)

# Generate augmented prompt
augmented_prompt = pipeline.generate_rag_prompt(
    "john_doe",
    "Provide stress management recommendations"
)

print(augmented_prompt)
```

## Component-Level Usage

### 1. Embedder - Generate Text Embeddings

```python
from embedder import Embedder
import numpy as np

# Create embedder
embedder = Embedder()

# Embed single text
embedding = embedder.embed_text("This is a sample sentence.")
print(f"Embedding shape: {embedding.shape}")  # (384,)

# Embed multiple texts
texts = [
    "First sentence.",
    "Second sentence.",
    "Third sentence."
]
embeddings = embedder.embed_batch(texts)
print(f"Batch shape: {embeddings.shape}")  # (3, 384)

# Embed chunks (with metadata)
chunks = [
    {"text": "Chunk content 1"},
    {"text": "Chunk content 2"}
]
chunk_embeddings = embedder.embed_chunks(chunks)

# Check cache
print(f"Cached embeddings: {embedder.get_cache_size()}")

# Clear cache if needed
embedder.clear_cache()
```

### 2. TextChunker - Intelligent Text Segmentation

```python
from chunker import TextChunker

# Create chunker
chunker = TextChunker(
    chunk_size=300,      # characters per chunk
    overlap=100,         # overlap between chunks
    sentence_aware=True  # don't break sentences
)

# Chunk raw text
text = """First sentence. Second sentence. Third sentence.
Fourth sentence with more information. Fifth sentence."""

chunks = chunker.chunk_text(
    text,
    source="transcription",
    person_id="john_doe",
    metadata={"session": "2026-02-03"}
)

for chunk in chunks:
    print(f"Chunk ID: {chunk['chunk_id']}")
    print(f"Text: {chunk['text'][:50]}...")
    print(f"Source: {chunk['source']}")
    print()

# Chunk analysis data
analysis_data = {
    "analysis": "Main analysis text...",
    "insights": ["Insight 1", "Insight 2"],
    "patterns": {"pattern1": "value1"}
}

analysis_chunks = chunker.chunk_analysis(analysis_data, person_id="john_doe")

# Chunk profile data
profile_data = {
    "overview": "Person overview...",
    "behaviors": {"behavior1": "description"},
    "communication_style": "Direct and formal"
}

profile_chunks = chunker.chunk_profile(profile_data, person_id="john_doe")
```

### 3. VectorStore - Semantic Search Index

```python
from vector_store import VectorStore
from embedder import Embedder
import numpy as np

# Create vector store
vector_store = VectorStore(embeddings_dim=384)

# Create store for a person
vector_store.create_person_store("john_doe")

# Prepare documents and embeddings
embedder = Embedder()
chunks = [
    {"text": "The client is stressed about work.", "chunk_id": "c1"},
    {"text": "They struggle with time management.", "chunk_id": "c2"},
    {"text": "Family support is strong.", "chunk_id": "c3"}
]

embeddings = embedder.embed_batch([c["text"] for c in chunks])

# Add to store
vector_store.add_documents("john_doe", chunks, embeddings)

# Search
query_embedding = embedder.embed_text("What about stress?")
results = vector_store.search("john_doe", query_embedding, k=2)

for metadata, distance in results:
    similarity = 1.0 / (1.0 + distance)
    print(f"Text: {metadata['text']}")
    print(f"Similarity: {similarity:.3f}")
    print()

# Get statistics
stats = vector_store.get_person_stats("john_doe")
print(f"Total documents: {stats['total_documents']}")
print(f"Sources: {stats['sources']}")

# Save and load
vector_store.save("data/stores")
# ... later ...
vector_store.load("data/stores")
```

### 4. Retriever - Semantic Search with Ranking

```python
from retriever import Retriever
from vector_store import VectorStore
from embedder import Embedder

# Initialize components
embedder = Embedder()
vector_store = VectorStore()
retriever = Retriever(
    vector_store=vector_store,
    embedder=embedder,
    k=5,
    similarity_threshold=0.5
)

# Retrieve context for query
results = retriever.retrieve_context(
    person_id="john_doe",
    query="How does the client handle challenges?",
    k=5
)

for result in results:
    print(f"Chunk: {result['chunk_id']}")
    print(f"Text: {result['text'][:100]}...")
    print(f"Similarity: {result['similarity']:.3f}")
    print(f"Source: {result['source']}")
    print()

# Retrieve similar analyses
similar = retriever.retrieve_similar_analysis(
    person_id="john_doe",
    current_analysis="Current analysis text...",
    k=3
)

# Retrieve historical insights
insights = retriever.retrieve_historical_insights(
    person_id="john_doe",
    days=30,
    limit=10
)

# Retrieve by source
transcriptions = retriever.retrieve_by_source(
    person_id="john_doe",
    source="transcription",
    limit=5
)

# Batch retrieval
queries = [
    "How is stress?",
    "What about communication?",
    "Family situation?"
]
batch_results = retriever.batch_retrieve(
    person_id="john_doe",
    queries=queries,
    k=3
)
```

### 5. PersonMemory - Profile and Session Management

```python
from memory_manager import PersonMemory

# Create memory for person
memory = PersonMemory("john_doe")

# Add session with analysis
session_id = memory.add_session(
    date="2026-02-03",
    transcription="Session transcription text...",
    analysis={
        "emotions": ["stress", "determination"],
        "behaviors": ["over-working"],
        "patterns": {"stress_triggers": ["deadlines"]}
    }
)

# Add another session
memory.add_session(
    date="2026-02-02",
    transcription="Previous session...",
    analysis={"emotions": ["anxious"]}
)

# Get recent sessions
sessions = memory.get_sessions(limit=5, days=30)
print(f"Found {len(sessions)} sessions in last 30 days")

# Analyze trends
trends = memory.get_trends(days=30)
print(f"Top patterns: {trends['top_patterns']}")
print(f"Average stress: {trends['average_emotion_score']}")

# Add insights
insight1 = memory.add_insight(
    "Client needs delegation training",
    category="recommendation"
)
insight2 = memory.add_insight(
    "Work-life balance critical",
    category="challenge"
)

# Get insights
insights = memory.get_insights(category="recommendation", limit=10)

# Get complete profile
profile = memory.get_profile()
print(f"Behaviors tracked: {profile['behaviors']}")
print(f"Strengths: {profile['strengths']}")

# Export profile
yaml_export = memory.export_profile(format="yaml")
json_export = memory.export_profile(format="json")

# Save to file
memory.save_to_file("data/profiles/john_doe.yaml", format="yaml")

# Load from file
memory.load_from_file("data/profiles/john_doe.yaml")

# Get summary
summary = memory.get_summary()
print(f"Profile completeness: {summary['profile_completeness']}%")
```

## End-to-End Workflow

### Complete Example: Process and Analyze

```python
from rag_pipeline import RAGPipeline
import json

# Initialize
pipeline = RAGPipeline(config_path="rag-config.yaml")

person_id = "client_alice"

# Step 1: Ingest documents
documents = {
    "transcription": """
    Alice: I'm feeling overwhelmed with the project deadlines.
    Coach: Tell me more about what's overwhelming you.
    Alice: There are too many meetings and not enough time to focus.
    Coach: How are you managing your priorities?
    Alice: I'm delegating less than I should.
    """,

    "analysis": json.dumps({
        "analysis": "Alice shows signs of stress due to time management issues",
        "insights": [
            "Needs to improve delegation",
            "Overwhelmed by meeting load",
            "Struggles with focus"
        ],
        "patterns": {
            "stress_level": "high",
            "communication": "open",
            "awareness": "good"
        },
        "recommendations": [
            "Implement time blocking",
            "Delegate more effectively",
            "Reduce meeting load"
        ]
    }),

    "profile": """
    Person: Alice
    Role: Project Manager
    Background: 5 years experience
    Strengths:
      - Strong communication
      - Detail-oriented
      - Team player
    Challenges:
      - Time management
      - Delegation anxiety
      - Perfectionism
    """
}

# Ingest
stats = pipeline.ingest_documents(person_id, documents)
print(f"✓ Indexed {stats['chunks_indexed']} chunks")

# Step 2: Prepare for next analysis
query = "What are Alice's main challenges and how should we address them?"
context = pipeline.prepare_context(person_id, query, k=5)

print(f"\n✓ Retrieved {context['retrieved_chunks']} relevant chunks")
print(f"\nContext Summary:\n{context['context_text'][:500]}...")

# Step 3: Generate augmented prompt for Mistral
prompt = pipeline.generate_rag_prompt(
    person_id=person_id,
    user_query="Provide Alice with actionable stress management strategies"
)

print(f"\n✓ Generated RAG prompt")
print(f"\nPrompt preview:\n{prompt[:500]}...")

# Step 4: (Would use with Mistral in real scenario)
# response = mistral_model.generate(prompt)

# Step 5: Get pipeline statistics
stats = pipeline.get_pipeline_stats(person_id)
print(f"\n✓ Pipeline Statistics:")
print(f"  - Total chunks: {stats['vector_store_stats']['total_documents']}")
print(f"  - Sources: {stats['vector_store_stats']['sources']}")
```

## Advanced Usage

### Custom Configuration

```python
from rag_pipeline import RAGPipeline

# Custom config dict (overrides config.yaml)
custom_config = {
    "embedding": {
        "model": "sentence-transformers/all-MiniLM-L6-v2",
        "batch_size": 16,
        "device": "cpu"
    },
    "chunking": {
        "chunk_size": 250,
        "overlap": 50
    },
    "retrieval": {
        "k": 10,
        "similarity_threshold": 0.3
    }
}

# Create pipeline with custom config
pipeline = RAGPipeline()
pipeline.config = custom_config
pipeline._initialize_components()
```

### Batch Processing Multiple People

```python
from rag_pipeline import RAGPipeline

pipeline = RAGPipeline()

people_data = [
    {"name": "alice", "transcription": "...", "analysis": "..."},
    {"name": "bob", "transcription": "...", "analysis": "..."},
    {"name": "charlie", "transcription": "...", "analysis": "..."}
]

for person in people_data:
    documents = {
        "transcription": person["transcription"],
        "analysis": person["analysis"]
    }

    stats = pipeline.ingest_documents(person["name"], documents)
    print(f"✓ {person['name']}: {stats['chunks_indexed']} chunks")

# Later, retrieve for all
for person in people_data:
    context = pipeline.prepare_context(
        person["name"],
        "Summary of this person"
    )
    print(f"\n{person['name']}:")
    print(context["context_text"][:200])
```

### Monitoring and Maintenance

```python
from rag_pipeline import RAGPipeline

pipeline = RAGPipeline()

# Get all persons
persons = pipeline.vector_store.list_persons()
print(f"Tracked persons: {persons}")

# Get per-person stats
for person in persons:
    stats = pipeline.get_pipeline_stats(person)
    print(f"\n{person}:")
    print(f"  Documents: {stats['vector_store_stats']['total_documents']}")
    print(f"  Sources: {stats['vector_store_stats']['sources']}")

# Clear embeddings cache to free memory
pipeline.embedder.clear_cache()
print(f"Cache cleared. Cache size: {pipeline.embedder.get_cache_size()}")

# Delete person if needed
pipeline.vector_store.delete_person("person_to_remove")

# Save all data
pipeline.vector_store.save("data/backup/")
```

## Error Handling

```python
from rag_pipeline import RAGPipeline

pipeline = RAGPipeline()

try:
    # Try to retrieve for non-existent person
    context = pipeline.prepare_context("unknown_person", "query")
except KeyError as e:
    print(f"Person not found: {e}")

try:
    # Try to ingest with invalid documents
    pipeline.ingest_documents("alice", {})  # Empty dict
except ValueError as e:
    print(f"Invalid documents: {e}")

try:
    # Load non-existent store
    success = pipeline.load_person_store("unknown_person")
    if not success:
        print("Store not found, creating new")
        pipeline.ingest_documents("unknown_person", {...})
except Exception as e:
    print(f"Error: {e}")
```

## Performance Tips

1. **Batch Operations**
   ```python
   # Good: batch multiple operations
   embeddings = embedder.embed_batch(texts, batch_size=32)

   # Avoid: looping with embed_text
   embeddings = [embedder.embed_text(t) for t in texts]
   ```

2. **Caching**
   ```python
   # Enable caching for repeated queries
   embedder = Embedder(cache_embeddings=True)
   ```

3. **Chunk Size**
   ```python
   # Balance between granularity and efficiency
   # Smaller chunks = more precise retrieval but slower
   # Larger chunks = faster but less precise
   chunker = TextChunker(chunk_size=300, overlap=100)
   ```

4. **Retrieval Parameters**
   ```python
   # Adjust k and threshold based on needs
   context = retriever.retrieve_context(
       person_id, query,
       k=5  # More results = slower but more comprehensive
   )
   ```

5. **Memory Management**
   ```python
   # Clear embedder cache periodically
   if embedder.get_cache_size() > 1000:
       embedder.clear_cache()
   ```

## Troubleshooting

### Model Download Issues
```
Error: Model download failed
Solution: Check internet connection, ensure write permissions to ~/.cache/huggingface
```

### Out of Memory
```
Error: CUDA out of memory
Solution: Use CPU device, reduce batch_size, or clear cache
```

### No Results Retrieved
```
Error: retrieve_context returns empty list
Solution: Check similarity_threshold, increase k, verify documents were ingested
```

### Slow Performance
```
Issue: Embeddings generation is slow
Solution: Use batch processing, enable caching, consider GPU
```
