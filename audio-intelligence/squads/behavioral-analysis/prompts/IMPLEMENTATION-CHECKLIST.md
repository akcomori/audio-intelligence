# Implementation Checklist for Behavioral Analysis Prompts

## Pre-Implementation Requirements

### Environment Setup
- [ ] Ollama installed and running locally
- [ ] Mistral 7B model downloaded: `ollama pull mistral`
- [ ] Python 3.8+ installed
- [ ] FAISS library installed: `pip install faiss-cpu` or `faiss-gpu`
- [ ] sentence-transformers installed: `pip install sentence-transformers`
- [ ] Project directory accessible: `/Users/macarturomori/projetos-a/audio-intelligence`

### Prerequisite Files Available
- [ ] `/squads/behavioral-analysis/data/disc-indicators.yaml`
- [ ] `/squads/behavioral-analysis/data/mbti-patterns.yaml`
- [ ] `/squads/behavioral-analysis/data/enneagram-traits.yaml`
- [ ] `/squads/behavioral-analysis/data/communication-styles.yaml`
- [ ] `/squads/behavioral-analysis/schemas/behavioral-metrics-schema.json`

---

## Prompt Files Implementation

### Stage 1: Core System Setup

#### Create Prompts Directory
- [x] Directory created: `/squads/behavioral-analysis/prompts/`
- [x] README.md placed in directory
- [x] IMPLEMENTATION-CHECKLIST.md placed in directory

#### Load System Prompt
- [ ] Copy `system-prompt.md` to prompts directory
- [ ] Review system prompt for accuracy
- [ ] Validate system prompt syntax
- [ ] Test system prompt with Ollama:
  ```bash
  curl -X POST http://localhost:11434/api/generate \
    -d '{"model": "mistral", "prompt": "[system prompt content]", "stream": false}'
  ```
- [ ] Document system prompt token usage

#### Load Framework Prompts
- [ ] Copy `disc-analyzer-prompt.md` to prompts directory
- [ ] Copy `mbti-analyzer-prompt.md` to prompts directory
- [ ] Copy `enneagram-analyzer-prompt.md` to prompts directory
- [ ] Review each prompt for framework accuracy
- [ ] Validate prompt syntax (Markdown)
- [ ] Test each prompt independently with sample transcription

#### Load Integration Prompts
- [ ] Copy `profile-synthesis-prompt.md` to prompts directory
- [ ] Copy `rag-prompt-instructions.md` to prompts directory
- [ ] Copy `prompt-engineering-guide.md` to prompts directory
- [ ] Copy `prompt-config.yaml` to prompts directory
- [ ] Review configuration file for your environment
- [ ] Update configuration paths if needed

---

### Stage 2: Configuration

#### Configure Mistral 7B Parameters
- [ ] Review `prompt-config.yaml` model section
- [ ] Verify temperature setting (0.3 for consistency)
- [ ] Verify max_tokens setting (2048)
- [ ] Verify context_window (4096)
- [ ] Test model parameters with simple query
- [ ] Document actual performance vs. expected

#### Configure Token Budget
- [ ] Review token allocation in config
- [ ] Adjust for your transcription length requirements
- [ ] Document token usage for each component
- [ ] Test full pipeline to measure actual token usage
- [ ] Optimize if exceeding budget

#### Configure Frameworks
- [ ] Review DISC configuration (4 dimensions, scoring, confidence)
- [ ] Review MBTI configuration (4 dimensions, 16 types)
- [ ] Review Enneagram configuration (9 types, wings)
- [ ] Verify all data source paths in config point to correct files
- [ ] Test framework loading with sample data

#### Configure Output
- [ ] Verify JSON schema paths
- [ ] Review output include/exclude settings
- [ ] Set confidence thresholds appropriate for your use case
- [ ] Configure evidence inclusion preferences
- [ ] Test output validation against schema

#### Configure Language Support
- [ ] Verify English patterns available
- [ ] Verify Portuguese patterns available
- [ ] Test language detection
- [ ] Test code-switching handling
- [ ] Document language-specific confidence expectations

---

### Stage 3: RAG Integration

