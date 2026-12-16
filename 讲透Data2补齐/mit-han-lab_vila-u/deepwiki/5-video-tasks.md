<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vila-u · page 5 Video Tasks · fetched 2026-11-22 -->

# Video Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



## Overview

This page documents how VILA-U handles video-related tasks through its unified foundation model. VILA-U supports both video understanding (analyzing videos to answer queries) and video generation (creating videos from text prompts) using the same underlying architecture.

For information about image-related tasks, see [Image Tasks](#4).

Sources: [README.md:68-81]()

## Video Processing Architecture

VILA-U processes videos using its unified architecture that treats videos as sequences of frames. This approach allows the model to handle both understanding and generation tasks within a single framework.

```mermaid
flowchart TD
    subgraph "Video Processing in VILA-U"
        A["Video Input"] --> B["Frame Extraction"]
        B --> C["Vision Tower Processing"]
        C --> D["Visual Features"]
        D --> E["Multimodal Projector"]
        E --> F["Language Model Compatible Features"]
        
        G["Text Prompt/Query"] --> H["Text Tokenization"]
        
        F & H --> I["Language Model"]
        
        I --> J{"Task Type"}
        J -->|"Understanding"| K["Text Response Generation"]
        J -->|"Generation"| L["Video Token Generation"]
        L --> M["Token Decoding"]
        M --> N["Generated Video Frames"]
    end
```

The video processing architecture in VILA-U follows these key steps:
1. Video frames are extracted and processed through the vision tower
2. Visual features are aligned with the language model space via the multimodal projector
3. The language model processes these features along with text input
4. Based on the task, the model either generates text responses (understanding) or video tokens (generation)

Sources: [README.md:7-20](), [inference.py:58-62](), [inference.py:66-69]()

## Video Understanding

Video understanding in VILA-U enables the model to comprehend video content and respond to queries about it. This capability allows users to ask questions about video scenes, objects, actions, and narratives.

```mermaid
sequenceDiagram
    participant User
    participant Inference as "inference.py"
    participant VILA_Video as "vila_u.Video"
    participant Model as "VILA-U Model"
    
    User->>Inference: Provide video path and query
    Inference->>VILA_Video: Load video(video_path)
    VILA_Video->>Inference: Video object
    Inference->>Model: generate_content([video, query])
    Model->>Model: Process video frames
    Model->>Model: Encode query
    Model->>Model: Generate response
    Model->>Inference: Text response
    Inference->>User: Display response
```

### Key Components

- **Video Loading**: Using `vila_u.Video` class to load and preprocess video files
- **Frame Processing**: The vision tower processes video frames to extract visual features
- **Temporal Understanding**: The model incorporates temporal relationships between frames
- **Query Processing**: The language model interprets user queries in context of the video
- **Response Generation**: The model produces text responses that answer the query about the video content

### Usage Example

Video understanding can be invoked through the command line interface:

```
python inference.py --model_path path/to/model --video_path example_video.mp4 --query "What activities are shown in this video?"
```

Sources: [inference.py:58-62](), [README.md:68-72]()

## Video Generation

VILA-U can generate videos from text prompts using an autoregressive next-token prediction framework. This approach differs from many other models that use separate diffusion models for generation tasks.

```mermaid
flowchart LR
    subgraph "Video Generation Process"
        A["Text Prompt"] --> B["Text Tokenization"]
        B --> C["Language Model"]
        C --> D["Video Token Generation"]
        D --> E["Token Decoding"]
        E --> F["Generated Video Frames"]
        F --> G["Video Output"]
    end
```

### Generation Pipeline

```mermaid
flowchart TD
    A["User Prompt"] --> B["model.generate_video_content()"]
    B -->|"cfg=3.0"| C["Classifier-Free Guidance"]
    B -->|"generation_nums=N"| D["Multiple Generation"]
    
    C & D --> E["Autoregressive Generation"]
    E --> F["Video Token IDs"]
    F --> G["Token Decoding"]
    G --> H["Generated Video Frames"]
    H --> I["save_video()"]
    I --> J["Output Files"]
```

### Key Components

- **Prompt Processing**: The text prompt is tokenized and fed to the language model
- **Token Generation**: The model generates video token IDs in an autoregressive manner
- **Classifier-Free Guidance**: The `cfg` parameter controls the adherence to the prompt
- **Token Decoding**: The generated tokens are decoded into video frames
- **Multi-Generation**: The `generation_nums` parameter allows generating multiple videos for the same prompt

### Video Output Format

The generated videos are saved as a sequence of frames combined into a single image for easier visualization. Each row represents a different generated video.

### Usage Example

Video generation can be invoked through the command line interface:

```
python inference.py --model_path path/to/model --prompt "Fireworks in the air." --video_generation True --save_path generated_videos/
```

Sources: [inference.py:66-69](), [inference.py:17-24](), [README.md:79-81]()

## Code Implementation

The video task functionality is implemented through several key components in the codebase:

| Component | Purpose | Key Functions |
|-----------|---------|--------------|
| `vila_u.Video` | Loads and preprocesses video files | Constructor loads video from path |
| `model.generate_content()` | Handles both image and video understanding | Processes visual input with query |
| `model.generate_video_content()` | Specialized function for video generation | Generates video tokens from text prompt |
| `save_video()` | Utility function | Saves generated video frames to disk |

### Video Understanding Implementation

For video understanding, the workflow is:
1. Load video using `vila_u.Video(video_path)`
2. Generate response using `model.generate_content([video, query])`
3. Print the text response

### Video Generation Implementation

For video generation, the workflow is:
1. Generate video frames using `model.generate_video_content(prompt, cfg, generation_nums)`
2. Save the frames using `save_video(response, save_path)`

The `save_video` function:
- Takes the tensor of generated video frames
- Converts them to numpy arrays
- Concatenates frames horizontally
- Saves them as images with BGR color format for OpenCV compatibility

Sources: [inference.py:17-24](), [inference.py:58-62](), [inference.py:66-69]()

## Comparison with Image Tasks

While VILA-U uses a unified architecture for both image and video tasks, there are key differences in how videos are processed:

| Aspect | Image Processing | Video Processing |
|--------|------------------|-----------------|
| Input Format | Single frame | Sequence of frames |
| Temporal Dimension | Not present | Important for understanding actions and changes |
| Processing Complexity | Lower | Higher due to multiple frames |
| Generation Output | Single image | Sequence of related frames |

The unified approach allows VILA-U to leverage the same core components (vision tower, multimodal projector, language model) for both image and video tasks while adapting to the specific requirements of each modality.

Sources: [README.md:7-20](), [inference.py:53-73]()

---

