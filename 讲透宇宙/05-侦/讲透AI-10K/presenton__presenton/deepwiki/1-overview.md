<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [VISION.md](VISION.md)

</details>



## Purpose and Scope

Presenton is an open-source, AI-powered presentation generation platform and API. It serves as a self-hosted, private-by-default alternative to SaaS platforms like Gamma, Beautiful.ai, or Decktopus. The project aims to provide a robust infrastructure for AI-native visual workflows, allowing users to transform natural language prompts or existing documents into structured, professionally designed presentations while maintaining full control over their data and model selection.

**Sources:** [README.md:18-35](), [VISION.md:3-18]()

## What is Presenton

Presenton is a multi-platform application available as a **Docker container** for web/server deployment and an **Electron desktop app** for Windows, macOS, and Linux. It operates on a "Bring Your Own Key" (BYOK) model or utilizes local models via **Ollama** for maximum privacy.

The system is built on three primary pillars:
1.  **Model Agnosticism**: Support for OpenAI, Anthropic, Google Gemini, Vertex AI, Azure OpenAI, and local models.
2.  **Privacy**: Capability to run entirely offline or within private networks using local LLMs.
3.  **Extensibility**: A template system based on HTML and Tailwind CSS that allows for custom designs and layouts.

**Sources:** [README.md:22-32](), [README.md:111-130](), [VISION.md:9-13]()

## Key Capabilities

| Capability | Description | Implementation Detail |
| :--- | :--- | :--- |
| **Multi-Provider AI** | Mix and match text and image generation providers. | `LLMClient` and `ImageGenerationService` [start.js:68-87](), [electron/servers/fastapi/services/image_generation_service.py:34-58]() |
| **Document Processing** | Generate slides from PDF, DOCX, and PPTX files. | Integrated via `docling` and `pdfplumber` [Dockerfile:31-34]() |
| **Live Editor** | Real-time rich text editing and AI-assisted slide modification. | Next.js + Tiptap + Redux [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:4-21]() |
| **Export Engine** | High-fidelity export to editable PPTX and PDF formats. | `python-pptx` and Puppeteer [Dockerfile:7-9](), [README.md:116-116]() |
| **Agentic Integration** | Built-in Model Context Protocol (MCP) server. | `fastmcp` bridge for external AI agents [start.js:137-145]() |
| **Memory System** | Long-term context for chat and generation. | `mem0` integration for personalized generation [README.md:15-16]() |

**Sources:** [README.md:111-130](), [Dockerfile:31-34](), [start.js:137-145]()

## System Architecture

### Orchestration and Service Layer

Presenton uses a single-container architecture (or unified Electron process) where multiple services are managed by a Node.js orchestrator (`start.js`).

```mermaid
graph TB
    subgraph Host["Docker Container / Electron Host"]
        Nginx["Nginx Reverse Proxy (Port 80/5000)"]
        Orchestrator["start.js (Orchestrator)"]
        
        subgraph Processes["Managed Service Layer"]
            FastAPI["FastAPI Backend (Port 8000)"]
            NextJS["Next.js Frontend (Port 3000)"]
            MCPServer["mcp_server.py (Port 8001)"]
            Ollama["Ollama Local LLM (Port 11434)"]
        end
    end
    
    subgraph Persistence["Data & State"]
        AppData["/app_data (Volume)"]
        UserConfig["user_config.json"]
        SQLite["SQLite DB"]
        Chroma["ChromaDB (Vector Store)"]
    end
    
    subgraph External["External AI APIs"]
        LLMs["OpenAI / Anthropic / Gemini"]
        Images["DALL-E / Pexels / Pixabay"]
    end

    User["User Browser / Desktop UI"] --> Nginx
    Nginx -->|"/api/v1/*"| FastAPI
    Nginx -->|"/"| NextJS
    Nginx -->|"/mcp/*"| MCPServer
    
    Orchestrator --> FastAPI
    Orchestrator --> NextJS
    Orchestrator --> MCPServer
    
    FastAPI --> AppData
    FastAPI --> UserConfig
    FastAPI --> SQLite
    FastAPI --> Chroma
    FastAPI -.-> LLMs
    FastAPI -.-> Images
```

