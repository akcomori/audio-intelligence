# generate-insights Task

## Overview
Creates comprehensive behavioral insights and recommendations from multiple analysis sessions. Synthesizes patterns across DISC/MBTI/Enneagram frameworks to generate actionable insights and recommendations.

## Task ID
`generate-insights`

## Category
Synthesis & Reporting

## Status
Active

## Version
1.0.0

## Purpose
Transform raw behavioral analysis results into human-readable insights that identify patterns, strengths, growth areas, and provide actionable recommendations for development.

## Input Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `person_id` | string | Yes | N/A | Unique identifier for the person |
| `analysis_results` | array | Yes | N/A | Array of analysis objects from `analyze-with-rag` task |
| `depth_level` | enum | No | `intermediate` | Analysis depth: `basic`, `intermediate`, `advanced` |
| `frameworks` | array | No | `[disc, mbti, enneagram]` | Frameworks to include in insights |
| `compare_to_baseline` | boolean | No | true | Compare to person's baseline profile |
| `include_recommendations` | boolean | No | true | Include actionable recommendations |
| `include_trends` | boolean | No | true | Include longitudinal trend analysis |
| `tone` | enum | No | `professional` | Insight tone: `professional`, `casual`, `technical` |
| `language` | string | No | `en` | Output language (en, pt, es, fr) |

## Output Schema

### Insights Document
```json
{
  "person_id": "string",
  "document_id": "string",
  "created_at": "ISO 8601",
  "generated_by": "generate-insights",
  "depth_level": "basic|intermediate|advanced",
  "summary": {
    "title": "string",
    "overview": "string",
    "key_takeaways": ["takeaway1", "takeaway2"],
    "session_count": integer,
    "analysis_period": {
      "start_date": "ISO 8601",
      "end_date": "ISO 8601",
      "duration_days": integer
    }
  },
  "behavioral_profile": {
    "disc_profile": {
      "primary": "D|I|S|C",
      "secondary": "D|I|S|C",
      "blend_description": "string",
      "consistency": 0.0-1.0,
      "sessions_converged": integer
    },
    "mbti_profile": {
      "type": "4-letter code",
      "confidence": 0.0-1.0,
      "preference_stability": {
        "E-I": 0.0-1.0,
        "S-N": 0.0-1.0,
        "T-F": 0.0-1.0,
        "J-P": 0.0-1.0
      }
    },
    "enneagram_profile": {
      "type": integer,
      "wing": integer,
      "center": "head|heart|gut",
      "stability": 0.0-1.0
    }
  },
  "key_patterns": [
    {
      "pattern": "string",
      "description": "string",
      "evidence": ["example1", "example2"],
      "frequency": "always|often|sometimes|rare",
      "impact": "high|medium|low"
    }
  ],
  "strengths": [
    {
      "strength": "string",
      "description": "string",
      "how_manifests": "string",
      "observed_in": "framework1, framework2",
      "examples": ["example1", "example2"]
    }
  ],
  "growth_areas": [
    {
      "area": "string",
      "current_state": "string",
      "potential_state": "string",
      "difficulty": "easy|medium|challenging",
      "importance": "high|medium|low"
    }
  ],
  "communication_style": {
    "primary_style": "string",
    "strengths": ["strength1", "strength2"],
    "challenges": ["challenge1", "challenge2"],
    "effectiveness_score": 0.0-1.0,
    "ideal_contexts": ["context1", "context2"],
    "adaptation_ability": 0.0-1.0
  },
  "relationship_dynamics": {
    "collaboration_style": "string",
    "team_contribution": "string",
    "conflict_approach": "string",
    "compatibility_profiles": ["ENTJ", "ISFJ"],
    "challenging_profiles": ["INFP", "ESFP"]
  },
  "trends": {
    "period_analyzed": "string",
    "major_trends": [
      {
        "trend": "string",
        "direction": "improving|declining|stable",
        "magnitude": 0.0-1.0,
        "time_frame": "string"
      }
    ],
    "consistency_score": 0.0-1.0,
    "volatility": "low|medium|high"
  },
  "recommendations": [
    {
      "recommendation": "string",
      "rationale": "string",
      "priority": "high|medium|low",
      "timeframe": "immediate|short-term|long-term",
      "expected_benefit": "string",
      "implementation_steps": ["step1", "step2"],
      "success_metrics": ["metric1", "metric2"]
    }
  ],
  "contextual_insights": {
    "stress_response_pattern": "string",
    "motivation_drivers": ["driver1", "driver2"],
    "decision_making_style": "string",
    "risk_tolerance": "low|medium|high",
    "adaptability": "low|medium|high"
  },
  "development_roadmap": {
    "immediate_focus": "string",
    "three_month_goals": ["goal1", "goal2"],
    "six_month_vision": "string",
    "potential_barriers": ["barrier1", "barrier2"],
    "support_needed": ["resource1", "resource2"]
  },
  "confidence_metrics": {
    "overall_confidence": 0.0-1.0,
    "data_sufficiency": 0.0-1.0,
    "pattern_consistency": 0.0-1.0,
    "framework_coverage": {
      "disc": 0.0-1.0,
      "mbti": 0.0-1.0,
      "enneagram": 0.0-1.0
    }
  },
  "metadata": {
    "analyses_included": integer,
    "date_range": "string",
    "frameworks_used": ["disc", "mbti", "enneagram"],
    "language": "en|pt|es|fr",
    "tone": "professional|casual|technical"
  }
}
```

