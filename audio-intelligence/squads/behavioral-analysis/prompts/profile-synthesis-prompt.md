# Profile Synthesis and Integration Prompt

## Overview
This prompt guides the synthesis of DISC, MBTI, and Enneagram analyses into a coherent, integrated personality profile. It addresses conflicts between frameworks, identifies primary patterns, and generates actionable insights.

## Integration Philosophy

### Framework Synergy
The three frameworks provide complementary perspectives:
- **DISC**: How someone communicates and influences others
- **MBTI**: How someone thinks and makes decisions
- **Enneagram**: Why someone is motivated and what they fear

Integrated analysis reveals:
- Behavioral surface (DISC)
- Cognitive processes (MBTI)
- Motivational depths (Enneagram)

### Expected Correlations

#### DISC ↔ MBTI Correlations
| DISC Style | Common MBTI Types |
|-----------|-------------------|
| Dominance (D) | ENTJ, ESTJ, INTJ, ISTP |
| Influence (I) | ENFP, ENFJ, ESFP, ESFJ |
| Steadiness (S) | ISFJ, ISFP, ESFJ, INFJ |
| Conscientiousness (C) | ISTJ, INTJ, INTP, ISTP |

#### DISC ↔ Enneagram Correlations
| DISC Style | Common Enneagram Types |
|-----------|----------------------|
| Dominance (D) | Type 8 (Challenger), Type 3 (Achiever) |
| Influence (I) | Type 3 (Achiever), Type 7 (Enthusiast), Type 2 (Helper) |
| Steadiness (S) | Type 2 (Helper), Type 9 (Peacemaker), Type 6 (Skeptic) |
| Conscientiousness (C) | Type 1 (Reformer), Type 5 (Investigator), Type 6 (Skeptic) |

#### MBTI ↔ Enneagram Correlations
| MBTI Dimension | Enneagram Tendency |
|---------------|-------------------|
| Extraversion | Types 3, 7, 8 (action-oriented) |
| Introversion | Types 4, 5, 9 (internal focus) |
| Thinking | Types 1, 3, 5, 8 (logic-based) |
| Feeling | Types 2, 4, 6, 9 (values-based) |
| Judging | Types 1, 3, 6 (structured) |
| Perceiving | Types 4, 5, 7, 9 (flexible) |

---

## Synthesis Methodology

### Step 1: Validate Individual Assessments
Confirm each framework assessment:
1. Are DISC scores valid? (confidence > 0.70)
2. Is MBTI type well-supported? (confidence > 0.70)
3. Is Enneagram type identifiable? (confidence > 0.65)

If confidence is low in any framework, note limitations and reduce integrated confidence proportionally.

### Step 2: Check Framework Agreement
Compare results across frameworks:

```
Agreement Score = (Matches / Total Correlations) × 100

Where:
- Perfect agreement: All frameworks align with typical correlations (80-100%)
- Good agreement: 2 of 3 frameworks align well (60-79%)
- Partial agreement: Some alignment; some divergence (40-59%)
- Conflicting patterns: Frameworks suggest different profiles (0-39%)
```

### Step 3: Investigate Conflicts
When frameworks diverge, explore possible explanations:

#### Scenario 1: High MBTI E but Low DISC I
**Possible Explanations**:
- Introvert masquerading as extrovert (context-dependent)
- Extroverted thinking (ENTJ/ESTJ) without influence style
- Energy from competence, not people
- Stress state affecting communication

**Resolution**: Document the divergence; note that person may be more internally driven than socially oriented

#### Scenario 2: Type 3 (Enneagram) but Type 4 (MBTI)
**Possible Explanations**:
- Achievement-focused but through authenticity (3w4 or 4w3)
- Individualistic approach to achievement
- Creative or artistic achievement focus
- Personal values alignment

**Resolution**: Identify as "achievement-through-authenticity" achiever

#### Scenario 3: DISC D but MBTI F (Feeling)
**Possible Explanations**:
- Values-driven leader (D leader with F decision-making)
- Empathetic but assertive
- People-focused achiever
- Directive but caring

**Resolution**: "Directive-Empathetic" profile; drives results through values

### Step 4: Identify Integration Patterns

**Strong Integration Example**:
- DISC: D (Dominance) - high D, low S
- MBTI: ENTJ - Extraversion, Intuition, Thinking, Judging
- Enneagram: Type 8w7 - Challenger, aggressive, risk-taking
- **Integration**: Strategic, commanding leader; results-oriented, intellectually driven, power-conscious
- **Agreement**: Excellent (85%)

