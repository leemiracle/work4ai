<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page LLM Engine Builder · fetched 2026-11-22 -->

# LLM Engine Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/builder/llmBuilder.cpp](cpp/builder/llmBuilder.cpp)
- [cpp/builder/llmBuilder.h](cpp/builder/llmBuilder.h)

</details>



## Purpose and Scope

The LLM Engine Builder component is responsible for converting ONNX-exported language models into optimized TensorRT engines (`.engine`) for high-performance inference on NVIDIA edge platforms. This page covers the `LLMBuilder` class, configuration parameters via `LLMBuilderConfig`, dynamic optimization profile setup for prefill and decode phases, and support for specialized architectures such as speculative decoding (EAGLE3, MTP, DFlash, DSpark, Gemma4 MTP), multimodal features, LoRA adaptation, and paged KV-cache configurations.

**Sources:** [cpp/builder/llmBuilder.cpp:1-120](), [cpp/builder/llmBuilder.h:41-162]()

---

## LLMBuilder Class Overview

The `LLMBuilder` class orchestrates the complete engine building pipeline. It ingests an ONNX export directory containing model weights, configuration files, and tokenizer definitions, parses the network, configures TensorRT builder options, constructs multi-phase optimization profiles, and serializes the optimized engine artifact.

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputModel[""ONNX Export Directory""] --> BuilderOrchestration[""Engine Builder Pipeline""]
        BuilderOrchestration --> OutputEngine[""Optimized TensorRT Engine Artifact""]
    end

    subgraph "Code Entity Space"
        Dir[""cpp/builder/llmBuilder.cpp""[LLMBuilder::build()]] --> Parser[""nvonnxparser::IParser""]
        Parser --> Builder[""nvinfer1::IBuilder""]
        Builder --> Config[""nvinfer1::IBuilderConfig""]
        Config --> Serializer[""LLMBuilder::buildAndSerializeEngine()""]
    end

    InputModel -.-> Dir
    BuilderOrchestration -.-> Serializer
    Serializer -.-> OutputEngine
```
*Diagram 1: Bridging the ONNX directory and TensorRT engine generation to code entities.*

**Sources:** [cpp/builder/llmBuilder.cpp:121-261](), [cpp/builder/llmBuilder.h:176-218]()

---

## LLMBuilderConfig Structure

The `LLMBuilderConfig` structure [cpp/builder/llmBuilder.h:76-162]() defines all parameters governing engine optimization profiles, batch sizes, sequence limits, and tree sizes for speculative decoding.

| Configuration Field | Type | Description |
|---------------------|------|-------------|
| `maxBatchSize` | `int64_t` | Maximum number of concurrent sequences processed by the engine |
| `maxInputLen` | `int64_t` | Maximum input sequence length for prefill phase |
| `maxKVCacheCapacity` | `int64_t` | Maximum KV cache sequence capacity per sequence |
| `maxKVPoolPages` | `int64_t` | Exact physical K-page count for the engine's KV pool (0 selects minimum active pages) |
| `specBase` | `bool` | Flag indicating whether the engine is a speculative-decoding base model |
| `specDraft` | `bool` | Flag indicating whether the engine is a speculative-decoding draft model |
| `maxDraftTreeSize` | `int64_t` | Maximum token verification or draft generation tree size |
| `maxVerifyTreeSize` | `int64_t` | Maximum token verification tree size for base models |
| `maxLoraRank` | `int64_t` | Maximum LoRA rank (0 disables LoRA support) |
| `profilingDetailed` | `bool` | Enables detailed profiling verbosity for layer extraction |

Helper methods on `LLMBuilderConfig` include `resolvedRoleQueryLength()` [cpp/builder/llmBuilder.h:94-114](), `checkedPhysicalTokens()` [cpp/builder/llmBuilder.h:121-130](), and ragged profile range generators (`raggedPrefillProfileRange`, `raggedDecodeProfileRange`) [cpp/builder/llmBuilder.h:137-152]() that compute tensor dimensions for entry-padded compatibility backends.

**Sources:** [cpp/builder/llmBuilder.h:76-162]()

---

## Build Process Flow

The execution flow within `LLMBuilder::build()` [cpp/builder/llmBuilder.cpp:121-261]() coordinates multiple setup and compilation stages:

```mermaid
graph TD
    Start[""LLMBuilder::build()""] --> Workarounds[""applyCompileWorkarounds()<br/>cpp/builder/builderUtils.cpp""]
    Workarounds --> LoadPlugin[""loadEdgellmPluginLib()<br/>cpp/common/trtUtils.h""]
    LoadPlugin --> ParseConfig[""LLMBuilder::parseConfig()<br/>cpp/builder/llmBuilder.cpp:328""]
    ParseConfig --> CreateBuilder[""LLMBuilder::createBuilderAndNetwork()<br/>cpp/builder/llmBuilder.cpp:408""]
    CreateBuilder --> ParseOnnx[""LLMBuilder::parseOnnxModel()<br/>cpp/builder/llmBuilder.cpp:428""]
    ParseOnnx --> CreateConfig[""LLMBuilder::createBuilderConfig()<br/>cpp/builder/llmBuilder.cpp:441""]
    CreateConfig --> SetupProfiles[""LLMBuilder::setupLLMOptimizationProfiles()<br/>cpp/builder/llmBuilder.cpp:484""]
    SetupProfiles --> BuildEngine[""LLMBuilder::buildAndSerializeEngine()<br/>cpp/builder/llmBuilder.cpp:253""]
    BuildEngine --> CopyArtifacts[""copyConfig() & copyTokenizerFiles()<br/>cpp/builder/llmBuilder.cpp:278""]
    CopyArtifacts --> End[""Engine Artifacts Ready""]
