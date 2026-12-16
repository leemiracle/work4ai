<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/OmniVoice · page 3 Command-Line Interfaces · fetched 2026-11-19 -->

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omnivoice/cli/__init__.py](omnivoice/cli/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



OmniVoice provides a suite of command-line interfaces (CLIs) designed to facilitate everything from quick local testing to large-scale batch processing and interactive web demonstrations. These tools wrap the underlying `OmniVoice` model class and its `generate` method, providing a user-friendly way to access the model's three primary voice modes: Voice Cloning, Voice Design, and Auto Voice.

The CLI entrypoints are registered as console scripts in the package configuration, allowing them to be invoked directly from the terminal after installation.

### High-Level CLI Architecture

The CLI tools act as orchestration wrappers. They handle device detection, model loading via `OmniVoice.from_pretrained`, and argument parsing before passing parameters to the generation pipeline.

**CLI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entrypoints (Natural Language Space)"
        A["omnivoice-infer"] 
        B["omnivoice-infer-batch"]
        C["omnivoice-demo"]
    end

    subgraph "Code Entity Space (omnivoice/cli/)"
        A1["omnivoice.cli.infer:main"]
        B1["omnivoice.cli.infer_batch:main"]
        C1["omnivoice.cli.demo:main"]
    end

    subgraph "Core Model Logic"
        D["OmniVoice.from_pretrained()"]
        E["OmniVoice.generate()"]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --> D
    A1 --> E
    B1 --> D
    B1 --> E
    C1 --> D
    C1 --> E
```
**Sources:** [pyproject.toml:57-60](), [omnivoice/cli/__init__.py:1-1]()

---

### 3.1 omnivoice-infer (Single Inference)
The `omnivoice-infer` tool is the primary interface for generating individual speech samples. It supports all model features, including zero-shot cloning from a reference file and attribute-based voice design via natural language instructions.

**Key Capabilities:**
*   **Voice Cloning**: Pass `--ref_audio` and optionally `--ref_text`. If `--ref_text` is omitted, the tool typically triggers Whisper ASR for transcription.
*   **Voice Design**: Use the `--instruct` flag to provide attributes (e.g., `"female, low pitch"`).
*   **Hardware Selection**: Automatically detects CUDA or MPS devices.

For a full reference of all flags (such as `--num_step`, `--guidance_scale`, and `--speed`) and usage examples, see **[omnivoice-infer (Single Inference)](#3.1)**.

**Sources:** [pyproject.toml:58-58]()

---

### 3.2 omnivoice-infer-batch (Batch Inference)
For processing large datasets or running evaluations, `omnivoice-infer-batch` provides a high-throughput execution engine. It is designed to consume a manifest file (JSONL) containing multiple generation tasks.

**Key Capabilities:**
*   **JSONL Manifests**: Reads a list of tasks where each line specifies the text, language, and voice conditioning.
*   **Parallelism**: Designed to utilize multi-GPU distribution strategies to maximize hardware utilization.
*   **Structured Output**: Automatically organizes generated `.wav` files into a specified output directory.

For details on the JSONL schema and multi-GPU configuration, see **[omnivoice-infer-batch (Batch Inference)](#3.2)**.

**Sources:** [pyproject.toml:59-59]()

---

### 3.3 omnivoice-demo (Gradio Web UI)
The `omnivoice-demo` command launches a local Gradio-based web interface. This is the most accessible way to experiment with the model's capabilities without managing complex CLI flags.

**Key Capabilities:**
*   **Interactive Tabs**: Separate interfaces for Voice Cloning and Voice Design.
*   **Real-time Tuning**: Sliders for parameters like `num_step`, `guidance_scale`, and `speed`.
*   **Network Configuration**: Supports `--ip` and `--port` flags for hosting the demo.

For instructions on launching and navigating the UI, see **[omnivoice-demo (Gradio Web UI)](#3.3)**.

**Sources:** [pyproject.toml:60-60](), [pyproject.toml:38-38]()

---

### CLI Implementation Map

The following table maps the terminal commands to their respective implementation entrypoints within the `omnivoice` source tree.

| Command | Python Entrypoint | Primary Purpose |
| :--- | :--- | :--- |
| `omnivoice-infer` | `omnivoice.cli.infer:main` | Single file generation & quick testing |
| `omnivoice-infer-batch` | `omnivoice.cli.infer_batch:main` | Large-scale synthesis & evaluation |
| `omnivoice-demo` | `omnivoice.cli.demo:main` | Interactive Gradio Web UI |

**Sources:** [pyproject.toml:57-60]()

---

