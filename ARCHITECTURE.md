# 🏗️ AI Video Factory — المخطط المعماري الكامل

```mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#1a1a2e', 'primaryTextColor': '#e0e0e0', 'primaryBorderColor': '#4a4a6a', 'lineColor': '#6a6a8a', 'secondaryColor': '#16213e', 'tertiaryColor': '#0f3460'}}}%%

graph TB
    subgraph Users["👤 المستخدم"]
        User["مالك المشروع"]
        ConfigUI["🖥️ Tauri Desktop (إعداد لمرة واحدة)
                   إعدادات النيتش والجمهور المستهدف
                   تكوين API Keys"]
    end

    subgraph GitHubActions["☁️ GitHub Actions — المُجدول اليومي"]
        direction LR
        Cron["⏰ Cron Trigger
              6AM UTC
              (2000 min/month مجاني)"]
        WF[".github/workflows/
            daily-pipeline.yml"]
        Trigger["🐍 colab/trigger.py
                 POST → ngrok tunnel
                 يمرر المتغيرات السرية"]
        Poll["🔁 Poll for Results
              كل 60 ثانية
              حتى 120 دقيقة"]
        Log["📝 log_pipeline_result.py
             تخزين سجلات التشغيل"]
        Notify["🔔 Slack/Discord
                إشعارات الفشل"]
        
        Cron --> WF
        WF --> Trigger
        Trigger --> Poll
        Poll --> Log
        Log --> Notify
    end

    subgraph LLMCloud["☁️ GitHub Models — LLM سحابي مجاني"]
        direction LR
        GPT4oMini["gpt-4o-mini
                   ⭐ الأساسي
                   60 req/min
                   لا يحتاج بطاقة"]
        GPT4o["gpt-4o
               المهام المعقدة
              (تحسين السكريبت)"]
    end

    subgraph LocalDev["💻 جهاز المستخدم المحلي (Windows)"]
        direction LR
        Ollama["🦙 Ollama
                qwen3:8b (5.2GB)
                qwen2:0.5b (352MB)
                🟡 احتياطي لـ LLM
                (تطوير/اختبار)"]
        Python["🐍 Python 3.12
                166 اختبار ✅
                pytest 9.0.3"]
        FFmpeg["🎬 FFmpeg 8.1
                تركيب الفيديو"]
        Data["📂 data/
              صور + صوت + فيديو
              تخزين محلي"]
    end

    subgraph ColabGPU["☁️ Google Colab — T4 GPU (16GB VRAM)"]
        direction TB
        NB["📓 colab/video_pipeline.ipynb
            pipeline كامل على GPU"]
        
        subgraph ComfyUI["🎨 ComfyUI + FLUX"]
            Flux["FLUX.1-dev-fp8
                  ⭐ صور عالية الجودة
                  (8-12 ثانية لكل صورة)"]
            FallbackImg["🟡 PIL Fallback
                         صور تدرج لوني
                         (بدون GPU)"]
        end

        subgraph TTS["🔊 Voice Generation"]
            Kokoro["Kokoro TTS
                    ⭐ على T4 GPU
                    صوت طبيعي سريع
                    (0.5x وقت التشغيل)"]
            EdgeTTS["🟡 Edge TTS
                     API سحابي مجاني
                     (احتياطي)"]
            Silent["🔴 Silent WAV
                    صمت 5 ثواني
                    (آخر احتياطي)"]
        end

        subgraph Music["🎵 Background Music"]
            MusicGen["MusicGen-small
                      ⭐ على T4 GPU
                      30-60 ثانية موسيقى
                      (~30 ثانية توليد)"]
            Pixabay["🟡 Pixabay API
                     موسيقى مجانية
                     (احتياطي)"]
            Tone["🔴 Tone Generator
                  نغمة بسيطة
                  (آخر احتياطي)"]
        end

        subgraph ASR["📝 Subtitles"]
            Whisper["Whisper large-v3
                     ⭐ على T4 GPU
                     دقة عالية
                     (5-10 ثواني لكل مشهد)"]
        end

        subgraph Avatar["👤 Talking Avatar"]
            Wav2Lip["Wav2Lip GAN
                     ⭐ محاذاة الشفاه
                     على T4 GPU
                     (5-10 دقائق)"]
            LivePortrait["LivePortrait
                          ⭐ حركة الرأس
                          على T4 GPU
                          (2-5 دقائق)"]
            SadTalker["🟡 SadTalker
                       احتياطي للـ Avatar
                       (أبطأ)"]
        end

        subgraph StorageColab["💾 Colab Storage"]
            Drive["Google Drive
                   حفظ النتائج
                   فيديو + JSON"]
            Output["/content/output/
                    صور - صوت - فيديو
                    ترجمة - نوت"]
        end
    end

    subgraph Publishing["📱 Platforms — النشر"]
        direction LR
        YouTube["▶️ YouTube Shorts
                 Data API v3
                 10,000 وحدة/يوم
                 (الرفع = 100 وحدة)"]
        TikTok["🎵 TikTok
                Business API
                6 req/min"]
        Instagram["📸 Instagram Reels
                   Graph API
                   200 req/hr"]
    end

    subgraph PipelineLogic["🧠 Pipeline Logic — agents/"]
        direction TB
        Research["1️⃣ Research Agent
                  agents/research_agent.py
                  🔍 يبحث عن 5 مواضيع رائجة
                  LLM: GitHub Models"]
        Script["2️⃣ Script Agent
                agents/script_agent.py
                ✍️ يولد سكريبت 4-6 مشاهد
                LLM: GitHub Models"]
        Prompt["3️⃣ Prompt Agent
                agents/prompt_agent.py
                🖼️ يبني prompts للصور والصوت
                LLM: GitHub Models"]
        Video["4️⃣ Video Agent
               agents/video_agent.py
               🎨 يولد الصور (ComfyUI/fallback)"]
        Voice["5️⃣ Voice Agent
               agents/voice_agent.py
               🔊 صوت (Kokoro/Edge TTS)"]
        Music["6️⃣ Music Agent
               agents/music_agent.py
               🎵 موسيقى (MusicGen/Pixabay)"]
        Subtitle["7️⃣ Subtitle Agent
                  agents/subtitle_agent.py
                  📝 ترجمة (Whisper)"]
        AvatarAgent["8️⃣ Avatar Agent
                     agents/video_agent.py
                     👤 Wav2Lip+LivePortrait"]
        Edit["9️⃣ Editing Agent
              agents/editing_agent.py
              🎬 FFmpeg تركيب الفيديو"]
        Publish["🔟 Publishing Agent
                 agents/publishing_agent.py
                 📱 نشر على 3 منصات"]
        Analytics["📊 Analytics Agent
                   agents/analytics_agent.py
                   إحصائيات الأداء"]
        Optimize["📈 Optimization Agent
                  agents/optimization_agent.py
                  توصيات A/B testing"]
        NotifyAgent["🔔 Notification Agent
                     agents/notification_agent.py
                     إشعارات Slack/Discord"]

        Research --> Script
        Script --> Prompt
        Prompt --> Video
        Video --> Voice
        Voice --> Music
        Music --> Subtitle
        Subtitle --> AvatarAgent
        AvatarAgent --> Edit
        Edit --> Publish
        Publish --> Analytics
        Analytics --> Optimize
        Optimize --> NotifyAgent
    end

    subgraph SharedLib["📦 Shared Library — shared/"]
        Config["⚙️ config.py
                YAML + ENV
                Singleton pattern"]
        GHModels["🤖 github_models.py
                  OpenAI-compatible
                  API Client"]
        LLMFactory["🧠 llm.py
                    Factory Pattern
                    GitHub → Ollama"]
        Storage["💾 storage.py
                 Local filesystem
                 read/write/copy"]
        ComfyClient["🎨 comfyui.py
                     REST Client
                     صور + فيديو"]
        OAuth["🔐 oauth.py
               YouTube/TikTok/IG
               OAuth 2.0"]
        OllamaClient["🦙 ollama_client.py
                       Local API
                       qwen models"]
        CostTracker["💰 cost_tracker.py
                     تسجيل التكاليف
                     JSON persistence"]
        Errors["⚠️ errors.py
                PipelineError
                RetryableError
                QualityGateError"]
        Tracing["📊 tracing.py
                 OpenTelemetry
                 spans + metrics"]
    end

    subgraph TestSuite["🧪 Test Suite — 166 اختبار"]
        Unit["Unit Tests
              117 اختبار
              mocking لل APIs"]
        Integration["Integration Tests
                     22 اختبار
                     10 mock agents"]
        E2E["E2E Tests
             10 اختبار
             pipeline كامل"]
    end

    subgraph ConfigFiles["⚙️ Configuration Files"]
        AgentsYaml["config/agents.yaml
                    إعدادات الوكلاء
                    models + prompts"]
        EnvExample[".env.example
                    قالب المتغيرات"]
        PyProject["pyproject.toml
                   إعدادات Python
                   pytest + ruff"]
        ADR["adr/
             8 قرارات معمارية
             (Architecture Decision Records)"]
    end

    %% العلاقات
    User --> ConfigUI
    ConfigUI --> SharedLib
    ConfigUI --> ConfigFiles

    %% Local Dev
    LocalDev --> SharedLib
    LocalDev --> PipelineLogic
    LocalDev --> FFmpeg
    LocalDev --> Data
    Ollama -.->|احتياطي| LLMFactory

    %% GitHub Actions
    GitHubActions -->|POST| ColabGPU
    GitHubActions -->|GitHub Token| LLMCloud

    %% LLM
    LLMCloud --> GPT4oMini
    GPT4oMini -->|Research + Script| PipelineLogic
    LLMFactory -->|primary| GHModels
    LLMFactory -.->|fallback| OllamaClient

    %% Colab
    ColabGPU --> NB
    NB --> ComfyUI
    NB --> TTS
    NB --> Music
    NB --> ASR
    NB --> Avatar
    NB --> StorageColab
    ComfyUI --> Flux
    Flux -.-> FallbackImg
    TTS --> Kokoro
    Kokoro -.-> EdgeTTS
    EdgeTTS -.-> Silent
    Music --> MusicGen
    MusicGen -.-> Pixabay
    Pixabay -.-> Tone
    ASR --> Whisper
    Avatar --> Wav2Lip
    Wav2Lip --> LivePortrait
    LivePortrait -.-> SadTalker

    %% Publishing
    PipelineLogic -->|OAuth Tokens| Publishing
    StorageColab -->|Drive| GitHubActions

    %% Shared
    SharedLib --> Config
    SharedLib --> GHModels
    SharedLib --> LLMFactory
    SharedLib --> Storage
    SharedLib --> ComfyClient
    SharedLib --> OAuth
    SharedLib --> CostTracker
    SharedLib --> Errors
    SharedLib --> Tracing

    %% Tests
    TestSuite --> Unit
    TestSuite --> Integration
    TestSuite --> E2E

    %% Styles
    classDef primary fill:#1a1a2e,stroke:#4a4a6a,color:#e0e0e0
    classDef gpu fill:#0f3460,stroke:#4a9eff,color:#e0e0e0
    classDef cloud fill:#16213e,stroke:#6a6a8a,color:#e0e0e0
    classDef local fill:#1a1a2e,stroke:#6a8a6a,color:#e0e0e0
    classDef publish fill:#2e1a1a,stroke:#8a4a4a,color:#e0e0e0
    classDef fallback fill:#3a2e1a,stroke:#8a7a4a,color:#e0e0e0
    classDef test fill:#1e2e1e,stroke:#4a8a4a,color:#e0e0e0
```

