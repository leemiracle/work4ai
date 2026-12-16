<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 10 Tutorials & Best Practices · fetched 2026-11-19 -->

# Tutorials & Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/acestep-lyrics-transcription/SKILL.md](.claude/skills/acestep-lyrics-transcription/SKILL.md)
- [.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh](.claude/skills/acestep-lyrics-transcription/scripts/acestep-lyrics-transcription.sh)
- [.claude/skills/acestep-lyrics-transcription/scripts/config.example.json](.claude/skills/acestep-lyrics-transcription/scripts/config.example.json)
- [.claude/skills/acestep/SKILL.md](.claude/skills/acestep/SKILL.md)
- [.claude/skills/acestep/scripts/acestep.sh](.claude/skills/acestep/scripts/acestep.sh)
- [.claude/skills/acestep/scripts/config.example.json](.claude/skills/acestep/scripts/config.example.json)
- [README.md](README.md)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [acestep/ui/gradio/events/results/generation_task_type.py](acestep/ui/gradio/events/results/generation_task_type.py)
- [acestep/ui/gradio/events/results/generation_task_type_test.py](acestep/ui/gradio/events/results/generation_task_type_test.py)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/API.md](docs/en/API.md)
- [docs/en/GRADIO_GUIDE.md](docs/en/GRADIO_GUIDE.md)
- [docs/en/INFERENCE.md](docs/en/INFERENCE.md)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/en/ace_step_musicians_guide.md](docs/en/ace_step_musicians_guide.md)
- [docs/ja/API.md](docs/ja/API.md)
- [docs/ja/GRADIO_GUIDE.md](docs/ja/GRADIO_GUIDE.md)
- [docs/ja/INFERENCE.md](docs/ja/INFERENCE.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/API.md](docs/zh/API.md)
- [docs/zh/GRADIO_GUIDE.md](docs/zh/GRADIO_GUIDE.md)
- [docs/zh/INFERENCE.md](docs/zh/INFERENCE.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>



This page provides practical guidance for using ACE-Step 1.5 effectively. It covers parameter tuning strategies, workflow optimization techniques, and common usage patterns with code examples. For detailed API reference, see [API Reference](#9). For system architecture concepts, see [Core Architecture](#3). For LoRA training procedures, see [LoRA Training System](#6).

---

## Parameter Tuning Guide

This section provides a high-level overview of the parameters available for tuning music generation. For details, see [Parameter Tuning Guide](#10.1).

### Understanding GenerationParams Structure

The `GenerationParams` dataclass defines all configuration options for music generation. Understanding parameter categories helps you tune effectively.

**Parameter Categories:**

| Category | Key Parameters | Primary Use Case |
|----------|---------------|------------------|
| **Task & Instruction** | `task_type`, `instruction` | Defines the generation goal |
| **Audio Uploads** | `reference_audio`, `src_audio` | Input audio for tasks like cover or repaint |
| **LM Codes Hints** | `audio_codes` | Direct input of semantic tokens (advanced) |
| **Text Inputs** | `caption`, `lyrics`, `instrumental` | Content specification |
| **Music Metadata** | `vocal_language`, `bpm`, `keyscale`, `timesignature`, `duration` | Musical structure control |
| **DiT Synthesis** | `inference_steps`, `seed`, `guidance_scale`, `use_adg`, `cfg_interval_start`, `cfg_interval_end`, `shift`, `infer_method`, `timesteps` | Quality/speed tradeoff for the Diffusion Transformer |
| **Task-Specific** | `repainting_start`, `repainting_end`, `chunk_mask_mode`, `audio_cover_strength` | Parameters specific to repaint or cover tasks |
| **5Hz Language Model Parameters** | `thinking`, `lm_temperature`, `lm_cfg_scale`, `lm_top_k`, `lm_top_p`, `lm_negative_prompt`, `use_cot_metas`, `use_cot_caption`, `use_cot_lyrics`, `use_cot_language`, `use_constrained_decoding` | Controls the behavior of the Language Model for planning |
| **CoT Generated Values** | `cot_bpm`, `cot_keyscale`, `cot_timesignature`, `cot_duration`, `cot_vocal_language`, `cot_caption`, `cot_lyrics` | Outputs from the Chain-of-Thought reasoning |

Sources: [acestep/inference.py:159-219](), [docs/en/INFERENCE.md:157-219]()

### Parameter Decision Tree

This diagram illustrates the high-level flow of parameter usage based on the chosen task type and model configuration.

```mermaid
graph TD
    Start["Generation Request"]
    
    Start --> TaskType{"task_type?"}
    
    TaskType -->|"text2music"| TextMusic["Text-to-Music Path"]
    TaskType -->|"cover"| Cover["Cover Generation Path"]
    TaskType -->|"repaint"| Repaint["Repaint/Edit Path"]
    TaskType -->|"extract"| Extract["Stem Extraction Path"]
    TaskType -->|"lego"| Lego["Multi-Track Generation Path"]
    TaskType -->|"complete"| Complete["Audio Completion Path"]
    
    TextMusic --> UseLM{"thinking=true?"}
    UseLM -->|Yes| LMParams["LM Parameters<br/>lm_temperature: 0.85<br/>lm_cfg_scale: 2.0<br/>use_cot_metas: true<br/>use_cot_caption: true"]
    UseLM -->|No| SkipLM["Skip LM<br/>Use user metadata directly"]
    
    LMParams --> DiTParams["DiT Parameters"]
    SkipLM --> DiTParams
    
    DiTParams --> ModelType{"DiT Model?"}
    ModelType -->|"acestep-v15-turbo"| TurboSettings["inference_steps: 8<br/>guidance_scale: 7.0<br/>shift: 1.0<br/>infer_method: ode"]
    ModelType -->|"acestep-v15-base/sft"| BaseSettings["inference_steps: 32-100<br/>guidance_scale: 3.0-7.0"]
    
    Cover --> CoverParams["src_audio: required<br/>audio_cover_strength: 0.0-1.0"]
    Repaint --> RepaintParams["src_audio: required<br/>repainting_start/end<br/>caption: target content<br/>chunk_mask_mode: explicit"]
    Extract --> ExtractParams["src_audio: required<br/>instruction: extraction prompt<br/>LM is skipped for this task"]
    Lego --> LegoParams["src_audio: required<br/>caption: new layer content<br/>LM is used for planning"]
    Complete --> CompleteParams["src_audio: required<br/>LM is used for planning"]
    
    CoverParams --> PostProcess["Post-Processing"]
    RepaintParams --> PostProcess
    ExtractParams --> PostProcess
    LegoParams --> PostProcess
    CompleteParams --> PostProcess
    TurboSettings --> PostProcess
    BaseSettings --> PostProcess
    
    PostProcess --> Norm["audio_format: mp3/flac/wav<br/>use_random_seed: true/false"]
```

Sources: [acestep/inference.py:159-219](), [docs/en/INFERENCE.md:157-219](), [docs/en/GRADIO_GUIDE.md:104-180](), [acestep/ui/gradio/events/results/generation_task_type.py:20-32]()

### Basic Parameters: Caption and Lyrics

The `caption` and `lyrics` parameters are fundamental for guiding music generation.

**Caption Guidelines:**

The `caption` parameter is the primary creative prompt. For best results:

- **Style:** Be specific about genre, instruments, and mood.
- **Natural Language:** The LM-DiT architecture excels at understanding descriptive text like "a soft Bengali love song for a quiet evening" [docs/en/GRADIO_GUIDE.md:122-122]().
- **Formatting:** Use the `format_sample` or `format` API to let the 5Hz LM enhance your raw tags into structured prompts [docs/en/INFERENCE.md:132-149]().

**Lyrics Guidelines:**

The `lyrics` parameter controls vocal content and song structure:

- **Instrumental:** Check the `instrumental` toggle or use `[Instrumental]` tags [docs/en/GRADIO_GUIDE.md:115-115]().
- **Language:** Supports 50+ languages; specifying `vocal_language` helps the LM plan appropriate phonetics [docs/en/GRADIO_GUIDE.md:62-62]().

Sources: [docs/en/GRADIO_GUIDE.md:108-128](), [docs/en/INFERENCE.md:171-174]()

---

## Workflow Optimization

This section outlines best practices for optimizing generation speed, memory usage, and quality. For details, see [Workflow Optimization](#10.2).

### Hardware-Aware Configuration Workflow

The system automatically detects VRAM and assigns a "Tier" to optimize performance. This adaptive configuration ensures optimal settings are applied based on available hardware.

```mermaid
graph TD
    Detection["GPU Detection<br/>(e.g., `gpu_config.get_gpu_config` in `acestep/utils/gpu_config.py`)"]
    
    Detection --> Tier{"GPU Tier?"}
    
    Tier -->|"Tier 1-2<br/>≤6GB VRAM"| T0["DiT-Only Mode<br/>INIT_LLM=false<br/>quantization=int8<br/>offload_to_cpu=true<br/>LM Backend: pt/mlx (if applicable)"]
    
    Tier -->|"Tier 3-4<br/>6-12GB VRAM"| T1["Lightweight LM<br/>lm_model=acestep-5Hz-lm-0.6B<br/>LM Backend: vllm (NVIDIA) or pt/mlx<br/>offload_to_cpu=true"]
    
    Tier -->|"Tier 5-6a<br/>12-20GB VRAM"| T2["Standard LM<br/>lm_model=acestep-5Hz-lm-1.7B<br/>LM Backend: vllm (NVIDIA) or pt/mlx<br/>offload_to_cpu=true"]
    
    Tier -->|"Tier 6b+<br/>≥20GB VRAM"| T3["High Quality<br/>lm_model=acestep-5Hz-lm-4B<br/>LM Backend: vllm (NVIDIA) or pt/mlx<br/>offload_to_cpu=false<br/>quantization=none"]
    
    T0 --> Limits["Batch Size & Duration Limits<br/>(Adjusted dynamically)"]
    T1 --> Limits
    T2 --> Limits
    T3 --> Limits
    
    Limits --> ConfigComplete["Service Initialization<br/>(e.g., `AceStepHandler.initialize_service`, `LLMHandler.initialize`)"]
```

Sources: [docs/en/GRADIO_GUIDE.md:64-81](), [docs/en/UI_SUPPORT.md:72]()

### Memory Optimization Techniques

**CPU Offload & Quantization:**

For low-VRAM systems, these are managed via environment variables or UI toggles:

- **Offload to CPU:** Moves models to system RAM when idle. Automatically enabled on GPUs < 20GB [docs/en/GRADIO_GUIDE.md:75-75]().
- **INT8 Quantization:** Reduces DiT VRAM footprint. Enabled by default on GPUs < 20GB [docs/en/GRADIO_GUIDE.md:77-77]().
- **LM Backend:** Use `vllm` for speed on NVIDIA GPUs with ≥8GB VRAM; fallback to `pt` (PyTorch) for lower memory or other platforms [docs/en/GRADIO_GUIDE.md:65-65]().

Sources: [docs/en/GRADIO_GUIDE.md:70-81](), [docs/en/INSTALL.md:171-178]()

---

## Training a Custom LoRA

ACE-Step 1.5 allows fine-tuning the DiT model using LoRA adapters to capture specific styles or timbres. For details, see [Training a Custom LoRA](#10.3).

### Training Workflow

- **Data Requirements:** Works with as few as 8 songs; a 1-hour session on an RTX 3090 is typical for a basic style LoRA [README.md:79-79]().
- **Compatibility Note:** LoRA adapters cannot be loaded on quantized (INT8) models. Ensure **INT8 Quantization** is set to **None** before loading an adapter [docs/en/GRADIO_GUIDE.md:91-92]().

Sources: [README.md:79-79](), [docs/en/GRADIO_GUIDE.md:82-92]()

---

## Common Patterns & Examples

This section provides common usage patterns and examples for various generation tasks. For details, see [Common Patterns & Examples](#10.4).

### Pattern 1: Simple Text-to-Music (API)

**Use Case:** Submit a natural language query and let the LM handle the planning. This uses the `sample_mode` API parameter.

```python
import requests

# Submit task using the 'simple_mode' logic
resp = requests.post("http://localhost:8001/release_task", json={
    "sample_mode": True,
    "sample_query": "upbeat electronic dance music with heavy bass drops",
    "thinking": True,
    "duration": 30
})
task_id = resp.json()["data"]["task_id"]
```

Sources: [docs/en/API.md:150-152](), [docs/en/GRADIO_GUIDE.md:108-119](), [.claude/skills/acestep/SKILL.md:74-74]()

### Pattern 2: Local Audio Editing (Repaint)

**Use Case:** Regenerate a specific time segment of audio while keeping the rest intact. This is achieved using the `repaint` task type.

| Parameter | Value |
|-----------|-------|
| `task_type` | `"repaint"` |
| `src_audio` | Path to source file |
| `repainting_start` | Start time in seconds |
| `repainting_end` | End time in seconds |
| `caption` | Description of the desired content for the repainted section |

Sources: [docs/en/GRADIO_GUIDE.md:156-168](), [docs/en/INFERENCE.md:194-195](), [.claude/skills/acestep/SKILL.md:101-101]()

### Pattern 3: Style Transfer (Remix)

**Use Case:** Transform existing audio by maintaining its melodic structure but changing its style. This is handled by the `cover` task type.

- Set `task_type` to `"cover"`.
- Provide `src_audio` as the reference.
- Adjust `audio_cover_strength` (0.0 to 1.0) to control how closely the output follows the source's structure [docs/en/GRADIO_GUIDE.md:151-151]().

Sources: [docs/en/GRADIO_GUIDE.md:142-155](), [docs/en/INFERENCE.md:196-196](), [.claude/skills/acestep/SKILL.md:98-98]()

---

