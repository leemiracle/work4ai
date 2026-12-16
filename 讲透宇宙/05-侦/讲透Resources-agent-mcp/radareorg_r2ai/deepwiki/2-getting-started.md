<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [VERSION](VERSION)
- [autogen.sh](autogen.sh)
- [prompts/README.md](prompts/README.md)
- [src/meson.build](src/meson.build)

</details>



This document provides an overview of setting up and using r2ai for the first time. It covers installation prerequisites, basic configuration, and initial usage patterns to help you get productive quickly with AI-augmented reverse engineering in radare2.

For detailed installation methods and platform-specific considerations, see [Installation](#2.1). For comprehensive configuration options and provider setup, see [Configuration](#2.2). For hands-on examples and common workflows, see [Quick Start Guide](#2.3).

## Overview

r2ai consists of two plugins that integrate large language models into radare2:
- **r2ai**: Native C plugin with full feature set (auto mode, RAG, advanced tool calling) [src/r2ai.c:1-10]()
- **decai**: JavaScript plugin optimized for decompilation workflows [README.md:23-23]()

Both plugins share the same LLM integration layer and support multiple providers (OpenAI, Anthropic, Ollama, Gemini, etc.). You can install and use both plugins simultaneously, or choose the one that fits your workflow.

## Prerequisites

Before installing r2ai, ensure you have:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| radare2 | 6.0.4+ | Core reverse engineering framework [README.md:16-16]() |
| C compiler | GCC 9+, Clang 10+, MSVC 2019+ | Building native plugin (if from source) [src/meson.build:1-4]() |
| API key(s) | N/A | Access to LLM providers (OpenAI, Anthropic, etc.) [README.md:73-80]() |
| curl or libcurl | Any recent | HTTP communication [src/http.c:1-20]() |

For local model support (Ollama, LM Studio), no API keys are required, but you must have the model server running.

## Installation Methods

The recommended installation method is via `r2pm`, radare2's package manager:

```console
$ r2pm -Uci r2ai
$ r2pm -Uci decai
```

This command updates the package index (`-U`), cleans cached data (`-c`), and installs (`-i`) the package. The r2pm system handles platform-specific installation paths automatically.

### Installation Flow

Title: r2pm Installation Pipeline
```mermaid
flowchart TD
    User["User"] --> R2PM["r2pm -Uci r2ai"]
    R2PM --> Download["Download from GitHub"]
    Download --> Build["Build (Make or Meson)"]
    Build --> Install["Install to Plugin Directory"]
    
    Install --> PluginDir["~/.local/share/radare2/plugins/"]
    Install --> BinDir["~/.local/bin/"]
    
    PluginDir --> R2AI_SO["libr2ai.so/dll/dylib"]
    BinDir --> R2AI_EXE["r2ai executable"]
    
    R2AI_SO --> R2Load["radare2 loads plugin via r2plugin_init"]
    R2AI_EXE --> DirectUse["Direct CLI usage: main.c"]
    
    R2Load --> R2Shell["r2ai command available via r_cmd_add"]
```

**Alternative methods:**
- **Manual build**: Clone repository and run `make` or `meson` [Makefile:1-7](), [src/meson.build:83-92]()
- **From source**: Full control over build options and dependencies
- **Pre-built releases**: Download `.deb`, `.zip` artifacts from GitHub releases [.github/workflows/ci.yml:91-113]()

Sources: [README.md:59-66](), [Makefile:1-7](), [.github/workflows/ci.yml:91-113]()

## Configuration Setup

After installation, configure your LLM provider and API credentials. r2ai supports multiple methods for providing API keys:

### API Key Storage Locations

Title: API Key Resolution Logic
```mermaid
flowchart LR
    subgraph "API Key Sources"
        EnvVar["Environment Variable: OPENAI_API_KEY"]
        HomeFile["Config File: ~/.config/r2ai/apikeys.txt"]
    end
    
    subgraph "r2ai Plugin Logic"
        KeyLoader["apikeys.c: r2ai_get_apikeys()"]
        Provider["llm.c: r2ai_llmcall()"]
    end
    
    subgraph "LLM Services"
        OpenAI["openai.c: OpenAI API"]
        Anthropic["anthropic.c: Anthropic API"]
        Gemini["gemini.c: Gemini API"]
    end
    
    EnvVar --> KeyLoader
    HomeFile --> KeyLoader
    KeyLoader --> Provider
    
    Provider --> OpenAI
    Provider --> Anthropic
    Provider --> Gemini
```

### Supported Providers and Key Files

| Provider | Environment Variable | Key File | Source Implementation |
|----------|---------------------|----------|-----------------------|
| OpenAI | `OPENAI_API_KEY` | `~/.config/r2ai/apikeys.txt` | [src/openai.c]() |
| Anthropic | `ANTHROPIC_API_KEY` | `~/.config/r2ai/apikeys.txt` | [src/anthropic.c]() |
| Gemini | `GEMINI_API_KEY` | `~/.config/r2ai/apikeys.txt` | [src/gemini.c]() |

### Basic Configuration Commands

Set provider and model from within radare2 using the internal config system:

```console
[0x00000000]> r2ai -e api=anthropic
[0x00000000]> r2ai -e model=claude-3-7-sonnet-20250219
[0x00000000]> r2ai -e max_tokens=64000
```

Or save configuration permanently to `~/.radare2rc`:

```console
$ echo 'r2ai -e api=anthropic' >> ~/.radare2rc
$ echo 'r2ai -e model=claude-3-7-sonnet-20250219' >> ~/.radare2rc
```

The configuration system uses radare2's native `RConfig` API. See [Configuration](#2.2) for all available options.

Sources: [README.md:73-102](), [src/apikeys.c:1-20](), [src/r2ai.c:110-130]()

## First Usage

After installation and configuration, verify r2ai is working:

### Verification Steps

Title: Command Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant R2Core["r_core (radare2)"]
    participant R2AI["r2ai.c: r2ai_plugin_call"]
    participant LLM["llm.c: r2ai_llmcall"]
    
    User->>R2Core: r2ai "explain this"
    R2Core->>R2AI: Invoke command handler
    R2AI->>R2AI: Build R2AI_State
    R2AI->>LLM: Send prompt
    LLM-->>R2AI: JSON Response
    R2AI-->>R2Core: Markdown Output
    R2Core-->>User: Display response
```

### Basic Command Overview

The native r2ai plugin is invoked with the `r2ai` command in the radare2 shell:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `r2ai -h` | Show help | [src/r2ai.c:140-160]() |
| `r2ai [query]` | Direct query | [src/llm.c:r2ai_llmcall()]() |
| `r2ai -d` | Decompile function | [src/query.c:r2ai_cmd_q()]() |
| `r2ai -a [query]` | Auto mode (ReAct agent) | [src/auto.c:cmd_r2ai_a()]() |
| `r2ai -q` | List query prompts | [src/query.c:1-50]() |
| `r2ai -K` | Edit API keys | [src/apikeys.c:r2ai_edit_apikeys()]() |

### Example: First Query

```console
$ r2 /bin/ls
[0x00000000]> aa
[0x00000000]> s main
[0x00001234]> r2ai what does this function do?
```

This workflow:
1. Loads binary in radare2 (`r2 /bin/ls`)
2. Analyzes functions (`aa`)
3. Seeks to main function (`s main`)
4. Queries the LLM with context (`r2ai what does this function do?`)

Behind the scenes, [src/r2ai.c:r2ai_plugin_call()]() processes the command and sends it to the LLM via [src/llm.c:r2ai_llmcall()]().

Sources: [README.md:46-57](), [README.md:68-71](), [src/r2ai.c:140-160]()

## Plugin Loading Mechanism

Understanding how plugins are loaded helps troubleshoot installation issues:

```mermaid
flowchart TB
    R2Start["radare2 startup"]
    R2Start --> ScanDirs["Scan plugin directories"]
    
    ScanDirs --> UserDir["~/.local/share/radare2/plugins/"]
    
    UserDir --> FindSO["Find libr2ai.so/dll/dylib"]
    
    FindSO --> LoadLib["r_lib_open()"]
    LoadLib --> InitFunc["r2ai.c: r2_cmd_plugin_r2ai"]
    
    InitFunc --> RegCmd["Register 'r2ai' command"]
    
    RegCmd --> CmdHandler["r2ai_plugin_call() handler"]
```

The plugin registration happens in [src/r2ai.c](), which exports the `r_cmd_plugin_r2ai` structure to radare2.

Sources: [src/r2ai.c:180-200](), [src/meson.build:83-87]()

## Standalone CLI Usage

The r2ai executable can be used independently of radare2:

```console
$ r2ai -h
$ r2ai "explain how buffer overflows work"
$ r2ai -q prompts/explain.r2ai.txt
```

The standalone CLI is implemented in [src/main.c:1-30]() and provides a direct interface to the LLM logic without requiring an active radare2 session for general queries.

Sources: [README.md:71-71](), [src/main.c:1-30]()

## Choosing Between r2ai and decai

Both plugins offer complementary capabilities:

| Feature | r2ai (Native) | decai (JavaScript) |
|---------|---------------|-------------------|
| Implementation | C [src/r2ai.c]() | TypeScript/JS [decai/README.md]() |
| Auto mode | Full ReAct agent [src/auto.c]() | Simplified version |
| Vector database | Built-in RAG [src/vdb.c]() | Not available |
| Primary Focus | General AI assistance | Decompilation [README.md:23-23]() |

For details on decai, see [decai JavaScript Plugin](#4). For architectural comparison, see [Plugin Comparison: r2ai vs decai](#1.2).

Sources: [README.md:18-24](), [src/README.md:1-5]()

## Next Steps

After completing basic setup:

1. **Configure your environment**: See [Configuration](#2.2) for all available options
2. **Try example workflows**: See [Quick Start Guide](#2.3) for common tasks
3. **Explore auto mode**: See [Auto Mode and ReAct Agent](#3.3) for advanced agent capabilities
4. **Create custom prompts**: See [Prompt Template System](#6.2) for defining your own queries [prompts/README.md:1-30]()

Sources: [README.md:86-103](), [prompts/README.md:1-30]()

---

