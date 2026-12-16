<!-- source: DeepWiki mcp.deepwiki.com · repo darkzOGx/youtube-automation-agent · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This guide walks you through the initial setup of the YouTube Automation Agent system, from installation through running your first content generation. By the end of this guide, you will have a functioning system capable of generating YouTube content automatically.

The material covered here includes prerequisite requirements, initial installation, basic configuration overview, and verification of a working system. For detailed configuration of specific components, see [Configuration](#2.2). For in-depth YouTube authentication setup, see [YouTube Authentication](#2.3). For understanding the agent architecture before setup, see [Agent System](#3).

---

## Setup Process Overview

The YouTube Automation Agent requires a sequential setup process involving three main phases: system installation, credential configuration, and service authentication. Each phase must be completed before proceeding to the next.

### Setup Flow Diagram

```mermaid
flowchart TD
    Start["Start Setup Process"] --> CheckNode["Verify Node.js 18+<br/>Installation"]
    
    CheckNode -->|"Not Installed"| InstallNode["Install Node.js<br/>from nodejs.org"]
    CheckNode -->|"Installed"| Clone
    InstallNode --> Clone
    
    Clone["Clone Repository<br/>git clone"] --> NPMInstall["Install Dependencies<br/>npm install"]
    
    NPMInstall --> CopyEnv["Copy Configuration Files<br/>.env.example → .env<br/>credentials.example.json → credentials.json"]
    
    CopyEnv --> ConfigChoice{"Configuration<br/>Method"}
    
    ConfigChoice -->|"Manual"| EditEnv["Edit .env manually<br/>Add API keys"]
    ConfigChoice -->|"Interactive"| RunSetup["Run npm run setup<br/>Interactive wizard"]
    
    EditEnv --> AddYTCreds["Add YouTube OAuth2<br/>credentials.json"]
    RunSetup --> AddYTCreds
    
    AddYTCreds --> RunAuth["Authenticate YouTube<br/>node scripts/authenticate.js"]
    
    RunAuth --> TestAuth["Test Authentication<br/>tokens.json created"]
    
    TestAuth -->|"Failed"| TroubleshootAuth["Check credentials<br/>Verify OAuth scopes"]
    TestAuth -->|"Success"| StartServer
    
    TroubleshootAuth --> RunAuth
    
    StartServer["Start System<br/>npm start"] --> VerifyHealth["Verify Health Check<br/>http://localhost:3456/health"]
    
    VerifyHealth -->|"Failed"| CheckLogs["Check logs/<br/>Review errors"]
    VerifyHealth -->|"Success"| TestGenerate["Test Content Generation<br/>POST /generate"]
    
    CheckLogs --> FixIssues["Fix configuration issues"]
    FixIssues --> StartServer
    
    TestGenerate --> Complete["Setup Complete<br/>System Ready"]
```

**Sources:** [README.md:86-128](), [.env.example:1-51]()

---

## Prerequisites and System Requirements

Before beginning installation, verify your system meets the following requirements:

| Requirement | Version/Details | Purpose |
|------------|----------------|---------|
| **Node.js** | 18.0.0 or higher | JavaScript runtime for the application |
| **npm** | Bundled with Node.js | Package manager for dependencies |
| **Operating System** | Linux, macOS, Windows | Cross-platform compatibility |
| **Disk Space** | Minimum 2GB free | For dependencies and generated content |
| **Network Access** | Internet connection | API communication with external services |
| **Port Availability** | Port 3456 (default) | HTTP server for dashboard and API |

### Required External Accounts

You must create accounts with the following services before setup:

1. **Google Account** (Required - FREE)
   - Purpose: YouTube Data API access
   - Required for: Video uploads, channel management, analytics
   - Setup time: ~10 minutes
   - Documentation: See [API Credentials Setup](#2.2.2)

2. **AI Provider Account** (Choose ONE)
   - **Option A: OpenAI** - Recommended for quality
     - Cost: ~$0.10-0.30 per video
     - Models used: GPT-4 (text), DALL-E 3 (images), TTS (audio)
   - **Option B: Google Gemini** - Budget-friendly
     - Cost: FREE tier (60 requests/minute)
     - Models used: Gemini Pro (text generation)
   - Documentation: See [OpenAI Integration](#5.2) or [Alternative AI Providers](#5.3)

**Sources:** [README.md:88-94](), [README.md:19-38]()

---

## Installation Steps

### Repository Structure After Installation

```mermaid
graph TB
    Root["youtube-automation-agent/<br/>(project root)"]
    
    Root --> Config["config/<br/>Configuration Files"]
    Root --> Agents["agents/<br/>Agent Implementations"]
    Root --> Utils["utils/<br/>Utility Functions"]
    Root --> Database["database/<br/>Database Management"]
    Root --> Scripts["scripts/<br/>Setup & Maintenance"]
    Root --> Dashboard["dashboard/<br/>Web Interface"]
    Root --> Workflows["workflows/<br/>Content Workflows"]
    
    Config --> CredExample["credentials.example.json<br/>(template)"]
    Config --> Creds["credentials.json<br/>(created by user)"]
    Config --> Tokens["tokens.json<br/>(generated by auth)"]
    
    Root --> EnvExample[".env.example<br/>(template)"]
    Root --> Env[".env<br/>(created by user)"]
    
    Root --> DataDir["data/<br/>(created at runtime)"]
    Root --> UploadsDir["uploads/<br/>(created at runtime)"]
    Root --> TempDir["temp/<br/>(created at runtime)"]
    Root --> LogsDir["logs/<br/>(created at runtime)"]
    
    DataDir --> ProductionData["production/<br/>metadata"]
    DataDir --> AssetsData["assets/<br/>visual assets"]
    DataDir --> VideosData["videos/<br/>final videos"]
    DataDir --> AudioData["audio/<br/>narration"]
    
    style Creds fill:#fff4e1
    style Tokens fill:#fff4e1
    style Env fill:#fff4e1
    style DataDir fill:#e1ffe1
    style UploadsDir fill:#e1ffe1
    style TempDir fill:#e1ffe1
```

**Sources:** [README.md:291-302](), [.gitignore:1-81]()

### Step 1: Clone and Install

Execute the following commands in your terminal:

```bash
# Clone the repository
git clone https://github.com/darkzOGx/youtube-automation-agent.git
cd youtube-automation-agent

# Install dependencies
npm install
```

This creates the project directory structure and installs all Node.js dependencies defined in `package.json`. The `node_modules/` directory contains approximately 150-200 packages required for the system to function.

**Sources:** [README.md:98-103]()

### Step 2: Initialize Configuration Files

Copy the template files to create your configuration:

```bash
# Copy environment configuration template
cp .env.example .env

# Copy YouTube credentials template
cp config/credentials.example.json config/credentials.json
```

These files are not tracked by version control (see [.gitignore:8-14]()) to protect your sensitive credentials.

**Sources:** [README.md:106-109](), [.gitignore:8-14]()

---

## Configuration Files Overview

The system uses two primary configuration files that must be populated before first run:

### Configuration File Mapping

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env<br/>Environment Variables"]
        CredsFile["config/credentials.json<br/>OAuth2 Credentials"]
    end
    
    subgraph "Application Components"
        Server["Express Server<br/>PORT, LOG_LEVEL"]
        AIService["AI Service<br/>OPENAI_API_KEY<br/>GEMINI_API_KEY"]
        YouTubeAuth["YouTube OAuth2<br/>client_id, client_secret"]
        ContentSettings["Content Configuration<br/>CHANNEL_NAME, TARGET_AUDIENCE"]
        FileSettings["File Processing<br/>MAX_IMAGE_WIDTH, IMAGE_QUALITY"]
        RateLimits["Rate Limiting<br/>GLOBAL_RATE_LIMIT_PER_HOUR"]
    end
    
    subgraph "Runtime Artifacts"
        TokensFile["config/tokens.json<br/>(Generated)"]
        DataDB["data/*.db<br/>(Generated)"]
    end
    
    EnvFile --> Server
    EnvFile --> AIService
    EnvFile --> ContentSettings
    EnvFile --> FileSettings
    EnvFile --> RateLimits
    
    CredsFile --> YouTubeAuth
    YouTubeAuth --> TokensFile
    
    Server --> DataDB
    ContentSettings --> DataDB
```

**Sources:** [.env.example:1-51](), [.gitignore:8-27]()

### .env File Structure

The `.env` file contains all application settings organized into logical sections:

| Section | Variables | Purpose |
|---------|-----------|---------|
| **OpenAI Configuration** | `OPENAI_API_KEY` | Authentication for GPT, DALL-E, TTS services |
| **Application Settings** | `NODE_ENV`, `PORT`, `LOG_LEVEL` | Server runtime configuration |
| **Channel Settings** | `CHANNEL_NAME`, `DEFAULT_AUTHOR`, `TARGET_AUDIENCE` | Content personalization |
| **YouTube Settings** | `YOUTUBE_REGION`, `DEFAULT_PRIVACY_STATUS` | Upload defaults |
| **Content Settings** | `AUTO_SHORTEN_CONTENT`, `AUTO_RESIZE_IMAGES`, `MAX_IMAGE_WIDTH`, `MAX_IMAGE_HEIGHT`, `IMAGE_QUALITY` | Asset processing rules |
| **Rate Limiting** | `GLOBAL_RATE_LIMIT_PER_HOUR`, `DEFAULT_DELAY_BETWEEN_POSTS` | API quota management |
| **TTS Settings** | `TTS_VOICE` | Audio narration voice selection |
| **Security** | `JWT_SECRET` | Authentication token encryption |
| **Analytics** | `ENABLE_ANALYTICS`, `ANALYTICS_DB_PATH` | Performance tracking |
| **File Upload** | `MAX_FILE_SIZE`, `UPLOAD_PATH` | Upload constraints |
| **Error Handling** | `RETRY_ATTEMPTS`, `RETRY_DELAY` | Failure recovery behavior |

For complete variable reference with descriptions and valid values, see [Environment Variables Reference](#2.2.1).

**Sources:** [.env.example:1-51]()

### config/credentials.json Structure

This file contains YouTube OAuth2 application credentials obtained from Google Cloud Console. The structure follows Google's OAuth2 client configuration format:

```json
{
  "installed": {
    "client_id": "your-client-id.apps.googleusercontent.com",
    "client_secret": "your-client-secret",
    "redirect_uris": ["http://localhost"],
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token"
  }
}
```

Obtaining these credentials requires setting up a Google Cloud Project and enabling the YouTube Data API v3. Detailed instructions are provided in [API Credentials Setup](#2.2.2).

**Sources:** [README.md:143-152]()

---

## Interactive Setup Wizard

The system includes an interactive setup wizard that guides you through configuration:

```bash
npm run setup
```

### Setup Wizard Flow

```mermaid
sequenceDiagram
    participant User
    participant Wizard as "setup.js<br/>Setup Wizard"
    participant EnvFile as ".env File"
    participant CredsFile as "credentials.json"
    participant Console as "Terminal Output"
    
    User->>Wizard: "npm run setup"
    
    Wizard->>Console: "Welcome to YouTube Automation Agent Setup"
    Wizard->>Console: "Checking existing configuration..."
    
    Wizard->>EnvFile: "Check if .env exists"
    EnvFile-->>Wizard: "File status"
    
    alt ".env missing"
        Wizard->>User: "Prompt: Copy .env.example to .env?"
        User->>Wizard: "Confirm"
        Wizard->>EnvFile: "Create .env from template"
    end
    
    Wizard->>User: "Select AI Provider:<br/>1. OpenAI (Recommended)<br/>2. Google Gemini (Free)<br/>3. Custom"
    User->>Wizard: "Selection: 1"
    
    Wizard->>User: "Enter OpenAI API Key:"
    User->>Wizard: "sk-..."
    Wizard->>EnvFile: "Set OPENAI_API_KEY"
    
    Wizard->>User: "Enter Channel Name:"
    User->>Wizard: "My Channel"
    Wizard->>EnvFile: "Set CHANNEL_NAME"
    
    Wizard->>User: "Enter Target Audience:"
    User->>Wizard: "Tech enthusiasts"
    Wizard->>EnvFile: "Set TARGET_AUDIENCE"
    
    Wizard->>User: "Configure Automation Schedule:<br/>Daily generation time?"
    User->>Wizard: "6:00 AM"
    Wizard->>EnvFile: "Set schedule preferences"
    
    Wizard->>CredsFile: "Check YouTube credentials"
    CredsFile-->>Wizard: "File status"
    
    alt "credentials.json missing"
        Wizard->>Console: "YouTube API Setup Instructions:<br/>1. Visit console.cloud.google.com<br/>2. Create project<br/>3. Enable YouTube Data API v3<br/>4. Create OAuth2 credentials<br/>5. Download and save to config/"
        Wizard->>User: "Press Enter when credentials.json is ready"
        User->>Wizard: "Enter"
    end
    
    Wizard->>Console: "Configuration complete!"
    Wizard->>Console: "Next step: Run 'node scripts/authenticate.js'"
```

The wizard automates the tedious parts of configuration while providing contextual help for external setup requirements (YouTube API, AI providers).

**Sources:** [README.md:111-119]()

---

## First Run: Starting the System

### System Startup Process

After configuration, start the system with:

```bash
npm start
```

This command launches the Node.js application which performs the following initialization sequence:

```mermaid
flowchart TD
    Start["npm start"] --> LoadEnv["Load Environment Variables<br/>from .env"]
    
    LoadEnv --> ValidateEnv{"Validate Required<br/>Variables"}
    ValidateEnv -->|"Missing"| ErrorEnv["Error: Missing configuration<br/>Exit with code 1"]
    ValidateEnv -->|"Valid"| LoadCreds
    
    LoadCreds["Load credentials.json"] --> ValidateCreds{"Validate<br/>OAuth2 Config"}
    ValidateCreds -->|"Invalid"| ErrorCreds["Error: Invalid YouTube credentials<br/>Exit with code 1"]
    ValidateCreds -->|"Valid"| InitDB
    
    InitDB["Initialize Database<br/>Create data/ directories"] --> InitFS["Initialize File System<br/>Create uploads/, temp/"]
    
    InitFS --> InitAgents["Initialize Agent System<br/>Load all 7 agents"]
    
    InitAgents --> InitExpress["Start Express Server<br/>PORT from .env (default: 3456)"]
    
    InitExpress --> RegisterRoutes["Register HTTP Routes<br/>/health, /generate, /schedule, /analytics"]
    
    RegisterRoutes --> StartScheduler["Start Background Scheduler<br/>Setup cron jobs"]
    
    StartScheduler --> ServerReady["Server Ready<br/>Log: 'Server listening on port 3456'"]
    
    ServerReady --> HealthCheck["Health Check Available<br/>GET http://localhost:3456/health"]
    
    ErrorEnv --> Exit["Application Terminated"]
    ErrorCreds --> Exit
```

**Sources:** [README.md:122-124](), [.env.example:8-10]()

### Verifying Successful Startup

Once started, verify the system is running correctly by checking the health endpoint:

```bash
# Check system health
curl http://localhost:3456/health
```

Expected response for a healthy system:

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "services": {
    "database": "connected",
    "youtube_auth": "authenticated",
    "ai_service": "available"
  },
  "agents": {
    "content_strategy": "ready",
    "script_writer": "ready",
    "thumbnail_designer": "ready",
    "seo_optimizer": "ready",
    "production_management": "ready",
    "publishing_scheduling": "ready",
    "analytics_optimization": "ready"
  }
}
```

If any service shows a status other than "connected", "authenticated", "available", or "ready", refer to [System Health and Diagnostics](#7.3) for troubleshooting.

**Sources:** [README.md:376-378]()

### Accessing the Web Dashboard

The web dashboard provides visual monitoring and control:

```bash
# Open in browser
http://localhost:3456
```

The dashboard serves static files from the `dashboard/` directory and provides:
- System status overview
- Upcoming content schedule
- Performance metrics
- Manual content generation controls

For detailed dashboard documentation, see [Web Dashboard Interface](#7.1).

**Sources:** [README.md:126-127]()

---

## Testing Your First Content Generation

After confirming the system is healthy, test content generation with a manual API request:

### Manual Content Generation Request

```bash
curl -X POST http://localhost:3456/generate \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Getting Started with Node.js",
    "style": "tutorial"
  }'
```

### Content Generation Pipeline Execution

```mermaid
sequenceDiagram
    participant API as "POST /generate<br/>Express Endpoint"
    participant CSA as "ContentStrategyAgent<br/>agents/content-strategy"
    participant SWA as "ScriptWriterAgent<br/>agents/script-writer"
    participant TDA as "ThumbnailDesignerAgent<br/>agents/thumbnail-designer"
    participant SEOA as "SEOOptimizerAgent<br/>agents/seo-optimizer"
    participant PMA as "ProductionManagementAgent<br/>agents/production-management"
    participant FS as "File System<br/>data/, uploads/"
    participant DB as "Database<br/>data/*.db"
    
    API->>CSA: "generateStrategy(topic, style)"
    Note over CSA: "Analyze trends<br/>Select optimal approach"
    CSA->>DB: "Store strategy"
    CSA-->>API: "strategy object"
    
    API->>SWA: "generateScript(strategy)"
    Note over SWA: "Generate hook, intro, main, CTA<br/>Estimate duration"
    SWA->>DB: "Store script"
    SWA-->>API: "script object"
    
    par "Parallel Asset Generation"
        API->>TDA: "generateThumbnail(script)"
        Note over TDA: "Create concept<br/>Generate image<br/>Add text overlay"
        TDA->>FS: "Save thumbnail to uploads/"
        TDA-->>API: "thumbnail path"
    and
        API->>SEOA: "optimizeSEO(script, strategy)"
        Note over SEOA: "Optimize title<br/>Generate description<br/>Research tags"
        SEOA->>DB: "Store SEO metadata"
        SEOA-->>API: "seo metadata"
    end
    
    API->>PMA: "assembleProduction(script, thumbnail, seo)"
    Note over PMA: "Generate audio (TTS)<br/>Create video assets<br/>Generate captions<br/>Assemble final video"
    PMA->>FS: "Save video to data/videos/"
    PMA->>FS: "Save audio to data/audio/"
    PMA->>DB: "Store production manifest"
    PMA-->>API: "productionData"
    
    API-->>API: "Add to publish queue<br/>Schedule for upload"
    API->>DB: "Store in queue"
    
    API-->>API: "Return generation ID"
```

**Sources:** [README.md:199-209](), [README.md:226-230]()

### Expected Output

The API returns a generation ID and status:

```json
{
  "generationId": "gen_20240115_103045_abc123",
  "status": "queued_for_publishing",
  "estimatedPublishTime": "2024-01-15T18:00:00.000Z",
  "assets": {
    "script": "data/scripts/gen_20240115_103045_abc123.json",
    "video": "data/videos/gen_20240115_103045_abc123.mp4",
    "thumbnail": "uploads/thumbnails/gen_20240115_103045_abc123.png",
    "audio": "data/audio/gen_20240115_103045_abc123.mp3"
  },
  "metadata": {
    "title": "Getting Started with Node.js: Complete Tutorial for Beginners",
    "duration": 542,
    "fileSize": 45678901
  }
}
```

The generated content is now queued for publishing. The background scheduler (running every 15 minutes) will process the queue and upload to YouTube when the optimal publish time arrives.

**Sources:** [README.md:214-222]()

---

## Directory Structure After First Run

After successful content generation, the file system contains the following structure:

```
youtube-automation-agent/
├── config/
│   ├── credentials.json          # Your OAuth2 credentials (not in git)
│   └── tokens.json                # Generated auth tokens (not in git)
├── data/
│   ├── production/                # Production metadata
│   │   └── gen_20240115_103045_abc123.json
│   ├── assets/                    # Visual assets
│   ├── videos/                    # Final videos
│   │   └── gen_20240115_103045_abc123.mp4
│   ├── audio/                     # Narration files
│   │   └── gen_20240115_103045_abc123.mp3
│   ├── scripts/                   # Generated scripts
│   │   └── gen_20240115_103045_abc123.json
│   └── analytics.db               # Analytics database
├── uploads/
│   └── thumbnails/                # Generated thumbnails
│       └── gen_20240115_103045_abc123.png
├── temp/                          # Temporary processing files
└── logs/                          # Application logs
    └── application.log
```

Files in `data/`, `uploads/`, `temp/`, `logs/`, and `config/*.json` (except examples) are excluded from version control per [.gitignore:8-81]().

**Sources:** [.gitignore:1-81](), [README.md:291-302]()

---

## Automated Operation Schedule

Once successfully started, the system runs the following automated tasks:

| Time | Task | Agent(s) Involved | Description |
|------|------|-------------------|-------------|
| **6:00 AM** | Content Generation | All agents | Full pipeline execution: strategy → script → thumbnail → SEO → production |
| **9:00 AM** | Analytics Collection | Analytics Optimization Agent | Fetch performance data from YouTube Analytics API |
| **10:00 PM** | Optimization Tasks | Analytics Optimization Agent, Content Strategy Agent | Analyze performance, update strategy based on insights |
| **Every 15 min** | Publish Queue Processing | Publishing Scheduling Agent | Check queue, upload videos when scheduled time arrives |
| **Weekly** | Strategy Review | Content Strategy Agent | Comprehensive performance analysis, strategy refinement |

These schedules can be customized via configuration. For details on scheduling customization, see [Scheduling and Automation](#8.2).

**Sources:** [README.md:214-222]()

---

## Next Steps

Now that your system is installed and operational, proceed with:

1. **Detailed Configuration**: See [Configuration](#2.2) for comprehensive configuration options
2. **YouTube Setup**: Complete OAuth2 authentication in [YouTube Authentication](#2.3)
3. **Understanding Agents**: Learn how each agent works in [Agent System](#3)
4. **API Integration**: Configure external services in [External Integrations](#5)
5. **Monitoring**: Set up dashboard monitoring in [Dashboard and Monitoring](#7)

For troubleshooting common setup issues, refer to [Troubleshooting Guide](#10).

**Sources:** [README.md:1-430]()

---

