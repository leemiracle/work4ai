<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step · page 4 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/gui.py](acestep/gui.py)
- [acestep/ui/components.py](acestep/ui/components.py)

</details>



ACE-Step provides three user-facing interfaces for music generation: a Gradio web interface, a command-line interface (CLI), and a Colab notebook. All three interfaces serve as frontends to the core `ACEStepPipeline` class and support the same generation tasks and parameters. This page provides an overview of these interfaces and their common structure. For detailed documentation of individual interfaces, see [Gradio Web Interface](#4.1), [Command-line Interface](#4.2), and [Colab Notebooks](#4.3).

## Interface Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["acestep CLI Command<br/>acestep.gui:main"]
        GRADIO["Gradio Web UI<br/>create_main_demo_ui()"]
        COLAB["Colab Notebook<br/>inference.ipynb"]
    end
    
    subgraph "Common Components"
        SAMPLER["DataSampler<br/>acestep.data_sampler:DataSampler"]
        PARAMS["Parameter Processing<br/>format, duration, seeds, etc."]
    end
    
    subgraph "Core Pipeline"
        PIPELINE["ACEStepPipeline<br/>acestep.pipeline_ace_step:ACEStepPipeline"]
        
        subgraph "Initialization Options"
            CKPT["checkpoint_dir"]
            DTYPE["dtype: bfloat16/float32"]
            COMPILE["torch_compile"]
            OFFLOAD["cpu_offload"]
            DECODE["overlapped_decode"]
        end
    end
    
    subgraph "Output"
        AUDIO["Generated Audio<br/>WAV/MP3/FLAC/OGG"]
        JSON["Metadata JSON<br/>Parameters + Seeds"]
    end
    
    CLI --> SAMPLER
    CLI --> PIPELINE
    GRADIO --> PIPELINE
    COLAB --> CLI
    
    SAMPLER --> PARAMS
    PARAMS --> PIPELINE
    
    CKPT --> PIPELINE
    DTYPE --> PIPELINE
    COMPILE --> PIPELINE
    OFFLOAD --> PIPELINE
    DECODE --> PIPELINE
    
    PIPELINE --> AUDIO
    PIPELINE --> JSON
```

**Sources:** [acestep/ui/components.py:1-949](), [acestep/gui.py:12-79](), [acestep/pipeline_ace_step.py:1-100]()

All interfaces converge on `ACEStepPipeline` as the central orchestrator. The CLI and Gradio UI directly instantiate this pipeline, while the Colab notebook wraps the CLI command. Initialization parameters (`torch_compile`, `cpu_offload`, `overlapped_decode`) are set at pipeline creation time, while generation parameters are passed during inference.

## Interface Comparison

| Feature | CLI (`acestep` / `gui.py`) | Gradio Web UI | Colab Notebook |
|---------|------------------------------|---------------|----------------|
| **Entry Point** | `python -m acestep.gui` or `acestep` command | `acestep --port 7865` | Cell execution in browser |
| **Primary Use Case** | Server launch, automation, scripting | Interactive exploration, parameter tuning | Zero-setup experimentation |
| **Parameter Input** | Command-line flags | Web form with sliders/textboxes | Web form (via Gradio) |
| **Task Support** | Entry point for UI | All 6 tasks (text2music, retake, repaint, edit, extend, audio2audio) | All tasks (via Gradio) |
| **Sample Data** | Via `DataSampler.sample()` | Built-in genre presets and examples | Built-in (via Gradio) |
| **Output Location** | `ACE_OUTPUT_DIR` env or `./outputs` | `ACE_OUTPUT_DIR` env or `./outputs` | `/content/ACE-Step/outputs` |
| **GPU Configuration** | `--device_id` flag | Automatic detection via `device_id` | Colab runtime selection |
| **Share/Distribute** | Output files only | `--share` flag for public URL | Public Gradio link via `--share True` |

**Sources:** [acestep/gui.py:12-50](), [acestep/ui/components.py:89-949]()

## Common Pipeline Initialization

All interfaces initialize `ACEStepPipeline` with the same set of options defined in the `main` function of the GUI entry point:

```mermaid
flowchart LR
    subgraph "Initialization Parameters"
        CKPT_DIR["checkpoint_path<br/>Path to model weights"]
        DTYPE_OPT["bf16 flag<br/>bfloat16 or float32"]
        COMPILE_OPT["torch_compile<br/>Enable torch.compile()"]
        OFFLOAD_OPT["cpu_offload<br/>Enable CPU offloading"]
        DECODE_OPT["overlapped_decode<br/>Sliding window decode"]
    end
    
    subgraph "ACEStepPipeline Constructor"
        INIT["ACEStepPipeline.__init__()"]
    end
    
    subgraph "Loaded Components"
        TRANSFORMER["transformer: ACEStepTransformer2DModel"]
        DCAE["dcae: MusicDCAE"]
        TEXTENC["text_encoder: UMT5EncoderModel"]
        SCHEDULER["scheduler: Flow Match Scheduler"]
    end
    
    CKPT_DIR --> INIT
    DTYPE_OPT --> INIT
    COMPILE_OPT --> INIT
    OFFLOAD_OPT --> INIT
    DECODE_OPT --> INIT
    
    INIT --> TRANSFORMER
    INIT --> DCAE
    INIT --> TEXTENC
    INIT --> SCHEDULER
```

**Sources:** [acestep/gui.py:50-67](), [acestep/pipeline_ace_step.py:38-95]()

Initialization logic in `acestep/gui.py`:
```python
model_demo = ACEStepPipeline(
    checkpoint_dir=checkpoint_path,
    dtype="bfloat16" if bf16 else "float32",
    torch_compile=torch_compile,
    cpu_offload=cpu_offload,
    overlapped_decode=overlapped_decode
)
```
[acestep/gui.py:61-67]()

## Generation Parameter Flow

```mermaid
flowchart TB
    subgraph "User Input"
        PROMPT["prompt: Tags/Description"]
        LYRICS["lyrics: Structured Text"]
        DURATION["audio_duration: -1 to 240s"]
        FORMAT["format: wav/mp3/flac/ogg"]
    end
    
    subgraph "Basic Generation Settings"
        STEPS["infer_step: 1-200"]
        GUIDANCE["guidance_scale: 0-30"]
        SCHED["scheduler_type: euler/heun/pingpong"]
        CFG["cfg_type: cfg/apg/cfg_star"]
    end
    
    subgraph "Advanced Settings"
        OMEGA["omega_scale: Granularity"]
        INTERVAL["guidance_interval: 0-1"]
        DECAY["guidance_interval_decay"]
        SEEDS["manual_seeds: Optional"]
        ERG["use_erg_*: ERG flags"]
    end
    
    subgraph "Task-Specific"
        TASK["task: text2music/retake/repaint/edit/extend/audio2audio"]
        VARIANCE["retake_variance: 0-1"]
        REPAINT_TIME["repaint_start/end: Time range"]
        EDIT_PARAMS["edit_n_min/n_max: Edit strength"]
        REF_AUDIO["ref_audio_input: Reference file"]
    end
    
    subgraph "Pipeline Call"
        CALL["ACEStepPipeline.__call__(...)"]
    end
    
    PROMPT --> CALL
    LYRICS --> CALL
    DURATION --> CALL
    FORMAT --> CALL
    
    STEPS --> CALL
    GUIDANCE --> CALL
    SCHED --> CALL
    CFG --> CALL
    
    OMEGA --> CALL
    INTERVAL --> CALL
    DECAY --> CALL
    SEEDS --> CALL
    ERG --> CALL
    
    TASK --> CALL
    VARIANCE --> CALL
    REPAINT_TIME --> CALL
    EDIT_PARAMS --> CALL
    REF_AUDIO --> CALL
```

**Sources:** [acestep/ui/components.py:112-310](), [acestep/pipeline_ace_step.py:102-150]()

## Core Parameter Categories

### Required Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `audio_duration` | `float` | `-1` | Duration in seconds. -1 means random (30-240s) |
| `prompt` | `str` | Required | Tags, descriptions, or scene descriptions (comma-separated) |
| `lyrics` | `str` | Required | Structured lyrics with `[verse]`, `[chorus]`, `[bridge]` tags |

**Sources:** [acestep/ui/components.py:112-171]()

### Generation Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `infer_step` | `int` | `60` | Number of diffusion steps (1-200) |
| `guidance_scale` | `float` | `15.0` | Overall guidance scale (0-30) |
| `guidance_scale_text` | `float` | `0.0` | Separate text guidance (CFG only) |
| `guidance_scale_lyric` | `float` | `0.0` | Separate lyric guidance (CFG only) |
| `scheduler_type` | `str` | `"euler"` | Scheduler: `euler`, `heun`, `pingpong` |
| `cfg_type` | `str` | `"apg"` | Guidance type: `cfg`, `apg`, `cfg_star` |

**Sources:** [acestep/ui/components.py:194-228]()

### Advanced Tuning Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `omega_scale` | `float` | `10.0` | Granularity scale. Higher values reduce artifacts |
| `guidance_interval` | `float` | `0.5` | Apply guidance only during middle steps |
| `guidance_interval_decay` | `float` | `0.0` | Decay guidance scale over interval |
| `min_guidance_scale` | `float` | `3.0` | Minimum guidance scale for decay |
| `use_erg_tag` | `bool` | `True` | Apply ERG to tag encoder attention |
| `use_erg_lyric` | `bool` | `False` | Apply ERG to lyric encoder attention |
| `use_erg_diffusion` | `bool` | `True` | Apply ERG to diffusion model attention |
| `manual_seeds` | `str` | `None` | Comma-separated seeds (e.g., "1,2,3,4") |

**Sources:** [acestep/ui/components.py:237-310]()

## Task Mode Parameters

Different generation tasks require specific parameters which are exposed in the Gradio UI:

| Task | Additional Parameters | Range/Type |
|------|----------------------|------------|
| **retake** | `retake_variance` | `0.0-1.0` (noise mixing ratio) |
|  | `retake_seeds` | Comma-separated integer seeds |
| **repaint** | `repaint_start` | `0.0-240.0` (seconds) |
|  | `repaint_end` | `0.0-240.0` (seconds) |
|  | `src_audio_path` | File path to source audio |
| **edit** | `edit_target_prompt` | New prompt string |
|  | `edit_target_lyrics` | New lyrics string |
|  | `edit_n_min` | `0.0-1.0` (edit strength min) |
|  | `edit_n_max` | `0.0-1.0` (edit strength max) |
|  | `src_audio_path` | File path to source audio |
| **extend** | `left_extend_length` | `0.0-240.0` (seconds to prepend) |
|  | `right_extend_length` | `0.0-240.0` (seconds to append) |
|  | `src_audio_path` | File path to source audio |
| **audio2audio** | `ref_audio_input` | File path to reference audio |
|  | `ref_audio_strength` | `0.0-1.0` (reference influence) |

**Sources:** [acestep/ui/components.py:316-847]()

## Default Values and Presets

The Gradio interface provides preset configurations for common genres via the `GENRE_PRESETS` dictionary:

[acestep/ui/components.py:53-64]()
```python
GENRE_PRESETS = {
    "Modern Pop": "pop, synth, drums, guitar, 120 bpm, upbeat, catchy, vibrant, female vocals, polished vocals",
    "Rock": "rock, electric guitar, drums, bass, 130 bpm, energetic, rebellious, gritty, male vocals, raw vocals",
    # ... more presets
}
```

The UI also includes a default lyric structure defined in `LYRIC_DEFAULT` to guide users on the expected format for multi-part song generation [acestep/ui/components.py:15-50]().

## Output Management

All interfaces produce two types of output:

1. **Audio Files** - Generated music in the specified format (WAV, MP3, FLAC, OGG).
2. **Metadata JSON** - Parameters and actual seeds used for generation, stored in the same directory.

The output directory is configured via the `ACE_OUTPUT_DIR` environment variable, defaulting to `./outputs` [acestep/ui/components.py:100-102]().

The Gradio interface allows users to reload previous generation parameters by selecting a JSON file from the output directory [acestep/ui/components.py:103-106]().

## LoRA Adapter Support

All interfaces support loading LoRA adapters at runtime. The UI provides a dropdown for selecting known adapters like `ACE-Step/ACE-Step-v1-chinese-rap-LoRA` or specifying custom paths [acestep/ui/components.py:128-135]().

**Sources:** [acestep/ui/components.py:128-136](), [acestep/gui.py:61-67]()

---

