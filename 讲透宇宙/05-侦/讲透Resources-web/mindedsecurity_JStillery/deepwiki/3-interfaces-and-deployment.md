<!-- source: DeepWiki mcp.deepwiki.com · repo mindedsecurity/JStillery · page 3 Interfaces and Deployment · fetched 2026-11-16 -->

# Interfaces and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/server.js](server/server.js)
- [standalone/browserify.js](standalone/browserify.js)

</details>



This page provides a high-level overview of the three primary delivery surfaces provided by JStillery: the Command Line Interface (CLI), the REST server backend, and the standalone browser bundle with its corresponding Web UI [README.md:20-56]. These interfaces act as wrappers around the core AST parsing, normalization, and deobfuscation engine [standalone/browserify.js:1-43], [server/server.js:1-80].

For deep technical details, see the child pages:
- [REST Server](#3.1)
- [CLI and Standalone Browser Bundle](#3.2)
- [Web UI](#3.3)

```mermaid
graph TD
    subgraph "DeliverySurfaces"
        CLI["jstillery_cli.js"]
        Server["server/server.js"]
        Bundle["standalone/browserify.js"]
    end

    subgraph "CoreEngine"
        Parser["esprima.parse"]
        Mangle["custom_esmangle_pipeline.js"]
        Deob["src/jstiller.js"]
        Gen["escodegen.generate"]
    end

    CLI --> Parser
    Server --> Parser
    Bundle --> Parser
    Parser --> Mangle
    Mangle --> Deob
    Deob --> Gen
```
*Figure 1: Architectural mapping of delivery surfaces to core code entities.*

Sources: `README.md:1-67`, `standalone/browserify.js:1-43`, `server/server.js:1-85`

---

## 3.1 REST Server

The REST server is implemented as an Express application located in `[server/server.js:16-85]()`. It loads configuration parameters from `server_config.json` [server/server.js:18-20] to set up ports, routing paths, and CORS policies via `ALLOWED_ORIGIN_REGEXP` [server/server.js:20-33]. 

The server exposes a static asset route serving the frontend user interface [server/server.js:23-23] and a dedicated POST endpoint `[server/server.js:36-80]()` that accepts JSON payloads containing obfuscated source code (`{source: "code"}`), processes them through the AST reduction pipeline, and returns the deobfuscated output.

For deep technical details, see [REST Server](#3.1).

Sources: `server/server.js:1-85`

---

## 3.2 CLI and Standalone Browser Bundle

JStillery provides offline and embedded execution paths through its CLI wrapper script and a browserify-based standalone bundle `[standalone/browserify.js:7-43]`. The CLI utility handles file path arguments and standard input streams to perform batch or piped deobfuscation tasks [README.md:22-29].

The standalone script `[standalone/browserify.js:7-43]` compiles the dependencies (`esprima`, `esmangle`, `escodegen`, and `src/jstiller.js`) into a browser-compatible module that exposes `window.deobfuscate(code, normalizejs)` [standalone/browserify.js:7-7].

```mermaid
graph TD
    subgraph "CLIandBrowserSurface"
        CLI_In["jstillery_cli.js stdin/file"] --> ParseCLI["esprima.parse"]
        Browser_In["standalone/browserify.js window.deobfuscate"] --> ParseBrowser["esprima.parse"]
    end

    subgraph "Execution"
        ParseCLI --> Pipeline["esdeob.deobfuscate"]
        ParseBrowser --> Pipeline
        Pipeline --> Output["escodegen.generate"]
    end
```
*Figure 2: CLI and browser bundle execution flow mapping to code execution symbols.*

For deep technical details, see [CLI and Standalone Browser Bundle](#3.2).

Sources: `README.md:20-29`, `standalone/browserify.js:1-43`

---

## 3.3 Web UI

The Web UI resides in the `html/` directory [README.md:10] and is served directly by the Express backend [server/server.js:23-23]. It provides an interactive debugging and deobfuscation panel using CodeMirror editor plugins (`jstillery.jQuery.js`), step-by-step execution history tabs (`jstillery_panel.js`), logging utilities, and vendor assets [README.md:53-56].

Users can paste obfuscated scripts into the upper text area, trigger execution via keyboard shortcuts (CTRL-ENTER), and examine transformation steps [README.md:53-56].

For deep technical details, see [Web UI](#3.3).

Sources: `README.md:53-56`, `server/server.js:22-24`

---