#### FAISS Setup
- [ ] Create indices directory: `/squads/behavioral-analysis/data/faiss_indices/`
- [ ] Create subdirectories for each index type:
  - [ ] `disc_patterns/`
  - [ ] `mbti_patterns/`
  - [ ] `enneagram_patterns/`
  - [ ] `examples/`
  - [ ] `linguistic/`
- [ ] Generate embeddings from data files
- [ ] Build FAISS indices for each category
- [ ] Test index loading and search
- [ ] Verify similarity search returns relevant results

#### Embedding Model Setup
- [ ] Download sentence-transformer model: `all-MiniLM-L6-v2`
- [ ] Test embedding generation
- [ ] Verify embedding dimensions (384)
- [ ] Test embedding consistency (same text = same embedding)
- [ ] Benchmark embedding speed

#### RAG Integration
- [ ] Update RAG configuration in `prompt-config.yaml`
- [ ] Test retrieval pipeline:
  - [ ] Query expansion
  - [ ] Semantic search
  - [ ] Keyword matching
  - [ ] Example retrieval
- [ ] Test context augmentation
- [ ] Verify context doesn't exceed token budget
- [ ] Test fallback if RAG unavailable

#### RAG Validation
- [ ] Test retrieval quality (precision and recall)
- [ ] Verify retrieved context improves analysis
- [ ] Test conflict handling (prioritize transcription)
- [ ] Measure performance impact of RAG
- [ ] Document RAG effectiveness metrics

---

### Stage 4: Testing

#### Unit Tests - Framework Accuracy

**DISC Testing**
- [ ] Test Dominance pattern recognition
  - [ ] Clear D speaker (expected 80+ score)
  - [ ] Weak D speaker (expected 30-50 score)
  - [ ] Confidence scoring accuracy
- [ ] Test Influence pattern recognition
  - [ ] Clear I speaker
  - [ ] Weak I speaker
  - [ ] Confidence scoring
- [ ] Test Steadiness pattern recognition
- [ ] Test Conscientiousness pattern recognition
- [ ] Test blended style detection (DI, DC, etc.)

**MBTI Testing**
- [ ] Test Extraversion/Introversion detection
  - [ ] Clear E speaker
  - [ ] Clear I speaker
  - [ ] Borderline cases
- [ ] Test Sensing/Intuition detection
- [ ] Test Thinking/Feeling detection
- [ ] Test Judging/Perceiving detection
- [ ] Test 16 type identification accuracy
- [ ] Test dimension confidence scoring

**Enneagram Testing**
- [ ] Test Type 1 recognition (Reformer)
- [ ] Test Type 3 recognition (Achiever)
- [ ] Test Type 8 recognition (Challenger)
- [ ] Test additional types (2, 4, 5, 6, 7, 9)
- [ ] Test wing influence detection
- [ ] Test stress/growth pattern identification

#### Integration Tests

**Multi-Framework**
- [ ] Run all three frameworks on sample transcription
- [ ] Verify frameworks produce consistent profiles
- [ ] Test framework conflict detection
- [ ] Test profile synthesis on conflicting results
- [ ] Verify integrated output schema is valid

**Language Tests**
- [ ] Test English transcription analysis
- [ ] Test Portuguese transcription analysis
- [ ] Test code-switched (English/Portuguese) transcription
- [ ] Test language detection accuracy
- [ ] Verify confidence scores by language

**Edge Cases**
- [ ] Very short transcription (<100 words)
- [ ] Very long transcription (>5000 words)
- [ ] Unclear/ambiguous speech patterns
- [ ] Multilingual transcription
- [ ] Transcription with errors or noise
- [ ] Emotional or stressed speech

#### Performance Tests

**Speed**
- [ ] Single framework analysis time (target: 10-15 seconds)
- [ ] Complete analysis time (target: 30-45 seconds)
- [ ] RAG-enhanced analysis time (target: 15-25 seconds)
- [ ] Identify and optimize bottlenecks
- [ ] Document actual vs. expected performance

**Accuracy**
- [ ] Overall accuracy on test set (target: 85%+)
- [ ] DISC accuracy (target: 85%+)
- [ ] MBTI accuracy (target: 80%+)
- [ ] Enneagram accuracy (target: 75%+)
- [ ] Confidence score calibration

