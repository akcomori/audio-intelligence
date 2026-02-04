# LLM Comparison Test Suite - Complete Guide

## Overview

This directory contains comprehensive benchmarking results for 3 large language models (LLMs) analyzing behavioral patterns using the DISC profile framework. The tests evaluate models on speed, consistency, and quality of output.

## Purpose

To provide data-driven insights on which LLM model is best suited for different use cases when performing behavioral analysis on audio transcriptions:

- **Real-time Analysis**: Which model responds fastest?
- **Reliable Processing**: Which model has most consistent response times?
- **Batch Processing**: Which model has best throughput (tests/hour)?
- **Overall Winner**: Which model provides the best balance?

## Models Tested

### 1. Mistral:latest
- **Size**: 4.4 GB
- **Type**: Fast, lightweight
- **Avg Response Time**: 4.55 seconds
- **Throughput**: 790.8 tests/hour
- **Key Strength**: Speed and consistency

### 2. Dolphin-Mixtral:latest
- **Size**: 26 GB
- **Type**: Larger, more capable
- **Avg Response Time**: 27.34 seconds
- **Throughput**: 131.7 tests/hour
- **Key Strength**: Quality of analysis, more detailed responses

### 3. LLaMA 2 70B Chat (Q4_K_M)
- **Size**: 41 GB
- **Type**: Large, high-capacity
- **Avg Response Time**: (Pending - in testing)
- **Throughput**: (Pending - in testing)
- **Expected Strength**: High quality output, detailed analysis

## Test Structure

### Test Data
- **Audio Files**: 2 gravações (recordings)
  - `2026-02-03_16_02_59.mp3` (294 KB)
  - `2026-02-03_16_23_58.mp3` (446 KB)

- **Transcripts**: Pre-transcribed Portuguese text (200+ characters each)
- **Analysis Type**: DISC Behavioral Profile scoring

### Test Matrix
```
Models × Gravações = Total Tests
3 models × 2 gravações = 6 tests
```

### Results Location
```
results/
├── mistral/
│   ├── gravacao_1_result.json
│   └── gravacao_2_result.json
├── dolphinmixtral/
│   ├── gravacao_1_result.json
│   └── gravacao_2_result.json
└── llama/
    ├── gravacao_1_result.json
    └── gravacao_2_result.json
```

## Key Metrics

### Performance Metrics
- **Response Time**: Time taken for model to generate output (seconds)
- **Min/Max Response Time**: Fastest and slowest responses
- **Average Response Time**: Mean response time across tests
- **Consistency (StdDev)**: Standard deviation of response times
- **Coefficient of Variation**: StdDev / Mean (consistency percentage)
- **Throughput**: Tests per hour capacity

### Output Quality Metrics
- **Confidence Level**: Model's self-assessed confidence (0-100)
- **DISC Scores**: D, I, S, C personality dimensions (0-100 each)
- **Key Behaviors**: Identified behavioral patterns (3-4 per analysis)
- **Summary Quality**: Coherence and accuracy of behavioral assessment

## Generated Reports

### 1. test-results-complete.md
Detailed markdown report with:
- Executive summary of all tests
- Per-model performance metrics
- Individual test results with full output
- DISC profile scores for each test

### 2. model-rankings.md
Rankings by multiple criteria:
- **By Response Speed**: Fastest to slowest
- **By Consistency**: Most to least consistent
- **By Throughput**: Highest to lowest tests/hour

### 3. recommendation-matrix.md
Use-case recommendations:
- Real-time analysis: Which model to use?
- Reliable processing: Most consistent model?
- Batch processing: Best throughput?
- Overall winner with composite scoring

### 4. comparison-table-complete.txt
Side-by-side metrics table showing:
```
Metric                        Model 1          Model 2          Model 3
Tests Count                   2                2                2
Avg Response Time             4.55s            27.34s           [pending]
Min Response Time             2.81s            16.85s           [pending]
Max Response Time             6.30s            37.84s           [pending]
Consistency (StdDev)          2.470s           14.842s          [pending]
Throughput                    790.8 tests/hr   131.7 tests/hr   [pending]
```

### 5. metrics.json
Complete JSON data structure with:
- Test session metadata
- Per-model metrics
- Comparison data
- All response times

## Current Results Summary

**Tests Completed**: 4 / 6
- Mistral: 2/2 tests completed
- Dolphin-Mixtral: 2/2 tests completed
- LLaMA: 0/2 tests (downloading model - 36% complete)

## Quick Start

### View Results
```bash
# See all results
cat test-results-complete.md

# See rankings
cat model-rankings.md

# See recommendations
cat recommendation-matrix.md

# View metrics table
cat comparison-table-complete.txt

# Access raw metrics
cat metrics.json | jq .
```

### Raw Test Results
```bash
# Individual test result
cat results/mistral/gravacao_1_result.json

# See response time
cat results/mistral/gravacao_1_result.json | jq '.response_time_seconds'

# See DISC scores
cat results/mistral/gravacao_1_result.json | jq '.output.communication_style'
```

