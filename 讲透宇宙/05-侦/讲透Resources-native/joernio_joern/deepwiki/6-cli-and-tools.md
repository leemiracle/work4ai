<!-- source: DeepWiki mcp.deepwiki.com · repo joernio/joern · page 6 CLI and Tools · fetched 2026-11-16 -->

# CLI and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/src/main/scala/io/joern/console/BridgeBase.scala](console/src/main/scala/io/joern/console/BridgeBase.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernFlow.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala](joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala)
- [joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala](joern-cli/src/main/scala/io/joern/joerncli/console/ReplBridge.scala)
- [querydb/src/main/scala/io/joern/dumpq/Main.scala](querydb/src/main/scala/io/joern/dumpq/Main.scala)
- [querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala](querydb/src/test/scala/io/joern/suites/QDBArgumentProvider.scala)
- [tests/test-additionalfuncs.sc](tests/test-additionalfuncs.sc)
- [tests/test-cpg-callotherscript.sc](tests/test-cpg-callotherscript.sc)
- [tests/test-cpg.sc](tests/test-cpg.sc)

</details>



This page provides a high-level overview of the command-line interface (CLI) tools, interactive console, packaging, and plugin systems provided by Joern. These tools act as the primary interface for generating Code Property Graphs (CPGs), conducting interactive code exploration, running automated vulnerability scans, and integrating external extensions.

As a parent page, this section summarizes each major CLI sub-topic. For comprehensive technical details, command parameters, and implementation specifics, refer to the respective child pages:
- For the interactive REPL and `BridgeBase`, see [joern CLI and Console](#6.1).
- For automated vulnerability scanning and query execution (`JoernScan`), see [joern-scan](#6.2).
- For installation procedures and environment setup, see [Installation and Setup](#6.3).
- For the Query Database plugin system and pre-packaged rules, see [Query Database](#6.4).
- For parser wrappers (`joern-parse`), slicing (`joern-slice`), exporters, vector extraction (`JoernVectors`), and analysis scripts, see [Other Tools and Scripts](#6.5).

---

## Distribution Structure and Launcher Scripts

Joern is packaged as a unified distribution containing JVM launcher scripts, configuration files, frontends, and core analysis modules. The distribution launcher scripts configure G1 garbage collection, string deduplication, and Log4j2 parameters before invoking the underlying Java binaries.

```mermaid
graph TB
    subgraph "CLI_Distribution"
        direction TB
        Bin["bin/ Launcher Scripts"]
        Conf["conf/ Log4j2 Configuration"]
        Frontends["frontends/ Language Parsers"]
        
        subgraph "Launchers"
            JScript["joern<br/>joern-cli/src/universal/joern"]
            ScanScript["joern-scan<br/>joern-cli/src/universal/joern-scan"]
            ParseScript["joern-parse<br/>joern-cli/src/universal/joern-parse"]
        end
        
        Bin --> JScript
        Bin --> ScanScript
        Bin --> ParseScript
    end
```

Sources: [joern-cli/src/universal/joern:1-17](), [joern-cli/src/universal/joern-scan:1-24](), [joern-cli/src/universal/joern-parse:1-16](), [joern-cli/src/universal/conf/log4j2.xml:1-18]()

---

## 6.1 joern CLI and Console

The `joern` executable launches an interactive Scala REPL session built on top of `scala-repl-pp` and the `BridgeBase` framework [console/src/main/scala/io/joern/console/BridgeBase.scala:55-55](). It allows users to load CPGs, inspect graph nodes using the semanticcpg traversal DSL, manage multiple workspace projects, and run automated analysis scripts [io/joern/joerncli/console/ReplBridge.scala:1-20]().

For detailed information on `BridgeBase`, project management, and REPL scripting support, see [joern CLI and Console](#6.1).

Sources: [console/src/main/scala/io/joern/console/BridgeBase.scala:55-55](), [joern-cli/src/universal/joern:1-17]()

---

## 6.2 joern-scan

The `joern-scan` tool (`JoernScan`) automates vulnerability discovery by executing predefined security queries against target codebases [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:43-54](). It automatically detects the language frontend, generates or loads a CPG, applies rules from the Query Database plugin, and formats findings into structured JSON or SARIF outputs [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:119-131]().

For details on query execution pipelines and output formats, see [joern-scan](#6.2).

Sources: [joern-cli/src/main/scala/io/joern/joerncli/JoernScan.scala:43-182](), [joern-cli/src/universal/joern-scan:1-24]()

---

## 6.3 Installation and Setup

Joern provides installation automation via `joern-install.sh`. The script handles downloading release archives or building local distributions via SBT, configuring installation paths, creating symbolic links, and setting up default plugins.

For installation flags, non-interactive configuration, and environment setup, see [Installation and Setup](#6.3).

Sources: [joern-install.sh:1-208]()

---

## 6.4 Query Database

The Query Database is a dynamic plugin framework containing pre-packaged security queries for languages such as C, Java, PHP, and Android. It relies on reflection-based annotation discovery and query metadata (scoring, tags, crew authorship) to organize rules into discoverable bundles [querydb/src/main/scala/io/joern/dumpq/Main.scala:16-23]().

For details on custom query authoring and plugin integration, see [Query Database](#6.4).

Sources: [querydb/src/main/scala/io/joern/dumpq/Main.scala:10-37](), [querydb/README.md:1-155]()

---

## 6.5 Other Tools and Scripts

In addition to the main console and scanner, Joern bundles several specialized command-line utilities:
- `joern-parse`: Standalone CPG generator wrapper.
- `joern-slice`: Program slicing utility for extracting control and data flow dependencies.
- `joern-export`: Exporter for converting CPG layers into DOT graphs or exchange formats.
- `joern-vectors` (`JoernVectors`): Machine learning feature vector and embedding extraction from code property graphs [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala:127-158]().
- Bundled `.sc` analysis scripts [tests/test-cpg.sc:1-4]() and test suites.

For detailed usage guidelines on these utilities, see [Other Tools and Scripts](#6.5).

Sources: [joern-cli/src/universal/joern-parse:1-16](), [joern-cli/src/main/scala/io/joern/joerncli/JoernVectors.scala:127-183](), [tests/test-cpg.sc:1-4]()

---

