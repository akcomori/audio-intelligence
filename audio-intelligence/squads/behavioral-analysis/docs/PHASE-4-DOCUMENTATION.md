# PHASE 4: AIOS Framework Integration Documentation

**Status**: Complete
**Version**: 1.0.0
**Date**: February 3, 2026
**Author**: Audio Intelligence Team

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Installation & Setup](#installation--setup)
5. [Usage Guide](#usage-guide)
6. [Dashboard Guide](#dashboard-guide)
7. [Workflow Orchestration](#workflow-orchestration)
8. [Task Definitions](#task-definitions)
9. [Integration Points](#integration-points)
10. [Troubleshooting](#troubleshooting)
11. [Deployment Guide](#deployment-guide)
12. [Performance Tuning](#performance-tuning)

---

## Overview

PHASE 4 delivers a complete AIOS (Autonomous Intelligence Orchestration System) framework integration for the Audio Intelligence system. This phase introduces:

- **Agent Definition**: Specialized behavioral-analyzer agent with multi-dimensional profiling
- **Task Orchestration**: Two core tasks (analyze-with-rag and generate-insights)
- **Workflow Automation**: End-to-end audio-to-profile workflow with RAG context
- **Visual Dashboard**: Production-ready web interface for profile viewing and analysis
- **Configuration Management**: Centralized orchestration and dashboard settings

### Key Features

✓ Retrieval-Augmented Generation (RAG) context for analysis
✓ Multi-framework behavioral analysis (DISC, MBTI, Enneagram)
✓ Comprehensive error handling and retry logic
✓ Real-time dashboard with trend analysis
✓ Configurable execution pipelines
✓ Parallel task execution
✓ Historical data tracking
✓ Export capabilities

---

## Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Audio Intelligence System                        │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
            ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
            │ Audio Input  │  │ Transcripts  │  │ API/Webhooks │
            └──────────────┘  └──────────────┘  └──────────────┘
                    │               │               │
                    └───────────────┼───────────────┘
                                    │
                        ┌───────────────────────┐
                        │ Workflow Orchestrator │
                        │ (audio-to-profile-rag)│
                        └───────────────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
   ┌─────────────┐         ┌─────────────────┐         ┌─────────────┐
   │ Transcription│         │ Behavioral Analyzer │       │ RAG Pipeline│
   │   (Whisper) │         │ (Mistral 7B)        │       │   (FAISS)   │
   └─────────────┘         └─────────────────┘         └─────────────┘
        │                           │                           │
        └───────────────────────────┼───────────────────────────┘
                                    │
                        ┌───────────────────────┐
                        │ Profile Storage       │
                        │ (YAML/JSON)           │
                        └───────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
            ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
            │ Dashboard    │  │ Reports      │  │ API Endpoint │
            └──────────────┘  └──────────────┘  └──────────────┘
```

### Component Relationships

```
Agent (behavioral-analyzer)
    ├── Tool: analyze-with-rag
    │   └── Uses: Mistral 7B, RAG, FAISS
    ├── Tool: generate-insights
    ├── Tool: update-profile
    ├── Tool: view-history
    └── Tool: compare-profiles

Workflow (audio-to-profile-rag)
    ├── Step 1: Validate input
    ├── Step 2: Load profile
    ├── Step 3: Transcribe audio
    ├── Step 4: Retrieve RAG context
    ├── Step 5: Analyze with RAG (calls agent)
    ├── Step 6: Generate insights (calls agent)
    ├── Step 7: Update profile
    ├── Step 8: Store session
    └── Step 9: Export results

Dashboard
    ├── Sidebar: People list & search
    ├── Main view: Profiles & metrics
    ├── History: Timeline of analyses
    ├── Insights: Patterns & recommendations
    └── Controls: Actions & exports
```

---

## Components

### 1. Behavioral Analyzer Agent (`agents/behavioral-analyzer.yaml`)

**Purpose**: Central agent for behavioral analysis orchestration

**Key Properties**:
- **ID**: `behavioral-analyzer`
- **Model**: Mistral 7B (via Ollama)
- **Vector Store**: FAISS (for RAG)
- **Storage**: YAML profiles

**Capabilities**:
- Audio transcription analysis
- DISC behavioral profiling
- MBTI personality identification
- Enneagram typing
- Historical context retrieval
- Profile synthesis
- Trend analysis

**Tools**:
1. `analyze-with-rag`: Run analysis with context
2. `generate-insights`: Create behavioral insights
3. `update-profile`: Save to profile
4. `view-history`: Retrieve past analyses
5. `compare-profiles`: Compare two profiles

### 2. Task Definitions

#### Task 1: `analyze-with-rag.md`

Performs behavioral analysis with RAG context augmentation.

**Inputs**:
- `person_id` (required): Person identifier
- `audio_file` (required): Audio or transcript
- `framework` (optional): `disc`, `mbti`, `enneagram`, or `all`
- `confidence_threshold` (optional): Minimum confidence (default: 0.7)

**Outputs**:
- Complete analysis results with confidence scores
- DISC, MBTI, Enneagram profiles
- Communication style assessment
- RAG context applied

**Process Flow**:
1. Validate input
2. Transcribe audio (if needed)
3. Retrieve RAG context
4. Execute behavioral analysis
5. Calculate confidence scores
6. Return results

#### Task 2: `generate-insights.md`

Creates synthesized behavioral insights from analysis results.

**Inputs**:
- `person_id` (required)
- `analysis_results` (required): Array of analyses
- `depth_level` (optional): `basic`, `intermediate`, `advanced`
- `frameworks` (optional): Which frameworks to include

**Outputs**:
- Comprehensive insights document
- Identified patterns
- Strengths & growth areas
- Actionable recommendations
- Trend analysis

**Depth Levels**:
- **Basic**: Summary insights, high-level recommendations
- **Intermediate**: Detailed analysis with examples
- **Advanced**: In-depth with interdependencies, roadmap

### 3. Workflow: `audio-to-profile-rag.yaml`

End-to-end orchestration from audio to profile update.

**Steps**:
1. **Validate Input** (30s timeout)
   - Verify person_id
   - Check audio file
   - Initialize session

2. **Load Profile** (60s timeout)
   - Load existing profile or create new
   - Load historical analyses
   - Calculate baseline

3. **Transcribe Audio** (600s timeout)
   - Use Whisper for transcription
   - Extract speakers
   - Parallel: Extract audio features, detect language

4. **Retrieve RAG Context** (60s timeout)
   - Query vector store
   - Rank by similarity
   - Prepare context window

5. **Analyze with RAG** (300s timeout)
   - Execute behavioral analysis
   - Parallel: Extract communication style, analyze sentiment

6. **Generate Insights** (120s timeout)
   - Create behavioral insights
   - Identify patterns
   - Generate recommendations

7. **Update Profile** (60s timeout)
   - Save analysis to profile
   - Update historical trends
   - Version tracking

8. **Store Session** (60s timeout)
   - Create session record
   - Index for RAG
   - Log metrics
   - Parallel: Backup data

9. **Export Results** (120s timeout)
   - Export JSON
   - Export Markdown
   - Export PDF
   - Parallel: Generate charts, create dashboard snapshot

### 4. Dashboard (`dashboard/`)

**Files**:
- `index.html`: Main UI structure
- `styles.css`: Production-ready styling
- `app.js`: Client-side logic
- `config.yaml`: Dashboard configuration

**Features**:
- Real-time profile viewing
- Historical analysis timeline
- Trend visualization with charts
- Pattern identification
- Recommendations display
- Multi-person support
- Data export/import

**Tech Stack**:
- HTML5
- CSS3 (modern, responsive)
- Vanilla JavaScript (no frameworks)
- Chart.js for visualizations
- LocalStorage for persistence

---

## Installation & Setup

### Prerequisites

- Node.js >= 18.0.0
- Python >= 3.8.0
- Mistral 7B model (via Ollama)
- FAISS for vector search
- Whisper for transcription

### Step 1: Install Dependencies

```bash
# Python dependencies
cd /Users/macarturomori/projetos-a/audio-intelligence
pip install -r requirements.txt

# Node dependencies (if needed)
npm install chart.js
```

### Step 2: Verify Ollama & Model

```bash
# Start Ollama (if not running)
ollama serve

# In another terminal, pull Mistral
ollama pull mistral:7b

# Verify
curl http://localhost:11434/api/tags
```

### Step 3: Initialize RAG Vector Store

```bash
python squads/behavioral-analysis/rag/test_rag.py
```

### Step 4: Verify Configuration

```bash
# Check orchestration config
cat squads/behavioral-analysis/orchestration-config.yaml

# Check dashboard config
cat squads/behavioral-analysis/dashboard/config.yaml
```

### Step 5: Start Dashboard

```bash
# Simple Python HTTP server
cd squads/behavioral-analysis/dashboard
python -m http.server 8000

# Or using Node.js
npx http-server -p 8000

# Visit: http://localhost:8000
```

---

## Usage Guide

### Running a Complete Workflow

#### Via CLI

```bash
python /Users/macarturomori/projetos-a/audio-intelligence/squads/behavioral-analysis/scripts/run-audio-analysis.sh \
  --person-id person_001 \
  --person-name "John Doe" \
  --audio-file /path/to/recording.mp3 \
  --framework all \
  --tags "quarterly-review"
```

#### Via API

```bash
curl -X POST http://localhost:8000/workflows/audio-to-profile-rag \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "person_name": "John Doe",
    "audio_file": "/path/to/recording.mp3",
    "framework": "all",
    "session_tags": ["quarterly-review"]
  }'
```

### Running Individual Tasks

#### Analyze with RAG

```bash
curl -X POST http://localhost:8000/tasks/analyze-with-rag \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "audio_file": "/path/to/recording.mp3",
    "framework": "all",
    "confidence_threshold": 0.75
  }'
```

#### Generate Insights

```bash
curl -X POST http://localhost:8000/tasks/generate-insights \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "analysis_results": [analysis1, analysis2, analysis3],
    "depth_level": "intermediate",
    "language": "en"
  }'
```

### Python Integration

```python
from squads.behavioral-analysis.rag import RAGPipeline
from squads.behavioral-analysis.analyzer import BehavioralAnalyzer

# Initialize
rag = RAGPipeline()
analyzer = BehavioralAnalyzer()

# Load person data
person_id = "person_001"
context = rag.retrieve_context(person_id, transcript)

# Run analysis
result = analyzer.analyze_with_rag(
    person_id=person_id,
    transcript=transcript,
    rag_context=context,
    framework="all"
)

# Generate insights
insights = analyzer.generate_insights(
    person_id=person_id,
    analysis_results=[result],
    depth_level="intermediate"
)
```

---

## Dashboard Guide

### Accessing the Dashboard

1. Start the HTTP server:
```bash
cd /Users/macarturomori/projetos-a/audio-intelligence/squads/behavioral-analysis/dashboard
python -m http.server 8000
```

2. Open browser: `http://localhost:8000`

### Main Interface

#### Sidebar
- **Logo**: Branding and title
- **Search**: Find people by name
- **People List**: All analyzed people
- **Action Buttons**:
  - "New Analysis" - Start new analysis
  - "Export Data" - Download all data

#### Top Bar
- **Person Name**: Currently selected person
- **Metadata**:
  - Total analyses count
  - Last analysis date

#### Main Content Area

**Profile Section**:
- DISC Profile Card
  - Radar chart visualization
  - Profile type (e.g., "D-dominant")
  - Confidence score bar
  - Description

- MBTI Profile Card
  - Bar chart of preferences
  - Type code (e.g., "ENTJ")
  - Preference strengths
  - Confidence score

- Enneagram Profile Card
  - Doughnut chart of type scores
  - Type and wing (e.g., "8w7")
  - Center dominance
  - Confidence score

**Analysis History**:
- Timeline of all analyses
- Filterable by framework
- Shows date, frameworks, and confidence

**Insights Section**:
- Key Patterns: Recurring behavioral themes
- Strengths: Identified capabilities
- Growth Areas: Development opportunities
- Recommendations: Actionable suggestions with priority levels

**Trends Chart**:
- Line chart showing confidence over time
- Consistency metrics
- Average confidence
- Latest update timestamp

**Controls**:
- Analyze New Audio
- Upload Audio File
- Export Profile (JSON/CSV/PDF)
- Delete Person

### Modals

#### New Analysis Modal
- Person name field
- Audio file upload
- Framework selection
- Tags input
- Submit button

#### Upload Audio Modal
- Drag-and-drop zone
- File selection
- Upload progress bar
- Status messages

### Data Management

#### Local Storage
Data is stored in browser's localStorage with prefix `audio-intelligence-`:
- `audio-intelligence-people`: List of all people
- `audio-intelligence-person-{id}`: Individual person profile
- `audio-intelligence-analyses-{id}`: Analyses for a person

#### Export Data
- JSON format with all people and analyses
- Includes timestamps and metadata
- Can be imported later

#### Import Data
- Load previous exports
- Merge with existing data
- Restore from backup

---

## Workflow Orchestration

### Workflow Execution

The `audio-to-profile-rag` workflow orchestrates the complete analysis pipeline.

#### Execution Modes

**Sequential Mode** (Default):
- Steps execute one after another
- Guaranteed state consistency
- Deterministic execution

**Parallel Mode** (Within steps):
- Some operations run in parallel
- Example: Transcription parallel with feature extraction
- Controlled via workflow definition

#### State Management

Workflow state is maintained through:
- Redis-backed state store
- Checkpoint support (every 5 steps)
- Resume capability on failure
- 24-hour TTL

#### Error Handling

**Retry Strategies**:
- Exponential backoff: 5s, 10s, 20s
- Max 2 retries per task
- Configurable per task type

**Fallback Steps**:
- AUDIO_INVALID → Save partial analysis
- TRANSCRIPTION_FAILED → Continue with provided transcript
- ANALYSIS_FAILED → Save partial results
- PROFILE_UPDATE_FAILED → Save session record

#### Monitoring & Logging

```yaml
Metrics tracked:
  - workflow_duration
  - step_durations
  - model_latency
  - rag_retrieval_time
  - confidence_scores
  - error_rate

Logs location:
  /Users/macarturomori/projetos-a/audio-intelligence/logs/orchestration.log

Log format:
  {
    "timestamp": "2026-02-03T14:30:00Z",
    "level": "info",
    "workflow_id": "wf_123",
    "task_id": "analyze-with-rag",
    "duration": 4523,
    "status": "success"
  }
```

---

## Task Definitions

### Task Schema

```yaml
task:
  id: task_id
  name: Human readable name
  category: analysis|synthesis|data-mutation|etc
  description: What the task does

  inputs:
    param_name:
      type: string|object|array|etc
      required: boolean
      description: Parameter description

  outputs:
    output_name:
      type: data type
      description: Output description

  process_flow:
    - Step description
    - Another step

  error_handling:
    - Error type: recovery strategy

  examples:
    - Input example
    - Expected output
```

### Available Tasks

1. **analyze-with-rag**
   - Category: Analysis
   - Timeout: 300s
   - Retries: 2
   - See: `tasks/analyze-with-rag.md`

2. **generate-insights**
   - Category: Synthesis
   - Timeout: 120s
   - Retries: 1
   - See: `tasks/generate-insights.md`

### Creating Custom Tasks

```yaml
task:
  id: custom-task
  name: Custom Analysis Task
  version: 1.0.0

  inputs:
    person_id:
      type: string
      required: true

  outputs:
    result:
      type: object

  process_flow:
    - Validate input
    - Load data
    - Process
    - Return result
```

---

## Integration Points

### Input Integrations

1. **Audio Files**: MP3, WAV, M4A, OGG
   - Via Whisper transcription
   - Via dashboard file upload
   - Via API endpoint

2. **Transcripts**: Text input
   - Direct text submission
   - JSON transcript object
   - Pre-computed transcripts

3. **Person Profiles**: Existing data
   - YAML storage
   - JSON format
   - Database queries

### Output Integrations

1. **Profile Storage**: Local YAML files
   - Path: `data/profiles/`
   - Format: YAML with person structure
   - Versioning supported

2. **Analysis Results**: JSON
   - Complete analysis data
   - Confidence scores
   - Metadata

3. **Insights Documents**: Markdown + JSON
   - Human-readable format
   - Exportable
   - Sharable

4. **Dashboard**: Web UI
   - Real-time visualization
   - Interactive charts
   - Data filtering

5. **Exports**: Multiple formats
   - JSON: Raw data
   - CSV: Tabular format
   - PDF: Formatted report

### External Services

1. **Mistral 7B** (via Ollama)
   - Endpoint: `http://localhost:11434`
   - Model: `mistral:7b`
   - Timeout: 300s

2. **Whisper** (Transcription)
   - Local or OpenAI API
   - Languages: en, pt, es, fr
   - Model: base

3. **FAISS** (Vector Store)
   - Local file storage
   - Embedding model: all-minilm-l6-v2
   - Max vectors: 100k

---

## Troubleshooting

### Common Issues

#### 1. Ollama Model Not Found

**Error**: `Error: mistral:7b model not found`

**Solution**:
```bash
ollama pull mistral:7b
ollama list  # Verify
```

#### 2. Transcription Fails

**Error**: `Whisper transcription failed`

**Solution**:
- Verify audio file format (should be: mp3, wav, m4a, ogg)
- Check audio duration (min: 10s, max: 1 hour)
- Verify Whisper installation: `pip install openai-whisper`

#### 3. RAG Context Not Retrieved

**Error**: `Failed to retrieve RAG context`

**Solution**:
- Verify FAISS index exists
- Check vector store path in config
- Run: `python rag/test_rag.py`
- Ensure previous analyses are indexed

#### 4. Low Confidence Scores

**Problem**: Analysis confidence < 0.70

**Solutions**:
- Provide longer audio recording (aim for 2-5 minutes)
- Record in quiet environment
- Analyze same person multiple times (need 3+ for convergence)
- Check transcription quality

#### 5. Dashboard Not Loading

**Error**: White screen or "Cannot load data"

**Solution**:
- Check browser console for errors (F12)
- Verify localStorage is enabled
- Clear browser cache: `Ctrl+Shift+Del`
- Check HTTP server is running on correct port

#### 6. Memory Issues

**Error**: `Out of memory` or system slowness

**Solutions**:
- Reduce `maxHistoryItems` in dashboard config
- Increase system RAM
- Enable caching in orchestration config
- Monitor with: `top -l 1 | grep "Mem"`

#### 7. Performance Issues

**Problem**: Slow analysis or dashboard

**Solutions**:
- Check Ollama server status
- Monitor network latency
- Verify FAISS index size
- Check disk I/O: `iotop`
- Enable parallelism in orchestration config

### Debug Mode

Enable debug mode in `orchestration-config.yaml`:

```yaml
system:
  debugMode: true
  logLevel: debug
```

Then check logs:
```bash
tail -f /Users/macarturomori/projetos-a/audio-intelligence/logs/orchestration.log
```

### Testing

Run diagnostic tests:

```bash
# Test Ollama
curl http://localhost:11434/api/tags

# Test RAG
python squads/behavioral-analysis/rag/test_rag.py

# Test workflow
python scripts/test-workflow.py

# Test dashboard data
# Open browser console and check:
# console.log(StorageManager.getPeople())
```

---

## Deployment Guide

### Local Deployment

1. **Verify all components are installed**
   ```bash
   python --version  # >= 3.8
   node --version     # >= 18 (if using Node server)
   ollama --version
   ```

2. **Start Ollama server**
   ```bash
   ollama serve
   ```

3. **Initialize data directories**
   ```bash
   mkdir -p data/{profiles,analyses,metrics}
   mkdir -p logs
   ```

4. **Start dashboard**
   ```bash
   cd squads/behavioral-analysis/dashboard
   python -m http.server 8000
   ```

5. **Verify system health**
   ```bash
   curl http://localhost:8000  # Dashboard
   curl http://localhost:11434/api/tags  # Ollama
   ```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY squads/behavioral-analysis /app/behavioral-analysis
COPY data /app/data

EXPOSE 8000 11434

CMD ["python", "-m", "http.server", "8000"]
```

Build and run:
```bash
docker build -t audio-intelligence .
docker run -p 8000:8000 -p 11434:11434 audio-intelligence
```

### Production Considerations

- Use SSL/TLS (HTTPS)
- Implement authentication
- Set up monitoring and alerts
- Configure regular backups
- Use environment variables for secrets
- Implement rate limiting
- Set up log aggregation
- Monitor resource usage
- Implement horizontal scaling

---

## Performance Tuning

### Optimization Tips

#### 1. Model Optimization
```yaml
# orchestration-config.yaml
execution:
  parallelism: 4  # Increase for faster processing

task_execution:
  timeouts:
    analyze_with_rag: 300  # Adjust based on hardware
```

#### 2. Cache Management
```yaml
data:
  caching:
    enabled: true
    ttl: 3600
    maxSize: 50
```

#### 3. Resource Allocation
```yaml
resource_management:
  memory:
    maxPerTask: 2048
    maxTotal: 16384
  cpu:
    maxProcesses: 4
```

#### 4. Vector Store Optimization
- Batch index updates
- Periodic index optimization
- Limit search results (top_k: 5)

#### 5. Dashboard Performance
- Limit history items displayed
- Lazy load charts
- Enable chart.js animations selectively
- Compress data exports

### Benchmarks

Expected performance metrics:

| Operation | Latency | Notes |
|-----------|---------|-------|
| Transcription | 30-120s | Depends on audio length |
| RAG retrieval | 0.5-2s | FAISS search |
| Mistral analysis | 5-15s | Model inference |
| Insights generation | 2-5s | Post-processing |
| Dashboard render | <500ms | Chart.js rendering |
| **Total workflow** | **45-150s** | Typical end-to-end |

---

## Support & Resources

### Documentation Files
- Agent API: `docs/AGENT-API.md`
- Workflow API: `docs/WORKFLOW-API.md`
- RAG Guide: `rag/RAG-USAGE-GUIDE.md`
- Prompts: `prompts/prompt-engineering-guide.md`

### Test Files
- RAG tests: `rag/test_rag.py`
- Workflow tests: `tests/test-workflows.py`
- Integration tests: `tests/integration-tests.py`

### Example Data
- Sample profiles: `data/sample-profiles/`
- Test audio: `tests/test-audio/`
- Expected outputs: `tests/expected-outputs/`

### Contact & Issues
- Report bugs: GitHub Issues
- Feature requests: Discussions
- Documentation: Wiki

---

## Version History

### 1.0.0 (February 3, 2026)
- Initial release
- Behavioral analyzer agent
- analyze-with-rag and generate-insights tasks
- audio-to-profile-rag workflow
- Production dashboard
- Full orchestration configuration
- Comprehensive documentation

---

## License

MIT License - See LICENSE file for details

---

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

See CONTRIBUTING.md for guidelines.

---

## Acknowledgments

Built with:
- Mistral 7B (Mistral AI)
- Ollama (Local LLM serving)
- FAISS (Meta AI)
- OpenAI Whisper
- Chart.js
- AIOS Framework

---

**Last Updated**: February 3, 2026
**Status**: Production Ready
**Version**: 1.0.0
