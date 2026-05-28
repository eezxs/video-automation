# ADR-006: Publishing — OAuth 2.0 with Refresh Tokens

**Status:** Accepted  
**Date:** 2026-05-26

## Context

Need to upload finished videos to YouTube Shorts, TikTok, and Instagram Reels programmatically.

| Platform | API | Auth | Free Tier |
|----------|-----|------|-----------|
| YouTube | Data API v3 | OAuth 2.0 | 10,000 units/day (upload = 100) |
| TikTok | Business API | Access token | 6 req/min |
| Instagram | Graph API | Access token + user ID | 200 req/hr |

## Decision

Implement three publisher classes in `shared/oauth.py`:

| Publisher | Auth Method | Upload Method |
|-----------|------------|---------------|
| `YouTubePublisher` | OAuth 2.0 refresh token → auto-refreshes access token | Resumable upload via `google-api-python-client` |
| `TikTokPublisher` | Static access token from TikTok developer portal | Direct POST to `open-api.tiktok.com/share/video/upload/` |
| `InstagramPublisher` | Static access token + IG user ID from Facebook Graph | Two-step: create media container → publish |

Key design: `from_env(env)` factory method extracts credentials from the config env dict, making it easy to swap between local env vars and GitHub Secrets.

## Consequences

- ✅ YouTube refresh tokens never expire if used every 6 months
- ✅ All three APIs have permanent free tiers
- ✅ Real upload URLs returned instead of PLACEHOLDERs
- ⚠️ YouTube requires initial OAuth flow locally to get refresh token
- ⚠️ TikTok access tokens expire every 30 days — need periodic refresh
