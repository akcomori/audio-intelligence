# RAG Integration Instructions for Behavioral Analysis

## Overview
This document provides instructions for integrating Retrieval-Augmented Generation (RAG) with the behavioral analysis prompts. RAG enables context-aware analysis by retrieving relevant behavioral patterns, similar cases, and contextual information to enhance Mistral 7B analysis quality.

---

## RAG Architecture

### Components
1. **Vector Store**: FAISS index of behavioral patterns, case examples, and reference data
2. **Embeddings**: Sentence transformer embeddings for semantic search
3. **Retrieval**: Query expansion and multi-stage retrieval
4. **Augmentation**: Context integration into prompts
5. **Generation**: Enhanced analysis with LLM

### Data Sources for RAG
1. **Behavioral Pattern Database**: DISC indicators, MBTI patterns, Enneagram traits
2. **Case Examples**: Annotated examples of each type
3. **Historical Analyses**: Previous profile assessments (anonymized)
4. **Domain Knowledge**: Psychological frameworks and behavioral science research
5. **Linguistic Patterns**: Language features indexed by behavioral type

---

## Retrieval Strategy

### Step 1: Identify Query Dimensions
For incoming transcription, identify key query vectors:

```
Query Vectors = [
  "behavioral_patterns",
  "linguistic_markers",
  "communication_style",
  "decision_making",
  "motivation_indicators",
  "voice_patterns",
  "context_type"
]
```

### Step 2: Multi-Stage Retrieval

#### Stage 1: Semantic Search
Query the FAISS index for semantically similar behavioral patterns:

```
Query: "I decide quickly without consulting others"
Retrieved Patterns:
1. (similarity: 0.92) DISC Dominance indicators
2. (similarity: 0.89) MBTI J (Judging) preference
3. (similarity: 0.87) Enneagram Type 8 autonomy
4. (similarity: 0.84) Leadership decision-making style
```

#### Stage 2: Keyword Matching
Identify exact keyword matches in retrieved patterns:

```
Keywords: ["decide", "quickly", "without consulting"]
Matched Types:
- DISC D (Dominance): 5 keyword matches
- Enneagram 8: 4 keyword matches
- MBTI ENTJ: 3 keyword matches
```

#### Stage 3: Example Retrieval
Retrieve similar case examples:

```
Top 3 Similar Cases:
1. Speaker profile similar to ENTJ/D/Type 8 (similarity: 0.88)
2. Another decisive leader profile (similarity: 0.85)
3. Similar conflict pattern example (similarity: 0.79)
```

### Step 3: Relevance Ranking
Score retrieved items by relevance:

```
Relevance Score = (Semantic Similarity × 0.4) + (Keyword Match Score × 0.3) + (Contextual Fit × 0.3)
```

Select top-K most relevant items (K=5-10).

---

## Context Integration

### Context Window Management

#### Available Context Budget
```
Total Context: 4000 tokens
- System Prompt: 500 tokens
- User Instructions: 200 tokens
- Transcription: 1500-2000 tokens
- Retrieved Context: 500-800 tokens (remaining)
```

#### Priority of Information
1. **Direct Transcription**: 70% of context (primary data)
2. **Retrieved Patterns**: 20% of context (supporting evidence)
3. **Case Examples**: 10% of context (reference)

**Note**: Prioritize transcription content; use retrieval for enhancement, not replacement.

### Context Formatting

#### Format 1: Pattern Augmentation
Add retrieved patterns inline with prompts:

```
DISC Analysis Prompt:
"Analyze the following transcription for DISC patterns:

[TRANSCRIPTION]

Reference Patterns:
- Dominance keywords to watch for: [retrieved patterns]
- Influence indicators: [retrieved patterns]
- Steadiness indicators: [retrieved patterns]
- Conscientiousness indicators: [retrieved patterns]

Use these patterns as guidance, but ground analysis in actual transcription content."
```

#### Format 2: Example Injection
Add similar case examples as reference:

```
"For reference, here is a similar speaker profile from our database:

Example Type 8 (Challenger) Profile:
[Retrieved Example]

Compare this with the current transcription to identify similarities and differences."
```

#### Format 3: Confidence Calibration
Use retrieved frequency data to calibrate confidence:

```
"In our analysis database, speakers with this pattern distribution typically:
- Show DISC D confidence of 0.75-0.90 (current transcription suggests 0.82)
- Map to MBTI ENTJ/ESTJ (support for ENTJ pattern)
- Correlate with Enneagram Type 8 (high probability)"
```

---

## Handling Retrieved Information

### Conflicting Information

#### Scenario 1: Retrieved Patterns Conflict with Transcription
**Resolution**:
1. Prioritize transcription evidence (ground truth)
2. Note conflict explicitly: "While typical Type 8 patterns suggest X, this transcription shows Y"
3. Explain divergence: "This may indicate Type 8w9 variant" or "Situational adaptation"
4. Don't force transcription into patterns

