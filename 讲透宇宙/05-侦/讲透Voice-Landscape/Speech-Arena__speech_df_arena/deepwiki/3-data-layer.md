<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · page 3 Data Layer · fetched 2026-12-09 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/evaluation_helper.py](utils/evaluation_helper.py)

</details>



The **Data Layer** in the Speech DF Arena toolkit is responsible for the ingestion, preprocessing, and batching of audio data for model evaluation. It provides a standardized interface that decouples model architectures from specific dataset directory structures by using absolute-path protocol files and a unified PyTorch Lightning `DataModule`.

### High-Level Architecture

The data flow begins with a CSV protocol file, which is processed by a `Dataset_Eval` instance. This dataset handles the loading of raw audio files via `librosa` and applies optional fixed-length padding or trimming. The `DataModule` then wraps this dataset to provide multi-process data loading to the `pl.Trainer`.

#### Data Flow Overview
"Data Layer Component Relationships"
```mermaid
graph TD
    subgraph "Natural Language Space"
        CSV["Protocol CSV (file_name, label)"]
        Audio["Raw Audio Files (.wav, .flac)"]
    end

    subgraph "Code Entity Space"
        DM["DataModule (utils/datamodule.py)"]
        DS["Dataset_Eval (utils/datamodule.py)"]
        COL["collate_fn (utils/datamodule.py)"]
        PAD["pad (utils/datamodule.py)"]
        LOAD["librosa.load (16kHz)"]
    end

    CSV --> DM
    DM --> DS
    DS --> LOAD
    LOAD --> Audio
    DS --> PAD
    DS --> COL
    COL --> BATCH["PyTorch Batch"]
```
Sources: [utils/datamodule.py:1-118](), [utils/evaluation_helper.py:69-76]()

---

### Key Components

#### 3.1 DataModule & Dataset
The core of the data layer is defined in `utils/datamodule.py`. The `Dataset_Eval` class implements the standard PyTorch `Dataset` interface, ensuring all audio is resampled to **16 kHz** upon loading. A critical feature is the `pad()` function, which can be toggled via the `--fix_length` CLI argument to ensure all audio samples are exactly 4 seconds (64,000 samples) long.

For details, see [DataModule & Dataset](#3.1).

#### 3.2 Protocol Files
The toolkit uses a standardized CSV schema to handle diverse datasets (e.g., ASVSpoof, ADD, LibriSeVoc) without requiring specific directory hierarchies. Each protocol file contains two columns: `file_name` (absolute path to the audio) and `label` (`spoof` or `bonafide`). The toolkit currently supports 14 standardized protocols out-of-the-box.

For details, see [Protocol Files](#3.2).

#### 3.3 Audio Augmentation
To test model robustness, the toolkit includes a suite of augmentation utilities located in `utils/augmentation_utils/`. These modules allow for the simulation of real-world acoustic environments and transmission artifacts, including additive noise, RIR-based reverberation, and VoIP codec effects (G.711, Opus).

For details, see [Audio Augmentation](#3.3).

---

### Data Interaction Map

The following diagram illustrates how the `evaluate_across_models_across_datasets` orchestrator initializes the data components and links them to the evaluation loop.

"Orchestrator to Data Layer Integration"
```mermaid
sequenceDiagram
    participant O as evaluation_helper.py
    participant DM as DataModule
    participant DS as Dataset_Eval
    participant T as pl.Trainer

    O->>DM: "Init with protocol_path & fix_length"
    O->>DM: "prepare_data()"
    O->>DM: "setup('test')"
    DM->>DS: "Instantiate Dataset_Eval"
    O->>T: "test(_model, datamodule=data_module)"
    T->>DM: "test_dataloader()"
    DM->>DS: "__getitem__(index)"
    DS->>DS: "pad() to 4s (if fix_length)"
    DS-->>T: "Yields Batch"
```
Sources: [utils/evaluation_helper.py:43-76](), [utils/datamodule.py:73-118]()

### Summary Table: Data Specifications

| Feature | Specification | Code Reference |
| :--- | :--- | :--- |
| **Sampling Rate** | 16,000 Hz | [utils/datamodule.py:46]() |
| **Fixed Duration** | 4 Seconds (64,000 samples) | [utils/datamodule.py:10]() |
| **Labels** | `spoof`, `bonafide` | [README.md:41]() |
| **Protocol Format** | CSV (comma separated) | [README.md:32-38]() |
| **Loading Library** | `librosa` | [utils/datamodule.py:46]() |

Sources: [utils/datamodule.py:1-118](), [README.md:30-45]()

---

