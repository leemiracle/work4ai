<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 11 Model Families · fetched 2026-11-28 -->

# Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)
- [torchtune/models/gemma/_model_builders.py](torchtune/models/gemma/_model_builders.py)
- [torchtune/models/llama2/__init__.py](torchtune/models/llama2/__init__.py)
- [torchtune/models/llama2/_model_builders.py](torchtune/models/llama2/_model_builders.py)
- [torchtune/models/llama3/_model_builders.py](torchtune/models/llama3/_model_builders.py)
- [torchtune/models/mistral/__init__.py](torchtune/models/mistral/__init__.py)
- [torchtune/models/mistral/_model_builders.py](torchtune/models/mistral/_model_builders.py)
- [torchtune/models/phi3/__init__.py](torchtune/models/phi3/__init__.py)
- [torchtune/models/phi3/_model_builders.py](torchtune/models/phi3/_model_builders.py)
- [torchtune/models/qwen2/_component_builders.py](torchtune/models/qwen2/_component_builders.py)
- [torchtune/models/qwen2/_model_builders.py](torchtune/models/qwen2/_model_builders.py)

</details>



torchtune supports a wide variety of state-of-the-art Large Language Models (LLMs) and Vision-Language Models (VLMs) [README.md:91-92](). Each model family is implemented using a modular approach where **model builders** instantiate specific architectures by composing **component builders** [torchtune/models/llama2/_model_builders.py:19-22]().

The library provides native support for popular families including Llama (Meta), Gemma (Google), Mistral, Phi (Microsoft), and Qwen (Alibaba) [README.md:31]().

### Architectural Organization

Models in torchtune are generally organized into two categories: text-only transformer decoders and multimodal models that incorporate additional encoders (e.g., vision) or specialized mechanisms like Mixture of Experts (MoE).

The following diagram illustrates the relationship between high-level model families and the underlying code entities used to construct them.

**Diagram: Model Family Construction Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CB["Component Builders<br/>(e.g., llama2, lora_llama2)"]
        MB["Model Builders<br/>(e.g., llama2_7b, lora_llama2_7b)"]
        TD["TransformerDecoder"]
        TOK["Tokenizer<br/>(e.g., Llama2Tokenizer)"]
    end

    subgraph "Natural Language Space"
        FAM["Model Families<br/>(Llama2, Mistral, etc.)"]
        VAR["Variants<br/>(7B, 13B, 70B)"]
    end

    FAM --> MB
    VAR --> MB
    MB --> CB
    CB --> TD
    MB --> TOK
```
Sources: [torchtune/models/llama2/_model_builders.py:19-42](), [torchtune/models/mistral/_model_builders.py:24-48]().

### Supported Families Overview

torchtune categorizes its models to ensure that users can easily find the right recipe for their specific hardware and use case.

| Family | Variants Supported | Primary Architecture |
| :--- | :--- | :--- |
| **Llama** | 2, 3, 3.1, 3.2, 3.3, 4 | `TransformerDecoder` / `EarlyFusionModel` |
| **Mistral** | 7B, Reward | `TransformerDecoder` |
| **Gemma** | 2B, 7B, Gemma2 (2B, 9B, 27B) | `TransformerDecoder` |
| **Phi** | Phi3 Mini, Phi4 | `TransformerDecoder` |
| **Qwen** | 2, 2.5, 3 (0.5B to 72B) | `TransformerDecoder` |

Sources: [README.md:93-107](), [torchtune/_recipe_registry.py:150-163](), [docs/source/api_ref_models.rst:9-101]().

### Text-Only LLMs
These models follow the standard causal transformer decoder architecture. torchtune provides specialized builders for full-parameter finetuning, LoRA, and QLoRA variants [torchtune/models/llama2/_model_builders.py:65-120](). Each family includes a dedicated tokenizer implementation to handle specific special tokens and chat templates [torchtune/models/llama3/_model_builders.py:68-109]().

For detailed specifications of each text family, including builder functions and configuration variants, see **[Text LLM Families](#11.1)**.

### Multimodal and Specialized Models
Beyond standard text LLMs, torchtune supports complex architectures:
*   **Multimodal (VLM):** Models like Llama 3.2 Vision use an `EarlyFusionModel` to combine vision encoders with the transformer backbone [docs/source/api_ref_models.rst:101-128]().
*   **Mixture of Experts (MoE):** Llama 4 (Scout and Maverick) variants utilize MoE layers to scale parameter counts efficiently [README.md:95](), [docs/source/api_ref_models.rst:32-33]().
*   **Reward Models:** Specialized classifiers for RLHF tasks, such as `llama2_reward_7b` [torchtune/models/llama2/_model_builders.py:241-260]().

For details on vision encoders, MoE routers, and cross-attention components, see **[Multimodal and Specialized Models](#11.2)**.

### Entity Mapping
The following diagram maps the logical concept of a "Model Family" to the specific file structure and class types found in the repository.

**Diagram: Repository Structure for Model Families**
```mermaid
graph LR
    ROOT["torchtune/models/"] --> FAM_DIR["{family_name}/"]
    FAM_DIR --> INIT["__init__.py<br/>(Exposes builders)"]
    FAM_DIR --> COMP["_component_builders.py<br/>(Low-level modules)"]
    FAM_DIR --> MOD["_model_builders.py<br/>(High-level configs)"]
    FAM_DIR --> TOK_FILE["_tokenizer.py<br/>(Family Tokenizer)"]

    MOD --> MB_FUNC["llama3_8b()"]
    MB_FUNC --> TD_CLASS["TransformerDecoder"]
    TOK_FILE --> TOK_CLASS["Llama3Tokenizer"]
```
Sources: [torchtune/models/llama2/__init__.py:1-54](), [torchtune/models/llama3/_model_builders.py:1-23](), [torchtune/models/qwen2/_model_builders.py:1-20]().

---

