<!-- source: DeepWiki mcp.deepwiki.com · repo giacomoferretti/paranoid-deobfuscator · page 2 CLI Layer · fetched 2026-11-16 -->

# CLI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/__main__.py](paranoid_deobfuscator/__main__.py)
- [paranoid_deobfuscator/commands/__init__.py](paranoid_deobfuscator/commands/__init__.py)

</details>



## Purpose and Scope

The CLI layer provides the user-facing command-line interface for `paranoid-deobfuscator`, implemented using the `click` package [paranoid_deobfuscator/__main__.py:17]. It coordinates execution entrypoints, global options such as verbosity configuration, and delegates execution to specialized command modules.

Sources: [paranoid_deobfuscator/__main__.py:15-37]()

---

## Click-Based Command Tree and Entrypoint Wiring

The command-line interface is initialized in `paranoid_deobfuscator/__main__.py` through the root `cli` Click group [paranoid_deobfuscator/__main__.py:24-26]. This root group registers global options, configures runtime logging levels based on the user's choices, and aggregates the subcommand groups.

The `-v` / `--verbose` option toggles the logging level between `logging.INFO` and `logging.DEBUG` and adjusts the logging format string to include logger names [paranoid_deobfuscator/__main__.py:25-30]. The command tree binds two main subcommand namespaces: `deobfuscate` and `helpers` [paranoid_deobfuscator/__main__.py:33-34].

```mermaid
title "CLI Entrypoint and Command Tree Wiring"
graph TD
    Main["paranoid_deobfuscator/__main__.py"] -->|defines| CliGroup["cli() @click.group()"]
    CliGroup -->|option| VerboseOpt["-v / --verbose flag"]
    VerboseOpt -->|sets level & format| LoggingConfig["logging.basicConfig()"]
    CliGroup -->|adds command| DeobfuscateCmd["deobfuscate.cli"]
    CliGroup -->|adds command| HelpersCmd["helpers.cli"]
```
Sources: [paranoid_deobfuscator/__main__.py:24-37]()

---

## deobfuscate Command

The `deobfuscate` command is the core execution pipeline of `paranoid-deobfuscator`. It scans input directories or files containing Smali code, executes a two-pass discovery and rewriting process, handles complex block structures like `try`-blocks and `nop` instructions safely, and performs atomic file writes.

For deep technical details on the two-pass pipeline, instruction filtering, try-block handling, and atomic writes, see [deobfuscate Command](#2.1).

Sources: [paranoid_deobfuscator/__main__.py:33](), [paranoid_deobfuscator/commands/__init__.py:1-1]()

---

## helpers Commands

The `helpers` command group provides administrative and low-level diagnostic subcommands. These include utilities to extract raw string arrays (`extract-strings`), extract obfuscated chunk dictionaries (`extract-chunks`), and directly deobfuscate specific encrypted string identifiers (`deobfuscate-string`), often interacting with intermediate JSON chunk artifacts.

For detailed descriptions of each helper subcommand and their JSON data contracts, see [helpers Commands](#2.2).

Sources: [paranoid_deobfuscator/__main__.py:34](), [paranoid_deobfuscator/commands/__init__.py:1-1]()

---

```mermaid
title "CLI Command Hierarchy to Code Entities"
graph LR
    Entry["__main__.py:cli()"] -->|subcommand| DeobF["deobfuscate.cli"]
    Entry -->|subcommand| Helpers["helpers.cli"]
    Helpers -->|subcommand| ExtStr["extract-strings"]
    Helpers -->|subcommand| ExtChk["extract-chunks"]
    Helpers -->|subcommand| DeobStr["deobfuscate-string"]
```
Sources: [paranoid_deobfuscator/__main__.py:24-37]()

---

