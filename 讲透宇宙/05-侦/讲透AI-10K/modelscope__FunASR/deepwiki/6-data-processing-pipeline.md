<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 6 Data Processing Pipeline · fetched 2026-11-19 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat.png](docs/images/wechat.png)
- [funasr/auto/auto_model.py](funasr/auto/auto_model.py)
- [funasr/bin/train.py](funasr/bin/train.py)
- [funasr/bin/train_ds.py](funasr/bin/train_ds.py)
- [funasr/datasets/audio_datasets/datasets.py](funasr/datasets/audio_datasets/datasets.py)
- [funasr/datasets/audio_datasets/espnet_samplers.py](funasr/datasets/audio_datasets/espnet_samplers.py)
- [funasr/datasets/audio_datasets/index_ds.py](funasr/datasets/audio_datasets/index_ds.py)
- [funasr/datasets/audio_datasets/samplers.py](funasr/datasets/audio_datasets/samplers.py)
- [funasr/datasets/audio_datasets/scp2len.py](funasr/datasets/audio_datasets/scp2len.py)
- [funasr/datasets/audio_datasets/update_jsonl.py](funasr/datasets/audio_datasets/update_jsonl.py)
- [funasr/datasets/dataloader_entry.py](funasr/datasets/dataloader_entry.py)
- [funasr/frontends/wav_frontend.py](funasr/frontends/wav_frontend.py)
- [funasr/models/language_model/rnn/decoders.py](funasr/models/language_model/rnn/decoders.py)
- [funasr/models/paraformer/decoder.py](funasr/models/paraformer/decoder.py)
- [funasr/models/sanm/attention.py](funasr/models/sanm/attention.py)
- [funasr/models/sanm_kws_streaming/model.py](funasr/models/sanm_kws_streaming/model.py)
- [funasr/models/scama/beam_search.py](funasr/models/scama/beam_search.py)
- [funasr/train_utils/average_nbest_models.py](funasr/train_utils/average_nbest_models.py)
- [funasr/train_utils/load_pretrained_model.py](funasr/train_utils/load_pretrained_model.py)
- [funasr/train_utils/trainer.py](funasr/train_utils/trainer.py)
- [funasr/train_utils/trainer_ds.py](funasr/train_utils/trainer_ds.py)
- [funasr/utils/misc.py](funasr/utils/misc.py)
- [tests/test_fsmn_vad_streaming_buffers.py](tests/test_fsmn_vad_streaming_buffers.py)
- [tests/test_punc_model_none.py](tests/test_punc_model_none.py)
- [tests/test_train_ds_distributed_config.py](tests/test_train_ds_distributed_config.py)
- [tests/test_trainer_ds_unvalidated_ckpt.py](tests/test_trainer_ds_unvalidated_ckpt.py)

</details>



This document describes the comprehensive data processing pipeline in FunASR, covering how audio and text data flows from raw input through feature extraction, batching, and post-processing to produce final recognition results.

## Overview

FunASR's data processing pipeline handles multiple stages:

1.  **Audio Loading**: Supporting files, URLs, byte streams, and raw arrays.
2.  **Feature Extraction**: Converting audio to filter bank features.
3.  **Dataset Management**: Organizing and batching training/inference data via custom samplers.
4.  **Timestamp Prediction**: Aligning recognized text with audio timing.
5.  **Post-processing**: Text formatting, punctuation restoration, and ITN.

