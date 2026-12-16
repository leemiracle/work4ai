<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page AutoModel and Model Registry · fetched 2026-11-22 -->

# AutoModel and Model Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the experimental Python-based `llm_loader` checkpoint processing and ONNX export frontend. It covers the `AutoModel` dispatch mechanism, the `register_model` registry system, supported model families, checkpoint configuration parsing, serialization utilities, and integration with the ONNX export pipeline.

## AutoModel Dispatch Mechanism

The `AutoModel` class acts as the primary programmatic entry point for loading model instances from checkpoint directories without requiring manual selection of specific architecture subclasses. This is accomplished via the `from_pretrained` method, which inspects the model's configuration file and dispatches loading tasks to the registered implementation class.

### Data Flow for Model Loading

The following diagram illustrates how `AutoModel.from_pretrained` resolves a model directory path into a concrete model instance and routes it to the ONNX export subsystem.

**Model Loading and Export Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Qwen/Qwen3-0.6B'"]
    end

    subgraph "Code Entity Space (llm_loader)"
        AM["AutoModel.from_pretrained()"]
        ConfigParser["Config Parser"]
        Registry["Model Registry"]
        ModelClass["Registered Model Class (e.g., Qwen3Model)"]
        Exporter["ONNX Exporter"]
    end

    UserRequest --> AM
    AM --> ConfigParser
    ConfigParser -- "architecture: Qwen3ForCausalLM" --> Registry
    Registry -- "Returns" --> ModelClass
    ModelClass -- "Instantiates" --> Instance["Model Instance"]
    Instance --> Exporter
    Exporter -- "Generates" --> ONNX["ONNX Graph"]
```
Sources: [experimental/llm_loader/README.md:1-20](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:20-24]()

---

## Model Registry and `register_model` API

The `llm_loader` package maintains a global model registry mapping HuggingFace `architectures` strings (defined in `config.json`) to internal implementation classes. Developers extend model support by decorating new model family implementations with `@register_model`.

### Supported Model Families

The registry supports diverse architectures across text, multimodal vision/audio, robotics, and speculative drafting:

| Model Family | Registered Architecture Keys | Primary Use Case |
| :--- | :--- | :--- |
| **Qwen3** | `Qwen3ForCausalLM` | Text Generation, ASR, TTS |
| **Gemma4** | `Gemma4ForCausalLM` | Multimodal (Unified Audio/Vision) |
| **NemotronH** | `NemotronHForCausalLM` | High-performance Chat |
| **InternVL3** | `InternVL3ForCausalLM` | Multimodal Vision-Language |
| **Alpamayo** | `Alpamayo1ActionModel` | Robotics/Trajectory Prediction |
| **Cosmos3** | `Cosmos3EdgeForCausalLM` | Multimodal Reasoning/Policy |
| **DiffusionGemma**| `DiffusionGemmaBackbone` | Non-autoregressive Decoding |
| **DSpark** | `DSparkDraftModel` | Speculative Decoding Drafting |

### Implementation Detail: `register_model`
When a model class is decorated with `@register_model`, it registers the class in a lookup dictionary keyed by model architecture strings. During `AutoModel.from_pretrained` execution, the loader reads `config.json`, extracts the `architectures` property, and instantiates the matching registered class.

Sources: [experimental/llm_loader/README.md:10-30]()

---

## Checkpoint Config Parsing

Prior to model instantiation, `llm_loader` parses model configuration files to map HuggingFace configuration parameters into internal formats necessary for ONNX graph generation and TensorRT engine compilation.

### Key Configuration Parameters
* **Hidden Size & Intermediate Size:** Defines transformer layer dimensions and feed-forward network widths.
* **Number of Heads:** Attention and Key-Value head counts, supporting Multi-Query Attention (MQA) and Grouped-Query Attention (GQA).
* **Activation Functions:** Maps activation strings (e.g., `silu`, `gelu`) to internal operator mappings.
* **Quantization Metadata:** Parses calibration data and scaling factors for FP8, NVFP4, or INT4 quantization formats.

**Config Parsing Logic**
```mermaid
graph LR
    subgraph "Input Files"
        JSON["config.json"]
        Quant["quant_config.json"]
    end

    subgraph "Code Entities"
        Parser["Config Parser"]
        ModelConfig["ModelConfig Object"]
    end

    JSON --> Parser
    Quant --> Parser
    Parser --> ModelConfig
    ModelConfig -- "Passed to" --> ModelClass["Model Class __init__"]
```
Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23](), [experimental/llm_loader/README.md:5-15]()

---

## Weights and Serialization Utilities

Weight loading and serialization across `llm_loader` and the C++ runtime utilize memory-mapped file access and `safetensors` deserialization utilities.

### Memory-Mapped I/O
The `trt_edgellm::file_io::MmapReader` class provides zero-copy file reading by mapping weight archives directly into virtual memory [cpp/common/mmapReader.h:35-36](). It supports both `kReadOnly` and `kCopyOnWrite` access modes [cpp/common/mmapReader.h:38-44]().

### Safetensors Integration
The runtime provides utilities for parsing and loading weights stored in `safetensors` format:
* **Metadata Parsing:** `parseMetadata` extracts JSON headers and byte offsets from memory-mapped buffers [cpp/common/safetensorsUtils.h:56-56]().
* **Type Mapping:** `dataTypeFromString` maps safetensors data type strings (e.g., `"F8_E4M3"`) to `nvinfer1::DataType` values [cpp/common/safetensorsUtils.cpp:80-102]().
* **Serialization:** `saveSafetensors` generates header metadata and raw payloads [cpp/common/safetensorsUtils.cpp:170-185]().

**Safetensors Loading Logic**
```mermaid
graph TD
    subgraph "File System"
        SF_File["model.safetensors"]
    end

    subgraph "Code Entity Space (trt_edgellm::rt::safetensors)"
        Mmap["MmapReader"]
        Parse["parseMetadata()"]
        DT["dataTypeFromString()"]
        Load["loadSafetensors()"]
    end

    SF_File --> Mmap
    Mmap -- "Data Pointer" --> Parse
    Parse -- "JSON Header" --> DT
    DT -- "TRT Types" --> Load
    Load -- "Returns" --> TensorVec["std::vector<Tensor>"]
```
Sources: [cpp/common/mmapReader.h:35-55](), [cpp/common/safetensorsUtils.h:35-69](), [cpp/common/safetensorsUtils.cpp:80-102]()

---

## Integration with Export Pipeline

The `AutoModel` interface powers the `tensorrt-edgellm-export-llm` command-line utility, executing the following sequence:

1. **Initialization:** `AutoModel.from_pretrained(model_dir)` loads configuration parameters and model weights.
2. **Weight Mapping:** The registered model class maps HuggingFace parameter names to internal target names in the ONNX graph.
3. **Graph Construction:** The model constructs its computational graph using the internal builder API.
4. **Serialization:** The resulting computational graph is exported to ONNX format for subsequent processing by `LLMBuilder` or `VisualBuilder`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

---

