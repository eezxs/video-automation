import tempfile
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def clean_state():
    from shared.config import Config
    Config._instance = None
    import shutil
    for d in [".cache", ".feedback"]:
        p = Path(__file__).parent.parent / d
        if p.exists():
            shutil.rmtree(p)
    yield


@pytest.fixture
def tmp_storage():
    from shared.storage import Storage
    tmp = tempfile.mkdtemp()
    storage = Storage(tmp)
    return storage


@pytest.fixture
def sample_script():
    return {
        "topic": "AI in Healthcare",
        "content_angle": "How AI is transforming diagnosis",
        "hook": "What if your doctor was an AI?",
        "body_paragraphs": [
            "AI can analyze medical images faster than humans.",
            "Early detection rates have improved by 40%.",
            "AI assistants help surgeons in real-time.",
        ],
        "cta": "Subscribe for more AI insights!",
        "estimated_duration_seconds": 30.0,
        "hook_variations": [
            "AI doctors are already here.",
            "The future of medicine is AI.",
        ],
        "hashtags": ["#AI", "#Healthcare", "#Tech"],
        "scenes": [
            {
                "scene_number": 1,
                "duration_seconds": 5.0,
                "visual_description": "Doctor reviewing AI scan",
                "text_overlay": "AI in Healthcare",
                "transition": "fade",
                "voiceover_text": "What if your doctor was an AI?",
                "emotional_tone": "curious",
            },
            {
                "scene_number": 2,
                "duration_seconds": 5.0,
                "visual_description": "AI analyzing medical image",
                "text_overlay": "40% Faster Detection",
                "transition": "cut",
                "voiceover_text": "AI can analyze medical images faster than humans.",
                "emotional_tone": "informative",
            },
            {
                "scene_number": 3,
                "duration_seconds": 5.0,
                "visual_description": "Surgical robot with AI",
                "text_overlay": "AI-Assisted Surgery",
                "transition": "cut",
                "voiceover_text": "AI assistants help surgeons in real-time.",
                "emotional_tone": "professional",
            },
        ],
    }


@pytest.fixture
def sample_trends():
    return [
        {
            "title": "AI in Healthcare",
            "source": "google_trends",
            "relevance_score": 8.5,
            "engagement_velocity": 9.0,
            "competition_level": "medium",
            "lifecycle_stage": "growing",
            "content_angles": ["How AI diagnoses diseases", "AI surgery assistants", "Future of medicine"],
        },
        {
            "title": "Quantum Computing Breakthrough",
            "source": "google_trends",
            "relevance_score": 7.2,
            "engagement_velocity": 6.5,
            "competition_level": "low",
            "lifecycle_stage": "emerging",
            "content_angles": ["What is quantum computing?", "Quantum vs classical", "Real-world applications"],
        },
    ]


@pytest.fixture
def sample_video_analytics():
    return {
        "platform_video_id": "test_vid_123",
        "platform": "youtube",
        "views": 1500,
        "likes": 120,
        "comments": 45,
        "shares": 30,
        "average_view_duration_seconds": 18.5,
        "completion_rate": 0.62,
        "watch_time_hours": 7.7,
        "collected_at": "2026-05-26T12:00:00",
    }
