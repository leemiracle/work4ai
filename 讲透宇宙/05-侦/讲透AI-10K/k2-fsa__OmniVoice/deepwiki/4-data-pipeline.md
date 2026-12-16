<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/OmniVoice · page 4 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_preparation.md](docs/data_preparation.md)
- [omnivoice/scripts/jsonl_to_webdataset.py](omnivoice/scripts/jsonl_to_webdataset.py)
- [omnivoice/utils/audio.py](omnivoice/utils/audio.py)

</details>



The OmniVoice data pipeline is designed to transform raw, heterogeneous audio collections into a unified, high-performance training format based on **WebDataset**. This architecture minimizes disk I/O bottlenecks by packing thousands of small audio files into sequential tar shards, paired with external JSONL metadata for flexible filtering and modification.

The pipeline transitions data from the **Natural Language Space** (raw transcripts and file paths) into the **Code Entity Space** (discrete multi-layer tokens) through a series of specialized scripts and processing stages.

### Pipeline Flow Overview

The following diagram illustrates the standard progression from raw input to training-ready manifests, highlighting the primary scripts involved in the transformation.

**Title: OmniVoice Data Transformation Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Audio (.wav/.flac)"] 
        B["JSONL Manifest"]
    end

    subgraph "Processing Stage (Scripts)"
        C["jsonl_to_webdataset.py"]
        D["extract_audio_tokens.py"]
        E["denoise_audio.py"]
    end

    subgraph "Output Space (WebDataset)"
        F["shard-000000.tar (Audio Tokens)"]
        G["shard-000000.jsonl (Metadata)"]
        H["data.lst (Global Manifest)"]
    end

    B --> C
    A --> C
    C -- "Raw Audio Shards" --> D
    B -- "Direct Input" --> D
    D --> F
    D --> G
    D --> H
    
    A -- "Optional" --> E
    E -- "Denoised Shards" --> D
```
Sources: [docs/data_preparation.md:3-42](), [omnivoice/scripts/jsonl_to_webdataset.py:18-49]()

---

### Standard Data Preparation
The standard pipeline focuses on converting raw audio and text transcripts into discrete audio tokens. OmniVoice utilizes the `higgs-audio-v2-tokenizer` to represent audio as an 8-layer matrix of discrete codes stored as `.npy` files within tar archives [docs/data_preparation.md:144-152]().

Key components include:
*   **`jsonl_to_webdataset.py`**: A utility to pack raw audio files into WebDataset shards. It handles resampling via `torchaudio.functional.resample` and uses `ProcessPoolExecutor` for parallel processing [omnivoice/scripts/jsonl_to_webdataset.py:154-194]().
*   **`extract_audio_tokens.py`**: The primary entry point that performs tokenization and sharding. It can consume either raw JSONL manifests or existing raw-audio WebDatasets [docs/data_preparation.md:24-57]().
*   **`data.lst`**: A manifest file where each line contains the absolute path to a `.tar` shard, its companion `.jsonl` metadata, the sample count, and the total duration [docs/data_preparation.md:124-133]().

For a step-by-step guide on running these scripts and the required JSONL schema, see [Standard Data Preparation](#4.1).

Sources: [docs/data_preparation.md:6-70](), [omnivoice/scripts/jsonl_to_webdataset.py:37-48](), [omnivoice/utils/audio.py:69-88]()

---

### Advanced Data Preparation
For datasets with environmental noise or varying recording quality, OmniVoice provides an advanced pipeline that integrates speech enhancement and robustness augmentation.

*   **Denoising**: Uses the `Sidon` model via `denoise_audio.py` to extract clean speech from noisy backgrounds before tokenization.
*   **Noise Augmentation**: The script `extract_audio_tokens_add_noise.py` injects environmental noise and Room Impulse Responses (RIR) into the prompt prefix. This ensures the model remains robust to noisy reference audio during zero-shot voice cloning.

For details on Sidon model integration and RIR augmentation, see [Advanced Data Preparation (Denoising & Noise Augmentation)](#4.2).

Sources: [docs/data_preparation.md:182-182]()

---

### Dataset and DataLoader Internals
The training engine consumes the processed shards through a sophisticated loading stack designed for high-throughput multi-node training. The pipeline handles complex logic such as sequence packing to minimize padding and length-based bucketing.

**Title: Data Loading Architecture (Code Entity Space)**
```mermaid
graph BT
    subgraph "PyTorch DataLoader"
        Collator["PackingDataCollator"]
    end

    subgraph "Iterable Stack"
        Packer["PackingIterableDataset"]
        Bucket["StreamLengthGroupDataset"]
        Processor["OmniVoiceSampleProcessor"]
        Mux["MuxWebDatasetReader"]
    end

    subgraph "Source Shards"
        S1["WebDatasetReader (Dataset A)"]
        S2["WebDatasetReader (Dataset B)"]
    end

    S1 --> Mux
    S2 --> Mux
    Mux --> Processor
    Processor --> Bucket
    Bucket --> Packer
    Packer --> Collator
```

The loading stack includes:
*   **`WebDatasetReader`**: Reads `.npy` tokens and `.jsonl` metadata from shards.
*   **`OmniVoiceSampleProcessor`**: Handles runtime logic including language/instruction token injection and the diffusion masking strategy.
*   **`PackingIterableDataset`**: Efficiently packs multiple short samples into a single training sequence of fixed length [docs/data_preparation.md:3-4]().
*   **Data Config**: A JSON structure that defines training/validation sets, manifest paths, and dataset weights via the `repeat` parameter [docs/data_preparation.md:158-178]().

For technical details on the `OmniVoiceSampleProcessor` and `PackingIterableDataset`, see [Dataset and DataLoader Internals](#4.3).

Sources: [docs/data_preparation.md:3-4](), [docs/data_preparation.md:158-178](), [omnivoice/utils/audio.py:150-185]()

---

