# RAG System API Reference

## Embedder

Module: `embedder.py`

### Class: `Embedder`

Generates vector embeddings using HuggingFace Sentence Transformers.

#### Constructor

```python
Embedder(
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    cache_embeddings: bool = True,
    device: Optional[str] = None
)
```

**Parameters**:
- `model_name` (str): HuggingFace model identifier
  - Default: "sentence-transformers/all-MiniLM-L6-v2"
  - Examples: "all-mpnet-base-v2", "paraphrase-MiniLM-L6-v2"
- `cache_embeddings` (bool): Cache generated embeddings
  - Default: True
- `device` (str): Device to use
  - Options: "cpu", "cuda", "mps"
  - Default: Auto-detect

**Raises**:
- `ImportError`: If sentence-transformers not installed

#### Methods

##### `embed_text(text: str) → np.ndarray`

Embed a single text string.

```python
embedding = embedder.embed_text("This is a sample sentence.")
```

**Parameters**:
- `text` (str): Text to embed

**Returns**:
- `np.ndarray`: Embedding array of shape (384,)

**Raises**:
- `ValueError`: If text is empty or invalid

**Example**:
```python
embedding = embedder.embed_text("Hello world")
print(embedding.shape)  # (384,)
print(type(embedding))  # <class 'numpy.ndarray'>
```

##### `embed_batch(texts: List[str], batch_size: int = 32, show_progress: bool = False) → np.ndarray`

Embed multiple texts efficiently.

```python
embeddings = embedder.embed_batch(["Text 1", "Text 2", "Text 3"])
```

**Parameters**:
- `texts` (List[str]): List of texts to embed
- `batch_size` (int): Batch size for processing
  - Default: 32
  - Range: 1-128 typically
- `show_progress` (bool): Show progress bar
  - Default: False

**Returns**:
- `np.ndarray`: Array of shape (len(texts), 384)

**Raises**:
- `ValueError`: If texts is empty

**Example**:
```python
texts = ["Text 1", "Text 2", "Text 3"]
embeddings = embedder.embed_batch(texts, batch_size=16)
print(embeddings.shape)  # (3, 384)
```

##### `embed_chunks(chunks: List[Dict], batch_size: int = 32) → List[Tuple[Dict, np.ndarray]]`

Embed chunks with metadata preservation.

```python
result = embedder.embed_chunks(chunks)
```

**Parameters**:
- `chunks` (List[Dict]): List of chunk dicts with 'text' key
- `batch_size` (int): Batch size for processing

**Returns**:
- `List[Tuple[Dict, np.ndarray]]`: List of (chunk, embedding) tuples

**Raises**:
- `ValueError`: If chunks format is invalid

**Chunk Format**:
```python
{
    "text": "chunk content",
    "chunk_id": "id",
    "source": "transcription"
}
```

##### `get_embedding_dimension() → int`

Get embedding dimension.

```python
dim = embedder.get_embedding_dimension()
```

**Returns**:
- `int`: Embedding dimension (384 for default model)

##### `clear_cache() → None`

Clear the embedding cache.

```python
embedder.clear_cache()
```

##### `get_cache_size() → int`

Get number of cached embeddings.

```python
size = embedder.get_cache_size()
```

**Returns**:
- `int`: Number of cached embeddings

##### `unload_model() → None`

Unload model to free memory.

```python
embedder.unload_model()
```

---

## TextChunker

Module: `chunker.py`

### Class: `TextChunker`

Intelligently chunk text for RAG applications.

#### Constructor

```python
TextChunker(
    chunk_size: int = 300,
    overlap: int = 100,
    sentence_aware: bool = True
)
```

**Parameters**:
- `chunk_size` (int): Target characters per chunk
  - Default: 300
  - Range: 50-1000 typically
- `overlap` (int): Characters to overlap between chunks
  - Default: 100
  - Must be < chunk_size
- `sentence_aware` (bool): Don't break sentences
  - Default: True

**Raises**:
- `ValueError`: If chunk_size <= 0 or overlap >= chunk_size

#### Methods

##### `chunk_text(text: str, source: str = "transcription", person_id: Optional[str] = None, metadata: Optional[Dict] = None) → List[Dict]`