**Container Architecture Diagram**

The `start.js` script is responsible for environment variable mapping, health checks, and service lifecycle management. It prioritizes configurations found in `user_config.json` over standard environment variables to allow UI-driven updates.

**Sources:** [start.js:11-21](), [start.js:61-114](), [Dockerfile:51-62](), [docker-compose.yml:12-13]()

### LLM & Image Provider Routing

The system bridges natural language requests to code entities through a standardized provider abstraction layer, allowing for dynamic provider switching.

```mermaid
graph LR
    subgraph Frontend["Frontend Entities"]
        Prompt["Prompt Input"]
        Settings["SettingsUI.tsx"]
    end

    subgraph Backend["Backend Logic"]
        LLMClient["LLMClient (LLM Router)"]
        ImgService["ImageGenerationService"]
        
        subgraph SDKs["Provider SDKs"]
            OpenAISDK["openai"]
            GenAISDK["google.genai"]
            AnthropicSDK["anthropic"]
            OllamaAPI["Ollama HTTP"]
        end
    end

    Prompt --> LLMClient
    Settings --> LLMClient
    LLMClient --> OpenAISDK
    LLMClient --> GenAISDK
    LLMClient --> AnthropicSDK
    LLMClient --> OllamaAPI
    
    ImgService --> OpenAISDK
    ImgService --> GenAISDK
```

**Provider Routing Diagram**

The `ImageGenerationService` orchestrates visual asset creation using strategies defined in `image_provider.py`, supporting both AI-generated imagery (DALL-E 3, Gemini) and stock photography (Pexels, Pixabay).

**Sources:** [start.js:72-111](), [electron/servers/fastapi/services/image_generation_service.py:34-58](), [electron/servers/fastapi/services/image_generation_service.py:124-173]()

## Core Components

### Backend (FastAPI)
The core engine responsible for the generation pipeline, document extraction, and asset management.
- **`server.py`**: Main entry point for REST API endpoints. [start.js:117-125]()
- **`mcp_server.py`**: Implements the Model Context Protocol, exposing tools like `generate_presentation` and `export_pptx` to external agents. [start.js:137-145]()
- **`ImageGenerationService`**: A centralized service for handling multi-provider image requests. [electron/servers/fastapi/services/image_generation_service.py:40-58]()

**Sources:** [start.js:117-150](), [electron/servers/fastapi/services/image_generation_service.py:34-40]()

### Frontend (Next.js)
A React-based interface for interactive presentation design.
- **Redux State Management**: Uses the `presentationGeneration` slice to synchronize slide data across the editor and sidebars. [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:46-50]()
- **Interactive SidePanel**: Manages slide hierarchy and navigation using `@dnd-kit`. [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:126-151]()
- **Telemetry**: Optional anonymous usage tracking via Mixpanel, controllable via `DISABLE_ANONYMOUS_TRACKING`. [servers/nextjs/utils/mixpanel.ts:112-126]()

**Sources:** [servers/nextjs/utils/mixpanel.ts:3-54](), [electron/servers/nextjs/app/(presentation-generator)/presentation/components/SidePanel.tsx:35-62]()

### Deployment & Configuration
- **Persistent Storage**: All user data, including presentations and configurations, are stored in the `/app_data` directory. [README.md:195-198]()
- **Runtime Configuration**: The `user_config.json` file allows for dynamic updates to API keys and model selections without restarting the container. [start.js:61-114]()

**Sources:** [start.js:23-29](), [docker-compose.yml:14-38]()

## Next Steps

To begin using or developing for Presenton, refer to the following guides:

*   **[Installation](2.1)**: Detailed steps for Docker and GPU setup.
*   **[Configuration](2.2)**: Comprehensive guide to environment variables and provider setup.
*   **[Creating Your First Presentation](2.3)**: A step-by-step walkthrough of the generation process.
*   **[Architecture](3)**: Deep dive into the internal service relationships and data flow.

---

