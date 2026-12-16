<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 10 GUI Agent Fine-tuning · fetched 2026-11-19 -->

# GUI Agent Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documents/chapter7/README.md](documents/chapter7/README.md)
- [documents/chapter9/GUIagent.ipynb](documents/chapter9/GUIagent.ipynb)
- [documents/chapter9/README.md](documents/chapter9/README.md)

</details>



This section documents the process of fine-tuning the **Qwen2-VL-7B** vision-language model to function as a GUI automation agent. By leveraging the **OS-Kairos** dataset and the **LLaMA-Factory** framework, the model is trained to interpret screenshots and task instructions to generate executable actions and confidence scores.

### System Architecture Overview

The fine-tuning pipeline transforms raw GUI interaction data into a standardized format for Supervised Fine-Tuning (SFT). The resulting model can perceive visual states and map them to a specific action grammar.

**GUI Agent Training Workflow**

```mermaid
graph TD
    subgraph "Data Space"
        A["OS-Kairos Dataset"] --> B["get_sharpgpt.py"]
        B --> C["ShareGPT JSON"]
    end

    subgraph "Code Entity Space"
        C --> D["dataset_info.json"]
        D --> E["llamafactory-cli"]
        F["qwen2vl_full_sft.yaml"] --> E
        G["ds_z3_config.json"] --> E
    end

    subgraph "Model Space"
        E --> H["Qwen2-VL-7B (Fine-tuned)"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-width:4px
```

**Sources:**
- [documents/chapter9/README.md:48-51]()
- [documents/chapter9/README.md:148-166]()
- [documents/chapter9/README.md:209-212]()

---

## 10.1 Data Preparation and Action Grounding

The foundation of the GUI agent is the **Executable Language Grounding** mode. This mode defines a strict grammar for actions that the model must follow to interact with operating systems.

The preprocessing script `get_sharpgpt.py` [documents/chapter9/README.md:51-146]() extracts tasks, image paths, and action histories from the OS-Kairos dataset. It wraps these into a complex prompt that defines:
- **Basic Actions**: Standardized operations like `CLICK <point>[[x, y]]</point>`, `TYPE [text]`, and `SCROLL [direction]` [documents/chapter9/README.md:69-82]().
- **Custom Actions**: Environment-specific buttons such as `PRESS_BACK`, `PRESS_HOME`, and `ENTER` [documents/chapter9/README.md:87-100]().
- **Confidence Scoring**: A scale from 1 to 5 indicating the likelihood of the action achieving the goal [documents/chapter9/README.md:109-115]().

For details on the transformation logic and action schema, see [Data Preparation and Action Grounding](#10.1).

**Sources:**
- [documents/chapter9/README.md:64-124]()
- [documents/chapter9/README.md:147-147]()

---

## 10.2 Training and Inference with LLaMA-Factory

The training phase utilizes **LLaMA-Factory** to perform full Supervised Fine-Tuning (SFT) on the Qwen2-VL-7B model. This requires significant computational resources, typically involving multiple A100 GPUs and DeepSpeed ZeRO-3 optimization.

### Training Configuration
The training behavior is governed by `qwen2vl_full_sft.yaml`, which specifies:
- **Optimization**: Learning rate of `1.0e-5` with a `cosine` scheduler and `bf16` precision [documents/chapter9/README.md:195-199]().
- **Scaling**: Integration with DeepSpeed via `ds_z3_config.json` to handle the model's 7B parameters during full SFT [documents/chapter9/README.md:173-174]().
- **Data Integration**: Registration of the "Karios" dataset in `dataset_info.json` using the `sharegpt` formatting [documents/chapter9/README.md:152-165]().

**Training Entity Mapping**

```mermaid
graph LR
    subgraph "Configuration Files"
        YAML["qwen2vl_full_sft.yaml"]
        DS["ds_z3_config.json"]
        INFO["dataset_info.json"]
    end

    subgraph "Execution"
        CLI["llamafactory-cli train"]
    end

    YAML --> CLI
    DS --> CLI
    INFO --> CLI
    CLI --> LOG["logging_steps: 10"]
    CLI --> SAVE["save_steps: 60000"]
```

For details on the hardware requirements, DeepSpeed configuration, and inference commands, see [Training and Inference with LLaMA-Factory](#10.2).

**Sources:**
- [documents/chapter9/README.md:167-207]()
- [documents/chapter9/README.md:209-213]()

---