```

Depending on the `engine_role` property in `config.json`, the output engine is named `eagle_base.engine`, `eagle_draft.engine`, `mtp_base.engine`, or defaults to `llm.engine`.

**Sources:** [cpp/builder/llmBuilder.cpp:121-283]()

---

## Configuration Parsing

`LLMBuilder::parseConfig()` [cpp/builder/llmBuilder.cpp:328-406]() reads model parameters from `config.json`. It identifies architectural traits, KV head counts, hidden dimensions, rotary embedding dimensions, and checks support for speculative decoding variants such as `mtp`, `eagle3`, `dflash`, `dspark`, and `gemma4_mtp`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        JsonConfig[""Model config.json""[Architecture & Hyperparameters]] --> ParseLogic[""Config Parser Logic""]
        ParseLogic --> ExtractedDims[""Engine Tensor Dimensions""[HiddenSize, KVHeads, RotaryDim]]
    end

    subgraph "Code Entity Space"
        File[""cpp/builder/llmBuilder.cpp""[LLMBuilder::parseConfig()]] --> Extract[""json::value() extraction""]
        Extract --> Members[""mHiddenSize, mNumKVHeads, mHeadSize, mRotaryDim, mNbKVCacheInputs""]
    end

    JsonConfig -.-> File
    ParseLogic -.-> Extract
    ExtractedDims -.-> Members
```
*Diagram 2: Mapping configuration parsing to internal member variables.*

**Sources:** [cpp/builder/llmBuilder.cpp:328-406]()

---

## Optimization Profiles

TensorRT optimization profiles define minimum, optimum, and maximum bounds for dynamic inputs. `LLMBuilder::setupLLMOptimizationProfiles()` [cpp/builder/llmBuilder.cpp:484-533]() instantiates two primary profiles: a **Context Profile** for prefill processing and a **Generation Profile** for token-by-token decoding.

```mermaid
graph TB
    Setup[""LLMBuilder::setupLLMOptimizationProfiles()<br/>cpp/builder/llmBuilder.cpp:484""] --> Common[""setupCommonProfiles()<br/>cpp/builder/llmBuilder.cpp:535""]
    Common --> Vanilla[""setupVanillaProfiles()<br/>cpp/builder/llmBuilder.cpp:569""]
    Common --> Spec[""setupSpeculativeProfiles()<br/>cpp/builder/llmBuilder.cpp:592""]
    Vanilla --> VLM[""setupVLMProfiles()<br/>cpp/builder/llmBuilder.cpp:698""]
    Spec --> VLM
    VLM --> Lora[""setupLoraProfiles()<br/>cpp/builder/llmBuilder.cpp:756""]
    Lora --> KVCache[""setupKVCacheProfiles()<br/>cpp/builder/llmBuilder.cpp:838""]
```

### Common Profiles
Configures shared inputs such as context lengths (`kContextLengths`), RoPE cosine/sine tables (`kRopeCosSin`), and KV cache start indices (`kKVCacheStartIndex`) [cpp/builder/llmBuilder.cpp:535-567]().

### Vanilla and Speculative Profiles
- **Vanilla**: Configures `kInputIds` and `kLastTokenIds` for standard autoregressive generation [cpp/builder/llmBuilder.cpp:569-590]().
- **Speculative**: Configures tree verification inputs (`maxVerifyTreeSize`) for base models and draft generation inputs (`maxDraftTreeSize`) for draft models under EAGLE3, MTP, DFlash, and DSpark architectures [cpp/builder/llmBuilder.cpp:592-696]().

### VLM, LoRA, and KV Cache Profiles
- **VLM**: Detects image embeddings (`image_embeds`) and deepstack features (`deepstack_features_*`) for vision-language models [cpp/builder/llmBuilder.cpp:698-754]().
- **LoRA**: Parses `lora_A_*` and `lora_B_*` inputs and bounds ranks up to `maxLoraRank` [cpp/builder/llmBuilder.cpp:756-836]().
- **KV Cache**: Iterates through layer count `mNbKVCacheInputs` to bind `past_key_value_{i}_input` tensors with shape `[batch_size, 2, num_kv_heads, kv_cache_length, head_size]` [cpp/builder/llmBuilder.cpp:838-860]().

**Sources:** [cpp/builder/llmBuilder.cpp:484-860]()

---

