<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page IC-LoRA Training · fetched 2026-11-19 -->

# IC-LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document covers the video-to-video IC-LoRA (In-Context LoRA) training mode, which trains LoRA adapters that condition video generation on reference videos. IC-LoRA enables controlled video transformations where a reference video (e.g., depth maps, pose sequences, edge maps) guides the generated output.

For standard text-to-video LoRA training without reference videos, see [Video Generation Modes](). For inference with trained IC-LoRA models, see [ICLoraPipeline]().

## Purpose and Use Cases

IC-LoRA training enables the creation of LoRA adapters that accept reference videos as conditioning signals during generation. Common use cases include:

- **Depth-to-video**: Generate realistic videos from depth map sequences.
- **Pose-to-video**: Animate characters following human pose sequences.
- **Edge-to-video**: Create videos from edge map sequences.
- **Style transfer**: Apply artistic styles while preserving motion and structure.
- **Video transformation**: Transform one video domain to another (e.g., sketch to photo-realistic).

The key distinction from standard LoRA training is that IC-LoRA learns to follow a reference video's spatial and temporal structure rather than generating videos from text alone.

Sources: [packages/ltx-trainer/docs/configuration-reference.md:29-29](), [packages/ltx-trainer/src/ltx_trainer/config.py:10-10]()

## Dataset Preparation for IC-LoRA

IC-LoRA training requires paired datasets: each training sample needs both a target video (what to generate) and a reference video (the conditioning signal).

### Generating Reference Videos

The `compute_reference.py` script is used to generate reference media from source videos. By default, it computes Canny edge detection to create binary edge masks.

| Function | Role |
|----------|------|
| `compute_reference` | Applies Canny edge detection using OpenCV (`cv2.Canny`) on a batch of images. |
| `_save_dataset_json` | Updates the dataset JSON by adding a `reference_video` column. |
| `process_media` | Orchestrates reading source videos, computing edges, and saving the new reference video files. |

The script reads from and writes to the same JSON file (the output of `caption_videos.py`), adding the `reference_video` field which is then automatically detected by `process_dataset.py` for IC-LoRA preprocessing.

### Preprocessing Workflow

The `VideoEncoder` compresses both target and reference videos into latent space.
- **Spatial compression**: Factor of 32 [packages/ltx-trainer/src/ltx_trainer/trainer.py:101-104]().
- **Temporal compression**: Factor of 8.

The directory structure for preprocessed data should match:
```
preprocessed_data_root/
├── latents/              # Target video latents
├── conditions/           # Text embeddings (Gemma-encoded)
└── reference_latents/    # Reference video latents (conditioning signals)
```
Sources: [packages/ltx-trainer/docs/configuration-reference.md:29-29](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:101-107]()

## Flexible Training Strategy

IC-LoRA training is unified under the `FlexibleTrainingStrategy` framework. Instead of a hardcoded `video_to_video` class, the behavior is defined by a `ModalityConfig` in the YAML configuration.

### Strategy Configuration

In the `v2v_ic_lora.yaml` configuration, the `strategy` block defines how the transformer perceives different modalities:

| Field | Setting | Purpose |
|-------|---------|---------|
| `modality` | `video` | Specifies that the primary training target is the video stream. |
| `is_generated` | `true` | Tells the trainer to compute loss on this modality. |
| `condition_type` | `reference` | Marks the reference latents as the IC-LoRA conditioning source [packages/ltx-trainer/src/ltx_trainer/config.py:112-115](). |
| `reference_latents_dir` | `"reference_latents"` | The directory where precomputed reference latents are stored. |

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:112-120](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100]()

## Training Configuration Diagram

