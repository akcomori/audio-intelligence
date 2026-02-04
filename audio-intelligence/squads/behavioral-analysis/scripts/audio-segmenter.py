#!/usr/bin/env python3
"""
Audio Segmenter: Voice Activity Detection + Segmentation
Breaks long audio files into manageable sessions using VAD.
Removes silence, detects speech, creates optimal segments for Whisper.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
import wave
import struct
import math

try:
    import webrtcvad
    from pydub import AudioSegment
    from pydub.utils import make_chunks
except ImportError:
    print("Error: Required packages not installed.")
    print("Run: pip install webrtcvad pydub")
    sys.exit(1)

# Configuration
MIN_SILENCE_DURATION = 2.0  # seconds - duration to break session
MAX_SEGMENT_DURATION = 30 * 60  # 30 minutes max per segment
FRAME_DURATION_MS = 20  # Frame size for VAD (10, 20, or 30)
VAD_MODE = 3  # 0=most permissive, 3=most restrictive

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AudioSegmenter:
    def __init__(self, audio_path, output_dir, config=None):
        """Initialize segmenter with audio file."""
        self.audio_path = Path(audio_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Config
        self.min_silence = config.get('min_silence_duration', MIN_SILENCE_DURATION) if config else MIN_SILENCE_DURATION
        self.max_segment = config.get('max_segment_duration', MAX_SEGMENT_DURATION) if config else MAX_SEGMENT_DURATION
        self.frame_duration_ms = config.get('frame_duration_ms', FRAME_DURATION_MS) if config else FRAME_DURATION_MS
        self.vad_mode = config.get('vad_mode', VAD_MODE) if config else VAD_MODE

        # VAD
        self.vad = webrtcvad.Vad(self.vad_mode)

        # Audio data
        self.audio = None
        self.segments = []
        self.metadata = {}

    def load_audio(self):
        """Load audio file with pydub."""
        logger.info(f"Loading audio: {self.audio_path}")
        try:
            # Support multiple formats
            self.audio = AudioSegment.from_file(str(self.audio_path))
            logger.info(f"Loaded {len(self.audio) / 1000:.1f} seconds of audio")
            logger.info(f"Sample rate: {self.audio.frame_rate}Hz, Channels: {self.audio.channels}")
            return True
        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            return False

    def segment_by_vad(self):
        """Segment audio using Voice Activity Detection."""
        logger.info("Segmenting audio with VAD...")

        if not self.audio:
            return False

        # Convert to mono 16kHz (required by WebRTC VAD)
        audio = self.audio.set_channels(1).set_frame_rate(16000)

        # Parameters
        sample_width = 2  # 16-bit
        frame_size = int(16000 * self.frame_duration_ms / 1000)  # samples per frame
        bytes_per_frame = frame_size * sample_width

        # Get raw audio data
        audio_data = audio.raw_data

        # Sliding window through audio
        silence_start = None
        segment_start = 0
        frame_index = 0

        for i in range(0, len(audio_data) - bytes_per_frame, bytes_per_frame):
            frame = audio_data[i:i + bytes_per_frame]

            # Check if frame contains speech
            try:
                is_speech = self.vad.is_speech(frame, 16000)
            except:
                is_speech = True  # Default to speech on error

            current_time = (i / (16000 * sample_width))  # in seconds

            if is_speech:
                if silence_start is not None:
                    # Speech resumed after silence
                    silence_duration = current_time - silence_start
                    if silence_duration >= self.min_silence:
                        # Create segment
                        self._create_segment(audio, segment_start, silence_start)
                        segment_start = silence_start
                    silence_start = None
            else:
                if silence_start is None:
                    silence_start = current_time

            frame_index += 1

        # Final segment
        if segment_start < len(audio) / 1000:
            self._create_segment(audio, segment_start, len(audio) / 1000)

        logger.info(f"Created {len(self.segments)} segments")
        return True

    def _create_segment(self, audio, start_sec, end_sec):
        """Create audio segment and save to file."""
        start_ms = int(start_sec * 1000)
        end_ms = int(end_sec * 1000)

        # Limit segment duration
        if (end_ms - start_ms) > self.max_segment * 1000:
            end_ms = start_ms + int(self.max_segment * 1000)

        segment_audio = audio[start_ms:end_ms]

        # Skip very short segments
        if len(segment_audio) < 5000:  # <5 seconds
            return

        # Generate filename
        base_name = self.audio_path.stem
        segment_num = len(self.segments) + 1
        output_file = self.output_dir / f"{base_name}-seg{segment_num:03d}.wav"

        # Export
        segment_audio.export(str(output_file), format="wav")

        # Record metadata
        duration = len(segment_audio) / 1000
        self.segments.append({
            "segment_number": segment_num,
            "file": output_file.name,
            "start_seconds": round(start_sec, 2),
            "end_seconds": round(end_sec, 2),
            "duration_seconds": round(duration, 2),
            "size_bytes": output_file.stat().st_size if output_file.exists() else 0
        })

        logger.info(f"  Segment {segment_num}: {duration:.1f}s -> {output_file.name}")

    def get_optimal_segments(self, max_per_segment=30*60):
        """Optimize segments to max duration."""
        logger.info(f"Optimizing segments (max {max_per_segment}s each)...")

        optimized = []
        for seg in self.segments:
            if seg['duration_seconds'] <= max_per_segment:
                optimized.append(seg)
            else:
                # Split long segment
                seg_path = self.output_dir / seg['file']
                if seg_path.exists():
                    audio = AudioSegment.from_wav(str(seg_path))
                    num_parts = math.ceil(seg['duration_seconds'] / max_per_segment)
                    chunk_size = len(audio) // num_parts

                    for i in range(num_parts):
                        start = i * chunk_size
                        end = (i + 1) * chunk_size if i < num_parts - 1 else len(audio)
                        chunk = audio[start:end]

                        chunk_file = self.output_dir / f"{seg['file'].replace('.wav', '')}-part{i+1}.wav"
                        chunk.export(str(chunk_file), format="wav")

                        optimized.append({
                            "segment_number": len(optimized) + 1,
                            "file": chunk_file.name,
                            "start_seconds": round(seg['start_seconds'] + start/1000, 2),
                            "end_seconds": round(seg['start_seconds'] + end/1000, 2),
                            "duration_seconds": round(len(chunk) / 1000, 2),
                            "size_bytes": chunk_file.stat().st_size
                        })

        return optimized

    def save_metadata(self):
        """Save segmentation metadata to JSON."""
        metadata = {
            "source_file": str(self.audio_path),
            "source_duration_seconds": len(self.audio) / 1000 if self.audio else 0,
            "segmentation_date": datetime.now().isoformat(),
            "config": {
                "min_silence_duration": self.min_silence,
                "max_segment_duration": self.max_segment,
                "vad_mode": self.vad_mode,
                "frame_duration_ms": self.frame_duration_ms
            },
            "segment_count": len(self.segments),
            "segments": self.segments
        }

        meta_file = self.output_dir / f"{self.audio_path.stem}-segments.json"
        with open(meta_file, 'w') as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Saved metadata: {meta_file}")
        return metadata

    def process(self):
        """Run full segmentation pipeline."""
        logger.info("=" * 60)
        logger.info("Audio Segmenter - VAD + Segmentation")
        logger.info("=" * 60)

        if not self.load_audio():
            return False

        if not self.segment_by_vad():
            return False

        # Optimize segments
        self.segments = self.get_optimal_segments(self.max_segment)

        # Save metadata
        self.metadata = self.save_metadata()

        logger.info("=" * 60)
        logger.info("Segmentation complete!")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info(f"Total segments: {len(self.segments)}")
        logger.info(f"Total duration: {sum(s['duration_seconds'] for s in self.segments):.1f}s")
        logger.info("=" * 60)

        return True


def main():
    """CLI interface."""
    if len(sys.argv) < 2:
        print("Usage: python audio-segmenter.py <audio_file> [output_dir]")
        print("Example: python audio-segmenter.py audio.m4a ./segments/")
        sys.exit(1)

    audio_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./segments"

    if not os.path.exists(audio_file):
        print(f"Error: Audio file not found: {audio_file}")
        sys.exit(1)

    # Optional config from file
    config = None
    config_file = Path(audio_file).parent / "segmenter-config.json"
    if config_file.exists():
        with open(config_file) as f:
            config = json.load(f).get('vad', {})

    # Run segmenter
    segmenter = AudioSegmenter(audio_file, output_dir, config)
    success = segmenter.process()

    # Print results
    if success:
        print("\n✅ Segmentation successful!")
        print(f"Output: {output_dir}")
        for seg in segmenter.segments[:5]:  # Show first 5
            print(f"  - {seg['file']}: {seg['duration_seconds']:.1f}s")
        if len(segmenter.segments) > 5:
            print(f"  ... and {len(segmenter.segments) - 5} more")
    else:
        print("\n❌ Segmentation failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