The pipeline is designed to support both training and inference workflows, with flexible input formats and configurable processing stages. For details on specific stages, see the child pages:
*   [Audio Loading and Preprocessing](#6.1)
*   [Feature Extraction](#6.2)
*   [Dataset Classes and Samplers](#6.3)
*   [Timestamp Generation](#6.4)
*   [Post-processing and Formatting](#6.5)

## Audio Loading and Input Handling

The `load_audio_text_image_video()` function serves as the universal entry point for loading various input types [funasr/auto/auto_model.py:28](). It supports local files, URLs, and byte streams [funasr/auto/auto_model.py:21-25]().

### Input Source Processing

```mermaid
graph TB
    subgraph "Input_Sources"
        URL["HTTP/HTTPS_URL"]
        FILE["Local_File_Path"]
        BYTES["BytesIO/Byte_Stream"]
        ARRAY["NumPy_Array/Tensor"]
    end
    
    subgraph "funasr_auto_auto_model"
        AM_GEN["AutoModel.generate"]
        L_FUNC["load_audio_text_image_video"]
        DOWNLOAD["download_from_url"]
        L_BYTES["load_bytes"]
    end
    
    subgraph "funasr_utils_vad_utils"
        VAD_SLICE["slice_padding_audio_samples"]
        VAD_MERGE["merge_vad"]
    end
    
    URL --> DOWNLOAD
    DOWNLOAD --> AM_GEN
    FILE --> AM_GEN
    BYTES --> L_BYTES
    L_BYTES --> AM_GEN
    ARRAY --> AM_GEN
    
    AM_GEN --> L_FUNC
    AM_GEN --> VAD_SLICE
    VAD_SLICE --> VAD_MERGE
    VAD_MERGE --> OUTPUT["torch.Tensor"]
```

FunASR automatically handles resampling and channel reduction to ensure audio matches the model requirements. For VAD-enabled inference, the `AutoModel` orchestrates slicing and padding of audio samples [funasr/auto/auto_model.py:26-27](). For details, see [Audio Loading and Preprocessing](#6.1).

**Sources:** [funasr/auto/auto_model.py:21-30](), [funasr/auto/auto_model.py:71-104]()

## Feature Extraction

The `WavFrontend` class processes raw waveforms into filter bank features [funasr/frontends/wav_frontend.py:91-110](). This stage typically involves:
1.  **Fbank Computation**: Invoking `kaldi.fbank` to compute Mel-filter bank features [funasr/frontends/wav_frontend.py:171-181]().
2.  **LFR (Low Frame Rate)**: Downsampling frames via `apply_lfr` (e.g., stacking `lfr_m` frames with `lfr_n` stride) to reduce computational load [funasr/frontends/wav_frontend.py:63-86]().
3.  **CMVN (Cepstral Mean and Variance Normalization)**: Applying global normalization using pre-computed CMVN files [funasr/frontends/wav_frontend.py:46-60](), [funasr/frontends/wav_frontend.py:185-186]().

For details, see [Feature Extraction](#6.2).

**Sources:** [funasr/frontends/wav_frontend.py:46-196]()

## Dataset Classes and Samplers

FunASR utilizes a specialized dataset architecture for large-scale training. The `IndexDSJsonlRankFull` class manages data indexing from `.jsonl` files [funasr/datasets/audio_datasets/index_ds.py:16-32]().

### Training Data Flow and Samplers

```mermaid
graph TB
    subgraph "Data_Indexing"
        JSONL["IndexDSJsonlRankFull"]
        SCP["gen_scp_from_jsonl"]
    end

    subgraph "Batching_Logic"
        B_SAMPLER["CustomDistributedBatchSampler"]
        D_SAMPLER["CustomDistributedDynamicBatchSampler"]
        E_SAMPLER["EspnetStyleBatchSampler"]
    end

    subgraph "Training_Execution"
        TRAIN_BIN["funasr.bin.train.main"]
        TRAINER["funasr.train_utils.trainer.Trainer"]
        D_LOADER["torch.utils.data.DataLoader"]
    end

    JSONL --> B_SAMPLER
    JSONL --> D_SAMPLER
    JSONL --> E_SAMPLER
    
    B_SAMPLER --> D_LOADER
    D_SAMPLER --> D_LOADER
    E_SAMPLER --> D_LOADER
    
    D_LOADER --> TRAINER
    TRAIN_BIN --> TRAINER
```

Key components include:
*   **Samplers**: `CustomDistributedBatchSampler` and `EspnetStyleBatchSampler` handle distributed data loading, ensuring each rank receives appropriate batches [funasr/datasets/audio_datasets/samplers.py:50-100](), [funasr/datasets/audio_datasets/espnet_samplers.py:41-56]().
*   **Dynamic Batching**: `CustomDistributedDynamicBatchSampler` groups samples by length to minimize padding [funasr/datasets/audio_datasets/samplers.py:16-20]().
*   **Trainer**: The `Trainer` class manages the training loop, including gradient accumulation and checkpointing [funasr/train_utils/trainer.py:39-100]().

For details, see [Dataset Classes and Samplers](#6.3).

**Sources:** [funasr/datasets/audio_datasets/samplers.py:14-100](), [funasr/datasets/audio_datasets/espnet_samplers.py:13-105](), [funasr/datasets/audio_datasets/index_ds.py:13-145](), [funasr/train_utils/trainer.py:39-146]()

## Timestamp Generation

Timestamping in FunASR provides millisecond-level alignment for recognized text.
1.  **Sentence Timestamping**: `timestamp_sentence` and `timestamp_sentence_en` tools handle language-specific alignment [funasr/auto/auto_model.py:23-24]().
2.  **VAD Alignment**: For long audio, `_vad_segment_sentences` maps ASR chunks back to original VAD segments [funasr/auto/auto_model.py:71-104]().
3.  **CIF Mechanism**: Integrated weights are used to predict token boundaries, which are then scaled to time units.

For details, see [Timestamp Generation](#6.4).

**Sources:** [funasr/auto/auto_model.py:23-24](), [funasr/auto/auto_model.py:71-104]()

## Post-processing and Formatting

After the model generates raw text or token sequences, the pipeline applies formatting to improve readability.

### Post-processing Components
*   **Punctuation Restoration**: The `_punctuate_surface_text` function inserts predicted punctuation without altering the original ASR text [funasr/auto/auto_model.py:134-151]().
*   **Inverse Text Normalization (ITN)**: Handled via `FunTextProcessing` integration to convert spoken numbers/dates to written forms.
*   **Hotword Processing**: `apply_postprocess_hotwords_to_results` applies contextual biasing and boosts specific terms [funasr/auto/auto_model.py:32]().
*   **VAD Text Joining**: `_join_vad_texts` merges segments while handling language-specific spacing (e.g., no spaces between Chinese characters) [funasr/auto/auto_model.py:56-68]().

For details, see [Post-processing and Formatting](#6.5).

**Sources:** [funasr/auto/auto_model.py:56-68](), [funasr/auto/auto_model.py:134-187](), [funasr/auto/auto_model.py:32]()

---

