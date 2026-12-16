<!-- source: DeepWiki mcp.deepwiki.com · repo tintinweb/vscode-decompiler · page 4 Bundled Tools Reference · fetched 2026-11-16 -->

# Bundled Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundled_tools/jadx-1.4.2/README.md](bundled_tools/jadx-1.4.2/README.md)
- [bundled_tools/jd-cli-jd-cli-1.2.1/README.md](bundled_tools/jd-cli-jd-cli-1.2.1/README.md)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md)

</details>



The `vscode-decompiler` extension ships with a set of pre-configured third-party tools located in the `bundled_tools/` directory. These tools allow the extension to provide out-of-the-box decompilation for Java, Android (Dex/APK), and Ethereum Virtual Machine (EVM) bytecode without requiring the user to manually install complex toolchains.

### Tool Resolution & Prioritization

The extension follows a specific resolution logic when determining whether to use a bundled tool or a user-installed version. This is managed by the `settings.js` module and individual command classes.

1.  **User Configuration**: If a specific path is provided in VS Code settings (e.g., `vscode-decompiler.java.jadxPath`), the extension prioritizes that path [src/settings.js:34-45]().
2.  **Bundled Fallback**: If no path is configured, the extension checks the `bundled_tools/` directory within the extension's installation folder [src/features/commands.js:106-112]().
3.  **System Path**: For tools not bundled (like Ghidra or IDA Pro), the extension attempts to resolve the binary via the system `PATH` using the `which` command [src/features/commands.js:126-128]().

### Bundled Tool Overview

| Tool Suite | Version | License | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **JADX** | 1.4.2 | Apache 2.0 | Dex to Java (APK, DEX, JAR, CLASS) |
| **JD-CLI** | 1.2.1 | GPLv3 | Java Decompiler (JAR, CLASS) |
| **dex-tools** | 2.1 | Apache 2.0 | DEX to JAR conversion |
| **Panoramix** | a75744c | MIT-like | EVM Bytecode symbolic decompilation |

### Tool Invocation Architecture

The following diagram illustrates how the `BaseCommand` and its subclasses interact with the `bundled_tools` directory to execute decompilation tasks.

**Tool Execution Flow**
```mermaid
graph TD
    subgraph "Extension Logic"
        A["DecompileCtrl"] -- "dispatch" --> B["Command Class"]
        B -- "resolve path" --> C["settings.js"]
    end

    subgraph "bundled_tools/"
        D["jadx-1.4.2/bin/"]
        E["jd-cli-jd-cli-1.2.1/"]
        F["panoramix_a75744c/"]
    end

    C -- "Check Bundled" --> G{"File Exists?"}
    G -- "Yes" --> H["Execute Bundled Binary"]
    G -- "No" --> I["Search System PATH"]

    B -- "JavaCmd" --> D
    B -- "JavaCmd/AndroidCmd" --> E
    B -- "EthereumEvmCmd" --> F
```
Sources: [src/features/commands.js:106-128](), [src/settings.js:34-60]()

---

### [JADX 1.4.2](#4.1)

JADX is the primary engine for Android and modern Java decompilation. The bundled distribution includes both the command-line interface (`jadx`) and the GUI version, though the extension primarily utilizes the CLI for background processing.

*   **Capabilities**: Produces Java source code from Android Dex, APK, AAR, and ZIP files [bundled_tools/jadx-1.4.2/README.md:13-22]().
*   **Requirements**: Requires Java 11 or later (64-bit) [bundled_tools/jadx-1.4.2/README.md:47-48]().
*   **Integration**: The extension invokes `jadx` with specific flags like `--single-class` or `-d` for output directory management [bundled_tools/jadx-1.4.2/README.md:83-90]().

For details on configuration and library dependencies, see **[JADX 1.4.2](#4.1)**.

Sources: [bundled_tools/jadx-1.4.2/README.md:1-125]()

---

### [JD-CLI 1.2.1 & dex-tools 2.1](#4.2)

These tools provide an alternative Java decompilation pipeline. `JD-CLI` acts as a wrapper around the JD-Core engine, while `dex-tools` (specifically `d2j-dex2jar`) facilitates the conversion of Android-specific formats into standard Java formats.

*   **JD-CLI**: A GPLv3 licensed command-line wrapper for JD-Core [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:1-3](). It supports structured directory output via the `-ods` flag [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:41-43]().
*   **dex-tools**: Used primarily by `AndroidCmd` to transform `.dex` files into `.jar` files before passing them to a Java decompiler.
*   **Platform Support**: Includes `.bat` scripts for Windows and shell scripts for Linux/Unix environments [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:17-18]().

For details on the pipeline and script selection logic, see **[JD-CLI 1.2.1 & dex-tools 2.1](#4.2)**.

Sources: [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:1-127]()

---

### [Panoramix EVM Decompiler Engine](#4.3)

Panoramix is a symbolic decompiler for Ethereum smart contracts. Unlike the Java tools, it is a Python-based engine that requires a specific runtime environment.

*   **Algebraic Core**: Uses symbolic execution and pattern matching to reconstruct high-level contract logic [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:61-66]().
*   **Python 3.8 Requirement**: Panoramix relies on the `tilde` library for pattern matching, which specifically requires Python 3.8 features [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:17-18]().
*   **Output**: Generates `.pan` files (high-level decompilation) and cached assembly/JSON data in `cache_pan/` [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:33-35]().

For details on the symbolic engine and the `tilde` pattern matching library, see **[Panoramix EVM Decompiler Engine](#4.3)**.

Sources: [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:1-100]()

---

### Code-to-Tool Mapping

The following diagram maps internal extension classes to the specific bundled tool directories they manage.

**Class and Directory Association**
```mermaid
classDiagram
    class AndroidCmd {
        +execute()
        +jadxPath
    }
    class JavaCmd {
        +execute()
        +jdCliPath
    }
    class EthereumEvmCmd {
        +execute()
        +panoramixPath
    }

    folder "bundled_tools" {
        folder "jadx-1.4.2"
        folder "jd-cli-jd-cli-1.2.1"
        folder "panoramix_a75744c"
    }

    AndroidCmd --> "jadx-1.4.2" : uses
    JavaCmd --> "jd-cli-jd-cli-1.2.1" : uses
    EthereumEvmCmd --> "panoramix_a75744c" : uses
```
Sources: [src/features/commands.js:106-112](), [src/settings.js:34-45]()

---

