# analyze-with-rag Task

## Overview
Performs comprehensive behavioral analysis on audio transcriptions with RAG (Retrieval-Augmented Generation) context. Combines historical context retrieval with Mistral 7B language model for accurate DISC/MBTI/Enneagram profiling.

## Task ID
`analyze-with-rag`

## Category
Analysis

## Status
Active

## Version
1.0.0

## Purpose
Execute behavioral analysis with historical context awareness, ensuring consistent and accurate personality profiling across multiple sessions and dimensions.

## Input Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `person_id` | string | Yes | N/A | Unique identifier for the person being analyzed |
| `audio_file` | string OR object | Yes | N/A | File path to audio or transcript object with `text` property |
| `transcript` | string | No | N/A | Pre-computed transcript (bypasses Whisper transcription) |
| `framework` | enum | No | `all` | Analysis framework: `disc`, `mbti`, `enneagram`, or `all` |
| `confidence_threshold` | float | No | 0.7 | Minimum confidence score required for reporting findings |
| `rag_context_limit` | integer | No | 5 | Number of historical contexts to retrieve |
| `session_id` | string | No | auto-generated | Session identifier for tracking |
| `tags` | array | No | [] | Custom tags for categorizing analysis |
| `metadata` | object | No | {} | Additional metadata to store with analysis |

## Output Schema

### Analysis Result
```json
{
  "session_id": "string",
  "person_id": "string",
  "timestamp": "ISO 8601",
  "frameworks_analyzed": ["disc", "mbti", "enneagram"],
  "analysis": {
    "disc": {
      "profile": "D-dominant|I-influence|S-steadiness|C-conscientiousness",
      "primary_driver": "string",
      "secondary_driver": "string",
      "scores": {
        "dominance": 0.0-1.0,
        "influence": 0.0-1.0,
        "steadiness": 0.0-1.0,
        "conscientiousness": 0.0-1.0
      },
      "confidence": 0.0-1.0,
      "description": "string"
    },
    "mbti": {
      "type": "4-letter code (e.g., ENTJ)",
      "preference_confidence": {
        "extraversion_introversion": 0.0-1.0,
        "sensing_intuition": 0.0-1.0,
        "thinking_feeling": 0.0-1.0,
        "judging_perceiving": 0.0-1.0
      },
      "confidence": 0.0-1.0,
      "description": "string"
    },
    "enneagram": {
      "type": 1-9,
      "wing": 1-9,
      "center": "head|heart|gut",
      "scores": {
        "type_1": 0.0-1.0,
        "type_2": 0.0-1.0,
        "type_3": 0.0-1.0,
        "type_4": 0.0-1.0,
        "type_5": 0.0-1.0,
        "type_6": 0.0-1.0,
        "type_7": 0.0-1.0,
        "type_8": 0.0-1.0,
        "type_9": 0.0-1.0
      },
      "confidence": 0.0-1.0,
      "description": "string"
    }
  },
  "communication_style": {
    "primary_style": "string",
    "verbal_patterns": ["pattern1", "pattern2"],
    "pace": "fast|moderate|deliberate",
    "tone": "direct|diplomatic|balanced",
    "clarity_score": 0.0-1.0
  },
  "rag_context": {
    "retrieved_sessions": integer,
    "context_similarity": 0.0-1.0,
    "relevant_patterns": ["pattern1", "pattern2"]
  },
  "confidence_summary": {
    "average": 0.0-1.0,
    "disc": 0.0-1.0,
    "mbti": 0.0-1.0,
    "enneagram": 0.0-1.0
  },
  "insights": [
    "insight1",
    "insight2"
  ],
  "processing": {
    "duration_ms": integer,
    "model_used": "mistral-7b",
    "rag_queries": integer,
    "errors": ["error1", "error2"]
  }
}
```

## Process Flow

### 1. Input Validation
- Validate `person_id` exists or create new profile
- Verify audio file exists or transcript is provided
- Check framework parameter is valid
- Validate confidence thresholds are within 0-1 range

### 2. Transcription (if needed)
- If `audio_file` provided and no `transcript`:
  - Use Whisper to transcribe audio
  - Extract speaker segments if multiple speakers
  - Cache transcription result

### 3. RAG Context Retrieval
- Query vector store for similar past analyses
- Retrieve up to `rag_context_limit` contexts
- Score relevance of retrieved contexts
- Prepare context for LLM augmentation

### 4. Behavioral Analysis
- **DISC Analysis**: Apply rule-based and AI-enhanced scoring
  - Extract linguistic indicators of dominance, influence, steadiness, conscientiousness
  - Calculate confidence scores
  - Cross-reference with RAG context

- **MBTI Analysis**: Identify personality preferences
  - Introversion vs Extraversion indicators
  - Sensing vs Intuition patterns
  - Thinking vs Feeling decision-making
  - Judging vs Perceiving organization

- **Enneagram Analysis**: Determine core type
  - Identify motivations and fears
  - Map to 9 types
  - Determine wing (±1 type)
  - Assess center dominance (head, heart, gut)

### 5. Communication Style Assessment
- Analyze verbal patterns
- Assess pace (fast, moderate, deliberate)
- Evaluate tone (direct, diplomatic, balanced)
- Score clarity and coherence

