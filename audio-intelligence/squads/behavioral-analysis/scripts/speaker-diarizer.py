#!/usr/bin/env python3
"""
Speaker Diarizer: Speaker Identification
Identifies different speakers in audio and separates by speaker.
Uses pyannote-audio for speaker diarization.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime

try:
    from pyannote.audio import Pipeline
except ImportError:
    print("Error: pyannote-audio not installed.")
    print("Run: pip install pyannote-audio")
    sys.exit(1)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
PYANNOTE_MODEL = "pyannote/speaker-diarization-3.0"
PYANNOTE_TOKEN = os.getenv("HUGGINGFACE_TOKEN", None)  # Set if private model


class SpeakerDiarizer:
    def __init__(self, model_name=PYANNOTE_MODEL, token=PYANNOTE_TOKEN):
        """Initialize diarizer."""
        self.model_name = model_name
        self.token = token
        self.pipeline = None

    def load_pipeline(self):
        """Load speaker diarization pipeline."""
        logger.info(f"Loading diarization pipeline...")
        try:
            self.pipeline = Pipeline.from_pretrained(
                self.model_name,
                use_auth_token=self.token
            )
            logger.info("Pipeline loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to load pipeline: {e}")
            logger.info("Note: Requires HuggingFace token for private models")
            return False

    def diarize(self, audio_file):
        """Diarize audio file."""
        logger.info(f"Diarizing: {audio_file}")

        if not self.pipeline:
            logger.error("Pipeline not loaded!")
            return None

        try:
            # Run diarization
            diarization = self.pipeline(str(audio_file))

            # Extract speaker information
            speakers = {}
            speaker_segments = []

            for turn, _, speaker in diarization.itertracks(yield_label=True):
                start = turn.start
                end = turn.end
                duration = end - start

                # Track speaker
                if speaker not in speakers:
                    speakers[speaker] = {
                        'speaker_id': speaker,
                        'count': 0,
                        'total_duration': 0,
                        'segments': []
                    }

                speakers[speaker]['count'] += 1
                speakers[speaker]['total_duration'] += duration
                speakers[speaker]['segments'].append({
                    'start': round(start, 2),
                    'end': round(end, 2),
                    'duration': round(duration, 2)
                })

                # Add segment info
                speaker_segments.append({
                    'speaker': speaker,
                    'start_seconds': round(start, 2),
                    'end_seconds': round(end, 2),
                    'duration_seconds': round(duration, 2)
                })

            logger.info(f"Found {len(speakers)} speakers")
            for speaker, info in speakers.items():
                logger.info(f"  {speaker}: {info['count']} segments, {info['total_duration']:.1f}s total")

            return {
                'file': str(audio_file),
                'speakers': speakers,
                'speaker_count': len(speakers),
                'segments': speaker_segments,
                'total_duration': sum(s['duration_seconds'] for s in speaker_segments)
            }

        except Exception as e:
            logger.error(f"Diarization failed: {e}")
            return None

    def save_json(self, output_dir, result):
        """Save diarization results as JSON."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        base_name = Path(result['file']).stem
        json_file = output_dir / f"{base_name}-diarized.json"

        output_data = {
            'metadata': {
                'source_file': result['file'],
                'diarized_at': datetime.now().isoformat(),
                'model': self.model_name,
                'speaker_count': result['speaker_count'],
                'total_duration': result['total_duration']
            },
            'speakers': result['speakers'],
            'segments': result['segments']
        }

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved: {json_file}")
        return json_file

    def save_rttm(self, output_dir, result):
        """Save in RTTM format (standard for diarization)."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        base_name = Path(result['file']).stem
        rttm_file = output_dir / f"{base_name}.rttm"

        lines = []
        for seg in result['segments']:
            speaker = seg['speaker']
            start = seg['start_seconds']
            duration = seg['duration_seconds']

            # RTTM format: SPEAKER <file> <channel> <start> <duration> <NA> <NA> <speaker> <NA> <NA>
            line = f"SPEAKER {base_name} 1 {start:.2f} {duration:.2f} <NA> <NA> {speaker} <NA> <NA>\n"
            lines.append(line)

        with open(rttm_file, 'w') as f:
            f.writelines(lines)

        logger.info(f"Saved RTTM: {rttm_file}")
        return rttm_file

    def process_directory(self, audio_dir, output_dir):
        """Process all audio files in directory."""
        logger.info(f"Processing directory: {audio_dir}")

        audio_dir = Path(audio_dir)
        audio_files = list(audio_dir.glob("*.wav")) + list(audio_dir.glob("*.mp3")) + list(audio_dir.glob("*.m4a"))

        if not audio_files:
            logger.warning(f"No audio files found in {audio_dir}")
            return []

        logger.info(f"Found {len(audio_files)} audio files")

        results = []
        for i, audio_file in enumerate(audio_files, 1):
            logger.info(f"\n[{i}/{len(audio_files)}] Processing...")
            result = self.diarize(audio_file)
            if result:
                results.append(result)
                self.save_json(output_dir, result)
                self.save_rttm(output_dir, result)

        return results


def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python speaker-diarizer.py <audio_file_or_dir> [output_dir]")
        print("Example: python speaker-diarizer.py audio.wav ./diarization/")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./diarization"

    if not input_path.exists():
        print(f"Error: File or directory not found: {input_path}")
        sys.exit(1)

    # Check for token
    if not PYANNOTE_TOKEN:
        print("⚠️  Note: For better results, set HUGGINGFACE_TOKEN environment variable")
        print("   Get token from: https://huggingface.co/settings/tokens")

    # Initialize diarizer
    diarizer = SpeakerDiarizer()

    if not diarizer.load_pipeline():
        sys.exit(1)

    # Process
    logger.info("=" * 60)
    logger.info("Speaker Diarizer - pyannote-audio")
    logger.info("=" * 60)

    if input_path.is_file():
        result = diarizer.diarize(input_path)
        if result:
            diarizer.save_json(output_dir, result)
            diarizer.save_rttm(output_dir, result)
            print(f"\n✅ Diarization complete!")
            print(f"Found {result['speaker_count']} speakers")
    else:
        results = diarizer.process_directory(input_path, output_dir)
        print(f"\n✅ Processed {len(results)} files!")


if __name__ == "__main__":
    main()
