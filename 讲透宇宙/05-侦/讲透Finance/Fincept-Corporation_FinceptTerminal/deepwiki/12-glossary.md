<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build-cpp.yml](.github/workflows/build-cpp.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/ALPHA_ARENA.md](docs/ALPHA_ARENA.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/CMakeLists.txt](fincept-qt/CMakeLists.txt)
- [fincept-qt/docs/DATAHUB_TOPICS.md](fincept-qt/docs/DATAHUB_TOPICS.md)
- [fincept-qt/scripts/agents/finagent_core/core_agent.py](fincept-qt/scripts/agents/finagent_core/core_agent.py)
- [fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py](fincept-qt/scripts/agents/finagent_core/modules/workflow_module.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py](fincept-qt/scripts/agents/finagent_core/tests/test_core_agent_facade.py)
- [fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py](fincept-qt/scripts/agents/finagent_core/tests/test_team_workflow_registry.py)
- [fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py](fincept-qt/scripts/agents/finagent_core/tools/terminal_toolkit.py)
- [fincept-qt/src/app/TerminalShell.cpp](fincept-qt/src/app/TerminalShell.cpp)
- [fincept-qt/src/app/TerminalShell.h](fincept-qt/src/app/TerminalShell.h)
- [fincept-qt/src/app/main.cpp](fincept-qt/src/app/main.cpp)
- [fincept-qt/src/core/i18n/LanguageManager.cpp](fincept-qt/src/core/i18n/LanguageManager.cpp)
- [fincept-qt/src/python/PythonRunner.cpp](fincept-qt/src/python/PythonRunner.cpp)
- [fincept-qt/src/python/PythonRunner.h](fincept-qt/src/python/PythonRunner.h)
- [fincept-qt/src/python/PythonWorker.cpp](fincept-qt/src/python/PythonWorker.cpp)
- [fincept-qt/src/screens/about/AboutScreen.cpp](fincept-qt/src/screens/about/AboutScreen.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen.cpp)
- [fincept-qt/src/screens/ai_chat/AiChatScreen.h](fincept-qt/src/screens/ai_chat/AiChatScreen.h)
- [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp](fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp)
- [fincept-qt/src/screens/settings/VoiceConfigSection.h](fincept-qt/src/screens/settings/VoiceConfigSection.h)
- [fincept-qt/src/services/stt/SpeechService.cpp](fincept-qt/src/services/stt/SpeechService.cpp)
- [fincept-qt/translations/fincept_zh_TW.ts](fincept-qt/translations/fincept_zh_TW.ts)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used within the Fincept Terminal project. It is intended to help onboarding engineers navigate the intersection of C++20, Qt6, embedded Python, and financial engineering.

## 1. Core Architecture Terms

### DataHub
The centralized, thread-safe message bus for the entire application. It follows a Publisher/Subscriber (Pub/Sub) pattern where "Producers" publish data to specific "Topics" and "Consumers" subscribe to them.
*   **Topic**: A string identifier (e.g., `market:quote:AAPL`) used to route data.
*   **TopicPolicy**: A configuration object defining how the hub handles data for a specific topic, including Time-To-Live (TTL), minimum update intervals, and coalescing logic [fincept-qt/src/app/main.cpp:58-58]().
*   **Producer**: A service (e.g., `AlgoEngineProducer`) that registers with the hub to provide data for a specific topic family [fincept-qt/src/app/main.cpp:1-1]().

### PythonRunner
A singleton C++ class responsible for managing the lifecycle of external Python processes. It handles the "Dual Environment Strategy," routing tasks to either `venv-numpy1` or `venv-numpy2` based on library compatibility requirements [fincept-qt/src/python/PythonRunner.cpp:25-33](). It limits concurrent processes (default: 3) to prevent system exhaustion [fincept-qt/src/python/PythonRunner.h:81-83]().

### PythonWorker (Daemon)
A persistent background process that keeps `yfinance_data.py` running in `--daemon` mode. This avoids the overhead of spawning a new Python interpreter and importing heavy libraries (pandas/yfinance) for every market data request [fincept-qt/src/python/PythonWorker.cpp:176-178]().

### System Architecture Diagram
The following diagram bridges the high-level system concepts to the specific C++ classes and Python modules that implement them.

