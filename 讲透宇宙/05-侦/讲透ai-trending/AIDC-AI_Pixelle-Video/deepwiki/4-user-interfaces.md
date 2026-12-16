<!-- source: DeepWiki mcp.deepwiki.com · repo AIDC-AI/Pixelle-Video · page 4 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/app.py](api/app.py)
- [api/routers/__init__.py](api/routers/__init__.py)
- [api/routers/files.py](api/routers/files.py)
- [api/routers/frame.py](api/routers/frame.py)
- [api/routers/resources.py](api/routers/resources.py)
- [api/routers/video.py](api/routers/video.py)
- [api/schemas/frame.py](api/schemas/frame.py)
- [api/schemas/resources.py](api/schemas/resources.py)
- [api/schemas/tts.py](api/schemas/tts.py)
- [api/schemas/video.py](api/schemas/video.py)
- [pixelle_video/utils/template_util.py](pixelle_video/utils/template_util.py)
- [web/app.py](web/app.py)
- [web/i18n/locales/en_US.json](web/i18n/locales/en_US.json)
- [web/i18n/locales/zh_CN.json](web/i18n/locales/zh_CN.json)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Pixelle-Video's three user-facing interfaces: the Streamlit Web UI, FastAPI REST API, and CLI tools. Each interface provides access to the same core video generation capabilities through different interaction patterns optimized for different use cases.

