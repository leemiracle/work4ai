<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Speech · page 2 Core Framework · fetched 2026-11-19 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/core/core.rst](docs/source/core/core.rst)
- [nemo/collections/asr/parts/submodules/spectr_augment.py](nemo/collections/asr/parts/submodules/spectr_augment.py)
- [nemo/collections/speechlm2/modules/perception.py](nemo/collections/speechlm2/modules/perception.py)
- [nemo/collections/speechlm2/parts/lr_only_resume.py](nemo/collections/speechlm2/parts/lr_only_resume.py)
- [nemo/collections/tts/g2p/models/ctc.py](nemo/collections/tts/g2p/models/ctc.py)
- [nemo/core/classes/common.py](nemo/core/classes/common.py)
- [nemo/core/classes/modelPT.py](nemo/core/classes/modelPT.py)
- [nemo/core/connectors/save_restore_connector.py](nemo/core/connectors/save_restore_connector.py)
- [tests/collections/asr/test_asr_modules.py](tests/collections/asr/test_asr_modules.py)
- [tests/collections/common/test_lhotse_dataloading.py](tests/collections/common/test_lhotse_dataloading.py)
- [tests/collections/common/test_lhotse_temperature_reweighting.py](tests/collections/common/test_lhotse_temperature_reweighting.py)
- [tests/collections/speechlm2/test_lr_only_resume.py](tests/collections/speechlm2/test_lr_only_resume.py)
- [tests/core/test_artifact_paths.py](tests/core/test_artifact_paths.py)
- [tests/core/test_g2p_artifact_compatibility.py](tests/core/test_g2p_artifact_compatibility.py)
- [tests/core/test_restored_artifacts.py](tests/core/test_restored_artifacts.py)
- [tests/core/test_save_restore.py](tests/core/test_save_restore.py)

</details>



The NeMo core framework provides a unified set of abstractions for building, training, and managing deep learning models across different speech and language domains. By leveraging **PyTorch Lightning** and **Hydra**, NeMo standardizes model lifecycle management, from semantic tensor validation to distributed checkpointing.

## Primary Abstractions

The framework is built upon three foundational pillars that bridge the gap between standard PyTorch modules and production-ready conversational AI models.

### ModelPT and NeuralModule
`ModelPT` is the base class for all NeMo models, inheriting from `lightning.pytorch.LightningModule` [nemo/core/classes/modelPT.py:60-63](). It serves as a wrapper that encapsulates the model architecture, data loaders, optimizers, and schedulers into a single, portable entity [nemo/core/classes/modelPT.py:65-79]().

`NeuralModule` extends `torch.nn.Module` to provide semantic typing and standardized input/output definitions. While `ModelPT` represents a full system (e.g., an ASR model like `EncDecCTCModel`), `NeuralModule` represents functional building blocks (e.g., an encoder or a decoder) [nemo/core/classes/modelPT.py:36]().

### Neural Types
The `NeuralType` system provides a mechanism for semantic tensor validation. Unlike standard PyTorch which only checks tensor shapes and dtypes, NeMo's typing system validates the **meaning** of the data (e.g., distinguishing between a Mel-spectrogram and a linear spectrogram) and its axis semantics (e.g., Batch, Time, Dimension) [nemo/core/classes/common.py:46-48]().

### SaveRestoreConnector
NeMo uses a specialized `.nemo` file format, which is a tar archive containing the model weights, configuration, and required artifacts (like tokenizers or lexicons). The `SaveRestoreConnector` manages the serialization and reconstruction of these models across different environments [nemo/core/connectors/save_restore_connector.py:44-51]().

---

## Code Entity Mapping

The following diagrams illustrate how the natural language concepts of the NeMo framework map to specific classes and files in the codebase.

### Core Class Hierarchy
```mermaid
graph TD
    subgraph "Lightning Integration"
        PL["LightningModule"]
    end

    subgraph "NeMo Core Classes"
        Model["Model"]
        MPT["ModelPT"]
        NM["NeuralModule"]
        Typing["Typing"]
    end

    PL --> MPT
    Model --> MPT
    NM --> Typing
    MPT --> NM
    
    subgraph "Functionality"
        SRC["SaveRestoreConnector"]
        TC["@typecheck"]
    end

    MPT -- "uses" --> SRC
    Typing -- "provides" --> TC
```
**Sources:** [nemo/core/classes/modelPT.py:52-57](), [nemo/core/classes/module.py:27-35](), [nemo/core/classes/common.py:16-52]()

