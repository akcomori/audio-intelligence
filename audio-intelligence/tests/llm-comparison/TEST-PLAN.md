# LLM Comparison Test Plan

## Overview
Comprehensive comparison of 3 LLM models for behavioral analysis (DISC profile) across 2 audio gravações (recordings).

## Test Matrix
- **Models**: 3 (Mistral, Dolphin-Mixtral, LLaMA 2 70B)
- **Gravações**: 2 audio files
- **Total Tests**: 6 (3 models × 2 gravações)
- **Analysis Type**: DISC Behavioral Profile Framework

## Models Tested

### 1. Mistral:latest
- **Status**: Completed
- **Tests**: 2/2
- **Model Size**: 4.4 GB
- **Category**: Fast, lightweight

### 2. Dolphin-Mixtral:latest
- **Status**: Completed
- **Tests**: 2/2
- **Model Size**: 26 GB
- **Category**: Larger, more capable

### 3. LLaMA 2 70B Chat (Q4_K_M)
- **Status**: In progress (downloading)
- **Tests**: 0/2 (pending download completion)
- **Model Size**: 41 GB
- **Category**: Large, high-capacity

## Test Results Location
- All results: `/Users/macarturomori/projetos-a/audio-intelligence/tests/llm-comparison/results/`
- By model:
  - `/results/mistral/` - Mistral test results
  - `/results/dolphinmixtral/` - Dolphin-Mixtral test results
  - `/results/llama/` - LLaMA test results

## Gravações
1. **2026-02-03_16_02_59.mp3** (294 KB)
   - Transcript: Behavioral analysis and communication patterns
   - Length: ~200 characters
   
2. **2026-02-03_16_23_58.mp3** (446 KB)
   - Transcript: Clear communication style with distinct patterns
   - Length: ~200 characters

## Metrics Captured
For each test:
- Response time (seconds)
- Success/failure status
- Full JSON output (DISC scores, confidence, behaviors, summary)
- Error messages (if any)
- Transcript length
- Model name and index

## Aggregated Metrics
- Average response time per model
- Min/max response times
- Standard deviation (consistency)
- Coefficient of variation
- Throughput (tests per hour)

## Reports Generated
1. **test-results-complete.md** - Detailed results for all tests
2. **comparison-table-complete.txt** - Side-by-side metrics table
3. **model-rankings.md** - Rankings by speed, consistency, throughput
4. **recommendation-matrix.md** - Use case recommendations
5. **metrics.json** - Complete metrics data in JSON format

## Expected Timeline
- Mistral: ~3s per test
- Dolphin-Mixtral: ~27s per test
- LLaMA 70B: ~30-60s per test (estimated)
- **Total estimated runtime**: ~90-120+ seconds after LLaMA download completes

## Test Progress

### Phase 1: Status Check
- [x] Verify Dolphin Mixtral (downloaded successfully)
- [x] Check LLaMA status (downloading - 14% complete)
- [x] List available models
- [x] Check audio files

### Phase 2: Execute Tests
- [x] Mistral tests (2/2 completed)
- [x] Dolphin-Mixtral tests (2/2 completed)
- [ ] LLaMA tests (pending download - 0/2)

### Phase 3: Aggregate Results
- [ ] Load all 6 test results
- [ ] Calculate comprehensive metrics
- [ ] Generate comparison table

### Phase 4: Generate Reports
- [ ] Detailed test results markdown
- [ ] Model rankings
- [ ] Recommendations matrix
- [ ] Metrics JSON

### Phase 5: Final Analysis
- [ ] Create comprehensive README
- [ ] Document conclusions
- [ ] Commit all results
