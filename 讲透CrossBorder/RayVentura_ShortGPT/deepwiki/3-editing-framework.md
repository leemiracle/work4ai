<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 3 Editing Framework · fetched 2026-11-17 -->

# Editing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/config/path_utils.py](shortGPT/config/path_utils.py)
- [shortGPT/editing_framework/core_editing_engine.py](shortGPT/editing_framework/core_editing_engine.py)
- [shortGPT/editing_framework/editing_engine.py](shortGPT/editing_framework/editing_engine.py)
- [shortGPT/prompt_templates/chat_video_edit_script.yaml](shortGPT/prompt_templates/chat_video_edit_script.yaml)
- [shortGPT/prompt_templates/chat_video_script.yaml](shortGPT/prompt_templates/chat_video_script.yaml)

</details>



The Editing Framework is a core component of ShortGPT that handles the creation and manipulation of video, audio, and image content. It provides a schema-based approach to media editing, allowing declarative definitions of how assets should be assembled and processed. This framework is used by the Content Engines to generate the final media outputs.

For information about how Content Engines utilize this framework, see [Content Engine System](#2).

## Architecture Overview

The Editing Framework consists of two main components working together to process media:

```mermaid
graph TD
    subgraph "Editing Framework"
        EE["EditingEngine"]
        CEE["CoreEditingEngine"]
        ES["Editing Steps (.json)"]
        FL["Flows (.json)"]
    end
    
    EE -->|"loads"| ES
    EE -->|"loads"| FL
    EE -->|"uses"| CEE
    CEE -->|"generates"| Output["Video/Image/Audio Output"]
    
    subgraph "External Components"
        CE["Content Engines"] -->|"uses"| EE
        AM["Asset Management"] -->|"provides assets to"| CEE
    end
```

The framework uses a hierarchical structure where the `EditingEngine` serves as a high-level interface, while the `CoreEditingEngine` handles the actual media processing.

Sources: [shortGPT/editing_framework/editing_engine.py](), [shortGPT/editing_framework/core_editing_engine.py]()

## Schema-Based Editing

The fundamental concept of the Editing Framework is its schema-based approach. Instead of procedural code, the framework uses a JSON schema to describe:

1. Media assets included in the output (videos, images, text, audio)
2. Configuration parameters for each asset
3. Actions to be applied to each asset

```mermaid
graph TD
    subgraph "Editing Schema"
        VA["visual_assets"]
        AA["audio_assets"]
    end
    
    VA -->|"contains"| VA1["asset_name_1: {...}"]
    VA -->|"contains"| VA2["asset_name_2: {...}"]
    AA -->|"contains"| AA1["asset_name_1: {...}"]
    
    subgraph "Asset Structure"
        AS["Asset"]
        AST["type: video|image|text|audio"]
        ASZ["z: layer ordering"]
        ASP["parameters: {...}"]
        ASA["actions: [...]"]
    end
    
    VA1 -->|"follows"| AS
    AA1 -->|"follows"| AS
    
    AS --> AST
    AS --> ASZ
    AS --> ASP
    AS --> ASA
```

The schema is built programmatically through the `EditingEngine` API rather than being edited directly.

Sources: [shortGPT/editing_framework/core_editing_engine.py:19-108](), [shortGPT/editing_framework/editing_engine.py:46-94]()

## Key Components

### EditingEngine

The `EditingEngine` class is the main interface for the Editing Framework. It manages the editing schema and provides methods to:

1. Add predefined editing steps to the schema
2. Ingest predefined editing flows
3. Render the final output as video, image, or audio

```python
# Example usage
from shortGPT.editing_framework.editing_engine import EditingEngine, EditingStep

engine = EditingEngine()
engine.addEditingStep(EditingStep.ADD_CAPTION_SHORT, {"text": "Hello, world!"})
engine.renderVideo("output.mp4")
```

### CoreEditingEngine

The `CoreEditingEngine` class handles the actual processing of the editing schema and generates the output files. It provides methods to:

1. Generate videos (`generate_video`)
2. Generate images (`generate_image`)
3. Generate audio (`generate_audio`)

It processes individual assets and applies specified actions to them through specialized methods:

```mermaid
flowchart TD
    subgraph "CoreEditingEngine"
        GV["generate_video()"]
        GI["generate_image()"]
        GA["generate_audio()"]
        
        PVA["process_video_asset()"]
        PIA["process_image_asset()"]
        PTA["process_text_asset()"]
        PAA["process_audio_asset()"]
        
        PCVA["process_common_visual_actions()"]
        PCA["process_common_actions()"]
        PAC["process_audio_actions()"]
    end
    
    GV --> PVA & PIA & PTA & PAA
    GI --> PIA & PTA
    GA --> PAA
    
    PVA --> PCVA --> PCA
    PIA --> PCVA --> PCA
    PTA --> PCVA --> PCA
    PAA --> PAC --> PCA
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:17-259]()

### Editing Steps and Flows

The framework uses two types of predefined operations:

1. **Editing Steps**: Individual editing operations stored as JSON files
2. **Flows**: Predefined sequences of editing steps that accomplish specific tasks

These are defined as enums in the `editing_engine.py` file:

```mermaid
graph LR
    subgraph "Enums in Code"
        ES["EditingStep Enum"]
        FL["Flow Enum"]
    end
    
    subgraph "JSON Files"
        ESJ["editing_steps/*.json files"]
        FLJ["flows/*.json files"]
    end
    
    ES -->|"references"| ESJ
    FL -->|"references"| FLJ
    
    ESJ --> S1["crop_1920x1080_to_short.json"]
    ESJ --> S2["make_caption.json"]
    ESJ --> S3["add_voiceover.json"]
    FLJ --> F1["build_reddit_image.json"]
```

Sources: [shortGPT/editing_framework/editing_engine.py:17-33](), [shortGPT/editing_framework/editing_engine.py:34-36]()

## Asset Types and Actions

The Editing Framework processes four main types of assets:

| Asset Type | Description | Processing Method |
|------------|-------------|-------------------|
| Video | Video files from local path or URL | `process_video_asset()` |
| Image | Image files from local path or URL | `process_image_asset()` |
| Text | Text rendered as captions or titles | `process_text_asset()` |
| Audio | Audio files for music, voiceovers, etc. | `process_audio_asset()` |

Assets can have various actions applied to them:

### Common Actions
- `set_time_start`: Sets when the asset appears
- `set_time_end`: Sets when the asset disappears
- `subclip`: Extracts a portion of the asset

### Visual Actions
- `resize`: Changes dimensions
- `crop`: Cuts portions of the visual asset
- `screen_position`: Positions the asset on screen
- `green_screen`: Removes a specific color (like a green screen)
- `normalize_image`: Standardizes image coloring
- `auto_resize_image`: Automatically fits image to dimensions

### Audio Actions
- `normalize_music`: Equalizes volume
- `loop_background_music`: Repeats audio to fill duration
- `volume_percentage`: Adjusts volume level

Sources: [shortGPT/editing_framework/core_editing_engine.py:110-191]()

## Editing Process Flow

The editing process follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant EE as "EditingEngine"
    participant CEE as "CoreEditingEngine"
    
    Client->>EE: Create EditingEngine()
    
    loop Build Schema
        Client->>EE: addEditingStep(EditingStep, args)
        EE->>EE: Update internal schema
    end
    
    alt Render Video
        Client->>EE: renderVideo(outputPath)
        EE->>CEE: generate_video(schema, outputPath)
        CEE->>CEE: Process visual assets
        CEE->>CEE: Process audio assets
        CEE->>CEE: Composite assets
        CEE-->>EE: Return output path
    else Render Image
        Client->>EE: renderImage(outputPath)
        EE->>CEE: generate_image(schema, outputPath)
        CEE->>CEE: Process visual assets
        CEE->>CEE: Composite assets
        CEE-->>EE: Return output path
    else Generate Audio
        Client->>EE: generateAudio(outputPath)
        EE->>CEE: generate_audio(schema, outputPath)
        CEE->>CEE: Process audio assets
        CEE->>CEE: Composite assets
        CEE-->>EE: Return output path
    end
    
    EE-->>Client: Return output path
```

Sources: [shortGPT/editing_framework/editing_engine.py:95-103](), [shortGPT/editing_framework/core_editing_engine.py:39-108]()

## Available Editing Steps

The framework provides a variety of predefined editing steps:

| Editing Step | Description |
|--------------|-------------|
| `CROP_1920x1080` | Crop video from landscape to vertical format |
| `ADD_CAPTION_SHORT` | Add text captions to short-form videos |
| `ADD_CAPTION_LANDSCAPE` | Add text captions to landscape videos |
| `ADD_WATERMARK` | Apply watermark to videos |
| `ADD_SUBSCRIBE_ANIMATION` | Add a subscription animation |
| `SHOW_IMAGE` | Display an image in the video |
| `ADD_VOICEOVER_AUDIO` | Add narration audio |
| `ADD_BACKGROUND_MUSIC` | Add background music |
| `ADD_REDDIT_IMAGE` | Display a Reddit post image |
| `ADD_BACKGROUND_VIDEO` | Add a background video |
| `INSERT_AUDIO` | Insert an audio file |
| `EXTRACT_AUDIO` | Extract audio from a video |

Sources: [shortGPT/editing_framework/editing_engine.py:17-33]()

## Integration with Other ShortGPT Components

The Editing Framework interfaces with several other ShortGPT components:

```mermaid
graph TD
    subgraph "Content Creation Pipeline"
        CE["Content Engines"] -->|"provides content definitions"| EF["Editing Framework"]
        EF -->|"requests media"| AM["Asset Management"]
        AM -->|"provides files"| EF
        VM["Voice Modules"] -->|"provides audio files"| EF
        EF -->|"returns final media"| CE
    end
    
    subgraph "Editing Framework Internals"
        EF -->|"contains"| EE["EditingEngine"]
        EE -->|"uses"| CEE["CoreEditingEngine"]
        EE -->|"loads"| ES["Editing Steps"]
        EE -->|"loads"| FL["Flows"]
    end
```

The framework uses path utilities from the config module to handle file paths correctly across different platforms and environments:

Sources: [shortGPT/editing_framework/core_editing_engine.py:1-14](), [shortGPT/config/path_utils.py:1-30]()

## Example: Creating a Short Video

Here's a complete example of using the Editing Framework to create a short video:

```python
from shortGPT.editing_framework.editing_engine import EditingEngine, EditingStep

# Create editing engine
engine = EditingEngine()

# Add background video
engine.addEditingStep(EditingStep.ADD_BACKGROUND_VIDEO, {
    "url": "path/to/background.mp4"
})

# Add voiceover
engine.addEditingStep(EditingStep.ADD_VOICEOVER_AUDIO, {
    "url": "path/to/voiceover.mp3"
})

# Add caption
engine.addEditingStep(EditingStep.ADD_CAPTION_SHORT, {
    "text": "This is a sample caption",
    "color": "white",
    "font_size": 24,
    "screen_position": {"pos": ["center", "center"]}
})

# Add background music at reduced volume
engine.addEditingStep(EditingStep.ADD_BACKGROUND_MUSIC, {
    "url": "path/to/music.mp3",
    "volume_percentage": 0.3
})

# Render the final video
engine.renderVideo("output.mp4")
```

## Technical Implementation Details

The `CoreEditingEngine` uses the MoviePy library to handle video, image, and audio processing. Key implementation details:

1. Assets are processed based on their type (video, image, text, audio)
2. Visual assets are sorted by their z-index value to determine layering
3. Audio assets are composed into a single audio track
4. For videos, visual and audio are combined into the final output

The editing engine uses moviepy's core classes:
- `VideoFileClip`: For video assets
- `ImageClip`: For image assets 
- `TextClip`: For text assets
- `AudioFileClip`: For audio assets
- `CompositeVideoClip`: For combining visual assets
- `CompositeAudioClip`: For combining audio assets

Sources: [shortGPT/editing_framework/core_editing_engine.py:39-108](), [shortGPT/editing_framework/core_editing_engine.py:193-229]()

## Conclusion

The Editing Framework provides a powerful and flexible system for automated media creation in ShortGPT. Its schema-based approach allows for declarative definitions of media composition, which is particularly suitable for AI-driven content creation. By separating the editing logic from the content generation, it enables a clean architecture that can be extended with new editing capabilities.

---