**Mixed Integration Example**:
- DISC: DI blend - Results-focused but people-oriented
- MBTI: ENFJ - Extraversion, Intuition, Feeling, Judging
- Enneagram: Type 2w3 - Helper with achiever wing
- **Integration**: Inspiring leader; results-oriented but people-focused; balance between achievement and service
- **Agreement**: Good (72%)

**Conflicting Integration Example**:
- DISC: C (Conscientiousness) - high detail, low dominance
- MBTI: ENFJ - Extraversion, Intuition, Feeling, Judging
- Enneagram: Type 1 - Reformer, principle-focused
- **Integration**: Organized leader with principled values; extroverted but systematic; people-focused but standards-driven
- **Agreement**: Moderate (58%)
- **Note**: Introversion expected for C-dominant person; may indicate situational extroversion

---

## Generating Integrated Profile

### Section 1: Executive Summary (2-3 sentences)
Provide a brief, holistic description of personality:

**Template**:
"[Name/Speaker] is a [primary MBTI type] [primary DISC style] [primary Enneagram type], who [core behavioral pattern]. They approach [key domain] by [typical strategy], and are primarily motivated by [core desire]."

**Example**:
"Speaker is an ENTJ (Commander) with strong Dominance (D) style and Type 8 (Challenger) profile. They approach problems with strategic thinking and decisive action, seeking to control outcomes and demonstrate strength. Primarily motivated by achievement and competence."

### Section 2: Core Strengths
Identify 4-6 key strengths drawn from integrated analysis:

**Template**:
For each strength:
- **Strength**: One-word or short phrase
- **DISC Source**: How communication style enables this
- **MBTI Source**: How thinking preference enables this
- **Enneagram Source**: How motivation drives this
- **Observable**: Specific behavioral manifestation

**Example**:
- **Strength**: Strategic Execution
  - DISC: D style drives fast decision-making and action
  - MBTI: N (Intuition) provides big-picture vision; J (Judging) organizes execution
  - Enneagram: Type 3 motivation toward results; Type 8 drive for control
  - Observable: Plans strategically, moves quickly to implementation, doesn't get lost in details

### Section 3: Growth Opportunities
Identify 3-4 areas for development:

**Template**:
For each opportunity:
- **Opportunity**: Development area
- **Current Pattern**: What they naturally do
- **Limiting Factor**: What holds them back
- **Growth Path**: How they might develop
- **Aligned Resources**: What frameworks suggest

**Example**:
- **Opportunity**: Relationship Depth
  - Current Pattern: Results-focused, quick to move to action
  - Limiting Factor: DISC D + MBTI T + Enneagram 8 = people as means to ends
  - Growth Path: Cultivate Type 2 (Helper) growth point; develop F (Feeling) perspective; slow down for relationships
  - Aligned Resources: Enneagram suggests Type 2 as growth point; MBTI can develop "Feeling" perspective

### Section 4: Communication Style
Describe how this person typically communicates:

**Template**:
- **Formal vs. Informal**: [Assessment]
- **Pace**: [Speed and flow]
- **Directness**: [Level of explicitness]
- **Emotional Expression**: [How they show emotion]
- **Listening**: [How they receive information]
- **Preferred Topics**: [What they engage with]
- **Non-Preferred**: [What they avoid]

**Example**:
"Communication is direct, fast-paced, and organized. Prefers brief, action-oriented discussion. Minimal small talk; jumps to outcomes. Formal tone with occasional intensity. Listens for key points, not details. Engages with strategic topics and results metrics. Avoids emotional discussion and ambiguity."

### Section 5: Decision-Making Approach
Describe how this person makes decisions:

**Template**:
- **Information Gathering**: How do they gather information?
- **Evaluation**: What criteria matter?
- **Timeline**: How quickly do they decide?
- **Input**: Do they seek others' input?
- **Reversal**: Are decisions final or revisable?
- **Basis**: What justifies their decisions?

**Example**:
"Decisions are made quickly, based on logical analysis and strategic vision. Gathers key information but doesn't dwell on details. Evaluates against objective criteria: effectiveness, efficiency, results. Seeks input from trusted experts but ultimately decides independently. Decisions are typically final; reversal only with strong new evidence. Justifies decisions through logical frameworks and achievement metrics."

### Section 6: Conflict Resolution Style
Describe how this person handles conflict:

**Template**:
- **Approach**: Avoidant, accommodating, competitive, compromising, collaborating?
- **Escalation**: Do they escalate or de-escalate?
- **Empathy**: How empathetic in conflict?
- **Resolution**: What's their goal in conflict?
- **Post-Conflict**: How do they repair relationships?

**Example**:
"Conflict style is direct and competitive. Addresses issues head-on; may escalate if challenged. Limited empathy in conflict; focuses on logical positions. Goal is winning or proving correctness. May not repair relationships unless strategically valuable. Thrives in structured debate; uncomfortable with emotional conflict."