### Output Formats

#### Markdown Document
```markdown
# Behavioral Insights Report: [Person Name]
**Generated**: [Date] | **Period**: [Start] - [End]

## Executive Summary
[Overview with key takeaways]

## Behavioral Profile
### DISC Profile: [Profile]
[Description]

### MBTI Type: [Type]
[Description]

### Enneagram: Type [Type] with [Wing]
[Description]

## Key Behavioral Patterns
[Patterns with evidence]

## Strengths
[List of identified strengths with examples]

## Growth Areas
[Areas for development]

## Recommendations
[Actionable recommendations with implementation steps]

## Trends Over Time
[Longitudinal analysis]

## Conclusion
[Summary and next steps]
```

## Process Flow

### 1. Input Validation
- Verify person_id exists
- Validate analysis_results array is not empty
- Check each analysis has required fields
- Validate depth_level and tone parameters

### 2. Data Aggregation
- Consolidate all analyses chronologically
- Extract DISC/MBTI/Enneagram scores
- Identify convergence patterns
- Calculate stability metrics

### 3. Pattern Recognition
- Analyze recurring themes across sessions
- Identify behavioral consistency
- Find outliers and anomalies
- Map patterns to framework dimensions

### 4. Strength Identification
- Map DISC D to decisiveness, results-focus
- Map DISC I to relationship-building, energy
- Map DISC S to reliability, steadiness
- Map DISC C to accuracy, organization
- Cross-reference with MBTI and Enneagram

### 5. Growth Area Analysis
- Identify areas opposing primary profile
- Analyze framework-specific development needs
- Assess contextual challenges
- Prioritize by impact and feasibility

### 6. Communication Style Assessment
- Synthesize communication patterns
- Identify strengths in presentation
- Note challenges in specific contexts
- Assess adaptability

### 7. Relationship Dynamics
- Determine collaboration style
- Identify team contribution patterns
- Analyze conflict approach
- Map compatibility with other types

### 8. Trend Analysis (if include_trends = true)
- Calculate session-to-session changes
- Identify improvement or decline patterns
- Assess volatility
- Project future state

### 9. Recommendation Generation
- Create personalized recommendations
- Prioritize by impact
- Assign timeframes
- Include implementation details

### 10. Document Generation
- Format based on depth_level
- Translate if needed
- Apply tone preference
- Generate Markdown and JSON outputs

## Depth Levels

### Basic
- One-page overview
- Key patterns only
- High-level recommendations
- Summary statistics

