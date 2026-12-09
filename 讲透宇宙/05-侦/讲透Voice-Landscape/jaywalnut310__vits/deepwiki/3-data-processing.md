<!-- source: DeepWiki mcp.deepwiki.com · repo jaywalnut310/vits · page 3 Data Processing · fetched 2026-12-09 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_utils.py](data_utils.py)
- [mel_processing.py](mel_processing.py)
- [preprocess.py](preprocess.py)

</details>



This document details the data processing pipeline in the VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) system. The pipeline handles the transformation of raw text and audio inputs into the formats required for model training and inference.

For information about the text processing specifically, see [Text Processing](#3.1). For audio and spectrogram details, see [Audio and Spectrogram Processing](#3.2).

## Data Processing Overview

The VITS data processing system comprises three main components:
1. Text processing - cleaning and converting text to token sequences
2. Audio processing - converting audio to mel spectrograms
3. Data loading - batching and preparing data for model training

The diagram below illustrates the overall data flow:

```mermaid
flowchart TD
    subgraph "Text Processing"
        RawText["Raw Text"] --> TextClean["Text Cleaning"]
        TextClean --> TextSeq["text_to_sequence"]
        TextSeq --> BlankTokens["commons.intersperse"]
    end
    
    subgraph "Audio Processing"
        AudioFile["Audio File"] --> LoadWAV["load_wav_to_torch"]
        LoadWAV --> AudioNorm["Audio Normalization"]
        AudioNorm --> Spectrogram["spectrogram_torch"]
        Spectrogram --> MelSpec["spec_to_mel_torch"]
        MelSpec --> SpecNorm["spectral_normalize_torch"]
        SpecNorm --> CachedSpec["Cached .spec.pt file"]
    end
    
    subgraph "Data Loading"
        Filelist["Filelist (.txt)"] --> TextAudioLoader["TextAudioLoader"]
        TextAudioLoader --> Filtering["Length Filtering"]
        Filtering --> GetItem["get_audio_text_pair"]
        GetItem --> TextAudioCollate["TextAudioCollate"]
        TextAudioCollate --> Batches["Batched Data"]
        
        Batches --> BucketSampler["DistributedBucketSampler"]
    end
    
    TextProcessing -.-> TextAudioLoader
    AudioProcessing -.-> TextAudioLoader
```

Sources: [data_utils.py:14-97](). [mel_processing.py:19-112]()

## Text Processing Workflow

Text processing in VITS includes cleaning the text input, converting it to sequences of integers, and optionally adding blank tokens for improved alignment.

```mermaid
sequenceDiagram
    participant Input as "Raw Text Input"
    participant Preprocess as "preprocess.py"
    participant TextUtils as "text.py"
    participant DataUtils as "TextAudioLoader.get_text()"
    participant Commons as "commons.intersperse()"
    
    Input->>Preprocess: Text input
    Preprocess->>TextUtils: _clean_text(text, cleaners)
    TextUtils->>Preprocess: Cleaned text
    
    Input->>DataUtils: Text input
    alt cleaned_text=True
        DataUtils->>TextUtils: cleaned_text_to_sequence(text)
    else cleaned_text=False
        DataUtils->>TextUtils: text_to_sequence(text, text_cleaners)
    end
    TextUtils->>DataUtils: Integer sequence
    
    alt add_blank=True
        DataUtils->>Commons: intersperse(text_norm, 0)
        Commons->>DataUtils: Sequence with blank tokens
    end
    
    DataUtils->>DataUtils: Convert to torch.LongTensor
```

Sources: [preprocess.py:1-26](), [data_utils.py:83-91]()

### Text Preprocessing

The text preprocessing step converts raw text input into cleaned format and then to sequences of integers:

1. **Raw text input** is processed through text cleaners specified in configuration
2. **Text to sequence conversion** maps characters to integer tokens
3. **Blank token insertion** (optional) intersperses zeros between text tokens to facilitate alignment learning

Key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `text_cleaners` | List of cleaner functions to apply | `["english_cleaners2"]` |
| `cleaned_text` | Whether to use pre-cleaned text | `False` |
| `add_blank` | Whether to add blank tokens between characters | `True` |
| `min_text_len` | Minimum text sequence length | `1` |
| `max_text_len` | Maximum text sequence length | `190` |

Sources: [data_utils.py:20-34](), [preprocess.py:7-10]()

## Audio Processing Workflow

Audio processing converts raw WAV files into mel spectrograms for model training:

```mermaid
flowchart LR
    subgraph "Audio Loading"
        WAV["WAV File"] --> LoadWAV["load_wav_to_torch"]
        LoadWAV --> SRCheck["Check sampling_rate"]
        SRCheck --> Normalize["audio / max_wav_value"]
    end
    
    subgraph "Spectrogram Calculation"
        Normalize --> SpecCheck["Check for cached .spec.pt"]
        
        SpecCheck -- "Not cached" --> STFT["torch.stft"]
        STFT --> MagSpec["Magnitude Spectrogram"]
        MagSpec --> MelTransform["mel_basis transform"]
        MelTransform --> LogCompress["spectral_normalize_torch"]
        LogCompress --> SaveSpec["torch.save(spec, spec_filename)"]
        
        SpecCheck -- "Cached" --> LoadSpec["torch.load(spec_filename)"]
    end
    
    SaveSpec --> Return["Return spec, audio_norm"]
    LoadSpec --> Return
```

Sources: [data_utils.py:65-81](), [mel_processing.py:51-111]()

### Mel Spectrogram Processing

The `mel_spectrogram_torch` function in `mel_processing.py` performs the following steps:

1. Validates audio input (ensures values are within [-1.0, 1.0])
2. Pads the audio for STFT computation
3. Applies Short-Time Fourier Transform (STFT) using hann window
4. Calculates magnitude spectrogram
5. Converts to mel scale using mel basis matrices
6. Applies spectral normalization (log compression)

Key parameters:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `n_fft` | FFT size | 1024 |
| `num_mels` | Number of mel bands | 80 |
| `sampling_rate` | Audio sampling rate | 22050 |
| `hop_size` | Frame shift | 256 |
| `win_size` | Window size | 1024 |
| `fmin` | Minimum frequency | 0 |
| `fmax` | Maximum frequency | 8000 |

Sources: [mel_processing.py:85-112]()

## Data Loading Pipeline

VITS uses custom PyTorch data loading classes to efficiently load, filter, and batch text-audio pairs:

```mermaid
classDiagram
    class TextAudioLoader {
        +audiopaths_and_text: list
        +text_cleaners: list
        +max_wav_value: float
        +sampling_rate: int
        +filter_length: int
        +hop_length: int
        +win_length: int
        +add_blank: bool
        +min_text_len: int
        +max_text_len: int
        +lengths: list
        +_filter()
        +get_audio_text_pair()
        +get_audio(filename)
        +get_text(text)
    }
    
    class TextAudioSpeakerLoader {
        +audiopaths_sid_text: list
        +text_cleaners: list
        +max_wav_value: float
        +sampling_rate: int
        +filter_length: int
        +hop_length: int
        +win_length: int
        +add_blank: bool
        +min_text_len: int
        +max_text_len: int
        +lengths: list
        +_filter()
        +get_audio_text_speaker_pair()
        +get_audio(filename)
        +get_text(text)
        +get_sid(sid)
    }
    
    class TextAudioCollate {
        +return_ids: bool
        +__call__(batch)
    }
    
    class TextAudioSpeakerCollate {
        +return_ids: bool
        +__call__(batch)
    }
    
    class DistributedBucketSampler {
        +lengths: list
        +batch_size: int
        +boundaries: list
        +buckets: list
        +num_samples_per_bucket: list
        +_create_buckets()
        +_bisect(x)
    }
    
    TextAudioLoader --|> torch.utils.data.Dataset
    TextAudioSpeakerLoader --|> torch.utils.data.Dataset
    DistributedBucketSampler --|> torch.utils.data.distributed.DistributedSampler
```

Sources: [data_utils.py:14-392]()

### Data Filtering and Bucketization

The VITS data loading process includes several optimization techniques:

1. **Text length filtering** - Removes samples with text that's too long or too short
2. **Spectrogram caching** - Saves computed spectrograms as `.spec.pt` files to disk
3. **Length-based batching** - Groups samples of similar lengths together for efficiency

The `DistributedBucketSampler` organizes samples into buckets based on their lengths, which improves training efficiency by reducing padding:

```mermaid
flowchart TD
    subgraph "DistributedBucketSampler"
        Lengths["Sample Lengths"] --> Boundaries["Length Boundaries"]
        Boundaries --> Buckets["Create Length Buckets"]
        Buckets --> BatchSizes["Calculate Samples Per Bucket"]
        BatchSizes --> Shuffle["Shuffle Within Buckets"]
        Shuffle --> Distribute["Distribute Across GPUs"]
        Distribute --> CreateBatches["Create Final Batches"]
    end
```

Sources: [data_utils.py:296-392]()

### Multi-Speaker Support

For multi-speaker models, the `TextAudioSpeakerLoader` extends the functionality of `TextAudioLoader` to include speaker ID handling:

1. The dataset expects filelists with format: `path|speaker_id|text`
2. Speaker IDs are converted to integer tensors
3. The collator handles the additional speaker information

This approach enables the model to synthesize speech in different speaker voices by conditioning on the speaker embeddings.

Sources: [data_utils.py:151-293]()

## Data Flow During Training

During training, data flows through the system as follows:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        Filelists["Filelists (.txt)"] --> TextProcess["Text Preprocessing"]
        AudioFiles["Audio Files (.wav)"] --> SpecProcess["Spectrogram Processing"]
    end
    
    subgraph "Training Pipeline"
        TextProcess --> DataLoader["PyTorch DataLoader"]
        SpecProcess --> DataLoader
        
        DataLoader --> Loader["TextAudioLoader"]
        Loader --> Collator["TextAudioCollate"]
        Collator --> Sampler["DistributedBucketSampler"]
        
        Sampler --> ModelInput["Input to VITS Model"]
        ModelInput --> Forward["Model Forward Pass"]
        Forward --> Loss["Loss Calculation"]
        Loss --> Backward["Backpropagation"]
    end
    
    DataPreparation -.-> TrainingPipeline
```

Sources: [data_utils.py:14-392]()

## File Input Format

VITS uses text files called "filelists" to specify the data for training. These files follow a specific format:

### Single-speaker format:
```
/path/to/audio.wav|Transcription text goes here
```

### Multi-speaker format:
```
/path/to/audio.wav|speaker_id|Transcription text goes here
```

The filelists are loaded using the `load_filepaths_and_text` function, which parses the pipe-delimited format.

Sources: [data_utils.py:21](), [data_utils.py:158]()

## Summary

The VITS data processing pipeline provides a comprehensive system for:
- Processing and cleaning text input
- Converting raw audio to mel spectrograms
- Efficiently loading and batching data for training
- Supporting both single-speaker and multi-speaker models

This pipeline ensures that the model receives properly formatted inputs during both training and inference, enabling high-quality text-to-speech synthesis.

---

