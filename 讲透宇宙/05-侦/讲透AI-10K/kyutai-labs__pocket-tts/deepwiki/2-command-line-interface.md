<!-- source: DeepWiki mcp.deepwiki.com · repo kyutai-labs/pocket-tts · page 2 Command-Line Interface · fetched 2026-11-19 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pocket_tts/default_parameters.py](pocket_tts/default_parameters.py)
- [pocket_tts/main.py](pocket_tts/main.py)
- [tests/test_teacher_force_previous_chunk.py](tests/test_teacher_force_previous_chunk.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Pocket TTS command-line interface (CLI). The CLI is the primary entry point for users to interact with the text-to-speech system, offering tools for one-shot generation, persistent web serving, and voice asset optimization. 

The application provides three main commands:
1. `generate`: For immediate, one-shot audio generation from the terminal.
2. `serve`: For running a persistent FastAPI web server with a browser interface.
3. `export-voice`: For converting audio files into optimized `.safetensors` speaker states.

**Sources:** [pocket_tts/main.py:34-36](), [pocket_tts/main.py:184-257](), [pocket_tts/main.py:259-335]()

## CLI Architecture

The CLI is built using the [Typer](https://typer.tiangolo.com/) framework, which maps Python functions to command-line commands and handles argument parsing.

### CLI Entry Point Structure

```mermaid
graph TB
    subgraph "CLI Entry Point [pocket_tts/main.py]"
        cli_app["cli_app = typer.Typer()"]
    end
    
    subgraph "Commands [pocket_tts/main.py]"
        generate_cmd["@cli_app.command()<br/>generate()"]
        serve_cmd["@cli_app.command()<br/>serve()"]
        export_cmd["@cli_app.command()<br/>export_voice()"]
    end
    
    subgraph "Core API [pocket_tts/models/tts_model.py]"
        TTSModel["TTSModel.load_model()"]
        get_state["get_state_for_audio_prompt()"]
        export_state["export_model_state()"]
    end
    
    cli_app --> generate_cmd
    cli_app --> serve_cmd
    cli_app --> export_cmd
    
    generate_cmd --> TTSModel
    serve_cmd --> TTSModel
    export_cmd --> TTSModel
    
    generate_cmd --> get_state
    export_cmd --> export_state
```

The `cli_app` instance defined at [pocket_tts/main.py:34-36]() serves as the central registry for all commands. The entry point for the package is located in [pocket_tts/__main__.py:3-6]().

**Sources:** [pocket_tts/main.py:34-36](), [pocket_tts/__main__.py:3-6](), [pocket_tts/models/tts_model.py:28]()

## Command Summary

### Generate Command
The `generate` command is designed for one-off tasks. It initializes the `TTSModel`, processes the text, and streams the resulting audio to a file or `stdout`. Because it reloads the model on every execution, it is best suited for batch processing or testing.

For details, see [Generate Command](#2.1).

**Sources:** [pocket_tts/main.py:259-335]()

### Serve Command
The `serve` command launches a [FastAPI](https://fastapi.tiangolo.com/) server. Unlike `generate`, this command keeps the `TTSModel` in memory [pocket_tts/main.py:44](), allowing for near-instantaneous generation after the initial load. It includes a built-in web interface and a REST API endpoint at `/tts` [pocket_tts/main.py:121]().

For details, see [Serve Command](#2.2).

**Sources:** [pocket_tts/main.py:46-60](), [pocket_tts/main.py:184-257]()

### Export Voice Command
The `export-voice` command is a utility for optimizing voice prompts. It uses the `MimiModel` to encode a reference audio file into a speaker state and saves it as a `.safetensors` file. Using these exported states in the `generate` or `serve` commands bypasses the audio encoding step, reducing startup latency.

For details, see [Export Voice Command](#2.3).

**Sources:** [pocket_tts/main.py:338-384]()

## Parameter and Configuration Flow

The CLI commands share a common set of parameters defined in [pocket_tts/default_parameters.py](). These parameters control the transformer's generation behavior (e.g., `temperature`, `sampler_decode_steps`) and the audio codec's behavior.

### System Configuration Mapping

```mermaid
graph LR
    subgraph "CLI Layer [main.py]"
        CLI_ARGS["Command Line Arguments<br/>(Annotated[typer.Option])"]
    end

    subgraph "Model Logic [tts_model.py]"
        TTS_LOAD["TTSModel.load_model()"]
        GEN_STREAM["generate_audio_stream()"]
    end

    subgraph "Defaults [default_parameters.py]"
        PARAMS["DEFAULT_TEMPERATURE<br/>DEFAULT_SAMPLER_DECODE_STEPS<br/>DEFAULT_EOS_THRESHOLD"]
    end

    CLI_ARGS -- "Configures" --> TTS_LOAD
    CLI_ARGS -- "Overrides" --> GEN_STREAM
    PARAMS -- "Populates Defaults" --> CLI_ARGS
```

Parameters like `temperature` and `sampler_decode_steps` are passed from the CLI into the `TTSModel` generation methods to influence the prosody and quality of the output.

**Sources:** [pocket_tts/main.py:17-27](), [pocket_tts/main.py:263-285](), [pocket_tts/default_parameters.py:1-27]()

## Voice Selection System

The CLI supports four methods for specifying a voice prompt via the `--voice` or `voice_url` parameters:
1. **Predefined Names**: Short names like `alba` or `marius` mapped in `_ORIGINS_OF_PREDEFINED_VOICES` [pocket_tts/utils/utils.py:30]().
2. **Local Files**: Paths to `.wav`, `.mp3`, or `.safetensors` files.
3. **Remote URLs**: `http://` or `https://` links to audio assets.
4. **Hugging Face**: `hf://` scheme for direct model hub access.

The resolution of these inputs is handled by `get_state_for_audio_prompt()` in the `TTSModel` class, which manages downloading and caching of remote assets.

**Sources:** [pocket_tts/main.py:145-156](), [pocket_tts/main.py:267-268](), [pocket_tts/utils/utils.py:30]()

## Device and Performance

The CLI allows selecting the execution device (e.g., `cpu`, `cuda`, `mps`). For CUDA devices, the CLI explicitly disables CUDA graphs to ensure compatibility with the streaming architecture. While GPU support is present, the system is highly optimized for CPU execution, achieving ~6x real-time performance on modern processors.

**Sources:** [pocket_tts/main.py:289-294](), [pocket_tts/main.py:301]()

---

