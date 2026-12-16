<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 3 Language Server Integration · fetched 2026-11-22 -->

# Language Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/clangd-lsp/.claude-plugin/plugin.json](plugins/clangd-lsp/.claude-plugin/plugin.json)
- [plugins/csharp-lsp/.claude-plugin/plugin.json](plugins/csharp-lsp/.claude-plugin/plugin.json)
- [plugins/gopls-lsp/.claude-plugin/plugin.json](plugins/gopls-lsp/.claude-plugin/plugin.json)
- [plugins/jdtls-lsp/.claude-plugin/plugin.json](plugins/jdtls-lsp/.claude-plugin/plugin.json)
- [plugins/kotlin-lsp/.claude-plugin/plugin.json](plugins/kotlin-lsp/.claude-plugin/plugin.json)
- [plugins/kotlin-lsp/README.md](plugins/kotlin-lsp/README.md)
- [plugins/lua-lsp/.claude-plugin/plugin.json](plugins/lua-lsp/.claude-plugin/plugin.json)
- [plugins/php-lsp/.claude-plugin/plugin.json](plugins/php-lsp/.claude-plugin/plugin.json)
- [plugins/php-lsp/README.md](plugins/php-lsp/README.md)
- [plugins/pyright-lsp/.claude-plugin/plugin.json](plugins/pyright-lsp/.claude-plugin/plugin.json)
- [plugins/receipts/.claude-plugin/plugin.json](plugins/receipts/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page gives a high-level overview of how language-server plugins connect Claude Code to code intelligence tools. The provided plugin configurations cover Kotlin, PHP, C#, Python, Lua, Go, C and C++, and Java. For the server list and installation details, see [Available Language Servers](#3.2). [plugins/kotlin-lsp/.claude-plugin/plugin.json:9-21](), [plugins/php-lsp/.claude-plugin/plugin.json:9-19](), [plugins/csharp-lsp/.claude-plugin/plugin.json:9-16](), [plugins/pyright-lsp/.claude-plugin/plugin.json:9-20](), [plugins/lua-lsp/.claude-plugin/plugin.json:9-16](), [plugins/gopls-lsp/.claude-plugin/plugin.json:9-16](), [plugins/clangd-lsp/.claude-plugin/plugin.json:9-27](), [plugins/jdtls-lsp/.claude-plugin/plugin.json:9-17]()

Sources: `plugins/kotlin-lsp/.claude-plugin/plugin.json`, `plugins/php-lsp/.claude-plugin/plugin.json`, `plugins/csharp-lsp/.claude-plugin/plugin.json`, `plugins/pyright-lsp/.claude-plugin/plugin.json`, `plugins/lua-lsp/.claude-plugin/plugin.json`, `plugins/gopls-lsp/.claude-plugin/plugin.json`, `plugins/clangd-lsp/.claude-plugin/plugin.json`, `plugins/jdtls-lsp/.claude-plugin/plugin.json`

---

## LSP Architecture Overview

Each language-server plugin declares an `lspServers` configuration in its `plugin.json`. The configuration identifies a server command and maps file extensions to language IDs; some entries also specify command-line arguments or a startup timeout. For the configuration model and its fields, see [LSP Architecture and Configuration](#3.1). [plugins/pyright-lsp/.claude-plugin/plugin.json:9-20](), [plugins/clangd-lsp/.claude-plugin/plugin.json:9-27](), [plugins/kotlin-lsp/.claude-plugin/plugin.json:9-21]()

**Diagram: User language needs mapped to configured server entities**

```mermaid
flowchart LR
    N["Natural language: Python code intelligence"] --> P["pyright-lsp"]
    P --> C["command: pyright-langserver"]
    C --> E["extensionToLanguage: .py and .pyi → python"]
    N2["Natural language: Kotlin code intelligence"] --> K["kotlin-lsp"]
    K --> KC["command: kotlin-lsp"]
    KC --> KE["extensionToLanguage: .kt and .kts → kotlin"]
```

Sources: `plugins/pyright-lsp/.claude-plugin/plugin.json`, `plugins/kotlin-lsp/.claude-plugin/plugin.json`

The README for `kotlin-lsp` describes the resulting user-facing capabilities when the plugin is enabled and `kotlin-lsp` is available on `PATH`, including go-to-definition, find references, hover information, and diagnostics. [plugins/kotlin-lsp/README.md:3-5]()

Sources: `plugins/kotlin-lsp/README.md`

**Diagram: User tasks connected to plugin and language-server configuration**

```mermaid
flowchart LR
    N["Natural language: navigate and inspect C/C++ code"] --> P["clangd-lsp"]
    P --> C["command: clangd"]
    C --> A["args: --background-index"]
    C --> E[".c and .h → c"]
    C --> E2[".cpp .cc .cxx .hpp .hxx .C .H → cpp"]
    N2["Natural language: inspect Java code"] --> J["jdtls-lsp"]
    J --> JC["command: jdtls"]
    JC --> JE[".java → java"]
    JC --> T["startupTimeout: 120000"]
```

Sources: `plugins/clangd-lsp/.claude-plugin/plugin.json`, `plugins/jdtls-lsp/.claude-plugin/plugin.json`

---

## LSP Configuration Schema

The plugin configurations use `lspServers` entries to associate server commands with file-extension mappings. The entries vary: for example, `clangd-lsp` supplies arguments, while `jdtls-lsp` sets a startup timeout. Detailed configuration behavior is covered in [LSP Architecture and Configuration](#3.1). [plugins/clangd-lsp/.claude-plugin/plugin.json:9-27](), [plugins/jdtls-lsp/.claude-plugin/plugin.json:9-17]()

Sources: `plugins/clangd-lsp/.claude-plugin/plugin.json`, `plugins/jdtls-lsp/.claude-plugin/plugin.json`

---

## Available Language Servers

The provided configurations include `clangd-lsp`, `csharp-lsp`, `gopls-lsp`, `jdtls-lsp`, `kotlin-lsp`, `lua-lsp`, `php-lsp`, and `pyright-lsp`. The corresponding server commands and extension mappings are declared in each plugin’s `plugin.json`; installation guidance is available in the PHP and Kotlin READMEs. For the complete inventory and requirements, see [Available Language Servers](#3.2). [plugins/clangd-lsp/.claude-plugin/plugin.json:9-27](), [plugins/csharp-lsp/.claude-plugin/plugin.json:9-16](), [plugins/gopls-lsp/.claude-plugin/plugin.json:9-16](), [plugins/jdtls-lsp/.claude-plugin/plugin.json:9-17](), [plugins/kotlin-lsp/.claude-plugin/plugin.json:9-21](), [plugins/lua-lsp/.claude-plugin/plugin.json:9-16](), [plugins/php-lsp/.claude-plugin/plugin.json:9-19](), [plugins/pyright-lsp/.claude-plugin/plugin.json:9-20]()

Sources: `plugins/clangd-lsp/.claude-plugin/plugin.json`, `plugins/csharp-lsp/.claude-plugin/plugin.json`, `plugins/gopls-lsp/.claude-plugin/plugin.json`, `plugins/jdtls-lsp/.claude-plugin/plugin.json`, `plugins/kotlin-lsp/.claude-plugin/plugin.json`, `plugins/lua-lsp/.claude-plugin/plugin.json`, `plugins/php-lsp/.claude-plugin/plugin.json`, `plugins/pyright-lsp/.claude-plugin/plugin.json`

---

## Extension-to-Language Mapping

An `extensionToLanguage` mapping associates extensions with language IDs. For example, `clangd-lsp` maps C extensions such as `.c` and `.h` to `c`, and C++ extensions such as `.cpp` and `.hpp` to `cpp`. [plugins/clangd-lsp/.claude-plugin/plugin.json:15-25]()

Sources: `plugins/clangd-lsp/.claude-plugin/plugin.json`

---

## Installation Requirements

The PHP and Kotlin plugin READMEs instruct users to install the corresponding language-server CLI separately: Intelephense for `php-lsp` and `kotlin-lsp` for Kotlin. The Kotlin README also notes that the executable must be on `PATH` when using the plugin. Consult [Available Language Servers](#3.2) for installation requirements across the plugin set. [plugins/php-lsp/README.md:3-16](), [plugins/kotlin-lsp/README.md:3-16]()

Sources: `plugins/php-lsp/README.md`, `plugins/kotlin-lsp/README.md`

---

## Child Pages

- [LSP Architecture and Configuration](#3.1) — `lspServers` configuration, command and argument setup, extension mappings, and startup timeouts.
- [Available Language Servers](#3.2) — Language-server plugins, supported extensions, and installation requirements.

Sources: `plugins/clangd-lsp/.claude-plugin/plugin.json`, `plugins/jdtls-lsp/.claude-plugin/plugin.json`, `plugins/kotlin-lsp/README.md`, `plugins/php-lsp/README.md`

---