---

## 📐 الطبقات المعمارية — 4 Layers

```
┌─────────────────────────────────────────────────────────────────────┐
│  LAYER 1: User Interface (Tauri Desktop)                           │
│  - إعداد لمرة واحدة                                                 │
│  - نيتش، جمهور، API Keys                                           │
│  - معاينة التكاليف والتقارير                                        │
├─────────────────────────────────────────────────────────────────────┤
│  LAYER 2: Orchestration (GitHub Actions + Python Agents)           │
│  - جدولة يومية 6AM UTC                                             │
│  - 10 وكلاء (Research → Script → ... → Publish)                   │
│  - 166 اختبار (Unit + Integration + E2E)                          │
│  - OLLama احتياطي محلي                                             │
├─────────────────────────────────────────────────────────────────────┤
│  LAYER 3: AI Inference (Colab T4 GPU)                              │
│  - ComfyUI + FLUX للصور                                            │
│  - Kokoro TTS للصوت                                               │
│  - MusicGen للموسيقى                                              │
│  - Whisper large-v3 للترجمة                                       │
│  - Wav2Lip + LivePortrait للأفاتار الناطق                          │
├─────────────────────────────────────────────────────────────────────┤
│  LAYER 4: Cloud APIs & Publishing                                 │
│  - LLM: GitHub Models (gpt-4o-mini) ← LLM الأساسي                 │
│  - YouTube Data API v3                                             │
│  - TikTok Business API                                             │
│  - Instagram Graph API                                             │
│  - Google Drive (تخزين النتائج)                                   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 تدفق البيانات — Pipeline Data Flow

```
GitHub Actions (Cron 6AM UTC)
        │
        ▼