Chunk raw text.

```python
chunks = chunker.chunk_text(
    text="Long text...",
    source="transcription",
    person_id="john_doe"
)
```

**Parameters**:
- `text` (str): Text to chunk
- `source` (str): Source type
  - Options: "transcription", "analysis", "profile", custom
  - Default: "transcription"
- `person_id` (str): Person identifier
- `metadata` (Dict): Additional metadata

**Returns**:
- `List[Dict]`: List of chunk dictionaries

**Chunk Structure**:
```python
{
    "text": "chunk content",
    "chunk_id": "person_id_uuid",
    "person_id": "person_id",
    "source": "transcription",
    "timestamp": "2026-02-03T10:30:00",
    "metadata": {
        "source": "transcription",
        "text_length": 245
    }
}
```

**Raises**:
- `ValueError`: If text is empty

##### `chunk_analysis(analysis_data: Dict, person_id: Optional[str] = None) → List[Dict]`

Chunk structured analysis data.

```python
chunks = chunker.chunk_analysis(
    {
        "analysis": "text",
        "insights": ["insight1"],
        "patterns": {"key": "value"}
    }
)
```

**Parameters**:
- `analysis_data` (Dict): Dictionary with analysis results
- `person_id` (str): Person identifier

**Returns**:
- `List[Dict]`: List of chunks

**Expected Keys**:
- `analysis`: Main analysis text
- `insights`: List of insight strings
- `patterns`: Dictionary of patterns
- `recommendations`: List of recommendations

##### `chunk_profile(profile_data: Dict, person_id: Optional[str] = None) → List[Dict]`

Chunk person profile data.

```python
chunks = chunker.chunk_profile(profile_dict)
```

**Parameters**:
- `profile_data` (Dict): Dictionary with profile info
- `person_id` (str): Person identifier

**Returns**:
- `List[Dict]`: List of chunks

**Expected Keys**:
- `overview`, `background`, `behaviors`
- `communication_style`, `preferences`
- `challenges`, `strengths`

##### `merge_chunks(chunks: List[Dict], max_chunk_size: Optional[int] = None) → List[Dict]`

Merge small chunks together.

```python
merged = chunker.merge_chunks(chunks, max_chunk_size=600)
```

**Parameters**:
- `chunks` (List[Dict]): Chunks to merge
- `max_chunk_size` (int): Maximum size before stopping merge

**Returns**:
- `List[Dict]`: List of merged chunks

---

## VectorStore

Module: `vector_store.py`

### Class: `VectorStore`

Manages FAISS vector indices for semantic search.

#### Constructor

```python
VectorStore(
    embeddings_dim: int = 384,
    index_type: str = "flat_l2",
    use_gpu: bool = False
)
```

**Parameters**:
- `embeddings_dim` (int): Embedding dimension
  - Default: 384
- `index_type` (str): FAISS index type
  - Options: "flat_l2" (exact), "hnsw" (approximate)
  - Default: "flat_l2"
- `use_gpu` (bool): Use GPU if available
  - Default: False

#### Methods

##### `create_person_store(person_id: str) → None`

Create vector index for a person.

```python
vector_store.create_person_store("john_doe")
```

**Parameters**:
- `person_id` (str): Unique person identifier

**Raises**:
- `ValueError`: If person_id is empty

##### `add_documents(person_id: str, chunks: List[Dict], embeddings: np.ndarray) → None`

Add documents to person's store.

```python
vector_store.add_documents("john_doe", chunks, embeddings)
```

**Parameters**:
- `person_id` (str): Person identifier
- `chunks` (List[Dict]): Chunk dictionaries
- `embeddings` (np.ndarray): Array of shape (len(chunks), 384)

**Raises**:
- `KeyError`: If person store doesn't exist
- `ValueError`: If inputs are invalid

##### `search(person_id: str, query_embedding: np.ndarray, k: int = 5) → List[Tuple[Dict, float]]`

Search for similar documents.

```python
results = vector_store.search("john_doe", query_embedding, k=5)
```

**Parameters**:
- `person_id` (str): Person identifier
- `query_embedding` (np.ndarray): Query embedding
- `k` (int): Number of results
  - Default: 5