### Intermediate
- Comprehensive analysis
- Pattern details with examples
- Categorized recommendations
- Trends and projections

### Advanced
- Detailed analysis with citations
- Deep pattern analysis
- Complex interdependencies
- Nuanced recommendations
- Full development roadmap

## Error Handling

| Error | Fallback | Action |
|-------|----------|--------|
| Insufficient data | Reduce depth level | Warn user of limited confidence |
| Inconsistent frameworks | Use available data | Document missing frameworks |
| Missing baseline | Skip comparison | Note baseline unavailable |
| Language unsupported | Default to English | Log unsupported language request |
| Generation timeout | Return partial insights | Include only completed sections |

## Configuration

```yaml
generate_insights:
  timeout: 1800  # seconds
  max_retries: 1
  cache_enabled: true

  depth_levels:
    basic:
      min_sessions: 1
      detail_percentage: 0.30
    intermediate:
      min_sessions: 2
      detail_percentage: 0.70
    advanced:
      min_sessions: 3
      detail_percentage: 1.0

  pattern_detection:
    min_frequency: 2  # minimum sessions to establish pattern
    confidence_threshold: 0.65
    stability_window: 90  # days

  recommendations:
    max_per_level:
      high: 5
      medium: 8
      low: 5
    min_confidence: 0.65

  languages:
    - en
    - pt
    - es
    - fr

  tones:
    - professional
    - casual
    - technical
```

## Performance Characteristics

- **Latency**: 1-3 seconds for intermediate depth
- **Throughput**: 20 insights/minute per instance
- **Memory**: ~500MB
- **Output size**: 15-50KB per document
- **Markdown generation**: <500ms

## Success Criteria

- Document generated successfully
- All specified frameworks included
- Recommendations are actionable
- Confidence metrics calculated
- Output in requested format

## Usage Examples

### Example 1: Basic Insights
```bash
curl -X POST http://localhost:8000/tasks/generate-insights \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "analysis_results": [analysis1, analysis2, analysis3],
    "depth_level": "basic"
  }'
```

### Example 2: Advanced with Portuguese
```bash
curl -X POST http://localhost:8000/tasks/generate-insights \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "analysis_results": [analysis1, analysis2, analysis3, analysis4, analysis5],
    "depth_level": "advanced",
    "language": "pt",
    "tone": "professional"
  }'
```

### Example 3: Trends and Recommendations Only
```bash
curl -X POST http://localhost:8000/tasks/generate-insights \
  -H "Content-Type: application/json" \
  -d '{
    "person_id": "person_001",
    "analysis_results": [analysis1, analysis2, analysis3],
    "depth_level": "intermediate",
    "include_trends": true,
    "include_recommendations": true
  }'
```

## Integration Points

### Input Sources
- `analyze-with-rag` task outputs
- Person profile historical data
- Baseline behavioral profiles

### Output Destinations
- Dashboard visualization
- PDF/email reports
- Profile management system
- Coaching/development programs
- Team dynamics analysis

### External Dependencies
- Language models for tone adaptation
- Template rendering engine
- Document generation libraries

## Related Tasks
- `analyze-with-rag`: Source data for insights
- `update-profile`: Save insights to profile
- `view-history`: Access historical analyses
- Export tasks for reporting

## Monitoring & Metrics

- Insights generated per day
- Average generation time
- Output quality scores
- User satisfaction ratings
- Recommendation effectiveness tracking

## Troubleshooting

### Low Confidence in Insights
- Request more analysis sessions
- Verify transcription quality
- Check data consistency
- Review outlier analyses

### Incomplete Recommendations
- Increase depth level
- Add more context data
- Verify person profile completeness
- Check model parameters

### Language/Tone Issues
- Verify language code is supported
- Check translation data availability
- Review tone selection
- Validate character encoding

## Security & Privacy
- Don't include raw transcripts
- Anonymize examples if sharing
- Encrypt person identifiers
- Audit report generation

## Version History
- **1.0.0** (2026-02-03): Initial release with multi-framework support