**Resource Usage**
- [ ] Memory usage (target: 2-4 GB)
- [ ] CPU usage (target: 2-4 cores)
- [ ] Disk I/O (benchmark FAISS access)
- [ ] Network usage (should be none for local)

---

### Stage 5: Documentation

#### Code Documentation
- [ ] Document all API endpoints
- [ ] Document all configuration options
- [ ] Document all prompt files and their purposes
- [ ] Document all data files and their formats
- [ ] Create architecture diagram
- [ ] Document data flow between components

#### User Documentation
- [ ] Create quick start guide
- [ ] Document framework summaries
- [ ] Create troubleshooting guide
- [ ] Document best practices
- [ ] Create FAQ document

#### Maintenance Documentation
- [ ] Document how to update prompts
- [ ] Document how to retrain/rebuild indices
- [ ] Document monitoring approach
- [ ] Document version control strategy
- [ ] Create deployment checklist

---

### Stage 6: Deployment Preparation

#### Pre-Production Review
- [ ] All prompts reviewed for quality
- [ ] All configurations validated
- [ ] All tests passing (85%+ accuracy)
- [ ] All documentation complete
- [ ] Security review completed
- [ ] Performance benchmarks met
- [ ] Error handling tested

#### Deployment Package
- [ ] All prompt files packaged
- [ ] Configuration file included
- [ ] README and documentation included
- [ ] Test cases included
- [ ] Example inputs/outputs included
- [ ] Deployment script created (optional)

#### Deployment Verification
- [ ] Deploy to target environment
- [ ] Verify all files in correct locations
- [ ] Test main workflow end-to-end
- [ ] Verify configuration loaded correctly
- [ ] Test API endpoints
- [ ] Verify output quality
- [ ] Document any environment-specific issues

---

### Stage 7: Production Monitoring

#### Setup Monitoring
- [ ] Configure logging (see `prompt-config.yaml`)
- [ ] Setup metrics collection
- [ ] Setup alerting for quality issues
- [ ] Setup performance monitoring
- [ ] Document monitoring dashboard

#### Daily Monitoring Checklist
- [ ] Check error logs for issues
- [ ] Monitor accuracy metrics
- [ ] Monitor confidence distribution
- [ ] Monitor processing time
- [ ] Monitor language-specific performance
- [ ] Document issues found

#### Weekly Review
- [ ] Analyze failure cases
- [ ] Identify patterns in low-confidence results
- [ ] Review framework-specific performance
- [ ] Check for data quality issues
- [ ] Plan improvements

#### Monthly Maintenance
- [ ] Update FAISS indices if needed
- [ ] Refresh embedding cache
- [ ] Review and optimize configuration
- [ ] Plan prompt improvements
- [ ] Update documentation as needed

---

## Completion Checklist

### Pre-Implementation
- [ ] All prerequisites met
- [ ] All prerequisite files available
- [ ] Environment properly configured
- [ ] Team trained on frameworks

### Prompt Files
- [ ] All 8 prompt files created
- [ ] All files in correct location
- [ ] All files validated
- [ ] All files integrated with Mistral
- [ ] README and checklist included

### Configuration
- [ ] Configuration file created and validated
- [ ] All parameters reviewed
- [ ] Token budget calculated
- [ ] Thresholds set appropriately
- [ ] Language settings configured

### RAG Integration
- [ ] FAISS indices created
- [ ] Embeddings generated
- [ ] RAG pipeline tested
- [ ] Conflict handling validated
- [ ] Performance impact measured

### Testing
- [ ] Unit tests passing (DISC, MBTI, Enneagram)
- [ ] Integration tests passing
- [ ] Language tests passing
- [ ] Edge case tests passing
- [ ] Performance tests meeting targets
- [ ] Accuracy >85% overall

### Documentation
- [ ] API documentation complete
- [ ] User documentation complete
- [ ] Maintenance documentation complete
- [ ] Troubleshooting guide complete
- [ ] All files reviewed and approved

