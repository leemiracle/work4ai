<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 4 Core Generation Pipeline · fetched 2026-11-19 -->

# Core Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)

</details>



## Purpose and Scope

This document describes the core generation pipeline orchestrated by `generate.py`, the primary entry point for all video generation tasks in Wan2.2. It covers CLI argument handling, configuration management, task routing, distributed inference setup, and execution flow.

For details on individual model implementations (WanI2V, WanS2V, etc.), see [Model Implementations](#5). For task-specific usage examples, see [Task-Specific Usage Guides](#6). For advanced distributed training internals, see [Distributed Processing Deep Dive](#7.3).

---

## Overview

The core generation pipeline is implemented in [generate.py:1-576](), which serves as the unified orchestration layer for all five video generation tasks: T2V, I2V, TI2V, S2V, and Animate. The pipeline follows a five-stage architecture:

1. **Argument Parsing and Validation** - Parse CLI inputs and validate against task constraints
2. **Distributed Initialization** - Set up multi-GPU communication if applicable
3. **Optional Prompt Extension** - Enhance prompts using DashScope API or local Qwen models
4. **Pipeline Creation** - Instantiate task-specific model pipelines
5. **Generation and Output** - Execute diffusion sampling and save results

```mermaid
graph TB
    CLI["generate.py CLI Entry<br/>[generate.py:573-575]"]
    Parse["_parse_args()<br/>[generate.py:105-300]"]
    Validate["_validate_args()<br/>[generate.py:62-103]"]
    DistInit["Distributed Initialization<br/>[generate.py:326-343]"]
    PromptExt["Prompt Extension<br/>[generate.py:345-401]"]
    TaskRoute{"Task Routing<br/>[generate.py:403-540]"}
    
    T2VPipe["WanT2V Pipeline<br/>wan.WanT2V"]
    I2VPipe["WanI2V Pipeline<br/>wan.WanI2V"]
    TI2VPipe["WanTI2V Pipeline<br/>wan.WanTI2V"]
    S2VPipe["WanS2V Pipeline<br/>wan.WanS2V"]
    AnimPipe["WanAnimate Pipeline<br/>wan.WanAnimate"]
    
    Generate["pipeline.generate()<br/>Diffusion Sampling"]
    SaveOutput["save_video()<br/>[generate.py:551-557]"]
    MergeAudio["merge_video_audio()<br/>[generate.py:558-562]"]
    
    CLI --> Parse
    Parse --> Validate
    Validate --> DistInit
    DistInit --> PromptExt
    PromptExt --> TaskRoute
    
    TaskRoute -->|"'t2v' in args.task"| T2VPipe
    TaskRoute -->|"'ti2v' in args.task"| TI2VPipe
    TaskRoute -->|"'animate' in args.task"| AnimPipe
    TaskRoute -->|"'s2v' in args.task"| S2VPipe
    TaskRoute -->|"else (i2v)"| I2VPipe
    
    T2VPipe --> Generate
    I2VPipe --> Generate
    TI2VPipe --> Generate
    S2VPipe --> Generate
    AnimPipe --> Generate
    
    Generate --> SaveOutput
    SaveOutput -->|"S2V only"| MergeAudio
    SaveOutput -->|"Other tasks"| End["Complete"]
    MergeAudio --> End
```

**Sources:** [generate.py:1-576]()

---

## CLI Argument Parsing

### Argument Parser Implementation

The CLI interface is defined in `_parse_args()`, which uses `argparse` to define all command-line arguments. Arguments are organized into several categories:

| Category | Key Arguments | Default Values |
|----------|---------------|----------------|
| **Task Selection** | `--task` | `"t2v-A14B"` |
| **Resolution** | `--size`, `--frame_num` | `"1280*720"`, task-specific |
| **Model Loading** | `--ckpt_dir`, `--offload_model` | Required, auto-detect |
| **Distributed** | `--ulysses_size`, `--t5_fsdp`, `--dit_fsdp`, `--t5_cpu` | `1`, `False`, `False`, `False` |
| **Sampling** | `--sample_solver`, `--sample_steps`, `--sample_shift`, `--sample_guide_scale` | `"unipc"`, task-specific |
| **Input** | `--prompt`, `--image`, `--audio` | Task-specific examples |
| **Prompt Extension** | `--use_prompt_extend`, `--prompt_extend_method`, `--prompt_extend_model` | `False`, `"local_qwen"`, `None` |
| **Output** | `--save_file`, `--base_seed` | Auto-generated, random |
| **Animate-Specific** | `--src_root_path`, `--refert_num`, `--replace_flag`, `--use_relighting_lora` | `None`, `77`, `False`, `False` |
| **S2V-Specific** | `--num_clip`, `--enable_tts`, `--pose_video`, `--start_from_ref`, `--infer_frames` | `None`, `False`, `None`, `False`, `80` |

```mermaid
graph TB
    subgraph "Core Arguments [generate.py:109-224]"
        Task["--task<br/>choices: WAN_CONFIGS.keys()"]
        Size["--size<br/>choices: SIZE_CONFIGS.keys()"]
        Ckpt["--ckpt_dir<br/>required"]
        Offload["--offload_model<br/>str2bool"]
    end
    
    subgraph "Distributed Arguments [generate.py:140-158]"
        Ulysses["--ulysses_size<br/>default: 1"]
        T5FSDP["--t5_fsdp<br/>store_true"]
        T5CPU["--t5_cpu<br/>store_true"]
        DiTFSDP["--dit_fsdp<br/>store_true"]
    end
    
    subgraph "Sampling Arguments [generate.py:202-223]"
        Solver["--sample_solver<br/>choices: ['unipc', 'dpm++']"]
        Steps["--sample_steps<br/>default: None (from config)"]
        Shift["--sample_shift<br/>default: None (from config)"]
        Guide["--sample_guide_scale<br/>default: None (from config)"]
    end
    
    subgraph "Input Arguments [generate.py:165-200]"
        Prompt["--prompt<br/>default: EXAMPLE_PROMPT"]
        Image["--image<br/>default: None"]
        Seed["--base_seed<br/>default: -1 (random)"]
    end
    
    subgraph "Prompt Extension [generate.py:170-190]"
        UseExt["--use_prompt_extend<br/>store_true"]
        ExtMethod["--prompt_extend_method<br/>choices: ['dashscope', 'local_qwen']"]
        ExtModel["--prompt_extend_model<br/>default: None"]
        ExtLang["--prompt_extend_target_lang<br/>choices: ['zh', 'en']"]
    end
    
    subgraph "Task-Specific Arguments"
        AnimArgs["Animate Args<br/>[generate.py:226-246]<br/>src_root_path, refert_num<br/>replace_flag, use_relighting_lora"]
        S2VArgs["S2V Args<br/>[generate.py:249-296]<br/>audio, enable_tts<br/>pose_video, infer_frames"]
    end
    
    Parser["argparse.ArgumentParser<br/>[generate.py:106-108]"]
    
    Parser --> Task
    Parser --> Size
    Parser --> Ckpt
    Parser --> Offload
    Parser --> Ulysses
    Parser --> T5FSDP
    Parser --> T5CPU
    Parser --> DiTFSDP
    Parser --> Solver
    Parser --> Steps
    Parser --> Shift
    Parser --> Guide
    Parser --> Prompt
    Parser --> Image
    Parser --> Seed
    Parser --> UseExt
    Parser --> ExtMethod
    Parser --> ExtModel
    Parser --> ExtLang
    Parser --> AnimArgs
    Parser --> S2VArgs
```

**Sources:** [generate.py:105-300]()

### Argument Validation

The `_validate_args()` function [generate.py:62-103]() performs multi-stage validation:

1. **Basic Validation** - Checks that required arguments are provided and task is valid
2. **Default Value Assignment** - Fills in missing arguments with examples or config defaults
3. **Configuration Injection** - Pulls sampling parameters from `WAN_CONFIGS[args.task]`
4. **Size Compatibility Check** - Validates size against `SUPPORTED_SIZES` for the task
5. **Seed Initialization** - Generates random seed if not provided

```mermaid
graph TB
    Start["_validate_args(args)<br/>[generate.py:62]"]
    
    CheckCkpt{"args.ckpt_dir<br/>is not None?<br/>[generate.py:64]"}
    CheckTask{"args.task in<br/>WAN_CONFIGS?<br/>[generate.py:65-66]"}
    
    DefaultPrompt["Set args.prompt from<br/>EXAMPLE_PROMPT[args.task]<br/>[generate.py:68-69]"]
    DefaultImage["Set args.image from<br/>EXAMPLE_PROMPT (if available)<br/>[generate.py:70-71]"]
    DefaultAudio["Set args.audio/tts from<br/>EXAMPLE_PROMPT (if available)<br/>[generate.py:72-77]"]
    
    CheckI2V{"args.task == 'i2v-A14B'?<br/>[generate.py:79]"}
    AssertImage["assert args.image<br/>is not None<br/>[generate.py:80]"]
    
    LoadConfig["cfg = WAN_CONFIGS[args.task]<br/>[generate.py:82]"]
    
    SetSteps{"args.sample_steps<br/>is None?<br/>[generate.py:84]"}
    SetShift{"args.sample_shift<br/>is None?<br/>[generate.py:87]"}
    SetGuide{"args.sample_guide_scale<br/>is None?<br/>[generate.py:90]"}
    SetFrames{"args.frame_num<br/>is None?<br/>[generate.py:93]"}
    
    AssignSteps["args.sample_steps =<br/>cfg.sample_steps<br/>[generate.py:85]"]
    AssignShift["args.sample_shift =<br/>cfg.sample_shift<br/>[generate.py:88]"]
    AssignGuide["args.sample_guide_scale =<br/>cfg.sample_guide_scale<br/>[generate.py:91]"]
    AssignFrames["args.frame_num =<br/>cfg.frame_num<br/>[generate.py:94]"]
    
    GenSeed["args.base_seed = random seed<br/>if < 0<br/>[generate.py:96-97]"]
    
    CheckSize{"not 's2v' in args.task<br/>AND args.size in<br/>SUPPORTED_SIZES?<br/>[generate.py:99-102]"}
    
    Error["Raise AssertionError"]
    Success["Validation Complete"]
    
    Start --> CheckCkpt
    CheckCkpt -->|No| Error
    CheckCkpt -->|Yes| CheckTask
    CheckTask -->|No| Error
    CheckTask -->|Yes| DefaultPrompt
    
    DefaultPrompt --> DefaultImage
    DefaultImage --> DefaultAudio
    DefaultAudio --> CheckI2V
    
    CheckI2V -->|Yes| AssertImage
    CheckI2V -->|No| LoadConfig
    AssertImage --> LoadConfig
    
    LoadConfig --> SetSteps
    SetSteps -->|Yes| AssignSteps
    SetSteps -->|No| SetShift
    AssignSteps --> SetShift
    
    SetShift -->|Yes| AssignShift
    SetShift -->|No| SetGuide
    AssignShift --> SetGuide
    
    SetGuide -->|Yes| AssignGuide
    SetGuide -->|No| SetFrames
    AssignGuide --> SetFrames
    
    SetFrames -->|Yes| AssignFrames
    SetFrames -->|No| GenSeed
    AssignFrames --> GenSeed
    
    GenSeed --> CheckSize
    CheckSize -->|Invalid| Error
    CheckSize -->|Valid| Success
```

**Sources:** [generate.py:62-103]()

---

## Configuration System Integration

The pipeline integrates with the centralized configuration system defined in `wan.configs`. Four key configuration dictionaries are imported [generate.py:18]():

```mermaid
graph LR
    subgraph "Configuration Imports [wan.configs]"
        WAN["WAN_CONFIGS<br/>Model-specific parameters<br/>sample_steps, sample_shift<br/>guide_scale, frame_num"]
        SIZE["SIZE_CONFIGS<br/>Resolution mappings<br/>'1280*720' -> (1280, 720)"]
        AREA["MAX_AREA_CONFIGS<br/>Pixel area limits<br/>Per resolution tier"]
        SUPPORTED["SUPPORTED_SIZES<br/>Task-resolution matrix<br/>Valid size-task combinations"]
    end
    
    subgraph "Usage in generate.py"
        TaskChoice["--task validation<br/>[generate.py:65, 113]"]
        SizeChoice["--size validation<br/>[generate.py:100-102, 118]"]
        ConfigLoad["cfg = WAN_CONFIGS[task]<br/>[generate.py:82, 361]"]
        SizeConvert["SIZE_CONFIGS[args.size]<br/>[generate.py:420, 446]"]
        AreaLimit["MAX_AREA_CONFIGS[args.size]<br/>[generate.py:447, 506, 533]"]
    end
    
    WAN --> TaskChoice
    WAN --> ConfigLoad
    SIZE --> SizeChoice
    SIZE --> SizeConvert
    AREA --> AreaLimit
    SUPPORTED --> SizeChoice
```

### Configuration Access Pattern

```mermaid
graph TB
    Start["Pipeline Initialization"]
    
    GetCfg["cfg = WAN_CONFIGS[args.task]<br/>[generate.py:361]"]
    
    CheckSteps{"args.sample_steps<br/>is None?"}
    CheckShift{"args.sample_shift<br/>is None?"}
    CheckGuide{"args.sample_guide_scale<br/>is None?"}
    CheckFrames{"args.frame_num<br/>is None?"}
    
    UseSteps["Use cfg.sample_steps<br/>[generate.py:85]"]
    UseShift["Use cfg.sample_shift<br/>[generate.py:88]"]
    UseGuide["Use cfg.sample_guide_scale<br/>[generate.py:91]"]
    UseFrames["Use cfg.frame_num<br/>[generate.py:94]"]
    
    UserSteps["Use args.sample_steps"]
    UserShift["Use args.sample_shift"]
    UserGuide["Use args.sample_guide_scale"]
    UserFrames["Use args.frame_num"]
    
    CreatePipeline["Create Pipeline with cfg<br/>[generate.py:405-528]"]
    
    Start --> GetCfg
    GetCfg --> CheckSteps
    
    CheckSteps -->|Yes| UseSteps
    CheckSteps -->|No| UserSteps
    UseSteps --> CheckShift
    UserSteps --> CheckShift
    
    CheckShift -->|Yes| UseShift
    CheckShift -->|No| UserShift
    UseShift --> CheckGuide
    UserShift --> CheckGuide
    
    CheckGuide -->|Yes| UseGuide
    CheckGuide -->|No| UserGuide
    UseGuide --> CheckFrames
    UserGuide --> CheckFrames
    
    CheckFrames -->|Yes| UseFrames
    CheckFrames -->|No| UserFrames
    UseFrames --> CreatePipeline
    UserFrames --> CreatePipeline
```

**Sources:** [generate.py:18](), [generate.py:82-94](), [generate.py:361-366]()

---

## Distributed Inference Setup

The pipeline supports multi-GPU execution using PyTorch's distributed training infrastructure. The distributed setup is managed in the `generate()` function [generate.py:315-343]().

### Environment Variable Detection

Distributed configuration is read from environment variables set by `torchrun`:

```mermaid
graph TB
    EnvVars["Environment Variables<br/>Set by torchrun"]
    
    Rank["RANK<br/>Global process rank<br/>[generate.py:316]"]
    WorldSize["WORLD_SIZE<br/>Total process count<br/>[generate.py:317]"]
    LocalRank["LOCAL_RANK<br/>GPU device index<br/>[generate.py:318]"]
    
    CheckWorld{"world_size > 1?<br/>[generate.py:326]"}
    
    SetDevice["torch.cuda.set_device(local_rank)<br/>[generate.py:327]"]
    InitNCCL["dist.init_process_group(<br/>backend='nccl',<br/>init_method='env://')<br/>[generate.py:328-332]"]
    
    SingleGPU["Single GPU Mode<br/>No distributed setup"]
    
    CheckFSDP{"t5_fsdp or<br/>dit_fsdp?<br/>[generate.py:334-336]"}
    CheckUlysses{"ulysses_size > 1?<br/>[generate.py:337-339]"}
    
    ErrorFSDP["AssertionError:<br/>FSDP not supported<br/>in single-GPU"]
    ErrorUlysses["AssertionError:<br/>Sequence parallel not supported<br/>in single-GPU"]
    
    Continue["Continue to<br/>Ulysses Setup"]
    
    EnvVars --> Rank
    EnvVars --> WorldSize
    EnvVars --> LocalRank
    
    Rank --> CheckWorld
    WorldSize --> CheckWorld
    LocalRank --> CheckWorld
    
    CheckWorld -->|Yes| SetDevice
    SetDevice --> InitNCCL
    InitNCCL --> Continue
    
    CheckWorld -->|No| CheckFSDP
    CheckFSDP -->|Yes| ErrorFSDP
    CheckFSDP -->|No| CheckUlysses
    CheckUlysses -->|Yes| ErrorUlysses
    CheckUlysses -->|No| SingleGPU
    SingleGPU --> Continue
```

### Ulysses Sequence Parallelism Setup

If `ulysses_size > 1`, the pipeline initializes Ulysses process groups for sequence parallelism [generate.py:341-343]():

```mermaid
graph TB
    CheckUlysses{"args.ulysses_size > 1?<br/>[generate.py:341]"}
    
    AssertEq["assert ulysses_size == world_size<br/>[generate.py:342]"]
    
    InitGroup["init_distributed_group()<br/>wan.distributed.util<br/>[generate.py:343]"]
    
    ValidateHeads["assert cfg.num_heads %<br/>ulysses_size == 0<br/>[generate.py:362-363]"]
    
    Continue["Continue to<br/>Prompt Extension"]
    
    CheckUlysses -->|No| Continue
    CheckUlysses -->|Yes| AssertEq
    AssertEq --> InitGroup
    InitGroup --> ValidateHeads
    ValidateHeads --> Continue
```

### Offload Model Auto-Detection

The `offload_model` flag determines whether models are moved to CPU between forward passes. If not explicitly set, it defaults to `True` for single-GPU and `False` for multi-GPU [generate.py:322-325]():

```mermaid
graph LR
    CheckOffload{"args.offload_model<br/>is None?<br/>[generate.py:322]"}
    
    CheckWorld{"world_size > 1?<br/>[generate.py:323]"}
    
    SetFalse["args.offload_model = False<br/>[generate.py:323]"]
    SetTrue["args.offload_model = True<br/>[generate.py:323]"]
    
    LogInfo["logging.info<br/>'offload_model is {value}'<br/>[generate.py:324-325]"]
    
    CheckOffload -->|Yes| CheckWorld
    CheckOffload -->|No| LogInfo
    CheckWorld -->|Yes| SetFalse
    CheckWorld -->|No| SetTrue
    SetFalse --> LogInfo
    SetTrue --> LogInfo
```

**Sources:** [generate.py:315-343](), [wan/distributed/util.py]()

---

## Prompt Extension Flow

Optional prompt enhancement is performed before pipeline creation [generate.py:345-401](). This feature uses either DashScope API or local Qwen models to improve prompt quality.

```mermaid
graph TB
    CheckExtend{"args.use_prompt_extend?<br/>[generate.py:345]"}
    
    CheckMethod{"args.prompt_extend_method?<br/>[generate.py:346]"}
    
    DashScope["DashScopePromptExpander<br/>[generate.py:347-350]<br/>model_name, task, is_vl"]
    
    LocalQwen["QwenPromptExpander<br/>[generate.py:351-356]<br/>model_name, task, is_vl, device"]
    
    CheckRank{"rank == 0?<br/>[generate.py:382]"}
    
    CallExpander["prompt_expander(<br/>args.prompt,<br/>image=img,<br/>tar_lang=target_lang,<br/>seed=base_seed)<br/>[generate.py:383-387]"]
    
    CheckStatus{"prompt_output.status?<br/>[generate.py:388]"}
    
    UseExtended["input_prompt =<br/>prompt_output.prompt<br/>[generate.py:394]"]
    
    Fallback["input_prompt =<br/>args.prompt<br/>(fallback)<br/>[generate.py:392]"]
    
    WrapList["input_prompt = [input_prompt]<br/>[generate.py:395]"]
    
    OtherRanks["input_prompt = [None]<br/>[generate.py:397]"]
    
    Broadcast{"dist.is_initialized()?<br/>[generate.py:398]"}
    
    BroadcastList["dist.broadcast_object_list(<br/>input_prompt, src=0)<br/>[generate.py:399]"]
    
    UpdateArgs["args.prompt = input_prompt[0]<br/>[generate.py:400]"]
    
    LogExtended["logging.info<br/>'Extended prompt: {prompt}'<br/>[generate.py:401]"]
    
    Continue["Continue to<br/>Pipeline Creation"]
    
    CheckExtend -->|No| Continue
    CheckExtend -->|Yes| CheckMethod
    
    CheckMethod -->|"'dashscope'"| DashScope
    CheckMethod -->|"'local_qwen'"| LocalQwen
    
    DashScope --> CheckRank
    LocalQwen --> CheckRank
    
    CheckRank -->|Yes| CallExpander
    CheckRank -->|No| OtherRanks
    
    CallExpander --> CheckStatus
    
    CheckStatus -->|False| Fallback
    CheckStatus -->|True| UseExtended
    
    UseExtended --> WrapList
    Fallback --> WrapList
    
    WrapList --> Broadcast
    OtherRanks --> Broadcast
    
    Broadcast -->|Yes| BroadcastList
    Broadcast -->|No| UpdateArgs
    BroadcastList --> UpdateArgs
    
    UpdateArgs --> LogExtended
    LogExtended --> Continue
```

**Key Implementation Details:**

1. **Rank 0 Only**: Only rank 0 calls the prompt expander to avoid redundant API calls [generate.py:382]()
2. **Broadcast**: Extended prompt is broadcast to all ranks via `dist.broadcast_object_list` [generate.py:398-399]()
3. **Fallback**: If extension fails, original prompt is used [generate.py:388-392]()
4. **VL Support**: `is_vl` parameter enables vision-language models when image is provided [generate.py:350, 355]()

**Sources:** [generate.py:345-401](), [wan/utils/prompt_extend.py]()

---

## Task Routing and Pipeline Creation

After configuration and distributed setup, the pipeline routes to the appropriate model based on `args.task` [generate.py:403-540]().

```mermaid
graph TB
    Start["Pipeline Routing<br/>[generate.py:403]"]
    
    CheckT2V{"'t2v' in args.task?<br/>[generate.py:403]"}
    CheckTI2V{"'ti2v' in args.task?<br/>[generate.py:428]"}
    CheckAnim{"'animate' in args.task?<br/>[generate.py:455]"}
    CheckS2V{"'s2v' in args.task?<br/>[generate.py:482]"}
    
    CreateT2V["wan.WanT2V(<br/>config=cfg,<br/>checkpoint_dir,<br/>device_id,<br/>rank,<br/>t5_fsdp,<br/>dit_fsdp,<br/>use_sp,<br/>t5_cpu,<br/>convert_model_dtype)<br/>[generate.py:405-415]"]
    
    CreateTI2V["wan.WanTI2V(<br/>same params as T2V)<br/>[generate.py:430-440]"]
    
    CreateAnim["wan.WanAnimate(<br/>same params +<br/>use_relighting_lora)<br/>[generate.py:457-468]"]
    
    CreateS2V["wan.WanS2V(<br/>same params as T2V)<br/>[generate.py:484-494]"]
    
    CreateI2V["wan.WanI2V(<br/>same params as T2V)<br/>[generate.py:518-528]"]
    
    GenT2V["wan_t2v.generate(<br/>prompt,<br/>size=SIZE_CONFIGS,<br/>frame_num,<br/>shift, solver, steps,<br/>guide_scale, seed,<br/>offload_model)<br/>[generate.py:418-427]"]
    
    GenTI2V["wan_ti2v.generate(<br/>prompt, img,<br/>size, max_area,<br/>...)<br/>[generate.py:443-454]"]
    
    GenAnim["wan_animate.generate(<br/>src_root_path,<br/>replace_flag,<br/>refert_num,<br/>clip_len, ...)<br/>[generate.py:471-481]"]
    
    GenS2V["wan_s2v.generate(<br/>input_prompt,<br/>ref_image_path,<br/>audio_path,<br/>enable_tts,<br/>tts_prompt_audio,<br/>tts_prompt_text,<br/>tts_text,<br/>num_repeat,<br/>pose_video,<br/>max_area,<br/>infer_frames, ...)<br/>[generate.py:496-515]"]
    
    GenI2V["wan_i2v.generate(<br/>prompt, img,<br/>max_area, ...)<br/>[generate.py:530-540]"]
    
    Video["video tensor<br/>(T, C, H, W)"]
    
    Start --> CheckT2V
    
    CheckT2V -->|Yes| CreateT2V
    CheckT2V -->|No| CheckTI2V
    
    CheckTI2V -->|Yes| CreateTI2V
    CheckTI2V -->|No| CheckAnim
    
    CheckAnim -->|Yes| CreateAnim
    CheckAnim -->|No| CheckS2V
    
    CheckS2V -->|Yes| CreateS2V
    CheckS2V -->|No| CreateI2V
    
    CreateT2V --> GenT2V
    CreateTI2V --> GenTI2V
    CreateAnim --> GenAnim
    CreateS2V --> GenS2V
    CreateI2V --> GenI2V
    
    GenT2V --> Video
    GenTI2V --> Video
    GenAnim --> Video
    GenS2V --> Video
    GenI2V --> Video
```

### Common Pipeline Parameters

All pipelines share a common initialization signature with the following parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config` | `EasyDict` | Model-specific configuration from `WAN_CONFIGS` |
| `checkpoint_dir` | `str` | Path to model checkpoint directory |
| `device_id` | `int` | GPU device index (`local_rank`) |
| `rank` | `int` | Global process rank |
| `t5_fsdp` | `bool` | Enable FSDP sharding for T5 encoder |
| `dit_fsdp` | `bool` | Enable FSDP sharding for DiT model |
| `use_sp` | `bool` | Enable Ulysses sequence parallelism |
| `t5_cpu` | `bool` | Place T5 encoder on CPU to save VRAM |
| `convert_model_dtype` | `bool` | Convert model dtype (optimization) |

**WanAnimate** adds one additional parameter:
- `use_relighting_lora` (`bool`) - Enable relighting LoRA adapter [generate.py:467]()

### Task-Specific Generate Parameters

Each pipeline's `generate()` method has task-specific parameters:

**T2V** [generate.py:418-427]():
```
prompt, size, frame_num, shift, sample_solver, sampling_steps, guide_scale, seed, offload_model
```

**I2V** [generate.py:530-540]():
```
prompt, img, max_area, frame_num, shift, sample_solver, sampling_steps, guide_scale, seed, offload_model
```

**TI2V** [generate.py:443-454]():
```
prompt, img, size, max_area, frame_num, shift, sample_solver, sampling_steps, guide_scale, seed, offload_model
```

**S2V** [generate.py:496-515]():
```
input_prompt, ref_image_path, audio_path, enable_tts, tts_prompt_audio, tts_prompt_text, tts_text,
num_repeat, pose_video, max_area, infer_frames, shift, sample_solver, sampling_steps, guide_scale,
seed, offload_model, init_first_frame
```

**Animate** [generate.py:471-481]():
```
src_root_path, replace_flag, refert_num, clip_len, shift, sample_solver, sampling_steps, guide_scale,
seed, offload_model
```

**Sources:** [generate.py:403-540]()

---

## Output Generation and Saving

After diffusion sampling completes, rank 0 saves the generated video [generate.py:542-563]().

```mermaid
graph TB
    CheckRank{"rank == 0?<br/>[generate.py:542]"}
    
    CheckFilename{"args.save_file<br/>is None?<br/>[generate.py:543]"}
    
    BuildFilename["Build filename:<br/>'{task}_{size}_{ulysses_size}_<br/>{prompt}_{timestamp}.mp4'<br/>[generate.py:544-548]"]
    
    UseFilename["Use args.save_file"]
    
    LogSave["logging.info<br/>'Saving generated video to {file}'<br/>[generate.py:550]"]
    
    SaveVideo["save_video(<br/>tensor=video[None],<br/>save_file,<br/>fps=cfg.sample_fps,<br/>nrow=1,<br/>normalize=True,<br/>value_range=(-1, 1))<br/>[generate.py:551-557]"]
    
    CheckS2V{"'s2v' in args.task?<br/>[generate.py:558]"}
    
    CheckTTS{"args.enable_tts?<br/>[generate.py:559]"}
    
    MergeInput["merge_video_audio(<br/>video_path=save_file,<br/>audio_path=args.audio)<br/>[generate.py:560]"]
    
    MergeTTS["merge_video_audio(<br/>video_path=save_file,<br/>audio_path='tts.wav')<br/>[generate.py:562]"]
    
    DelVideo["del video<br/>[generate.py:563]"]
    
    Sync["torch.cuda.synchronize()<br/>[generate.py:565]"]
    
    CheckDist{"dist.is_initialized()?<br/>[generate.py:566]"}
    
    Barrier["dist.barrier()<br/>[generate.py:567]"]
    Destroy["dist.destroy_process_group()<br/>[generate.py:568]"]
    
    End["logging.info('Finished.')<br/>[generate.py:570]"]
    
    CheckRank -->|No| DelVideo
    CheckRank -->|Yes| CheckFilename
    
    CheckFilename -->|Yes| BuildFilename
    CheckFilename -->|No| UseFilename
    
    BuildFilename --> LogSave
    UseFilename --> LogSave
    
    LogSave --> SaveVideo
    SaveVideo --> CheckS2V
    
    CheckS2V -->|No| DelVideo
    CheckS2V -->|Yes| CheckTTS
    
    CheckTTS -->|No| MergeInput
    CheckTTS -->|Yes| MergeTTS
    
    MergeInput --> DelVideo
    MergeTTS --> DelVideo
    
    DelVideo --> Sync
    Sync --> CheckDist
    
    CheckDist -->|No| End
    CheckDist -->|Yes| Barrier
    
    Barrier --> Destroy
    Destroy --> End
```

### Filename Generation Logic

When `save_file` is not specified, an auto-generated filename is constructed [generate.py:544-548]():

```
{task}_{size}_{ulysses_size}_{prompt_prefix}_{timestamp}.mp4
```

Components:
- `task`: e.g., `"t2v-A14B"`, `"i2v-A14B"`
- `size`: Resolution with `*` replaced by `x` on Windows (e.g., `"1280x720"`)
- `ulysses_size`: Sequence parallelism degree
- `prompt_prefix`: First 50 characters of prompt with spaces/slashes replaced by underscores
- `timestamp`: Current time in `YYYYMMDD_HHMMSS` format

### Video Saving Parameters

The `save_video()` utility [generate.py:551-557]() is called with:
- `tensor`: Video tensor with batch dimension added (`video[None]`)
- `fps`: Sampling FPS from `cfg.sample_fps`
- `normalize=True`, `value_range=(-1, 1)`: Denormalize from latent space

### Audio Merging for S2V

Speech-to-Video tasks require merging the generated video with audio:
1. If `enable_tts=False`: Merge with original `args.audio` [generate.py:560]()
2. If `enable_tts=True`: Merge with synthesized `"tts.wav"` [generate.py:562]()

The `merge_video_audio()` function uses `ffmpeg` with video copy and AAC audio encoding.

**Sources:** [generate.py:542-570](), [wan/utils/utils.py]()

---

## Distributed Synchronization

The pipeline includes two critical synchronization points to ensure consistent multi-GPU execution:

### Seed Synchronization

After seed initialization, rank 0 broadcasts the seed to all ranks [generate.py:368-371]():

```mermaid
graph LR
    CheckInit{"dist.is_initialized()?<br/>[generate.py:368]"}
    
    Rank0["base_seed = [args.base_seed]<br/>if rank == 0<br/>[generate.py:369]"]
    
    OtherRanks["base_seed = [None]<br/>if rank != 0<br/>[generate.py:369]"]
    
    Broadcast["dist.broadcast_object_list(<br/>base_seed, src=0)<br/>[generate.py:370]"]
    
    Update["args.base_seed = base_seed[0]<br/>[generate.py:371]"]
    
    CheckInit -->|Yes| Rank0
    CheckInit -->|Yes| OtherRanks
    Rank0 --> Broadcast
    OtherRanks --> Broadcast
    Broadcast --> Update
```

### Cleanup Barrier

After generation completes, all ranks synchronize before destroying the process group [generate.py:565-568]():

```mermaid
graph TB
    Sync["torch.cuda.synchronize()<br/>[generate.py:565]"]
    
    CheckDist{"dist.is_initialized()?<br/>[generate.py:566]"}
    
    Barrier["dist.barrier()<br/>Wait for all ranks<br/>[generate.py:567]"]
    
    Destroy["dist.destroy_process_group()<br/>[generate.py:568]"]
    
    Sync --> CheckDist
    CheckDist -->|Yes| Barrier
    CheckDist -->|No| End["Exit"]
    Barrier --> Destroy
    Destroy --> End
```

**Sources:** [generate.py:368-371](), [generate.py:565-568]()

---

## Complete Execution Flow

The full pipeline execution from CLI to output:

```mermaid
graph TB
    Main["__main__<br/>[generate.py:573]"]
    Parse["args = _parse_args()<br/>[generate.py:574]"]
    Generate["generate(args)<br/>[generate.py:575]"]
    
    subgraph "generate() Function [generate.py:315-571]"
        GetEnv["Get RANK, WORLD_SIZE, LOCAL_RANK<br/>from environment<br/>[generate.py:316-318]"]
        InitLog["_init_logging(rank)<br/>[generate.py:320]"]
        
        SetOffload["Auto-detect offload_model<br/>if not specified<br/>[generate.py:322-325]"]
        
        InitDist["Initialize distributed<br/>if world_size > 1<br/>[generate.py:326-332]"]
        
        InitUlysses["Initialize Ulysses groups<br/>if ulysses_size > 1<br/>[generate.py:341-343]"]
        
        InitExtender["Initialize prompt extender<br/>if use_prompt_extend<br/>[generate.py:345-359]"]
        
        LoadCfg["cfg = WAN_CONFIGS[args.task]<br/>[generate.py:361]"]
        
        LogConfig["Log args and cfg<br/>[generate.py:365-366]"]
        
        SyncSeed["Broadcast seed from rank 0<br/>[generate.py:368-371]"]
        
        LoadImage["Load image if provided<br/>[generate.py:374-377]"]
        
        ExtendPrompt["Extend prompt (rank 0)<br/>and broadcast<br/>[generate.py:379-401]"]
        
        CreatePipeline["Create task-specific pipeline<br/>[generate.py:403-528]"]
        
        GenVideo["Call pipeline.generate()<br/>[generate.py:418-540]"]
        
        SaveRank0["Rank 0: Save video<br/>and merge audio if S2V<br/>[generate.py:542-562]"]
        
        Cleanup["Sync, barrier, cleanup<br/>[generate.py:563-568]"]
    end
    
    Main --> Parse
    Parse --> Generate
    
    Generate --> GetEnv
    GetEnv --> InitLog
    InitLog --> SetOffload
    SetOffload --> InitDist
    InitDist --> InitUlysses
    InitUlysses --> InitExtender
    InitExtender --> LoadCfg
    LoadCfg --> LogConfig
    LogConfig --> SyncSeed
    SyncSeed --> LoadImage
    LoadImage --> ExtendPrompt
    ExtendPrompt --> CreatePipeline
    CreatePipeline --> GenVideo
    GenVideo --> SaveRank0
    SaveRank0 --> Cleanup
```

**Sources:** [generate.py:1-576]()

---

## Error Handling and Validation

The pipeline includes several assertion-based validation points:

| Validation Point | Condition | Error Message | Location |
|-----------------|-----------|---------------|----------|
| Checkpoint directory | `args.ckpt_dir is not None` | "Please specify the checkpoint directory." | [generate.py:64]() |
| Task validity | `args.task in WAN_CONFIGS` | "Unsupport task: {task}" | [generate.py:65]() |
| I2V image requirement | `args.image is not None` (for I2V) | "Please specify the image path for i2v." | [generate.py:80]() |
| Size support | `args.size in SUPPORTED_SIZES[task]` | "Unsupport size {size} for task {task}..." | [generate.py:100-102]() |
| FSDP single-GPU | `not (t5_fsdp or dit_fsdp)` (if single GPU) | "t5_fsdp and dit_fsdp are not supported in non-distributed environments." | [generate.py:334-336]() |
| SP single-GPU | `not (ulysses_size > 1)` (if single GPU) | "sequence parallel are not supported in non-distributed environments." | [generate.py:337-339]() |
| Ulysses world size | `ulysses_size == world_size` | "The number of ulysses_size should be equal to the world size." | [generate.py:342]() |
| Ulysses num heads | `cfg.num_heads % ulysses_size == 0` | "`{num_heads=}` cannot be divided evenly by `{ulysses_size=}`." | [generate.py:363]() |

**Sources:** [generate.py:62-103](), [generate.py:334-343](), [generate.py:362-363]()

---

## Summary

The core generation pipeline in `generate.py` serves as the orchestration layer for all Wan2.2 video generation tasks. Key architectural features include:

1. **Unified CLI Interface**: Single entry point with task-specific parameter routing
2. **Configuration Integration**: Centralized management via `WAN_CONFIGS`, `SIZE_CONFIGS`, `MAX_AREA_CONFIGS`, and `SUPPORTED_SIZES`
3. **Distributed Support**: NCCL-based multi-GPU execution with FSDP and Ulysses sequence parallelism
4. **Automatic Optimization**: Memory offloading auto-detection based on GPU count
5. **Extensible Prompt Enhancement**: DashScope API or local Qwen model integration
6. **Rank 0 Coordination**: Centralized handling of API calls, prompt extension, and file I/O
7. **Robust Synchronization**: Seed broadcasting and distributed barriers for consistency

The pipeline's modular design allows each task (T2V, I2V, TI2V, S2V, Animate) to maintain task-specific logic while sharing common infrastructure for distributed execution, configuration management, and output handling.

**Sources:** [generate.py:1-576]()

---

