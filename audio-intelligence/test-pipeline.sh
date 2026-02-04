#!/bin/bash

###############################################################################
# Audio Intelligence Pipeline Test
# End-to-end test: Audio → Segment → Transcribe → Analyze → Profile
###############################################################################

set -e

echo "=========================================="
echo "🎙️  Audio Intelligence - Pipeline Test"
echo "=========================================="

# Paths
AUDIO_DIR="./data/audio/raw"
SEGMENTS_DIR="./data/audio/segments"
TRANSCRIPTS_DIR="./data/transcripts"
PROFILES_DIR="./data/profiles"
SCRIPTS_DIR="./squads/behavioral-analysis/scripts"

# Create dirs
mkdir -p "$AUDIO_DIR" "$SEGMENTS_DIR" "$TRANSCRIPTS_DIR" "$PROFILES_DIR"

# Check if audio file provided
if [ -z "$1" ]; then
    echo ""
    echo "❌ No audio file provided!"
    echo ""
    echo "Usage: ./test-pipeline.sh <audio_file>"
    echo ""
    echo "Example:"
    echo "  ./test-pipeline.sh recording.m4a"
    echo ""
    echo "Steps:"
    echo "  1. Use PLAUD or your device to record ~1-5 minutes of audio"
    echo "  2. Copy file to this directory or provide full path"
    echo "  3. Run: ./test-pipeline.sh your-audio.m4a"
    echo ""
    exit 1
fi

AUDIO_FILE="$1"

if [ ! -f "$AUDIO_FILE" ]; then
    echo "❌ Audio file not found: $AUDIO_FILE"
    exit 1
fi

echo ""
echo "📁 Input: $AUDIO_FILE"
echo ""

# ============================================================================
# Phase 1: Copy audio to raw directory
# ============================================================================
echo "════════════════════════════════════════"
echo "Phase 1: Ingest Audio"
echo "════════════════════════════════════════"
cp "$AUDIO_FILE" "$AUDIO_DIR/"
echo "✅ Audio copied to $AUDIO_DIR"

# ============================================================================
# Phase 2: Segment audio with VAD
# ============================================================================
echo ""
echo "════════════════════════════════════════"
echo "Phase 2: Segment Audio (VAD)"
echo "════════════════════════════════════════"
python3 "$SCRIPTS_DIR/audio-segmenter.py" "$AUDIO_DIR/$(basename $AUDIO_FILE)" "$SEGMENTS_DIR"
echo "✅ Audio segmented"

# ============================================================================
# Phase 3: Transcribe segments with Whisper
# ============================================================================
echo ""
echo "════════════════════════════════════════"
echo "Phase 3: Transcribe with Whisper"
echo "════════════════════════════════════════"
python3 "$SCRIPTS_DIR/whisper-transcriber.py" "$SEGMENTS_DIR" "$TRANSCRIPTS_DIR" base
echo "✅ Audio transcribed"

# ============================================================================
# Phase 4: Analyze first transcript
# ============================================================================
echo ""
echo "════════════════════════════════════════"
echo "Phase 4: Behavioral Analysis"
echo "════════════════════════════════════════"

# Find first transcript JSON
FIRST_TRANSCRIPT=$(find "$TRANSCRIPTS_DIR" -name "*-seg*.json" | head -1)

if [ -z "$FIRST_TRANSCRIPT" ]; then
    echo "❌ No transcript found!"
    exit 1
fi

echo "📄 Analyzing: $(basename $FIRST_TRANSCRIPT)"
node "$SCRIPTS_DIR/behavioral-analyzer.js" "$FIRST_TRANSCRIPT"
echo "✅ Behavioral analysis complete"

# ============================================================================
# Phase 5: Create profile
# ============================================================================
echo ""
echo "════════════════════════════════════════"
echo "Phase 5: Create Person Profile"
echo "════════════════════════════════════════"

# Use filename or default person
PERSON_NAME="${2:-Você}"
node -e "
const { ProfileManager } = require('./squads/behavioral-analysis/scripts/profile-manager.js');
const pm = new ProfileManager('$PROFILES_DIR');
pm.createProfile('$PERSON_NAME', 'speaker');
" || echo "⚠️  Using default profile"

echo "✅ Person profile created"

# ============================================================================
# Phase 6: Display Results
# ============================================================================
echo ""
echo "════════════════════════════════════════"
echo "📊 RESULTS"
echo "════════════════════════════════════════"
echo ""

echo "📁 Output Files:"
echo "  Transcripts: $TRANSCRIPTS_DIR/"
echo "  Profiles: $PROFILES_DIR/"
echo ""

# Show first profile
PROFILE_FILE=$(find "$PROFILES_DIR" -name "profile.md" | head -1)
if [ -f "$PROFILE_FILE" ]; then
    echo "📋 Profile Created:"
    echo "---"
    head -30 "$PROFILE_FILE"
    echo "---"
    echo ""
    echo "Full profile: $PROFILE_FILE"
fi

echo ""
echo "════════════════════════════════════════"
echo "✅ Pipeline test complete!"
echo "════════════════════════════════════════"
echo ""
echo "Next steps:"
echo "1. Review the generated profile:"
echo "   cat $PROFILE_FILE"
echo ""
echo "2. Check detailed analysis:"
echo "   cat $TRANSCRIPTS_DIR/*.json"
echo ""
echo "3. Continue with more recordings!"
echo ""
