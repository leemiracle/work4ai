<!-- source: DeepWiki mcp.deepwiki.com · repo svc-develop-team/so-vits-svc · page 3 Data Preparation · fetched 2026-12-09 -->

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_CN.md](README_zh_CN.md)
- [preprocess_hubert_f0.py](preprocess_hubert_f0.py)
- [train_diff.py](train_diff.py)

</details>



This document provides a comprehensive guide to preparing audio data for training in the so-vits-svc framework. Data preparation is a critical step that directly impacts the quality of the resulting voice conversion model. This page walks through organizing your dataset, processing audio files, and extracting the necessary features for training.

For information about the actual training process, see [Training](#4).

## Dataset Structure Requirements

The so-vits-svc system requires a specific directory structure for your raw dataset. Place your audio files in the `dataset_raw` directory following this structure:

```
dataset_raw
├───speaker0
│   ├───xxx1-xxx1.wav
│   ├───...
│   └───Lxx-0xx8.wav
└───speaker1
    ├───xx2-0xxx2.wav
    ├───...
    └───xxx7-xxx007.wav
```

You can customize the speaker folders with any names, but each speaker's audio files must be in a separate subdirectory.

Important requirements:
- File type must be WAV format
- No specific naming convention is required (e.g., sequential numbering like `000001.wav` is valid)

Example of a custom named folder:
```
dataset_raw
└───customSpeakerName
    ├───1.wav
    ├───recording2.wav
    └───25788785-20221210-200143-856_01_(Vocals)_0_0.wav
```

Sources: [README.md:192-221]()

## Preprocessing Pipeline

The preprocessing workflow consists of the following sequential steps:

```mermaid
flowchart TD
    RawAudio["Raw Audio Files"] --> Slice["1. Audio Slicing"]
    Slice --> Resample["2. Resample to 44.1kHz & Convert to Mono"]
    Resample --> SplitConfig["3. Split Dataset & Generate Configs"]
    SplitConfig --> FeatureExtraction["4. Extract Features (HuBERT, F0, etc.)"]
    FeatureExtraction --> ProcessedData["Processed Dataset Ready for Training"]
```

### 1. Audio Slicing

Before beginning the preprocessing steps, you should slice long audio files into shorter segments to prevent memory issues during training and preprocessing.

**Recommended settings:**
- Slice audio to **5-15 seconds** segments
- For spoken audio, default settings usually work well
- For singing audio, adjust the "Minimum Interval" to around 100 or 50ms

**Tools for slicing:**
- [audio-slicer-GUI](https://github.com/flutydeer/audio-slicer) (Graphical interface)
- [audio-slicer-CLI](https://github.com/openvpi/audio-slicer) (Command line interface)

After slicing, manually remove any segments that are excessively long or too short.

> **Note:** If you're using the Whisper-ppg encoder for training, audio clips must be shorter than 30 seconds.

Sources: [README.md:221-232]()

### 2. Resampling and Audio Normalization

After slicing the audio, the next step is to resample all audio files to 44.1kHz and convert them to mono channel. This is handled by the `resample.py` script.

```bash
python resample.py
```

#### Loudness Normalization

By default, the script performs loudness normalization to 0dB. This can sometimes cause audio quality issues or distortion. For professional audio processing:

- Consider using professional audio software like Adobe Audition for loudness matching
- If you've already normalized your audio with other tools, use the `--skip_loudnorm` parameter:

```bash
python resample.py --skip_loudnorm
```

Sources: [README.md:233-246]()

### 3. Dataset Splitting and Configuration Generation

The next step automatically splits your dataset into training and validation sets, and generates necessary configuration files for the training process.

```bash
python preprocess_flist_config.py --speech_encoder vec768l12
```

#### Speech Encoder Options

The `--speech_encoder` parameter determines which speech encoder will be used. Available options:

```
vec768l12      (default)
vec256l9
hubertsoft
whisper-ppg
cnhubertlarge
dphubert
whisper-ppg-large
wavlmbase+
```

#### Loudness Embedding

To enable loudness embedding, which makes the trained model match the loudness of the input source:

```bash
python preprocess_flist_config.py --speech_encoder vec768l12 --vol_aug
```

Without this flag, the model will match the loudness of the training set instead.

#### Configuration File Adjustments

After this step, you can modify parameters in the generated `config.json` and `diffusion.yaml` files:

**config.json parameters:**
- `keep_ckpts`: Number of previous model checkpoints to keep during training (default: 3, set to 0 to keep all)
- `all_in_mem`: Load all dataset to RAM (enable only if your system memory is much larger than your dataset)
- `batch_size`: Amount of data loaded to GPU per training step (adjust based on GPU memory)
- `vocoder_name`: Select a vocoder (default: "nsf-hifigan")

**diffusion.yaml parameters (if using diffusion model):**
- `cache_all_data`: Similar to `all_in_mem`, loads all data to RAM
- `duration`: Audio slice duration during training (must be less than minimum audio length in training set)
- `batch_size`: Amount of data loaded to GPU per training step
- `timesteps`: Total number of steps in the diffusion model (default: 1000)
- `k_step_max`: Maximum diffusion steps to train (set to 0 to train the entire diffusion model)

Sources: [README.md:247-310]()

### 4. Feature Extraction

The final preprocessing step extracts features needed for training, including HuBERT embeddings, fundamental frequency (F0), spectrograms, and optionally volume information.

```bash
python preprocess_hubert_f0.py --f0_predictor dio
```

#### F0 Predictor Options

The `--f0_predictor` parameter specifies which algorithm to use for extracting pitch information:

```
crepe       (recommended for noisy datasets)
dio
pm          (ParaMeter)
harvest
rmvpe       (default)
fcpe        (Fast Context-based Pitch Estimator)
```

#### Optional Diffusion Model Preparation

If you plan to use shallow diffusion, add the `--use_diff` parameter:

```bash
python preprocess_hubert_f0.py --f0_predictor dio --use_diff
```

#### Accelerating Feature Extraction

For large datasets, you can speed up processing by using multiple CPU cores:

```bash
python preprocess_hubert_f0.py --f0_predictor dio --num_processes 8
```

Sources: [README.md:312-346](), [preprocess_hubert_f0.py:1-173]()

## Feature Extraction Process Details

The feature extraction process extracts several types of features for each audio file:

```mermaid
graph LR
    subgraph "Input Audio Processing"
        WAV["Input WAV File"] --> SR["Resample to 44.1kHz"]
        SR --> Norm["Audio Normalization"]
        Norm --> Split["Chunking/Splitting"]
    end
    
    subgraph "Feature Extraction"
        Split --> HuBERT["HuBERT Embedding (.soft.pt)"]
        Split --> F0["F0 Extraction (.f0.npy)"]
        Split --> Spec["Spectrogram (.spec.pt)"]
        Split --> Vol["Volume Extraction (.vol.npy)"]
        
        HuBERT --- SpeechEnc["Speech Encoder\n(ContentVec/HubertSoft/etc)"]
        F0 --- F0Pred["F0 Predictor\n(RMVPE/DIO/PM/etc)"]
    end
    
    subgraph "Optional Diffusion Features"
        Split --> |"--use_diff"| MelSpec["Mel-Spectrogram (.mel.npy)"]
        Split --> |"--use_diff"| AugMel["Augmented Mel (.aug_mel.npy)"]
        Split --> |"--use_diff"| AugVol["Augmented Volume (.aug_vol.npy)"]
    end
```

### Feature Files Generated

For each audio file, the following feature files are generated:

| File Extension | Description | Required For |
|----------------|-------------|-------------|
| `.soft.pt` | HuBERT/ContentVec speech encoder embeddings | Main model |
| `.f0.npy` | Fundamental frequency (pitch) and unvoiced information | Main model |
| `.spec.pt` | Spectrogram | Main model |
| `.vol.npy` | Volume information | Main model (if using loudness embedding) |
| `.mel.npy` | Mel-spectrogram | Diffusion model (optional) |
| `.aug_mel.npy` | Augmented mel-spectrogram with pitch shift | Diffusion model (optional) |
| `.aug_vol.npy` | Augmented volume information | Diffusion model (optional) |

The feature extraction process is automatically parallelized across multiple CPU cores if specified with the `--num_processes` parameter, and GPU acceleration is used when available.

Sources: [preprocess_hubert_f0.py:31-104]()

## Data Flow

The complete data preparation pipeline transforms raw audio files into a structured dataset with extracted features:

```mermaid
flowchart TD
    subgraph "Initial Setup"
        RawAudio["Raw Audio Files"] --> Slice["Manual Audio Slicing"]
        Slice --> DatasetRaw["dataset_raw/speaker folders"]
    end
    
    subgraph "Preprocessing"
        DatasetRaw --> |"resample.py"| Resampled["Resampled 44.1kHz Mono WAVs"]
        Resampled --> |"preprocess_flist_config.py"| Split["Train/Validation Split"]
        Split --> |"preprocess_hubert_f0.py"| Features["Extracted Features"]
    end
    
    subgraph "Configuration"
        Split --> |"generates"| ConfigJSON["config.json"]
        Split --> |"generates"| Filelists["train.txt/val.txt"]
        Features --> |"optional diffusion"| DiffusionYAML["diffusion.yaml"]
    end
    
    subgraph "Output"
        Features --> ProcessedData["Processed Dataset"]
        ConfigJSON --> TrainReady["Ready for Training"]
        Filelists --> TrainReady
    end
```

After completing all preprocessing steps, the `dataset_raw` folder can be deleted, as all the necessary processed data is now in the `dataset` directory.

Sources: [README.md:346]()

## Required Models for Preprocessing

Depending on your chosen configuration, you'll need to download specific pre-trained models for feature extraction:

### Speech Encoders

| Encoder | Required Model | Download Link | Placement |
|---------|----------------|--------------|-----------|
| ContentVec | `checkpoint_best_legacy_500.pt` | [link](https://ibm.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr) | `pretrain` directory |
| HubertSoft | `hubert-soft-0d54a1f4.pt` | [link](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt) | `pretrain` directory |
| Whisper-ppg | `medium.pt` | [link](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) | `pretrain` directory |
| Whisper-ppg-large | `large-v2.pt` | [link](https://openaipublic.azureedge.net/main/whisper/models/81f7c96c852ee8fc832187b0132e569d6c3065a3252ed18e56effd0b6a73e524/large-v2.pt) | `pretrain` directory |
| CNHubertLarge | `chinese-hubert-large-fairseq-ckpt.pt` | [link](https://huggingface.co/TencentGameMate/chinese-hubert-large/resolve/main/chinese-hubert-large-fairseq-ckpt.pt) | `pretrain` directory |
| DPHubert | `DPHuBERT-sp0.75.pth` | [link](https://huggingface.co/pyf98/DPHuBERT/resolve/main/DPHuBERT-sp0.75.pth) | `pretrain` directory |
| WavLMBase+ | `WavLM-Base+.pt` | [link](https://valle.blob.core.windows.net/share/wavlm/WavLM-Base+.pt?sv=2020-08-04&st=2023-03-01T07%3A51%3A05Z&se=2033-03-02T07%3A51%3A00Z&sr=c&sp=rl&sig=QJXmSJG9DbMKf48UDIU1MfzIro8HQOf3sqlNXiflY1I%3D) | `pretrain` directory |

### F0 Predictors

| Predictor | Required Model | Download Link | Placement |
|-----------|----------------|--------------|-----------|
| RMVPE | `rmvpe.pt` | [link](https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip) (extract and rename model.pt to rmvpe.pt) | `pretrain` directory |
| FCPE | `fcpe.pt` | [link](https://huggingface.co/datasets/ylzz1997/rmvpe_pretrain_model/resolve/main/fcpe.pt) | `pretrain` directory |

### Diffusion Model (Optional)

If using the diffusion model, you'll need the NSF-HIFIGAN vocoder:

| Component | Required Files | Download Link | Placement |
|-----------|----------------|--------------|-----------|
| NSF-HIFIGAN | Multiple files from `nsf_hifigan_20221211.zip` | [link](https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-v1/nsf_hifigan_20221211.zip) | Extract to `pretrain/nsf_hifigan` directory |

Sources: [README.md:80-194]()

## Troubleshooting

### Common Issues

1. **Memory Issues During Processing**:
   - Ensure audio files are properly sliced to 5-15 seconds
   - Reduce batch size in configuration files
   - Process files in smaller batches

2. **Audio Quality Problems**:
   - For issues with loudness normalization, use external audio software and skip the built-in normalization
   - If audio sounds distorted after normalization, try `--skip_loudnorm`

3. **Whisper-ppg Encoder Limitations**:
   - When using Whisper-ppg, ensure all audio clips are shorter than 30 seconds

4. **F0 Prediction Problems**:
   - For noisy datasets, use the `crepe` F0 predictor instead of the default
   - For singing voice, ensure appropriate F0 predictor selection

5. **Slow Processing**:
   - Increase the number of processes with `--num_processes`
   - Enable GPU acceleration when possible

Sources: [README.md:221-232](), [README.md:234-246](), [README.md:338-346]()

## Next Steps

After completing the data preparation process, you're ready to start training your voice conversion model. For detailed information on the training process, see [Training](#4).

---

