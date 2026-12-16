<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 7 Configuration and Development · fetched 2026-11-16 -->

# Configuration and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cli-reference.md](doc/cli-reference.md)
- [doc/configuration.md](doc/configuration.md)
- [justfile](justfile)
- [pyproject.toml](pyproject.toml)
- [speakeasy/config.py](speakeasy/config.py)
- [speakeasy/windows/hammer.py](speakeasy/windows/hammer.py)
- [speakeasy/winenv/api/usermode/bcryptprimitives.py](speakeasy/winenv/api/usermode/bcryptprimitives.py)
- [speakeasy/winenv/api/usermode/sfc_os.py](speakeasy/winenv/api/usermode/sfc_os.py)
- [tests/test.json](tests/test.json)

</details>



This page documents the configuration system, development workflow, and testing infrastructure for Speakeasy. The framework is designed for extensibility, allowing researchers to tune the emulation environment via a comprehensive JSON-based configuration system or extend the engine's capabilities through Python-based API handlers and hooks.

## Configuration System Overview

Speakeasy uses a structured configuration system powered by **Pydantic** for validation and type safety. The configuration defines the entire emulated "world," including the OS version, file system layout, registry keys, network responses, and analysis flags.

For deep technical details on specific fields, see **[Configuration System](#7.1)**.

### Configuration Precedence and Flow

The active runtime configuration is built following a strict precedence order to allow flexible overrides during analysis.

```mermaid
flowchart TD
    Default["1. Built-in Defaults<br/>(speakeasy/config.py)"]
    Overlay["2. JSON Overlay<br/>(--config file.json)"]
    CLI["3. CLI Overrides<br/>(--timeout, --env, etc.)"]
    Validate["Pydantic Validation<br/>(SpeakeasyConfig.model_validate)"]
    Final["Runtime Config Object"]

    Default --> Merge1["Merge Mappings<br/>Replace Lists"]
    Overlay --> Merge1
    Merge1 --> Merge2["Apply CLI Flags"]
    CLI --> Merge2
    Merge2 --> Validate
    Validate --> Final
```

**Sources:** [speakeasy/config.py:8-161](), [doc/cli-reference.md:93-104]()

### Key Configuration Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Analysis Flags** | `analysis` | Toggle `memory_tracing`, `coverage`, and `strings` extraction [speakeasy/config.py:16](). |
| **OS Version** | `os_ver` | Define `major`, `minor`, and `build` (e.g., 6.1.7601 for Win7) [speakeasy/config.py:19](). |
| **Filesystem** | `filesystem` | Map emulated paths to host files or synthetic `byte_fill` data [speakeasy/config.py:62-83](). |
| **Registry** | `registry` | Pre-populate keys and values (e.g., `REG_SZ`, `REG_DWORD`) [speakeasy/config.py:84-106](). |
| **Network** | `network` | Define DNS mappings, HTTP responses, and virtual adapters [speakeasy/config.py:107-141](). |
| **Anti-Hammer** | `api_hammering` | Mitigate infinite loops by patching high-frequency API calls [speakeasy/config.py:35](). |

**Sources:** [speakeasy/config.py:8-161](), [doc/configuration.md:1-224]()

---

## Development and Extension

Speakeasy is built with a modular architecture that encourages adding support for new Windows APIs and kernel features.

### CLI Usage and Extension points

The primary entry point for users is the `speakeasy` command, defined in `speakeasy.cli:main` [pyproject.toml:45](). Developers can extend the framework by:
- **Adding API Handlers**: Implementing new classes inheriting from `ApiHandler` (e.g., in `speakeasy/winenv/api/usermode/`) [speakeasy/winenv/api/usermode/bcryptprimitives.py:6-16]().
- **Custom Hooks**: Using the `@apihook` decorator to intercept calls [speakeasy/winenv/api/usermode/bcryptprimitives.py:21]().
- **GDB Integration**: Using the `--gdb` flag to debug emulation in real-time via `udbserver` [doc/cli-reference.md:37]().

For details on flags and library usage, see **[CLI Usage and Extension](#7.2)**.

### API Hammering Mitigation

A unique development feature is the `ApiHammer` class, which detects anti-emulation loops. It monitors API call frequency and can dynamically patch the emulated memory to bypass "hammering" checks.

```mermaid
sequenceDiagram
    participant E as Emulator
    participant H as ApiHammer
    participant M as Memory
    E->>H: handle_import_func(api_name)
    H->>H: Increment api_stats[key]
    alt count > threshold
        H->>E: get_ret_address()
        H->>E: get_disasm(eip)
        H->>M: mem_write(patch_bytes)
        Note over H,M: Patches 'call' with 'xor eax, eax; ret'
    end
```

**Sources:** [speakeasy/windows/hammer.py:29-73](), [speakeasy/windows/hammer.py:77-110]()

---

## Testing Infrastructure

Speakeasy maintains high reliability through an extensive test suite managed by `pytest`.

### Test Categories
- **Unit Tests**: Validate individual components like the `MemoryManager` or `Config` parser.
- **Integration Tests**: Emulate actual Windows binaries and verify the resulting JSON report.
- **PMA Samples**: Tests specifically targeting samples from the "Practical Malware Analysis" book [justfile:21]().
- **Kernel Drivers**: Validation of WDM/WDF driver loading and IRP dispatch.

### CI/CD and Linting
The project uses `ruff` for linting and `mypy` for static type checking [pyproject.toml:60-108](). A `justfile` is provided to streamline these tasks for developers.

| Command | Action |
| :--- | :--- |
| `just lint` | Runs `ruff` format and check [justfile:15](). |
| `just test` | Executes the full `pytest` suite [justfile:17-18](). |
| `just test-pma` | Runs only the Practical Malware Analysis integration tests [justfile:20-22](). |

For details on the test environment, see **[Testing Infrastructure](#7.3)**.

**Sources:** [pyproject.toml:31-38](), [justfile:1-22]()

---

