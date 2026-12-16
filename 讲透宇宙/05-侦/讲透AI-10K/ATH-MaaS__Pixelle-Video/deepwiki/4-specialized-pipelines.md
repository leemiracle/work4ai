<!-- source: DeepWiki mcp.deepwiki.com · repo ATH-MaaS/Pixelle-Video · page 4 Specialized Pipelines · fetched 2026-11-19 -->

# Specialized Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pixelle_video/pipelines/asset_based.py](pixelle_video/pipelines/asset_based.py)
- [pixelle_video/services/api_asset_analysis.py](pixelle_video/services/api_asset_analysis.py)
- [pixelle_video/services/api_services/vlm_client.py](pixelle_video/services/api_services/vlm_client.py)
- [pixelle_video/services/api_services/vlm_dashscope.py](pixelle_video/services/api_services/vlm_dashscope.py)
- [pixelle_video/services/media.py](pixelle_video/services/media.py)
- [web/pipelines/action_transfer.py](web/pipelines/action_transfer.py)
- [web/pipelines/asset_based.py](web/pipelines/asset_based.py)
- [web/pipelines/digital_human.py](web/pipelines/digital_human.py)
- [web/pipelines/i2v.py](web/pipelines/i2v.py)

</details>



Beyond standard text-to-video generation, Pixelle-Video provides three specialized pipelines designed for professional content creation using existing assets, digital human synthesis, and motion transfer. These pipelines extend the `LinearVideoPipeline` [pixelle_video/pipelines/asset_based.py:43-43]() or use custom UI orchestrators to handle complex multi-stage workflows.

## 4.1 Asset-Based Pipeline
The Asset-Based Pipeline is designed for users who have a library of existing images and videos and wish to transform them into a cohesive marketing video with AI-generated narrations and background music.

*   **VLM Analysis**: Uses `APIAssetAnalysisService` [pixelle_video/services/api_asset_analysis.py:25-25]() to analyze uploaded assets via Vision-Language Models (VLMs) like Qwen-VL [pixelle_video/services/api_services/vlm_dashscope.py:21-21](). It generates descriptive metadata for each asset.
*   **Asset Indexing**: Builds an in-memory `asset_index` [pixelle_video/pipelines/asset_based.py:85-85]() that maps user intent to the most relevant uploaded media.
*   **Workflow Execution**: Supports animating static images via Image-to-Video (I2V) workflows or directly using video clips within the final assembly.

For implementation details on asset analysis and scene matching, see [Asset-Based Pipeline](#4.1).

**Pipeline to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent & Assets"]
    end

    subgraph "Code Entity Space"
        UI["AssetBasedPipelineUI"]
        Core["AssetBasedPipeline"]
        VLM["APIAssetAnalysisService"]
        Index["asset_index (Dict)"]
    end

    UserIntent --> UI
    UI --> Core
    Core -- "analyzes via" --> VLM
    VLM -- "populates" --> Index
    Index -- "guides" --> Core
```
Sources: [web/pipelines/asset_based.py:43-47](), [pixelle_video/pipelines/asset_based.py:70-85](), [pixelle_video/services/api_asset_analysis.py:25-58]()

## 4.2 Digital Human Pipeline
The Digital Human Pipeline focuses on creating "talking head" videos. It orchestrates a complex sequence involving character synthesis, script generation, and lip-syncing.

*   **Multi-Stage Workflow**: The pipeline typically follows a three-step process:
    1.  **Character Synthesis**: Generating or using a provided character image.
    2.  **Audio Generation**: Converting an LLM-generated script into speech via `TTSService`.
    3.  **Lip-Sync**: Using specialized ComfyUI workflows (e.g., `digital_combination.json`) to synchronize the character's mouth movements with the audio [web/pipelines/digital_human.py:152-152]().
*   **UI Modes**: Supports both standard "digital" and "customize" modes for varying levels of control over the character's appearance and background [web/pipelines/digital_human.py:151-154]().

For details on the lip-sync orchestration and character customization, see [Digital Human Pipeline](#4.2).

**Digital Human Logic Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        UI["DigitalHumanPipelineUI"]
        W1["digital_image.json (Character)"]
        W2["digital_combination.json (Lip-Sync)"]
        TTS["TTSService"]
    end

    UI --> W1
    UI --> TTS
    W1 --> W2
    TTS --> W2
    W2 --> FinalVideo["Final Talking Head Video"]
```
Sources: [web/pipelines/digital_human.py:26-32](), [web/pipelines/digital_human.py:150-155]()

## 4.3 Action Transfer & Image-to-Video Pipelines
These pipelines provide focused creative tools for animating static content or transferring motion between subjects.

*   **Action Transfer**: The `ActionTransferPipelineUI` [web/pipelines/action_transfer.py:28-28]() extracts motion from a reference video and applies it to a target image. It relies on workflows prefixed with `af_` (Action Follow) [web/pipelines/action_transfer.py:186-186]().
*   **Image-to-Video (I2V)**: The `ImageToVideoPipelineUI` [web/pipelines/i2v.py:27-27]() animates a single static image based on a text prompt. It filters for workflows prefixed with `i2v_` [web/pipelines/i2v.py:86-86]() or API models with `first_frame_i2v` capabilities [web/pipelines/i2v.py:79-79]().

For details on motion extraction and I2V parameter mapping, see [Action Transfer & Image-to-Video Pipelines](#4.3).

| Pipeline | UI Class | Workflow Prefix | Key Input |
| :--- | :--- | :--- | :--- |
| **Action Transfer** | `ActionTransferPipelineUI` | `af_*` | Reference Video + Target Image |
| **Image-to-Video** | `ImageToVideoPipelineUI` | `i2v_*` | Target Image + Text Prompt |

Sources: [web/pipelines/action_transfer.py:28-34](), [web/pipelines/i2v.py:27-33](), [web/pipelines/i2v.py:82-87]()

---

