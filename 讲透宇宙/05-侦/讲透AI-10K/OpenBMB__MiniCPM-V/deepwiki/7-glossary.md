<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [assets/llavabench_compare_3.png](assets/llavabench_compare_3.png)
- [assets/llavabench_compare_phi3.png](assets/llavabench_compare_phi3.png)
- [assets/phi3_vision_comparison.jpg](assets/phi3_vision_comparison.jpg)
- [docs/api.md](docs/api.md)
- [docs/compare_with_phi-3_vision.md](docs/compare_with_phi-3_vision.md)
- [docs/minicpm_v4dot5_en.md](docs/minicpm_v4dot5_en.md)
- [docs/minicpm_v4dot5_zh.md](docs/minicpm_v4dot5_zh.md)
- [finetune/dataset.py](finetune/dataset.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/readme.md](finetune/readme.md)
- [finetune/trainer.py](finetune/trainer.py)
- [omnilmm/model/omnilmm.py](omnilmm/model/omnilmm.py)
- [requirements_o2.6.txt](requirements_o2.6.txt)
- [web_demos/minicpm-o_2.6/model_server.py](web_demos/minicpm-o_2.6/model_server.py)

</details>



This glossary defines technical terms, architectural components, and codebase-specific jargon used within the MiniCPM-V and MiniCPM-o repositories. It serves as a reference for engineers to map domain concepts to their specific implementations in the code.

## 1. Core Model Concepts

### MiniCPM-V
The primary multimodal LLM series focused on efficient vision-language understanding. It supports image, video, and text inputs [README.md:29-32](). The architecture typically consists of a Vision Tower (e.g., SigLIP), a Resampler, and an LLM backbone (e.g., Qwen or Llama) [docs/minicpm_v4dot5_en.md:5-15]().

### MiniCPM-o
An omni-modal extension of the MiniCPM family designed for real-time, end-to-end interaction. It supports streaming video and audio inputs with text and speech outputs [README.md:29-34]().

### Full-Duplex Interaction
A capability introduced in MiniCPM-o 4.5 where input streams (video/audio) and output streams (speech/text) do not block each other, allowing the model to "listen" and "speak" simultaneously [README.md:34]().

### LLaVA-UHD
An architectural approach used in MiniCPM-V 4.5 and 4.6 to handle high-resolution images of any aspect ratio by slicing them into smaller patches while maintaining spatial context [docs/minicpm_v4dot5_en.md:15]().

---

## 2. Architectural Components

### Vision Tower (VPM)
The visual encoder responsible for extracting features from raw pixels. In the code, this is often referred to as `vpm` [finetune/finetune.py:215]().

### Resampler / 3D-Resampler
A mechanism that compresses visual features before they are fed into the LLM. MiniCPM-V 4.5 utilizes a **3D-Resampler** to achieve high compression rates (up to 96x) for video tokens [docs/minicpm_v4dot5_en.md:10,29](). In training scripts, the resampler is often targeted for specific parameter updates [finetune/finetune.py:226]().

### LLM Backbone
The core language model. The repository supports multiple types, identified in scripts by the `llm_type` argument:
*   `minicpm`: Used for MiniCPM-V 2.0 [finetune/finetune.py:102]().
*   `llama3`: Used for MiniCPM-Llama3-V 2.5 [finetune/finetune.py:102]().
*   `qwen`: Used for MiniCPM-V 2.6 and MiniCPM-o 2.6 [finetune/finetune.py:102]().

### Intra-ViT Early Compression
A technique used in MiniCPM-V 4.6 to reduce visual encoding computation cost by over 50% by compressing tokens within the Vision Transformer [README.md:32]().

**Diagram: Architectural Data Flow**
```mermaid
graph LR
    subgraph "Visual Processing"
        A["Raw Image/Video"] --> B["Vision Tower (vpm)"]
        B --> C["3D-Resampler"]
    end
    
    subgraph "LLM Integration"
        C --> D["Visual Tokens"]
        E["Text Input"] --> F["Tokenizer"]
        D --> G["LLM Backbone (llm)"]
        F --> G
    end
    
    G --> H["Generated Response"]

    style B stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
**Sources:** [docs/minicpm_v4dot5_en.md:29](), [finetune/finetune.py:214-217](), [README.md:32]()

---

## 3. Training & Data Terms

### SupervisedDataset
The core class for handling fine-tuning data. It processes raw JSON/JSONL samples into tensors compatible with the model [finetune/dataset.py:23-37]().

### Image Slicing (`max_slice_nums`)
A technique where high-resolution images are divided into "slices" to preserve detail. The number of slices is controlled by `max_slice_nums` (default 9) [finetune/finetune.py:55]().

### Conversation Placeholders
Special tokens used in training data to indicate where image features should be inserted:
*   `<image>`: Single image placeholder [finetune/readme.md:13]().
*   `<image_XX>`: Multi-image placeholders (e.g., `<image_00>`, `<image_01>`) [finetune/readme.md:56]().

### CPMTrainer
A specialized subclass of the HuggingFace `Trainer` used to handle multimodal loss computation and LoRA hooks [finetune/trainer.py:12-43]().

**Diagram: Training Logic & Code Entities**
```mermaid
graph TD
    subgraph "Data Preparation"
        JSON["vl_finetune_data.json"] --> SD["SupervisedDataset (dataset.py)"]
        SD --> DC["data_collator (dataset.py)"]
    end

    subgraph "Execution Loop"
        DC --> TR["CPMTrainer (trainer.py)"]
        TR --> CL["compute_loss()"]
        CL --> FM["model.base_model()"]
    end

    subgraph "Optimization"
        DS["DeepSpeed (ds_config_zero2.json)"] -.-> TR
        PEFT["LoRA (LoraConfig)"] -.-> TR
    end
```
**Sources:** [finetune/dataset.py:23-123](), [finetune/trainer.py:12-43](), [finetune/finetune_lora.sh:67]()

---

## 4. Evaluation & Benchmarks

### OpenCompass
A comprehensive evaluation framework used to score MLLM performance across 8 popular benchmarks [docs/minicpm_v4dot5_en.md:8]().

### Video-MME
A benchmark specifically for evaluating video understanding capabilities [docs/minicpm_v4dot5_en.md:10]().

### OCRBench
A benchmark for Optical Character Recognition performance, where MiniCPM-V 4.5 demonstrates state-of-the-art results [docs/minicpm_v4dot5_en.md:15]().

---

## 5. Implementation Symbols

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| `llm_type` | [finetune/finetune.py:53]() | String identifier for the LLM architecture (minicpm, llama3, qwen). |
| `tune_vision` | [finetune/finetune.py:51]() | Boolean flag to enable/disable gradients for the vision tower. |
| `vpm` | [finetune/finetune.py:215]() | Attribute name for the Visual Perception Module (Vision Tower). |
| `image_bound` | [finetune/dataset.py:80]() | Tensor indicating the start and end indices of image tokens in a sequence. |
| `max_length` | [finetune/dataset.py:47]() | Maximum sequence length for tokenization, typically 2048 or 4096. |
| `lora_target_modules` | [finetune/finetune.py:63]() | Regex string defining which LLM layers to apply LoRA adapters to. |

**Sources:** [finetune/finetune.py:51-63](), [finetune/dataset.py:47-80]()