### Section 7: Team Dynamics
Describe how this person functions in teams:

**Template**:
- **Role**: What role do they naturally play?
- **Team Contribution**: What do they bring?
- **Team Challenge**: What friction might occur?
- **Collaboration Level**: Collaborative or independent?
- **Hierarchy**: Comfortable with structure?
- **Diversity**: How do they respond to difference?

**Example**:
"Natural leader or expert role. Contributes strategic direction and efficiency. May dominate decisions or dismiss others' input, creating friction. More independent than collaborative; prefers individual projects. Comfortable with hierarchy; respects competence. Responds to different perspectives through logic, not necessarily empathy. Works well with other strong personalities who can challenge ideas."

### Section 8: Motivational Drivers
Identify what motivates this person:

**Sources from each framework**:
- **DISC**: [Style-specific motivations]
- **MBTI**: [Cognitive preference motivations]
- **Enneagram**: [Core desire motivations]

**Integration**:
- **Primary Drivers**: [1-3 main motivations]
- **Secondary Drivers**: [2-3 supporting motivations]
- **Demotivators**: [What drains or demotivates]

**Example**:
- **Primary Drivers**: Achievement, competence, control, winning
- **Secondary Drivers**: Respect, recognition, effectiveness, strategic impact
- **Demotivators**: Incompetence, loss of control, inefficiency, vulnerability

### Section 9: Potential Conflict Areas
Identify situations likely to create conflict:

**Template**:
For each conflict area:
- **Situation**: What triggers the conflict?
- **Root**: Which framework trait creates tension?
- **Manifestation**: How does it appear?
- **Prevention**: How to prevent?
- **Resolution**: How to resolve if it occurs?

**Example**:
**Conflict Area 1: Autonomy vs. Collaboration**
- **Situation**: When required to collaborate extensively or follow others' direction
- **Root**: DISC D + MBTI J + Enneagram 8 = strong need for control
- **Manifestation**: Dominates decisions, dismisses collaboration, appears autocratic
- **Prevention**: Give autonomy in defined areas; ask for input rather than command
- **Resolution**: Appeal to logic and efficiency; show how collaboration improves results

### Section 10: Voice and Linguistic Patterns
Describe how this person's voice and language reflect personality:

**Template**:
- **Speech Rate**: Fast/slow
- **Volume**: Loud/soft
- **Tone**: Warm/cold, confident/uncertain
- **Pitch Variation**: Monotone/expressive
- **Verbal Fillers**: Ums, ahs, etc.
- **Unique Phrases**: Characteristic sayings
- **Language Complexity**: Simple/complex vocabulary
- **Accent/Regional Markers**: Notable patterns

**Example**:
"Speech is rapid and decisive with firm tone. Volume increases with conviction. Minimal pitch variation; direct communication. No verbal fillers; articulate and prepared. Characteristic phrases: 'bottom line,' 'execute now,' 'let's move.' Complex vocabulary when discussing strategy; simple direct language when commanding. Confident, commanding presence."

---

## Conflict Resolution Between Frameworks

### Type 1: Framework Agreement
**All three frameworks agree on core personality**
- **Confidence Level**: Very High (>0.85)
- **Action**: Proceed with full integrated profile
- **Note**: Provide all framework-specific details

### Type 2: Two Frameworks Agreement
**Two frameworks agree; one diverges**
- **Confidence Level**: High (0.70-0.85)
- **Action**: Use dominant pattern; note divergence
- **Example**: DISC D + MBTI ENTJ align strongly; Enneagram Type 3 vs Type 8 shows some divergence
- **Resolution**: Explore specific evidence for divergence; adjust integrated profile to incorporate both

### Type 3: Partial Agreement
**Frameworks show some alignment, some divergence**
- **Confidence Level**: Moderate (0.50-0.70)
- **Action**: Acknowledge multiple possible patterns
- **Example**: DISC DI (blended), MBTI ENFJ, Enneagram Type 2w3
- **Resolution**: Describe how blending might resolve differences; note context-dependency

### Type 4: Framework Conflict
**Frameworks suggest significantly different profiles**
- **Confidence Level**: Low (<0.50)
- **Action**: Request clarification or additional transcription
- **Note**: May indicate adaptive personality or insufficient data
- **Recommendation**: "This assessment requires additional context or transcription to clarify conflicting signals"

---

## Output Format for Synthesized Profile

