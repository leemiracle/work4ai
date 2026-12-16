<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 6 Advanced Configuration · fetched 2026-11-19 -->

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/config.py](pdf2zh/config.py)

</details>



This document provides an overview of PDFMathTranslate's advanced configuration system and customization capabilities. It covers the hierarchy of configuration sources, available settings, and how to customize translation behavior, performance, and output.

For basic usage and getting started with default settings, see [Quick Start Guide](#2.2). For information about configuring specific translation services and their API credentials, see [Service Configuration](#4.1).

## Configuration System Overview

PDFMathTranslate uses a three-tier configuration hierarchy where settings can be specified through multiple sources. The system resolves configuration in the following priority order (highest to lowest):

1.  **Command-line flags** - Runtime options passed directly to `pdf2zh` command.
2.  **Environment variables** - System environment variables (e.g., `OPENAI_API_KEY`).
3.  **Configuration file** - Persistent settings stored in `~/.config/PDFMathTranslate/config.json`.

The `ConfigManager` class handles the persistence and retrieval of these settings, acting as a thread-safe singleton [pdf2zh/config.py:8-20]().

### Configuration Flow Diagram
This diagram associates high-level configuration sources with the internal `ConfigManager` and service components.

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        CLI["CLI Flags<br/>'--service openai'"]
        ENV["Environment Variables<br/>'OPENAI_API_KEY'"]
        FILE["JSON Config File<br/>'config.json'"]
    end
    
    subgraph "Code Entity Space (System Logic)"
        CM["ConfigManager<br/>(pdf2zh/config.py)"]
        REG["KernelRegistry<br/>(pdf2zh/pdf2zh.py)"]
        TRANS["BaseTranslator Subclasses<br/>(pdf2zh/translator.py)"]
    end
    
    CLI --> CM
    ENV --> CM
    FILE --> CM
    
    CM -- "get_translator_by_name()" --> REG
    REG -- "instantiates" --> TRANS
    CM -- "get_env_by_translatername()" --> TRANS
```
**Sources:** [pdf2zh/config.py:8-154](), [docs/ADVANCED.md:208-248]()

### Configuration Categories

| Category | Sub-page | Purpose | Key Symbols |
| :--- | :--- | :--- | :--- |
| **Configuration File** | [Configuration File](#6.1) | Persistent settings storage | `ConfigManager`, `config.json` |
| **Font Management** | [Font Management](#6.2) | Multilingual font handling | `NOTO_FONT_PATH`, `skip-subset-fonts` |
| **Translation Cache** | [Translation Cache](#6.3) | Performance optimization | `TranslationCache`, `cache.v1.db` |
| **Exception Handling** | [Exception Handling](#6.4) | Content preservation rules | `vfont`, `vchar` regex patterns |
| **Performance Tuning** | [Performance Tuning](#6.5) | Speed and resource optimization | `thread`, `pages`, `onnx` |

## Command-Line Configuration Options

The `pdf2zh` command accepts numerous flags to control translation behavior. These options override any settings from environment variables or configuration files.

| Flag | Code Reference | Purpose |
| :--- | :--- | :--- |
| `-p` | `pages` | Page selection (e.g., `1-3,5`) |
| `-li` | `lang_in` | Source language code |
| `-lo` | `lang_out` | Target language code |
| `-s` | `service` | Translation service (e.g., `openai:gpt-4o`) |
| `-t` | `thread` | Parallel translation threads |
| `-f` | `vfont` | Font exception regex (preserves formulas) |
| `-c` | `vchar` | Character exception regex |
| `--compatible` | `compatible` | Enhanced PDF/A compatibility |
| `--ignore-cache` | `ignore_cache` | Force fresh translation |
| `--babeldoc` | `babeldoc` | Use experimental BabelDOC pipeline |

**Sources:** [docs/ADVANCED.md:20-158](), [pdf2zh/pdf2zh.py:202-315]()

## Translation Service Configuration

Translation services require authentication credentials and configuration. The `ConfigManager` provides methods like `get_env_by_translatername` to fetch these from the persistent store or environment [pdf2zh/config.py:155-185]().

### Service Entity Mapping
This diagram bridges service names to their implementation classes and required environment variables.

```mermaid
graph LR
    subgraph "Service Identifiers"
        S_OPENAI["'openai'"]
        S_DEEPL["'deepl'"]
        S_OLLAMA["'ollama'"]
    end

    subgraph "Code Entities (Translators)"
        T_OPENAI["OpenAITranslator<br/>(pdf2zh/translator.py)"]
        T_DEEPL["DeepLTranslator<br/>(pdf2zh/translator.py)"]
        T_OLLAMA["OllamaTranslator<br/>(pdf2zh/translator.py)"]
    end

    subgraph "Required Variables"
        V_OPENAI["OPENAI_API_KEY<br/>OPENAI_MODEL"]
        V_DEEPL["DEEPL_AUTH_KEY"]
        V_OLLAMA["OLLAMA_HOST<br/>OLLAMA_MODEL"]
    end

    S_OPENAI --> T_OPENAI --> V_OPENAI
    S_DEEPL --> T_DEEPL --> V_DEEPL
    S_OLLAMA --> T_OLLAMA --> V_OLLAMA
```
**Sources:** [pdf2zh/translator.py:1-600](), [docs/ADVANCED.md:50-78]()

### Core System Environment Variables

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `NOTO_FONT_PATH` | Path to custom Noto fonts | Bundled assets |
| `USE_MODELSCOPE` | Enable ModelScope for ONNX downloads | `0` |
| `HF_ENDPOINT` | Hugging Face mirror endpoint | Standard HF URL |

**Sources:** [pdf2zh/config.py:103-107](), [docs/ADVANCED.md:222-245]()

## Detailed Configuration Topics

### 6.1 Configuration File
PDFMathTranslate stores persistent settings in `~/.config/PDFMathTranslate/config.json` [pdf2zh/config.py:28](). The `ConfigManager` singleton manages reading and writing to this file, ensuring that API keys and model selections persist across sessions.
For details, see [Configuration File](#6.1).

### 6.2 Font Management
The system uses Noto fonts and Source Han Serif to support multi-language PDF reconstruction. Users can provide custom font paths via `NOTO_FONT_PATH` or skip font subsetting with `--skip-subset-fonts` to improve compatibility with certain PDF viewers.
For details, see [Font Management](#6.2).

### 6.3 Translation Cache
To reduce costs and improve speed, translations are cached in a SQLite database located at `~/.cache/pdf2zh/cache.v1.db`. The `TranslationCache` class manages these records using the Peewee ORM.
For details, see [Translation Cache](#6.3).

### 6.4 Exception Handling
Users can protect specific content from being translated using regular expressions. The `-f` (`vfont`) flag protects text based on font names (critical for LaTeX formulas), while `-c` (`vchar`) protects specific character sequences.
For details, see [Exception Handling](#6.4).

### 6.5 Performance Tuning
Performance can be optimized by adjusting the `thread` count for parallel API calls, using the `--onnx` flag to specify layout models, or selecting different execution backends (CPU/CUDA) for layout analysis.
For details, see [Performance Tuning](#6.5).

**Sources:** [docs/ADVANCED.md:1-358](), [pdf2zh/config.py:1-205](), [pdf2zh/pdf2zh.py:202-315]()

---

