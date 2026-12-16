<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 7 JianyingPro Integration · fetched 2026-11-12 -->

# JianyingPro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/config/settings/development.py
- backend/core/services/jianying_draft_service.py
- [backend/core/utils/jianying copy.py](backend/core/utils/jianying copy.py)
- backend/core/utils/jianying.py
- pyproject.toml

</details>



## Purpose and Scope

This document provides an overview of the AI Story platform's integration with **JianyingPro** (剪映专业版), a professional video editing application. After the five-stage video generation pipeline completes, the system can export project data to JianyingPro's native draft format, enabling content creators to perform final video editing, add transitions, apply effects, and export the finished video.

This page covers the integration architecture, data flow, and configuration. For detailed implementation information, see:
- [JianyingDraftGenerator Service](#7.1) - Core service class and methods
- [pyJianYingDraft Library Usage](#7.2) - External library integration details
- [Draft Generation Workflow](#7.3) - End-to-end workflow including API endpoints and Celery tasks

For information about the video generation pipeline stages that produce the data exported to JianyingPro, see [Video Generation Pipeline](#2.2) and [Image-to-Video Stage Processor](#5.3).

---

## Integration Overview

The JianyingPro integration serves as the **output layer** of the AI Story platform, converting AI-generated video components into an editable video project format. This allows users to leverage JianyingPro's professional editing capabilities for final production work.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `JianyingDraftGenerator` | [backend/core/services/jianying_draft_service.py:19-358]() | Service class that orchestrates draft creation |
| `pyJianYingDraft` library | External dependency | Third-party library for JianyingPro draft file manipulation |
| `JIANYING_DRAFT_FOLDER` | [backend/config/settings/development.py:37]() | Configuration setting for draft output directory |
| Draft files | File system | Generated JianyingPro project files |

### System Integration Point

```mermaid
graph TB
    subgraph "Video Generation Pipeline"
        Stage1["Stage 1: Rewrite<br/>(LLMStageProcessor)"]
        Stage2["Stage 2: Storyboard<br/>(LLMStageProcessor)"]
        Stage3["Stage 3: Image Generation<br/>(Text2ImageStageProcessor)"]
        Stage4["Stage 4: Camera Movement<br/>(LLMStageProcessor)"]
        Stage5["Stage 5: Video Generation<br/>(Image2VideoStageProcessor)"]
        
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> Stage4
        Stage4 --> Stage5
    end
    
    subgraph "Output Layer"
        ProjectComplete["Project Status:<br/>all stages completed"]
        ExportAPI["API Endpoint:<br/>POST /api/projects/{id}/generate_jianying_draft"]
        DraftService["JianyingDraftGenerator<br/>.generate_from_project_data()"]
        PyLib["pyJianYingDraft<br/>Library"]
        DraftFolder["Draft Files:<br/>JIANYING_DRAFT_FOLDER"]
        JY["JianyingPro Application"]
        
        Stage5 --> ProjectComplete
        ProjectComplete --> ExportAPI
        ExportAPI --> DraftService
        DraftService --> PyLib
        PyLib --> DraftFolder
        DraftFolder --> JY
    end
    
    subgraph "Data Sources"
        VideoStage["ProjectStage Model<br/>stage_type: video_generation"]
        VideoFiles["Storage: /storage/video/<br/>Generated MP4 files"]
        
        VideoStage --> DraftService
        VideoFiles --> DraftService
    end
```

**Sources:** [backend/core/services/jianying_draft_service.py:19-358](), Diagram 8 from system architecture overview

---

## Draft Export Workflow

The draft export process transforms completed project data into a JianyingPro-compatible project structure. This workflow executes after all five pipeline stages complete successfully.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User as "User/Frontend"
    participant API as "ProjectViewSet<br/>generate_jianying_draft"
    participant Service as "JianyingDraftGenerator"
    participant DB as "Database<br/>(ProjectStage)"
    participant FS as "File System<br/>(video files)"
    participant PyLib as "pyJianYingDraft"
    participant Output as "Draft Folder"
    
    User->>API: POST /api/projects/{id}/generate_jianying_draft
    API->>DB: Fetch project.video_generation stage
    DB-->>API: ProjectStage.output_data
    
    API->>Service: generate_from_project_data(project_name, scenes)
    
    Service->>Service: Extract video_files[] and subtitles[]
    Service->>FS: Resolve video file paths
    FS-->>Service: Absolute file paths
    
    Service->>Service: Validate files exist
    
    Service->>PyLib: DraftFolder(JIANYING_DRAFT_FOLDER)
    Service->>PyLib: create_draft(project_name, 1080, 1920)
    
    PyLib-->>Service: Script object
    
    Service->>PyLib: script.add_track(audio/video/text)
    
    loop For each scene
        Service->>PyLib: VideoSegment(video_path, timerange)
        Service->>PyLib: TextSegment(subtitle, timerange, style)
    end
    
    Service->>PyLib: AudioSegment(background_music) [optional]
    Service->>PyLib: script.save()
    
    PyLib->>Output: Write draft files
    Output-->>Service: Draft path
    Service-->>API: Success response
    API-->>User: {"draft_path": "..."}
```

**Sources:** [backend/core/services/jianying_draft_service.py:287-358](), [backend/core/services/jianying_draft_service.py:63-156]()

---

## Data Transformation

The system converts project scene data from the `video_generation` stage into JianyingPro draft components. Understanding this transformation is critical for troubleshooting and extending the integration.

### Input Data Structure

The `JianyingDraftGenerator.generate_from_project_data()` method expects scene data in this format:

```python
scenes = [
    {
        "video_urls": ["relative/path/to/video.mp4"],  # or list of URLs
        "narration": "Subtitle text for this scene"     # Used as subtitle overlay
    },
    # ... more scenes
]
```

**Sources:** [backend/core/services/jianying_draft_service.py:287-307]()

### Output Draft Structure

The generated draft contains multiple synchronized tracks:

```mermaid
graph LR
    Draft["JianyingPro Draft<br/>(Draft Folder)"]
    
    Draft --> AudioTrack["Audio Track<br/>TrackType.audio"]
    Draft --> VideoTrack["Video Track<br/>TrackType.video"]
    Draft --> TextTrack["Text Track<br/>TrackType.text"]
    
    AudioTrack --> BGM["AudioSegment<br/>background music<br/>volume: 0.6<br/>fade effects"]
    
    VideoTrack --> VS1["VideoSegment<br/>scene 1 video<br/>+ intro animation"]
    VideoTrack --> VS2["VideoSegment<br/>scene 2 video"]
    VideoTrack --> VSN["VideoSegment<br/>scene N video"]
    
    TextTrack --> TS1["TextSegment<br/>scene 1 subtitle<br/>synchronized timing<br/>positioned at bottom"]
    TextTrack --> TS2["TextSegment<br/>scene 2 subtitle<br/>synchronized timing"]
    TextTrack --> TSN["TextSegment<br/>scene N subtitle<br/>synchronized timing"]
```

**Sources:** [backend/core/services/jianying_draft_service.py:134-144](), [backend/core/services/jianying_draft_service.py:190-248]()

### Path Resolution Logic

Video files are resolved from relative to absolute paths using this logic:

```mermaid
flowchart TD
    Input["Input: video_url from scene data"]
    
    Input --> CheckType{"video_url type?"}
    
    CheckType -->|dict| ExtractURL["Extract url key<br/>video_url.get('url')"]
    CheckType -->|str/list| Direct["Use directly<br/>(first item if list)"]
    
    ExtractURL --> CheckAbs{"Is absolute path?"}
    Direct --> CheckAbs
    
    CheckAbs -->|Yes| UseDirectly["Use as-is"]
    CheckAbs -->|No| BuildPath["Build path:<br/>STORAGE_ROOT/video/<br/>+ last 2 path segments"]
    
    BuildPath --> Validate["Validate file exists:<br/>os.path.exists()"]
    UseDirectly --> Validate
    
    Validate -->|Yes| Success["Add to video_files[]"]
    Validate -->|No| Warn["Log warning, skip scene"]
```

**Sources:** [backend/core/services/jianying_draft_service.py:308-350]()

---

## Configuration

### Draft Output Directory

The draft folder location is configurable via the `JIANYING_DRAFT_FOLDER` setting:

| Setting | Default | Purpose |
|---------|---------|---------|
| `JIANYING_DRAFT_FOLDER` | `~/Documents/JianyingPro Drafts` | Directory where draft projects are saved |

**Configuration file:** [backend/config/settings/development.py:37]()

**Service initialization:** [backend/core/services/jianying_draft_service.py:38-61]()

The `JianyingDraftGenerator` resolves the draft folder path in this priority order:

1. Constructor parameter `draft_folder_path`
2. Django setting `settings.JIANYING_DRAFT_FOLDER`
3. Default path `~/Documents/JianyingPro Drafts`

The directory is created automatically if it does not exist [backend/core/services/jianying_draft_service.py:56]().

### Supported File Formats

The service defines constants for supported media formats:

| Constant | Formats | Purpose |
|----------|---------|---------|
| `SUPPORTED_VIDEO_FORMATS` | `.mp4`, `.mov`, `.avi`, `.mkv`, `.flv`, `.wmv` | Video file validation |
| `SUPPORTED_SUBTITLE_FORMATS` | `.txt`, `.srt` | Subtitle file validation (currently unused) |

**Sources:** [backend/core/services/jianying_draft_service.py:32-36]()

---

## Draft Generation Options

The `generate_draft()` method accepts extensive customization options:

### Video Canvas Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `width` | `1080` | Video canvas width in pixels |
| `height` | `1920` | Video canvas height in pixels (default is vertical/portrait) |
| `allow_replace` | `True` | Whether to replace existing draft with same name |

### Audio Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `background_music` | `None` | Path to background music file (optional) |
| `music_volume` | `0.6` | Background music volume (0-1) |
| `music_fade_in` | `"1s"` | Music fade-in duration |
| `music_fade_out` | `"0s"` | Music fade-out duration |

### Visual Effect Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `add_intro_animation` | `True` | Add intro animation to first video segment |
| `intro_type` | `IntroType.斜切` | Type of intro animation |

### Subtitle Style Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `subtitle_font` | `draft.FontType.抖音美好体` | Font for subtitle text |
| `subtitle_color` | `(1, 0.749, 0.09)` | RGB color tuple (yellow) |
| `subtitle_size` | `15` | Font size |
| `subtitle_position_y` | `-0.73` | Vertical position (-1 to 1, negative is bottom) |

**Sources:** [backend/core/services/jianying_draft_service.py:63-103](), [backend/core/services/jianying_draft_service.py:198-204]()

---

## Draft Structure Components

The generated draft contains multiple coordinated elements managed by the `pyJianYingDraft` library:

### Track Types

```mermaid
graph TB
    Script["Script object<br/>(Draft project)"]
    
    Script --> Track1["Audio Track<br/>script.add_track(TrackType.audio)"]
    Script --> Track2["Video Track<br/>script.add_track(TrackType.video)"]
    Script --> Track3["Text Track<br/>script.add_track(TrackType.text)"]
    
    Track1 --> ASeg1["AudioSegment<br/>background_music<br/>+ fade effects"]
    
    Track2 --> VSeg1["VideoSegment 1<br/>trange(0s, duration1)<br/>+ IntroType.斜切 animation"]
    Track2 --> VSeg2["VideoSegment 2<br/>trange(end1, duration2)"]
    Track2 --> VSeg3["VideoSegment N<br/>trange(endN-1, durationN)"]
    
    Track3 --> TSeg1["TextSegment 1<br/>trange(0s, duration1)<br/>+ style + position"]
    Track3 --> TSeg2["TextSegment 2<br/>trange(end1, duration2)<br/>+ style + position"]
    Track3 --> TSeg3["TextSegment N<br/>trange(endN-1, durationN)<br/>+ style + position"]
    
    VSeg1 -.->|Synchronized| TSeg1
    VSeg2 -.->|Synchronized| TSeg2
    VSeg3 -.->|Synchronized| TSeg3
```

**Sources:** [backend/core/services/jianying_draft_service.py:134-144](), [backend/core/services/jianying_draft_service.py:190-248]()

### Segment Timing

Video and text segments are synchronized using time ranges calculated from video durations:

| Timing Element | Implementation | Purpose |
|----------------|----------------|---------|
| `VideoMaterial` | `draft.VideoMaterial(video_file)` | Extract video metadata including duration |
| `trange()` | `trange(start_time, duration)` | Define segment position and length on timeline |
| `tim()` | `tim("0s")` | Create time object from string notation |
| Sequential layout | `current_start_time = timerange.end` | Chain segments end-to-end without gaps |

**Sources:** [backend/core/services/jianying_draft_service.py:206-244]()

---

## Code-Level Component Mapping

This diagram maps system concepts to actual code entities for developers:

```mermaid
graph TB
    subgraph "Service Layer"
        Class1["JianyingDraftGenerator<br/>core/services/jianying_draft_service.py:19"]
        
        Class1 --> Method1[".__init__(draft_folder_path)<br/>line 38"]
        Class1 --> Method2[".generate_draft(project_name, video_files, ...)<br/>line 63"]
        Class1 --> Method3[".generate_from_project_data(project_name, scenes, ...)<br/>line 287"]
        Class1 --> Method4["._add_background_music(script, music_file, options)<br/>line 158"]
        Class1 --> Method5["._add_video_segments(script, video_files, subtitles, options)<br/>line 190"]
        Class1 --> Method6["._add_subtitle(script, text, timerange, ...)<br/>line 250"]
    end
    
    subgraph "External Library (pyJianYingDraft)"
        Lib1["draft.DraftFolder<br/>pyproject.toml:25"]
        Lib2["draft.Script<br/>.create_draft()"]
        Lib3["draft.TrackType<br/>audio/video/text"]
        Lib4["draft.VideoSegment"]
        Lib5["draft.TextSegment"]
        Lib6["draft.AudioSegment"]
        Lib7["draft.VideoMaterial"]
        Lib8["draft.IntroType"]
        
        Lib1 --> Lib2
        Lib2 --> Lib3
        Lib3 --> Lib4
        Lib3 --> Lib5
        Lib3 --> Lib6
        Lib4 --> Lib7
        Lib4 --> Lib8
    end
    
    subgraph "Configuration"
        Setting1["JIANYING_DRAFT_FOLDER<br/>config/settings/development.py:37"]
        Setting2["STORAGE_ROOT<br/>(video file resolution)"]
    end
    
    Method1 --> Setting1
    Method1 --> Lib1
    Method2 --> Lib2
    Method3 --> Method2
    Method4 --> Lib6
    Method5 --> Lib4
    Method5 --> Lib7
    Method6 --> Lib5
    Method3 --> Setting2
```

**Sources:** [backend/core/services/jianying_draft_service.py:1-358](), [pyproject.toml:25]()

---

## Error Handling

The draft generation service implements comprehensive error handling:

### Validation Errors

| Error Type | Trigger | Exception |
|------------|---------|-----------|
| Empty video list | `not video_files` | `ValueError("视频文件列表不能为空")` |
| Video file missing | `not os.path.exists(video_file)` | `FileNotFoundError(f"视频文件不存在: {video_file}")` |
| Music file missing | `not os.path.exists(background_music)` | `FileNotFoundError(f"背景音乐文件不存在: {background_music}")` |
| Subtitle mismatch | `len(subtitles) != len(video_files)` | `ValueError(f"字幕数量与视频数量不一致")` |

**Sources:** [backend/core/services/jianying_draft_service.py:104-121]()

### Non-Fatal Failures

Some failures are logged but do not stop draft generation:

- **Background music errors**: Logged as warnings [backend/core/services/jianying_draft_service.py:186-188]()
- **Subtitle errors**: Logged as warnings [backend/core/services/jianying_draft_service.py:283-285]()
- **Missing video files in scenes**: Logged as warnings, scene skipped [backend/core/services/jianying_draft_service.py:336-338]()

This allows partial draft generation when some scene data is incomplete.

---

## Usage Example

A simplified example from the codebase demonstrates typical usage:

```python
# Initialize generator
generator = JianyingDraftGenerator(draft_folder_path="D:\\JianyingPro Drafts")

# Prepare scene data
scenes = [
    {
        "video_urls": ["storage/video/scene1.mp4"],
        "narration": "First scene narration text"
    },
    {
        "video_urls": ["storage/video/scene2.mp4"],
        "narration": "Second scene narration text"
    }
]

# Generate draft
draft_path = generator.generate_from_project_data(
    project_name="My AI Video Project",
    scenes=scenes,
    background_music="storage/audio/bgm.mp3",
    music_volume=0.6,
    add_intro_animation=True
)
```

**Sources:** [backend/core/utils/jianying.py:1-121]()

---

## Next Steps

For detailed information about specific aspects of the JianyingPro integration:

- **Service Implementation Details**: See [JianyingDraftGenerator Service](#7.1) for complete method documentation
- **Library Integration**: See [pyJianYingDraft Library Usage](#7.2) for details on the external library and its API
- **Complete Workflow**: See [Draft Generation Workflow](#7.3) for end-to-end process including API endpoints and Celery task orchestration

---

