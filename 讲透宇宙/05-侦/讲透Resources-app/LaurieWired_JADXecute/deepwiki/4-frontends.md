<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · page 4 Frontends · fetched 2026-11-16 -->

# Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java)

</details>



This page provides a high-level overview of the two user-facing frontends available in JADXecute: the headless Command Line Interface (`jadx-cli`) and the interactive Swing Graphical User Interface (`jadx-gui`). These frontends serve as the primary entry points for interacting with the core decompilation engine and JADXecute dynamic execution features.

```mermaid
graph TD
    User["User Interaction"] --> CLI["jadx.cli.JadxCLI"]
    User --> GUI["jadx.gui.ui.MainWindow"]
    CLI --> Core["jadx.api.JadxDecompiler"]
    GUI --> Core
    GUI --> JADXecute["JADXecute Dialog System"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [jadx-with-jadxecute/README.md:42-48](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-31]()*

---

## 4.1. jadx-cli Command Line Interface

The command-line interface (`jadx-cli`) provides a headless environment for batch processing APK, DEX, and other supported archive formats. The primary entry point is `JadxCLI`, which parses command-line arguments via `JadxCLIArgs`, configures logging through `LogHelper`, initializes the `JadxDecompiler`, and coordinates saving or single-class processing [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-98]().

```mermaid
graph TD
    Args["String[] args"] --> Parser["jadx.cli.JadxCLIArgs"]
    Parser --> Exec["jadx.cli.JadxCLI.execute"]
    Exec --> Decompiler["jadx.api.JadxDecompiler"]
    Decompiler --> Save["jadx.cli.JadxCLI.save"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:33-98]()*

For comprehensive details on option parsing, single-class processing, logging integration, and standalone utilities like `ConvertToClsSet` and `ConvertToArscFile`, see [jadx-cli Command Line Interface](#4.1).

Sources: [jadx-with-jadxecute/README.md:42-45](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-98]()

---

## 4.2. jadx-gui Swing Application

The Swing GUI (`jadx-gui`) offers a full-featured desktop environment for inspecting bytecode, debugging Smali, navigating class hierarchies, and executing dynamic JADXecute scripts [jadx-with-jadxecute/README.md:24-35](). The application centers around `MainWindow`, managing tabbed views, project trees, and specialized panels.

For full details on UI components, dialogs, panels, and plugin hooks, see [jadx-gui Swing Application](#4.2).

### 4.2.1. Syntax Highlighting and JFlex Generation

Syntax highlighting within code areas is driven by customized token makers built using JFlex definitions (such as `SmaliTokenMaker.flex`), integrating with `RSyntaxTextArea` to provide high-performance lexing and styling for Java, Smali, and JSON outputs.

For details on the JFlex lexer generation pipeline, see [jadx-gui Swing Application](#4.2).

Sources: [jadx-with-jadxecute/README.md:24-35]()

---

