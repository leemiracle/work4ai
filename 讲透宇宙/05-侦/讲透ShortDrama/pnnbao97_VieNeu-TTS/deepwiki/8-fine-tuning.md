<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 8 Fine-tuning · fetched 2026-11-12 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- finetune/README.md
- finetune/data_scripts/encode_data.py
- finetune/finetune_VieNeu-TTS.ipynb
- finetune/train.py

</details>



The VieNeu-TTS fine-tuning system allows developers to adapt the base models to specific voices using **LoRA (Low-Rank Adaptation)**. This method is efficient as it only trains a small fraction of the model's parameters, making it possible to create high-quality custom voices with as little as 2-4 hours of audio data [finetune/README.md:1-21]().

The system supports a complete pipeline from raw audio preparation to model merging and deployment. Users can perform training locally using the provided Python scripts or via a managed environment like Google Colab using the included Jupyter notebook [finetune/README.md:56-58]().

### Fine-tuning Ecosystem Overview

The following diagram illustrates the relationship between the data preparation scripts, the training engine, and the resulting model artifacts.

**Fine-tuning Component Relationships**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["raw_audio (.wav)"] --> B["filter_data.py"]
        C["metadata.csv"] --> B
        B --> D["metadata_cleaned.csv"]
        D --> E["encode_data.py"]
        E --> F["metadata_encoded.csv"]
    end

    subgraph "Training Engine"
        F --> G["train.py"]
        H["lora_config.py"] --> G
        I["VieNeu-TTS Base Model"] --> G
        G --> J["LoRA Adapter (adapter_model.bin)"]
    end

    subgraph "Deployment"
        J --> K["merge_lora.py"]
        I --> K
        K --> L["Merged Custom Model"]
        L --> M["create_voices_json.py"]
        M --> N["voices.json"]
    end
```
Sources: [finetune/README.md:15-52](), [finetune/train.py:124-146](), [finetune/data_scripts/encode_data.py:10-16]()

---

### LoRA Fine-tuning Workflow
The fine-tuning workflow is a multi-stage process that transforms raw audio into a trained LoRA adapter. It involves:
*   **Dataset Preparation**: Organizing audio files and transcriptions into a specific pipe-separated format (`filename|text`) [finetune/README.md:21-22]().
*   **Quality Filtering**: Using `filter_data.py` to prune audio segments that are too short, too long, or contain invalid characters [finetune/README.md:29-33]().
*   **Neural Encoding**: Converting cleaned audio into discrete speech tokens using `NeuCodec` via the `encode_data.py` script [finetune/data_scripts/encode_data.py:23-26]().
*   **Training**: Executing `train.py` which utilizes the `VieNeuDataset` class to feed tokens into the LLM backbone with LoRA adapters attached [finetune/train.py:57-141]().

For details, see [LoRA Fine-tuning Workflow](#8.1).

Sources: [finetune/README.md:15-52](), [finetune/train.py:57-96](), [finetune/data_scripts/encode_data.py:10-40]()

---

### Custom Model Packaging and Usage
Once training is complete, the resulting adapters must be packaged for use in the inference engines.
*   **Voice Presets**: To make a model "portable," the `create_voices_json.py` script generates a `voices.json` file. This file contains the pre-encoded speech tokens for a reference voice, allowing the model to generate audio without requiring the user to provide a reference file at runtime [finetune/README.md:75-120]().
*   **Merging**: Adapters can be merged back into the base model using `merge_lora.py` to create a standalone model compatible with all inference backends, including GGUF and LMDeploy [finetune/README.md:135-142]().
*   **Deployment**: Custom models can be loaded directly in the Gradio UI via the "LoRA Adapter" tab or by specifying a custom `backbone_repo` in the `Vieneu` factory [finetune/README.md:61-71]().

**Packaging and Inference Flow**
```mermaid
graph LR
    subgraph "Artifacts"
        AD["LoRA Adapter"]
        VJSON["voices.json"]
    end

    subgraph "Code Entities"
        ML["merge_lora.py"]
        CVJ["create_voices_json.py"]
        VSDK["Vieneu() Factory"]
    end

    AD --> ML
    AD --> CVJ
    CVJ --> VJSON
    ML --> VSDK
    VJSON --> VSDK
    VSDK --> OUT["Custom Voice Audio"]
```
Sources: [finetune/README.md:75-169](), [finetune/train.py:143-147]()

For details, see [Custom Model Packaging and Usage](#8.2).

Sources: [finetune/README.md:75-175](), [finetune/train.py:143-147]()

---

