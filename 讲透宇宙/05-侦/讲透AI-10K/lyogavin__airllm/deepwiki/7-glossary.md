<!-- source: DeepWiki mcp.deepwiki.com · repo lyogavin/airllm · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [air_llm/airllm/airllm_base.py](air_llm/airllm/airllm_base.py)
- [air_llm/airllm/auto_model.py](air_llm/airllm/auto_model.py)
- [air_llm/airllm/profiler.py](air_llm/airllm/profiler.py)
- [air_llm/airllm/utils.py](air_llm/airllm/utils.py)
- [anima_100k/README.md](anima_100k/README.md)
- [assets/bloome.png](assets/bloome.png)
- [assets/wechat_group.png](assets/wechat_group.png)
- [assets/wechat_pub_account.jpg](assets/wechat_pub_account.jpg)
- [rlhf/README.md](rlhf/README.md)

</details>



This glossary provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the AirLLM project. It serves as a reference for engineers to understand the underlying implementation of memory-efficient LLM inference.

## Core Concepts

### Layer Sharding
The fundamental technique used by AirLLM to run massive models (like Llama 3.1 405B) on consumer hardware (e.g., 8GB VRAM). Instead of loading the entire model into GPU memory, AirLLM decomposes the model into individual layers and saves them as separate shards on disk. During inference, layers are loaded, executed, and immediately evicted from VRAM to make room for the next layer [README.md:9-10](), [README.md:124-124]().

### Block-wise Quantization (Model Compression)
A technique to speed up inference by reducing the size of the weights stored on disk. Unlike standard quantization that targets activations to speed up compute, AirLLM uses weight-only quantization (4-bit or 8-bit) primarily to reduce the disk-to-VRAM loading bottleneck [README.md:127-149]().
*   **Implementation:** Utilizes `bitsandbytes` for quantization states [air_llm/airllm/airllm_base.py:24-27]().
*   **Key Functions:** `compress_layer_state_dict` and `uncompress_layer_state_dict` [air_llm/airllm/utils.py:85-113](), [air_llm/airllm/utils.py:157-176]().

### Layer Prefetching
An optimization that overlaps the execution of the current layer with the loading of the next layer from disk into a separate memory buffer. This is implemented using a dedicated CUDA stream to hide the latency of I/O operations [README.md:48-49](), [air_llm/airllm/airllm_base.py:150-161]().

---

## Code Entities and Systems

### AutoModel
The primary entry point for users. It dynamically detects the model architecture from the `config.json` of a HuggingFace repository and instantiates the appropriate AirLLM class (e.g., `AirLLMLlama2`, `AirLLMChatGLM`) [README.md:90-94](), [air_llm/airllm/auto_model.py:13-56]().

### AirLLMBaseModel
The abstract base class that implements the `GenerationMixin` from the Transformers library. It handles the core logic of the layered forward pass, memory cleanup, and disk I/O management [air_llm/airllm/airllm_base.py:46-59]().

### ModelPersister
A utility class responsible for the serialization and deserialization of model layers to and from the disk. It manages the `splitted_model` directory structure [air_llm/airllm/utils.py:25-25](), [air_llm/airllm/utils.py:117-117]().

### LayeredProfiler
A tool used to measure and output the time consumed by different stages of the inference process, such as disk loading, GPU transfer, and compute [air_llm/airllm/airllm_base.py:86-87](), [air_llm/airllm/profiler.py:5-31]().

---

## Natural Language to Code Entity Mapping

### Inference Flow Mapping
The following diagram bridges the high-level concept of "Memory Efficient Inference" to the specific classes and functions that execute it.

**Diagram: Inference Execution Data Flow**
```mermaid
graph TD
    User["User Calling model.generate()"] --> AutoModel["AutoModel.from_pretrained()"]
    AutoModel --> Architecture["AirLLMLlama2 / AirLLMQWen / etc."]
    Architecture -- "Inherits" --> Base["AirLLMBaseModel"]
    
    subgraph "Execution Loop (Layer by Layer)"
        Base --> Persister["ModelPersister.load_model()"]
        Persister --> Dequant["utils.uncompress_layer_state_dict()"]
        Dequant --> Forward["Layer Forward Pass"]
        Forward --> Cleaner["utils.clean_memory()"]
    end
    
    Cleaner --> NextLayer["Next Layer Shard"]
```
Sources: [air_llm/airllm/auto_model.py:48-56](), [air_llm/airllm/airllm_base.py:46-59](), [air_llm/airllm/utils.py:75-83](), [air_llm/airllm/utils.py:115-130]().

### Model Initialization and Sharding
This diagram shows how a standard HuggingFace model is transformed into an AirLLM-compatible sharded model.

**Diagram: Model Sharding and Persistence**
```mermaid
graph LR
    HF_Repo["HuggingFace Repo / Local Path"] --> Finder["utils.find_or_create_local_splitted_path()"]
    Finder --> CheckSpace["utils.check_space()"]
    CheckSpace --> Splitter["Sharding Logic"]
    Splitter --> Compress["utils.compress_layer_state_dict()"]
    Compress --> Disk["Disk: splitted_model/*.safetensors"]
```
Sources: [air_llm/airllm/airllm_base.py:108-113](), [air_llm/airllm/utils.py:134-155](), [air_llm/airllm/utils.py:157-176]().

---

## Technical Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **NF4** | 4-bit NormalFloat quantization, a data type optimized for normally distributed weights. | [air_llm/airllm/utils.py:94-94]() |
| **SFT** | Supervised Fine-Tuning. The process of training a base model on a specific dataset of prompts and responses. | [rlhf/README.md:61-62]() |
| **DPO** | Direct Preference Optimization. A stable alternative to PPO for RLHF that removes the need for a separate reward model. | [rlhf/README.md:34-47]() |
| **VRAM** | Video RAM. The memory available on the GPU. AirLLM minimizes this via `clean_memory`. | [air_llm/airllm/utils.py:75-83]() |
| **Safetensors** | A simple, safe, and fast file format for storing tensors. Used for layer shards. | [air_llm/airllm/utils.py:23-23]() |

---

## Domain Concepts: Anima 100K
The Anima project (integrated with AirLLM) focuses on long-context handling.

*   **FlashAttention2:** A CUDA kernel optimization that reduces memory complexity from $O(seq\_len^2)$ to $O(seq\_len)$. This is critical for supporting 100K token context windows [anima_100k/README.md:54-59]().
*   **Paged 8-bit AdamW:** An optimizer state optimization that uses block-wise quantization to reduce memory overhead during training [anima_100k/README.md:62-63]().
*   **Cross Attention:** A mechanism in transformers that RAG often lacks but is essential for full-document understanding [anima_100k/README.md:23-23]().

Sources: [anima_100k/README.md:50-65](), [rlhf/README.md:52-58]().