**Returns**:
- `List[Tuple[Dict, float]]`: List of (metadata, distance) tuples

**Raises**:
- `KeyError`: If person store doesn't exist

##### `delete_person(person_id: str) → None`

Delete all data for a person.

```python
vector_store.delete_person("john_doe")
```

**Parameters**:
- `person_id` (str): Person identifier

##### `get_person_stats(person_id: str) → Dict`

Get statistics about person's store.

```python
stats = vector_store.get_person_stats("john_doe")
```

**Returns**:
```python
{
    "person_id": "john_doe",
    "total_documents": 150,
    "sources": {"transcription": 80, "analysis": 70},
    "created_at": "2026-02-03T10:30:00"
}
```

##### `save(path: str) → None`

Save vector store to disk.

```python
vector_store.save("data/vector-stores/")
```

**Parameters**:
- `path` (str): Directory path to save to

**Files Created**:
- `{path}/{person_id}/index.faiss` - FAISS index
- `{path}/{person_id}/metadata.json` - Chunk metadata
- `{path}/{person_id}/embeddings.npy` - Embeddings array
- `{path}/config.json` - Configuration

##### `load(path: str) → None`

Load vector store from disk.

```python
vector_store.load("data/vector-stores/")
```

**Parameters**:
- `path` (str): Directory path to load from

**Raises**:
- `OSError`: If path doesn't exist

##### `list_persons() → List[str]`

Get list of all persons.

```python
persons = vector_store.list_persons()
```

**Returns**:
- `List[str]`: List of person IDs

---

## Retriever

Module: `retriever.py`

### Class: `Retriever`

Semantic search with ranking and filtering.

#### Constructor

```python
Retriever(
    vector_store,
    embedder,
    k: int = 5,
    similarity_threshold: float = 0.5,
    recency_weight: float = 0.3
)
```

**Parameters**:
- `vector_store`: VectorStore instance
- `embedder`: Embedder instance
- `k` (int): Default number of results
- `similarity_threshold` (float): Minimum similarity (0-1)
- `recency_weight` (float): Weight for recent documents (0-1)

#### Methods

##### `retrieve_context(person_id: str, query: str, k: Optional[int] = None) → List[Dict]`

Retrieve contextual documents.

```python
results = retriever.retrieve_context("john_doe", "stress management")
```

**Parameters**:
- `person_id` (str): Person identifier
- `query` (str): Query text
- `k` (int): Number of results

**Returns**:
```python
[
    {
        "chunk_id": "id",
        "text": "content",
        "source": "transcription",
        "similarity": 0.87,
        "distance": 0.15,
        "timestamp": "2026-02-03T10:30:00",
        "metadata": {...}
    },
    ...
]
```

##### `retrieve_similar_analysis(person_id: str, current_analysis: str, k: int = 3) → List[Dict]`

Retrieve similar past analyses.

```python
similar = retriever.retrieve_similar_analysis("john_doe", analysis_text)
```

##### `retrieve_historical_insights(person_id: str, days: int = 30, limit: int = 10) → List[Dict]`

Retrieve historical insights within time window.

```python
insights = retriever.retrieve_historical_insights("john_doe", days=30)
```

**Parameters**:
- `person_id` (str): Person identifier
- `days` (int): Days to look back
- `limit` (int): Maximum results

**Returns**:
- `List[Dict]`: Historical insights sorted by recency

##### `retrieve_by_source(person_id: str, source: str, limit: int = 10) → List[Dict]`

Retrieve chunks by source type.

```python
transcriptions = retriever.retrieve_by_source("john_doe", "transcription")
```

**Parameters**:
- `person_id` (str): Person identifier
- `source` (str): Source type
- `limit` (int): Maximum results

##### `retrieve_by_metadata(person_id: str, metadata_filters: Dict, limit: int = 10) → List[Dict]`

Retrieve chunks matching metadata.

```python
results = retriever.retrieve_by_metadata(
    "john_doe",
    {"session_date": "2026-02-03"}
)
```

##### `batch_retrieve(person_id: str, queries: List[str], k: int = 5) → Dict[str, List[Dict]]`

Retrieve for multiple queries.

```python
results = retriever.batch_retrieve(
    "john_doe",
    ["Query 1", "Query 2"]
)
```

