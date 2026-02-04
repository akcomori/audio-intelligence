"""
Text chunking module for intelligent text segmentation.

This module provides:
- Sentence-aware chunking (doesn't break sentences)
- Metadata preservation and tracking
- Support for multiple input formats (raw text, JSON, YAML)
- Configurable chunk size and overlap
- Unique chunk ID generation
"""

import logging
import re
import uuid
from typing import List, Dict, Optional, Any
from datetime import datetime
import json
import yaml

logger = logging.getLogger(__name__)


class TextChunker:
    """
    Intelligent text chunking for RAG applications.

    Features:
    - Sentence-aware chunking to preserve sentence integrity
    - Metadata preservation and enrichment
    - Overlapping chunks for context continuity
    - Support for different input types
    - Unique chunk identification
    """

    def __init__(
        self,
        chunk_size: int = 300,
        overlap: int = 100,
        sentence_aware: bool = True,
    ):
        """
        Initialize the TextChunker.

        Args:
            chunk_size: Target characters per chunk
            overlap: Characters to overlap between chunks
            sentence_aware: If True, don't break sentences
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap >= chunk_size:
            raise ValueError("overlap must be less than chunk_size")

        self.chunk_size = chunk_size
        self.overlap = overlap
        self.sentence_aware = sentence_aware

        # Sentence-ending patterns for multiple languages
        self.sentence_endings = r'(?<=[.!?])\s+(?=[A-Z])|(?<=[。！？])\s+'

        logger.info(
            f"TextChunker initialized: "
            f"chunk_size={chunk_size}, overlap={overlap}, "
            f"sentence_aware={sentence_aware}"
        )

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Handle multiple sentence endings
        sentences = re.split(self.sentence_endings, text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences

    def _create_chunk_id(self, person_id: Optional[str] = None) -> str:
        """Generate a unique chunk ID."""
        chunk_uuid = str(uuid.uuid4())[:12]
        if person_id:
            return f"{person_id}_{chunk_uuid}"
        return f"chunk_{chunk_uuid}"

    def chunk_text(
        self,
        text: str,
        source: str = "transcription",
        person_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> List[Dict]:
        """
        Chunk raw text into overlapping segments.

        Args:
            text: Text to chunk
            source: Source type (transcription, analysis, profile)
            person_id: Optional person identifier
            metadata: Additional metadata to attach to chunks

        Returns:
            List of chunk dictionaries with text and metadata

        Raises:
            ValueError: If text is empty
        """
        if not text or not isinstance(text, str):
            raise ValueError("Input text must be a non-empty string")

        text = text.strip()
        if not text:
            raise ValueError("Text is empty after stripping")

        chunks = []
        current_time = datetime.now().isoformat()

        if self.sentence_aware:
            sentences = self._split_into_sentences(text)
            if not sentences:
                sentences = [text]

            chunk_text = ""
            chunk_index = 0

            for sentence in sentences:
                if len(chunk_text) + len(sentence) <= self.chunk_size:
                    chunk_text += sentence + " "
                else:
                    if chunk_text:
                        chunk = self._create_chunk_dict(
                            chunk_text.strip(),
                            source,
                            person_id,
                            chunk_index,
                            metadata,
                            current_time,
                        )
                        chunks.append(chunk)
                        chunk_index += 1

                        # Create overlap
                        if self.overlap > 0:
                            words = chunk_text.split()
                            overlap_words = words[max(0, len(words) - 3) :]
                            chunk_text = " ".join(overlap_words) + " "
                        else:
                            chunk_text = ""

                    # Add sentence if it's very long
                    if len(sentence) > self.chunk_size:
                        chunk = self._create_chunk_dict(
                            sentence,
                            source,
                            person_id,
                            chunk_index,
                            metadata,
                            current_time,
                        )
                        chunks.append(chunk)
                        chunk_index += 1
                    else:
                        chunk_text = sentence + " "

            # Add remaining text
            if chunk_text.strip():
                chunk = self._create_chunk_dict(
                    chunk_text.strip(),
                    source,
                    person_id,
                    chunk_index,
                    metadata,
                    current_time,
                )
                chunks.append(chunk)

        else:
            # Simple character-based chunking with overlap
            for i in range(0, len(text), self.chunk_size - self.overlap):
                chunk_text = text[i : i + self.chunk_size]

                if chunk_text.strip():
                    chunk = self._create_chunk_dict(
                        chunk_text,
                        source,
                        person_id,
                        i // self.chunk_size,
                        metadata,
                        current_time,
                    )
                    chunks.append(chunk)

        logger.info(f"Chunked text into {len(chunks)} segments")
        return chunks

    def _create_chunk_dict(
        self,
        text: str,
        source: str,
        person_id: Optional[str],
        index: int,
        metadata: Optional[Dict],
        timestamp: str,
    ) -> Dict:
        """Create a chunk dictionary with metadata."""
        chunk_id = self._create_chunk_id(person_id)

        base_metadata = {
            "source": source,
            "timestamp": timestamp,
            "index": index,
            "text_length": len(text),
        }

        if metadata:
            base_metadata.update(metadata)

        return {
            "text": text,
            "chunk_id": chunk_id,
            "person_id": person_id or "unknown",
            "source": source,
            "timestamp": timestamp,
            "metadata": base_metadata,
        }

    def chunk_analysis(
        self,
        analysis_data: Dict,
        person_id: Optional[str] = None,
    ) -> List[Dict]:
        """
        Chunk structured analysis data.

        Args:
            analysis_data: Dictionary with analysis results
            person_id: Person identifier

        Returns:
            List of chunks from analysis data

        Raises:
            ValueError: If analysis_data is invalid
        """
        if not isinstance(analysis_data, dict):
            raise ValueError("analysis_data must be a dictionary")

        chunks = []

        # Process main analysis text
        if "analysis" in analysis_data:
            analysis_text = analysis_data["analysis"]
            if isinstance(analysis_text, str):
                metadata = {
                    "type": "behavioral_analysis",
                    "model": analysis_data.get("model", "unknown"),
                }
                chunks.extend(
                    self.chunk_text(
                        analysis_text,
                        source="analysis",
                        person_id=person_id,
                        metadata=metadata,
                    )
                )

        # Process insights
        if "insights" in analysis_data:
            insights = analysis_data["insights"]
            if isinstance(insights, list):
                for insight in insights:
                    if isinstance(insight, str):
                        chunks.extend(
                            self.chunk_text(
                                insight,
                                source="insight",
                                person_id=person_id,
                                metadata={"type": "behavioral_insight"},
                            )
                        )

        # Process patterns
        if "patterns" in analysis_data:
            patterns = analysis_data["patterns"]
            if isinstance(patterns, dict):
                pattern_text = json.dumps(patterns, indent=2)
                chunks.extend(
                    self.chunk_text(
                        pattern_text,
                        source="pattern",
                        person_id=person_id,
                        metadata={"type": "behavioral_pattern"},
                    )
                )

        # Process recommendations
        if "recommendations" in analysis_data:
            recommendations = analysis_data["recommendations"]
            if isinstance(recommendations, list):
                for rec in recommendations:
                    if isinstance(rec, str):
                        chunks.extend(
                            self.chunk_text(
                                rec,
                                source="recommendation",
                                person_id=person_id,
                                metadata={"type": "recommendation"},
                            )
                        )

        logger.info(f"Chunked analysis data into {len(chunks)} chunks")
        return chunks

    def chunk_profile(
        self,
        profile_data: Dict,
        person_id: Optional[str] = None,
    ) -> List[Dict]:
        """
        Chunk person profile data.

        Args:
            profile_data: Dictionary with profile information
            person_id: Person identifier

        Returns:
            List of chunks from profile data

        Raises:
            ValueError: If profile_data is invalid
        """
        if not isinstance(profile_data, dict):
            raise ValueError("profile_data must be a dictionary")

        chunks = []

        # Process various profile sections
        sections = [
            ("overview", "profile_overview"),
            ("background", "profile_background"),
            ("behaviors", "profile_behaviors"),
            ("communication_style", "profile_communication"),
            ("preferences", "profile_preferences"),
            ("challenges", "profile_challenges"),
            ("strengths", "profile_strengths"),
        ]

        for key, section_type in sections:
            if key in profile_data:
                value = profile_data[key]

                if isinstance(value, str):
                    text = value
                elif isinstance(value, (dict, list)):
                    text = json.dumps(value, indent=2)
                else:
                    text = str(value)

                if text.strip():
                    metadata = {"type": section_type, "profile_section": key}
                    chunks.extend(
                        self.chunk_text(
                            text,
                            source="profile",
                            person_id=person_id,
                            metadata=metadata,
                        )
                    )

        logger.info(f"Chunked profile into {len(chunks)} chunks")
        return chunks

    def merge_chunks(
        self,
        chunks: List[Dict],
        max_chunk_size: Optional[int] = None,
    ) -> List[Dict]:
        """
        Merge small chunks together.

        Args:
            chunks: List of chunks to merge
            max_chunk_size: Maximum size before stopping merge

        Returns:
            List of merged chunks
        """
        if not chunks:
            return []

        max_chunk_size = max_chunk_size or self.chunk_size * 2
        merged = []
        current_chunk = None

        for chunk in chunks:
            if current_chunk is None:
                current_chunk = chunk.copy()
            else:
                combined_size = (
                    len(current_chunk["text"]) + len(chunk["text"]) + 1
                )
                if combined_size <= max_chunk_size:
                    # Merge chunks
                    current_chunk["text"] += " " + chunk["text"]
                    current_chunk["metadata"]["merged_from"] = [
                        current_chunk.get("chunk_id", "unknown"),
                        chunk.get("chunk_id", "unknown"),
                    ]
                else:
                    # Start new chunk
                    merged.append(current_chunk)
                    current_chunk = chunk.copy()

        if current_chunk is not None:
            merged.append(current_chunk)

        logger.info(f"Merged {len(chunks)} chunks into {len(merged)} chunks")
        return merged
