#!/bin/bash

################################################################################
# Audio Intelligence - Behavioral Analysis Runner
# CLI interface for batch audio analysis with AIOS orchestration
#
# Usage: ./run-audio-analysis.sh --person-id <id> --audio-file <path> [options]
################################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../" && pwd)"
SQUAD_ROOT="${PROJECT_ROOT}/squads/behavioral-analysis"
DATA_ROOT="${PROJECT_ROOT}/data"
LOGS_ROOT="${PROJECT_ROOT}/logs"
SCRIPTS_DIR="${SQUAD_ROOT}/scripts"

# Defaults
FRAMEWORK="all"
CONFIDENCE_THRESHOLD="0.70"
RAG_CONTEXT_LIMIT="5"
TAGS=""
VERBOSE=false
DRY_RUN=false

################################################################################
# Functions
################################################################################

print_header() {
    echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║ Audio Intelligence - Behavioral Analysis${NC}"
    echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
}

print_usage() {
    cat << EOF
Usage: $(basename "$0") [OPTIONS]

REQUIRED:
  --person-id <ID>              Person identifier
  --audio-file <PATH>           Path to audio file (mp3, wav, m4a, ogg)

OPTIONAL:
  --person-name <NAME>          Person's human-readable name
  --framework <FRAMEWORK>       Analysis framework (default: all)
                                Options: disc, mbti, enneagram, all
  --confidence <THRESHOLD>      Min confidence score (default: 0.70)
  --rag-limit <N>               RAG context limit (default: 5)
  --tags <TAGS>                 Comma-separated tags
  --output <DIR>                Output directory (default: data/analyses/)
  --verbose                     Verbose output
  --dry-run                     Show what would be done
  --help                        Show this message

EXAMPLES:
  # Basic analysis
  ./run-audio-analysis.sh --person-id person_001 --audio-file recording.mp3

  # Full analysis with tags
  ./run-audio-analysis.sh \\
    --person-id person_001 \\
    --person-name "John Doe" \\
    --audio-file recording.mp3 \\
    --framework all \\
    --tags "quarterly-review,coaching"

  # Dry run to see what would happen
  ./run-audio-analysis.sh --person-id person_001 --audio-file test.mp3 --dry-run

EOF
}

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_debug() {
    if [ "$VERBOSE" = true ]; then
        echo -e "${BLUE}[DEBUG]${NC} $1"
    fi
}

validate_file() {
    if [ ! -f "$1" ]; then
        log_error "File not found: $1"
        return 1
    fi
    return 0
}

validate_audio() {
    local file="$1"
    local extension="${file##*.}"
    extension="${extension,,}"  # Convert to lowercase

    case "$extension" in
        mp3|wav|m4a|ogg)
            log_debug "Audio file format valid: $extension"
            return 0
            ;;
        *)
            log_error "Unsupported audio format: $extension"
            log_error "Supported formats: mp3, wav, m4a, ogg"
            return 1
            ;;
    esac
}

validate_framework() {
    case "$1" in
        disc|mbti|enneagram|all)
            return 0
            ;;
        *)
            log_error "Invalid framework: $1"
            log_error "Valid options: disc, mbti, enneagram, all"
            return 1
            ;;
    esac
}

setup_directories() {
    log_debug "Setting up directories..."
    mkdir -p "${DATA_ROOT}/profiles"
    mkdir -p "${DATA_ROOT}/analyses"
    mkdir -p "${DATA_ROOT}/sessions"
    mkdir -p "${LOGS_ROOT}"
}