trigger.py ──POST──► Colab ngrok Tunnel
        │
        ▼
┌──────────────────────────────────────────────────────────────┐
│  Colab T4 Notebook (video_pipeline.ipynb)                   │
│                                                              │
│  Cell 1: تثبيت الحزم ← torch, diffusers, whisper, Kokoro    │
│  Cell 2: إعدادات ← GITHUB_TOKEN, NICHE, TARGET_AUDIENCE     │
│  Cell 3: Research Agent ← GitHub Models (gpt-4o-mini)       │
│          → 5 مواضيع رائجة                                    │
│  Cell 4: Script Agent ← GitHub Models (gpt-4o-mini)         │
│          → سكريبت بـ 4-6 مشاهد (45 ثانية)                   │
│  Cell 5: Image Generation ← ComfyUI + FLUX (T4 GPU)        │
│          → 4-6 صور (1080×1920)                               │
│  Cell 6: Voice Generation ← Kokoro TTS (T4 GPU)            │
│          → 4-6 ملفات صوت (.wav)                              │
│  Cell 7: Music Generation ← MusicGen (T4 GPU)              │
│          → موسيقى خلفية 60 ثانية (.wav)                      │
│  Cell 8: Talking Avatar ← Wav2Lip + LivePortrait (T4)      │
│          → فيديو الأفاتار الناطق (اختياري)                   │
│  Cell 9: Subtitles ← Whisper large-v3 (T4 GPU)             │
│          → 4-6 ملفات SRT                                     │
│  Cell 10: Video Editing ← FFmpeg                            │
│           → فيديو نهائي (.mp4, 1080×1920, 30fps)            │
│  Cell 11: Publishing ← OAuth Clients                       │
│           → YouTube + TikTok + Instagram                     │
│  Cell 12: Results ← حفظ في Google Drive                    │
│           → results_{RUN_ID}.json + video_{RUN_ID}.mp4      │
└──────────────────────────────────────────────────────────────┘
        │
        ▼
