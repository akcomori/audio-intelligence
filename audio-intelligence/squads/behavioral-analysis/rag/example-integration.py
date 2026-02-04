#!/usr/bin/env python3
"""
Integration example: Using RAG with Mistral analyzer.

This example demonstrates how to integrate the RAG system with the
behavioral analysis workflow to provide augmented context to Mistral.
"""

import json
import logging
from pathlib import Path
from rag_pipeline import RAGPipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_sample_data():
    """Load sample behavioral data."""
    return {
        "transcription": """
        Alice: I'm struggling with delegation again.
        Coach: Tell me more about what's holding you back.
        Alice: I feel like I need to do everything myself to ensure quality.
        Coach: Has this pattern appeared before?
        Alice: Yes, it's been a challenge throughout my career.
        Coach: What would change if you delegated?
        Alice: I'd have more time to focus on strategy.
        Coach: That sounds important. Let's work on this.
        """,

        "analysis": json.dumps({
            "analysis": "Client exhibits perfectionism and control tendency affecting team delegation",
            "insights": [
                "Pattern of control-seeking behavior",
                "Perfectionism limiting team growth",
                "Awareness of impact on time management",
                "Readiness to work on delegation"
            ],
            "patterns": {
                "perfectionism": "high",
                "delegation_anxiety": "high",
                "strategic_thinking": "strong",
                "team_awareness": "emerging"
            },
            "behaviors": [
                "Micromanaging tasks",
                "Setting high standards",
                "Taking on too many responsibilities"
            ],
            "recommendations": [
                "Create delegation framework",
                "Practice progressive delegation",
                "Build team capacity",
                "Monitor perfectionist tendencies"
            ],
            "emotion": {
                "frustration": 0.6,
                "determination": 0.7,
                "anxiety": 0.5
            }
        }),

        "profile": """
        person_id: alice_johnson
        name: Alice Johnson
        role: Project Manager
        experience_years: 8

        overview: |
          Alice is an experienced project manager with strong technical background
          but struggles with delegation due to perfectionism.

        background: |
          Background in software engineering. Transitioned to project management 5 years ago.
          Works in a fast-paced tech company with high-performing teams.

        communication_style: |
          Direct, data-driven, sometimes perceived as critical.
          Good at listening but quick to offer solutions.

        behaviors:
          - Over-prepares for meetings
          - Takes detailed notes
          - Follows up diligently
          - Can be critical of work quality

        strengths:
          - Strategic thinking
          - Technical understanding
          - Detail orientation
          - Team advocacy

        challenges:
          - Perfectionism
          - Delegation difficulty
          - Work-life balance
          - Letting go of control

        preferences:
          - Written communication
          - Structured meetings
          - Data-driven decisions
          - Clear expectations
        """
    }