### Training and Optimization Logic
```mermaid
graph LR
    subgraph "Optimization Space"
        EXPM["exp_manager"]
        OPT["Optimizer Registry"]
        SCHED["LR Schedulers"]
    end

    subgraph "Model Entities"
        MPT_INST["ModelPT Instance"]
        CFG["DictConfig"]
    end

    CFG --> MPT_INST
    EXPM -- "configures" --> MPT_INST
    MPT_INST -- "calls" --> OPT
    MPT_INST -- "calls" --> SCHED
```
**Sources:** [nemo/utils/exp_manager.py:37-55](), [nemo/core/classes/modelPT.py:130-137](), [nemo/core/optim/lr_scheduler.py:39-49]()

---

## Subsystem Overviews

### [ModelPT and NeuralModule Abstractions](#2.1)
`ModelPT` handles the lifecycle of a model, including configuration via Hydra `DictConfig` [nemo/core/classes/modelPT.py:109-124](), artifact registration, and setup of data loaders [nemo/core/classes/modelPT.py:152-171](). `NeuralModule` enforces the implementation of `input_types` and `output_types` to ensure modules can be safely composed.

For details, see [ModelPT and NeuralModule Abstractions](#2.1).

### [Neural Types System](#2.2)
This system utilizes `ElementType` to define what is inside a tensor (e.g., `LogitsType`, `MelSpectrogramType`) and `AxisType` to define the dimensions (e.g., `AxisKind.Batch`, `AxisKind.Time`). The `@typecheck` decorator validates these types at runtime during the `forward` pass [nemo/core/classes/common.py:53-57]().

For details, see [Neural Types System](#2.2).

### [Experiment Manager and Checkpointing](#2.3)
The `exp_manager` is a high-level utility that configures PyTorch Lightning Trainers with NeMo-specific defaults. It manages logging (TensorBoard, WandB, MLFlow), automated checkpointing with `NeMoModelCheckpoint`, and handles cluster-specific features like preemption signaling and auto-resumption.

For details, see [Experiment Manager and Checkpointing](#2.3).

### [Optimizers and Learning Rate Schedulers](#2.4)
NeMo provides a registry for common optimizers (Adam, Fused Adam, LAMB, Muon, Distributed Fused Adam) and complex LR schedulers. These are configured via the `optim` section of the model configuration and instantiated via `prepare_lr_scheduler` [nemo/core/classes/modelPT.py:34-39]().

For details, see [Optimizers and Learning Rate Schedulers](#2.4).

### [Adapter Framework](#2.5)
The Adapter framework allows for Parameter-Efficient Fine-Tuning (PEFT) by injecting small, trainable modules into frozen `NeuralModule` instances. This is managed via mixins such as `AdapterModuleMixin` and `ASRAdapterMixin`, which enable adding, enabling, and disabling adapters without modifying core architecture code.

For details, see [Adapter Framework](#2.5).

---

## Model Serialization Workflow

The following diagram demonstrates the lifecycle of a `.nemo` file, from training to restoration, involving the `SaveRestoreConnector` and `AppState`.

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant MPT as ModelPT Instance
    participant SRC as SaveRestoreConnector
    participant Disk as .nemo File (Tar)

    Note over Script, Disk: Saving Process
    Script->>MPT: save_to("model.nemo")
    MPT->>SRC: save_to(model, path)
    SRC->>Disk: Pack weights, config.yaml, and artifacts
    
    Note over Script, Disk: Restoration Process
    Script->>MPT: restore_from("model.nemo")
    MPT->>SRC: restore_from(cls, path)
    SRC->>Disk: Extract to Temp
    SRC->>MPT: instantiate with config.yaml
    SRC->>MPT: load_state_dict(weights.ckpt)
    MPT->>Script: Ready for Inference/Fine-tuning
```
**Sources:** [nemo/core/classes/modelPT.py:60-145](), [nemo/core/connectors/save_restore_connector.py:44-110]()

### Key Serialization Methods
| Method | Description | Source |
| :--- | :--- | :--- |
| `save_to()` | Exports the entire model, config, and artifacts into a `.nemo` tarball. | [nemo/core/connectors/save_restore_connector.py:64-108]() |
| `load_config_and_state_dict()` | Restores configuration and model weights from a `.nemo` archive. | [nemo/core/connectors/save_restore_connector.py:109-141]() |
| `register_artifact()` | Links local files (like tokenizers) to the model config for inclusion in the tarball. | [tests/core/test_artifact_paths.py:46-55]() |

**Sources:**
- `ModelPT` implementation: [nemo/core/classes/modelPT.py:60-145]()
- `SaveRestoreConnector` implementation: [nemo/core/connectors/save_restore_connector.py:44-110]()
- Artifact paths test suite: [tests/core/test_artifact_paths.py:13-55]()

---