Google Drive ←── GitHub Actions Polls ────► log + notification
```

---

## 🛠️ الأدوات والخدمات المستخدمة — Free Tier

| الأداة | الاستخدام | الخطة المجانية | الحالة |
|--------|-----------|-----------------|--------|
| **GitHub Models** | LLM (Research + Script) | 60 req/min, لا بطاقة | ✅ شغال |
| **Ollama qwen3:8b** | LLM احتياطي محلي | 100% مجاني (مفتوح المصدر) | ✅ منصّب |
| **Colab T4** | GPU (صور + صوت + موسيقى + ترجمة) | ~40 ساعة/شهر, T4 16GB | ✅ جاهز |
| **ComfyUI + FLUX** | توليد الصور | مفتوح المصدر (على Colab) | ✅ جاهز |
| **Kokoro TTS** | توليد الصوت | مفتوح المصدر (على Colab) | ✅ جاهز |
| **Edge TTS** | توليد الصوت احتياطي | 100% مجاني (Microsoft) | ⚡ تم التصحيح |
| **MusicGen** | موسيقى خلفية | مفتوح المصدر (على Colab) | ✅ جاهز |
| **Pixabay API** | موسيقى احتياطية | مجاني (API key) | ⏳ يحتاج Key |
| **Whisper large-v3** | ترجمة ASR | مفتوح المصدر (على Colab) | ✅ جاهز |
| **Wav2Lip** | محاذاة الشفاه | مفتوح المصدر (على Colab) | ✅ جاهز |
| **LivePortrait** | حركة وجه الأفاتار | مفتوح المصدر (على Colab) | ✅ جاهز |
| **SadTalker** | أفاتار ناطق احتياطي | مفتوح المصدر (على Colab) | 🟡 احتياطي |
| **FFmpeg** | تركيب الفيديو | مفتوح المصدر | ✅ منصّب |
| **GitHub Actions** | جدولة يومية | 2000 min/شهر | ✅ جاهز |
| **YouTube Data API** | رفع Shorts | 10,000 وحدة/يوم | ⏳ يحتاج Credentials |
| **TikTok Business API** | رفع TikTok | 6 req/min | ⏳ يحتاج Token |
| **Instagram Graph API** | رفع Reels | 200 req/hr | ⏳ يحتاج Token |
| **ngrok** | tunnel Colab ← GitHub | مجاني (حساب) | ⏳ يحتاج Token |
| **Google Drive** | تخزين النتائج | 15GB مجاني | ✅ جاهز |

---

## 🔀 مسارات الاحتياط — Fallback Chains

```
LLM:      GitHub Models (gpt-4o-mini) → Ollama (qwen3:8b) → ❌
الصور:    ComfyUI + FLUX (T4) → PIL Fallback (تدرج لوني) → ❌
الصوت:    Kokoro TTS (T4) → Edge TTS (API) → Silent WAV → ❌
الموسيقى: MusicGen (T4) → Pixabay API → Tone Generator → ❌
الأفاتار: Wav2Lip + LivePortrait → SadTalker → Skip → ❌
النشر:    OAuth متاح → Skip (بدون Tokens) → ❌
```

---

## 📁 هيكل المجلدات — Directory Structure

```
video-automation/
├── agents/           # 10 وكلاء (منطق الـ Pipeline)
│   ├── orchestrator.py         ← المُشغّل الرئيسي
│   ├── research_agent.py       ← بحث التريندات
│   ├── script_agent.py         ← كتابة السكريبت
│   ├── prompt_agent.py         ← بناء الـ Prompts
│   ├── video_agent.py          ← توليد الصور + الأفاتار
│   ├── voice_agent.py          ← توليد الصوت
│   ├── music_agent.py          ← الموسيقى الخلفية
│   ├── subtitle_agent.py       ← الترجمة (Whisper)
│   ├── editing_agent.py        ← تركيب الفيديو (FFmpeg)
│   ├── publishing_agent.py     ← النشر (YT/TT/IG)
│   ├── analytics_agent.py      ← التحليلات
│   └── optimization_agent.py   ← تحسين A/B Testing
├── shared/           # مكتبة مشتركة (15 ملف)
│   ├── config.py               ← الإعدادات (Singleton)
│   ├── github_models.py        ← GitHub Models API
│   ├── llm.py                  ← Factory Pattern
│   ├── storage.py              ← التخزين المحلي
│   ├── comfyui.py              ← ComfyUI REST Client
│   ├── oauth.py                ← OAuth 2.0 (3 منصات)
│   ├── ollama_client.py        ← Ollama محلي
│   ├── cost_tracker.py         ← تتبع التكاليف
│   ├── errors.py               ← أخطاء مخصصة
│   └── tracing.py              ← مراقبة وتتبع
├── colab/            # Colab GPU pipeline
│   ├── video_pipeline.ipynb    ← النوت بوك الرئيسي (12 خلية)
│   ├── trigger.py              ← التشغيل عن بعد
│   └── requirements-colab.txt  ← متطلبات Colab
├── scripts/          # سكريبتات مساعدة
│   ├── colab_comfyui.py        ← تشغيل ComfyUI تلقائياً
│   ├── check_colab_status.py   ← فحص حالة Colab
│   ├── setup_cli.py            ← CLI للتكوين
│   ├── desktop_bridge.py       ← Tauri IPC
│   └── desktop/                ← تطبيق Tauri (TypeScript)
├── tests/            # 166 اختبار
│   ├── unit/                   ← 117 وحدة
│   ├── integration/            ← 22 تكاملي
│   └── e2e/                    ← 10 شامل
├── .github/workflows/         ← CI/CD
│   └── daily-pipeline.yml     ← جدولة يومية
└── adr/              # 8 قرارات معمارية
    ├── ADR-001-architecture.md
    ├── ADR-002-llm-strategy.md
    └── ...
```

---

## 📊 إحصائيات المشروع

| المقياس | القيمة |
|---------|--------|
| **إجمالي الاختبارات** | 166 ✅ |
| **وحدات Python** | 25 ملف |
| **وكلاء (Agents)** | 10 |
| **مكتبة مشتركة** | 10 وحدات |
| **قرارات معمارية** | 8 ADRs |
| **LLM Models** | GitHub Models (cloud) + Ollama qwen3:8b (local) |
| **GPU** | Colab T4 (16GB VRAM, ~40h/month) |
| **منصات النشر** | YouTube Shorts + TikTok + Instagram Reels |
| **مدة الفيديو** | ~45 ثانية |
| **عدد المشاهد** | 4-6 مشاهد |
| **التكلفة الشهرية** | $0.00 (100% مجاني) |
