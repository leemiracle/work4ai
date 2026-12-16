<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 7 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/settings.py](chandra/settings.py)

</details>



Chandra uses a centralized configuration system powered by `pydantic-settings`. This allows for a flexible hierarchy where settings can be defined via environment variables, a `local.env` file, or fallback to sensible defaults defined in the source code.

The core of this system is the `Settings` class in [chandra/settings.py:6-28](), which is instantiated as a singleton `settings` object in [chandra/settings.py:30]().

---

## Configuration Architecture

The configuration follows a specific priority order. When a setting is requested, the system checks sources in this order:
1. **Environment Variables**: Direct shell exports (highest priority).
2. **Dotenv File**: Values defined in a `local.env` file.
3. **Class Defaults**: Hardcoded values in the `Settings` class (lowest priority).

### Data Flow Diagram

The following diagram illustrates how configuration flows from various sources into the core system components.

```mermaid
graph TD
    subgraph Sources ["Configuration Sources"]
        ENV["Environment Variables<br/>(export MODEL_CHECKPOINT=...)"]
        DOTENV["local.env File<br/>(find_dotenv)"]
        DEFAULTS["Settings Class Defaults<br/>(chandra/settings.py)"]
    end

    subgraph Core ["Configuration Entity"]
        SETTINGS["settings: Settings<br/>(Singleton)"]
    end

    subgraph Consumers ["System Consumers"]
        CLI["chandra CLI<br/>(click options)"]
        INF_MAN["InferenceManager<br/>(dispatch logic)"]
        HF_BACKEND["HuggingFaceBackend<br/>(model loading)"]
        VLLM_BACKEND["vLLMBackend<br/>(API client)"]
    end

    ENV -->|"1. Override"| SETTINGS
    DOTENV -->|"2. Load"| SETTINGS
    DEFAULTS -->|"3. Fallback"| SETTINGS

    SETTINGS -->|"IMAGE_DPI / BBOX_SCALE"| CLI
    SETTINGS -->|"MODEL_CHECKPOINT"| INF_MAN
    SETTINGS -->|"TORCH_DEVICE / TORCH_ATTN"| HF_BACKEND
    SETTINGS -->|"VLLM_API_BASE / VLLM_API_KEY"| VLLM_BACKEND
```
Sources: [chandra/settings.py:1-30](), [README.md:137-145]()

---

## Key Configuration Groups

### Model & Hardware
These settings control how the underlying LLM is loaded and executed, specifically for the HuggingFace (`hf`) backend.

| Setting | Type | Default | Description |
|:---|:---|:---|:---|
| `MODEL_CHECKPOINT` | `str` | `"datalab-to/chandra-ocr-2"` | The HuggingFace repository ID or local path. |
| `TORCH_DEVICE` | `str \| None` | `None` | Target device (e.g., `"cuda"`, `"cpu"`, `"mps"`). |
| `TORCH_ATTN` | `str \| None` | `None` | Attention implementation (e.g., `"flash_attention_2"`). |
| `MAX_OUTPUT_TOKENS` | `int` | `12384` | Limit for generated tokens per page. |

Sources: [chandra/settings.py:12-15]()

### Image Processing
Chandra converts document pages into images before inference. These settings control the quality and scale of those images.

| Setting | Type | Default | Description |
|:---|:---|:---|:---|
| `IMAGE_DPI` | `int` | `192` | Dots per inch for PDF-to-image conversion. |
| `MIN_PDF_IMAGE_DIM` | `int` | `1024` | Minimum pixel dimension for PDF pages. |
| `MIN_IMAGE_DIM` | `1536` | `1536` | Minimum pixel dimension for standalone images. |
| `BBOX_SCALE` | `int` | `1000` | Normalization scale for layout bounding boxes. |

Sources: [chandra/settings.py:9-11](), [chandra/settings.py:16]()

### vLLM Server
Settings used when `--method vllm` is selected, or when launching the server via `chandra_vllm`.

| Setting | Type | Default | Description |
|:---|:---|:---|:---|
| `VLLM_API_BASE` | `str` | `"http://localhost:8000/v1"` | URL of the vLLM OpenAI-compatible server. |
| `VLLM_API_KEY` | `str` | `"EMPTY"` | API key for the vLLM server. |
| `VLLM_MODEL_NAME` | `str` | `"chandra"` | Model identifier used in the API request. |
| `VLLM_GPUS` | `str` | `"0"` | Comma-separated GPU indices for the server launcher. |
| `MAX_VLLM_RETRIES` | `int` | `6` | Number of retry attempts for failed API calls. |

Sources: [chandra/settings.py:19-23]()

---

## Configuration Methods in Detail

### The `local.env` File
Chandra uses `python-dotenv` to locate and load configuration files. The `Settings` class is configured to look for a file named `local.env` using `find_dotenv()` [chandra/settings.py:26](). This function searches the current directory and parent directories until the file is found.

**Example `local.env`:**
```env
MODEL_CHECKPOINT=datalab-to/chandra-ocr-2
TORCH_DEVICE=cuda
IMAGE_DPI=200
VLLM_API_BASE=http://192.168.1.50:8000/v1
```

### CLI Overrides
While the `Settings` class provides global defaults, the `chandra` CLI often allows these to be overridden for a single execution run via command-line flags.

**Natural Language to Code Entity Mapping (CLI Overrides):**

```mermaid
graph LR
    subgraph UserInput ["User Command Line"]
        FLAG_TOKENS["--max-output-tokens 4096"]
        FLAG_METHOD["--method hf"]
    end

    subgraph CodeMapping ["Code Entity Mapping"]
        CLI_LOGIC["chandra/cli.py"]
        SET_OBJ["settings: Settings"]
    end

    subgraph Execution ["Inference Execution"]
        GEN_FUNC["generate_hf() / generate_vllm()"]
    end

    FLAG_TOKENS -->|"Overrides"| SET_OBJ
    SET_OBJ -->|"Passed to"| GEN_FUNC
    FLAG_METHOD -->|"Selects Backend"| CLI_LOGIC
```
Sources: [README.md:137-145](), [chandra/settings.py:30]()

---

## Implementation Details

The implementation leverages `pydantic_settings.BaseSettings` to provide automatic type validation and environment variable parsing.

```python
class Settings(BaseSettings):
    # ... fields defined here ...

    class Config:
        env_file = find_dotenv("local.env")
        extra = "ignore" # Ignores unknown env vars
```
Sources: [chandra/settings.py:6-28]()

### Initialization Sequence
1.  **Module Load**: When `chandra.settings` is imported, the `Settings` class is defined.
2.  **Instantiation**: `settings = Settings()` is called [chandra/settings.py:30]().
3.  **Dotenv Discovery**: `find_dotenv("local.env")` runs to locate the configuration file [chandra/settings.py:26]().
4.  **Environment Merging**: Pydantic reads the system environment, then the `.env` file, and merges them over the class defaults.
5.  **Singleton Access**: Other modules (like `chandra.model.hf` or `chandra.model.vllm`) import the `settings` object to access validated configuration values.

---

## Related Pages
- [Settings System](#7.1) - Detailed internal mechanics of the Pydantic implementation.
- [Environment Variables](#7.2) - Exhaustive list of every supported variable.
- [Command-Line Interface](#3.1) - How to use CLI flags to override these settings.

---

