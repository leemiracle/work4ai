<!-- source: DeepWiki mcp.deepwiki.com · repo ChromeDevTools/chrome-devtools-mcp · page 5 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [src/config/browser-options.ts](src/config/browser-options.ts)
- [src/config/category-options.ts](src/config/category-options.ts)
- [src/config/mcp-options.ts](src/config/mcp-options.ts)
- [src/telemetry/flag_usage_metrics.json](src/telemetry/flag_usage_metrics.json)
- [tests/cli.test.ts](tests/cli.test.ts)

</details>



The configuration system in `chrome-devtools-mcp` is responsible for collecting, parsing, and validating options from command-line arguments, configuration files, and environment variables. It orchestrates browser connection parameters, feature toggles, security boundaries, and telemetry options before initializing the MCP server and its underlying components.

This is a parent section. For deep technical details, refer to the child pages:
- **Configuration Architecture** — [Configuration Architecture](#5.1): Internals of `src/config`, option composition, precedence (`ConfigParser`, `ConfigLocator`), conflict resolution, and `--viaCli` defaults.
- **Flag Reference** — [Flag Reference](#5.2): Complete reference of all CLI flags categorized by connection, launch, categories, filesystem roots, and URL patterns.
- **Security Model: Filesystem Roots and Network Blocking** — [Security Model: Filesystem Roots and Network Blocking](#5.3): Workspace negotiation, path validation, symlink protection, and allowed/blocked URL patterns.

---

## 5.1 Configuration Architecture

The configuration subsystem aggregates disparate option sets—specifically `browserOptions` [src/config/browser-options.ts:9-123](), `getCategoryOptions()` [src/config/category-options.ts:82-90](), `puppeteerOptions`, and `toolOptions`—into a unified schema known as `mcpOptions` [src/config/mcp-options.ts:18-22](). The `ConfigParser` class parses raw arguments, applies environmental overrides, enforces parsing precedence (`CLI > config file > env > defaults`), and handles option conflicts via rules like `CONFLICTING_ARGS` and `IMPLICATIONS`.

For a detailed breakdown of option composition, precedence resolution, and `getCliOptions`, see [Configuration Architecture](#5.1).

**Diagram: Configuration Composition and Parsing**
```mermaid
graph TB
    subgraph "Code Entity Space"
        A["mcpOptions<br/>src/config/mcp-options.ts:18"]
        B["getCategoryOptions()<br/>src/config/category-options.ts:82"]
        C["browserOptions<br/>src/config/browser-options.ts:9"]
        D["ConfigParser<br/>src/config/ConfigParser.ts"]
        E["ConfigLocator<br/>src/config/ConfigLocator.ts"]
        F["parseConfig()<br/>tests/cli.test.ts:20"]
    end
    
    B -->|"composed into"| A
    C -->|"composed into"| A
    A -->|"parsed by"| D
    E -->|"locates config file"| D
    F -->|"invokes"| D
```
**Sources:** [src/config/mcp-options.ts:18-22](), [src/config/category-options.ts:82-90](), [src/config/browser-options.ts:9-123](), [tests/cli.test.ts:20-27]()

---

## 5.2 Flag Reference

All command-line flags accepted by the server are declared in the option modules under `src/config/` and mirror the documentation found in `docs/configuration.md`. These flags are grouped logically into connection strategies (e.g., `--autoConnect`, `--browserUrl`, `--wsEndpoint`), browser launch parameters (`--headless`, `--channel`, `--userDataDir`, `--viewport`), tool category toggles (`--categoryInput`, `--categoryNavigation`, `--categoryMemory`), and experimental features (`--experimentalVision`, `--slim`, `--viaCli`).

For a complete reference table of all flags, their types, defaults, and descriptions, see [Flag Reference](#5.2) and [docs/configuration.md:1-134]().

**Diagram: Flag Categories and Handlers**
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Connection Flags"]
        N2["Launch Flags"]
        N3["Category Flags"]
    end
    subgraph "Code Entity Space"
        C1["browserOptions<br/>src/config/browser-options.ts:9"]
        C2["getCategoryOptions()<br/>src/config/category-options.ts:82"]
        C3["mcpOptions<br/>src/config/mcp-options.ts:18"]
    end
    N1 --> C1
    N2 --> C1
    N3 --> C2
    C1 --> C3
    C2 --> C3
```
**Sources:** [src/config/browser-options.ts:9-123](), [src/config/category-options.ts:82-90](), [src/config/mcp-options.ts:18-22](), [docs/configuration.md:1-134]()

---

## 5.3 Security Model: Filesystem Roots and Network Blocking

The configuration system enforces strict security boundaries around local file access and network requests. Filesystem interactions are restricted by default to temporary directories or explicitly provided workspace roots (e.g., `--filesystem-root` or `--workspace`), validated at runtime to prevent path traversal and symlink attacks. Similarly, network traffic can be constrained using `--blockedUrlPattern` and `--allowedUrlPattern`.

For details on workspace negotiation, `validatePath` checks, and URL pattern rules, see [Security Model: Filesystem Roots and Network Blocking](#5.3).

**Sources:** [src/config/mcp-options.ts:11](), [tests/cli.test.ts:163-215](), [docs/configuration.md:124-130]()

---

