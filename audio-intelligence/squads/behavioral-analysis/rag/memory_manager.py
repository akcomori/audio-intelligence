"""
Person memory management module.

This module provides:
- Session-based memory storage
- Historical trend analysis
- Profile aggregation
- Insight management
- Memory persistence and export
"""

import logging
import json
import os
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict
import yaml

logger = logging.getLogger(__name__)


class PersonMemory:
    """
    Manages person profiles and historical memory.

    Features:
    - Session-based storage
    - Trend analysis over time
    - Profile aggregation
    - Insight tracking
    - Export and persistence
    """

    def __init__(self, person_id: str):
        """
        Initialize PersonMemory.

        Args:
            person_id: Unique person identifier
        """
        if not person_id or not isinstance(person_id, str):
            raise ValueError("person_id must be a non-empty string")

        self.person_id = person_id
        self.sessions: List[Dict] = []
        self.insights: List[Dict] = []
        self.profile: Dict = self._initialize_profile()
        self.created_at = datetime.now().isoformat()

        logger.info(f"PersonMemory initialized for: {person_id}")

    def _initialize_profile(self) -> Dict:
        """Initialize empty profile structure."""
        return {
            "person_id": self.person_id,
            "overview": "",
            "background": "",
            "behaviors": {},
            "communication_style": "",
            "preferences": [],
            "challenges": [],
            "strengths": [],
            "last_updated": datetime.now().isoformat(),
        }

    def add_session(
        self,
        date: str,
        transcription: str,
        analysis: Dict,
    ) -> str:
        """
        Add a new session to memory.

        Args:
            date: Session date (ISO format or readable)
            transcription: Session transcription text
            analysis: Analysis results dictionary

        Returns:
            Session ID

        Raises:
            ValueError: If inputs are invalid
        """
        if not transcription or not isinstance(transcription, str):
            raise ValueError("Transcription must be non-empty string")

        if not isinstance(analysis, dict):
            raise ValueError("Analysis must be a dictionary")

        try:
            # Parse date
            if isinstance(date, str):
                try:
                    session_date = datetime.fromisoformat(date)
                except ValueError:
                    session_date = datetime.now()
            else:
                session_date = datetime.now()

            session_id = f"session_{len(self.sessions)}_{session_date.strftime('%Y%m%d_%H%M%S')}"

            session = {
                "session_id": session_id,
                "date": session_date.isoformat(),
                "transcription_length": len(transcription),
                "transcription_preview": transcription[:200],
                "analysis": analysis,
                "created_at": datetime.now().isoformat(),
            }

            self.sessions.append(session)

            # Update profile with session insights
            self._update_profile_from_analysis(analysis)

            logger.info(f"Added session {session_id} for {self.person_id}")
            return session_id

        except Exception as e:
            logger.error(f"Error adding session: {e}")
            raise

    def get_sessions(
        self,
        limit: int = 10,
        days: Optional[int] = None,
    ) -> List[Dict]:
        """
        Get recent sessions.

        Args:
            limit: Maximum number of sessions
            days: Filter to last N days (None = all)

        Returns:
            List of session summaries

        Raises:
            ValueError: If limit is negative
        """
        if limit < 0:
            raise ValueError("Limit must be non-negative")

        try:
            sessions = self.sessions.copy()

            # Filter by days if specified
            if days is not None and days > 0:
                cutoff = datetime.now() - timedelta(days=days)
                sessions = [
                    s for s in sessions
                    if datetime.fromisoformat(s["date"]) >= cutoff
                ]

            # Sort by date descending
            sessions.sort(key=lambda x: x["date"], reverse=True)

            return sessions[:limit]

        except Exception as e:
            logger.error(f"Error getting sessions: {e}")
            raise

    def get_trends(
        self,
        days: int = 30,
    ) -> Dict[str, Any]:
        """
        Analyze trends over a time period.

        Args:
            days: Number of days to analyze

        Returns:
            Dictionary with trend analysis

        Raises:
            ValueError: If days is negative
        """
        if days < 0:
            raise ValueError("Days must be non-negative")

        try:
            cutoff = datetime.now() - timedelta(days=days)
            recent_sessions = [
                s for s in self.sessions
                if datetime.fromisoformat(s["date"]) >= cutoff
            ]

            if not recent_sessions:
                return {
                    "period_days": days,
                    "sessions_count": 0,
                    "trends": {},
                }

            # Aggregate insights and patterns
            patterns = defaultdict(int)
            behaviors = defaultdict(list)
            emotion_scores = []

            for session in recent_sessions:
                analysis = session.get("analysis", {})

                # Count pattern occurrences
                if "patterns" in analysis:
                    for pattern in analysis.get("patterns", {}):
                        patterns[pattern] += 1

                # Collect behaviors
                if "behaviors" in analysis:
                    for behavior in analysis.get("behaviors", []):
                        behaviors["all"].append(behavior)

                # Track emotion
                if "emotion" in analysis:
                    emotion = analysis.get("emotion", {})
                    if isinstance(emotion, dict):
                        score = emotion.get("score", 0)
                        if isinstance(score, (int, float)):
                            emotion_scores.append(score)

            # Calculate statistics
            avg_emotion = (
                sum(emotion_scores) / len(emotion_scores)
                if emotion_scores else 0
            )

            top_patterns = sorted(
                patterns.items(), key=lambda x: x[1], reverse=True
            )[:5]

            return {
                "period_days": days,
                "sessions_count": len(recent_sessions),
                "top_patterns": [
                    {"pattern": p, "frequency": f} for p, f in top_patterns
                ],
                "average_emotion_score": avg_emotion,
                "total_behaviors_tracked": len(behaviors.get("all", [])),
            }

        except Exception as e:
            logger.error(f"Error analyzing trends: {e}")
            raise

    def _update_profile_from_analysis(self, analysis: Dict) -> None:
        """Update profile with new analysis data."""
        try:
            # Update behaviors
            if "behaviors" in analysis:
                for behavior in analysis.get("behaviors", []):
                    if behavior not in self.profile["behaviors"]:
                        self.profile["behaviors"][behavior] = 0
                    self.profile["behaviors"][behavior] += 1

            # Update challenges
            if "challenges" in analysis:
                for challenge in analysis.get("challenges", []):
                    if challenge not in self.profile["challenges"]:
                        self.profile["challenges"].append(challenge)

            # Update strengths
            if "strengths" in analysis:
                for strength in analysis.get("strengths", []):
                    if strength not in self.profile["strengths"]:
                        self.profile["strengths"].append(strength)

            # Update communication style
            if "communication_style" in analysis:
                style = analysis.get("communication_style", "")
                if style and not self.profile["communication_style"]:
                    self.profile["communication_style"] = style

            self.profile["last_updated"] = datetime.now().isoformat()

        except Exception as e:
            logger.error(f"Error updating profile from analysis: {e}")

    def add_insight(self, insight_text: str, category: str = "general") -> str:
        """
        Add a new insight.

        Args:
            insight_text: The insight text
            category: Insight category

        Returns:
            Insight ID

        Raises:
            ValueError: If insight_text is empty
        """
        if not insight_text or not isinstance(insight_text, str):
            raise ValueError("Insight text must be non-empty string")

        insight_id = f"insight_{len(self.insights)}"

        insight = {
            "insight_id": insight_id,
            "text": insight_text,
            "category": category,
            "created_at": datetime.now().isoformat(),
        }

        self.insights.append(insight)
        logger.info(f"Added insight {insight_id} for {self.person_id}")

        return insight_id

    def get_insights(
        self,
        category: Optional[str] = None,
        limit: int = 10,
    ) -> List[Dict]:
        """
        Get insights.

        Args:
            category: Filter by category (None = all)
            limit: Maximum number of insights

        Returns:
            List of insights
        """
        insights = self.insights.copy()

        if category:
            insights = [i for i in insights if i.get("category") == category]

        # Sort by creation date descending
        insights.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        return insights[:limit]

    def get_profile(self) -> Dict:
        """
        Get current integrated profile.

        Returns:
            Complete profile dictionary
        """
        profile = self.profile.copy()
        profile["total_sessions"] = len(self.sessions)
        profile["total_insights"] = len(self.insights)

        if self.sessions:
            earliest = min(s["date"] for s in self.sessions)
            latest = max(s["date"] for s in self.sessions)
            profile["first_session"] = earliest
            profile["last_session"] = latest

        return profile

    def merge_profile_data(self, new_data: Dict) -> None:
        """
        Merge new profile data.

        Args:
            new_data: Dictionary with profile updates
        """
        try:
            for key, value in new_data.items():
                if key in self.profile and isinstance(self.profile[key], dict):
                    self.profile[key].update(value)
                elif key in self.profile and isinstance(self.profile[key], list):
                    for item in value:
                        if item not in self.profile[key]:
                            self.profile[key].append(item)
                else:
                    self.profile[key] = value

            self.profile["last_updated"] = datetime.now().isoformat()
            logger.info(f"Merged profile data for {self.person_id}")

        except Exception as e:
            logger.error(f"Error merging profile data: {e}")

    def export_profile(self, format: str = "yaml") -> str:
        """
        Export profile to string.

        Args:
            format: Export format (yaml or json)

        Returns:
            Profile as string

        Raises:
            ValueError: If format is invalid
        """
        profile = self.get_profile()

        try:
            if format.lower() == "yaml":
                return yaml.dump(profile, default_flow_style=False, allow_unicode=True)
            elif format.lower() == "json":
                return json.dumps(profile, indent=2, ensure_ascii=False)
            else:
                raise ValueError(f"Unsupported format: {format}")

        except Exception as e:
            logger.error(f"Error exporting profile: {e}")
            raise

    def save_to_file(self, path: str, format: str = "yaml") -> None:
        """
        Save profile to file.

        Args:
            path: File path to save to
            format: File format (yaml or json)

        Raises:
            OSError: If file cannot be written
        """
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)

            content = self.export_profile(format=format)

            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

            logger.info(f"Profile saved to {path}")

        except Exception as e:
            logger.error(f"Error saving profile to {path}: {e}")
            raise

    def load_from_file(self, path: str) -> None:
        """
        Load profile from file.

        Args:
            path: File path to load from

        Raises:
            OSError: If file cannot be read
        """
        try:
            if not os.path.exists(path):
                raise OSError(f"File not found: {path}")

            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            # Determine format
            if path.endswith(".yaml") or path.endswith(".yml"):
                data = yaml.safe_load(content)
            elif path.endswith(".json"):
                data = json.loads(content)
            else:
                raise ValueError("Unsupported file format")

            # Update profile
            if isinstance(data, dict):
                self.profile.update(data)

            logger.info(f"Profile loaded from {path}")

        except Exception as e:
            logger.error(f"Error loading profile from {path}: {e}")
            raise

    def get_summary(self) -> Dict:
        """
        Get a summary of the person memory.

        Returns:
            Summary dictionary
        """
        return {
            "person_id": self.person_id,
            "created_at": self.created_at,
            "total_sessions": len(self.sessions),
            "total_insights": len(self.insights),
            "profile_completeness": self._calculate_completeness(),
            "last_updated": self.profile.get("last_updated", ""),
        }

    def _calculate_completeness(self) -> float:
        """Calculate profile completeness percentage."""
        required_fields = [
            "overview",
            "background",
            "communication_style",
        ]

        filled = sum(
            1 for field in required_fields
            if self.profile.get(field)
        )

        return (filled / len(required_fields)) * 100

    def clear(self) -> None:
        """Clear all memory data."""
        self.sessions.clear()
        self.insights.clear()
        self.profile = self._initialize_profile()
        logger.info(f"Cleared memory for {self.person_id}")