**Returns**:
```python
{
    "Query 1": [...],
    "Query 2": [...]
}
```

##### `get_retrieval_stats(person_id: str) → Dict`

Get retrieval statistics.

```python
stats = retriever.get_retrieval_stats("john_doe")
```

---

## PersonMemory

Module: `memory_manager.py`

### Class: `PersonMemory`

Manages person profiles and session history.

#### Constructor

```python
PersonMemory(person_id: str)
```

**Parameters**:
- `person_id` (str): Unique person identifier

**Raises**:
- `ValueError`: If person_id is empty

#### Methods

##### `add_session(date: str, transcription: str, analysis: Dict) → str`

Add a new session.

```python
session_id = memory.add_session(
    "2026-02-03",
    "Transcription text...",
    {"emotion": "stressed"}
)
```

**Parameters**:
- `date` (str): Session date
- `transcription` (str): Session transcription
- `analysis` (Dict): Analysis results

**Returns**:
- `str`: Session ID

##### `get_sessions(limit: int = 10, days: Optional[int] = None) → List[Dict]`

Get recent sessions.

```python
sessions = memory.get_sessions(limit=5, days=30)
```

**Parameters**:
- `limit` (int): Maximum sessions to return
- `days` (int): Filter to last N days

**Returns**:
- `List[Dict]`: Session summaries

##### `get_trends(days: int = 30) → Dict`

Analyze trends over time period.

```python
trends = memory.get_trends(days=30)
```

**Returns**:
```python
{
    "period_days": 30,
    "sessions_count": 5,
    "top_patterns": [
        {"pattern": "stress", "frequency": 3}
    ],
    "average_emotion_score": 0.65,
    "total_behaviors_tracked": 12
}
```

##### `add_insight(insight_text: str, category: str = "general") → str`

Add an insight.

```python
insight_id = memory.add_insight(
    "Needs delegation training",
    category="recommendation"
)
```

**Parameters**:
- `insight_text` (str): Insight text
- `category` (str): Insight category

**Returns**:
- `str`: Insight ID

##### `get_insights(category: Optional[str] = None, limit: int = 10) → List[Dict]`

Get insights.

```python
insights = memory.get_insights(category="recommendation")
```

##### `get_profile() → Dict`

Get current integrated profile.

```python
profile = memory.get_profile()
```

**Returns**:
```python
{
    "person_id": "john_doe",
    "overview": "...",
    "behaviors": {"behavior1": 3},
    "total_sessions": 5,
    "total_insights": 8
}
```

##### `export_profile(format: str = "yaml") → str`

Export profile to string.

```python
yaml_str = memory.export_profile(format="yaml")
json_str = memory.export_profile(format="json")
```

**Parameters**:
- `format` (str): Export format ("yaml" or "json")

**Returns**:
- `str`: Profile as formatted string

##### `save_to_file(path: str, format: str = "yaml") → None`

Save profile to file.

```python
memory.save_to_file("data/profiles/john.yaml")
```

##### `load_from_file(path: str) → None`

Load profile from file.

```python
memory.load_from_file("data/profiles/john.yaml")
```

---

## RAGPipeline

Module: `rag_pipeline.py`

### Class: `RAGPipeline`

Orchestrates complete RAG workflow.

#### Constructor

```python
RAGPipeline(config_path: Optional[str] = None)
```

**Parameters**:
- `config_path` (str): Path to YAML config file

#### Methods

##### `ingest_documents(person_id: str, documents: Dict[str, str], force_re_index: bool = False) → Dict`

Ingest documents for a person.

```python
stats = pipeline.ingest_documents(
    "john_doe",
    {
        "transcription": "...",
        "analysis": "...",
        "profile": "..."
    }
)
```

**Parameters**:
- `person_id` (str): Person identifier
- `documents` (Dict): Document types as keys
  - Valid keys: "transcription", "analysis", "profile"
- `force_re_index` (bool): Force re-indexing

**Returns**:
```python
{
    "person_id": "john_doe",
    "documents_processed": 3,
    "chunks_created": 45,
    "chunks_indexed": 45,
    "timestamp": "2026-02-03T10:30:00"
}
```

