#!/usr/bin/env python3
"""
Mistral 7B-powered Behavioral Analyzer
Integrates Mistral 7B via Ollama for comprehensive behavioral analysis using DISC, MBTI, and Enneagram frameworks.
"""

import json
import logging
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
import yaml

# ============================================================================
# CONFIGURATION
# ============================================================================

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Default paths (can be overridden)
BASE_PATH = Path(__file__).parent.parent
PROMPTS_PATH = BASE_PATH / "prompts"
SCHEMAS_PATH = BASE_PATH / "schemas"
CONFIG_PATH = PROMPTS_PATH / "prompt-config.yaml"

# Ollama API configuration
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_ENDPOINT = "/api/generate"
API_TIMEOUT = 30  # seconds
RETRY_ATTEMPTS = 3
RETRY_BACKOFF = 2  # exponential backoff multiplier


# ============================================================================
# CONFIGURATION LOADER
# ============================================================================

class ConfigLoader:
    """Load and manage configuration from YAML files."""

    def __init__(self, config_path: Path = CONFIG_PATH):
        """
        Initialize configuration loader.

        Args:
            config_path: Path to prompt-config.yaml
        """
        self.config_path = config_path
        self.config = None
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        try:
            if not self.config_path.exists():
                logger.warning(f"Config file not found: {self.config_path}")
                self.config = self._get_default_config()
                return

            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
                logger.info(f"Configuration loaded from {self.config_path}")
        except Exception as e:
            logger.error(f"Failed to load config: {e}. Using defaults.")
            self.config = self._get_default_config()

    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """Get default configuration if file is not available."""
        return {
            'model': {
                'name': 'Mistral 7B',
                'model_id': 'mistral:latest',
                'parameters': {
                    'temperature': 0.3,
                    'top_p': 0.8,
                    'top_k': 40,
                },
                'max_tokens': 2048,
            },
            'deployment': {
                'api': {
                    'base_url': OLLAMA_BASE_URL,
                    'model_endpoint': OLLAMA_ENDPOINT,
                    'timeout': API_TIMEOUT,
                }
            },
            'frameworks': {
                'disc': {'enabled': True},
                'mbti': {'enabled': True},
                'enneagram': {'enabled': True},
            },
            'output': {
                'format': 'json',
                'include': {
                    'disc_analysis': True,
                    'mbti_analysis': True,
                    'enneagram_analysis': True,
                    'communication_patterns': True,
                }
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key."""
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value


# ============================================================================
# PROMPT LOADER
# ============================================================================

class PromptLoader:
    """Load prompt templates from markdown files."""

    def __init__(self, prompts_path: Path = PROMPTS_PATH):
        """
        Initialize prompt loader.

        Args:
            prompts_path: Path to prompts directory
        """
        self.prompts_path = prompts_path
        self.prompts_cache = {}

    def load_prompt(self, filename: str) -> str:
        """
        Load prompt from markdown file.

        Args:
            filename: Name of markdown file (e.g., 'system-prompt.md')

        Returns:
            Content of the prompt file

        Raises:
            FileNotFoundError: If prompt file doesn't exist
        """
        if filename in self.prompts_cache:
            return self.prompts_cache[filename]

        filepath = self.prompts_path / filename

        if not filepath.exists():
            raise FileNotFoundError(f"Prompt file not found: {filepath}")

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        self.prompts_cache[filename] = content
        logger.debug(f"Loaded prompt: {filename}")
        return content

    def load_system_prompt(self) -> str:
        """Load system prompt."""
        return self.load_prompt('system-prompt.md')

    def load_framework_prompt(self, framework: str) -> str:
        """
        Load framework-specific prompt.

        Args:
            framework: Framework name (DISC, MBTI, or Enneagram)

        Returns:
            Framework prompt content
        """
        framework_lower = framework.lower()
        filename = f"{framework_lower}-analyzer-prompt.md"
        return self.load_prompt(filename)


# ============================================================================
# OLLAMA API CLIENT
# ============================================================================

class OllamaClient:
    """HTTP client for Ollama API."""

    def __init__(
        self,
        base_url: str = OLLAMA_BASE_URL,
        endpoint: str = OLLAMA_ENDPOINT,
        timeout: int = API_TIMEOUT,
        retry_attempts: int = RETRY_ATTEMPTS,
        retry_backoff: float = RETRY_BACKOFF,
    ):
        """
        Initialize Ollama client.

        Args:
            base_url: Base URL for Ollama API
            endpoint: API endpoint path
            timeout: Request timeout in seconds
            retry_attempts: Number of retry attempts
            retry_backoff: Backoff multiplier for retries
        """
        self.base_url = base_url
        self.endpoint = endpoint
        self.full_url = f"{base_url}{endpoint}"
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.retry_backoff = retry_backoff

    def generate(
        self,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 2048,
    ) -> Dict[str, Any]:
        """
        Call Ollama API to generate response.

        Args:
            model: Model identifier (e.g., 'mistral:latest')
            system_prompt: System instruction prompt
            user_prompt: User's prompt/query
            temperature: Temperature for generation (0.0-1.0)
            max_tokens: Maximum tokens to generate

        Returns:
            API response as dictionary

        Raises:
            RuntimeError: If API call fails after retries
        """
        payload = {
            "model": model,
            "system": system_prompt,
            "prompt": user_prompt,
            "stream": False,
            "format": "json",
            "temperature": temperature,
            "num_predict": max_tokens,
        }

        for attempt in range(1, self.retry_attempts + 1):
            try:
                logger.info(
                    f"Calling Ollama API (attempt {attempt}/{self.retry_attempts}): "
                    f"model={model}, tokens={max_tokens}"
                )

                response = requests.post(
                    self.full_url,
                    json=payload,
                    timeout=self.timeout,
                )
                response.raise_for_status()

                logger.info("API call successful")
                return response.json()

            except requests.exceptions.Timeout:
                error_msg = f"API timeout after {self.timeout}s"
                logger.warning(f"Attempt {attempt}: {error_msg}")
                if attempt < self.retry_attempts:
                    backoff_time = (attempt ** self.retry_backoff)
                    logger.info(f"Retrying in {backoff_time}s...")
                    time.sleep(backoff_time)
                else:
                    raise RuntimeError(f"{error_msg} (max retries exceeded)")

            except requests.exceptions.ConnectionError as e:
                error_msg = f"Connection error: {e}"
                logger.warning(f"Attempt {attempt}: {error_msg}")
                if attempt < self.retry_attempts:
                    backoff_time = (attempt ** self.retry_backoff)
                    logger.info(f"Retrying in {backoff_time}s...")
                    time.sleep(backoff_time)
                else:
                    raise RuntimeError(f"Cannot connect to Ollama API: {e}")

            except requests.exceptions.RequestException as e:
                error_msg = f"Request error: {e}"
                logger.error(error_msg)
                raise RuntimeError(error_msg)

        raise RuntimeError("API call failed (unknown error)")


# ============================================================================
# RESPONSE PARSER
# ============================================================================

class ResponseParser:
    """Parse and validate Ollama API responses."""

    @staticmethod
    def extract_json(response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from response text.

        Handles cases where JSON is wrapped in markdown code blocks
        or embedded in other text.

        Args:
            response_text: Raw response text from API

        Returns:
            Parsed JSON as dictionary

        Raises:
            ValueError: If no valid JSON found
        """
        # Try to parse directly
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass

        # Try to extract from markdown code block
        match = re.search(r'```(?:json)?\s*(.*?)\s*```', response_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # Try to find JSON object
        match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        raise ValueError(f"No valid JSON found in response: {response_text[:200]}")

    @staticmethod
    def validate_disc_response(analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Validate DISC analysis response."""
        if 'disc' not in analysis:
            analysis['disc'] = {}

        disc = analysis['disc']

        # Ensure scores exist and are in valid range
        if 'scores' not in disc:
            disc['scores'] = {
                'dominance': 50,
                'influence': 50,
                'steadiness': 50,
                'conscientiousness': 50,
            }

        for key in ['dominance', 'influence', 'steadiness', 'conscientiousness']:
            score = disc['scores'].get(key, 50)
            # Clamp to 0-100
            disc['scores'][key] = max(0, min(100, int(score)))

        # Set confidence
        if 'confidence' not in disc:
            disc['confidence'] = 0.65
        else:
            disc['confidence'] = max(0.0, min(1.0, float(disc['confidence'])))

        return analysis

    @staticmethod
    def validate_mbti_response(analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Validate MBTI analysis response."""
        if 'mbti' not in analysis:
            analysis['mbti'] = {}

        mbti = analysis['mbti']
        valid_types = [
            'INTJ', 'INTP', 'ENTJ', 'ENTP',
            'INFJ', 'INFP', 'ENFJ', 'ENFP',
            'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ',
            'ISTP', 'ISFP', 'ESTP', 'ESFP',
        ]

        # Validate MBTI type
        if 'type' not in mbti or mbti['type'] not in valid_types:
            mbti['type'] = 'ENTP'  # Default to ENTP if invalid

        # Set confidence
        if 'confidence' not in mbti:
            mbti['confidence'] = 0.65
        else:
            mbti['confidence'] = max(0.0, min(1.0, float(mbti['confidence'])))

        return analysis

    @staticmethod
    def validate_enneagram_response(analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Validate Enneagram analysis response."""
        if 'enneagram' not in analysis:
            analysis['enneagram'] = {}

        ennea = analysis['enneagram']
        valid_types = list(range(1, 10))

        # Validate primary type
        if 'primaryType' not in ennea or ennea['primaryType'] not in valid_types:
            ennea['primaryType'] = 5  # Default to Type 5 (Investigator)
        else:
            ennea['primaryType'] = int(ennea['primaryType'])

        # Validate wing
        if 'wing' not in ennea or ennea['wing'] not in ['a', 'b']:
            ennea['wing'] = 'a'

        # Set confidence
        if 'confidence' not in ennea:
            ennea['confidence'] = 0.60
        else:
            ennea['confidence'] = max(0.0, min(1.0, float(ennea['confidence'])))

        return analysis


# ============================================================================
# EVIDENCE EXTRACTOR
# ============================================================================

class EvidenceExtractor:
    """Extract evidence quotes from transcription."""

    @staticmethod
    def find_quotes(transcript: str, keywords: List[str], max_quotes: int = 2) -> List[str]:
        """
        Find quotes from transcript matching keywords.

        Args:
            transcript: Full transcript text
            keywords: Keywords to search for
            max_quotes: Maximum number of quotes to extract

        Returns:
            List of relevant quotes
        """
        quotes = []
        sentences = re.split(r'[.!?]+', transcript)

        for keyword in keywords:
            if len(quotes) >= max_quotes:
                break

            keyword_lower = keyword.lower()
            for sentence in sentences:
                if len(quotes) >= max_quotes:
                    break

                if keyword_lower in sentence.lower():
                    quote = sentence.strip()
                    if quote and len(quote) > 10:  # Minimum length
                        quotes.append(quote)

        return quotes[:max_quotes]

    @staticmethod
    def add_evidence_to_analysis(
        analysis: Dict[str, Any],
        transcript: str,
    ) -> Dict[str, Any]:
        """
        Add evidence quotes to analysis results.

        Args:
            analysis: Analysis result dictionary
            transcript: Original transcript text

        Returns:
            Analysis with added evidence
        """
        # Add metadata
        analysis['metadata'] = {
            'transcript_length': len(transcript.split()),
            'transcript_preview': transcript[:200] + '...' if len(transcript) > 200 else transcript,
        }

        # Add evidence quotes if present
        if 'indicators' in analysis.get('disc', {}):
            for indicator in analysis['disc']['indicators']:
                if 'evidence' not in indicator and 'keyword' in indicator:
                    quotes = EvidenceExtractor.find_quotes(
                        transcript,
                        [indicator['keyword']],
                        max_quotes=1
                    )
                    if quotes:
                        indicator['evidence'] = quotes[0]

        return analysis


# ============================================================================
# BEHAVIORAL ANALYZER
# ============================================================================

class BehavioralAnalyzer:
    """Main analyzer combining all components."""

    def __init__(
        self,
        config: Optional[ConfigLoader] = None,
        prompt_loader: Optional[PromptLoader] = None,
        ollama_client: Optional[OllamaClient] = None,
    ):
        """
        Initialize behavioral analyzer.

        Args:
            config: Configuration loader instance
            prompt_loader: Prompt loader instance
            ollama_client: Ollama API client instance
        """
        self.config = config or ConfigLoader()
        self.prompt_loader = prompt_loader or PromptLoader()
        self.ollama_client = ollama_client or OllamaClient(
            base_url=self.config.get('deployment.api.base_url', OLLAMA_BASE_URL),
            endpoint=self.config.get('deployment.api.model_endpoint', OLLAMA_ENDPOINT),
            timeout=self.config.get('deployment.api.timeout', API_TIMEOUT),
        )

        self.system_prompt = None
        self._load_system_prompt()

    def _load_system_prompt(self) -> None:
        """Load system prompt from file."""
        try:
            self.system_prompt = self.prompt_loader.load_system_prompt()
            logger.info("System prompt loaded")
        except FileNotFoundError:
            logger.warning("System prompt file not found")
            self.system_prompt = self._get_default_system_prompt()

    @staticmethod
    def _get_default_system_prompt() -> str:
        """Get default system prompt if file not found."""
        return """You are an expert behavioral analyst specializing in personality assessment.
Analyze the provided transcription and return a JSON object with DISC, MBTI, and Enneagram analysis.
Be thorough but concise. Always respond with valid JSON."""

    def analyze(
        self,
        transcript: str,
        frameworks: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Analyze transcript for behavioral patterns.

        Args:
            transcript: Audio transcription text
            frameworks: List of frameworks to analyze (default: all enabled)

        Returns:
            Dictionary with analysis results
        """
        if not transcript or len(transcript.strip()) < 10:
            logger.warning("Transcript too short for analysis")
            return self._get_minimal_analysis(transcript)

        if frameworks is None:
            frameworks = self._get_enabled_frameworks()

        logger.info(f"Starting analysis with frameworks: {frameworks}")

        try:
            return self._run_full_analysis(transcript, frameworks)
        except Exception as e:
            logger.error(f"Analysis failed: {e}", exc_info=True)
            return self._get_error_analysis(str(e))

    def _get_enabled_frameworks(self) -> List[str]:
        """Get list of enabled frameworks from config."""
        frameworks = []
        for fw in ['disc', 'mbti', 'enneagram']:
            if self.config.get(f'frameworks.{fw}.enabled', True):
                frameworks.append(fw.upper())
        return frameworks or ['DISC', 'MBTI', 'ENNEAGRAM']

    def _run_full_analysis(
        self,
        transcript: str,
        frameworks: List[str],
    ) -> Dict[str, Any]:
        """Run analysis for each framework."""
        results = {
            'timestamp': datetime.now().isoformat(),
            'transcript_length': len(transcript.split()),
            'language': self._detect_language(transcript),
        }

        # Run analysis for each framework
        for framework in frameworks:
            logger.info(f"Analyzing with {framework} framework...")
            try:
                framework_result = self._analyze_framework(transcript, framework)
                results[framework.lower()] = framework_result
            except Exception as e:
                logger.error(f"Failed to analyze {framework}: {e}")
                results[framework.lower()] = {
                    'error': str(e),
                    'confidence': 0.0,
                }

        # Add metadata
        results['metadata'] = {
            'frameworks_analyzed': frameworks,
            'analysis_version': '1.0',
            'model': self.config.get('model.model_id', 'mistral:latest'),
        }

        return results

    def _analyze_framework(self, transcript: str, framework: str) -> Dict[str, Any]:
        """
        Analyze transcript using specific framework.

        Args:
            transcript: Transcription text
            framework: Framework name (DISC, MBTI, ENNEAGRAM)

        Returns:
            Framework-specific analysis
        """
        framework_upper = framework.upper()

        # Load framework prompt
        try:
            framework_prompt = self.prompt_loader.load_framework_prompt(framework)
        except FileNotFoundError:
            logger.warning(f"Framework prompt not found for {framework}")
            framework_prompt = f"Analyze the following transcription for {framework} characteristics."

        # Build user prompt
        user_prompt = f"""{framework_prompt}

---

TRANSCRIPTION TO ANALYZE:
{transcript}

---

Provide analysis in JSON format."""

        # Call Ollama API
        model = self.config.get('model.model_id', 'mistral:latest')
        temperature = self.config.get('model.parameters.temperature', 0.3)
        max_tokens = self.config.get('model.max_tokens', 2048)

        api_response = self.ollama_client.generate(
            model=model,
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        # Extract and parse JSON from response
        response_text = api_response.get('response', '{}')

        try:
            analysis = ResponseParser.extract_json(response_text)
        except ValueError as e:
            logger.warning(f"Failed to parse JSON response: {e}")
            analysis = self._get_default_framework_analysis(framework)

        # Validate response
        if framework_upper == 'DISC':
            analysis = ResponseParser.validate_disc_response(analysis)
        elif framework_upper == 'MBTI':
            analysis = ResponseParser.validate_mbti_response(analysis)
        elif framework_upper == 'ENNEAGRAM':
            analysis = ResponseParser.validate_enneagram_response(analysis)

        # Add evidence
        analysis = EvidenceExtractor.add_evidence_to_analysis(analysis, transcript)

        return analysis

    @staticmethod
    def _detect_language(transcript: str) -> str:
        """
        Simple language detection.

        Args:
            transcript: Transcription text

        Returns:
            Language code ('en' or 'pt')
        """
        # Simple heuristic: check for Portuguese-specific words
        portuguese_words = [
            'não', 'que', 'é', 'de', 'para', 'com', 'mais', 'como',
            'mas', 'por', 'isso', 'bem', 'seu', 'foi', 'está', 'também',
        ]

        text_lower = transcript.lower()
        portuguese_count = sum(
            1 for word in portuguese_words if word in text_lower
        )

        # If more than 30% Portuguese words, assume Portuguese
        return 'pt' if portuguese_count > len(portuguese_words) * 0.3 else 'en'

    @staticmethod
    def _get_minimal_analysis(transcript: str) -> Dict[str, Any]:
        """Get minimal analysis for short transcriptions."""
        return {
            'timestamp': datetime.now().isoformat(),
            'error': 'Transcript too short for analysis',
            'transcript_length': len(transcript.split()),
            'metadata': {
                'frameworks_analyzed': [],
                'analysis_version': '1.0',
            }
        }

    @staticmethod
    def _get_error_analysis(error_message: str) -> Dict[str, Any]:
        """Get error analysis result."""
        return {
            'timestamp': datetime.now().isoformat(),
            'error': f'Analysis failed: {error_message}',
            'metadata': {
                'frameworks_analyzed': [],
                'analysis_version': '1.0',
            }
        }

    @staticmethod
    def _get_default_framework_analysis(framework: str) -> Dict[str, Any]:
        """Get default analysis if parsing failed."""
        if framework.upper() == 'DISC':
            return {
                'disc': {
                    'scores': {
                        'dominance': 50,
                        'influence': 50,
                        'steadiness': 50,
                        'conscientiousness': 50,
                    },
                    'confidence': 0.3,
                }
            }
        elif framework.upper() == 'MBTI':
            return {
                'mbti': {
                    'type': 'ENTP',
                    'confidence': 0.3,
                }
            }
        elif framework.upper() == 'ENNEAGRAM':
            return {
                'enneagram': {
                    'primaryType': 5,
                    'wing': 'a',
                    'confidence': 0.3,
                }
            }

        return {framework.lower(): {'confidence': 0.0}}


# ============================================================================
# MAIN INTERFACE
# ============================================================================

def analyze_transcript(
    transcript: str,
    frameworks: Optional[List[str]] = None,
    output_file: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Analyze a transcript using Mistral 7B.

    Args:
        transcript: Audio transcription text
        frameworks: List of frameworks ('DISC', 'MBTI', 'ENNEAGRAM')
        output_file: Optional file to save results

    Returns:
        Analysis results dictionary
    """
    analyzer = BehavioralAnalyzer()
    results = analyzer.analyze(transcript, frameworks)

    # Save to file if specified
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        logger.info(f"Results saved to {output_file}")

    return results


def analyze_file(
    filepath: str,
    frameworks: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Analyze transcript from JSON file.

    Args:
        filepath: Path to JSON file with transcript
        frameworks: List of frameworks to analyze

    Returns:
        Analysis results dictionary
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Extract transcript text
    transcript = data.get('transcript', {}).get('text') or data.get('text', '')

    if not transcript:
        raise ValueError("No transcript text found in file")

    analyzer = BehavioralAnalyzer()
    results = analyzer.analyze(transcript, frameworks)

    # Save results
    output_file = filepath.replace('.json', '-mistral-analysis.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    logger.info(f"Analysis saved to {output_file}")
    return results


# ============================================================================
# CLI
# ============================================================================

def main():
    """Command-line interface."""
    if len(sys.argv) < 2:
        print("""
Usage: python3 analyzer-mistral.py <transcript-file.json> [frameworks]

Arguments:
  transcript-file: Path to JSON file with transcript
  frameworks:      Space-separated frameworks (DISC, MBTI, ENNEAGRAM)
                   Default: all enabled frameworks

Example:
  python3 analyzer-mistral.py transcription.json DISC MBTI
  python3 analyzer-mistral.py transcription.json
        """)
        sys.exit(1)

    filepath = sys.argv[1]
    frameworks = sys.argv[2:] if len(sys.argv) > 2 else None

    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    print(f"\nAnalyzing: {filepath}")
    if frameworks:
        print(f"Frameworks: {', '.join(frameworks)}")
    print()

    try:
        results = analyze_file(filepath, frameworks)
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE")
        print("="*60)
        print(json.dumps(results, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
        logger.error(f"Analysis failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