For detailed information about the underlying pipeline architecture, see [Video Generation Pipelines](#3.3). For API endpoint reference documentation, see [REST API Reference](#8.2). For configuration details, see [Configuration Management](#5.1).

---

## Interface Architecture Overview

Pixelle-Video provides three distinct interfaces that all converge on the `PixelleVideoCore` orchestration layer:

### Interface Overview Diagram

```mermaid
graph TB
    subgraph "User Access Points"
        Browser["Web Browser<br/>http://localhost:8501"]
        HTTPClient["HTTP Client<br/>curl, Postman, SDK"]
        Terminal["Terminal<br/>Command Line"]
    end
    
    subgraph "Interface Layer"
        WebUI["Streamlit Web UI<br/>web/app.py<br/>Multi-page app"]
        FastAPI["FastAPI REST API<br/>api/app.py<br/>OpenAPI docs"]
        CLI["CLI Tools<br/>pixelle-video/pvideo"]
    end
    
    subgraph "Request Processing"
        WebState["st.session_state<br/>Per-session PixelleVideoCore<br/>Config hot-reload"]
        APIRouters["API Routers<br/>health, llm, tts, image<br/>video, tasks, resources"]
        CLIParser["Argument Parser<br/>Pipeline selection"]
    end
    
    subgraph "Core Orchestration"
        CoreWeb["PixelleVideoCore<br/>Per-session instance"]
        CoreAPI["PixelleVideoCore<br/>Singleton instance"]
        CoreCLI["PixelleVideoCore<br/>Per-command instance"]
    end
    
    subgraph "Shared Services"
        ComfyKit["ComfyKit<br/>Shared instance"]
        LLMService["LLMService"]
        TTSService["TTSService"]
        MediaService["MediaService"]
    end
    
    Browser --> WebUI
    HTTPClient --> FastAPI
    Terminal --> CLI
    
    WebUI --> WebState
    FastAPI --> APIRouters
    CLI --> CLIParser
    
    WebState --> CoreWeb
    APIRouters --> CoreAPI
    CLIParser --> CoreCLI
    
    CoreWeb --> ComfyKit
    CoreAPI --> ComfyKit
    CoreCLI --> ComfyKit
    
    CoreWeb --> LLMService
    CoreWeb --> TTSService
    CoreWeb --> MediaService
    
    CoreAPI --> LLMService
    CoreAPI --> TTSService
    CoreAPI --> MediaService
    
    CoreCLI --> LLMService
    CoreCLI --> TTSService
    CoreCLI --> MediaService
```

**Sources:** [web/app.py:1-63](), [api/app.py:1-191]()

### Interface Characteristics

| Feature | Web UI | REST API | CLI |
|---------|--------|----------|-----|
| **Entry Point** | `web/app.py` | `api/app.py` | `pixelle-video/pvideo` |
| **Framework** | Streamlit | FastAPI | argparse |
| **Port** | 8501 | 8000 | N/A |
| **Core Instance** | Per-session | Singleton | Per-command |
| **Use Case** | Interactive creation | Integration/automation | Scripting/batch |
| **Authentication** | None | Optional | None |
| **Progress Updates** | Reactive components | SSE/Polling | stdout |
| **Documentation** | Built-in UI | OpenAPI/Swagger | `--help` |

**Sources:** [web/app.py:32-37](), [api/app.py:82-109]()

---

## Web UI (Streamlit)

The Streamlit Web UI provides an interactive, visual interface for video generation with real-time configuration and preview capabilities. For comprehensive details, see [Web UI](#4.1).

### Web UI Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        AppPy["web/app.py<br/>st.set_page_config()"]
    end
    
    subgraph "Navigation System"
        StNav["st.navigation()<br/>Multi-page app"]
        HomePage["pages/1_🎬_Home.py<br/>Default page"]
        HistoryPage["pages/2_📚_History.py<br/>Task history"]
    end
    
    subgraph "Session Management"
        SessionState["st.session_state<br/>Per-user state"]
        Language["language<br/>i18n selection"]
        ConfigCache["config_cache<br/>Hot-reload detection"]
        CoreInstance["pixelle_video_core<br/>Lazy-initialized"]
    end
    
    subgraph "Home Page Components"
        PipelineSelector["Pipeline Selector<br/>quick_create/custom_media"]
        ConfigSidebar["Configuration Sidebar<br/>LLM, ComfyUI, TTS"]
        InputArea["Input Area<br/>Topic/Script/Assets"]
        GenerateBtn["Generate Button<br/>Triggers pipeline"]
        ProgressUI["Progress Display<br/>Real-time updates"]
        VideoPreview["Video Preview<br/>Player + metadata"]
    end
    
    subgraph "History Page Components"
        TaskFilter["Filter Controls<br/>Status, sort, pagination"]
        TaskCards["Task Cards<br/>Grid view"]
        TaskDetail["Detail Modal<br/>Storyboard view"]
        Actions["Actions<br/>Download, duplicate, delete"]
    end
    
    subgraph "I18n System"
        LocaleFiles["i18n/locales/<br/>en_US.json, zh_CN.json"]
        Translator["Translation Helper<br/>Key lookup"]
    end
    
    AppPy --> StNav
    StNav --> HomePage
    StNav --> HistoryPage
    
    HomePage --> SessionState
    HistoryPage --> SessionState
    
    SessionState --> Language
    SessionState --> ConfigCache
    SessionState --> CoreInstance
    
    HomePage --> PipelineSelector
    HomePage --> ConfigSidebar
    HomePage --> InputArea
    HomePage --> GenerateBtn
    HomePage --> ProgressUI
    HomePage --> VideoPreview
    
    HistoryPage --> TaskFilter
    HistoryPage --> TaskCards
    HistoryPage --> TaskDetail
    HistoryPage --> Actions
    
    Language --> LocaleFiles
    LocaleFiles --> Translator
    Translator --> HomePage
    Translator --> HistoryPage
```

**Sources:** [web/app.py:40-59](), [web/i18n/locales/en_US.json:1-388](), [web/i18n/locales/zh_CN.json:1-388]()

### Key Features

#### Multi-Page Navigation

The Web UI uses Streamlit's `st.navigation()` to define multiple pages:

- **Home Page** (`1_🎬_Home.py`): Primary video generation interface
- **History Page** (`2_📚_History.py`): Task browsing and management

```python
# web/app.py:43-57
home_page = st.Page(
    "pages/1_🎬_Home.py",
    title="Home",
    icon="🎬",
    default=True
)

history_page = st.Page(
    "pages/2_📚_History.py",
    title="History",
    icon="📚"
)

pg = st.navigation([home_page, history_page])
pg.run()
```

**Sources:** [web/app.py:43-57]()

#### Pipeline Selection

The Web UI supports two video generation modes, configurable via the UI.
For details on these pipelines, see [Video Generation Pipelines](#3.3).

Translation keys show the UI labels:
- `pipeline.quick_create.name`: "Quick Create" [web/i18n/locales/en_US.json:343]()
- `pipeline.quick_create.description`: "Input an idea, AI completes the entire video for you" [web/i18n/locales/en_US.json:344]()
- `pipeline.custom_media.name`: "Custom Media" [web/i18n/locales/en_US.json:345]()
- `pipeline.custom_media.description`: "Use your own photos/videos, AI adds narration and voiceover" [web/i18n/locales/en_US.json:346]()

**Sources:** [web/i18n/locales/en_US.json:343-346]()

#### Configuration Interface

The Web UI provides interactive configuration for various aspects of video generation. For details, see [Web UI](#4.1).

| Section | Translation Keys | Purpose |
|---------|-----------------|---------|
| **LLM Settings** | `settings.llm.*` | API key, base URL, model selection |
| **ComfyUI** | `settings.comfyui.*` | Local/cloud service configuration |
| **TTS** | `tts.*` | Voice selection, workflow, speed, mode |
| **Media Generation** | `style.*`, `image.*`, `video.*` | Workflow selection, prompt prefix |
| **Template** | `template.*` | Size, type (static/image/video) |
| **BGM** | `bgm.*` | Background music selection, volume |

**Sources:** [web/i18n/locales/en_US.json:173-239]()

#### Batch Generation Mode

The Web UI includes a batch generation feature for creating multiple videos. For details, see [Web UI](#4.1).

```
batch.mode_label: "🔢 Batch Generation Mode"
batch.topics_label: "Batch Topics (one per line)"
batch.generate_button: "🚀 Batch Generate {count} Videos"
```

**Sources:** [web/i18n/locales/en_US.json:300-343]()

#### Internationalization (i18n)

The Web UI supports multiple languages through JSON locale files.

**Locale File Structure:**
```json
{
  "language_name": "English",
  "t": {
    "app.title": "⚡ Pixelle-Video - AI Auto Short Video Engine",
    "section.content_input": "📝 Video Script",
    "btn.generate": "🎬 Generate Video",
    ...
  }
}
```

Supported languages:
- `en_US.json`: English [web/i18n/locales/en_US.json:1-10]()
- `zh_CN.json`: Simplified Chinese [web/i18n/locales/zh_CN.json:1-10]()

**Sources:** [web/i18n/locales/en_US.json:1-10](), [web/i18n/locales/zh_CN.json:1-10]()

#### Session State Management

The Web UI uses `st.session_state` for:

1. **Language selection**: User-selected language persisted across navigation
2. **Configuration cache**: Tracks config file modifications for hot-reload
3. **PixelleVideoCore instance**: Lazy-initialized per-session core with service sharing
4. **Form state**: Preserves user inputs during navigation

**Sources:** [web/app.py:1-63]()

#### Progress Updates

The Web UI displays real-time progress using Streamlit's reactive components.

```
progress.generating_title: "Generating title..."
progress.generating_narrations: "Generating narrations..."
progress.frame_step: "Frame {current}/{total} - Step {step}/4: {action}"
progress.step_audio: "Generating audio"
progress.step_image: "Generating image"
progress.step_compose: "Composing frame"
progress.concatenating: "Concatenating video..."
```

**Sources:** [web/i18n/locales/en_US.json:145-161]()

### History Management

The History page provides comprehensive task browsing. For details, see [Web UI](#4.1).

**Sources:** [web/i18n/locales/en_US.json:243-299]()

---

## REST API (FastAPI)

The REST API provides programmatic access to all video generation capabilities through OpenAPI-compliant HTTP endpoints. For comprehensive details, see [REST API](#4.2).

### API Architecture

```mermaid
graph TB
    subgraph "FastAPI Application"
        AppModule["api/app.py<br/>FastAPI() instance"]
        Lifespan["lifespan()<br/>Startup/shutdown"]
        CORSMiddleware["CORSMiddleware<br/>Cross-origin support"]
    end
    
    subgraph "Router Modules"
        HealthRouter["api/routers/health.py<br/>GET /health"]
        LLMRouter["api/routers/llm.py<br/>/api/llm/*"]
        TTSRouter["api/routers/tts.py<br/>/api/tts/*"]
        ImageRouter["api/routers/image.py<br/>/api/image/*"]
        ContentRouter["api/routers/content.py<br/>/api/content/*"]
        VideoRouter["api/routers/video.py<br/>/api/video/*"]
        TasksRouter["api/routers/tasks.py<br/>/api/tasks/*"]
        FilesRouter["api/routers/files.py<br/>/api/files/*"]
        ResourcesRouter["api/routers/resources.py<br/>/api/resources/*"]
        FrameRouter["api/routers/frame.py<br/>/api/frame/*"]
    end
    
    subgraph "Dependencies"
        PixelleVideoDep["get_pixelle_video()<br/>Singleton core"]
        TaskManager["task_manager<br/>Background task queue"]
    end
    
    subgraph "Schema Modules"
        TTSSchemas["api/schemas/tts.py<br/>Request/Response models"]
        FrameSchemas["api/schemas/frame.py<br/>FrameRenderRequest"]
        ResourceSchemas["api/schemas/resources.py<br/>WorkflowInfo, TemplateInfo"]
    end
    
    AppModule --> Lifespan
    AppModule --> CORSMiddleware
    
    AppModule --> HealthRouter
    AppModule --> LLMRouter
    AppModule --> TTSRouter
    AppModule --> ImageRouter
    AppModule --> ContentRouter
    AppModule --> VideoRouter
    AppModule --> TasksRouter
    AppModule --> FilesRouter
    AppModule --> ResourcesRouter
    AppModule --> FrameRouter
    
    LLMRouter --> PixelleVideoDep
    TTSRouter --> PixelleVideoDep
    ImageRouter --> PixelleVideoDep
    ContentRouter --> PixelleVideoDep
    VideoRouter --> PixelleVideoDep
    
    TasksRouter --> TaskManager
    VideoRouter --> TaskManager
    
    TTSRouter --> TTSSchemas
    FrameRouter --> FrameSchemas
    ResourcesRouter --> ResourceSchemas
```

**Sources:** [api/app.py:1-191](), [api/routers/__init__.py:1-40]()

### Endpoint Categories

#### 1. Health Check

**Endpoint:** `GET /health`

No prefix, provides system status information.

**Sources:** [api/app.py:124](), [api/routers/__init__.py:17]()

#### 2. LLM Service

**Prefix:** `/api/llm`

Endpoints for large language model operations:
- Content generation
- Title generation
- Prompt generation

**Sources:** [api/app.py:127](), [api/routers/__init__.py:18]()

#### 3. TTS Service

**Prefix:** `/api/tts`

Text-to-speech synthesis endpoints.

**Example Request Schema:**
```json
{
  "text": "Hello, welcome to Pixelle-Video!",
  "workflow": "runninghub/tts_edge.json",
  "ref_audio": null
}
```
**Sources:** [api/schemas/tts.py:21-45]()

**Example Response Schema:**
```json
{
  "success": true,
  "message": "Success",
  "audio_path": "output/abc123/audio_0.wav",
  "duration": 3.5
}
```
**Sources:** [api/schemas/tts.py:48-53]()

**Sources:** [api/app.py:128](), [api/schemas/tts.py:21-53]()

#### 4. Image Service

**Prefix:** `/api/image`

AI image generation endpoints using ComfyUI workflows.

**Sources:** [api/app.py:129](), [api/routers/__init__.py:20]()

#### 5. Content Service

**Prefix:** `/api/content`

Automated content generation:
- Narration generation from topics
- Script splitting
- Image prompt generation

**Sources:** [api/app.py:130](), [api/routers/__init__.py:21]()

#### 6. Video Service

**Prefix:** `/api/video`

End-to-end video generation with two modes:

**Synchronous Mode:** `/api/video/generate/sync`
- For small videos (< 30s)
- Blocks until completion
- Returns video result immediately

**Asynchronous Mode:** `/api/video/generate/async`
- For large videos
- Returns task ID immediately
- Poll `/api/tasks/{task_id}` for status

The request body for both synchronous and asynchronous video generation is defined by the `VideoGenerateRequest` schema [api/schemas/video.py:21-85]().

**Sources:** [api/app.py:95-102](), [api/app.py:131](), [api/schemas/video.py:21-85]()

#### 7. Tasks Service

**Prefix:** `/api/tasks`

Background task management:
- Task status queries
- Task listing/filtering
- Task cancellation
- History retrieval

**Sources:** [api/app.py:132](), [api/routers/__init__.py:23]()

#### 8. Files Service

**Prefix:** `/api/files`

File serving for generated content and resources.

**Allowed Directories:**
- `output/` - Generated videos, images, audio
- `workflows/` - ComfyUI workflow JSON files
- `templates/` - HTML templates
- `bgm/` - Background music
- `data/bgm/` - Custom background music
- `data/templates/` - Custom templates
- `resources/` - Other resources

**Example Endpoint:** `GET /api/files/output/abc123/final.mp4`

**Sources:** [api/routers/files.py:27-128]()

#### 9. Resources Service

**Prefix:** `/api/resources`

Resource discovery endpoints:

| Endpoint | Purpose | Response Model |
|----------|---------|----------------|
| `GET /resources/workflows/tts` | List TTS workflows | `WorkflowListResponse` |
| `GET /resources/workflows/media` | List image/video workflows | `WorkflowListResponse` |
| `GET /resources/templates` | List HTML templates | `TemplateListResponse` |
| `GET /resources/bgm` | List background music | `BGMListResponse` |

**WorkflowInfo Schema:**
```python
class WorkflowInfo(BaseModel):
    name: str              # Filename
    display_name: str      # With source info
    source: str            # "runninghub" or "selfhost"
    path: str              # Full path
    key: str               # source/name
    workflow_id: Optional[str]  # RunningHub ID
```
**Sources:** [api/schemas/resources.py:21-30]()

**TemplateInfo Schema:**
```python
class TemplateInfo(BaseModel):
    name: str              # Filename
    display_name: str
    size: str              # "1080x1920"
    width: int
    height: int
    orientation: str       # "portrait"/"landscape"/"square"
    path: str              # "1080x1920/default.html"
    key: str
```
**Sources:** [api/schemas/resources.py:43-53]()

**Sources:** [api/routers/resources.py:38-269](), [api/schemas/resources.py:21-69]()

#### 10. Frame Service

**Prefix:** `/api/frame`

Template preview and frame rendering.

**Endpoint:** `POST /api/frame/render`

**Request Schema:**
```python
class FrameRenderRequest(BaseModel):
    template: str              # "1080x1920/default.html"
    title: Optional[str]
    text: str
    image: Optional[str]       # Path or URL
```
**Sources:** [api/schemas/frame.py:21-39]()

**Response Schema:**
```python
class FrameRenderResponse(BaseModel):
    success: bool = True
    message: str = "Success"
    frame_path: str            # Generated PNG path
    width: int
    height: int
```
**Sources:** [api/schemas/frame.py:42-49]()

**Implementation Flow:**
1. Resolve template path using `resolve_template_path()` [pixelle_video/utils/template_util.py:163]()
2. Parse template size using `parse_template_size()` [pixelle_video/utils/template_util.py:33]()
3. Create `HTMLFrameGenerator` instance [pixelle_video/services/frame_html.py:28]()
4. Call `generate_frame()` with parameters [pixelle_video/services/frame_html.py:100]()
5. Return generated frame path and dimensions

**Sources:** [api/routers/frame.py:28-84](), [api/schemas/frame.py:21-49]()

### API Configuration

The API uses `api/config.py` for configuration:

```python
class APIConfig:
    api_prefix: str = "/api"
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    openapi_url: str = "/openapi.json"
    cors_enabled: bool = True
    cors_origins: List[str] = ["*"]
```

**Sources:** [api/app.py:41]()

### Lifecycle Management

The API uses FastAPI's `lifespan` context manager for startup/shutdown:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Pixelle-Video API...")
    await task_manager.start()
    logger.info("✅ Pixelle-Video API started successfully\n")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Pixelle-Video API...")
    await task_manager.stop()
    await shutdown_pixelle_video()
    logger.info("✅ Pixelle-Video API shutdown complete")
```

**Sources:** [api/app.py:60-78]()

### CORS Support

The API includes CORS middleware for cross-origin requests:

```python
if api_config.cors_enabled:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=api_config.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
```

**Sources:** [api/app.py:112-120]()

### OpenAPI Documentation

The API provides interactive documentation at:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **OpenAPI JSON:** `http://localhost:8000/openapi.json`

**Sources:** [api/app.py:105-107](), [api/app.py:172-179]()

---

## CLI Tools

The CLI provides command-line access to video generation pipelines for scripting and automation. For comprehensive details, see [CLI Tools](#4.3).

### CLI Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        PVideo["pixelle-video/pvideo<br/>Command dispatcher"]
    end
    
    subgraph "Command Parser"
        ArgParser["argparse.ArgumentParser<br/>Command-line parsing"]
        Subparsers["Subparsers<br/>Pipeline selection"]
    end
    
    subgraph "Pipeline Commands"
        Standard["standard<br/>Topic/script to video"]
        AssetBased["asset-based<br/>User media to video"]
        Custom["custom<br/>Advanced workflows"]
    end
    
    subgraph "Core Integration"
        CoreInstance["PixelleVideoCore()<br/>Per-command instance"]
        PipelineRegistry["PipelineRegistry<br/>Pipeline lookup"]
    end
    
    subgraph "Output"
        Stdout["stdout<br/>Progress updates"]
        VideoFile["Video file<br/>output/task_id/final.mp4"]
    end
    
    PVideo --> ArgParser
    ArgParser --> Subparsers
    
    Subparsers --> Standard
    Subparsers --> AssetBased
    Subparsers --> Custom
    
    Standard --> CoreInstance
    AssetBased --> CoreInstance
    Custom --> CoreInstance
    
    CoreInstance --> PipelineRegistry
    
    Standard --> Stdout
    Standard --> VideoFile
    
    AssetBased --> Stdout
    AssetBased --> VideoFile
```

### CLI Features

1. **Direct pipeline execution**: No server required
2. **Scripting support**: Exit codes and stdout parsing
3. **Configuration override**: Command-line arguments override config.yaml
4. **Progress to stdout**: Real-time progress updates printed to console
5. **Batch processing**: Loop over multiple inputs in shell scripts

---

## Interface Comparison and Use Cases

### When to Use Each Interface

#### Web UI
**Best for:**
- Interactive video creation
- Experimenting with templates and workflows
- Previewing configurations before generation
- Browsing and managing video history
- Non-technical users

**Advantages:**
- Visual feedback
- Real-time configuration validation
- No coding required
- Built-in preview and playback

**Limitations:**
- Requires browser
- Single-user sessions
- Manual operation

**Sources:** [web/app.py:1-63]()

#### REST API
**Best for:**
- Application integration
- Automated workflows
- Multi-user systems
- Remote video generation
- Custom UI development

**Advantages:**
- Language-agnostic
- Asynchronous task support
- Scalable (singleton core)
- Standard HTTP/JSON
- OpenAPI documentation

**Limitations:**
- Requires API client
- Network overhead
- No built-in UI

**Sources:** [api/app.py:1-191]()

#### CLI
**Best for:**
- Shell scripting
- Batch processing
- CI/CD pipelines
- Server-side automation
- Quick one-off generations

**Advantages:**
- No server required
- Scriptable
- Direct execution
- Standard streams (stdin/stdout)

**Limitations:**
- No interactive features
- Limited progress visibility
- No UI

### Feature Matrix

| Feature | Web UI | REST API | CLI |
|---------|--------|----------|-----|
| **Interactive Configuration** | ✅ | ❌ | ❌ |
| **Template Preview** | ✅ | ✅ (via `/api/frame/render`) | ❌ |
| **Workflow Discovery** | ✅ | ✅ (via `/api/resources/*`) | ❌ |
| **History Browsing** | ✅ | ✅ (via `/api/tasks/*`) | ❌ |
| **Batch Generation** | ✅ | ✅ (via async endpoints) | ✅ (shell loops) |
| **Real-time Progress** | ✅ | ⚠️ (polling/SSE) | ⚠️ (stdout) |
| **Video Preview** | ✅ | ❌ (download only) | ❌ |
| **Multi-language UI** | ✅ | ❌ | ❌ |
| **Programmatic Access** | ❌ | ✅ | ✅ |
| **Remote Access** | ✅ | ✅ | ❌ |
| **Authentication** | ❌ | Optional | ❌ |
| **API Documentation** | Built-in UI | OpenAPI/Swagger | `--help` |

**Sources:** [web/app.py:1-63](), [api/app.py:1-191]()

---

## Starting the Interfaces

### Web UI

**Windows:**
```batch
start_web.bat
```

**Linux/macOS:**
```bash
./start_web.sh
```

**Manual:**
```bash
uv run streamlit run web/app.py
```

The Web UI will be available at `http://localhost:8501`.

**Sources:** [web/app.py:1-63]()

### REST API

**Start command:**
```bash
uv run python api/app.py
```

**With custom settings:**
```bash
uv run python api/app.py --host 0.0.0.0 --port 8080 --reload
```

**Command-line arguments:**
- `--host`: Host to bind to (default: `0.0.0.0`)
- `--port`: Port to bind to (default: `8000`)
- `--reload`: Enable auto-reload for development

The API will be available at `http://localhost:8000`.

**Sources:** [api/app.py:160-190]()

### CLI

**Usage:**
```bash
pixelle-video standard --topic "How to build passive income" --n-scenes 5
pixelle-video asset-based --assets image1.jpg image2.jpg --intent "Promote product"
```

---

## Data Flow Across Interfaces

### Request Processing Flow

```mermaid
graph LR
    subgraph "User Input"
        WebForm["Web Form<br/>Streamlit widgets"]
        HTTPRequest["HTTP Request<br/>JSON payload"]
        CLIArgs["CLI Arguments<br/>argparse"]
    end
    
    subgraph "Interface Layer"
        WebHandler["Web Handler<br/>Button callback"]
        APIHandler["API Handler<br/>FastAPI route"]
        CLIHandler["CLI Handler<br/>Command function"]
    end
    
    subgraph "Core Processing"
        Core["PixelleVideoCore<br/>Unified orchestration"]
        Pipeline["VideoPipeline<br/>StandardPipeline/AssetBasedPipeline"]
    end
    
    subgraph "Output Generation"
        TaskDir["Task Directory<br/>output/task_id/"]
        FinalVideo["final.mp4"]
        Metadata["metadata.json"]
    end
    
    subgraph "Response Delivery"
        WebUI["Streamlit UI<br/>Video player + info"]
        APIResponse["JSON Response<br/>VideoGenerationResult"]
        CLIOutput["stdout<br/>File path"]
    end
    
    WebForm --> WebHandler
    HTTPRequest --> APIHandler
    CLIArgs --> CLIHandler
    
    WebHandler --> Core
    APIHandler --> Core
    CLIHandler --> Core
    
    Core --> Pipeline
    Pipeline --> TaskDir
    
    TaskDir --> FinalVideo
    TaskDir --> Metadata
    
    FinalVideo --> WebUI
    FinalVideo --> APIResponse
    FinalVideo --> CLIOutput
```

**Sources:** [web/app.py:1-63](), [api/app.py:1-191]()

### Progress Update Flow

```mermaid
graph LR
    subgraph "Pipeline Execution"
        Pipeline["StandardPipeline<br/>execute()"]
        ProgressCallback["progress_callback()<br/>ProgressEvent"]
    end
    
    subgraph "Interface Handlers"
        WebProgress["Web UI Handler<br/>st.progress() + st.status()"]
        APIProgress["API Handler<br/>task_manager.update()"]
        CLIProgress["CLI Handler<br/>print() to stdout"]
    end
    
    subgraph "User Display"
        Browser["Browser Display<br/>Progress bar + status"]
        PollingClient["API Client<br/>GET /api/tasks/id"]
        Terminal["Terminal Output<br/>Text stream"]
    end
    
    Pipeline --> ProgressCallback
    
    ProgressCallback --> WebProgress
    ProgressCallback --> APIProgress
    ProgressCallback --> CLIProgress
    
    WebProgress --> Browser
    APIProgress --> PollingClient
    CLIProgress --> Terminal
```

---

## Summary

Pixelle-Video provides three complementary interfaces optimized for different use cases:

1. **Web UI**: Interactive, visual interface for content creators
2. **REST API**: Programmatic access for integrations and automation
3. **CLI**: Direct execution for scripting and batch processing

All interfaces share the same core architecture and capabilities, ensuring consistent behavior while optimizing for their specific interaction patterns. The choice of interface depends on the user's technical expertise, integration requirements, and workflow preferences.

For detailed API endpoint documentation, see [REST API Reference](#8.2). For deployment instructions, see [Deployment](#6).

---

