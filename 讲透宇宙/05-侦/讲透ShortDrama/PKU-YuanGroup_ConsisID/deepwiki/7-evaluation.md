<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/ConsisID · page 7 Evaluation · fetched 2026-11-12 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eval/README.md
- eval/eval_all_in_once.py

</details>



This document provides a comprehensive overview of the evaluation system used in ConsisID to assess the quality of identity-preserving text-to-video generation. The evaluation framework measures how well the generated videos maintain facial identity consistency while adhering to the provided text prompts.

## Purpose and Scope

The evaluation system in ConsisID serves multiple purposes:
- Quantitatively assessing identity preservation between the reference image and generated video
- Measuring the visual quality of the generated videos
- Evaluating the alignment between text prompts and generated content

The evaluation pipeline consists of automated tools for calculating standardized metrics across various dimensions of video quality. This document details the evaluation metrics, implementation, and how to run evaluations on your own models.

## Evaluation Metrics

ConsisID employs three primary metrics to evaluate generated videos:

### FaceSim-Score

The FaceSim-Score measures how well the model preserves facial identity between the reference image and the generated video. It consists of two sub-metrics:

1. **CurFace Score**: Measures similarity using a current-generation facial recognition model
2. **ArcFace Score**: Measures similarity using the widely-used ArcFace facial recognition model

Higher FaceSim scores indicate better preservation of identity features across the video frames.

### FID-Score (Fréchet Inception Distance)

The FID-Score measures the visual quality and realism of generated videos by comparing the distribution of features extracted from the generated content against reference data. Lower FID scores indicate higher visual quality and more realistic outputs.

### CLIPScore

The CLIPScore measures the alignment between the text prompt and the generated video content using CLIP (Contrastive Language-Image Pretraining) embeddings. Higher CLIPScore values indicate better alignment between the generated visual content and the text description.

Sources: [eval/README.md:28-31](), [eval/eval_all_in_once.py:74-88]()

## Evaluation Pipeline

The evaluation process in ConsisID follows a structured workflow from data preparation to final score calculation:

```mermaid
flowchart TD
    A["Reference Images & Prompts"] --> B["Video Generation"]
    B --> C["Evaluation Metrics Calculation"]
    C --> D1["FaceSim-Score\n(CurFace & ArcFace)"]
    C --> D2["FID-Score"]
    C --> D3["CLIPScore"]
    D1 & D2 & D3 --> E["Results Aggregation"]
    E --> F["Output CSV with Scores"]
```

Sources: [eval/eval_all_in_once.py:19-113]()

## Implementation Details

The evaluation system connects with several components in the codebase:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        A["eval_all_in_once.py"] --> B["get_facesim_fid()"]
        A --> C["get_clipscore()"]
        A --> D["generate_video()"]
    end
    
    subgraph "Core Components"
        D --> E["ConsisIDPipeline"]
        B --> F["Face Recognition Models"]
        B --> G["FID Calculation"]
        C --> H["CLIP Embeddings"]
    end
    
    I["Reference Images\n(ConsisID-preview-Data)"] --> A
    J["Evaluation Prompts\n(video_caption_eval_old.csv)"] --> A
    
    A --> K["output_scores.csv"]
```

Sources: [eval/eval_all_in_once.py:14-16](), [eval/eval_all_in_once.py:58-71](), [eval/eval_all_in_once.py:74-88]()

## Running Evaluation

The ConsisID repo provides two methods for running evaluations on your model:

### Method 1: Step-by-Step Evaluation

This approach allows evaluating metrics independently:

```bash
# Get FaceSim-Score and FID-Score
python get_facesim_fid.py

# Get CLIPScore
python get_clipscore.py
```

Sources: [eval/README.md:25-32]()

### Method 2: All-in-One Evaluation

This approach runs the complete evaluation pipeline in a single command:

```bash
pip install natsort
python eval_all_in_once.py
```

The all-in-one evaluation script offers a range of configuration options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the pre-trained model | `./ckpts` |
| `--lora_path` | Path to LoRA weights (optional) | `None` |
| `--lora_rank` | Rank of LoRA weights | `128` |
| `--eval_data_path` | Path to evaluation data | `ConsisID-preview-Data` |
| `--output_path` | Path for generated videos and results | `./output` |
| `--guidance_scale` | Scale for classifier-free guidance | `6.0` |
| `--num_inference_steps` | Number of diffusion steps | `50` |
| `--num_videos_per_prompt` | Videos per prompt | `1` |
| `--dtype` | Data type for computation | `bfloat16` |
| `--seed` | Random seed for reproducibility | `42` |

Sources: [eval/README.md:34-39](), [eval/eval_all_in_once.py:116-171]()

## Evaluation Process Flow

The detailed flow of the evaluation process is as follows:

```mermaid
sequenceDiagram
    participant User
    participant Eval as eval_all_in_once.py
    participant Gen as generate_video()
    participant FSF as get_facesim_fid()
    participant CS as get_clipscore()
    
    User->>Eval: Run evaluation
    Eval->>Eval: Load reference images and captions
    
    loop For each image-prompt pair
        Eval->>Gen: Generate video with ConsisID model
        Gen-->>Eval: Return generated video path
        
        Eval->>FSF: Calculate FaceSim and FID scores
        FSF-->>Eval: Return cur_score, arc_score, fid_score
        
        Eval->>CS: Calculate CLIP score
        CS-->>Eval: Return clip_score
        
        Eval->>Eval: Store scores
    end
    
    Eval->>Eval: Calculate average scores
    Eval->>User: Save all scores to output_scores.csv
```

Sources: [eval/eval_all_in_once.py:19-113]()

## Data Requirements

To run evaluations, you need:

1. **Reference Images**: Face images used as identity references for video generation
2. **Evaluation Prompts**: Text descriptions for generating videos, specified in the CSV file

The evaluation data is available on HuggingFace and can be downloaded automatically. Required model weights for evaluation will also be downloaded automatically if needed.

```
📦 ConsisiID/
├── 📂 ckpts/
│   ├── 📂 data_process/
│       ├── 📂 clip-vit-base-patch32
│   ├── 📂 face_encoder/
```

Sources: [eval/README.md:4-21](), [eval/eval_all_in_once.py:174-183]()

## Limitations and Future Work

The current evaluation system has some known limitations:

1. The released evaluation caption file (`video_caption_eval_old.csv`) is of lower quality than what was used in the paper. An improved version is planned for future release.

2. The current implementation only supports measuring a single video or prompt at a time. Future updates will standardize output formats and add support for batch evaluation.

Sources: [eval/README.md:43-47]()

## Integration with Training and Inference

The evaluation metrics inform model development and provide quantitative feedback on model improvements. When training new models or fine-tuning existing ones, these metrics help determine whether changes are beneficial for improving identity preservation and text-to-video alignment.

---