### Deployment
- [ ] Pre-production review completed
- [ ] Deployment package prepared
- [ ] Deployment verification complete
- [ ] Production monitoring configured
- [ ] Team trained on deployment

### Sign-Off
- [ ] Project Manager: _________________ Date: _______
- [ ] Technical Lead: _________________ Date: _______
- [ ] QA Lead: _________________ Date: _______
- [ ] Product Owner: _________________ Date: _______

---

## Critical Success Factors

### Technical
1. **Mistral 7B properly loaded and responding**
   - Test: `ollama list` should show mistral
   - Test: Simple query returns valid JSON

2. **FAISS indices properly built and searchable**
   - Test: Retrieve query returns relevant results
   - Test: Similarity search works correctly

3. **Configuration properly loaded**
   - Test: Config values used in analysis
   - Test: Output matches config specifications

4. **Output schema validation working**
   - Test: All outputs validate against schema
   - Test: Invalid outputs caught and reported

5. **Token budget respected**
   - Test: Analysis completes within token budget
   - Test: No truncated outputs

### Quality
1. **Framework accuracy >85%**
   - DISC accuracy: >85%
   - MBTI accuracy: >80%
   - Enneagram accuracy: >75%

2. **Confidence scores realistic**
   - Highly confident (>0.85) for clear profiles
   - Moderate confident (0.65-0.85) for typical profiles
   - Low confident (<0.65) only when ambiguous

3. **Framework agreement reasonable**
   - Good agreement when profiles align
   - Conflicts explained when diverge

4. **All evidence grounded in transcription**
   - No hallucinated quotes
   - All claims have supporting evidence

### Operational
1. **Performance acceptable**
   - Single framework: <15 seconds
   - Full analysis: <45 seconds
   - RAG-enhanced: <25 seconds

2. **Error handling robust**
   - Graceful degradation when data missing
   - Clear error messages for users
   - Fallback options when possible

3. **Monitoring configured**
   - Real-time alerts for critical issues
   - Daily performance summaries
   - Weekly trend analysis

---

## Sign-Off Verification

Before marking as complete, verify:

### Code Quality
```bash
# Verify all files present
ls -la /Users/macarturomori/projetos-a/audio-intelligence/squads/behavioral-analysis/prompts/

# Expected files:
# - system-prompt.md
# - disc-analyzer-prompt.md
# - mbti-analyzer-prompt.md
# - enneagram-analyzer-prompt.md
# - profile-synthesis-prompt.md
# - rag-prompt-instructions.md
# - prompt-engineering-guide.md
# - prompt-config.yaml
# - README.md
# - IMPLEMENTATION-CHECKLIST.md

# Verify no files are corrupted or empty
for file in *.md *.yaml; do wc -l "$file"; done
```

### Functionality Verification
```bash
# Test Mistral connection
curl -X POST http://localhost:11434/api/generate \
  -d '{"model": "mistral", "prompt": "Hello", "stream": false}' | jq

# Test configuration loading
python3 -c "import yaml; yaml.safe_load(open('prompt-config.yaml'))" && echo "Config valid"

# Test JSON schema
python3 -c "import json; json.load(open('../schemas/behavioral-metrics-schema.json'))" && echo "Schema valid"
```

### Documentation Verification
- [ ] README.md is complete and accurate
- [ ] All files referenced in README exist
- [ ] Configuration documented in README
- [ ] Troubleshooting guide in place
- [ ] Version history documented

---

## Next Steps After Implementation

1. **Run Initial Tests**
   - Test on 5-10 sample transcriptions
   - Verify output quality
   - Measure performance
   - Collect baseline metrics

2. **Collect Feedback**
   - Test with actual users
   - Gather feedback on profile quality
   - Identify improvement areas
   - Document lessons learned

3. **Optimize Performance**
   - Analyze bottlenecks
   - Optimize token usage
   - Fine-tune model parameters
   - Cache frequently accessed patterns

4. **Plan Enhancements**
   - More detailed profiles
   - Additional frameworks (Big Five, etc.)
   - Real-time streaming output
   - Mobile app integration

---

**Implementation Checklist Version**: 1.0
**Created**: 2026-02-03
**Last Updated**: 2026-02-03
**Status**: Ready for Implementation
