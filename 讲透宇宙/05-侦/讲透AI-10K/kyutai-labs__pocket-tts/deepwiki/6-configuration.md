<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 6 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/utils/config.py](pocket_tts/utils/config.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



This page provides an overview of Pocket TTS's configuration system, detailing how default parameters, model variants, and YAML configuration files are handled. Configuration governs sampling behavior, model architecture choices, text chunking limits, and audio processing parameters across the Python API, CLI, and web interfaces.

For deep-dive documentation of individual generation parameters, see [Generation Parameters](#6.1). For details on specific model variants, language configuration YAML files, and weights loading, see [Model Variants](#6.2).

## Overview

Pocket TTS configuration is split into two primary mechanisms:
1. **Module-level defaults** defined in `pocket_tts/default_parameters.py`, which establish standard fallbacks for sampling, text chunking, and language settings [pocket_tts/default_parameters.py:1-60]().
2. **Pydantic-based YAML configuration models** in `pocket_tts/utils/config.py`, which define strict schemas for the `FlowLMConfig`, `MimiConfig`, and root `Config` structures [pocket_tts/utils/config.py:1-160]().

The configuration system ensures that whether options are passed via command-line flags, Python API method arguments, or loaded from a YAML configuration file, they resolve cleanly into the underlying model components.

```mermaid
graph TB
    subgraph "Default Parameters [pocket_tts/default_parameters.py]"
        DefTemp["DEFAULT_TEMPERATURE = 0.3<br/>pocket_tts/default_parameters.py:4"]
        DefSteps["DEFAULT_SAMPLER_DECODE_STEPS = 1<br/>pocket_tts/default_parameters.py:5"]
        DefEOS["DEFAULT_EOS_THRESHOLD = -4.0<br/>pocket_tts/default_parameters.py:7"]
        MaxTok["MAX_TOKEN_PER_CHUNK = 50<br/>pocket_tts/default_parameters.py:10"]
    end

    subgraph "YAML Parsing [pocket_tts/utils/config.py]"
        LoadCfg["load_config(yaml_path)<br/>pocket_tts/utils/config.py:162"]
        ConfigModel["Config (StrictModel)<br/>pocket_tts/utils/config.py:134"]
        FlowLM["FlowLMConfig<br/>pocket_tts/utils/config.py:54"]
        Mimi["MimiConfig<br/>pocket_tts/utils/config.py:107"]
    end

    DefTemp -.-> ConfigModel
    DefSteps -.-> ConfigModel
    DefEOS -.-> ConfigModel
    LoadCfg --> ConfigModel
    ConfigModel --> FlowLM
    ConfigModel --> Mimi
```

**Sources**: [pocket_tts/default_parameters.py:1-12](), [pocket_tts/utils/config.py:1-176]()

## Configuration Categories

### Generation Parameters

Generation parameters dictate how the latent sequences are sampled, when generation halts, and how chunks are processed. These are initialized from constants such as `DEFAULT_TEMPERATURE`, `DEFAULT_SAMPLER_DECODE_STEPS`, and `DEFAULT_EOS_THRESHOLD` [pocket_tts/default_parameters.py:3-8](). Text segmentation relies on constraints like `MAX_TOKEN_PER_CHUNK` and `MAX_TOKEN_PER_CHUNK_TEACHER_FORCED` [pocket_tts/default_parameters.py:10-12]().

For a complete breakdown of temperature scaling, sampler steps, noise clamping, and EOS thresholds, see [Generation Parameters](#6.1).

**Sources**: [pocket_tts/default_parameters.py:1-12]()

### Model Variants and YAML Files

Model structures and hyper-parameters are defined in YAML configuration files parsed by `load_config()` [pocket_tts/utils/config.py:162-176](). The root `Config` schema encapsulates both `FlowLMConfig` and `MimiConfig`, along with preprocessing flags like `capitalize_first_letter` and `replace_characters` [pocket_tts/utils/config.py:134-160]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        YamlLoad["load_config()<br/>pocket_tts/utils/config.py:162"]
        StrictParser["Config (StrictModel)<br/>pocket_tts/utils/config.py:134"]
        FlowCfg["FlowLMConfig<br/>pocket_tts/utils/config.py:54"]
        MimiCfg["MimiConfig<br/>pocket_tts/utils/config.py:107"]
    end

    subgraph "Natural Language Space"
        YAMLFile["YAML Files<br/>(english.yaml, french.yaml, etc.)"]
        Weights["Weights Path<br/>safetensors / hf:// URIs"]
    end

    YAMLFile --> YamlLoad
    Weights --> FlowCfg
    Weights --> MimiCfg
    YamlLoad --> StrictParser
    StrictParser --> FlowCfg
    StrictParser --> MimiCfg
```

For detailed explanations of language-specific YAML files, dated variants, 24-layer models (`24l`), and weights loading mechanics, see [Model Variants](#6.2).

**Sources**: [pocket_tts/utils/config.py:54-176]()

---

