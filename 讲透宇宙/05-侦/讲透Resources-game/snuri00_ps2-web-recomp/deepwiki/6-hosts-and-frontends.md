<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 6 Hosts and Frontends · fetched 2026-11-16 -->

# Hosts and Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/main.cpp](host/main.cpp)
- [host/web.cpp](host/web.cpp)
- [scripts/serve.py](scripts/serve.py)

</details>



## Purpose and Scope

The `ps2-web-recomp` runtime can be embedded into multiple host environments, allowing the statically recompiled PlayStation 2 system to execute natively as a desktop application or within a modern web browser via WebAssembly and WebGPU. 

This page provides a high-level overview of the host and frontend layers. For detailed information, see the child pages:
- [Native Runner (ps2run)](#6.1)
- [Web Frontend (ps2web + shell.html)](#6.2)

```mermaid
graph TD
    subgraph "Hosts and Frontends"
        A["host/main.cpp"] -->|"Native CLI & SDL2"| C["ps2::run"]
        B["host/web.cpp"] -->|"Emscripten & WebGPU"| C
    end
    subgraph "Server Infrastructure"
        D["scripts/serve.py"] -->|"COOP/COEP & Range Requests"| B
    end
```
Sources: [host/main.cpp:1-166](), [host/web.cpp:1-512](), [scripts/serve.py:1-229]()

---

## 6.1 Native Runner (`ps2run`)

The native runner provides a command-line interface (`ps2run`) for executing recompiled ELFs on desktop operating systems. It handles initialization, CLI parameter parsing (such as disc images, memory cards, frame counts, and debugging flags), and optional SDL2 windowing and input handling.

For details, see [Native Runner (ps2run)](#6.1).

Sources: [host/main.cpp:24-116]()

---

## 6.2 Web Frontend (`ps2web + shell.html`)

The web frontend compiles the runtime into WebAssembly using Emscripten. It bridges browser APIs with the hardware emulation subsystems, providing WebGPU-accelerated rendering (`host/web.cpp`), asynchronous disc streaming via HTTP range requests, audio output via AudioWorklets, and multiplayer coordination servers (`scripts/serve.py`).

For details, see [Web Frontend (ps2web + shell.html)](#6.2).

Sources: [host/web.cpp:25-116](), [scripts/serve.py:54-81]()

---

