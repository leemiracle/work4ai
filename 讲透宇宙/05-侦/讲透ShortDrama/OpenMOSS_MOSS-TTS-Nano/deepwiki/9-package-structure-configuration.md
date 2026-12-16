<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS-Nano · page 9 Package Structure & Configuration · fetched 2026-11-12 -->

# Package Structure & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- moss_tts_nano/__init__.py
- moss_tts_nano/defaults.py
- pyproject.toml

</details>



This section describes the physical layout and build configuration of the **MOSS-TTS-Nano** repository. The project is structured as an installable Python package that integrates several standalone modules into a unified command-line interface and API service.

The codebase follows a hybrid structure where the core CLI logic resides within the `moss_tts_nano/` package, while major functional components (the runtime, text normalization, and web server) are maintained as top-level modules for ease of access and development.

### System Packaging Overview

The following diagram illustrates how the "Natural Language" concepts of the TTS system map to specific "Code Entities" defined in the package configuration.

**Diagram: Mapping System Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CLI Entrypoint"]
        B["Build System"]
        C["Package Metadata"]
        D["Module Discovery"]
    end

    subgraph "Code Entity Space"
        A --> E["moss-tts-nano (console_script)"]
        B --> F["setuptools.build_meta"]
        C --> G["pyproject.toml"]
        D --> H["py-modules list"]
    end

    E --> I["moss_tts_nano.cli:main"]
    G --> J["project.dependencies"]
    H --> K["moss_tts_nano_runtime.py"]
    H --> L["text_normalization_pipeline.py"]
```
Sources: [pyproject.toml:1-41](), [pyproject.toml:31-32]()

---

### pyproject.toml & Dependencies

The project uses `pyproject.toml` as the primary configuration file for building and distributing the package. It specifies `setuptools` as the build backend and defines the metadata required for the `moss-tts-nano` package.

Key aspects of the configuration include:
*   **Pinned Dependencies**: To ensure reproducible inference results, core libraries like `torch`, `torchaudio`, and `transformers` are pinned to specific versions (e.g., Torch 2.7.0). [pyproject.toml:19-21]()
*   **Console Scripts**: The configuration registers a `moss-tts-nano` command, which points to the `main` function in the CLI module. [pyproject.toml:31-32]()
*   **Module Declarations**: Since several critical logic files (like `app.py` and `infer.py`) reside at the root, they are explicitly declared in the `py-modules` section to ensure they are included in the distribution. [pyproject.toml:36-46]()

For details, see [pyproject.toml & Dependencies](#9.1).

Sources: [pyproject.toml:1-46]()

---

### moss_tts_nano Package Internals

The `moss_tts_nano/` directory functions as the package namespace. It contains the essential boilerplate and configuration constants used throughout the application.

**Diagram: Internal Package Structure & Flow**
```mermaid
graph LR
    subgraph "moss_tts_nano Package"
        INIT["__init__.py"]
        CLI["cli.py"]
        DEFAULTS["defaults.py"]
    end

    SHELL["Terminal Command: moss-tts-nano"] --> CLI
    CLI --> DEFAULTS
    CLI --> RUNTIME["moss_tts_nano_runtime.py"]
```
Sources: [pyproject.toml:31-32](), [moss_tts_nano/defaults.py:1-12]()

The package internals manage three primary responsibilities:
1.  **Version Control**: Tracking the current release version of the library (e.g., `0.1.0`). [moss_tts_nano/__init__.py:3-3]()
2.  **Execution Logic**: Providing the logic for the `moss-tts-nano` command via the `cli.py` module. [pyproject.toml:32-32]()
3.  **Path Resolution**: Defining `defaults.py`, which calculates the `REPO_ROOT` and sets default paths for model checkpoints and audio tokenizer weights. [moss_tts_nano/defaults.py:6-11]()

For details, see [moss_tts_nano Package Internals](#9.2).

Sources: [moss_tts_nano/__init__.py:1-4](), [moss_tts_nano/defaults.py:1-12]()

---

### Default Path Constants

The system relies on a set of standardized paths to locate assets and save outputs. These are centralized in the `defaults.py` module to prevent hardcoding across the runtime and CLI.

| Constant | Value / Path | Purpose |
| :--- | :--- | :--- |
| `DEFAULT_CHECKPOINT_PATH` | `"OpenMOSS-Team/MOSS-TTS-Nano"` | HuggingFace repo ID for the LLM weights. |
| `DEFAULT_AUDIO_TOKENIZER_PATH` | `"OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano"` | HuggingFace repo ID for the RVQ tokenizer. |
| `DEFAULT_OUTPUT_DIR` | `REPO_ROOT / "generated_audio"` | Default directory for saved WAV files. |
| `DEFAULT_PROMPT_AUDIO_DIR` | `REPO_ROOT / "assets" / "audio"` | Location of reference audio for voice cloning. |

Sources: [moss_tts_nano/defaults.py:8-11]()

---

