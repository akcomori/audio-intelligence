#!/usr/bin/env python3
"""
Quick behavioral analysis with Mistral 7B integration
Supports both keyword-based (fallback) and Mistral-based analysis
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

# Try to use Mistral analyzer, fall back to keyword-based if not available
USE_MISTRAL = True
MISTRAL_MODULE_PATH = Path(__file__).parent / "squads" / "behavioral-analysis" / "scripts" / "analyzer-mistral.py"

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# MISTRAL ANALYSIS
# ============================================================================

def try_mistral_analysis(transcript: str) -> dict:
    """
    Try to analyze using Mistral 7B via analyzer-mistral.py

    Args:
        transcript: Text to analyze

    Returns:
        Analysis results or None if Mistral not available
    """
    try:
        # Import the analyzer dynamically
        import sys
        import importlib.util

        analyzer_path = Path(__file__).parent / "squads" / "behavioral-analysis" / "scripts" / "analyzer-mistral.py"

        if not analyzer_path.exists():
            logger.warning(f"Mistral analyzer not found at {analyzer_path}")
            return None

        # Load the module
        spec = importlib.util.spec_from_file_location("analyzer_mistral", analyzer_path)
        analyzer_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(analyzer_module)

        # Create analyzer and run analysis
        analyzer = analyzer_module.BehavioralAnalyzer()
        results = analyzer.analyze(transcript, frameworks=['DISC', 'MBTI', 'ENNEAGRAM'])

        logger.info("Mistral analysis completed successfully")
        return results

    except Exception as e:
        logger.warning(f"Mistral analysis failed: {e}")
        return None


# ============================================================================
# FALLBACK KEYWORD-BASED ANALYSIS
# ============================================================================

def keyword_based_analysis(text: str) -> dict:
    """
    Fallback keyword-based analysis (original implementation).

    Args:
        text: Transcript text

    Returns:
        Analysis dictionary
    """
    logger.info("Using keyword-based analysis (fallback)")

    # Simple analysis
    word_count = len(text.split())

    # DISC estimation (simple)
    disc_scores = {
        'dominance': 50,
        'influence': 60,
        'steadiness': 40,
        'conscientiousness': 55
    }

    # Check some keywords
    keywords_d = ['resultado', 'decisão', 'rápido', 'eficiência', 'vamos fazer']
    keywords_i = ['equipe', 'pessoas', 'adorei', 'fantástico', 'empolgante']
    keywords_s = ['paciência', 'apoio', 'ajudar', 'leal', 'estável']
    keywords_c = ['detalhes', 'análise', 'preciso', 'dados', 'processo']

    for kw in keywords_d:
        if kw in text.lower():
            disc_scores['dominance'] += 5

    for kw in keywords_i:
        if kw in text.lower():
            disc_scores['influence'] += 5

    for kw in keywords_s:
        if kw in text.lower():
            disc_scores['steadiness'] += 5

    for kw in keywords_c:
        if kw in text.lower():
            disc_scores['conscientiousness'] += 5

    # Normalize
    total = sum(disc_scores.values())
    for key in disc_scores:
        disc_scores[key] = min(100, int((disc_scores[key] / total) * 100))

    # Sentiment (simple)
    positive_words = ['adorei', 'amei', 'perfeito', 'incrível', 'feliz', 'alegre']
    negative_words = ['ruim', 'problema', 'difícil', 'triste', 'frustrado']

    sentiment = 0
    for word in positive_words:
        sentiment += text.lower().count(word)
    for word in negative_words:
        sentiment -= text.lower().count(word)

    sentiment = max(-1, min(1, sentiment / 10))

    # Analysis result
    analysis = {
        'timestamp': datetime.now().isoformat(),
        'analysis_type': 'keyword_based',
        'metrics': {
            'word_count': word_count,
            'sentiment': round(sentiment, 2)
        },
        'disc': {
            'dominance': disc_scores['dominance'],
            'influence': disc_scores['influence'],
            'steadiness': disc_scores['steadiness'],
            'conscientiousness': disc_scores['conscientiousness'],
            'primary_style': max(disc_scores, key=disc_scores.get).upper()[0],
            'confidence': 0.5,  # Low confidence for keyword-based
        },
        'mbti_estimate': 'ENFP' if disc_scores['influence'] > 70 else 'INTJ' if disc_scores['conscientiousness'] > 70 else 'ESFP',
        'summary': f"Falou {word_count} palavras com sentimento {sentiment:.1f}",
        'note': 'This is a basic keyword-based analysis. Use analyzer-mistral.py for more accurate results.'
    }

    return analysis


# ============================================================================
# MAIN ANALYSIS
# ============================================================================

def analyze_transcript(transcript_file: str, use_mistral: bool = True) -> dict:
    """
    Analyze transcript with optional Mistral integration.

    Args:
        transcript_file: Path to transcript JSON file
        use_mistral: Whether to try Mistral analysis first

    Returns:
        Analysis results
    """
    # Load transcript
    if not Path(transcript_file).exists():
        print(f"Error: File not found: {transcript_file}")
        sys.exit(1)

    with open(transcript_file, encoding='utf-8') as f:
        data = json.load(f)

    text = data.get('transcript', {}).get('text', '') or data.get('text', '')

    if not text:
        print("Error: No transcript text found")
        sys.exit(1)

    logger.info(f"Loaded transcript with {len(text.split())} words")

    # Try Mistral analysis first
    if use_mistral:
        logger.info("Attempting Mistral 7B analysis...")
        analysis = try_mistral_analysis(text)
        if analysis and 'error' not in analysis:
            analysis['source'] = transcript_file
            analysis['analysis_method'] = 'mistral_7b'
            return analysis

    # Fallback to keyword-based
    analysis = keyword_based_analysis(text)
    analysis['source'] = transcript_file

    return analysis


# ============================================================================
# OUTPUT FORMATTING
# ============================================================================

def print_analysis(analysis: dict) -> None:
    """Print formatted analysis results."""
    print("\n" + "="*60)
    print("BEHAVIORAL ANALYSIS")
    print("="*60)

    # Check analysis type
    analysis_method = analysis.get('analysis_method', 'unknown')
    print(f"\nMethod: {analysis_method}")

    # DISC Results
    if 'disc' in analysis:
        print(f"\nDISC Profile:")
        disc = analysis['disc']
        if 'scores' in disc:
            scores = disc['scores']
            print(f"  Dominance:         {scores.get('dominance', 'N/A')}%")
            print(f"  Influence:         {scores.get('influence', 'N/A')}%")
            print(f"  Steadiness:        {scores.get('steadiness', 'N/A')}%")
            print(f"  Conscientiousness: {scores.get('conscientiousness', 'N/A')}%")
        else:
            print(f"  Dominance:         {disc.get('dominance', 'N/A')}%")
            print(f"  Influence:         {disc.get('influence', 'N/A')}%")
            print(f"  Steadiness:        {disc.get('steadiness', 'N/A')}%")
            print(f"  Conscientiousness: {disc.get('conscientiousness', 'N/A')}%")

        primary = disc.get('primaryStyle') or disc.get('primary_style')
        if primary:
            print(f"  PRIMARY TYPE:      {primary}")

        confidence = disc.get('confidence')
        if confidence:
            print(f"  CONFIDENCE:        {confidence:.1%}")

    # MBTI Results
    if 'mbti' in analysis:
        mbti = analysis['mbti']
        mbti_type = mbti.get('type') or analysis.get('mbti_estimate')
        if mbti_type:
            print(f"\nMBTI Type: {mbti_type}")
        if 'confidence' in mbti:
            print(f"  CONFIDENCE: {mbti['confidence']:.1%}")

    # Enneagram Results
    if 'enneagram' in analysis:
        ennea = analysis['enneagram']
        if 'primaryType' in ennea:
            ennea_type = ennea['primaryType']
            wing = ennea.get('wing', '')
            print(f"\nEnneagram Type: {ennea_type}{wing}")
        if 'confidence' in ennea:
            print(f"  CONFIDENCE: {ennea['confidence']:.1%}")

    # Metrics
    if 'metrics' in analysis:
        metrics = analysis['metrics']
        print(f"\nMetrics:")
        print(f"  Words: {metrics.get('word_count', 'N/A')}")
        if 'sentiment' in metrics:
            print(f"  Sentiment: {metrics['sentiment']}")
        if 'language' in metrics:
            print(f"  Language: {metrics['language']}")

    # Summary
    if 'summary' in analysis:
        print(f"\nSummary: {analysis['summary']}")

    if 'note' in analysis:
        print(f"\nNote: {analysis['note']}")

    print("\n" + "="*60 + "\n")


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("""
Usage: python3 quick-analyze.py <transcript.json> [--keyword-only]

Arguments:
  transcript.json   Path to JSON file with transcript
  --keyword-only    Use only keyword-based analysis (skip Mistral)

Examples:
  python3 quick-analyze.py data/transcript.json
  python3 quick-analyze.py data/transcript.json --keyword-only

Notes:
  - This script tries to use Mistral 7B analysis by default
  - Falls back to keyword-based analysis if Mistral is unavailable
  - Use analyzer-mistral.py for more advanced features
        """)
        sys.exit(1)

    transcript_file = sys.argv[1]
    use_mistral = '--keyword-only' not in sys.argv

    print(f"\nAnalyzing: {transcript_file}")

    try:
        analysis = analyze_transcript(transcript_file, use_mistral=use_mistral)

        # Display results
        print_analysis(analysis)

        # Save results
        output_file = transcript_file.replace('.json', '-analyzed.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)

        print(f"✅ Analysis saved: {output_file}")

    except Exception as e:
        print(f"Error: {e}")
        logger.error(f"Analysis failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
