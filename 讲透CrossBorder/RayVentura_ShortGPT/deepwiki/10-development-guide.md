<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 10 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sidebars.js](docs/sidebars.js)
- [runShortGPTColab.py](runShortGPTColab.py)
- [shortGPT/editing_framework/editing_steps/show_watermark.json](shortGPT/editing_framework/editing_steps/show_watermark.json)
- [shortGPT/editing_framework/flows/build_reddit_image.json](shortGPT/editing_framework/flows/build_reddit_image.json)

</details>



This guide is designed for developers who want to extend or modify the ShortGPT framework. It covers the system architecture, development environment setup, component explanations, and contribution workflows. For installation instructions, see [Installation Guide](#1.1), and for basic usage, refer to the [Quick Start Guide](#1.2).

## System Architecture Overview

ShortGPT is built around a modular, extensible architecture that separates concerns into distinct components. The following diagram illustrates the high-level architecture and key code entities:

```mermaid
graph TD
    subgraph "User Interface Layer"
        gradioUI["ShortGptUI"]
    end
    
    subgraph "Engine Layer"
        abstractEngine["AbstractContentEngine"]
        shortEngine["ContentShortEngine"]
        videoEngine["ContentVideoEngine"]
        translationEngine["ContentTranslationEngine"]
        redditEngine["RedditShortEngine"]
        factsEngine["FactsShortEngine"]
        
        abstractEngine --> shortEngine
        abstractEngine --> videoEngine
        abstractEngine --> translationEngine
        shortEngine --> redditEngine
        shortEngine --> factsEngine
    end
    
    subgraph "Service Layer"
        editingFramework["CoreEditingEngine"]
        assetDB["AssetDatabase"]
        voiceModules["AbstractVoiceModule"]
        gptSystem["LLM Integration"]
    end
    
    gradioUI --> abstractEngine
    shortEngine --> editingFramework
    shortEngine --> assetDB
    shortEngine --> voiceModules
    shortEngine --> gptSystem
    videoEngine --> editingFramework
    videoEngine --> assetDB
    videoEngine --> voiceModules
    videoEngine --> gptSystem
    translationEngine --> editingFramework
    translationEngine --> voiceModules
```

Sources: [README.md:46-47]()

## Development Environment Setup

### Local Development

To set up a local development environment for ShortGPT:

1. Clone the repository:
```bash
git clone https://github.com/RayVentura/ShortGPT.git
cd ShortGPT
```

2. Install the dependencies:
```bash
pip install -r requirements.txt
```

3. Configure API keys by creating a `.env` file in the root directory

4. Run the application:
```bash
python runShortGPT.py
```

### Docker Development Environment

For a containerized development environment:

```bash
docker build -t short_gpt_docker:latest .
docker run -p 31415:31415 --env-file .env short_gpt_docker:latest
```

Sources: [README.md:71-83]()

## Core Component Architecture

The ShortGPT framework consists of several interconnected components. Understanding these components is essential for extending the system.

### Content Engine Hierarchy

The content engines form the backbone of ShortGPT, orchestrating the entire content creation process:

```mermaid
classDiagram
    class AbstractContentEngine {
        +create_content()
        +generate_script()
        +generate_voice()
        +collect_assets()
        +edit_content()
    }
    
    class ContentShortEngine {
        +create_short()
        +export_assets()
    }
    
    class ContentVideoEngine {
        +create_video()
        +export_assets()
    }
    
    class ContentTranslationEngine {
        +translate_video()
        +dub_video()
    }
    
    class RedditShortEngine {
        +generate_reddit_script()
    }
    
    class FactsShortEngine {
        +generate_facts_script()
    }
    
    AbstractContentEngine <|-- ContentShortEngine
    AbstractContentEngine <|-- ContentVideoEngine
    AbstractContentEngine <|-- ContentTranslationEngine
    ContentShortEngine <|-- RedditShortEngine
    ContentShortEngine <|-- FactsShortEngine
```

Sources: [README.md:89-101]()

Each content engine extends the base `AbstractContentEngine` class and implements specialized functionality for different types of content:

- `ContentShortEngine`: Creates short-form content (TikTok/YouTube Shorts/Instagram Reels)
- `ContentVideoEngine`: Creates longer-form video content
- `ContentTranslationEngine`: Handles video translation and dubbing
- `RedditShortEngine`: Specifically for Reddit content shorts
- `FactsShortEngine`: Creates facts-based short videos

### Editing Framework

The editing framework provides a declarative, JSON-based approach to defining video editing operations:

```mermaid
graph TD
    subgraph "Editing Framework Structure"
        coreEngine["CoreEditingEngine"]
        editingSteps["Editing Steps (JSON)"]
        editingFlows["Editing Flows (JSON)"]
        
        coreEngine --> editingSteps
        coreEngine --> editingFlows
        
        editingSteps --> textStep["Text Steps"]
        editingSteps --> imageStep["Image Steps"]
        editingSteps --> videoStep["Video Steps"]
        editingSteps --> audioStep["Audio Steps"]
        
        editingFlows --> redditFlow["build_reddit_image.json"]
        editingFlows --> watermarkFlow["show_watermark.json"]
    end
```

Sources: [shortGPT/editing_framework/editing_steps/show_watermark.json:1-31](), [shortGPT/editing_framework/flows/build_reddit_image.json:1-98]()

The editing framework consists of:

1. **CoreEditingEngine**: The main class that interprets and executes editing instructions
2. **Editing Steps**: Individual operations like adding text, images, or videos
3. **Editing Flows**: Complete workflows that combine multiple steps

Example editing step (watermark):
```json
{
  "short_watermark": {
    "inputs": {
      "parameters": ["text"]
    },
    "type": "text",
    "z": 3,
    "parameters": {
      "text": null,
      "font_size": 100,
      "font": "fonts/LuckiestGuy-Regular.ttf",
      "color": "white",
      "stroke_width": 1,
      "stroke_color": "black",
      "method": "caption",
      "size": [900, 450]
    },
    "actions": [
      {
        "type": "screen_position",
        "param": {
          "pos": ["center", 0.7],
          "relative": true
        }
      }
    ]
  }
}
```

## Content Generation Pipeline

The following diagram illustrates the content generation pipeline in ShortGPT:

```mermaid
flowchart LR
    subgraph "Input"
        userPrompt["User Prompt/Description"]
        selectedAssets["Selected Assets"]
        voiceConfig["Voice Configuration"]
    end
    
    subgraph "Processing Pipeline"
        scriptGen["generate_script()"]
        voiceGen["generate_voice()"]
        assetCollection["collect_assets()"]
        editing["edit_content()"]
    end
    
    subgraph "Output"
        finalVideo["Final Video"]
        metadata["Content Metadata"]
    end
    
    userPrompt --> scriptGen
    scriptGen --> voiceGen
    voiceGen --> editing
    selectedAssets --> assetCollection
    assetCollection --> editing
    voiceConfig --> voiceGen
    editing --> finalVideo
    scriptGen --> metadata
```

Sources: [README.md:46-102]()

## Extending ShortGPT

### Creating a New Content Engine

To create a new content engine:

1. Create a new class that extends `AbstractContentEngine` or one of its subclasses
2. Implement the required methods:
   - `generate_script()`: Creates the content script
   - `generate_voice()`: Produces the audio narration
   - `collect_assets()`: Gathers necessary media
   - `edit_content()`: Assembles the final content
3. Register the new engine in the UI

### Adding Custom Editing Steps

To create custom editing steps:

1. Create a new JSON file in the editing steps directory
2. Define the step according to the schema format:
   - `type`: The type of element (text, image, video, audio)
   - `parameters`: Configuration for the element
   - `actions`: Operations to perform on the element
3. Reference the step in your editing flows

Example structure for a custom editing step:

```json
{
  "step_name": {
    "inputs": {
      "parameters": ["param1", "param2"]
    },
    "type": "element_type",
    "z": depth_level,
    "parameters": {
      "param1": value1,
      "param2": value2
    },
    "actions": [
      {
        "type": "action_type",
        "param": {
          "action_param": value
        }
      }
    ]
  }
}
```

### Adding a New Voice Module

To add a new voice module:

1. Create a class that extends `AbstractVoiceModule`
2. Implement the `generate_voice()` method to integrate with your TTS service
3. Register the module in the voice system

## Deployment Options

ShortGPT can be deployed in several ways:

### Local Deployment

Run the application locally:
```bash
python runShortGPT.py
```

### Docker Deployment

Deploy using Docker:
```bash
docker build -t short_gpt_docker:latest .
docker run -p 31415:31415 --env-file .env short_gpt_docker:latest
```

Sources: [README.md:79-83]()

### Google Colab Deployment

To run on Google Colab:
```python
from gui.gui_gradio import ShortGptUI

app = ShortGptUI(colab=True)
app.launch()
```

Sources: [runShortGPTColab.py:1-4]()

## Testing Your Extensions

When extending ShortGPT, test your changes thoroughly:

1. Unit test individual components
2. Integration test your changes with the overall system
3. Generate test content to verify end-to-end functionality

## Contribution Workflow

To contribute to ShortGPT:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
6. Respond to code review feedback

Sources: [README.md:124-131]()

## API Integration Architecture

The following diagram illustrates how ShortGPT integrates with external services:

```mermaid
graph TD
    subgraph "ShortGPT Core"
        contentEngines["Content Engines"]
        assetDB["AssetDatabase"]
        voiceModules["Voice Modules"]
        llmIntegration["LLM Integration"]
    end
    
    subgraph "External APIs"
        openaiAPI["OpenAI API"]
        elevenLabsAPI["ElevenLabs API"]
        edgeTTSAPI["EdgeTTS"]
        pexelsAPI["Pexels API"]
        bingAPI["Bing Image API"]
        youtubeAPI["YouTube API"]
    end
    
    llmIntegration --> openaiAPI
    voiceModules --> elevenLabsAPI
    voiceModules --> edgeTTSAPI
    assetDB --> pexelsAPI
    assetDB --> bingAPI
    assetDB --> youtubeAPI
```

Sources: [README.md:106-121]()

ShortGPT integrates with multiple external services:

| Service | Purpose | Key Required |
|---------|---------|--------------|
| OpenAI API | Script generation, LLM services | Yes |
| ElevenLabs | Premium voice synthesis | Yes |
| EdgeTTS | Free voice synthesis | No |
| Pexels API | Video footage sourcing | Yes |
| Bing Image | Image sourcing | Yes |
| YouTube API | Video source/upload | Optional |

## Conclusion

This development guide provides the technical foundation for extending and modifying ShortGPT. By understanding the architecture and components, you can create custom content engines, editing steps, and voice modules to enhance the system's capabilities.

For architecture-specific details, see [Architecture Overview](#10.1), and for deployment information, see [Deployment Options](#10.2).

---

