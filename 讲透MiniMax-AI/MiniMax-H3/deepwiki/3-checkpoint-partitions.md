<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-H3 · page 3 Checkpoint Partitions · fetched 2026-12-14 -->

# Checkpoint Partitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FL2VA/audio_vae/dac_audio_vae.py](FL2VA/audio_vae/dac_audio_vae.py)
- [README.md](README.md)
- [Ref2VA/audio_vae/dac_audio_vae.py](Ref2VA/audio_vae/dac_audio_vae.py)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)
- [requirements.txt](requirements.txt)

</details>



The MiniMax-H3 system is distributed across two self-contained model checkpoint partitions: **FL2VA** (First-and-Last-to-Video-Audio) and **Ref2VA** (Reference-to-Video-Audio). Each partition is organized as a complete, independent directory structure compatible with the `diffusers` library, wired together by a `model_index.json` file that maps components to the `MiniMaxH3Pipeline` [README.md:66-75]().

## Partition Architecture

Both partitions share a standardized directory structure. This modularity allows the `MiniMaxH3Pipeline` to dynamically load the specific transformer weights, VAEs, and text encoders required for different generation tasks [README.md:80-86]().

### Common Directory Structure
Regardless of the partition, the following subdirectories are present:
*   `audio_vae`: Contains the `DacAudioVAE` implementation, combining a waveform encoder and a BigVGAN decoder [FL2VA/audio_vae/dac_audio_vae.py:134-146]().
*   `video_vae`: The `MiniMaxH3VideoVAE` for spatial-temporal video compression.
*   `transformer`: The 33B-parameter `MiniMaxH3DiTModel`.
*   `text_encoder`: The Qwen3-VL-32B based multimodal encoder [requirements.txt:20-23]().
*   `processor` & `tokenizer`: Multimodal signal processing and `Qwen2TokenizerFast` tokenization.
*   `scheduler`: Diffusion noise schedules (e.g., `MiniMaxH3Scheduler`).

### Wiring via model_index.json
The `model_index.json` file serves as the entry point for the `diffusers` library. It defines the `_class_name` (typically `MiniMaxH3Pipeline`) and specifies which local subdirectories correspond to which pipeline components, enabling loading via `ModularPipeline.from_pretrained` [README.md:80-86]().

Sources: [README.md:66-86](), [FL2VA/audio_vae/dac_audio_vae.py:134-146](), [requirements.txt:20-23]()

## Code-to-System Mapping

The following diagrams illustrate how the logical checkpoint partitions map to the underlying class structures and file organization within the codebase.

### Pipeline Component Resolution
This diagram shows how the `MiniMaxH3Pipeline` acts as the orchestrator for the components defined in a checkpoint partition.

```mermaid
graph TD
    subgraph "Checkpoint Directory (FL2VA or Ref2VA)"
        MI["model_index.json"]
        T_DIR["/transformer"]
        V_DIR["/video_vae"]
        A_DIR["/audio_vae"]
        E_DIR["/text_encoder"]
    end

    subgraph "Code Entity Space (MiniMax-H3)"
        Pipe["MiniMaxH3Pipeline"]
        DiT["MiniMaxH3DiTModel"]
        VVAE["MiniMaxH3VideoVAE"]
        AVAE["DacAudioVAE"]
        Enc["MiniMaxH3Qwen3VLHFEncoder"]
    end

    MI -- "defines class" --> Pipe
    T_DIR -- "loads into" --> DiT
    V_DIR -- "loads into" --> VVAE
    A_DIR -- "loads into" --> AVAE
    E_DIR -- "loads into" --> Enc
    
    Pipe -- "owns" --> DiT
    Pipe -- "owns" --> VVAE
    Pipe -- "owns" --> AVAE
    Pipe -- "owns" --> Enc
```
Sources: [README.md:80-86](), [FL2VA/audio_vae/dac_audio_vae.py:134-146]()

### Multimodal Input Routing
This diagram bridges the Natural Language "Task Space" to the "Code Execution Space" based on the active partition and deployment configuration.

```mermaid
graph LR
    subgraph "Natural Language Space"
        T2VA["Text-to-Video"]
        FL2VA_Task["First/Last Frame to Video"]
        Ref2VA_Task["Multi-Reference Video"]
    end

    subgraph "Code Entity Space"
        FL_Part["H3-Base-FL2VA"]
        Ref_Part["H3-Base-Ref2VA"]
        SGL["sglang serve --model-variant"]
    end

    T2VA --> FL_Part
    FL2VA_Task --> FL_Part
    Ref2VA_Task --> Ref_Part

    FL_Part --> SGL
    Ref_Part --> SGL
```
Sources: [README.md:80-86]()

## FL2VA Partition

The **FL2VA** (First-and-Last-frame mode) partition is optimized for generating video sequences based on minimal visual anchoring. It supports:
*   **Text-to-Video (T2VA):** Zero image inputs.
*   **I2VA:** Single image input (first or last frame).
*   **FL2VA:** Two image inputs (both first and last frames).

This partition is the default for standard 768p generation where the user provides a prompt and optional start/end frames to guide the motion [README.md:84]().

For technical details on loading and task specifications, see [FL2VA Partition](#3.1).

Sources: [README.md:84]()

## Ref2VA Partition

The **Ref2VA** (Omni-reference mode) partition is a specialized variant designed for complex multimodal context understanding. It allows for high-density reference inputs, supporting up to 12 mixed multimodal files [README.md:85]().

**Supported Reference Limits:**
*   **Images:** Up to 9 images.
*   **Videos:** Up to 3 clips (2–15s each).
*   **Audio:** Up to 3 clips (total duration ≤ 15s).

This partition uses the same 33B transformer architecture but is weighted to prioritize the relationship between multiple disparate reference points and the final output [README.md:85]().

For technical details on reference packing and mixed-input generation, see [Ref2VA Partition](#3.2).

Sources: [README.md:85]()

---

