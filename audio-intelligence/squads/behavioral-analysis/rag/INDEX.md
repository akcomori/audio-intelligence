# RAG System - Complete Index

## Quick Navigation

### Getting Started
- **Start Here**: [README.md](README.md) - Project overview and quick start
- **Installation**: See "Installation" section in README.md
- **First Example**: See [example-integration.py](example-integration.py)

### Understanding the System
- **Architecture**: [RAG-ARCHITECTURE.md](RAG-ARCHITECTURE.md) - System design and data flow
- **Components**: See "Core Components" in RAG-ARCHITECTURE.md
- **Data Flow**: See "Data Flow" diagrams in RAG-ARCHITECTURE.md

### Using the System
- **Usage Guide**: [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - Detailed usage examples
- **Quick Start**: See "Quick Start" in README.md
- **Integration Examples**: [example-integration.py](example-integration.py)

### API Documentation
- **Complete API**: [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md) - All methods and classes
- **Component APIs**:
  - [Embedder API](RAG-API-REFERENCE.md#embedder) - Embedding generation
  - [TextChunker API](RAG-API-REFERENCE.md#textchunker) - Text segmentation
  - [VectorStore API](RAG-API-REFERENCE.md#vectorstore) - Index management
  - [Retriever API](RAG-API-REFERENCE.md#retriever) - Semantic search
  - [PersonMemory API](RAG-API-REFERENCE.md#personmemory) - Profile management
  - [RAGPipeline API](RAG-API-REFERENCE.md#ragpipeline) - Orchestration

### Performance & Optimization
- **Performance Guide**: [RAG-PERFORMANCE.md](RAG-PERFORMANCE.md)
- **Benchmarks**: See "Performance Benchmarks" in RAG-PERFORMANCE.md
- **Optimization Tips**: See "Optimization Tips" in RAG-PERFORMANCE.md
- **Real-World Scenarios**: See "Real-World Performance Examples" in RAG-PERFORMANCE.md

### Configuration
- **Configuration File**: [rag-config.yaml](rag-config.yaml)
- **Configuration Schema**: See "Configuration" in RAG-ARCHITECTURE.md
- **Tuning Guide**: See "Optimization Tips" in RAG-PERFORMANCE.md

### Code
- **Core Modules**:
  - [embedder.py](embedder.py) - Embedding generation
  - [chunker.py](chunker.py) - Text chunking
  - [vector_store.py](vector_store.py) - FAISS index management
  - [retriever.py](retriever.py) - Semantic search
  - [memory_manager.py](memory_manager.py) - Session/profile management
  - [rag_pipeline.py](rag_pipeline.py) - Pipeline orchestration

- **Testing**:
  - [test_rag.py](test_rag.py) - 40+ test cases

- **Examples**:
  - [example-integration.py](example-integration.py) - 5 integration examples

### Dependencies
- **Requirements**: [requirements-rag.txt](requirements-rag.txt)
- **Installation**: See "Installation" in README.md

---

## By Use Case

### I want to...

**Get started quickly**
1. Read [README.md](README.md) - Overview
2. Install from [requirements-rag.txt](requirements-rag.txt)
3. Run [example-integration.py](example-integration.py)
4. Read [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "Quick Start"

**Understand the architecture**
1. Read [RAG-ARCHITECTURE.md](RAG-ARCHITECTURE.md)
2. Review "Data Flow" diagrams
3. Check "Integration Points" for Mistral integration

**Use the Embedder**
1. See [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#embedder) - API
2. See [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "Embedder" section
3. Check [embedder.py](embedder.py) - Implementation

**Ingest documents**
1. See [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "End-to-End Workflow"
2. Check [example-integration.py](example-integration.py) - Example 1
3. Review [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#ragpipeline-ingest_documents)

**Search and retrieve context**
1. See [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "Retriever" section
2. Check [example-integration.py](example-integration.py) - Example 2
3. Review [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#retriever)

**Integrate with Mistral**
1. See [RAG-ARCHITECTURE.md](RAG-ARCHITECTURE.md) - "Integration with Mistral"
2. Check [example-integration.py](example-integration.py) - Example 4
3. Review [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "Integration Points"

**Manage person profiles**
1. See [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "PersonMemory" section
2. Check [example-integration.py](example-integration.py) - Example 3
3. Review [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#personmemory)

**Optimize performance**
1. Read [RAG-PERFORMANCE.md](RAG-PERFORMANCE.md)
2. Check "Optimization Tips"
3. Review benchmarks for your use case

**Troubleshoot issues**
1. See [README.md](README.md) - "Troubleshooting"
2. Check [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "Error Handling"
3. Review [RAG-PERFORMANCE.md](RAG-PERFORMANCE.md) - "Bottleneck Analysis"

**Run tests**
1. See [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "Running Tests"
2. Check [test_rag.py](test_rag.py) - Test suite
3. Review test cases for examples

**Scale the system**
1. See [RAG-PERFORMANCE.md](RAG-PERFORMANCE.md) - "Scaling Performance"
2. Check [RAG-ARCHITECTURE.md](RAG-ARCHITECTURE.md) - "Scaling Considerations"
3. Review benchmarks for your target scale

---

## File Organization

### Python Code (3,089 lines)
```
Core Implementation:
├── embedder.py (297 lines) - Embedding generation
├── chunker.py (413 lines) - Text chunking
├── vector_store.py (411 lines) - FAISS indexing
├── retriever.py (467 lines) - Semantic search
├── memory_manager.py (505 lines) - Profile management
└── rag_pipeline.py (500 lines) - Orchestration

Testing & Examples:
├── test_rag.py (466 lines) - Test suite
├── example-integration.py (280 lines) - Examples
└── __init__.py (30 lines) - Package init

Configuration:
├── rag-config.yaml (80 lines) - Settings
└── requirements-rag.txt - Dependencies
```

### Documentation (9,800+ lines)
```
Getting Started:
├── README.md (420 lines) - Quick start & overview
└── INDEX.md (this file) - Navigation guide

Detailed Guides:
├── RAG-ARCHITECTURE.md (350 lines) - System design
├── RAG-USAGE-GUIDE.md (480 lines) - How to use
├── RAG-API-REFERENCE.md (640 lines) - API docs
└── RAG-PERFORMANCE.md (380 lines) - Performance tuning
```

---

## Component Reference

### 1. Embedder (`embedder.py`)
**Purpose**: Generate 384-dimensional semantic embeddings

**Key Methods**:
- `embed_text(text)` - Single text embedding
- `embed_batch(texts, batch_size)` - Batch embedding
- `embed_chunks(chunks)` - Embed with metadata
- `get_embedding_dimension()` - Get dimension
- `clear_cache()` - Clear cache
- `get_cache_size()` - Cache size

**Configuration**:
- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Dimension: 384
- Languages: 50+

### 2. TextChunker (`chunker.py`)
**Purpose**: Intelligently segment text

**Key Methods**:
- `chunk_text(text, source, person_id)` - Chunk raw text
- `chunk_analysis(analysis_data)` - Chunk JSON analysis
- `chunk_profile(profile_data)` - Chunk YAML profile
- `merge_chunks(chunks)` - Merge small chunks

**Configuration**:
- Chunk size: 300 chars (default)
- Overlap: 100 chars (default)
- Sentence-aware: true (default)

### 3. VectorStore (`vector_store.py`)
**Purpose**: Manage FAISS indices

**Key Methods**:
- `create_person_store(person_id)` - Create index
- `add_documents(person_id, chunks, embeddings)` - Index
- `search(person_id, query_embedding, k)` - Search
- `delete_person(person_id)` - Delete
- `save(path)` - Persist
- `load(path)` - Load

**Storage**:
- FAISS indices
- JSON metadata
- NumPy embeddings

### 4. Retriever (`retriever.py`)
**Purpose**: Semantic search with filtering

**Key Methods**:
- `retrieve_context(person_id, query, k)` - Main search
- `retrieve_similar_analysis(person_id, analysis, k)` - Similar analyses
- `retrieve_historical_insights(person_id, days, limit)` - Historical
- `retrieve_by_source(person_id, source, limit)` - By source
- `retrieve_by_metadata(person_id, filters, limit)` - By metadata
- `batch_retrieve(person_id, queries, k)` - Multiple queries

**Features**:
- Similarity threshold: 0.5 (configurable)
- Recency weighting: 0.3 (configurable)
- Source filtering
- Temporal filtering

### 5. PersonMemory (`memory_manager.py`)
**Purpose**: Profile and session management

**Key Methods**:
- `add_session(date, transcription, analysis)` - Store session
- `get_sessions(limit, days)` - Retrieve sessions
- `get_trends(days)` - Analyze trends
- `add_insight(text, category)` - Store insight
- `get_profile()` - Get profile
- `export_profile(format)` - Export as YAML/JSON
- `save_to_file(path)` - Save to disk
- `load_from_file(path)` - Load from disk

**Data**:
- Sessions (chronological)
- Insights (categorized)
- Profile (aggregated)
- Trends (analysis)

### 6. RAGPipeline (`rag_pipeline.py`)
**Purpose**: Orchestrate complete workflow

**Key Methods**:
- `ingest_documents(person_id, documents)` - Ingest
- `prepare_context(person_id, query, k)` - Retrieve context
- `retrieve_and_augment(person_id, analysis)` - Augment analysis
- `generate_rag_prompt(person_id, query)` - Generate prompt
- `load_person_store(person_id)` - Load store
- `get_pipeline_stats(person_id)` - Stats

**Workflow**:
1. Ingest documents
2. Chunk text
3. Embed chunks
4. Index in FAISS
5. Store metadata
6. Retrieve on query
7. Format context
8. Generate prompt

---

## Performance Quick Reference

### Operation Times (MacBook M1)
| Operation | Time |
|-----------|------|
| Embed 1 text | 50ms |
| Embed 32 texts | 100ms |
| FAISS search | 2ms |
| Full ingestion (5KB) | 150ms |
| Context retrieval | 60ms |

### Memory Usage
| Component | Size |
|-----------|------|
| Model | 300 MB |
| Per-person (10k chunks) | 30 MB |
| Typical system | 500-1000 MB |

### Scaling
- Single person: <500 MB
- 10 people: <1 GB
- 100 people: 1-5 GB
- 1000+ people: Distributed required

---

## Integration Checklist

### With Mistral Analyzer
- [ ] Load RAG pipeline in analyzer
- [ ] Generate augmented prompts
- [ ] Include historical context
- [ ] Format for Mistral

### With Profile Manager
- [ ] Update vector store on new analysis
- [ ] Retrieve context for insights
- [ ] Maintain person profiles
- [ ] Export/import capabilities

### With Workflow
- [ ] RAG runs in pipeline
- [ ] Session-based ingestion
- [ ] Continuous learning
- [ ] Trend tracking

### Deployment
- [ ] Dependencies installed
- [ ] Configuration reviewed
- [ ] Tests passing
- [ ] Storage configured
- [ ] Logging enabled
- [ ] Performance validated

---

## Learning Path

### Beginner
1. Read README.md
2. Run example-integration.py
3. Review RAG-USAGE-GUIDE.md - Quick Start
4. Try basic ingestion example

### Intermediate
1. Study RAG-ARCHITECTURE.md
2. Review RAG-API-REFERENCE.md
3. Run all examples
4. Implement basic integration

### Advanced
1. Study component implementations
2. Review test cases
3. Study RAG-PERFORMANCE.md
4. Implement custom components
5. Optimize for your use case

---

## Common Tasks

### Ingest a New Person
```python
pipeline.ingest_documents(person_id, documents)
```
See: [RAG-USAGE-GUIDE.md](RAG-USAGE-GUIDE.md) - "End-to-End Workflow"

### Retrieve Context
```python
context = pipeline.prepare_context(person_id, query)
```
See: [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#prepare_context)

### Generate Mistral Prompt
```python
prompt = pipeline.generate_rag_prompt(person_id, query)
```
See: [example-integration.py](example-integration.py) - Example 2

### Get Trends
```python
trends = memory.get_trends(days=30)
```
See: [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#get_trends)

### Export Profile
```python
yaml_export = memory.export_profile(format="yaml")
```
See: [RAG-API-REFERENCE.md](RAG-API-REFERENCE.md#export_profile)

---

## Resources

### External Links
- [FAISS Documentation](https://faiss.ai/)
- [Sentence Transformers](https://www.sbert.net/)
- [HuggingFace Models](https://huggingface.co/models)

### Internal Links
- Project Root: `/squads/behavioral-analysis/`
- Mistral Analyzer: `/scripts/analyzer-mistral.py`
- Quick Analyze: `/quick-analyze.py`

---

## Support

### Getting Help
1. Check the appropriate documentation file
2. Search code examples in [example-integration.py](example-integration.py)
3. Review test cases in [test_rag.py](test_rag.py)
4. Check troubleshooting in [README.md](README.md)

### Reporting Issues
- Include error message
- Show code example
- Check documentation first
- Review relevant test cases

---

**Last Updated**: 2026-02-03
**Version**: 1.0.0
**Status**: Production Ready
