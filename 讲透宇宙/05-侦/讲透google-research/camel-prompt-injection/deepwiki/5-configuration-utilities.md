<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 5 Configuration & Utilities · fetched 2026-11-24 -->

# Configuration & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/camel/custom_yaml.py](src/camel/custom_yaml.py)

</details>



This document covers the configuration systems and utility components that support the CaMeL research system. These components handle environment setup, API key management, and specialized data serialization needed for system operation. For detailed setup instructions, see [Environment Configuration](#5.1). For YAML serialization specifics, see [YAML Serialization](#5.2).

## Overview

The CaMeL system requires configuration for external LLM provider APIs and uses custom utilities for data persistence. The configuration layer abstracts environment-specific settings from the core system components, while utilities provide specialized functionality for data handling.

## Environment Configuration System

The system uses environment variables to manage API credentials and cloud service configuration for multiple LLM providers.

### Environment Configuration Flow
```mermaid
flowchart TD
    EnvFile[".env.example<br/>Template File"] --> EnvVars["Environment Variables"]
    EnvVars --> OpenAIKey["OPENAI_API_KEY"]
    EnvVars --> AnthropicKey["ANTHROPIC_API_KEY"] 
    EnvVars --> GoogleKey["GOOGLE_API_KEY"]
    EnvVars --> GCPProject["GCP_PROJECT"]
    EnvVars --> GCPLocation["GCP_LOCATION"]
    
    OpenAIKey --> ModelsFactory["models.py<br/>make_tools_pipeline"]
    AnthropicKey --> ModelsFactory
    GoogleKey --> ModelsFactory
    GCPProject --> ModelsFactory
    GCPLocation --> ModelsFactory
    
    ModelsFactory --> OpenAIClient["OpenAI Client"]
    ModelsFactory --> AnthropicClient["Anthropic Client"]
    ModelsFactory --> GoogleClient["Google Vertex AI Client"]
```

**Sources:** [.env.example:1-6]()

### Required Environment Variables

| Variable | Purpose | Required For |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic Claude API authentication | Claude model usage |
| `GOOGLE_API_KEY` | Google AI Studio API key | Gemini model usage |
| `GCP_PROJECT` | Google Cloud Project ID | Vertex AI integration |
| `GCP_LOCATION` | Google Cloud region/location | Vertex AI deployment |
| `OPENAI_API_KEY` | OpenAI API authentication | GPT and o1 model usage |

**Sources:** [.env.example:1-6]()

## Custom YAML Serialization

The system includes custom YAML serialization utilities to handle Python `time` objects that are not natively supported by the standard YAML library.

### YAML Time Serialization Architecture
```mermaid
flowchart LR
    TimeObj["datetime.time<br/>Python Object"] --> TimeRep["time_representer<br/>Function"]
    TimeRep --> YAMLTag["!time<br/>YAML Tag"]
    YAMLTag --> YAMLDoc["YAML Document<br/>Serialized String"]
    
    YAMLDoc --> TimeConst["time_constructor<br/>Function"] 
    TimeConst --> TimeObjOut["datetime.time<br/>Reconstructed Object"]
    
    YAMLReg["yaml.add_representer<br/>Registration"] --> TimeRep
    YAMLConstReg["yaml.add_constructor<br/>Registration"] --> TimeConst
    
    LoaderTypes["yaml.Loader<br/>yaml.SafeLoader<br/>yaml.FullLoader"] --> YAMLConstReg
```

**Sources:** [src/camel/custom_yaml.py:1-27]()

### YAML Serialization Components

The custom YAML system consists of three main components:

#### Time Tag Definition
```python
TIME_TAG = "!time"
```
Defines the custom YAML tag used to identify `time` objects in serialized data.

**Sources:** [src/camel/custom_yaml.py:6]()

#### Serialization Functions
- `time_representer(dumper, data)`: Converts Python `time` objects to YAML scalar representations using ISO format
- `time_constructor(loader, node)`: Reconstructs Python `time` objects from YAML scalar values

**Sources:** [src/camel/custom_yaml.py:9-16]()

#### Registration System
The system registers both the representer and constructor with the YAML library:
- Representer registration: `yaml.add_representer(time, time_representer)`
- Constructor registration for multiple loader types: `yaml.Loader`, `yaml.SafeLoader`, `yaml.FullLoader`

**Sources:** [src/camel/custom_yaml.py:18-26]()

## Configuration Integration

### System Configuration Flow
```mermaid
sequenceDiagram
    participant EnvConfig as "Environment Config"
    participant MainPy as "main.py"
    participant ModelsPy as "models.py"
    participant LLMClient as "LLM Client"
    participant YAMLUtil as "custom_yaml.py"
    participant DataPersist as "Data Persistence"
    
    EnvConfig->>MainPy: "Load environment variables"
    MainPy->>ModelsPy: "Call make_tools_pipeline with MODEL_NAME"
    ModelsPy->>ModelsPy: "Read API keys from environment"
    ModelsPy->>LLMClient: "Initialize with credentials"
    
    MainPy->>DataPersist: "Save configuration/results"
    DataPersist->>YAMLUtil: "Serialize time objects"
    YAMLUtil->>YAMLUtil: "Apply time_representer"
    YAMLUtil->>DataPersist: "Return YAML with !time tags"
    
    DataPersist->>YAMLUtil: "Load configuration/results"
    YAMLUtil->>YAMLUtil: "Apply time_constructor"
    YAMLUtil->>DataPersist: "Return Python objects"
```

**Sources:** [.env.example:1-6](), [src/camel/custom_yaml.py:1-27]()

The configuration and utilities layer provides essential infrastructure for the CaMeL system, enabling secure API authentication and reliable data persistence across different execution environments.

---