Title: Fincept Terminal System Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Message Bus"]
        B["Terminal Shell"]
        C["AI Brain"]
        D["Market Data Daemon"]
    end

    subgraph "Code Entity Space"
        A --> E["fincept::datahub::DataHub"]
        B --> F["fincept::TerminalShell"]
        C --> G["fincept::services::AgentService"]
        D --> H["fincept::python::PythonWorker"]
        
        G -.-> I["finagent_core.core_agent.CoreAgent"]
        E -.-> J["fincept::datahub::TopicPolicy"]
    end
    
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style I stroke-dasharray: 5 5
```
Sources: [fincept-qt/src/app/main.cpp:57-58](), [fincept-qt/src/app/TerminalShell.h:1-10](), [fincept-qt/src/services/agents/AgentService.h:1-20](), [fincept-qt/src/python/PythonWorker.h:1-20](), [fincept-qt/scripts/agents/finagent_core/core_agent.py:1-20]()

---

## 2. Python Integration & AI Agents

### finagent_core
The internal Python framework (built on the Agno library) that powers the terminal's AI capabilities. It provides the `CoreAgent` class, which handles the lifecycle of LLM interactions [fincept-qt/scripts/agents/finagent_core/core_agent.py:1-10]().

### Managed Credentials
A set of API keys (e.g., `ALPHA_VANTAGE_API_KEY`, `FRED_API_KEY`) stored in `SecureStorage`. The `PythonRunner` automatically injects these into the environment of any spawned Python subprocess [fincept-qt/src/python/PythonRunner.cpp:148-155]().

### Streaming Protocol
The communication pattern between Python scripts and C++. Agents output data with specific prefixes:
*   `TOKEN:`: Partial text for streaming UI.
*   `THINKING:`: Internal reasoning steps.
*   `DONE:`: Final structured JSON output.
The `AiChatScreen` parses these via the `StreamCallback` [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:165-184]().

### Agent Execution Flow
Title: C++ to Python Agent Execution
```mermaid
sequenceDiagram
    participant UI as AiChatScreen
    participant AS as AgentService (C++)
    participant PR as PythonRunner (C++)
    participant CA as CoreAgent (Python)

    UI->>AS: chat_streaming(text, history, ...)
    AS->>PR: build_python_env() (Injects Keys)
    AS->>PR: run("core_agent.py", args, on_line_cb)
    PR->>CA: QProcess::start()
    CA-->>PR: Stdout ("TOKEN: Hello")
    PR-->>UI: StreamCallback("Hello")
    CA-->>PR: Stdout ("DONE: {json}")
    PR-->>AS: Callback(PythonResult)
```
Sources: [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:165-184](), [fincept-qt/src/python/PythonRunner.cpp:157-165](), [fincept-qt/src/python/PythonRunner.h:28-31]()

---

## 3. Financial & Data Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OHLCV** | Open, High, Low, Close, Volume. Standard format for historical market data. | [README.md:54-54]() |
| **Greeks** | Delta, Gamma, Theta, Vega, Rho. Risk measures for derivatives pricing. | [README.md:52-52]() |
| **VaR / Sharpe** | Value at Risk and Sharpe Ratio. Standard portfolio risk/return metrics. | [README.md:52-52]() |
| **QuantLib** | A suite of 18 quantitative analysis modules for pricing and risk. | [README.md:56-56]() |
| **ADS** | Advanced Docking System. The library used for multi-window management. | [README.md:44-44]() |

---

## 4. Build & CI/CD Terminology

### Pinned Toolchain
The project enforces specific compiler versions in `CMakeLists.txt` to prevent "toolchain drift":
*   **MSVC**: 19.40+ (VS 2022 17.10) [fincept-qt/CMakeLists.txt:58-60]()
*   **GCC**: 12.3+ [fincept-qt/CMakeLists.txt:68-70]()
*   **Clang**: 15.0+ [fincept-qt/CMakeLists.txt:73-75]()
*   **Qt**: 6.8.3 [fincept-qt/CMakeLists.txt:36-36]()

### TLS Backend (OpenSSL)
Fincept Terminal forces the use of **OpenSSL** across all platforms (including macOS/Windows) to avoid instability in the native SecureTransport/Schannel backends during WebSocket closures [fincept-qt/src/app/main.cpp:150-160]().

### Build Artifacts
*   **QtIFW**: Qt Installer Framework, used to generate `.exe` and `.run` installers [.github/workflows/build-cpp.yml:25-25]().
*   **ccache / sccache**: Compiler caches integrated into the build system to speed up recompilation [fincept-qt/CMakeLists.txt:91-92]().

### Deployment & CI Logic
Title: Release Pipeline Mapping
```mermaid
graph LR
    subgraph "CI Workflows"
        W1["build-cpp.yml"]
        W2["lint.yml"]
        W3["translate-readme.yml"]
    end

    subgraph "Code Entities"
        W1 --> T1["cmake -B build"]
        W1 --> T2["ninja install"]
        W2 --> T3["clang-tidy / ruff"]
        W3 --> T4["translate-readme@main"]
    end

    subgraph "Platform Targets"
        T1 --> P1["Windows x64 (MSVC)"]
        T1 --> P2["Linux x64 (GCC 12)"]
        T1 --> P3["macOS ARM64 (Clang)"]
    end
```
Sources: [.github/workflows/build-cpp.yml:19-64](), [.github/workflows/translate-readme.yml:18-58](), [fincept-qt/CMakeLists.txt:68-75]()

---
**Sources:**
*   [README.md:42-60]()
*   [LICENSE:1-46]()
*   [fincept-qt/CMakeLists.txt:1-142]()
*   [fincept-qt/src/app/main.cpp:149-180]()
*   [fincept-qt/src/python/PythonRunner.cpp:137-165]()
*   [fincept-qt/src/python/PythonWorker.cpp:126-180]()
*   [fincept-qt/src/screens/ai_chat/AiChatScreen_Messaging.cpp:84-184]()
*   [.github/workflows/build-cpp.yml:1-65]()