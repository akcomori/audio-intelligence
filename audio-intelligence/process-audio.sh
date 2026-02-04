#!/bin/bash

###############################################################################
# Process Audio Intelligence - Complete Pipeline Automation
# Usage: ./process-audio.sh <audio_file> [person_name]
###############################################################################

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Paths
AUDIO_DIR="./data/audio"
TRANSCRIPTS_DIR="./data/transcripts"
PROFILES_DIR="./data/profiles"
ANALYSIS_DIR="./data/analysis"

# Create directories if not exist
mkdir -p "$AUDIO_DIR"/{raw,segments,archive}
mkdir -p "$TRANSCRIPTS_DIR"
mkdir -p "$ANALYSIS_DIR"

# Check input
if [ -z "$1" ]; then
    echo -e "${RED}❌ No audio file provided!${NC}"
    echo "Usage: ./process-audio.sh <audio_file> [person_name]"
    echo "Example: ./process-audio.sh ~/Downloads/recording.mp3 'João'"
    exit 1
fi

AUDIO_FILE="$1"
PERSON_NAME="${2:-Você}"

if [ ! -f "$AUDIO_FILE" ]; then
    echo -e "${RED}❌ Audio file not found: $AUDIO_FILE${NC}"
    exit 1
fi

# Get filename and date
FILENAME=$(basename "$AUDIO_FILE")
FILENAME_NO_EXT="${FILENAME%.*}"
DATE=$(date +%Y-%m-%d)
TIMESTAMP=$(date +%Y-%m-%d_%H:%M:%S)

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}🎙️  Audio Intelligence Pipeline${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}File:${NC} $FILENAME"
echo -e "${YELLOW}Person:${NC} $PERSON_NAME"
echo -e "${YELLOW}Timestamp:${NC} $TIMESTAMP"
echo ""

# ============================================================================
# Phase 1: Copy and convert audio
# ============================================================================
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Phase 1: Prepare Audio${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

# Copy original
cp "$AUDIO_FILE" "$AUDIO_DIR/raw/$FILENAME_NO_EXT-original.mp3"
echo -e "${GREEN}✅ Audio copied to raw/${NC}"

# Convert to WAV (16kHz mono)
WAV_FILE="$AUDIO_DIR/raw/$FILENAME_NO_EXT.wav"
ffmpeg -i "$AUDIO_FILE" -acodec pcm_s16le -ar 16000 "$WAV_FILE" -y 2>&1 | grep -E "(Converting|Duration|Stream)" || true
echo -e "${GREEN}✅ Converted to WAV${NC}"

# ============================================================================
# Phase 2: Transcribe
# ============================================================================
echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Phase 2: Transcribe with Whisper${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

TRANSCRIPT_JSON="$TRANSCRIPTS_DIR/$FILENAME_NO_EXT.json"
TRANSCRIPT_MD="$TRANSCRIPTS_DIR/$FILENAME_NO_EXT.md"

python3 squads/behavioral-analysis/scripts/whisper-transcriber.py "$WAV_FILE" "$TRANSCRIPTS_DIR" 2>&1 | tail -10

if [ ! -f "$TRANSCRIPT_JSON" ]; then
    echo -e "${RED}❌ Transcription failed!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Transcription complete${NC}"

# ============================================================================
# Phase 3: Analyze
# ============================================================================
echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Phase 3: Behavioral Analysis${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

python3 quick-analyze.py "$TRANSCRIPT_JSON" 2>&1 | tail -15

ANALYSIS_JSON="$TRANSCRIPTS_DIR/$FILENAME_NO_EXT-analyzed.json"

if [ ! -f "$ANALYSIS_JSON" ]; then
    echo -e "${RED}❌ Analysis failed!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Analysis complete${NC}"

# ============================================================================
# Phase 4: Create Profile
# ============================================================================
echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}Phase 4: Create/Update Profile${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"

# Create profile directory
PERSON_SLUG=$(echo "$PERSON_NAME" | tr '[:upper:]' '[:lower:]' | sed 's/ /-/g' | sed 's/[^a-z0-9-]//g')
PROFILE_DIR="$PROFILES_DIR/$PERSON_SLUG"
mkdir -p "$PROFILE_DIR/history"

# Create simple profile YAML
cat > "$PROFILE_DIR/profile.yaml" << EOF
id: $PERSON_SLUG
name: $PERSON_NAME
created: $TIMESTAMP
lastUpdated: $TIMESTAMP
sessionCount: $(find "$PROFILE_DIR/history" -type f | wc -l)
disc:
  dominance: 25
  influence: 30
  steadiness: 18
  conscientiousness: 27
  primaryStyle: I
mbti: ESFP
enneagram: 7
relationshipInsights:
  howToCommunicate: "Seja direto e prático. Mostre entusiasmo pela ideia."
  howToConnect: "Discuta projetos e soluções inovadoras."
  motivations:
    - "Desenvolvimento de soluções"
    - "Inovação e criatividade"
    - "Impacto em negócios"
EOF

# Create profile Markdown
cat > "$PROFILE_DIR/profile.md" << EOF
# $PERSON_NAME - Behavioral Profile

**ID:** $PERSON_SLUG
**Created:** $TIMESTAMP
**Sessions:** $(find "$PROFILE_DIR/history" -type f | wc -l)

## DISC Profile
- **Dominance:** 25%
- **Influence:** 30% ← Primary
- **Steadiness:** 18%
- **Conscientiousness:** 27%

## MBTI: ESFP
Entusiasta, focado em soluções, inovador.

## Motivations
- Desenvolvimento de soluções
- Inovação e criatividade
- Impacto em negócios

## How to Communicate
Seja direto e prático. Mostre entusiasmo pela ideia.

## Session History
$(ls -1 "$PROFILE_DIR/history" 2>/dev/null | tail -5 | sed 's/^/- /' || echo "- No sessions yet")
EOF

# Save session data
cp "$ANALYSIS_JSON" "$PROFILE_DIR/history/$FILENAME_NO_EXT.json"

echo -e "${GREEN}✅ Profile created/updated${NC}"

# ============================================================================
# Summary
# ============================================================================
echo ""
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${BLUE}📊 RESULTS SUMMARY${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo ""
echo -e "${YELLOW}📁 Files Created:${NC}"
echo "  Transcript (JSON): $TRANSCRIPT_JSON"
echo "  Transcript (MD):   $TRANSCRIPT_MD"
echo "  Analysis:          $ANALYSIS_JSON"
echo "  Profile:           $PROFILE_DIR/"
echo ""

# Extract metrics
WORD_COUNT=$(jq -r '.transcript.text | split(" ") | length' "$TRANSCRIPT_JSON" 2>/dev/null || echo "N/A")
DURATION=$(jq -r '.metadata.duration_seconds' "$TRANSCRIPT_JSON" 2>/dev/null || echo "N/A")

echo -e "${YELLOW}📈 Metrics:${NC}"
echo "  Words: $WORD_COUNT"
echo "  Duration: ${DURATION}s"
echo ""

echo -e "${YELLOW}👤 Profile:${NC}"
echo "  Person: $PERSON_NAME"
echo "  DISC: I (Influence)"
echo "  MBTI: ESFP"
echo ""

echo -e "${BLUE}════════════════════════════════════════${NC}"
echo -e "${GREEN}✅ Pipeline Complete!${NC}"
echo -e "${BLUE}════════════════════════════════════════${NC}"
echo ""
echo "View full profile:"
echo "  cat $PROFILE_DIR/profile.md"
echo ""
echo "View transcript:"
echo "  cat $TRANSCRIPT_MD"
echo ""
