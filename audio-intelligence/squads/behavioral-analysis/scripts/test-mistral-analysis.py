#!/usr/bin/env python3
"""
Test script for Mistral 7B behavioral analyzer
Tests the analyzer-mistral.py functionality with sample transcriptions
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from analyzer_mistral import (
        BehavioralAnalyzer,
        ConfigLoader,
        PromptLoader,
        OllamaClient,
    )
except ImportError as e:
    logger.error(f"Failed to import analyzer: {e}")
    sys.exit(1)


# ============================================================================
# TEST CASES
# ============================================================================

TEST_TRANSCRIPTS = {
    "disc_dominant": """
    Look, here's the situation. We need to make a decision quickly and move forward.
    I've analyzed all the options and the path forward is clear. We need to cut through
    the noise and execute now. Time is money. I won't tolerate delays. We're going to
    make this happen fast and win the market. Results matter, not excuses. Let's do this.
    """,

    "disc_influence": """
    Hey everyone! I just want to say how excited I am about this project. You know what?
    I absolutely love the energy the team has. Together, we're going to create something
    amazing! I've been telling everyone about this - people are already enthusiastic.
    Let's celebrate our wins and keep the momentum going. This is going to be incredible!
    I'd love to hear what everyone thinks about moving forward.
    """,

    "disc_steadiness": """
    I really appreciate everyone's input on this. I want to make sure we take our time
    and make the right decision together. What's important to me is that everyone feels
    comfortable and heard. I'm here to support whatever the team needs. Let's make sure
    we maintain our good relationships through this process. Stability and harmony are
    key for me. How does everyone feel about this approach?
    """,

    "disc_conscientiousness": """
    Let me walk through the data carefully. I've analyzed all the variables and according
    to our established criteria, option B is superior. However, we need to verify the
    assumptions in the model before proceeding. The details are critical here. We should
    document everything precisely and ensure full compliance with our standards. Accuracy
    is non-negotiable. Let me show you the exact specifications.
    """,

    "portuguese_sample": """
    Olá pessoal! Eu adorei a ideia que vocês tiveram. Vamos trabalhar juntos nesse projeto,
    porque acredito que a equipe é fundamental para o sucesso. Eu estou aqui para apoiar
    qualquer coisa que vocês precisem. A harmonia e o trabalho em equipe são muito importantes
    para mim. Como vocês se sentem sobre essa direção?
    """,

    "short_transcript": "Sim, eu concordo.",

    "technical_discussion": """
    I need to verify several technical parameters before we proceed. Looking at the architecture,
    we should examine the database schema and API response times. Can we get the exact metrics
    on latency? The performance baseline is crucial for our analysis. I'd like to see the
    detailed specifications and implementation documentation. We need accuracy here.
    """,
}


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

def test_config_loader():
    """Test configuration loading."""
    print("\n" + "="*60)
    print("TEST: Config Loader")
    print("="*60)

    try:
        config = ConfigLoader()
        print(f"✓ Config loaded successfully")
        print(f"  - Model: {config.get('model.name')}")
        print(f"  - Temperature: {config.get('model.parameters.temperature')}")
        print(f"  - API URL: {config.get('deployment.api.base_url')}")
        return True
    except Exception as e:
        print(f"✗ Config loading failed: {e}")
        return False


def test_prompt_loader():
    """Test prompt loading."""
    print("\n" + "="*60)
    print("TEST: Prompt Loader")
    print("="*60)

    try:
        loader = PromptLoader()
        system_prompt = loader.load_system_prompt()
        print(f"✓ System prompt loaded ({len(system_prompt)} chars)")

        for framework in ['DISC', 'MBTI', 'ENNEAGRAM']:
            prompt = loader.load_framework_prompt(framework)
            print(f"✓ {framework} prompt loaded ({len(prompt)} chars)")

        return True
    except FileNotFoundError as e:
        print(f"✗ Prompt file not found: {e}")
        return False
    except Exception as e:
        print(f"✗ Prompt loading failed: {e}")
        return False


def test_ollama_connection():
    """Test Ollama API connection."""
    print("\n" + "="*60)
    print("TEST: Ollama API Connection")
    print("="*60)

    try:
        client = OllamaClient(timeout=10)
        print(f"✓ Ollama client initialized")
        print(f"  - URL: {client.full_url}")
        print(f"  - Timeout: {client.timeout}s")

        # Try a simple test call
        print("  - Testing API connection...")
        response = client.generate(
            model="mistral:latest",
            system_prompt="You are a helpful assistant.",
            user_prompt="Say 'OK' in JSON: {\"status\": \"ok\"}",
            temperature=0.3,
            max_tokens=10,
        )

        if 'response' in response:
            print(f"✓ API connection successful")
            return True
        else:
            print(f"✗ Unexpected response format: {response}")
            return False

    except RuntimeError as e:
        print(f"✗ API connection failed: {e}")
        print("  - Make sure Ollama is running on localhost:11434")
        return False
    except Exception as e:
        print(f"✗ Connection test failed: {e}")
        return False


def test_transcript_analysis(name: str, transcript: str):
    """Test analysis of a transcript."""
    print(f"\n{'-'*60}")
    print(f"Analyzing: {name}")
    print(f"Length: {len(transcript.split())} words")
    print(f"{'-'*60}")

    try:
        analyzer = BehavioralAnalyzer()
        results = analyzer.analyze(transcript, frameworks=['DISC'])

        # Check for errors
        if 'error' in results:
            print(f"✗ Analysis error: {results['error']}")
            return False

        # Print DISC results if available
        if 'disc' in results:
            disc = results['disc']
            if 'scores' in disc:
                scores = disc['scores']
                print(f"✓ DISC Analysis:")
                print(f"  - Dominance: {scores.get('dominance', 'N/A')}%")
                print(f"  - Influence: {scores.get('influence', 'N/A')}%")
                print(f"  - Steadiness: {scores.get('steadiness', 'N/A')}%")
                print(f"  - Conscientiousness: {scores.get('conscientiousness', 'N/A')}%")
                print(f"  - Confidence: {disc.get('confidence', 'N/A'):.1%}")
            else:
                print(f"✓ DISC Analysis (simplified format):")
                print(f"  - Dominance: {disc.get('dominance', 'N/A')}%")
                print(f"  - Influence: {disc.get('influence', 'N/A')}%")
                print(f"  - Steadiness: {disc.get('steadiness', 'N/A')}%")
                print(f"  - Conscientiousness: {disc.get('conscientiousness', 'N/A')}%")
                print(f"  - Confidence: {disc.get('confidence', 'N/A'):.1%}")

        # Print indicators if available
        if 'disc' in results and 'indicators' in results['disc']:
            print(f"  - Indicators: {len(results['disc']['indicators'])} found")

        # Print language detection
        if 'language' in results:
            print(f"  - Language: {results['language']}")

        return True

    except Exception as e:
        print(f"✗ Analysis failed: {e}")
        logger.exception("Full error trace:")
        return False


def run_full_test_suite():
    """Run complete test suite."""
    print("\n" + "="*60)
    print("MISTRAL 7B BEHAVIORAL ANALYZER - TEST SUITE")
    print("="*60)
    print(f"Started: {datetime.now().isoformat()}")

    results = {}

    # Test 1: Config loading
    results['config_loader'] = test_config_loader()

    # Test 2: Prompt loading
    results['prompt_loader'] = test_prompt_loader()

    # Test 3: Ollama connection
    results['ollama_connection'] = test_ollama_connection()

    # Test 4: Transcript analyses (only if connection works)
    if results.get('ollama_connection'):
        results['transcript_analyses'] = {}
        for name, transcript in TEST_TRANSCRIPTS.items():
            results['transcript_analyses'][name] = test_transcript_analysis(name, transcript)
    else:
        print("\n" + "="*60)
        print("SKIPPING TRANSCRIPT TESTS (Ollama not available)")
        print("="*60)

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    for test_name, passed in results.items():
        if isinstance(passed, dict):
            # Sub-tests
            passed_count = sum(1 for v in passed.values() if v)
            total = len(passed)
            status = "PASS" if passed_count == total else "PARTIAL"
            print(f"{test_name}: {status} ({passed_count}/{total})")
        else:
            status = "PASS" if passed else "FAIL"
            print(f"{test_name}: {status}")

    total_tests = sum(1 for r in results.values() if not isinstance(r, dict))
    passed_tests = sum(1 for r in results.values() if r is True)

    print(f"\nOverall: {passed_tests}/{total_tests} core tests passed")

    # End
    print(f"Completed: {datetime.now().isoformat()}")
    print("="*60 + "\n")

    return all(v is True for k, v in results.items() if not isinstance(v, dict))


# ============================================================================
# CLI
# ============================================================================

def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "config":
            test_config_loader()
        elif command == "prompts":
            test_prompt_loader()
        elif command == "connection":
            test_ollama_connection()
        elif command == "analyze":
            if len(sys.argv) > 2:
                transcript_name = sys.argv[2]
                if transcript_name in TEST_TRANSCRIPTS:
                    test_transcript_analysis(
                        transcript_name,
                        TEST_TRANSCRIPTS[transcript_name]
                    )
                else:
                    print(f"Unknown transcript: {transcript_name}")
                    print(f"Available: {', '.join(TEST_TRANSCRIPTS.keys())}")
            else:
                print("Usage: python3 test-mistral-analysis.py analyze <transcript_name>")
                print(f"Available transcripts: {', '.join(TEST_TRANSCRIPTS.keys())}")
        else:
            print(f"Unknown command: {command}")
            print("Available commands: config, prompts, connection, analyze")
    else:
        # Run full test suite
        success = run_full_test_suite()
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
