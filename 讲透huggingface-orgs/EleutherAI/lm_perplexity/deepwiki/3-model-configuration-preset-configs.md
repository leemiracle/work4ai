<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm_perplexity · page 3 Model Configuration (preset_configs/) · fetched 2026-11-18 -->

# Model Configuration (preset_configs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `lm_perplexity` repository utilizes a JSON-based configuration system to define model parameters and backend behaviors. These configurations are stored in the `preset_configs/` directory and serve as the primary input for the `save_lm_perplexity_data.py` entry point [README.md:10-12](). By decoupling model definitions from the execution logic, the system allows for consistent benchmarking across different architectures and API providers.

### Configuration Architecture

The configuration files act as the blueprint for the `create_model` factory function in the core library [lm_perplexity/models.py:205-217](). Depending on the `model_type` field, the system instantiates either a local HuggingFace model or a remote OpenAI API client.

#### Entity Mapping: Config to Code

The following diagram illustrates how JSON fields in the `preset_configs/` directory map to internal Python classes and execution parameters.

**Model Configuration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSON Config File"]
    end

    subgraph "Code Entity Space"
        B["model_type"]
        C["create_model()"]
        D["GPT2LM Class"]
        E["GPT3LM Class"]
        F["context_len"]
        G["device"]
        H["model_name / engine"]
    end

    A --> B
    B --> C
    C -- "gpt2" --> D
    C -- "gpt3" --> E
    A --> F
    A --> G
    A --> H
    
    D -- "uses" --> F
    D -- "uses" --> G
    D -- "uses" --> H
    
    E -- "uses" --> F
    E -- "uses" --> H
```
Sources: [lm_perplexity/models.py:205-217](), [lm_perplexity/models.py:15-19](), [lm_perplexity/models.py:117-121]()

### Shared Configuration Fields

While specific backends require unique identifiers, all configuration files share a common set of fields that define the scope of the evaluation:

| Field | Description | Supported Values |
| :--- | :--- | :--- |
| `model_type` | Determines the backend class to instantiate. | `"gpt2"`, `"gpt3"` |
| `context_len` | The maximum sequence length (window size) for tokenization. | e.g., `1024`, `2048` |
| `device` | The hardware target for local models (ignored by API models). | `"cuda"`, `"cpu"` |
| `model_name` | The HuggingFace model identifier (GPT-2 only). | e.g., `"gpt2-xl"` |
| `engine` | The OpenAI API engine identifier (GPT-3 only). | e.g., `"davinci"` |

Sources: [lm_perplexity/models.py:205-217](), [lm_perplexity/models.py:17-30](), [lm_perplexity/models.py:119-125]()

### Available Preset Configs

The repository provides eight standard configurations out of the box, divided into two categories based on their backend implementation.

**Preset Configuration Hierarchy**
```mermaid
graph TD
    subgraph "preset_configs/"
        ROOT["Configuration Files"]
        
        subgraph "Local Backends (GPT-2)"
            G2S["gpt2_small.json"]
            G2M["gpt2_medium.json"]
            G2L["gpt2_large.json"]
            G2X["gpt2_xl.json"]
        end
        
        subgraph "API Backends (GPT-3)"
            G3A["gpt3_ada.json"]
            G3B["gpt3_babbage.json"]
            G3C["gpt3_curie.json"]
            G3D["gpt3_davinci.json"]
        end
    end

    ROOT --> G2S
    ROOT --> G3A
```
Sources: [README.md:12](), [README.md:28]()

#### GPT-2 Configs
These configurations target local execution using the `transformers` library and `torch`. They are defined by their `model_name` and require a `device` specification (typically `cuda`).
For details, see [GPT-2 Configs](#3.1).

#### GPT-3 Configs
These configurations interface with the OpenAI API. They utilize the `engine` field to specify the remote model and require the `OPENAI_API_SECRET_KEY` environment variable to be set in the shell.
For details, see [GPT-3 Configs](#3.2).

### Usage in CLI
To use a configuration, pass the file path to the `--model_config_path` argument in the primary scripts:
* `lm_perplexity/save_lm_perplexity_data.py` [README.md:11-12]()
* `lm_perplexity/run_lm_perplexity.py` [README.md:27-28]()

Sources: [README.md:1-49]()

---

