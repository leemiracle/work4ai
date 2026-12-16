<!-- source: DeepWiki mcp.deepwiki.com · repo memovai/mimiclaw · page 9 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/TODO.md](docs/TODO.md)

</details>



This guide provides essential information for developers who want to extend MimiClaw's functionality, add new features, or contribute to the project. It covers development environment setup, code organization principles, common workflows, and best practices for working with the ESP32-S3 embedded platform.

**Scope**: This page provides a high-level overview of development concepts. For detailed information on specific topics, see:
- [Project Structure](#9.1) — Map out directory layout, main components, CMakeLists organization, and module responsibilities.
- [Build System](#9.2) — Explain ESP-IDF build system, `idf_component.yml`, dependencies, generated headers, and build artifacts.
- [Adding New Tools](#9.3) — Guide for implementing new tools: `tool_web_search` as example, registration, JSON protocol, and execution pattern.
- [Debugging and Diagnostics](#9.4) — Document debugging techniques: serial monitor, `heap_info`, `session_list`, memory inspection, and USB port troubleshooting.
- [Contributing](#9.5) — Explain contribution process, code style, Git workflow, and project conventions.

## Development Environment Prerequisites

MimiClaw requires the following development tools and dependencies:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| ESP-IDF | 5.5.0 | Espressif IoT Development Framework [docs/ARCHITECTURE.md:3]() |
| Python | 3.10+ | ESP-IDF toolchain support |
| CMake | 3.16+ | Build system |
| Ninja | 1.10+ | Build tool |
| Git | 2.34+ | Version control |
| GCC (Xtensa) | (bundled) | Cross-compiler for ESP32-S3 |

**Hardware Requirements**:
- ESP32-S3 development board with **16 MB Flash** and **8 MB PSRAM** [docs/ARCHITECTURE.md:3]().
- USB Type-C cable for flashing (USB/JTAG port).
- Optional: Second USB cable for serial CLI access (UART/COM port).

**Initial setup**:
```bash
git clone https://github.com/memovai/mimiclaw.git
cd mimiclaw
# Setup secrets before building
cp main/mimi_secrets.h.example main/mimi_secrets.h
idf.py set-target esp32s3
```

Sources: [docs/ARCHITECTURE.md:1-5](), [docs/ARCHITECTURE.md:99-101](), [docs/TODO.md:107-110]()

## Code Organization Principles

MimiClaw follows a modular component architecture where each major subsystem is organized as a logical module within the `main` component.

### Component-Based Architecture

**Main Component Structure (`main/` directory)**

```mermaid
graph TB
    subgraph "main/ (Single ESP-IDF Component)"
        ["mimi.c"] -- "app_main()" --> ["bus/"]
        ["mimi_config.h"] -- "Constants" --> ["mimi.c"]
        ["mimi_secrets.h"] -- "Secrets" --> ["mimi.c"]
        
        subgraph ["bus/"]
            ["message_bus.c"] -- "mimi_msg_t Queue" --> ["agent/"]
        end
        
        subgraph ["agent/"]
            ["agent_loop.c"] -- "ReAct Loop Task" --> ["llm/"]
            ["context_builder.c"] -- "System Prompt" --> ["agent_loop.c"]
        end
        
        subgraph ["tools/"]
            ["tool_registry.c"] -- "Dispatch API" --> ["tool_web_search.c"]
            ["tool_web_search.c"] -- "Brave Search" --> ["proxy/"]
        end
        
        subgraph ["memory/"]
            ["memory_store.c"] -- "MEMORY.md Ops" --> ["agent/"]
            ["session_mgr.c"] -- "JSONL Sessions" --> ["agent/"]
        end
    end
    
    ["agent_loop.c"] --> ["tool_registry.c"]
    ["agent_loop.c"] --> ["context_builder.c"]
```

**Organizational principles**:
1. **Single Component Model**: All source files reside under `main/`, registered in `main/CMakeLists.txt` [docs/ARCHITECTURE.md:97-152]().
2. **Logical Subdirectories**: Functional areas are separated into subdirectories like `bus/`, `agent/`, `tools/`, and `memory/` [docs/ARCHITECTURE.md:103-152]().
3. **Initialization Order**: Sequential initialization in `app_main()` within `mimi.c` [docs/ARCHITECTURE.md:98]().

Sources: [docs/ARCHITECTURE.md:94-152]()

## Key Abstractions and Interfaces

### Message Bus Interface

The message bus is the central nervous system of MimiClaw, using FreeRTOS queues to decouple I/O from AI processing.

**Message Bus Architecture (`main/bus/message_bus.c`)**

```mermaid
graph LR
    subgraph "Producers (Core 0)"
        ["telegram_bot.c"] -- "Long Polling" --> ["inbound_queue"]
        ["serial_cli.c"] -- "REPL" --> ["inbound_queue"]
    end
    
    subgraph "message_bus.c"
        ["inbound_queue"] -- "mimi_msg_t" --> ["agent_loop_task"]
        ["outbound_queue"] -- "mimi_msg_t" --> ["Outbound Dispatch"]
    end
    
    subgraph "Consumers (Core 1)"
        ["agent_loop_task"] -- "ReAct Loop" --> ["outbound_queue"]
    end
    
    ["Outbound Dispatch"] -- "dispatch" --> ["telegram_bot.c"]
    ["Outbound Dispatch"] -- "dispatch" --> ["ws_server.c"]
```

**Message Structure (`mimi_msg_t`)**:
Defined in `main/bus/message_bus.h`, it contains the `channel`, `chat_id`, and `content` pointer [docs/ARCHITECTURE.md:104-105]().

Sources: [docs/ARCHITECTURE.md:67-90](), [docs/ARCHITECTURE.md:103-106]()

### Tool Registry Interface

The tool system allows the LLM to interact with the physical world and external APIs via a standardized registration pattern.

**Tool Execution Flow**

```mermaid
graph TB
    subgraph "Agent (Core 1)"
        ["llm_proxy.c"] -- "tool_use parsing" --> ["agent_loop.c"]
        ["agent_loop.c"] -- "ReAct iteration" --> ["tool_registry_execute"]
    end
    
    subgraph "tool_registry.c"
        ["tool_registry_execute"] -- "dispatch" --> ["Implementations"]
    end
    
    subgraph "Implementations"
        ["tool_web_search.c"]
        ["tool_cron.c"]
    end
```

**Registration**: Tools are registered in `tool_registry.c` and dispatched by name [docs/ARCHITECTURE.md:126-127]().
**Implementation**: Each tool takes a `cJSON` input and returns a `cJSON` result [docs/ARCHITECTURE.md:125-130]().

Sources: [docs/ARCHITECTURE.md:125-130](), [docs/TODO.md:19-21]()

## Development Workflow

### Build and Flash Cycle

MimiClaw utilizes the standard ESP-IDF `idf.py` workflow.

1. **Edit**: Modify code or update `mimi_secrets.h` [docs/TODO.md:107-110]().
2. **Build**: `idf.py build`.
3. **Flash**: `idf.py flash` (Use the USB/JTAG port).
4. **Monitor**: `idf.py monitor` to view `ESP_LOG` output.

**Task Layout**:
MimiClaw pins I/O tasks to Core 0 and the AI Agent to Core 1 to ensure networking does not starve the LLM processing [docs/ARCHITECTURE.md:156-167]().

| Task | Core | Priority | Description |
|------|------|----------|-------------|
| `tg_poll` | 0 | 5 | Telegram long polling [docs/ARCHITECTURE.md:160]() |
| `agent_loop` | 1 | 6 | ReAct loop + Claude API [docs/ARCHITECTURE.md:161]() |
| `serial_cli` | 0 | 3 | USB serial console [docs/ARCHITECTURE.md:163]() |

Sources: [docs/ARCHITECTURE.md:156-167]()

## Debugging and Diagnostics

### Serial CLI
The `serial_cli.c` module provides a REPL for runtime inspection [docs/ARCHITECTURE.md:147]().

- **Memory**: `heap_info` to check DRAM/PSRAM [docs/ARCHITECTURE.md:171-180]().
- **Sessions**: `session_list` to view active chat histories [docs/ARCHITECTURE.md:53]().
- **Config**: CLI commands to set NVS overrides for API keys and WiFi [docs/TODO.md:108-110]().

### Logging
Use `ESP_LOGI`, `ESP_LOGW`, and `ESP_LOGE` extensively. Log levels can be adjusted via `menuconfig` or at runtime for specific tags.

Sources: [docs/ARCHITECTURE.md:145-148](), [docs/TODO.md:107-110]()

## Next Steps

- **Understand project structure**: Review [Project Structure](#9.1) for detailed directory layout.
- **Explore build configuration**: See [Build System](#9.2) for CMake and dependency details.
- **Add a tool**: Follow [Adding New Tools](#9.3) to implement your first tool.
- **Debug an issue**: Consult [Debugging and Diagnostics](#9.4) for troubleshooting.
- **Contribute code**: Read [Contributing](#9.5) for submission guidelines.

---

