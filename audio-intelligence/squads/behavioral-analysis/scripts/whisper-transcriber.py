#!/usr/bin/env python3
"""
Whisper Transcriber: Speech-to-Text
Converts audio segments to text using OpenAI Whisper (local).
Supports multiple languages and outputs JSON + Markdown.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
import time

try:
    import whisper
except ImportError:
    print("Error: Whisper not installed.")
    print("Run: pip install openai-whisper")
    sys.exit(1)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
WHISPER_MODEL = "base"  # tiny, base, small, medium, large
DEVICE = "cpu"  # cpu or cuda
LANGUAGE = None  # None = auto-detect


class WhisperTranscriber:
    def __init__(self, model_name=WHISPER_MODEL, device=DEVICE, language=LANGUAGE):
        """Initialize Whisper model."""
        self.model_name = model_name
        self.device = device
        self.language = language
        self.model = None
        self.transcriptions = []

    def load_model(self):
        """Load Whisper model."""
        logger.info(f"Loading Whisper model: {self.model_name}")
        try:
            self.model = whisper.load_model(self.model_name, device=self.device)
            logger.info(f"Model loaded on {self.device}")
            return True
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False

    def transcribe_file(self, audio_file):
        """Transcribe single audio file."""
        logger.info(f"Transcribing: {audio_file}")

        if not self.model:
            logger.error("Model not loaded!")
            return None

        try:
            start_time = time.time()

            # Transcribe
            result = self.model.transcribe(
                str(audio_file),
                language=self.language,
                verbose=False
            )

            elapsed = time.time() - start_time

            # Extract info
            language = result.get('language', 'unknown')
            text = result.get('text', '')
            segments = result.get('segments', [])

            logger.info(f"  Duration: {len(segments) * 2}s")
            logger.info(f"  Language: {language}")
            logger.info(f"  Words: {len(text.split())}")
            logger.info(f"  Time: {elapsed:.1f}s")

            return {
                'file': str(audio_file),
                'duration_seconds': len(segments) * 2,
                'language': language,
                'text': text,
                'segments': segments,
                'word_count': len(text.split()),
                'transcription_time_seconds': round(elapsed, 2)
            }

        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return None

    def transcribe_batch(self, audio_files):
        """Transcribe multiple audio files."""
        logger.info(f"Transcribing {len(audio_files)} files...")

        results = []
        for i, audio_file in enumerate(audio_files, 1):
            logger.info(f"[{i}/{len(audio_files)}]", )
            result = self.transcribe_file(audio_file)
            if result:
                results.append(result)
                self.transcriptions.append(result)

        return results

    def save_json(self, output_dir, result):
        """Save transcription as JSON."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Filename from input
        base_name = Path(result['file']).stem
        json_file = output_dir / f"{base_name}.json"

        # Add metadata
        output_data = {
            'metadata': {
                'source_file': result['file'],
                'transcribed_at': datetime.now().isoformat(),
                'whisper_model': self.model_name,
                'language': result['language'],
                'duration_seconds': result['duration_seconds'],
                'word_count': result['word_count']
            },
            'transcript': {
                'text': result['text'],
                'segments': result['segments']
            }
        }

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved JSON: {json_file}")
        return json_file

    def save_markdown(self, output_dir, result):
        """Save transcription as Markdown."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        base_name = Path(result['file']).stem
        md_file = output_dir / f"{base_name}.md"

        # Build markdown
        md_content = f"""# Transcription: {base_name}

**Source File:** {result['file']}
**Language:** {result['language']}
**Duration:** {result['duration_seconds']}s
**Words:** {result['word_count']}
**Transcribed:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Model:** Whisper {self.model_name}

## Full Transcript

{result['text']}

## Segments

| Time | Text |
|------|------|
"""

        # Add segments with timestamps
        for seg in result['segments']:
            start = seg.get('start', 0)
            end = seg.get('end', 0)
            text = seg.get('text', '').strip()
            if text:
                md_content += f"| {start:.1f}s - {end:.1f}s | {text} |\n"

        # Write file
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)

        logger.info(f"Saved Markdown: {md_file}")
        return md_file

    def process_directory(self, audio_dir, output_dir):
        """Process all audio files in directory."""
        logger.info(f"Processing directory: {audio_dir}")

        audio_dir = Path(audio_dir)
        audio_files = list(audio_dir.glob("*.wav")) + list(audio_dir.glob("*.mp3")) + list(audio_dir.glob("*.m4a"))

        if not audio_files:
            logger.warning(f"No audio files found in {audio_dir}")
            return []

        logger.info(f"Found {len(audio_files)} audio files")

        results = self.transcribe_batch(audio_files)

        # Save results
        output_dir = Path(output_dir)
        for result in results:
            self.save_json(output_dir, result)
            self.save_markdown(output_dir, result)

        return results


def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python whisper-transcriber.py <audio_file_or_dir> [output_dir] [model]")
        print("Example: python whisper-transcriber.py audio.wav ./transcripts/ base")
        print("Models: tiny, base, small, medium, large")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./transcripts"
    model = sys.argv[3] if len(sys.argv) > 3 else WHISPER_MODEL

    if not input_path.exists():
        print(f"Error: File or directory not found: {input_path}")
        sys.exit(1)

    # Initialize transcriber
    transcriber = WhisperTranscriber(model_name=model, device=DEVICE)

    if not transcriber.load_model():
        sys.exit(1)

    # Process
    logger.info("=" * 60)
    logger.info("Whisper Transcriber")
    logger.info("=" * 60)

    if input_path.is_file():
        result = transcriber.transcribe_file(input_path)
        if result:
            transcriber.save_json(output_dir, result)
            transcriber.save_markdown(output_dir, result)
            print(f"\n✅ Transcription complete!")
    else:
        results = transcriber.process_directory(input_path, output_dir)
        print(f"\n✅ Processed {len(results)} files!")


if __name__ == "__main__":
    main()
