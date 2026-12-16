<!-- source: DeepWiki mcp.deepwiki.com · repo index-tts/index-tts · page 3 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [cli_tests/test_cli_v2_batch.py](cli_tests/test_cli_v2_batch.py)
- [cli_tests/test_cli_v2_check.py](cli_tests/test_cli_v2_check.py)
- [cli_tests/test_cli_v2_config.py](cli_tests/test_cli_v2_config.py)
- [indextts/cli.py](indextts/cli.py)
- [indextts/cli_v2.py](indextts/cli_v2.py)
- [tests/test_v1.py](tests/test_v1.py)
- [webui.py](webui.py)

</details>



IndexTTS provides three distinct entry points for text-to-speech synthesis, each tailored to different user personas and workflows. The Command Line Interface (CLI) targets developers and power users for scripting and automation, featuring a robust v2 entry point with persistent configuration. The Web User Interface (WebUI) serves end users with an interactive Gradio-based application. The Python API enables programmatic integration for batch processing and application embedding.

All three interfaces converge on the same core inference engines. The legacy system uses `IndexTTS` from [indextts/infer.py:94-96](), while the current system uses `IndexTTS2` from [indextts/infer_v2.py:102-104]() (v2) or [indextts/infer_v2_5.py:102-104]() (v2.5).

## Interface Architecture Overview

The three user interfaces provide different access patterns to the core TTS engines:

**User Interface Architecture**
```mermaid
graph TB
    subgraph "User_Interfaces"
        CLI_v1["CLI_v1<br/>indextts.cli:main"]
        CLI_v2["CLI_v2<br/>indextts.cli_v2:main"]
        WebUI["Gradio_Web_UI<br/>webui.py"]
        PythonAPI["Python_API<br/>Direct_Import"]
    end
    
    subgraph "Core_Inference_Engines"
        IndexTTS1["IndexTTS_v1.5<br/>indextts.infer:IndexTTS"]
        IndexTTS2["IndexTTS2_v2<br/>indextts.infer_v2:IndexTTS2"]
        IndexTTS25["IndexTTS2_v2.5<br/>indextts.infer_v2_5:IndexTTS2"]
    end
    
    subgraph "Configuration_&_Assets"
        Config["config.yaml"]
        Checkpoints["Model_Checkpoints<br/>gpt.pth, s2mel.pth"]
        CLI_Config["config.toml<br/>Persistent_CLI_State"]
        Examples["cases.jsonl"]
    end
    
    subgraph "Internationalization"
        I18n["I18nAuto_System<br/>tools.i18n.i18n:I18nAuto"]
    end
    
    CLI_v1 --> IndexTTS1
    CLI_v2 --> IndexTTS2
    CLI_v2 --> CLI_Config
    WebUI --> IndexTTS2
    WebUI --> IndexTTS25
    PythonAPI --> IndexTTS1
    PythonAPI --> IndexTTS2
    PythonAPI --> IndexTTS25
    
    IndexTTS1 --> Config
    IndexTTS2 --> Config
    IndexTTS25 --> Config
    IndexTTS2 --> Checkpoints
    
    WebUI --> I18n
    WebUI --> Examples
```

Sources: [webui.py:96-106](), [indextts/cli.py:99-132](), [indextts/cli_v2.py:78-98](), [indextts/cli_v2.py:45-53]()

## Interface Comparison

| Feature | CLI (`indextts2`) | Web UI | Python API |
|---------|-----|--------|------------|
| **Primary Class** | `IndexTTS2` | `IndexTTS2` | `IndexTTS` / `IndexTTS2` |
| **Entry Point** | `indextts2` command | `python webui.py` | `import indextts` |
| **Configuration** | Persistent `config.toml` | GUI settings & presets | Constructor arguments |
| **Batch Processing** | Native `.jsonl` manifests | Manual per-item | Native Python loops |
| **Acceleration** | `--accel`, `--deepspeed` | Toggle switches | `use_accel=True` |
| **Validation** | `check` subcommand | Runtime warnings | Exception handling |

Sources: [indextts/cli_v2.py:101-211](), [webui.py:20-35](), [webui.py:112-128]()

## Command Line Interface (CLI)

IndexTTS features two CLI entry points. The legacy `indextts` [indextts/cli.py:102-128]() handles basic v1.5 inference. The modern `indextts2` [indextts/cli_v2.py:78-98]() provides a comprehensive suite of subcommands including `synth` for single generation, `batch` for large-scale manifests [indextts/cli_v2.py:160-206](), and `config` to manage persistent environment settings like `model_dir` and `default_device` [indextts/cli_v2.py:114-124]().

For details, see [Command Line Interface](#3.1).

**CLI to Code Mapping**
```mermaid
graph LR
    subgraph "Terminal_Input"
        CMD["indextts2 synth 'Text' --voice ref.wav"]
    end

    subgraph "CLI_Logic_indextts/cli_v2.py"
        Parser["_build_parser()"]
        Main["main()"]
        RunSynth["_run_synth()"]
    end

    subgraph "Engine_indextts/infer_v2.py"
        Class["IndexTTS2"]
        Infer["IndexTTS2.infer()"]
    end

    CMD --> Parser
    Parser --> Main
    Main --> RunSynth
    RunSynth --> Class
    Class --> Infer
```

Sources: [indextts/cli_v2.py:78-98](), [indextts/cli_v2.py:101-211](), [cli_tests/test_cli_v2_batch.py:133-165]()

## Web User Interface

The Web UI is an interactive application powered by **Gradio** [webui.py:96](). It supports both IndexTTS v2 and v2.5 [webui.py:28](). The interface exposes the full capabilities of the system, including the four emotion control modes: reference audio, 8D emotion vectors, text descriptions (via Qwen), and automatic extraction [webui.py:136-140](). It also includes a preset management system and glossary support for consistent terminology across generations.

For details, see [Web User Interface](#3.2).

Sources: [webui.py:20-35](), [webui.py:96-106](), [webui.py:136-140](), [webui.py:146-176]()

## Python API Reference

The Python API is the core foundation for all other interfaces. Developers can instantiate `IndexTTS2` for state-of-the-art synthesis or the legacy `IndexTTS` for backward compatibility. The API supports advanced features like streaming via `infer_generator`, low-VRAM modes, and complex emotion alpha-blending [indextts/infer_v2.py:102-128](). It is the recommended path for integrating IndexTTS into existing production pipelines.

For details, see [Python API Reference](#3.3).

Sources: [indextts/infer.py:94-96](), [indextts/infer_v2.py:102-128](), [tests/test_v1.py:23-29]()

---