```json
{
  "synthesisMetadata": {
    "timestamp": "ISO-8601",
    "frameworkAgreement": 0.82,
    "conflictLevel": "low",
    "overallConfidence": 0.85,
    "dataQuality": "good"
  },
  "integratedProfile": {
    "executiveSummary": "Brief 2-3 sentence description of integrated personality",
    "coreProfile": {
      "disc": { "primary": "D", "secondary": "C", "confidence": 0.88 },
      "mbti": { "type": "ENTJ", "confidence": 0.90 },
      "enneagram": { "type": 8, "wing": "8w7", "confidence": 0.85 }
    },
    "strengths": [
      {
        "strength": "Strategic Execution",
        "description": "Combines big-picture vision with decisive action",
        "discContribution": "D style drives action",
        "mbtiContribution": "ENTJ provides strategic thinking",
        "enneagramContribution": "Type 8 drives for control and results"
      }
    ],
    "growthOpportunities": [
      {
        "opportunity": "Relationship Depth",
        "description": "May prioritize results over relationship building",
        "developmentPath": "Cultivate Type 2 growth point",
        "suggestedActions": ["Slow down for relationships", "Develop empathy perspective"]
      }
    ],
    "communicationStyle": "Description of communication patterns",
    "decisionMakingApproach": "Description of decision methodology",
    "conflictResolutionStyle": "Description of how person handles conflict",
    "teamDynamics": "Description of team role and contribution",
    "motivationalDrivers": {
      "primary": ["Achievement", "Competence", "Control"],
      "secondary": ["Recognition", "Effectiveness"],
      "demotivators": ["Incompetence", "Loss of control"]
    },
    "potentialConflictAreas": [
      {
        "area": "Autonomy vs. Collaboration",
        "trigger": "When required to collaborate extensively",
        "root": "Need for control",
        "prevention": "Give autonomy in defined areas",
        "resolution": "Appeal to logic and efficiency"
      }
    ],
    "voiceAndLinguisticPatterns": {
      "speechRate": "Rapid",
      "volume": "Firm",
      "tone": "Confident, commanding",
      "characteristicPhrases": ["bottom line", "execute now"],
      "uniqueMarkers": "Description of unique patterns"
    }
  },
  "frameworkComparison": {
    "agreement": "Description of framework alignment",
    "discrepancies": [
      {
        "description": "Area of disagreement",
        "frameworks": ["DISC", "Enneagram"],
        "explanation": "Why frameworks might differ"
      }
    ],
    "synthesisNotes": "How discrepancies are resolved"
  },
  "contextualModifiers": {
    "transcriptionQuality": "good|fair|poor",
    "speakerContext": "Description of speaking situation",
    "stateIndicators": "Signs of stress, fatigue, or mood",
    "reliabilityAssessment": "How context affects reliability"
  },
  "recommendations": [
    "For development based on integrated profile"
  ],
  "nextSteps": {
    "follow_up_questions": ["Questions to deepen understanding"],
    "suggested_assessments": ["Formal assessments that could validate"],
    "timeline": "When to reassess"
  }
}
```

---

## Quality Assurance Checklist

Before finalizing integrated profile, verify:

- [ ] Each framework assessment has confidence > 0.65
- [ ] Framework agreement score is documented
- [ ] All conflicts between frameworks are explored and explained
- [ ] Integrated profile is coherent and internally consistent
- [ ] Examples and evidence are specific and tied to transcription
- [ ] Growth opportunities are realistic and actionable
- [ ] Strength descriptions avoid stereotyping
- [ ] Conflict areas are honest but professional
- [ ] Recommendations are constructive and personalized
- [ ] Summary is concise (2-3 sentences)
- [ ] Entire profile is free of jargon or clearly defined
- [ ] Contextual factors are acknowledged

---

## Common Integration Patterns

### Pattern 1: Classic Leader (D, ENTJ, Type 8)
- Strategic, commanding, results-focused
- Strong in decisive action, weaker in empathy
- Confident and authoritative presence

### Pattern 2: Inspiring Leader (DI or I, ENFJ, Type 2 or 3)
- Charismatic, people-focused, achievement-driven
- Strong in motivation and interpersonal skills
- Balances results with relationship-building

### Pattern 3: Steady Implementer (S, ISFJ, Type 9)
- Reliable, supportive, process-focused
- Strong in loyalty and consistency
- Prefers stability and harmony

### Pattern 4: Expert Analyst (C, INTJ/INTP, Type 5)
- Knowledge-focused, analytical, systematic
- Strong in problem-solving and technical competence
- Prefers depth and independence

### Pattern 5: Creative Enthusiast (I, ENFP, Type 7)
- Spontaneous, energetic, possibility-focused
- Strong in innovation and adaptability
- Energizes groups with possibilities

---

## Version Information
- **Version**: 1.0
- **Last Updated**: 2026-02-03
- **Purpose**: Integrate DISC, MBTI, and Enneagram analysis
- **Language Support**: English, Portuguese (pt-BR, pt-PT)