def example_1_basic_ingestion():
    """Example 1: Basic document ingestion and context retrieval."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Ingestion and Retrieval")
    print("="*70)

    # Initialize RAG pipeline
    pipeline = RAGPipeline()

    # Load sample data
    documents = load_sample_data()

    # Ingest documents
    person_id = "alice_johnson"
    logger.info(f"Ingesting documents for {person_id}...")
    stats = pipeline.ingest_documents(person_id, documents)

    print(f"\n✓ Ingestion successful:")
    print(f"  - Documents processed: {stats['documents_processed']}")
    print(f"  - Chunks created: {stats['chunks_created']}")
    print(f"  - Chunks indexed: {stats['chunks_indexed']}")

    # Retrieve context
    query = "What are Alice's main challenges with delegation?"
    logger.info(f"Retrieving context for query: {query}")
    context = pipeline.prepare_context(person_id, query, k=3)

    print(f"\n✓ Retrieved {context['retrieved_chunks']} relevant chunks:")
    print("\nContext Preview:")
    print("-" * 70)
    print(context['context_text'][:500])
    print("-" * 70)


def example_2_rag_prompt_generation():
    """Example 2: Generate RAG-augmented prompt for Mistral."""
    print("\n" + "="*70)
    print("EXAMPLE 2: RAG-Augmented Prompt Generation")
    print("="*70)

    # Initialize pipeline
    pipeline = RAGPipeline()

    # Ingest documents
    documents = load_sample_data()
    person_id = "alice_johnson"
    pipeline.ingest_documents(person_id, documents)

    # Generate augmented prompt
    user_query = "Provide Alice with actionable strategies to improve delegation skills"
    logger.info("Generating RAG-augmented prompt...")
    prompt = pipeline.generate_rag_prompt(person_id, user_query)

    print("\n✓ RAG-Augmented Prompt:")
    print("=" * 70)
    print(prompt)
    print("=" * 70)

    print("\nThis prompt would be sent to Mistral 7B for analysis.")


def example_3_multiple_sessions():
    """Example 3: Managing multiple sessions for trend analysis."""
    print("\n" + "="*70)
    print("EXAMPLE 3: Multiple Sessions and Trend Analysis")
    print("="*70)

    from memory_manager import PersonMemory

    # Create memory for person
    person_id = "alice_johnson"
    memory = PersonMemory(person_id)

    # Add multiple sessions
    sessions_data = [
        {
            "date": "2026-02-03",
            "transcription": "Session 1: Initial assessment of delegation challenges",
            "analysis": {
                "patterns": {"perfectionism": "high"},
                "challenges": ["delegation"],
                "emotion_score": 0.6
            }
        },
        {
            "date": "2026-01-27",
            "transcription": "Session 2: Following up on delegation attempts",
            "analysis": {
                "patterns": {"perfectionism": "high", "awareness": "growing"},
                "challenges": ["delegation", "control"],
                "emotion_score": 0.65
            }
        },
        {
            "date": "2026-01-13",
            "transcription": "Session 3: Progress review and new strategies",
            "analysis": {
                "patterns": {"perfectionism": "medium", "delegation_improvement": "true"},
                "insights": ["Making progress"],
                "emotion_score": 0.7
            }
        }
    ]

    # Add sessions
    print("\n✓ Adding sessions:")
    for session in sessions_data:
        session_id = memory.add_session(
            session["date"],
            session["transcription"],
            session["analysis"]
        )
        print(f"  - {session['date']}: {session_id}")

    # Get trend analysis
    trends = memory.get_trends(days=30)
    print(f"\n✓ Trend Analysis (30 days):")
    print(f"  - Sessions: {trends['sessions_count']}")
    print(f"  - Top patterns: {trends['top_patterns']}")
    print(f"  - Average emotion: {trends['average_emotion_score']:.2f}")

    # Get profile
    profile = memory.get_profile()
    print(f"\n✓ Current Profile:")
    print(f"  - Total sessions: {profile['total_sessions']}")
    print(f"  - Total insights: {profile['total_insights']}")
    print(f"  - Last updated: {profile['last_updated']}")


def example_4_integration_with_mistral():
    """Example 4: Complete integration flow with Mistral (simulated)."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Complete Integration Flow")
    print("="*70)

    pipeline = RAGPipeline()
    documents = load_sample_data()
    person_id = "alice_johnson"

    # Step 1: Ingest
    print("\n[STEP 1] Ingesting behavioral data...")
    stats = pipeline.ingest_documents(person_id, documents)
    print(f"✓ Indexed {stats['chunks_indexed']} chunks")

    # Step 2: Generate augmented prompt
    print("\n[STEP 2] Generating RAG-augmented prompt...")
    user_query = "Suggest 3 specific, actionable strategies for Alice to improve delegation"
    augmented_prompt = pipeline.generate_rag_prompt(person_id, user_query)
    print(f"✓ Prompt generated ({len(augmented_prompt)} characters)")

    # Step 3: (In real scenario) Send to Mistral
    print("\n[STEP 3] Would send to Mistral 7B...")
    print(f"Prompt preview:")
    print(augmented_prompt[:300] + "...\n")

    # Step 4: Show what context was added
    print("[STEP 4] Historical context included:")
    print("-" * 70)
    context = pipeline.prepare_context(person_id, user_query, k=3)
    for i, result in enumerate(context['detailed_results'], 1):
        print(f"\n{i}. {result['source']} (similarity: {result['similarity']:.2f})")
        print(f"   {result['text'][:100]}...")

    print("\n✓ Integration flow complete!")


def example_5_error_handling():
    """Example 5: Error handling and edge cases."""
    print("\n" + "="*70)
    print("EXAMPLE 5: Error Handling")
    print("="*70)

    pipeline = RAGPipeline()

    # Try to retrieve for non-existent person
    print("\n1. Attempting to retrieve for non-existent person:")
    try:
        context = pipeline.prepare_context("unknown_person", "query")
    except KeyError as e:
        print(f"   ✓ Caught error: {type(e).__name__}")

    # Ingest empty documents
    print("\n2. Attempting to ingest empty documents:")
    try:
        pipeline.ingest_documents("alice", {})
    except ValueError as e:
        print(f"   ✓ Caught error: {type(e).__name__}")

    # Create with valid data first
    documents = load_sample_data()
    pipeline.ingest_documents("alice", documents)

    # Try invalid query
    print("\n3. Attempting to retrieve with empty query:")
    try:
        context = pipeline.prepare_context("alice", "")
    except ValueError as e:
        print(f"   ✓ Caught error: {type(e).__name__}")

    print("\n✓ All error cases handled gracefully!")


def main():
    """Run all examples."""
    print("\n" + "="*70)
    print("RAG SYSTEM INTEGRATION EXAMPLES")
    print("="*70)

    try:
        example_1_basic_ingestion()
        example_2_rag_prompt_generation()
        example_3_multiple_sessions()
        example_4_integration_with_mistral()
        example_5_error_handling()

        print("\n" + "="*70)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY!")
        print("="*70 + "\n")

    except Exception as e:
        logger.error(f"Error running examples: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