run_analysis() {
    local person_id="$1"
    local audio_file="$2"
    local framework="$3"

    log_info "Starting behavioral analysis..."
    log_debug "  Person ID: $person_id"
    log_debug "  Audio File: $audio_file"
    log_debug "  Framework: $framework"
    log_debug "  Confidence Threshold: $CONFIDENCE_THRESHOLD"
    log_debug "  RAG Context Limit: $RAG_CONTEXT_LIMIT"

    if [ "$DRY_RUN" = true ]; then
        log_warn "DRY RUN MODE - No actual analysis will be performed"
        echo ""
        echo "Command that would be executed:"
        echo "python ${SCRIPTS_DIR}/analyzer-mistral.py \\"
        echo "  --person-id \"$person_id\" \\"
        echo "  --audio-file \"$audio_file\" \\"
        echo "  --framework \"$framework\" \\"
        echo "  --confidence-threshold \"$CONFIDENCE_THRESHOLD\" \\"
        echo "  --rag-context-limit \"$RAG_CONTEXT_LIMIT\""
        if [ -n "$TAGS" ]; then
            echo "  --tags \"$TAGS\""
        fi
        echo ""
        return 0
    fi

    # Run Python analyzer
    python "${SCRIPTS_DIR}/analyzer-mistral.py" \
        --person-id "$person_id" \
        --audio-file "$audio_file" \
        --framework "$framework" \
        --confidence-threshold "$CONFIDENCE_THRESHOLD" \
        --rag-context-limit "$RAG_CONTEXT_LIMIT" \
        ${TAGS:+--tags "$TAGS"} \
        ${VERBOSE:+--verbose}

    return $?
}

print_summary() {
    local person_id="$1"
    local exit_code="$2"

    echo ""
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"

    if [ $exit_code -eq 0 ]; then
        log_info "Analysis completed successfully!"
        echo ""
        echo "Results saved to:"
        echo "  Profile: ${DATA_ROOT}/profiles/${person_id}.yaml"
        echo "  Analyses: ${DATA_ROOT}/analyses/${person_id}/"
        echo ""
        echo "View results:"
        echo "  1. Open dashboard: http://localhost:8000"
        echo "  2. Search for person: $person_id"
        echo "  3. Review profile and insights"
    else
        log_error "Analysis failed with exit code: $exit_code"
        echo ""
        echo "Check logs for details:"
        echo "  ${LOGS_ROOT}/orchestration.log"
    fi

    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo ""
}

################################################################################
# Main Script
################################################################################

main() {
    print_header
    echo ""

    # Parse arguments
    PERSON_ID=""
    AUDIO_FILE=""
    PERSON_NAME=""
    OUTPUT_DIR=""

    while [[ $# -gt 0 ]]; do
        case $1 in
            --person-id)
                PERSON_ID="$2"
                shift 2
                ;;
            --audio-file)
                AUDIO_FILE="$2"
                shift 2
                ;;
            --person-name)
                PERSON_NAME="$2"
                shift 2
                ;;
            --framework)
                FRAMEWORK="$2"
                shift 2
                ;;
            --confidence)
                CONFIDENCE_THRESHOLD="$2"
                shift 2
                ;;
            --rag-limit)
                RAG_CONTEXT_LIMIT="$2"
                shift 2
                ;;
            --tags)
                TAGS="$2"
                shift 2
                ;;
            --output)
                OUTPUT_DIR="$2"
                shift 2
                ;;
            --verbose)
                VERBOSE=true
                shift
                ;;
            --dry-run)
                DRY_RUN=true
                shift
                ;;
            --help)
                print_usage
                exit 0
                ;;
            *)
                log_error "Unknown option: $1"
                print_usage
                exit 1
                ;;
        esac
    done

    # Validate required arguments
    if [ -z "$PERSON_ID" ] || [ -z "$AUDIO_FILE" ]; then
        log_error "Missing required arguments"
        print_usage
        exit 1
    fi

    # Set output directory
    OUTPUT_DIR="${OUTPUT_DIR:-${DATA_ROOT}/analyses}"

    # Validate inputs
    log_info "Validating inputs..."
    validate_file "$AUDIO_FILE" || exit 1
    validate_audio "$AUDIO_FILE" || exit 1
    validate_framework "$FRAMEWORK" || exit 1

    log_debug "Confidence threshold: $CONFIDENCE_THRESHOLD"
    if (( $(echo "$CONFIDENCE_THRESHOLD < 0 || $CONFIDENCE_THRESHOLD > 1" | bc -l) )); then
        log_error "Confidence threshold must be between 0 and 1"
        exit 1
    fi

    # Setup
    setup_directories

    # Run analysis
    log_info "Running behavioral analysis workflow..."
    echo ""

    start_time=$(date +%s)
    run_analysis "$PERSON_ID" "$AUDIO_FILE" "$FRAMEWORK"
    exit_code=$?
    end_time=$(date +%s)
    duration=$((end_time - start_time))

    echo ""
    log_info "Analysis duration: ${duration} seconds"

    # Print summary
    print_summary "$PERSON_ID" $exit_code

    exit $exit_code
}

# Run main function
main "$@"
