<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 7 Finetuning · fetched 2026-11-12 -->

# Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- finetuning/README.md
- finetuning/README_zh.md
- finetuning/sft.py

</details>



The `finetuning/` directory provides a comprehensive Supervised Finetuning (SFT) workflow for the MOSS-TTS-Nano architecture. This pipeline is designed to transform raw audio-text pairs into specialized model checkpoints for tasks such as specific speaker adaptation or reference-conditioned voice cloning.

The workflow follows a strict linear progression: raw data collection, audio code pre-computation (encoding), teacher-forcing sample packing, and finally distributed training using the `accelerate` library.

### High-Level Workflow

The finetuning process is orchestrated through several specialized scripts:

1.  **Data Preparation**: `prepare_data.py` uses the audio codec to convert raw waveforms into discrete tokens (`audio_codes`).
2.  **Dataset Packing**: `dataset.py` handles the logic of merging text, instructions, and audio tokens into sequences suitable for the LLM.
3.  **Training**: `sft.py` executes the training loop with support for mixed-precision (bf16) and Distributed Data Parallel (DDP).
4.  **Verification**: `verify.py` provides a lightweight inference utility to test the resulting checkpoints.

For a streamlined experience, the `run_train.sh` shell script can chain these steps together [finetuning/README.md:200-206]().

### Finetuning Data Flow
The following diagram illustrates the transformation of raw input data into a deployable model checkpoint.

**Diagram: Finetuning Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Raw Input Space"
        A["raw_data.jsonl"] --> B["prepare_data.py"]
        WAV["*.wav files"] --> B
    end

    subgraph "Code Entity Space"
        B -- "Encode via MOSS-Audio-Tokenizer-Nano" --> C["prepared_data.jsonl"]
        C --> D["MossTTSNanoSFTDataset"]
        D -- "Teacher Forcing Packing" --> E["sft.py"]
        
        subgraph "Training Process"
            E --> F["Accelerator.backward()"]
            F --> G["Checkpoint Save"]
        end
    end

    subgraph "Output Space"
        G --> H["checkpoint-last/"]
        H --> I["verify.py"]
    end
```
Sources: [finetuning/README.md:3-9](), [finetuning/sft.py:26-27](), [finetuning/README.md:237-246]()

---

## Data Preparation

Before training can begin, raw audio must be converted into the discrete representation used by the model. The `prepare_data.py` script manages this by loading the `MOSS-Audio-Tokenizer-Nano` and processing a JSONL manifest containing file paths and text.

The pipeline supports two primary formats:
*   **Plain Pairs**: Simple `text` and `audio` fields [finetuning/README.md:34-39]().
*   **Voice Cloning**: Includes an additional `ref_audio` field used to condition the model on a specific speaker [finetuning/README.md:41-52]().

To handle large datasets, `prepare_data.py` supports multi-GPU parallel encoding via `accelerate launch`, which outputs sharded JSONL files (e.g., `rank00000-of-00016.jsonl`) [finetuning/README.md:99-116]().

For details, see [Data Preparation (prepare_data.py & dataset.py)](#7.1).

---

## Training & Verification

Training is performed by `sft.py`, which implements a standard supervised finetuning loop for causal language models. The script is optimized for efficiency, with a peak memory usage of approximately **3.23 GiB** on a single GPU using `bf16` mixed precision and a sequence length of 1024 [finetuning/README.md:186-188]().

### Training Configuration
The trainer uses several key parameters to balance text and audio learning:
*   `--channelwise-loss-weight`: Allows weighting the loss differently for the text head versus the multiple RVQ audio heads [finetuning/sft.py:83-90]().
*   `--max-length`: Defines the fixed sequence length for sample truncation and padding [finetuning/sft.py:63-63]().
*   `--mixed-precision`: Defaults to `bf16` for modern GPU architectures [finetuning/sft.py:80-80]().

### Verification
Once training is complete, `verify.py` is used to run quick inference checks in either `voice_clone` or `continuation` modes to ensure the model has learned the target patterns [finetuning/README.md:230-236]().

For details, see [Training & Verification (sft.py, run_train.sh, verify.py)](#7.2).

---

## System Integration
This diagram maps the finetuning components to the core runtime entities described in earlier sections of the documentation.

**Diagram: Finetuning to Runtime Mapping**
```mermaid
graph LR
    subgraph "Finetuning Components"
        SFT["sft.py"]
        PREP["prepare_data.py"]
    end

    subgraph "Core Runtime Entities"
        MODEL["AutoModelForCausalLM"]
        TOKENIZER["AutoTokenizer"]
        CODEC["MOSS-Audio-Tokenizer-Nano"]
    end

    PREP -- "uses" --> CODEC
    SFT -- "loads" --> MODEL
    SFT -- "loads" --> TOKENIZER
    SFT -- "outputs" --> CKPT["Checkpoint Directory"]
    CKPT -- "compatible with" --> NanoTTSService["NanoTTSService (Section 3.1)"]
```
Sources: [finetuning/sft.py:19-20](), [finetuning/sft.py:54-55](), [finetuning/README.md:192-198]()

---

