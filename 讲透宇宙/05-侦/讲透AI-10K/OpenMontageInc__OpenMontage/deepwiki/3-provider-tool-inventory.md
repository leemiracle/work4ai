<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · page 3 Provider & Tool Inventory · fetched 2026-11-19 -->

# Provider & Tool Inventory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tools/test_explicit_route_open_model.py](tests/tools/test_explicit_route_open_model.py)
- [tests/tools/test_image_selector_hooks.py](tests/tools/test_image_selector_hooks.py)
- [tests/tools/test_piper_routing_consolidation.py](tests/tools/test_piper_routing_consolidation.py)
- [tests/tools/test_piper_tts.py](tests/tools/test_piper_tts.py)
- [tests/tools/test_seedream_image.py](tests/tools/test_seedream_image.py)
- [tests/tools/test_video_selector_routing.py](tests/tools/test_video_selector_routing.py)
- [tools/audio/piper_tts.py](tools/audio/piper_tts.py)
- [tools/graphics/image_selector.py](tools/graphics/image_selector.py)
- [tools/graphics/seedream_image.py](tools/graphics/seedream_image.py)
- [tools/provider_routing.py](tools/provider_routing.py)
- [tools/video/video_selector.py](tools/video/video_selector.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the `tools/` package within OpenMontage. The package houses capability selectors, provider adapters (cloud APIs and local backends), and distinct capability families (video, graphics, audio, stock media, editing, and enhancement). As a PARENT page, this document outlines the overarching architecture of provider routing and tool discovery; for deep implementation details, refer to the respective child pages linked throughout.

Sources: [tools/video/video_selector.py:1-6](), [tools/graphics/image_selector.py:1-5]()

---

## 3.1 Selectors & Provider Routing

Capability selectors (`VideoSelector`, `ImageSelector`, `tts_selector`, and `screen_capture_selector`) dynamically route production requests between generative cloud APIs, local runtimes, and stock corpora. Provider discovery is automatic via the tool registry (`BaseTool` subclass scanning), requiring no manual selector modifications when adding new providers [tools/video/video_selector.py:1-6](), [tools/graphics/image_selector.py:1-5](). 

Routing relies on explicit constraint filtering (`filter_explicit_route`), weighted scoring, and a preferred-provider score-gap gate (`PREFERRED_PROVIDER_GAP = 0.15`) that honors user preferences unless a preferred provider falls drastically below top-ranked alternatives [tools/video/video_selector.py:44-101](), [tools/provider_routing.py:6-89]().

```mermaid
graph TD
    sub0["Natural Language Space"]
    NL1["User Prompt & Preferences"] --> NL2["Operation & Constraints"]
    
    sub1["Code Entity Space"]
    NL2 --> TS["VideoSelector / ImageSelector"]
    TS --> FER["filter_explicit_route(inputs, candidates)"]
    FER --> SR["lib.scoring.rank_providers"]
    SR --> TR["ToolResult / Selected BaseTool"]
    
    style NL1 fill:none,stroke:#333,stroke-width:2px
    style TS fill:none,stroke:#333,stroke-width:2px
    style FER fill:none,stroke:#333,stroke-width:2px
    style SR fill:none,stroke:#333,stroke-width:2px
    style TR fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Routing flow from natural language parameters to concrete tool execution.*

For details, see [Selectors & Provider Routing](#3.1).

Sources: [tools/video/video_selector.py:1-101](), [tools/provider_routing.py:6-89](), [tests/tools/test_video_selector_routing.py:1-35]()

---

## 3.2 Video Generation Providers

The `tools/video/` directory contains adapters for leading cloud video generation models including Veo, Kling, MiniMax, Sora, Seedance, Jimeng, Hunyuan, Runway, Pika, Grok, and Gemini Omni. These adapters share common polling loops, asynchronous task queues, asset upload helpers, and reference-conditioned payload formatting.

For details, see [Video Generation Providers](#3.2).

Sources: [tools/video/video_selector.py:22-64]()

---

## 3.3 Image Generation & Graphics Tools

The `tools/graphics/` package provides adapters for high-fidelity image generation and layout design tools such as Imagen, OpenAI image, Seedream (`SeedreamImage`), Recraft, Minimax/Hunyuan image, and local diffusion backends. It also houses specialized tools for diagram generation (`diagram_gen`), mathematical animations (`math_animate`), code snippets, showcase cards, and Atlas cloud rendering integration.

```mermaid
graph TD
    sub2["Natural Language Space"]
    NL_IMG["Image Prompt & Dimensions"] --> SEL["ImageSelector"]
    
    sub3["Code Entity Space"]
    SEL --> FER_IMG["filter_explicit_route"]
    FER_IMG --> SDI["SeedreamImage.execute()"]
    FER_IMG --> LOC["LocalDiffusion.execute()"]
    SDI --> RES["ToolResult (Artifacts)"]
    LOC --> RES
    
    style NL_IMG fill:none,stroke:#333,stroke-width:2px
    style SEL fill:none,stroke:#333,stroke-width:2px
    style FER_IMG fill:none,stroke:#333,stroke-width:2px
    style SDI fill:none,stroke:#333,stroke-width:2px
    style LOC fill:none,stroke:#333,stroke-width:2px
    style RES fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Image generation tool selection and execution dispatch.*

For details, see [Image Generation & Graphics Tools](#3.3).

Sources: [tools/graphics/image_selector.py:34-62](), [tools/graphics/seedream_image.py:23-40]()

---

## 3.4 Audio: TTS, Music & Mixing

Audio tools manage text-to-speech (TTS), background music synthesis, and audio mixing/enhancement. TTS providers include Google, ElevenLabs, Azure, Piper (`PiperTTS`), Fish, Inworld, Dashscope, and OpenAI. Music generation adapters interface with Lyria, Pixabay, and Freesound. The suite also incorporates `AudioMixer`, `AudioEnhance`, and acoustic energy analyzers.

For details, see [Audio: TTS, Music & Mixing](#3.4).

Sources: [tools/audio/piper_tts.py:26-65]()

---

## 3.5 ComfyUI Local Backend

The `ComfyUIClient` manages local node-graph execution via a robust submit/poll and WebSocket protocol. It bundles pre-configured workflows for image, video, and music generation, interacts with partner custom nodes, provides setup diagnostics, and reports hardware/VRAM availability.

For details, see [ComfyUI Local Backend](#3.5).

Sources: [tools/base_tool.py:1-30]()

---

## 3.6 Stock Media Sources & Clip Cache

Stock media ingestion utilizes a unified stock source adapter protocol supporting numerous public-domain and commercial providers. Queries flow through a cascading search filter backed by the `ClipCache` LRU store, supported by corpus builders and embedders for semantic retrieval.

For details, see [Stock Media Sources & Clip Cache](#3.6).

Sources: [tools/video/video_selector.py:47-64]()

---

## 3.7 Editing, Enhancement & Analysis Tools

Post-processing utilities encompass a comprehensive media manipulation toolkit: silence cutters, trimmers, stitchers, auto-reframers, green screen keys, upscale/face restorers, color graders, subtitle renderers, scene detectors, frame samplers, video understanding pipelines, the MiniCut CLI, export bundle packagers, and screen capture tools.

For details, see [Editing, Enhancement & Analysis Tools](#3.7).

Sources: [tools/base_tool.py:1-40]()

---

