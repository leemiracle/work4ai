<!-- source: DeepWiki mcp.deepwiki.com · repo Speech-Arena/speech_df_arena · page 4 Model Zoo · fetched 2026-12-09 -->

# Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Models/model_factory.py](Models/model_factory.py)
- [README.md](README.md)

</details>



The **Model Zoo** in Speech DF Arena comprises 11 state-of-the-art speech deepfake detection models. These models are categorized into two architectural families: those that process **raw-waveforms** using custom front-ends and those that leverage **Self-Supervised Learning (SSL)** backbones. The system uses a unified interface powered by PyTorch Lightning and a factory pattern to ensure consistent evaluation across different architectures.

### Model Architecture Families

The models are broadly divided based on how they extract features from audio input:

| Family | Key Characteristics | Models |
| :--- | :--- | :--- |
| **Raw-Waveform** | Uses sinc-convolutions or graph attention directly on audio. | `aasist`, `rawnet_2`, `rawgat_st` |
| **SSL-Based** | Uses pre-trained backbones (XLSR, WavLM, HuBERT) for feature extraction. | `xlsr_sls`, `wav2vec2_aasist`, `tcm_add`, `nes2net_x`, `wav2vec2_ecapa`, `wavlm_ecapa`, `hubert_ecapa` |

For a deep dive into specific implementations, see:
*   [Raw-Waveform Models](#4.1)
*   [SSL-Based Models](#4.2)

### ModelFactory Pattern

The system employs a `ModelFactory` to dynamically instantiate models at runtime. This allows the evaluation orchestrator to load any supported model using a string identifier provided via the CLI `--model_name` argument [evaluate.py:23-26]().

#### The load_model() Contract
Every model implementation in the `Models/` directory must expose a `load_model` function. This function serves as the entry point for the `ModelFactory` and is responsible for:
1.  Initializing the model architecture with specific hyperparameters.
2.  Loading weights from the provided checkpoint path.
3.  Configuring the output score file path.

```mermaid
graph TD
    subgraph "Model Loading Orchestration"
    A["evaluation_helper.py"] -- "calls" --> B["ModelFactory.get_model()"]
    B -- "importlib.import_module()" --> C["Models/{model_name}.py"]
    C -- "executes" --> D["load_model(checkpoint_path, score_file)"]
    D -- "returns" --> E["LightningModule Instance"]
    E -- "model.eval()" --> B
    B -- "returns" --> A
    end
```

**Sources:**
*   `ModelFactory` definition: [Models/model_factory.py:3-13]()
*   Dynamic import logic: [Models/model_factory.py:7-9]()
*   Supported model identifiers: [README.md:100-100]()

### Integration with PyTorch Lightning

All models in the zoo are implemented as `pytorch_lightning.LightningModule` subclasses. This standardization allows the `evaluation_helper.py` to use a single `Trainer.test()` call to run inference regardless of the underlying model complexity.

*   **`test_step`**: Each model implements this method to process a batch of audio, generate a prediction score, and log the results to a CSV file.
*   **Checkpoint Discovery**: The toolkit expects checkpoints to be named according to the model file name (e.g., `xlsr_sls.pt` for the `xlsr_sls` model) and stored in the directory defined by `DF_ARENA_CHECKPOINTS_DIR` [README.md:72-73]().

### Code Entity Mapping

The following diagram maps the logical components of the Model Zoo to their specific implementations in the codebase.

```mermaid
classDiagram
    class ModelFactory {
        +get_model(model_name, model_path, out_score_file_name)
    }
    class SSLModel {
        <<Abstract>>
        +test_step(batch, batch_idx)
    }
    class RawWaveformModel {
        <<Abstract>>
        +MODEL_CONFIG_ARGS
    }

    ModelFactory ..> SSLModel : creates
    ModelFactory ..> RawWaveformModel : creates

    SSLModel <|-- xlsr_sls
    SSLModel <|-- tcm_add
    SSLModel <|-- nes2net_x
    
    RawWaveformModel <|-- aasist
    RawWaveformModel <|-- rawnet_2
    RawWaveformModel <|-- rawgat_st

    style SSLModel stroke-dasharray: 5 5
    style RawWaveformModel stroke-dasharray: 5 5
```

**Sources:**
*   Model initialization contract: [Models/model_factory.py:9-11]()
*   Environment variable requirements: [README.md:67-73]()
*   Model list and dependencies: [README.md:48-61]()

---

### Child Pages
*   **[Raw-Waveform Models](#4.1)**: Details on `AASIST`, `RawNet2`, and `RawGAT-ST`.
*   **[SSL-Based Models](#4.2)**: Details on models utilizing `Wav2Vec2`, `XLSR`, `WavLM`, and `HuBERT` backbones.

---

