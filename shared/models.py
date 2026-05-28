from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class ChannelConfig(BaseModel):
    niche: str
    target_audience: str
    videos_per_day: int = Field(default=1, ge=1, le=10)
    voice_gender: Literal["male", "female"] = "male"
    voice_style: Literal["natural", "energetic", "calm", "professional"] = "natural"
    content_style: Literal[
        "ai_video", "talking_avatar", "storytelling", "educational_slideshow"
    ] = "ai_video"
    content_language: str = "en"
    target_countries: List[str] = Field(default=["US", "GB", "CA", "AU"])
    platform_youtube: bool = True
    platform_tiktok: bool = True
    platform_instagram: bool = True


class APICredentials(BaseModel):
    youtube_api_key: Optional[str] = None
    youtube_client_id: Optional[str] = None
    youtube_client_secret: Optional[str] = None
    tiktok_access_token: Optional[str] = None
    instagram_access_token: Optional[str] = None
    gemini_api_key: Optional[str] = None


class FullConfig(BaseModel):
    channel: ChannelConfig
    credentials: APICredentials
    github_token: Optional[str] = None
    repo_name: str = "video-automation-pipeline"


class Scene(BaseModel):
    scene_number: int
    duration_seconds: float
    visual_description: str
    text_overlay: Optional[str] = None
    transition: Optional[str] = "cut"
    voiceover_text: str
    emotional_tone: Optional[str] = "neutral"
    background_music_cue: Optional[str] = None


class Script(BaseModel):
    topic: str
    content_angle: str
    hook: str
    body_paragraphs: List[str]
    cta: str
    estimated_duration_seconds: float
    hook_variations: List[str] = Field(default_factory=list)
    scenes: List[Scene] = Field(default_factory=list)
    hashtags: List[str] = Field(default_factory=list)


class TrendingTopic(BaseModel):
    title: str
    source: str
    relevance_score: float = Field(ge=0, le=10)
    engagement_velocity: float = Field(ge=0)
    competition_level: Literal["low", "medium", "high"] = "medium"
    lifecycle_stage: Literal["emerging", "growing", "peaking", "declining"] = "growing"
    content_angles: List[str] = Field(default_factory=list)
    predicted_views: Optional[int] = None


class GeneratedVideo(BaseModel):
    video_id: str
    script: Script
    scenes: List[str]
    voiceover_path: Optional[str] = None
    subtitle_path: Optional[str] = None
    music_path: Optional[str] = None
    final_video_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    platform_urls: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    status: Literal["queued", "generating", "ready", "published", "failed"] = "queued"
    error_message: Optional[str] = None


class PublishSchedule(BaseModel):
    video_id: str
    platform: Literal["youtube", "tiktok", "instagram"]
    scheduled_time: datetime
    published: bool = False
    published_url: Optional[str] = None
    retry_count: int = 0


class VideoAnalytics(BaseModel):
    platform_video_id: str
    platform: Literal["youtube", "tiktok", "instagram"]
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    average_view_duration_seconds: float = 0
    completion_rate: float = 0
    watch_time_hours: float = 0
    collected_at: datetime = Field(default_factory=datetime.now)


class PipelineStatus(BaseModel):
    run_id: str
    date: str
    total_videos: int
    published: int = 0
    failed: int = 0
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    logs: List[str] = Field(default_factory=list)