```mermaid
graph TB
    subgraph "Dataset Structure"
        Dataset["dataset.json<br/>(reference_video column)"]
        TargetVid["Target Videos<br/>(latents/)"]
        RefVid["Reference Videos<br/>(reference_latents/)"]
        
        Dataset --> TargetVid
        Dataset --> RefVid
    end
    
    subgraph "Training Configuration"
        Config["v2v_ic_lora.yaml"]
        
        ModelCfg["ModelConfig<br/>training_mode: lora"]
        LoraCfg["LoraConfig<br/>rank, target_modules"]
        StrategyCfg["ReferenceConditionConfig<br/>type: reference"]
        
        Config --> ModelCfg
        Config --> LoraCfg
        Config --> StrategyCfg
    end
    
    subgraph "Training Execution"
        Trainer["LtxvTrainer"]
        FlexStrat["get_training_strategy"]
        
        TargetVid --> Trainer
        RefVid --> Trainer
        StrategyCfg --> FlexStrat
        FlexStrat --> Trainer
        
        Transformer["LTXModel<br/>with LoRA adapters"]
        Trainer --> Transformer
        
        Loss["compute_loss<br/>Flow Matching Objective"]
        Transformer --> Loss
    end
    
    subgraph "Output"
        Checkpoint["LoRA Checkpoint<br/>.safetensors"]
        Loss --> Checkpoint
        
        Metadata["get_checkpoint_metadata<br/>downscale_factor"]
        Checkpoint --> Metadata
    end
```

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:112-128](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-107](), [packages/ltx-trainer/docs/configuration-reference.md:29-29]()

## LoRA Target Modules for IC-LoRA

IC-LoRA training typically targets the video attention modules in the transformer.

### Video-Only IC-LoRA (Recommended)

For most IC-LoRA applications (depth, pose, edges), target only the video attention and feed-forward branches:

```yaml
lora:
  rank: 32
  alpha: 32
  target_modules:
    - "to_k"
    - "to_q"
    - "to_v"
    - "to_out.0"
```

Sources: [packages/ltx-trainer/docs/configuration-reference.md:132-141](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:17-19]()

## Training Flow

```mermaid
graph TB
    subgraph "Data Preparation"
        Batch["Batch Dictionary"]
        TargetLat["'latents'"]
        RefLat["'ref_latents'"]
        TextCond["'conditions'"]
        
        Batch --> TargetLat
        Batch --> RefLat
        Batch --> TextCond
    end
    
    subgraph "LtxvTrainer: train"
        Noiser["GaussianNoiser"]
        Timestep["SAMPLERS"]
        
        TargetLat --> Noiser
        Timestep --> Noiser
        Noiser --> NoisyLat["Noisy Target Latent"]
        
        RefLat --> ModelInputs["ModelInputs"]
        NoisyLat --> ModelInputs
        TextCond --> ModelInputs
    end
    
    subgraph "Model Forward"
        LTXModel["LTXModel (Transformer)"]
        ModelInputs --> LTXModel
        LTXModel --> Pred["video_pred"]
    end
    
    subgraph "Loss Calculation"
        LossFn["Flow Matching Loss"]
        Pred --> LossFn
        TargetLat --> LossFn
        LossFn --> LossTensor["TrainingStepOutput"]
    end
```

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:87-94](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-188](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:51-51]()

## Memory Optimization for IC-LoRA Training

IC-LoRA training requires loading both target and reference video latents, increasing memory usage.

### Configuration Adjustments

- **Quantization**: Use `int8-quanto` or `fp8-quanto` via `AccelerationConfig` to reduce transformer VRAM footprint [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57]().
- **Gradient Checkpointing**: Enable gradient checkpointing to trade compute for memory.
- **8-bit Optimizer**: Use 8-bit optimizer settings to reduce optimizer state memory [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62]().
- **Text Encoder Offloading**: Set `load_text_encoder_in_8bit: true` to minimize the footprint of the Gemma text encoder [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-117]().

Sources: [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]()

## Validation During Training

Validation monitors how well the model follows reference videos. The `ValidationConfig` allows specifying:
- `reference_videos`: Paths to videos used for visual conditioning during validation.
- `downscale_factor`: Controls the resolution of the reference video relative to the target [packages/ltx-trainer/src/ltx_trainer/config.py:118-118]().
- `include_in_output`: If true, the validation script concatenates the reference and generated videos side-by-side [packages/ltx-trainer/src/ltx_trainer/config.py:120-120]().

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:112-126](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]()

---

