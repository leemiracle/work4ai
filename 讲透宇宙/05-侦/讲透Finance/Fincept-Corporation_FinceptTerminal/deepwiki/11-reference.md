<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 11 Reference · fetched 2026-11-12 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/docs/DATAHUB_TOPICS.md](fincept-qt/docs/DATAHUB_TOPICS.md)
- [fincept-qt/src/screens/settings/VoiceConfigSection.h](fincept-qt/src/screens/settings/VoiceConfigSection.h)
- [fincept-qt/src/services/stt/SpeechService.cpp](fincept-qt/src/services/stt/SpeechService.cpp)

</details>



This page provides technical reference documentation for Fincept Terminal, covering configuration, system architecture mappings, legal information, and external resources. It serves as the primary technical directory for developers and system administrators.

## Technical Reference Overview

Fincept Terminal is a native C++20/Qt6 application that bridges high-performance system code with a flexible Python-based analytics layer. This section provides high-level summaries of the core reference topics.

*   **[Configuration Reference](#11.1)**: Comprehensive reference for `CMakePresets.json`, `CMakeLists.txt` options (e.g., `FINCEPT_ENABLE_LTO`, `FINCEPT_BUILD_INSTALLER`), `AppPaths`, and application settings.
*   **[DataHub Topic & Service Reference](#11.2)**: Complete reference listing of all DataHub topic patterns (e.g., `market:*`, `ws:*`, `news:*`, `econ:*`), their owning producers, TTL, and coalesce policies.
*   **[Screen & Widget Reference](#11.3)**: Reference documentation for all 40+ screens (`state_key` identifiers, `IStatefulScreen` interface), dashboard widget `type_ids`, and the `IGroupLinked` symbol-group linking interface.
*   **[License & Legal](#11.4)**: License information (AGPL-3.0 for open-source use, Commercial license for business use), copyright notices, and the Fincept Credits system.
*   **[Additional Resources](#11.5)**: Links to external resources, community channels, and translated READMEs (zh-CN, ko, hi, es, de, ja, fr).

## System Architecture Reference

### Code Entity Mapping: UI to Core
The following diagram maps the high-level UI components to their underlying C++ classes and routing logic, specifically highlighting the transition from the `main.cpp` entry point to stateful screen management.

**UI and Routing Entity Mapping**
```mermaid
graph TD
    subgraph "UI Space"
        main_win["MainWindow"]
        nav_bar["ToolBar / NavigationBar"]
        screen_stack["QStackedWidget (Screen Stack)"]
    end

    subgraph "Code Entity Space (C++)"
        app_main["main.cpp"]
        router["DockScreenRouter"]
        istate["IStatefulScreen"]
        factory["WidgetRegistry"]
    end

    subgraph "Persistence"
        session["SessionManager"]
        repo["SettingsRepository"]
    end

    app_main --> main_win
    main_win --> nav_bar
    nav_bar --> router
    router --> screen_stack
    screen_stack -.-> istate
    screen_stack -.-> factory
    istate --> session
    session --> repo
```
Sources: [README.md:42-45](), [fincept-qt/src/services/stt/SpeechService.cpp:16-28]()

### Bridging C++ Infrastructure to Python Analytics
Fincept Terminal uses a dual-environment Python strategy to execute financial models. This diagram maps the C++ service layer (such as `SpeechService` or `MarketDataService`) to the corresponding Python execution environment and communication protocol.

**C++ to Python Bridge Mapping**
```mermaid
graph LR
    subgraph "C++ Infrastructure"
        service["SpeechService / MarketDataService"]
        py_runner["PythonRunner (Singleton)"]
        proc_pool["QProcess (Separate Channels)"]
    end

    subgraph "Python Execution Space"
        venv1["venv-numpy1 (Standard)"]
        venv2["venv-numpy2 (Advanced/ML)"]
        script["scripts/voice/speech_to_text.py"]
    end

    subgraph "Data Interchange"
        stdout["JSON-Lines Protocol"]
        json_pipe["QJsonDocument"]
    end

    service --> py_runner
    py_runner --> proc_pool
    proc_pool --> venv1
    proc_pool --> venv2
    venv2 --> script
    script --> stdout
    stdout --> json_pipe
    json_pipe --> service
```
Sources: [fincept-qt/src/services/stt/SpeechService.cpp:4-14](), [fincept-qt/src/services/stt/SpeechService.cpp:54-62](), [fincept-qt/src/services/stt/SpeechService.cpp:113-119]()

## Core Reference Tables

### Build System Constants
The build system enforces strict versioning for the toolchain to ensure binary stability across Windows, Linux, and macOS.

| Component | Pinned Version | Reference |
|-----------|----------------|-----------|
| **Qt Framework** | 6.8.3 | [README.md:7]() |
| **C++ Standard** | C++20 | [README.md:6]() |
| **Python** | 3.11+ | [README.md:8]() |
| **Compiler (Clang)** | 18 (CI) | [.github/workflows/lint.yml:55-57]() |

Sources: [README.md:1-10](), [.github/workflows/lint.yml:41-58]()

### Dependency Integration Reference
Fincept Terminal integrates with over 100 data sources and service providers. The primary integrations are categorized below:

| Category | Key Libraries/APIs | Implementation |
|----------|--------------------|----------------|
| **Market Data** | yfinance, Polygon.io, AkShare | [README.md:54]() |
| **Economics** | FRED, DBnomics, IMF, World Bank | [fincept-qt/docs/DATAHUB_TOPICS.md:47-50]() |
| **Brokers** | IBKR, Alpaca, Zerodha, Kraken | [README.md:55]() |
| **AI/Agents** | OpenAI, Anthropic, Ollama, DeepSeek | [README.md:53]() |
| **Voice/STT** | Google, Deepgram | [fincept-qt/src/services/stt/SpeechService.cpp:4-8]() |

Sources: [README.md:50-59](), [fincept-qt/docs/DATAHUB_TOPICS.md:1-100](), [fincept-qt/src/services/stt/SpeechService.cpp:1-15]()

## License & Legal Reference

Fincept Terminal is dual-licensed to support both open-source development and commercial enterprise use.

*   **AGPL-3.0**: Free for personal use, individual learning, and open-source contribution. Requires sharing modifications if distributed. [LICENSE:26-31]()
*   **Fincept Commercial License**: Required for any business or internal company use, SaaS offerings, or commercial forks. [LICENSE:33-39](), [docs/COMMERCIAL_LICENSE.md:12-14]()
*   **Trademarks & Trade Dress**: "Fincept" and the visual identity (Obsidian theme, widget vocabulary) are protected trademarks. [LICENSE:75-98]()

For details, see [License & Legal](#11.4).

## Internationalization Reference

The project maintains translated documentation for global accessibility. These are managed via automated workflows.

| Language | Path |
|----------|------|
| **Chinese (Simplified)** | `docs/translations/README.zh-CN.md` |
| **Japanese** | `docs/translations/README.ja.md` |
| **Korean** | `docs/translations/README.ko.md` |
| **Spanish** | `docs/translations/README.es.md` |
| **German** | `docs/translations/README.de.md` |
| **French** | `docs/translations/README.fr.md` |
| **Hindi** | `docs/translations/README.hi.md` |

Sources: [.github/workflows/translate-readme.yml:68-74]()

---