#### Scenario 2: Retrieved Examples Don't Match Perfectly
**Resolution**:
1. Use examples as reference, not blueprint
2. Note differences explicitly
3. Explain why current case differs: "Unlike example Case A, this speaker..."
4. Validate analysis through independent assessment

#### Scenario 3: Retrieved Frequency Data Contradicts Analysis
**Resolution**:
1. Ground in transcription evidence first
2. Note statistical rarity if applicable: "While less common than Type 3, Type 4 pattern is evident here"
3. Explore why transcription diverges from typical distribution
4. Maintain objectivity over statistical expectation

### Integration with Historical Data

#### Using Historical Patterns
1. **Enrichment**: Use historical patterns to recognize subtle indicators
2. **Validation**: Compare current assessment with similar historical cases
3. **Confidence**: Increase confidence when current pattern matches historical frequency
4. **Outliers**: Identify when current case is statistical outlier

#### Privacy Considerations
- Use anonymized historical data only
- Aggregate patterns; never reference specific previous speakers
- Focus on pattern frequency, not individual cases

---

## Context Persistence

### Multi-Turn Analysis

#### First Turn: Initial Analysis
1. Retrieve patterns specific to initial transcription
2. Generate DISC, MBTI, Enneagram analyses
3. Store context in memory

#### Subsequent Turns: Refinement
1. Include previous assessment in context
2. Retrieve new patterns for refinement areas
3. Generate focused follow-up analysis
4. Compare with previous assessment

**Example**:
```
Turn 1: "Analyze this 5-minute transcription"
→ DISC D (75), I (45), S (35), C (55)
→ MBTI ENTJ (high confidence)
→ Enneagram Type 8 (moderate confidence)

Turn 2: "Can you assess stress indicators and growth areas?"
→ Retrieve historical stress patterns for Type 8
→ Retrieve Type 2 growth patterns (Type 8 growth point)
→ Generate contextual follow-up analysis
```

### Context Degradation
As context persists, manage:
1. **Token Accumulation**: Summarize old context to preserve tokens
2. **Relevance Decay**: Re-retrieve relevant patterns after significant conversation
3. **Consistency**: Ensure follow-up analyses build on previous, not contradict

---

## Retrieval Configuration

### RAG Parameters

#### Embedding Model
```
Model: sentence-transformers/all-MiniLM-L6-v2
- Dimensions: 384
- Fast inference
- Multilingual support
- Good for behavioral patterns
```

#### Vector Store
```
Type: FAISS (Facebook AI Similarity Search)
Index Type: Flat (exact search for behavioral patterns)
Metric: Cosine Similarity
Filtering: By framework (DISC, MBTI, Enneagram)
```

#### Retrieval Parameters
```
Top-K: 5-10 (retrieve 5-10 most relevant items)
Similarity Threshold: 0.70 (only include items with >0.70 similarity)
Query Expansion: Use synonym expansion for behavioral terms
Batch Processing: Retrieve in parallel for multiple frameworks
```

### Index Structure
```
FAISS Index Structure:
/
├── disc/
│   ├── dominance_patterns.npy
│   ├── influence_patterns.npy
│   ├── steadiness_patterns.npy
│   └── conscientiousness_patterns.npy
├── mbti/
│   ├── extraversion_patterns.npy
│   ├── introversion_patterns.npy
│   ├── sensing_patterns.npy
│   ├── intuition_patterns.npy
│   ├── thinking_patterns.npy
│   ├── feeling_patterns.npy
│   ├── judging_patterns.npy
│   └── perceiving_patterns.npy
├── enneagram/
│   ├── type_1_patterns.npy through type_9_patterns.npy
│   └── stress_growth_patterns.npy
├── examples/
│   ├── disc_examples.npy
│   ├── mbti_examples.npy
│   └── enneagram_examples.npy
├── linguistic/
│   ├── speech_patterns.npy
│   ├── linguistic_markers.npy
│   └── portuguese_patterns.npy
└── metadata/
    ├── pattern_index.json
    ├── example_index.json
    └── type_mappings.json
```

---

## Query Construction for RAG

### Query Templates

#### Template 1: Framework-Specific Query
```
"Find behavioral patterns that match this speech pattern:
[Speech segment]

Search for:
- DISC indicators (especially D and C)
- Linguistic markers of decision-making
- Confidence and authority language"
```

#### Template 2: Comparative Query
```
"Compare this speaker to known profiles:
[Speech segment]

Retrieve:
- MBTI types with similar cognitive patterns
- Enneagram types with similar motivations
- DISC styles with similar communication"
```

#### Template 3: Conflict Resolution Query
```
"Explain this pattern divergence:
- DISC suggests: Type D
- MBTI suggests: Type I
- Transcription shows: [Evidence]

Retrieve:
- Examples of D-I blends
- Situational adaptation patterns
- Stress indicators"
```

### Query Expansion
Expand behavioral queries with synonyms:

