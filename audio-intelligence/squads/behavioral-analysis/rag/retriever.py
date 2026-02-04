"""
Retrieval module for semantic search and context management.

This module provides:
- Semantic similarity search
- Temporal filtering and weighting
- Duplicate detection and removal
- Result ranking and scoring
"""

import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np

logger = logging.getLogger(__name__)


class Retriever:
    """
    Semantic search and context retrieval.

    Features:
    - Similarity-based retrieval
    - Temporal filtering
    - Duplicate removal
    - Result ranking
    """

    def __init__(
        self,
        vector_store,
        embedder,
        k: int = 5,
        similarity_threshold: float = 0.5,
        recency_weight: float = 0.3,
    ):
        """
        Initialize the Retriever.

        Args:
            vector_store: VectorStore instance
            embedder: Embedder instance
            k: Default number of results
            similarity_threshold: Minimum similarity score
            recency_weight: Weight for recent documents (0-1)
        """
        self.vector_store = vector_store
        self.embedder = embedder
        self.k = k
        self.similarity_threshold = similarity_threshold
        self.recency_weight = recency_weight

        logger.info(
            f"Retriever initialized: k={k}, "
            f"threshold={similarity_threshold}, recency_weight={recency_weight}"
        )

    def retrieve_context(
        self,
        person_id: str,
        query: str,
        k: Optional[int] = None,
    ) -> List[Dict]:
        """
        Retrieve contextual documents for a query.

        Args:
            person_id: Person identifier
            query: Query text
            k: Number of results (uses default if None)

        Returns:
            List of relevant chunk dictionaries with scores

        Raises:
            ValueError: If query is empty
            KeyError: If person not found
        """
        if not query or not isinstance(query, str):
            raise ValueError("Query must be a non-empty string")

        query = query.strip()
        if not query:
            raise ValueError("Query is empty after stripping")

        k = k or self.k

        try:
            # Embed query
            query_embedding = self.embedder.embed_text(query)

            # Search vector store
            results = self.vector_store.search(
                person_id, query_embedding, k=k * 2  # Get more to filter
            )

            if not results:
                logger.info(f"No results found for query: {query}")
                return []

            # Convert distance to similarity score
            # L2 distance -> convert to similarity (lower distance = higher similarity)
            ranked_results = []
            for metadata, distance in results:
                # Convert L2 distance to similarity score (0-1)
                # Using 1/(1+distance) formula
                similarity = 1.0 / (1.0 + distance)

                if similarity >= self.similarity_threshold:
                    result_dict = {
                        "chunk_id": metadata.get("chunk_id", "unknown"),
                        "text": metadata.get("text", ""),
                        "source": metadata.get("source", "unknown"),
                        "timestamp": metadata.get("timestamp", ""),
                        "similarity": similarity,
                        "distance": float(distance),
                        "metadata": metadata.get("metadata", {}),
                    }
                    ranked_results.append(result_dict)

            # Sort by similarity descending
            ranked_results.sort(key=lambda x: x["similarity"], reverse=True)

            # Return top k
            final_results = ranked_results[:k]

            logger.info(
                f"Retrieved {len(final_results)} results for person {person_id}"
            )
            return final_results

        except Exception as e:
            logger.error(f"Error retrieving context for {person_id}: {e}")
            raise

    def retrieve_similar_analysis(
        self,
        person_id: str,
        current_analysis: str,
        k: int = 3,
    ) -> List[Dict]:
        """
        Retrieve similar past analyses.

        Args:
            person_id: Person identifier
            current_analysis: Current analysis text
            k: Number of results

        Returns:
            List of similar analyses

        Raises:
            ValueError: If analysis is empty
            KeyError: If person not found
        """
        if not current_analysis or not isinstance(current_analysis, str):
            raise ValueError("Analysis text must be non-empty")

        try:
            # Get all analysis chunks
            vector_store_data = self.vector_store.metadata.get(person_id, [])
            analysis_chunks = [
                chunk for chunk in vector_store_data
                if chunk.get("source") == "analysis"
            ]

            if not analysis_chunks:
                logger.info(f"No previous analyses found for {person_id}")
                return []

            # Embed current analysis
            analysis_embedding = self.embedder.embed_text(current_analysis)

            # Search for similar analyses
            results = self.vector_store.search(person_id, analysis_embedding, k=k * 2)

            # Filter only analysis sources
            similar_analyses = []
            for metadata, distance in results:
                if metadata.get("source") == "analysis":
                    similarity = 1.0 / (1.0 + distance)
                    similar_analyses.append({
                        "text": metadata.get("text", ""),
                        "timestamp": metadata.get("timestamp", ""),
                        "similarity": similarity,
                        "metadata": metadata.get("metadata", {}),
                    })

            return similar_analyses[:k]

        except Exception as e:
            logger.error(
                f"Error retrieving similar analyses for {person_id}: {e}"
            )
            raise

    def retrieve_historical_insights(
        self,
        person_id: str,
        days: int = 30,
        limit: int = 10,
    ) -> List[Dict]:
        """
        Retrieve historical insights within a time window.

        Args:
            person_id: Person identifier
            days: Number of days to look back
            limit: Maximum number of results

        Returns:
            List of historical insights, ordered by recency

        Raises:
            KeyError: If person not found
            ValueError: If days is negative
        """
        if days < 0:
            raise ValueError("days must be non-negative")

        try:
            vector_store_data = self.vector_store.metadata.get(person_id, [])

            if not vector_store_data:
                logger.info(f"No data found for {person_id}")
                return []

            # Calculate cutoff date
            cutoff_date = datetime.now() - timedelta(days=days)

            # Filter by source and time
            insights = []
            for chunk in vector_store_data:
                source = chunk.get("source", "")
                if source in ["insight", "analysis", "pattern"]:
                    try:
                        chunk_time = datetime.fromisoformat(
                            chunk.get("timestamp", "")
                        )
                        if chunk_time >= cutoff_date:
                            insights.append({
                                "text": chunk.get("text", ""),
                                "source": source,
                                "timestamp": chunk.get("timestamp", ""),
                                "metadata": chunk.get("metadata", {}),
                                "recency_score": self._calculate_recency_score(
                                    chunk_time, cutoff_date
                                ),
                            })
                    except (ValueError, AttributeError):
                        pass

            # Sort by recency
            insights.sort(
                key=lambda x: x["timestamp"], reverse=True
            )

            return insights[:limit]

        except Exception as e:
            logger.error(
                f"Error retrieving historical insights for {person_id}: {e}"
            )
            raise

    def _calculate_recency_score(
        self,
        chunk_time: datetime,
        cutoff_time: datetime,
    ) -> float:
        """
        Calculate recency score for a chunk.

        Args:
            chunk_time: Chunk timestamp
            cutoff_time: Cutoff/reference time

        Returns:
            Score from 0-1 (1 is most recent)
        """
        time_diff = (datetime.now() - chunk_time).total_seconds()
        max_diff = (datetime.now() - cutoff_time).total_seconds()

        if max_diff == 0:
            return 1.0

        return max(0.0, 1.0 - (time_diff / max_diff))

    def retrieve_by_source(
        self,
        person_id: str,
        source: str,
        limit: int = 10,
    ) -> List[Dict]:
        """
        Retrieve chunks by source type.

        Args:
            person_id: Person identifier
            source: Source type (transcription, analysis, profile)
            limit: Maximum number of results

        Returns:
            List of chunks from specified source

        Raises:
            KeyError: If person not found
        """
        try:
            vector_store_data = self.vector_store.metadata.get(person_id, [])

            if not vector_store_data:
                return []

            # Filter by source
            results = [
                {
                    "chunk_id": chunk.get("chunk_id", ""),
                    "text": chunk.get("text", ""),
                    "timestamp": chunk.get("timestamp", ""),
                    "metadata": chunk.get("metadata", {}),
                }
                for chunk in vector_store_data
                if chunk.get("source") == source
            ]

            # Sort by timestamp descending
            results.sort(key=lambda x: x.get("timestamp", ""), reverse=True)

            return results[:limit]

        except Exception as e:
            logger.error(
                f"Error retrieving chunks by source for {person_id}: {e}"
            )
            raise

    def retrieve_by_metadata(
        self,
        person_id: str,
        metadata_filters: Dict,
        limit: int = 10,
    ) -> List[Dict]:
        """
        Retrieve chunks matching metadata filters.

        Args:
            person_id: Person identifier
            metadata_filters: Dictionary of filters (key=value)
            limit: Maximum number of results

        Returns:
            List of matching chunks

        Raises:
            KeyError: If person not found
        """
        try:
            vector_store_data = self.vector_store.metadata.get(person_id, [])

            if not vector_store_data:
                return []

            results = []
            for chunk in vector_store_data:
                metadata = chunk.get("metadata", {})
                matches = True

                for key, value in metadata_filters.items():
                    if metadata.get(key) != value:
                        matches = False
                        break

                if matches:
                    results.append({
                        "chunk_id": chunk.get("chunk_id", ""),
                        "text": chunk.get("text", ""),
                        "source": chunk.get("source", ""),
                        "timestamp": chunk.get("timestamp", ""),
                        "metadata": metadata,
                    })

            return results[:limit]

        except Exception as e:
            logger.error(
                f"Error retrieving by metadata for {person_id}: {e}"
            )
            raise

    def batch_retrieve(
        self,
        person_id: str,
        queries: List[str],
        k: int = 5,
    ) -> Dict[str, List[Dict]]:
        """
        Retrieve results for multiple queries.

        Args:
            person_id: Person identifier
            queries: List of query texts
            k: Results per query

        Returns:
            Dictionary mapping queries to results

        Raises:
            ValueError: If queries is empty
        """
        if not queries:
            raise ValueError("Queries list cannot be empty")

        results = {}
        for query in queries:
            try:
                results[query] = self.retrieve_context(person_id, query, k=k)
            except Exception as e:
                logger.error(f"Error retrieving for query '{query}': {e}")
                results[query] = []

        return results

    def get_retrieval_stats(self, person_id: str) -> Dict:
        """
        Get retrieval statistics for a person.

        Args:
            person_id: Person identifier

        Returns:
            Dictionary with statistics

        Raises:
            KeyError: If person not found
        """
        vector_store_data = self.vector_store.metadata.get(person_id, [])

        if not vector_store_data:
            return {
                "person_id": person_id,
                "total_chunks": 0,
                "sources": {},
                "oldest_chunk": None,
                "newest_chunk": None,
            }

        sources = {}
        timestamps = []

        for chunk in vector_store_data:
            source = chunk.get("source", "unknown")
            sources[source] = sources.get(source, 0) + 1

            timestamp = chunk.get("timestamp", "")
            if timestamp:
                timestamps.append(timestamp)

        return {
            "person_id": person_id,
            "total_chunks": len(vector_store_data),
            "sources": sources,
            "oldest_chunk": min(timestamps) if timestamps else None,
            "newest_chunk": max(timestamps) if timestamps else None,
        }
