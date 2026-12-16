<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terminology, abbreviations, and domain concepts used throughout the **Qwen-MM-Plugins** project. It serves as a technical reference for onboarding engineers to understand the relationship between high-level agent concepts and their underlying implementation in the Python source code.

## Core Architectural Terms

### Agent Skill
A high-level definition of a capability provided to an AI agent (e.g., Claude Code, Qwen Code). A skill consists of a `SKILL.md` file containing system prompts that explain to the model *when* and *how* to use specific tools, along with a `references/` directory for examples [src/capabilities/core/skill/SKILL.md:1-5](). Skills are the "brain" that orchestrates the "hands" (MCP Tools).

### MCP Server (Model Context Protocol)
A standardized server implementation that exposes executable functions (tools) to an AI agent. In this repository, each capability typically contains a Python package that implements an MCP server using the `mcp_framework.py` [src/mcp_framework.py:1-10](). These servers communicate via standard input/output (stdio) using JSON-RPC [AGENTS.md:37-38]().

### Harness
The client application or environment that hosts the AI agent and consumes the plugins. Supported harnesses include **Claude Code**, **Codex**, **Qwen Code**, **Gemini CLI**, and **OpenClaw** [.claude-plugin/marketplace.json:1-37]().

### Capability
A modular unit of functionality located under `src/capabilities/<name>/`. A capability is the packageable combination of an **Agent Skill** and/or an **MCP Server** [AGENTS.md:7-8]().

---

## Domain Concepts & Logic

### Dynamic-Resolution Reading
A vision processing technique where images, video frames, and documents are automatically scaled to the vision-language (VL) model's patch grid. This ensures that fine details in high-resolution assets (like 4K screenshots) and small thumbnails are both preserved without manual resizing [README.md:101-104]().

### Hierarchical Graph Memory
A four-level data structure used by `qwen-mm-plugins-video-memory` to enable QA over long videos. The hierarchy consists of:
1.  **Root**: The entire video.
2.  **SuperEvent**: High-level segments.
3.  **MacroEvent**: Mid-level event clusters.
4.  **Subgraph**: Detailed temporal nodes.
Implementation is found in `schema.py` [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:1-20]() and managed by the `MemoryToolkit` [src/capabilities/video-memory/qwen_mm_plugins_video_memory/toolkit.py:1-15]().

### Thin-Client MCP
A design pattern used for **Blender** and **FreeCAD** where the MCP server acts as a lightweight proxy. It sends commands (often Python code) via RPC (XML-RPC or custom sockets) to a "live" instance of the software running a dedicated addon [src/capabilities/blender/SKILL.md:1-10](), [src/capabilities/freecad/SKILL.md:1-10]().

---

## Code Entity Mapping

### Natural Language Space to Code Entity Space: Core Vision
The following diagram maps user-facing vision capabilities to the specific Python modules and functions that implement them.

**Vision Capability Mapping**
```mermaid
graph TD
    subgraph "Natural Language / User Request"
        UserReq["'Read this image/video'"]
        OCRReq["'Extract text from image'"]
        GroundReq["'Draw boxes around cars'"]
    end

    subgraph "Code Entity Space (qwen-mm-plugins-core)"
        UserReq --> ReaderFunc["read_image() / read_video()"]
        OCRReq --> OCRTool["apis/ocr.py"]
        GroundReq --> GroundTool["apis/grounding.py"]
        
        ReaderFunc --> ImgMod["readers/image.py"]
        ReaderFunc --> VidMod["readers/video.py"]
        
        OCRTool --> DashScope["shared/api_dashscope.py"]
        GroundTool --> OpenAICompat["shared/api_openai.py"]
    end
```
**Sources:** [AGENTS.md:50-59](), [src/capabilities/core/qwen_mm_plugins_core/__init__.py:1-20]()

### Natural Language Space to Code Entity Space: Framework Execution
The following diagram illustrates how a "Tool" defined in a capability is registered and executed by the shared framework.

**MCP Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language / Agent Intent"
        AgentIntent["Agent decides to call 'execute_blender_code'"]
    end

    subgraph "Code Entity Space (Framework & Capability)"
        AgentIntent --> JSONRPC["JSON-RPC via stdio"]
        JSONRPC --> RunMain["mcp_framework.run_main()"]
        RunMain --> FastMCP["FastMCP Server Instance"]
        
        subgraph "Capability Registration"
            Registry["mcp_framework.build_registry()"]
            ToolDict["TOOL = {...} dictionary"]
            HandleFunc["handle() function"]
        end
        
        FastMCP --> HandleFunc
        HandleFunc --> Logic["Capability Logic (e.g., blender/loader.py)"]
    end
```
**Sources:** [src/mcp_framework.py:15-40](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:5-15](), [AGENTS.md:81-82]()

---

## Technical Terms Table

| Term | Implementation / Code Pointer | Description |
| :--- | :--- | :--- |
| **TOOL Registry** | `build_registry()` in [src/mcp_framework.py:15-30]() | The mechanism that scans a capability package for `TOOL` dictionaries and `handle` functions to expose them as MCP tools. |
| **SYSTEM_DEPS** | `SYSTEM_DEPS` list in `__init__.py` | A declaration of non-Python system requirements (e.g., `ffmpeg`, `blender`) used by `--check-system` diagnostics [src/mcp_framework.py:80-90](). |
| **Shared Library** | `src/shared/` | Reusable utilities for API clients (`api_dashscope.py`), environment management (`env.py`), and media processing (`video.py`) [AGENTS.md:80](). |
| **Harness Config** | `~/.qwen-mm-plugins/config` | A shared JSON/TOML file used to store API keys and global settings across different agent environments [README.md:92-94](). |
| **Lazy Import** | Used in `handle()` functions | The practice of importing heavy dependencies (like `torch` or `cv2`) only inside the tool execution function to keep server startup fast [CONTRIBUTING.md:28-29](). |
| **OSS Transport** | `oss.py` in `core` | Logic for handling media storage and retrieval, distinguishing between local file paths and base64-encoded data [AGENTS.md:55](). |

**Sources:** [src/mcp_framework.py:1-100](), [AGENTS.md:1-85](), [README.md:1-120](), [CONTRIBUTING.md:1-56]()