```
Original: "quick decision"
Expanded: ["rapid decision", "fast choice", "immediate action", "urgent determination"]

Each expanded query searches FAISS independently;
Results are merged and deduplicated.
```

---

## Mistral Integration

### Prompt Augmentation Strategy

#### Standard Prompt
```
Original prompt: [System prompt + framework prompt + transcription]
```

#### RAG-Augmented Prompt
```
Augmented prompt: [System prompt + framework prompt + retrieved patterns + transcription + examples]
```

**Insertion Point**: Add retrieved context before transcription, after framework-specific instructions.

### Output Quality Assurance

#### Validation Checks
1. **Consistency**: Does augmented analysis match non-augmented analysis?
2. **Hallucination**: Does Mistral reference retrieved content accurately?
3. **Confidence**: Are confidence scores realistic given retrieved patterns?

#### Hallucination Prevention
- Explicitly instruct: "Ground all assessments in the provided transcription only"
- Include: "Do not reference retrieved examples as if from transcription"
- Validate: Check output for unsupported claims

---

## Multilingual RAG

### Portuguese Language Support

#### Language Detection
```
1. Detect language: Portuguese or English
2. Route to appropriate retrieval index
3. Use language-specific patterns
4. Maintain bilingual embeddings
```

#### Portuguese-Specific Patterns
```
DISC Portuguese Patterns:
- "vamos fazer" → D indicator
- "as pessoas" → I indicator

MBTI Portuguese Patterns:
- "deixa eu pensar" → I preference
- "todo mundo" → E preference

Enneagram Portuguese Patterns:
- "deveria ser" → Type 1
- "como posso ajudar" → Type 2
```

#### Code-Switching Support
```
When Portuguese/English mixing detected:
1. Parse language boundaries
2. Apply patterns from both languages
3. Note language preference
4. Consider acculturation patterns
```

---

## Performance Optimization

### Caching Strategy

#### Cache Layer 1: Frequently Accessed Patterns
Cache top 100 most-retrieved patterns in memory:
- DISC core indicators
- MBTI dimensional patterns
- Enneagram core motivations

#### Cache Layer 2: Recent Queries
Cache results of recent queries (24-hour window):
- Allows fast retrieval for similar transcriptions
- Reduces FAISS search latency

#### Cache Invalidation
Invalidate cache when:
- New patterns added to index
- Framework definitions updated
- Significant time elapsed (weekly)

### Batch Processing
For multiple transcriptions:
1. Extract queries from all transcriptions
2. Dedup identical queries
3. Batch retrieve from FAISS
4. Distribute results back to individual analyses

---

## Evaluation Metrics

### RAG Quality Metrics

#### Retrieval Quality
```
Precision: % of retrieved items actually useful
Recall: % of relevant items successfully retrieved
MRR (Mean Reciprocal Rank): Average rank of first relevant item
```

#### Impact on Analysis
```
Accuracy: Does RAG improve assessment accuracy?
Confidence: Does RAG increase confidence appropriately?
Consistency: Does RAG increase consistency across similar cases?
Hallucination Rate: % of outputs with unsupported claims
```

#### User Satisfaction
```
Relevance: Are retrieved patterns helpful?
Coherence: Does integration read naturally?
Actionability: Do augmented insights provide value?
```

---

## Troubleshooting

### Problem 1: Retrieved Patterns Too Generic
**Solution**:
- Increase query specificity
- Use multi-stage retrieval
- Apply stricter similarity threshold
- Combine multiple query variants

### Problem 2: Retrieved Examples Mismatched
**Solution**:
- Review example annotation quality
- Update example index
- Implement contextual filtering
- Use example rejection in output validation

### Problem 3: RAG Hallucination
**Solution**:
- Add explicit grounding instruction
- Implement confidence calibration
- Validate against transcription
- Reduce augmentation if problematic

### Problem 4: Language Mix Confusion
**Solution**:
- Improve language detection
- Use bilingual embeddings
- Index Portuguese patterns separately
- Add language tag to queries

---

## Future Enhancements

### Advanced RAG Features
1. **Semantic Re-ranking**: Use cross-encoders for result re-ranking
2. **Query-Guided Summarization**: Summarize retrieved context before augmentation
3. **Adaptive Augmentation**: Adjust augmentation level based on confidence
4. **Feedback Loop**: Use user feedback to improve retrieval

### Integration Improvements
1. **Real-Time Updates**: Add new patterns to index dynamically
2. **Personalization**: Customize retrieval for specific organizations/contexts
3. **A/B Testing**: Compare RAG vs. non-RAG outputs
4. **Interpretability**: Explain which retrieved items influenced each assessment

---

## Version Information
- **Version**: 1.0
- **Last Updated**: 2026-02-03
- **RAG Framework**: FAISS + sentence-transformers
- **Language Support**: English, Portuguese (bilingual)
- **Integration**: Mistral 7B behavioral analysis prompts
