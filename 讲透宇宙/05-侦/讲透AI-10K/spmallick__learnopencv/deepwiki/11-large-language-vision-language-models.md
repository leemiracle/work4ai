<!-- source: DeepWiki mcp.deepwiki.com · repo spmallick/learnopencv · page 11 Large Language & Vision-Language Models · fetched 2026-11-19 -->

# Large Language & Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md](MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md)
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt](MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt)
- [Moondream-Cloud-API/readme.md](Moondream-Cloud-API/readme.md)

</details>



This page provides a high-level overview of the Large Language Model (LLM) and Vision-Language Model (VLM) tutorials available in the LearnOpenCV repository. These tutorials cover various aspects, including model inference, fine-tuning, Retrieval-Augmented Generation (RAG) pipelines, and agentic AI applications. The goal is to equip users with the knowledge to implement and deploy these advanced AI models for diverse computer vision and natural language processing tasks.

For detailed information on specific topics, please refer to the child pages linked below.

## Vision-Language Model Inference

This section introduces tutorials focused on performing inference with Vision-Language Models (VLMs) for image and video understanding tasks. These tutorials demonstrate how to utilize various VLM architectures, such as MiniCPM-o, Moondream, LLaVA, and Qwen3-VL, to extract insights from visual data. It also covers applications like object detection using VLMs.

For details, see [Vision-Language Model Inference](#11.1).

### MiniCPM-o 4.5 for Real-Time Video Understanding

The repository includes a tutorial on MiniCPM-o 4.5, a 9B omni-modal model capable of processing video and audio streams and generating speech in real-time. This tutorial explores its full-duplex streaming capabilities across various real-world scenarios, such as live sports commentary, behavioral narration, cooking narration, real-time question answering, and voice cloning. The core streaming pipeline involves several steps, including `strip_video_audio`, `get_video_frame_audio_segments`, `build_audio_chunks_qa`, `run_mode`, `generate_duplex_video`, and `overlay_user_questions` [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:42-51]().

#### MiniCPM-o Streaming Pipeline
```mermaid
graph TD
    A["Source Video + Audio"] --> B["strip_video_audio()"]
    B --> C["Silent Video"]
    B --> D["get_video_frame_audio_segments()"]
    D --> E["Video Frames"]
    D --> F["Audio Segments"]
    F --> G{"Q&A Only?"}
    G -- "Yes" --> H["build_audio_chunks_qa()"]
    G -- "No" --> I["Original Audio Chunks"]
    H --> J["Injected Audio Chunks"]
    J --> K["run_mode()"]
    I --> K
    E --> K["run_mode()"]
    K --> L["MiniCPM-o 4.5 Model"]
    L --> M["Generated Speech"]
    C --> N["generate_duplex_video()"]
    M --> N
    N --> O["Final Output Video"]
    O --> P{"Overlay Questions?"}
    P -- "Yes" --> Q["overlay_user_questions()"]
    Q --> R["Final Video with Overlays"]
    P -- "No" --> R
```
Sources:
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:42-51]()

### Moondream Cloud API for Grounded Vision Skills

Another tutorial demonstrates the Moondream Cloud API, showcasing how to unlock five grounded vision skills using a single image. These skills include `caption` (generating descriptions), `query` (structured information extraction), `detect` (bounding box detection), `point` (fine-grained location identification), and `segment` (precise mask generation) [Moondream-Cloud-API/readme.md:9-13](). The tutorial uses the `Moondream3.ipynb` notebook to illustrate these capabilities [Moondream-Cloud-API/readme.md:7]().

#### Moondream Cloud API Workflow
```mermaid
graph TD
    A["Input Image"] --> B["Moondream Cloud API"]
    B -- "API Key" --> C["Moondream Console"]
    B --> D["caption()"]
    B --> E["query()"]
    B --> F["detect()"]
    B --> G["point()"]
    B --> H["segment()"]
    D --> I["Short/Normal/Long Descriptions"]
    E --> J["Structured JSON Output"]
    F --> K["Bounding Boxes"]
    G --> L["Fine-grained Locations"]
    H --> M["Precise Masks"]
```
Sources:
- [Moondream-Cloud-API/readme.md:9-13]()

## RAG & Agentic AI Pipelines

This section covers tutorials on building Retrieval-Augmented Generation (RAG) pipelines and agentic AI applications. These tutorials leverage frameworks like LangChain and LangGraph, integrate with vector databases, and explore multimodal RAG with models such as ColPali and Gemini for document and video analysis.

For details, see [RAG & Agentic AI Pipelines](#11.2).

---

