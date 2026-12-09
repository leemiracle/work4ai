<!-- source: DeepWiki mcp.deepwiki.com · repo jaywalnut310/vits · page 7 Datasets and File Organization · fetched 2026-12-09 -->

# Datasets and File Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [filelists/ljs_audio_text_test_filelist.txt](filelists/ljs_audio_text_test_filelist.txt)
- [filelists/ljs_audio_text_train_filelist.txt](filelists/ljs_audio_text_train_filelist.txt)
- [filelists/ljs_audio_text_val_filelist.txt](filelists/ljs_audio_text_val_filelist.txt)

</details>



## Purpose and Scope

This document details the dataset structure, file organization, and data processing pipeline in the VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) repository. It covers how audio and text data are organized, stored, and processed for both training and inference. For information about the training process itself, see [Training Process](#4), and for inference procedures, see [Inference Process](#5).

Sources: [README.md:1-59]()

## Supported Datasets and Setup

VITS officially supports two datasets: LJ Speech (single-speaker) and VCTK (multi-speaker). The repository uses a specific directory structure and file format to manage these datasets.

### Dataset Types and Requirements

#### Diagram: Dataset Structure and Requirements

```mermaid
graph TD
    subgraph "Datasets"
        LJS["LJ Speech Dataset"]
        VCTK["VCTK Dataset"]
        
        LJS -->|"Used by"| SingleModel["train.py (Single Speaker)"]
        VCTK -->|"Used by"| MultiModel["train_ms.py (Multi Speaker)"]
        
        LJS -->|"Requirements"| LJSFormat["22050Hz mono WAV\nSingle female speaker"]
        VCTK -->|"Requirements"| VCTKFormat["22050Hz mono WAV\nDownsampled from original\nMultiple speakers"]
    end
    
    subgraph "Directory Structure"
        DUMMY1["DUMMY1/ (LJSpeech symlink)"]
        DUMMY2["DUMMY2/ (VCTK symlink)"]
        
        DUMMY1 --> LJFiles["LJ001-0001.wav\nLJ001-0002.wav\n..."]
        DUMMY2 --> Speakers["p225/\np226/\n..."]
        Speakers --> SpeakerFiles["p225_001.wav\np225_002.wav\n..."]
    end
```

The repository requires symbolic links to the dataset directories:

```bash
# For LJ Speech
ln -s /path/to/LJSpeech-1.1/wavs DUMMY1

# For VCTK
ln -s /path/to/VCTK-Corpus/downsampled_wavs DUMMY2
```

For VCTK, audio files must be downsampled to 22050 Hz before creating the symbolic link. The actual paths to these datasets aren't hardcoded in the repository but are instead referenced through these symbolic links.

Sources: [README.md:32-34]()

## Filelist Organization

The VITS repository uses text files called "filelists" to map audio files to their corresponding transcriptions and speaker identifiers (for multi-speaker models).

### Filelist Format

| Dataset | Format | Example |
|---------|--------|---------|
| LJ Speech | `AUDIO_PATH|TRANSCRIPTION` | `DUMMY1/LJ001-0001.wav|Printing, in the only sense...` |
| VCTK | `AUDIO_PATH|SPEAKER_ID|TRANSCRIPTION` | `DUMMY2/p225/p225_001.wav|p225|Please call Stella.` |

### Filelist Structure and Usage

#### Diagram: Filelist Processing Pipeline

```mermaid
flowchart LR
    subgraph "Filelist Organization"
        direction TB
        FileLists["filelists/ directory"]
        
        FileLists --> LJTrain["ljs_audio_text_train_filelist.txt"]
        FileLists --> LJVal["ljs_audio_text_val_filelist.txt"] 
        FileLists --> LJTest["ljs_audio_text_test_filelist.txt"]
        
        FileLists --> VCTKTrain["vctk_audio_sid_text_train_filelist.txt"]
        FileLists --> VCTKVal["vctk_audio_sid_text_val_filelist.txt"]
        FileLists --> VCTKTest["vctk_audio_sid_text_test_filelist.txt"]
    end
    
    subgraph "Data Loading"
        direction TB
        TAL["TextAudioLoader"]
        TAC["TextAudioCollate"]
        DBS["DistributedBucketSampler"]
        
        LJTrain --> TAL
        VCTKTrain --> TAL
        
        TAL --> TAC
        TAC --> DBS
        DBS --> Training["Training process"]
    end
```

Each line in the filelist contains a path to an audio file, followed by the transcription (and speaker ID for multi-speaker models). The repository includes pre-made filelists for LJ Speech and VCTK, but custom filelists can be created for other datasets.

Sources: [filelists/ljs_audio_text_test_filelist.txt:1-600](), [filelists/ljs_audio_text_train_filelist.txt:1-600](), [filelists/ljs_audio_text_val_filelist.txt:1-100]()

## Data Processing Pipeline

### Text Preprocessing

Before training, text data undergoes preprocessing to convert raw text into phoneme sequences:

#### Diagram: Text Processing Flow

```mermaid
flowchart LR
    subgraph "preprocess.py Text Pipeline"
        direction TB
        RawText["Raw Text from Filelist"] --> TextCleaners["text_cleaners (commons.py)"]
        TextCleaners --> G2PConversion["Grapheme-to-Phoneme (espeak)"]
        G2PConversion --> AddBlank["Add Blank Tokens"]
        AddBlank --> TokenizedText["Tokenized Phoneme Sequence"]
    end
```

Text preprocessing is executed with:

```bash
# For LJ Speech (text_index=1 means text is in position 1 in filelist)
python preprocess.py --text_index 1 --filelists filelists/ljs_audio_text_train_filelist.txt filelists/ljs_audio_text_val_filelist.txt filelists/ljs_audio_text_test_filelist.txt

# For VCTK (text_index=2 means text is in position 2 in filelist)
python preprocess.py --text_index 2 --filelists filelists/vctk_audio_sid_text_train_filelist.txt filelists/vctk_audio_sid_text_val_filelist.txt filelists/vctk_audio_sid_text_test_filelist.txt
```

The `text_index` parameter indicates the position of the transcription in the filelist (1 for LJ Speech, 2 for VCTK).

Sources: [README.md:41-43]()

### Audio Processing

Audio data is processed primarily during the data loading stage, with mel-spectrogram extraction being the main component:

#### Diagram: Audio Processing Pipeline

```mermaid
flowchart LR
    subgraph "mel_processing.py Audio Pipeline"
        direction TB
        AudioFile["WAV File (22050Hz)"] --> LoadAudio["load_wav_to_torch()"]
        LoadAudio --> Normalize["Normalize Audio"]
        Normalize --> MelSpectrogram["mel_spectrogram_torch()"]
        MelSpectrogram --> SpectrogramTensor["Mel-Spectrogram Tensor"]
    end
```

The audio processing primarily relies on the `mel_processing.py` module, which contains functions for loading audio files, converting them to mel-spectrograms, and normalizing the data. The parameters for mel-spectrogram generation are specified in the configuration files.

Sources: [README.md:27-30]()

### Monotonic Alignment Search

VITS uses a Monotonic Alignment Search (MAS) module that must be compiled before training:

```bash
cd monotonic_align
python setup.py build_ext --inplace
```

This Cython implementation provides an efficient algorithm for aligning text and speech during training, which is crucial for the model's duration prediction component.

Sources: [README.md:36-39]()

## Data Loading System

The VITS repository uses a dedicated data loading system defined in `data_utils.py`:

#### Diagram: Data Loading Classes

```mermaid
classDiagram
    class TextAudioLoader {
        +__init__(audiopaths_and_text, hparams)
        +get_text(text)
        +get_audio(filename)
        +__getitem__(idx)
        +__len__()
    }
    
    class TextAudioCollate {
        +__init__(n_frames_per_step=1)
        +__call__(batch)
    }
    
    class DistributedBucketSampler {
        +__init__(dataset, batch_size, ...)
        +__iter__()
        +__len__()
    }
    
    TextAudioLoader --> TextAudioCollate : feeds data to
    TextAudioCollate --> DistributedBucketSampler : creates batches for
```

Key components of the data loading system:

1. **TextAudioLoader**: Reads entries from the filelist, loads audio files, and prepares text representations
2. **TextAudioCollate**: Handles variable-length sequences by padding and creates batches
3. **DistributedBucketSampler**: Optimizes training by grouping samples of similar lengths

These classes work together to efficiently load and preprocess data during training.

Sources: [README.md:47-54]()

## Configuration System

The VITS repository uses JSON configuration files to specify model parameters, training settings, and dataset options:

### Configuration Structure

Configuration files are stored in the `configs/` directory:
- `ljs_base.json`: Configuration for LJ Speech (single-speaker)
- `vctk_base.json`: Configuration for VCTK (multi-speaker)

These files contain parameters organized into sections:

```json
{
  "train": {
    "log_interval": 200,
    "eval_interval": 1000,
    "seed": 1234,
    "epochs": 10000,
    "learning_rate": 2e-4,
    "batch_size": 32
  },
  "data": {
    "training_files": "filelists/ljs_audio_text_train_filelist.txt",
    "validation_files": "filelists/ljs_audio_text_val_filelist.txt",
    "text_cleaners": ["english_cleaners"],
    "sampling_rate": 22050,
    "filter_length": 1024,
    "hop_length": 256,
    "n_mel_channels": 80
  },
  "model": {
    // Model architecture parameters
  }
}
```

Training is initiated using these configuration files:

```bash
# For LJ Speech
python train.py -c configs/ljs_base.json -m ljs_base

# For VCTK
python train_ms.py -c configs/vctk_base.json -m vctk_base
```

The `-m` parameter specifies the output directory name for model checkpoints and logs.

Sources: [README.md:47-54]()

## Overall Repository Organization

The VITS repository is organized into several key files and directories:

#### Diagram: Repository Structure and Data Flow

```mermaid
flowchart TD
    subgraph "Repository Structure"
        direction TB
        Repo["VITS Repository"]
        
        Repo --> DataDir["data_utils.py\nTextAudioLoader\nTextAudioCollate"]
        Repo --> MelProc["mel_processing.py\nmel_spectrogram_torch"]
        Repo --> Models["models.py\nSynthesizerTrn"]
        Repo --> Commons["commons.py\nUtility Functions"]
        Repo --> Loss["losses.py\nLoss Functions"]
        Repo --> MA["monotonic_align/\nMonotonic Alignment Search"]
        
        Repo --> Train["train.py\nSingle-speaker Training"]
        Repo --> TrainMS["train_ms.py\nMulti-speaker Training"]
        
        Repo --> ConfigsDir["configs/\nljs_base.json\nvctk_base.json"]
        Repo --> FilelistsDir["filelists/\nTraining/Val/Test Lists"]
        Repo --> LogsDir["logs/\nModel Checkpoints"]
        
        Repo --> DummyLinks["DUMMY1/ & DUMMY2/\nSymbolic Links to Datasets"]
        Repo --> Inference["inference.ipynb\nModel Inference"]
    end
    
    subgraph "Data Flow During Training"
        FilelistsDir --> DataDir
        DataDir --> |"Text & Audio Data"| Train
        DataDir --> |"Text & Audio Data"| TrainMS
        
        ConfigsDir --> |"Parameters"| Train
        ConfigsDir --> |"Parameters"| TrainMS
        
        MelProc --> |"Spectrograms"| DataDir
        MA --> |"Alignments"| Train
        MA --> |"Alignments"| TrainMS
        
        Train --> |"Save Checkpoints"| LogsDir
        TrainMS --> |"Save Checkpoints"| LogsDir
    end
```

### Key Files and Their Functions

| File | Purpose |
|------|---------|
| `commons.py` | Common utility functions and text processing |
| `data_utils.py` | Data loading and processing utilities |
| `losses.py` | Loss functions for adversarial training |
| `mel_processing.py` | Mel-spectrogram processing functions |
| `models.py` | Implementation of the VITS model architecture |
| `preprocess.py` | Text preprocessing script |
| `train.py` | Training script for single-speaker models |
| `train_ms.py` | Training script for multi-speaker models |

Sources: [README.md:1-58]()

## Using Custom Datasets

The VITS repository can be adapted to use custom datasets by following these steps:

1. **Prepare audio files**:
   - Format: WAV
   - Sampling rate: 22050 Hz
   - Channels: Mono
   - Quality: Clean speech with minimal noise

2. **Create symbolic links**:
   ```bash
   ln -s /path/to/custom_dataset DUMMY_CUSTOM
   ```

3. **Create filelists**:
   - Single-speaker format: `AUDIO_PATH|TRANSCRIPTION`
   - Multi-speaker format: `AUDIO_PATH|SPEAKER_ID|TRANSCRIPTION`

4. **Run preprocessing**:
   ```bash
   python preprocess.py --text_index N --filelists your_filelist.txt
   ```
   where `N` is the position of the transcription in your filelist format

5. **Create configuration file**:
   - Copy and modify existing configs (`ljs_base.json` or `vctk_base.json`)
   - Update paths to your custom filelists

6. **Train the model**:
   ```bash
   python train.py -c configs/your_config.json -m your_model_name
   ```
   or
   ```bash
   python train_ms.py -c configs/your_config.json -m your_model_name
   ```

Sources: [README.md:27-54]()

## Model Checkpoints and Logs

During training, model checkpoints and logs are saved in the `logs/` directory, organized by model name:

```
logs/
├── MODEL_NAME/
│   ├── G_STEPS.pth              # Generator checkpoint
│   ├── D_STEPS.pth              # Discriminator checkpoint
│   ├── config.json              # Configuration used
│   └── ...
```

These checkpoints can be used for inference as demonstrated in the `inference.ipynb` notebook.

Sources: [README.md:57-58]()

## Conclusion

This document has covered the dataset organization, file structure, and data processing pipeline of the VITS repository. Understanding these aspects is crucial for effectively training and using the VITS model for high-quality text-to-speech synthesis.

For information on training the model, see [Training Process](#4), and for inference procedures, see [Inference Process](#5).