##### `prepare_context(person_id: str, query: str, k: Optional[int] = None) → Dict`

Prepare augmented context for query.

```python
context = pipeline.prepare_context(
    "john_doe",
    "How does client handle stress?"
)
```

**Returns**:
```python
{
    "person_id": "john_doe",
    "query": "How does...",
    "retrieved_chunks": 5,
    "context_text": "formatted context...",
    "detailed_results": [...]
}
```

##### `retrieve_and_augment(person_id: str, analysis: Dict) → Dict`

Retrieve context and augment analysis.

```python
augmented = pipeline.retrieve_and_augment(
    "john_doe",
    current_analysis_dict
)
```

**Returns**:
- Augmented analysis with "historical_context" key added

##### `generate_rag_prompt(person_id: str, user_query: str, system_role: str = "behavioral_analyst") → str`

Generate RAG-augmented prompt for LLM.

```python
prompt = pipeline.generate_rag_prompt(
    "john_doe",
    "Provide stress management recommendations"
)
```

**Returns**:
- `str`: Complete prompt for Mistral

##### `load_person_store(person_id: str, storage_path: Optional[str] = None) → bool`

Load person's vector store from disk.

```python
success = pipeline.load_person_store("john_doe")
```

**Returns**:
- `bool`: True if loaded successfully

##### `get_pipeline_stats(person_id: Optional[str] = None) → Dict`

Get pipeline statistics.

```python
stats = pipeline.get_pipeline_stats("john_doe")
```

**Returns**:
```python
{
    "person_id": "john_doe",
    "vector_store_stats": {...},
    "retriever_stats": {...},
    "embedder_cache_size": 150
}
```

---

## Type Hints

### Common Types

```python
# Chunk structure
Chunk = Dict[str, Any]
# {
#     "text": str,
#     "chunk_id": str,
#     "source": str,
#     "person_id": str,
#     "timestamp": str,
#     "metadata": Dict[str, Any]
# }

# Result structure
Result = Dict[str, Any]
# {
#     "chunk_id": str,
#     "text": str,
#     "source": str,
#     "similarity": float,
#     "distance": float,
#     "timestamp": str,
#     "metadata": Dict
# }

# Embedding
Embedding = np.ndarray  # shape (384,) typically
EmbeddingBatch = np.ndarray  # shape (N, 384)
```

---

## Configuration Schema

```yaml
embedding:
  model: string              # HuggingFace model ID
  dimension: int             # Embedding dimension
  batch_size: int            # Batch size for processing
  device: string             # Device: cpu, cuda, mps

chunking:
  chunk_size: int            # Characters per chunk
  overlap: int               # Overlap between chunks
  sentence_aware: bool       # Don't break sentences

retrieval:
  k: int                     # Default number of results
  similarity_threshold: float  # Minimum similarity (0-1)
  recency_weight: float      # Weight for recent docs (0-1)

storage:
  path: string               # Storage directory path
  format: string             # Format: faiss
  persist: bool              # Auto-persist to disk

performance:
  cache_embeddings: bool     # Cache embeddings
  batch_process: bool        # Batch process
  max_memory_mb: int         # Max memory for cache
```

---

## Exception Hierarchy

```
Exception
├── ValueError
│   ├── Empty input
│   ├── Invalid dimensions
│   └── Invalid parameters
├── KeyError
│   ├── Person not found
│   └── Index not found
├── ImportError
│   └── Missing dependencies
└── OSError
    ├── File not found
    └── Directory creation failed
```

---

## Constants

```python
# Default values
DEFAULT_CHUNK_SIZE = 300
DEFAULT_OVERLAP = 100
DEFAULT_EMBEDDING_DIM = 384
DEFAULT_K = 5
DEFAULT_SIMILARITY_THRESHOLD = 0.5
DEFAULT_RECENCY_WEIGHT = 0.3
DEFAULT_BATCH_SIZE = 32

# Models
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Source types
SOURCE_TRANSCRIPTION = "transcription"
SOURCE_ANALYSIS = "analysis"
SOURCE_PROFILE = "profile"

# File extensions
FAISS_INDEX_EXT = ".faiss"
METADATA_EXT = ".json"
EMBEDDINGS_EXT = ".npy"
```