### 6. Confidence Calculation
- Per-framework confidence scoring
- Overall confidence averaging
- Flags for low-confidence results
- Recommendations for additional sessions

### 7. Result Aggregation
- Combine all framework results
- Generate insights from patterns
- Create summary
- Prepare for storage

### 8. Output Generation
- Format result according to schema
- Include processing metadata
- Attach error logs if applicable
- Return complete analysis object

## Error Handling

### Recovery Strategies

| Error | Fallback | Action |
|-------|----------|--------|
| Audio transcription fails | Use provided transcript or skip | Log error, continue if transcript available |
| RAG retrieval fails | Continue without context | Reduce confidence threshold, log warning |
| Model inference error | Return previous profile | Retry up to max_retries, escalate |
| Low confidence score | Flag for review | Still return results with confidence warning |
| Invalid framework | Default to `all` | Log invalid request |
| Missing person profile | Create new profile | Initialize with analysis data |

### Error Response
```json
{
  "session_id": "string",
  "person_id": "string",
  "status": "error",
  "errors": [
    {
      "code": "ERROR_CODE",
      "message": "Human readable error",
      "severity": "warning|error|critical",
      "recovery_attempted": true,
      "fallback_used": "description"
    }
  ],
  "partial_results": {}
}
```

## Configuration

### Default Configuration
```yaml
analyze_with_rag:
  timeout: 3600  # seconds
  max_retries: 2
  retry_delay: 5
  cache_enabled: true
  cache_ttl: 86400  # 24 hours

  rag:
    top_k: 5
    min_similarity: 0.5
    context_window: 2000  # tokens

  models:
    mistral:
      temperature: 0.3
      top_p: 0.9
      max_tokens: 2000

  confidence:
    disc: 0.75
    mbti: 0.70
    enneagram: 0.65
    minimum_for_reporting: 0.70

  frameworks:
    disc:
      enabled: true
      indicators_required: 5
    mbti:
      enabled: true
      indicators_required: 4
    enneagram:
      enabled: true
      indicators_required: 4
```

## Performance Characteristics

- **Latency**: 3-10 seconds (with RAG retrieval)
- **Throughput**: 10 analyses/minute per agent instance
- **Memory**: ~2GB (model loaded in memory)
- **Cache Hit Rate**: ~60% (prevents re-analysis)
- **Typical tokens**: 1200-1800 per analysis

## Success Criteria

- All specified frameworks analyzed successfully
- Average confidence score >= 0.70
- Processing completes within timeout
- No critical errors in error array
- RAG context retrieved and applied

## Usage Examples

### Example 1: Basic DISC Analysis
```bash
curl -X POST http://localhost:8000/tasks/analyze-with-rag \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "audio_file": "/data/recordings/person_001_2026_02_03.mp3",
    "framework": "disc"
  }'
```

### Example 2: Full Analysis with Transcript
```bash
curl -X POST http://localhost:8000/tasks/analyze-with-rag \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "transcript": "I prefer direct communication and focus on results...",
    "framework": "all",
    "confidence_threshold": 0.75,
    "tags": ["important", "quarterly-review"]
  }'
```

### Example 3: Re-analyze with Updated Context
```bash
curl -X POST http://localhost:8000/tasks/analyze-with-rag \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "transcript": "Recent transcript text",
    "framework": "all",
    "rag_context_limit": 10,
    "session_id": "session_2026_02_03_review"
  }'
```

## Integration Points

### Input Sources
- **Audio Files**: MP3, WAV, M4A (via Whisper)
- **Transcripts**: Text or pre-computed transcripts
- **Person Profiles**: Existing profiles in storage

### Output Destinations
- Analysis results database
- Person profile updates (via update-profile task)
- Insights generation pipeline
- Dashboard visualization

### External Dependencies
- Mistral 7B model (via Ollama)
- Whisper transcription service
- FAISS vector store
- RAG pipeline
- Person profile storage

## Elicit Flag
**Value**: `true`

The system will request user input if:
- Confidence score falls below threshold for critical decision
- Framework selection ambiguous based on data
- Multiple competing profiles with similar confidence
- Manual verification needed before proceeding

## Related Tasks
- `generate-insights`: Process analysis results into behavioral insights
- `update-profile`: Save analysis to person's profile
- `view-history`: Retrieve historical analyses
- `compare-profiles`: Compare two analyses

## Monitoring & Metrics

Track these metrics for performance:
- Analyses completed per hour
- Average processing time
- Average confidence score
- Framework distribution (DISC vs MBTI vs Enneagram)
- Error rate and error types
- Cache hit rate
- Model inference latency

## Troubleshooting

### Low Confidence Scores
- Request additional audio recordings
- Verify transcription quality
- Check for linguistic pattern clarity
- Consider multiple sessions for convergence

### RAG Context Not Retrieved
- Verify vector store is populated
- Check similarity threshold settings
- Ensure previous analyses are indexed
- Review chunking strategy

### Slow Processing
- Check model inference latency
- Monitor system resources (GPU/CPU)
- Review batch sizes
- Enable caching for repeated queries

## Security & Privacy
- Encrypt person_id in logs
- Don't store raw audio in analysis results
- Comply with data retention policies
- Audit all profile access

## Version History
- **1.0.0** (2026-02-03): Initial release with Mistral 7B and RAG context
