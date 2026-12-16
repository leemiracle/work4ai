<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 7 Configuration · fetched 2026-11-12 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [.gitignore](.gitignore)
- [.gitpod.yml](.gitpod.yml)
- [config/tsla_gemini_config.toml](config/tsla_gemini_config.toml)
- [config/tsla_gpt_config.toml](config/tsla_gpt_config.toml)
- [config/tsla_tgi_config.toml](config/tsla_tgi_config.toml)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)

</details>



This document details the configuration system used in the FinMem-LLM-StockTrading platform. The configuration system allows users to define and customize the behavior of the trading agent, including LLM model settings, agent personality, and memory management parameters. For information about how these configurations are used in the memory system, see [Memory System](#2).

## Overview

The FinMem configuration system uses TOML files located in the `config/` directory. Each configuration file is tailored for a specific LLM backend (TGI, Gemini, or GPT) while maintaining a consistent structure across implementations. These configuration files control all aspects of the trading agent's behavior, from model endpoints to memory decay parameters.

```mermaid
graph TD
    subgraph "Configuration Files"
        A["tsla_tgi_config.toml"]
        B["tsla_gemini_config.toml"]
        C["tsla_gpt_config.toml"]
    end

    subgraph "Configuration Categories"
        D["Chat Model Settings"]
        E["Agent Parameters"]
        F["Memory Management"]
    end

    subgraph "Memory Configuration"
        G["Short-term Memory"]
        H["Mid-term Memory"]
        I["Long-term Memory"]
        J["Reflection Memory"]
    end

    A --> D & E & F
    B --> D & E & F
    C --> D & E & F
    
    F --> G & H & I & J
```

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

## Configuration File Structure

Each configuration file is organized into sections that control different aspects of the trading agent:

1. **Chat Model Settings** (`[chat]`): Defines which LLM to use and how to connect to it
2. **General Agent Settings** (`[general]`): Controls agent behavior and personality
3. **Embedding Settings** (`[agent.{name}.embedding.detail]`): Configuration for text embeddings
4. **Memory Layer Settings** (`[short]`, `[mid]`, `[long]`, `[reflection]`): Parameters for each memory layer

### Sample Configuration File Structure

```toml
[chat]
# LLM model settings

[general]
# Agent personality and behavior settings

[agent.agent_1.embedding.detail]
# Embedding model settings

[short]
# Short-term memory parameters

[mid]
# Mid-term memory parameters

[long]
# Long-term memory parameters

[reflection]
# Reflection memory parameters
```

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

## LLM Model Configuration

The `[chat]` section defines which LLM backend to use and how to connect to it. Different models have slightly different configurations:

### Model Configuration Options

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `model` | LLM model identifier | `"gpt-3.5-turbo-0125"`, `"gemini-pro"`, `"tgi"` |
| `end_point` | API endpoint URL | `"https://api.openai.com/v1/chat/completions"` |
| `system_message` | Default system prompt | `"You are a helpful assistant."` |

### Model-Specific Parameters

TGI models require additional parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `tokenization_model_name` | Model for tokenization | `"meta-llama/Llama-2-7b-chat-hf"` |
| `max_token_short` | Token limit for short-term memory | `300` |
| `max_token_mid` | Token limit for mid-term memory | `80` |
| `max_token_long` | Token limit for long-term memory | `80` |
| `max_token_reflection` | Token limit for reflection memory | `50` |

```mermaid
classDiagram
    class ChatConfig {
        model: string
        end_point: string
        system_message: string
    }
    
    class TGIModelConfig {
        tokenization_model_name: string
        max_token_short: int
        max_token_mid: int
        max_token_long: int
        max_token_reflection: int
    }
    
    class GeminiModelConfig {
    }
    
    class GPTModelConfig {
    }
    
    ChatConfig <|-- TGIModelConfig
    ChatConfig <|-- GeminiModelConfig
    ChatConfig <|-- GPTModelConfig
```

Sources: [config/tsla_tgi_config.toml:1-9](), [config/tsla_gemini_config.toml:1-4](), [config/tsla_gpt_config.toml:1-4]()

## Agent Parameters

The `[general]` section defines the agent's personality, behavior, and trading focus:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `top_k` | Number of memories to retrieve | `3` |
| `agent_name` | Identifier for the agent | `"agent_1"` |
| `look_back_window_size` | Days to look back for context | `7` |
| `trading_symbol` | Stock ticker being traded | `"TSLA"` |
| `character_string` | Agent personality definition | *Multi-line prompt defining expertise* |

### Character Definition

The `character_string` parameter is particularly important as it defines the agent's personality, expertise, and background knowledge. It is passed to the LLM to establish the agent's role and trading expertise:

```toml
character_string = '''
You accumuate a lot of informaion of the following sectors so you are especially good at trading them:
(1)Electric Vehicles (Automotive Sector).
(2) Energy Generation and Storage.
(3) Autonomous Driving and AI Technology.
(4) Battery Production and Development.
(5) Software and Services.
(6) Information Technology.

You are an expert of TSLA.
From year 2021 to 2022 September, Tesla's continued growth and solid financial performance over the defined period, despite certain quarters where revenue missed Wall Street expectations.
'''
```

### Embedding Configuration

The `[agent.agent_1.embedding.detail]` section defines how text is converted to vector embeddings:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `embedding_model` | Model for generating embeddings | `"text-embedding-ada-002"` |
| `chunk_size` | Size of text chunks for embedding | `5000` |
| `verbose` | Enable verbose logging | `false` |

Sources: [config/tsla_tgi_config.toml:12-28](), [config/tsla_gemini_config.toml:7-23](), [config/tsla_gpt_config.toml:7-23](), [config/tsla_tgi_config.toml:31-34](), [config/tsla_gemini_config.toml:26-29](), [config/tsla_gpt_config.toml:26-29]()

## Memory System Configuration

The memory system is configured through four sections, each controlling a different memory layer:

1. `[short]`: Short-term memory (recent market data)
2. `[mid]`: Mid-term memory (medium-range patterns)
3. `[long]`: Long-term memory (persistent market knowledge)
4. `[reflection]`: Reflection memory (agent insights)

Each layer has configuration parameters that control memory scoring, decay, and management:

```mermaid
graph TD
    subgraph "Memory Parameters Flow"
        A["Memory Entry"]
        B["Scoring System"]
        C["Memory Management"]
        
        subgraph "Scoring Parameters"
            D["importance_score_initialization"]
            E["decay_params.recency_factor"]
            F["decay_params.importance_factor"]
        end
        
        subgraph "Management Parameters"
            G["clean_up_threshold_dict.recency_threshold"]
            H["clean_up_threshold_dict.importance_threshold"]
            I["jump_threshold_upper"]
            J["jump_threshold_lower"]
        end
        
        A --> B
        B --> C
        D & E & F --> B
        G & H & I & J --> C
    end
```

### Common Memory Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `importance_score_initialization` | How initial importance is calculated | `"sample"` |
| `decay_params.recency_factor` | Time scale for recency decay | `3.0` (short), `90.0` (mid), `365.0` (long/reflection) |
| `decay_params.importance_factor` | Decay rate for importance score | `0.92` (short), `0.967` (mid), `0.988` (long/reflection) |
| `clean_up_threshold_dict.recency_threshold` | Threshold for cleaning up old memories | `0.05` |
| `clean_up_threshold_dict.importance_threshold` | Threshold for cleaning up unimportant memories | `5` |

### Layer-Specific Parameters

| Layer | Specific Parameters | Example Values |
|-------|---------------------|---------------|
| Short | `jump_threshold_upper` | `60` |
| Mid | `jump_threshold_lower`, `jump_threshold_upper` | `60`, `80` |
| Long | `jump_threshold_lower` | `80` |
| Reflection | *No specific parameters* | - |

The jump thresholds control when memories move between layers. For example, when a short-term memory's importance exceeds `jump_threshold_upper`, it will be moved to mid-term memory.

Sources: [config/tsla_tgi_config.toml:37-59](), [config/tsla_gemini_config.toml:32-54](), [config/tsla_gpt_config.toml:32-54]()

## Configuration Relationship to Code Entities

The configuration values are directly mapped to code entities in the FinMem codebase. Here's how the configuration parameters map to the main components:

```mermaid
classDiagram
    class ConfigData {
        chat: ChatConfig
        general: GeneralConfig
        agent: Map
        short: MemoryConfig
        mid: MemoryConfig
        long: MemoryConfig
        reflection: MemoryConfig
    }
    
    class ChatOpenAICompatible {
        model: string
        end_point: string
        system_message: string
    }
    
    class LLMAgent {
        agent_name: string
        top_k: int
        look_back_window_size: int
        trading_symbol: string
        character_string: string
    }
    
    class BrainDB {
        short_memory: MemoryDB
        mid_memory: MemoryDB
        long_memory: MemoryDB
        reflection_memory: MemoryDB
    }
    
    class MemoryDB {
        importance_score_initialization: string
        decay_params: Dict
        clean_up_threshold_dict: Dict
        jump_threshold_upper: float
        jump_threshold_lower: float
    }
    
    ConfigData --> ChatOpenAICompatible : chat
    ConfigData --> LLMAgent : general
    ConfigData --> MemoryDB : short/mid/long/reflection
    LLMAgent --> BrainDB : uses
    BrainDB --> MemoryDB : contains
```

## Environment Variables and API Keys

The configuration system also relies on environment variables for sensitive information such as API keys. These are stored in the `.env` file, which should never be committed to version control:

```
OPENAI_API_KEY = "Enter your OpenAI API Key here"
HF_TOKEN = "Enter your Hugging Face token here"
```

For the SEC API used in the data pipeline, the key is accessed through the environment variable `SEC_KEY`.

Sources: [.env](), [data-pipeline/01_SEC_API_10k10q_download.py:4-6]()

## Configuration Selection and Loading

The specific configuration file to use is selected when starting a simulation. The three primary configurations provide templates for different LLM backends:

1. `tsla_tgi_config.toml`: For local or self-hosted TGI (Text Generation Inference) models
2. `tsla_gemini_config.toml`: For Google's Gemini Pro model
3. `tsla_gpt_config.toml`: For OpenAI's GPT models

Each configuration can be further customized to adjust agent behavior, memory parameters, or model settings.

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

---

