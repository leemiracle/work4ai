<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 5 Inference · fetched 2026-12-09 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [inference/infer_tool.py](inference/infer_tool.py)
- [inference_main.py](inference_main.py)
- [utils.py](utils.py)

</details>



This page documents the inference system of so-vits-svc, which is responsible for converting source audio to a target voice using trained models. Inference is the process of applying a trained model to transform input audio in ways specified by various parameters. For information about training the models, see [Training](#4).

## Inference Overview

The so-vits-svc inference system allows you to convert voice characteristics while preserving content, melody, and timing. The system processes input audio through a pipeline that extracts various features, applies transformations, and generates converted audio using trained models.

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        direction LR
        A["Input Audio"] --> B["Feature Extraction"]
        B --> |"Content Features"|C["Speech Encoder"]
        B --> |"Pitch Info"|D["F0 Predictor"]
        B --> |"Volume"|E["Volume Extractor"]
        C --> F["Inference Engine"]
        D --> F
        E --> F
        G["Speaker ID"] --> F
        H["Trained Models"] --> F
        F --> I["Generated Audio"]
        I --> |"Optional"|J["Post-Processing"]
        J --> K["Final Output"]
    end
```

Sources: [inference/infer_tool.py:117-340](), [inference_main.py:14-153]()

## Core Components

### Svc Class

The `Svc` class is the central component that handles the entire inference process. It loads trained models, processes audio data, and generates the converted output.

Key responsibilities:
- Loading models (so-vits, diffusion, vocoder)
- Handling speech encoding
- Processing F0 (pitch) information
- Applying speaker characteristics
- Generating the converted audio

```mermaid
classDiagram
    class Svc {
        +net_g_ms: SynthesizerTrn
        +hubert_model: SpeechEncoder
        +diffusion_model: DiffusionModel
        +vocoder: NSFHifiGAN
        +cluster_model: ClusterModel
        +volume_extractor: VolumeExtractor
        +__init__(model_path, config_path, etc.)
        +load_model(spk_mix_enable)
        +get_unit_f0(wav, tran, etc.)
        +infer(speaker, tran, raw_path, etc.)
        +slice_inference(raw_audio_path, etc.)
        +clear_empty()
        +unload_model()
    }
```

Sources: [inference/infer_tool.py:116-497]()

### Audio Processing

The inference process includes several audio processing steps:

1. **Segmentation**: The input audio is sliced into manageable chunks to handle long files and ensure consistent quality.
2. **Preprocessing**: Audio is resampled to the target sample rate (typically 44.1kHz).
3. **Content Extraction**: A speech encoder (Hubert, ContentVec, etc.) extracts content features.
4. **F0 Extraction**: Pitch information is extracted using one of several F0 predictors.
5. **Volume Extraction**: Volume information is captured for volume embedding.

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        A["Input WAV"] --> B["Format Check/Conversion"]
        B --> C["Audio Slicing"]
        C --> D["Pad Audio Segments"]
        D --> E["Feature Extraction"]
        E --> F["Inference Processing"]
        F --> G["Cross-fade Audio Segments"]
        G --> H["Final Combined Audio"]
    end
```

Sources: [inference/infer_tool.py:356-496](), [utils.py:396-425]()

### Feature Extraction

Feature extraction consists of three main components:

1. **Speech Encoding**: Transforms the audio into a content representation using models like ContentVec or HubertSoft.
2. **F0 (Pitch) Prediction**: Extracts or predicts the fundamental frequency using various algorithms.
3. **Volume Embedding**: Captures the volume dynamics for better voice tone preservation.

```mermaid
flowchart LR
    subgraph "Feature Extraction"
        direction TB
        A["Audio"] --> B["Resample to 16kHz"]
        B --> C["Speech Encoder"]
        C --> D["Content Features"]
        
        A --> E["F0 Predictor"]
        E --> F["Pitch Information"]
        
        A --> G["Volume Extractor"]
        G --> H["Volume Envelope"]
        
        D --> I["Feature Processing"]
        F --> I
        H --> I
        I --> J["Processed Features"]
    end
```

Sources: [inference/infer_tool.py:204-254](), [utils.py:88-153](), [utils.py:560-572]()

## Inference Options

### Speech Encoders

so-vits-svc supports multiple speech encoders for content extraction:

| Encoder | Description | File Path |
|---------|-------------|-----------|
| ContentVec (vec768l12) | 12th layer of ContentVec transformer | vec768l12 |
| ContentVec (vec256l9) | 9th layer of ContentVec transformer | vec256l9 |
| HubertSoft | Soft version of Hubert model | hubertsoft |
| Whisper-ppg | OpenAI Whisper as a PPG extractor | whisper-ppg |
| CNHubertLarge | Chinese Hubert model | cnhubertlarge |
| DPHubert | Distilled and Pruned Hubert | dphubert |
| WavLM | Microsoft WavLM Base+ | wavlmbase+ |

Sources: [utils.py:111-153]()

### F0 Predictors

The system offers several F0 (fundamental frequency) predictors:

| Predictor | Description | Characteristics |
|-----------|-------------|-----------------|
| Parselmouth (pm) | Python interface to Praat | Good general purpose |
| CREPE | Convolutional REPresentation for Pitch Estimation | Accurate but slower |
| DIO | Fast F0 estimation based on vocal fold vibration | Fast, good for clean audio |
| Harvest | High-performance F0 estimator | Good for singing voice |
| RMVPE | Robust Model for Vocal Pitch Estimation | Best for mixed/polyphonic music |
| FCPE | Fast Context-based Pitch Estimator | Optimized for real-time conversion |

Sources: [utils.py:88-109]()

### Enhancement Options

#### NSF HiFiGAN Enhancement

NSF HiFiGAN can improve the quality of the generated audio, particularly for models trained on small datasets.

```python
# Enable NSF HiFiGAN enhancement with:
--enhance
```

Sources: [inference_main.py:33](), [inference/infer_tool.py:186-187]()

#### Shallow Diffusion

Shallow diffusion can resolve certain electrical noise issues by applying a diffusion model to refine the output.

```python
# Enable shallow diffusion with:
--shallow_diffusion
# Configure diffusion parameters:
--diffusion_model_path "path/to/model.pt"
--diffusion_config_path "path/to/config.yaml"
--k_step 100  # Number of diffusion steps
```

Sources: [inference_main.py:34](), [inference_main.py:40-43](), [inference/infer_tool.py:147-161]()

### Timbre Control Options

#### Clustering-based Timbre Control

This feature reduces timbre leakage from the source voice, making the output sound more like the target speaker.

```python
# Enable clustering with:
--cluster_model_path "logs/44k/kmeans_10000.pt"
--cluster_infer_ratio 0.5  # 0=no clustering, 1=only clustering
```

Sources: [inference_main.py:29-30](), [inference/infer_tool.py:172-181]()

#### Feature Retrieval

Feature retrieval is an alternative to clustering that offers better pronunciation while still reducing timbre leakage.

```python
# Enable feature retrieval with:
--feature_retrieval
--cluster_model_path "logs/44k/feature_and_index.pkl"
--cluster_infer_ratio 0.5  # 0=no retrieval, 1=only retrieval
```

Sources: [inference_main.py:37](), [inference/infer_tool.py:173-177]()

### Speaker Mixing

The system supports two kinds of speaker mixing:

1. **Static Mixing**: Combines multiple speaker models into one at a fixed ratio
2. **Dynamic Mixing**: Varies the speaker ratios over time during inference

```mermaid
flowchart LR
    subgraph "Speaker Mixing"
        A["Speaker IDs\nand Weights"] --> B["Mix Speaker Embeddings"]
        B --> C["Apply Mixed Embeddings\nto Model"]
        C --> D["Output with\nMixed Characteristics"]
    end
```

Sources: [inference_main.py:35](), [inference/infer_tool.py:403-441]()

## Command Line Interface

The inference system is typically used through the command line interface via `inference_main.py`.

### Required Parameters

| Parameter | Flag | Description |
|-----------|------|-------------|
| Model Path | `-m, --model_path` | Path to the trained model |
| Config Path | `-c, --config_path` | Path to the model configuration file |
| Clean Names | `-n, --clean_names` | List of input WAV files (in "raw" folder) |
| Transpose | `-t, --trans` | Pitch adjustment in semitones |
| Speaker List | `-s, --spk_list` | Target speaker name(s) |
| Clip | `-cl, --clip` | Force audio slicing (0=auto, value in seconds) |

### Optional Parameters

| Parameter | Flag | Default | Description |
|-----------|------|---------|-------------|
| Auto F0 | `-a, --auto_predict_f0` | False | Automatically predict pitch |
| Cluster Model | `-cm, --cluster_model_path` | "" | Path to cluster model or feature index |
| Cluster Ratio | `-cr, --cluster_infer_ratio` | 0 | Clustering or feature retrieval ratio (0-1) |
| Linear Gradient | `-lg, --linear_gradient` | 0 | Cross-fade length between slices (seconds) |
| F0 Predictor | `-f0p, --f0_predictor` | "pm" | F0 predictor algorithm |
| NSF HiFiGAN | `-eh, --enhance` | False | Use NSF HiFiGAN enhancer |
| Shallow Diffusion | `-shd, --shallow_diffusion` | False | Use shallow diffusion |
| Speaker Mix | `-usm, --use_spk_mix` | False | Enable speaker mixing |
| Loudness Adjustment | `-lea, --loudness_envelope_adjustment` | 1 | Loudness envelope fusion ratio |
| Feature Retrieval | `-fr, --feature_retrieval` | False | Use feature retrieval instead of clustering |

Sources: [inference_main.py:14-155]()

## Inference Process Flow

The diagram below illustrates the complete inference process flow:

```mermaid
sequenceDiagram
    participant User
    participant Inference as Inference Script
    participant SVC as Svc Class
    participant Models as Trained Models
    participant Audio as Audio Processing
    
    User->>Inference: Run inference_main.py with parameters
    Inference->>SVC: Initialize Svc with model paths
    SVC->>Models: Load models (sovits, diffusion, etc.)
    Inference->>SVC: slice_inference() with parameters
    SVC->>Audio: Cut audio into segments
    loop For each segment
        Audio->>SVC: Return audio segment
        SVC->>SVC: get_unit_f0() to extract features
        SVC->>Models: Forward features through model
        Models->>SVC: Return generated audio
        alt If shallow_diffusion enabled
            SVC->>Models: Apply diffusion model
        else If enhance enabled
            SVC->>Models: Apply NSF HiFiGAN
        end
        SVC->>Audio: Store processed segment
    end
    Audio->>SVC: Combine segments with cross-fade
    SVC->>Inference: Return final audio
    Inference->>User: Save output file
```

Sources: [inference_main.py:94-153](), [inference/infer_tool.py:356-496]()

## Example Usage

Basic voice conversion:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker"
```

With pitch shifting:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t -3 -s "target_speaker"
```

With shallow diffusion:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker" -shd -dm "logs/44k/diffusion/model_0.pt" -dc "logs/44k/diffusion/config.yaml"
```

With feature retrieval for timbre control:

```bash
python inference_main.py -m "logs/44k/G_30400.pth" -c "configs/config.json" -n "input.wav" -t 0 -s "target_speaker" -fr -cr 0.5
```

Sources: [inference_main.py:14-155](), [README.md:364-380]()

## Important Considerations

1. When using `whisper-ppg` speech encoder, set `--clip` to 25 and `-lg` to 1 for proper inference.
2. For singing voice conversion, avoid using `--auto_predict_f0` as it can cause serious pitch issues.
3. NSF HiFiGAN enhancement and shallow diffusion cannot be used together; shallow diffusion will disable NSF HiFiGAN.
4. For higher quality results with longer audio files, use the automatic slicing feature which processes the audio in smaller chunks.
5. Experiment with different F0 predictors for different audio sources; RMVPE generally works best for singing voice, while PM works well for speech.

Sources: [README.md:399-402](), [inference_main.py:33-34]()

---