### Regenerate Reports
```bash
# After new tests are added, regenerate all reports
python3 /tmp/aggregate_results.py
python3 /tmp/generate_report.py
```

## Detailed Analysis

### Speed Comparison
- **Fastest**: Mistral at 4.55s average
- **Slowest**: Dolphin-Mixtral at 27.34s average
- **Speed Ratio**: Mistral is 6x faster than Dolphin

### Consistency Analysis
- **Most Consistent**: Mistral (2.470s stddev)
- **Least Consistent**: Dolphin-Mixtral (14.842s stddev)
- **Variance**: Dolphin varies significantly between tests

### Throughput Analysis
- **Best Throughput**: Mistral at 790.8 tests/hour
- **Lowest Throughput**: Dolphin-Mixtral at 131.7 tests/hour
- **Capacity**: Mistral can process 6x more tests per hour

### Quality Indicators (from output)
Both models provide:
- DISC personality scores (0-100 scale)
- Confidence levels (85-95% range)
- Key behavioral insights (3-4 behaviors identified)
- Comprehensive summary paragraphs

## Recommendations

### For Real-time Systems
**Use: Mistral:latest**
- Average response: 4.55 seconds
- Highly consistent (low variance)
- Can handle continuous stream of requests

### For Reliable Batch Processing
**Use: Mistral:latest**
- Most predictable performance
- Lowest variance between tests
- Best throughput per system resources

### For Maximum Analysis Quality
**Use: Dolphin-Mixtral or LLaMA**
- More capable models
- More detailed output
- Trade-off: Slower response times

### For Resource-Constrained Environments
**Use: Mistral:latest**
- Smallest model (4.4 GB)
- Fastest inference
- Lowest memory footprint

## Technical Details

### Prompt Template
```
Analyze this audio transcript for behavioral insights using DISC profile framework:

[TRANSCRIPT TEXT]
```

### Expected Output Format
```json
{
  "communication_style": {
    "D": 60,
    "I": 30,
    "S": 50,
    "C": 60
  },
  "key_behaviors": [
    "Direct and assertive approach",
    "Logical and analytical thinking",
    "Structured and methodical style"
  ],
  "confidence_level": 85,
  "summary": "The speaker exhibits a strong Dominance (D) and Conscientiousness (C) profile..."
}
```

### API Endpoint
- **URL**: http://localhost:11434/api/generate
- **Method**: POST
- **Requirements**: Ollama running locally

## Test Execution Timeline

- **Mistral tests**: ~9 seconds total
- **Dolphin-Mixtral tests**: ~55 seconds total
- **LLaMA tests**: ~60-120 seconds total (estimated)
- **Total execution**: ~120-180 seconds (~2-3 minutes)

## Files in This Directory

```
.
├── README-COMPLETE.md                 # This file
├── TEST-PLAN.md                       # Detailed test plan
├── test-results-complete.md           # Detailed results report
├── model-rankings.md                  # Rankings by criteria
├── recommendation-matrix.md           # Use-case recommendations
├── comparison-table-complete.txt      # Metrics comparison table
├── metrics.json                       # Complete metrics data
├── input_manifest.json                # Input files metadata
├── results/                           # Test results
│   ├── mistral/
│   │   ├── gravacao_1_result.json
│   │   └── gravacao_2_result.json
│   ├── dolphinmixtral/
│   │   ├── gravacao_1_result.json
│   │   └── gravacao_2_result.json
│   └── llama/
│       ├── gravacao_1_result.json
│       └── gravacao_2_result.json
└── transcripts/                       # Input transcripts
    ├── 2026-02-03_16_02_59_transcript.json
    └── 2026-02-03_16_23_58_transcript.json
```

## Next Steps

1. **Wait for LLaMA download** (currently 36% complete)
2. **Execute LLaMA tests** (automatic when model is ready)
3. **Regenerate all reports** with complete 3-model dataset
4. **Final analysis** with all 6 tests completed

## Status Updates

### Download Progress
- LLaMA 2 70B (Q4_K_M): 36% complete (19 GB / 41 GB)
- ETA: ~10-15 minutes at current download speed

### Test Execution Status
- Mistral: Complete (2/2)
- Dolphin-Mixtral: Complete (2/2)
- LLaMA: Pending (0/2)

## Troubleshooting

### Model Not Found
```bash
ollama list
```
Check available models

### Tests Failing
```bash
# Check if Ollama is running
ollama serve
```

### Slow Download
The LLaMA 2 70B model is 41 GB. Download speed depends on:
- Internet connection speed
- Disk I/O performance
- System load

### Regenerate Results
```bash
python3 /tmp/aggregate_results.py
python3 /tmp/generate_report.py
```

## Contact / Notes

For detailed test methodology, see TEST-PLAN.md
For raw results, explore the JSON files in the results/ directory
For analysis insights, review recommendation-matrix.md

---
*Test Suite Generated: 2026-02-03*
*Status: In Progress (awaiting LLaMA model completion)*
