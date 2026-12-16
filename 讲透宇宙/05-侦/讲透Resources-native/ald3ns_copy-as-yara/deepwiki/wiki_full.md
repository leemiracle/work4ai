# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [plugin.json](plugin.json)

</details>



The "Copy as YARA" plugin for Binary Ninja allows users to extract selected disassembly and format it into YARA rule patterns. This facilitates the creation of YARA rules directly from reverse engineering workflows, offering options for plain byte sequences, wildcarded patterns, compact formats, and complete YARA rule structures.

The plugin operates through a pipeline:
1.  **Selection**: The user selects a range of instructions in Binary Ninja.
2.  **Instruction Extraction**: The plugin extracts the raw instruction bytes and metadata for the selected range.
3.  **Wildcarding (Optional)**: Based on user choice, specific parts of instructions (like addresses in calls or branches) are replaced with YARA wildcards (`??`).
4.  **Formatting**: The processed instructions are formatted into one of several YARA-compatible output styles.
5.  **Clipboard**: The final formatted string is copied to the system clipboard.

For details on installation and usage, see [Installation and Plugin Manifest](#1.1) and [Usage and Output Formats](#1.2).

## Features

The plugin provides four distinct output formats, accessible via the Binary Ninja Plugins menu:

*   **Normal**: Copies instruction bytes with comments, without any wildcarding [README.md:49-59]().
*   **Address Wildcards**: Attempts to replace address-related tokens within instructions with `??` wildcards to make rules more robust [README.md:15-39](). This includes specific strategies for x86, ARM, and MIPS architectures.
*   **Compact Format**: Copies only the raw hexadecimal bytes of the selected instructions, without comments or wildcards [README.md:41-47]().
*   **Complete Rule**: Generates a full YARA rule structure, including `meta`, `strings`, and `condition` sections, with wildcarded bytes by default [README.md:61-77]().

These options are exposed through `PluginCommand.register` calls in `__init__.py` [__init__.py:35-51]().

Sources: [README.md:8-77](), [__init__.py:35-51]()

## Plugin Architecture Overview

The "Copy as YARA" plugin integrates with Binary Ninja's UI to capture user selections and then processes this data through a series of modular components to generate the final YARA output.

### Plugin Command Registration and Export Flow

The plugin registers four commands in Binary Ninja's "Plugins > Copy for YARA" menu [__init__.py:35-51](). Each command maps to a specific handler function (e.g., `export_normal`, `export_with_wildcards`) [__init__.py:9-30](). These handlers instantiate a `YaraExporter` object and call its `export_to_clipboard` method, passing parameters that control wildcarding and output format [__init__.py:11-12, 17-18, 23-24, 29-30]().

For a detailed explanation of how commands are registered and how an export request flows through the system, see [Plugin Entry Point and Export Flow](#2).

Sources: [__init__.py:9-30](), [__init__.py:35-51]()

### Diagram: Plugin Command to Exporter Flow

```mermaid
graph TD
    A["Binary Ninja UI"] --> B["PluginCommand.register()"];
    B --> C["'Copy for YARA\\Normal'"];
    B --> D["'Copy for YARA\\Address Wildcards'"];
    B --> E["'Copy for YARA\\Complete Rule'"];
    B --> F["'Copy for YARA\\Compact Format'"];

    C -- "Calls export_normal(bv)" --> G["YaraExporter.export_to_clipboard(wildcarding=False)"];
    D -- "Calls export_with_wildcards(bv)" --> H["YaraExporter.export_to_clipboard(wildcarding=True)"];
    E -- "Calls export_as_rule(bv)" --> I["YaraExporter.export_to_clipboard(wildcarding=True, format_type='rule')"];
    F -- "Calls export_compact(bv)" --> J["YaraExporter.export_to_clipboard(wildcarding=False, format_type='compact')"];

    G --> K["YaraGenerator"];
    H --> K;
    I --> K;
    J --> K;

    K --> L["Clipboard"];

    subgraph "Plugin Entry Point (__init__.py)"
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end
```
Sources: [__init__.py:9-30](), [__init__.py:35-51]()

### Core Generation Engine

The `YaraExporter` orchestrates the export process, but the core logic for extracting, processing, and formatting instructions resides within the `YaraGenerator`. This generator follows a pipeline: `extract_instructions`, `apply_wildcards`, and `format_as_yara`. It uses an `InstructionInfo` data model to represent each instruction with its address, bytes, mnemonic, and tokens.

For an in-depth look at the `YaraGenerator` pipeline and the `InstructionInfo` data model, refer to [Core Generation Engine](#3).

Sources: None (high-level overview)

### Architecture-Specific Wildcarding

The plugin supports architecture-specific wildcarding strategies to accurately mask addresses in different instruction sets. This is managed by a `WildcardHandler` factory that dispatches to specific handlers (e.g., for x86, ARM, MIPS) based on the current binary's architecture.

Details on the `WildcardHandler` base class, factory, and specific implementations for x86, ARM, and MIPS can be found in [Architecture-Specific Wildcarding](#4).

Sources: [README.md:19-39]()

### Output Formatters

After instructions are extracted and optionally wildcarded, they are passed to an output formatter. The plugin uses a `BaseFormatter` interface and a factory to select the appropriate formatter based on the `format_type` requested (e.g., "default", "compact", "rule").

To understand the `BaseFormatter` contract, the formatter factory, and the concrete implementations for default, compact, and complete rule formats, see [Output Formatters](#5).

Sources: None (high-level overview)

### Diagram: Core Generation Pipeline

```mermaid
graph TD
    A["SelectionContext.get_selection_context()"] --> B["YaraExporter.export_to_clipboard()"];
    B --> C["YaraGenerator.generate_yara_pattern()"];

    subgraph "YaraGenerator Pipeline"
        C --> D["YaraGenerator.extract_instructions()"];
        D --> E["YaraGenerator.apply_wildcards()"];
        E --> F["YaraGenerator.format_as_yara()"];
    end

    D -- "Reads bytes from BinaryView" --> G["InstructionInfo[]"];
    E -- "Mutates InstructionInfo.hex_str" --> H["WildcardHandler.wildcard_instruction()"];
    F -- "Uses InstructionInfo[]" --> I["BaseFormatter.format()"];

    I --> J["Formatted YARA String"];
    J --> K["Clipboard"];

    subgraph "Data Flow"
        G
        H
        I
        J
    end
```
Sources: None (high-level overview)

---

# Page: Installation and Plugin Manifest

# Installation and Plugin Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [plugin.json](plugin.json)

</details>



## Purpose and scope

This page documents the plugin’s package metadata, declared host and platform requirements, installation guidance supported by the repository metadata, and the repository conventions visible in the supplied files. The available file contents cover `plugin.json`, `LICENSE`, and `.gitignore`; they do not include a complete repository tree or implementation files, so this page does not infer additional layout details or runtime behavior.  
Sources: [plugin.json:1-22](), [LICENSE:1-7](), [.gitignore:1-174]()

## `plugin.json` metadata

Binary Ninja reads the root `plugin.json` manifest as the plugin’s metadata declaration. It identifies the package as **Copy As YARA**, classifies it as a `helper` plugin, and declares `python3` as its API. The short and long descriptions both describe copying disassembly sections formatted for YARA.  
Sources: [plugin.json:1-7]()

| Manifest field | Declared value | Meaning |
|---|---|---|
| `pluginmetadataversion` | `2` | Manifest metadata schema version. |
| `name` | `Copy As YARA` | Plugin display name. |
| `type` | `["helper"]` | Plugin category. |
| `api` | `["python3"]` | Declared plugin API. |
| `description`, `longdescription` | “Let's you copy sections of disassembly formatted for YARA.” | Short and long descriptions. |
| `version` | `2.0.0` | Plugin version. |
| `author` | `alden (@birchb0y)` | Author metadata. |
| `license` | MIT, with full license text | License metadata embedded in the manifest. |

Sources: [plugin.json:1-10](), [plugin.json:19-21]()

The manifest declares an empty `dependencies` object, so it does not list external plugin dependencies. It also provides an `installinstructions` entry for each declared platform; each entry says there are no special instructions and no dependencies. This is the repository’s stated installation guidance, rather than a platform-specific setup procedure.  
Sources: [plugin.json:12-18]()

### Manifest metadata flow

This diagram connects the package metadata concepts to the actual manifest fields.  
Sources: [plugin.json:1-21]()

**Diagram: Manifest concepts mapped to `plugin.json` fields**

```mermaid
flowchart LR
    PluginIdentity["Plugin identity"] --> Name["plugin.json:name"]
    PluginIdentity --> Version["plugin.json:version"]
    PluginIdentity --> Author["plugin.json:author"]
    HostCompatibility["Host compatibility"] --> MinimumVersion["plugin.json:minimumbinaryninjaversion"]
    HostCompatibility --> API["plugin.json:api"]
    PlatformSupport["Platform support"] --> Platforms["plugin.json:platforms"]
    PlatformSupport --> Instructions["plugin.json:installinstructions"]
    Dependencies["Dependency declaration"] --> DependencyField["plugin.json:dependencies"]
    LicenseInfo["License metadata"] --> ManifestLicense["plugin.json:license"]
```

## Binary Ninja version and platform requirements

The minimum declared Binary Ninja version is `3164`, using the `minimumbinaryninjaversion` field. The manifest lists `Darwin`, `Linux`, and `Windows` as supported platforms. These are declared compatibility values; the supplied files do not specify further operating-system or architecture constraints.  
Sources: [plugin.json:12-12](), [plugin.json:21-21]()

| Requirement | Manifest declaration |
|---|---|
| Minimum Binary Ninja version | `3164` |
| Supported platforms | `Darwin`, `Linux`, `Windows` |
| Plugin API | `python3` |
| Declared dependencies | None (`{}`) |

Sources: [plugin.json:5-5](), [plugin.json:12-18](), [plugin.json:21-21]()

### Compatibility check mapped to code entities

The following maps the installation checks an operator needs to the fields that encode them in the manifest.  
Sources: [plugin.json:5-5](), [plugin.json:12-21]()

**Diagram: Installation checks mapped to manifest entities**

```mermaid
flowchart TD
    Installer["Installer checks"] --> HostVersion["Binary Ninja version"]
    HostVersion --> MinimumField["plugin.json:minimumbinaryninjaversion"]
    Installer --> HostPlatform["Operating system"]
    HostPlatform --> PlatformField["plugin.json:platforms"]
    Installer --> RuntimeAPI["Plugin API"]
    RuntimeAPI --> APIField["plugin.json:api"]
    Installer --> PackageDependencies["Plugin dependencies"]
    PackageDependencies --> DependenciesField["plugin.json:dependencies"]
    Installer --> PlatformInstructions["Platform-specific instructions"]
    PlatformInstructions --> InstructionsField["plugin.json:installinstructions"]
```

## Installation guidance

The manifest’s installation instructions are identical for all three declared platforms: no special instructions and no dependencies. It does not provide a plugin-directory path, an installation command, or a separate setup script in the supplied contents. Use the standard installation procedure for the Binary Ninja environment in use, and verify that the host meets the declared minimum version before loading the plugin.  
Sources: [plugin.json:12-18](), [plugin.json:21-21]()

| Step | Action | Repository evidence |
|---|---|---|
| 1 | Check that the Binary Ninja version is at least `3164`. | `minimumbinaryninjaversion` |
| 2 | Confirm the host platform is one of `Darwin`, `Linux`, or `Windows`. | `platforms` |
| 3 | Follow the host’s standard Binary Ninja plugin installation procedure. The manifest does not specify a repository-specific path or command. | Platform instructions say no special instructions. |
| 4 | Do not install additional plugin dependencies based on this manifest; its `dependencies` object is empty. | `dependencies` |

Sources: [plugin.json:12-18](), [plugin.json:21-21]()

## Repository layout visible in the supplied files

The supplied content establishes three repository-root files relevant to installation and project metadata:

| Path | Role evidenced by the file |
|---|---|
| `plugin.json` | Plugin metadata, compatibility declarations, platform instructions, and dependency declaration. |
| `LICENSE` | Repository MIT license text. |
| `.gitignore` | Ignore patterns for Python artifacts, build outputs, test/coverage output, environments, and tool-specific state. |

Sources: [plugin.json:1-22](), [LICENSE:1-7](), [.gitignore:1-174]()

No source tree or additional project files were included in the supplied contents. Consequently, this page cannot document the plugin’s Python package structure, entry point, or exact plugin-install directory from repository evidence.  
Sources: [plugin.json:1-22](), [LICENSE:1-7](), [.gitignore:1-174]()

### Root artifacts mapped to their repository roles

**Diagram: Supplied root files and their documentation roles**

```mermaid
flowchart LR
    RepositoryRoot["Repository root"] --> ManifestFile["plugin.json"]
    RepositoryRoot --> LicenseFile["LICENSE"]
    RepositoryRoot --> IgnoreFile[".gitignore"]
    ManifestFile --> PluginMetadata["Plugin metadata and requirements"]
    LicenseFile --> LicenseTerms["MIT license terms"]
    IgnoreFile --> ExcludedArtifacts["Generated and local artifacts"]
```

Sources: [plugin.json:1-22](), [LICENSE:1-7](), [.gitignore:1-174]()

## `.gitignore` conventions

The ignore file follows common Python project conventions and groups patterns by artifact category. It excludes bytecode and compiled Python artifacts, native extension files, packaging and build outputs, test and coverage results, environment directories, and caches or settings associated with development tools. These are version-control exclusions; the file does not declare plugin runtime dependencies or installation behavior.  
Sources: [.gitignore:1-174]()

| Category | Representative patterns | Lines |
|---|---|---:|
| Python bytecode and compiled artifacts | `__pycache__/`, `*.py[cod]`, `*$py.class` | 1–4 |
| Native extensions | `*.so` | 6–7 |
| Distribution and packaging output | `build/`, `dist/`, `*.egg-info/`, `*.egg` | 9–27 |
| Installer and packaging tool output | Installer logs, PyInstaller files | 29–37 |
| Test and coverage output | `.tox/`, `.nox/`, `.coverage*`, `.pytest_cache/`, `htmlcov/` | 39–52 |
| Documentation and build tools | `docs/_build/`, `.pybuilder/`, `target/`, `/site` | 71–76, 146–147 |
| Python environments | `.env`, `.venv`, `env/`, `venv/`, `ENV/` | 130–136 |
| IDE, lint, and analysis state | PyCharm-related comments, `.ruff_cache/`, `.mypy_cache/`, `.pyre/`, `.pytype/` | 149–171 |
| Local package-manager state | `.pdm.toml`, `.pdm-python`, `.pdm-build/` | 110–118 |

Sources: [.gitignore:1-27](), [.gitignore:29-52](), [.gitignore:71-76](), [.gitignore:110-118](), [.gitignore:130-136](), [.gitignore:146-171]()

Several lockfiles are mentioned only in comments rather than actively ignored: `Pipfile.lock`, `uv.lock`, `poetry.lock`, and `pdm.lock`. The active patterns in that section include `.pdm.toml`, `.pdm-python`, and `.pdm-build/`. This distinction matters when interpreting repository policy: commented examples do not exclude those lockfiles.  
Sources: [.gitignore:90-118]()

### Ignore-pattern categories mapped to `.gitignore`

**Diagram: Ignore conventions mapped to their file sections**

```mermaid
flowchart TD
    IgnorePolicy[".gitignore conventions"] --> PythonGenerated["Python generated files"]
    PythonGenerated --> BytecodePatterns[".gitignore:2-4"]
    IgnorePolicy --> BuildArtifacts["Build and packaging output"]
    BuildArtifacts --> PackagingPatterns[".gitignore:9-27"]
    IgnorePolicy --> TestArtifacts["Test and coverage output"]
    TestArtifacts --> TestPatterns[".gitignore:39-52"]
    IgnorePolicy --> LocalEnvironments["Local environments"]
    LocalEnvironments --> EnvironmentPatterns[".gitignore:130-136"]
    IgnorePolicy --> ToolState["Tool caches and settings"]
    ToolState --> ToolPatterns[".gitignore:149-171"]
```

Sources: [.gitignore:1-4](), [.gitignore:9-27](), [.gitignore:39-52](), [.gitignore:130-136](), [.gitignore:149-171]()

---

# Page: Usage and Output Formats

# Usage and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.DS_Store](docs/.DS_Store)
- [docs/demo.gif](docs/demo.gif)

</details>



This page details the usage of the "Copy as YARA" plugin, explaining how to access its functionalities through the Binary Ninja UI and illustrating the different output formats available.

To use the plugin, first select the desired disassembly in any Binary Ninja view. Then, navigate to `Plugins > Copy for YARA > [Options]` to choose an output format. The formatted text will be automatically copied to your clipboard [README.md:13-14]().

## Menu Commands and Output Formats

The plugin provides four distinct menu commands, each corresponding to a specific YARA output format. These options are accessible under `Plugins > Copy for YARA`.

### 1. Normal

The "Normal" option copies the selected bytes with comments, representing each instruction, but without any address wildcarding [README.md:50-51](). This format is useful when exact byte sequences are required and addresses are not expected to vary.

**Example Output:**

```
49 8b 5e 08           // mov     rbx, qword [r14+0x8]
48 8d bd 48 ff ff ff  // lea     rdi, [rbp-0xb8 {var_c0}]
4c 89 fe              // mov     rsi, r15
4c 89 f2              // mov     rdx, r14
e8 ff 0c 00 00        // call    sub_1000ca056
```
Sources: [README.md:52-59]()

### 2. Address Wildcards

The "Address Wildcards" option attempts to replace potential address tokens within instructions with wildcards (`??`) [README.md:16-17](). This makes the generated YARA rule more robust against minor code changes, such as recompilations or relocations, that might alter absolute or relative addresses. The wildcarding strategy is architecture-dependent.

**x86 Example Output:**

```
49 8b 5e 08           // mov     rbx, qword [r14+0x8]
48 8d bd 48 ff ff ff  // lea     rdi, [rbp-0xb8 {var_c0}]
4c 89 fe              // mov     rsi, r15
4c 89 f2              // mov     rdx, r14
e8 ?? ?? ?? ??        // call    sub_1000ca056
```

**ARM Example Output:**

```
f7 03 01 aa  // mov     x23, x1
e0 03 01 aa  // mov     x0, x1
ca ?? ?? ??  // bl      sub_100128728
f9 03 00 aa  // mov     x25, x0
f8 03 01 aa  // mov     x24, x1
9a ?? ?? ??  // bl      sub_1001bd674
f9 03 00 36  // tbz     w25, #0, 0x10012788c
```
Sources: [README.md:19-39]()

### 3. Compact Format

The "Compact Format" option outputs only the hexadecimal bytes of the selected assembly, concatenated into a single string, without any comments or line breaks [README.md:42-43](). This format is suitable for direct inclusion into YARA rules where a concise byte string is preferred.

**Example Output:**

```
49 8b 5e 08 48 8d bd 48 ff ff ff 4c 89 fe 4c 89 f2 e8 ff 0c 00 00
```
Sources: [README.md:45-47]()

### 4. Full Rule

The "Full Rule" option generates a complete YARA rule template, including `meta`, `strings`, and `condition` sections [README.md:61-62](). The `meta` section includes a description and the architecture. The selected bytes (with wildcarding applied if chosen) are placed into a string variable named `$bytes`. The `condition` section simply checks for the presence of `$bytes`.

**Example Output:**

```yara
rule binary_ninja_export {
    meta:
        description = "Auto generated by Binary Ninja YARA plugin"
        architecture = "aarch64"

    strings:
        $bytes = { f7 03 01 aa e0 03 01 aa ca ?? ?? ?? f9 03 00 aa f8 03 01 aa 9a ?? ?? ?? f9 03 00 36 }

    condition:
        $bytes
}
```
Sources: [README.md:64-77]()

## Demo

The following GIF demonstrates the usage of the plugin within Binary Ninja, showcasing the selection process and the application of different output formats.

![demo](/docs/demo.gif)
Sources: [README.md:81](), [docs/demo.gif:1-27]()

---

# Page: Plugin Entry Point and Export Flow

# Plugin Entry Point and Export Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [exporter.py](exporter.py)

</details>



This page describes how the `copy-as-yara` plugin registers its commands within Binary Ninja and how an export request, initiated by a user selecting one of these commands, flows through the plugin to generate and export the YARA pattern. It provides a high-level overview of the key components involved in this process, with detailed explanations deferred to child pages.

## Command Registration

The plugin integrates with Binary Ninja by registering its commands using `binaryninja.plugin.PluginCommand.register()` [__init__.py:35-51](). These registrations define the menu entries visible to the user and associate them with specific handler functions. Each handler function is responsible for orchestrating the YARA export process based on the user's selection.

For details, see [Command Registration (__init__.py)](#2.1).

### Plugin Command Registration Diagram
```mermaid
graph TD
    A[Binary Ninja Plugin System] --> B(PluginCommand.register);
    B -- "Copy for YARA\\Normal" --> C{export_normal};
    B -- "Copy for YARA\\Address Wildcards" --> D{export_with_wildcards};
    B -- "Copy for YARA\\Complete Rule" --> E{export_as_rule};
    B -- "Copy for YARA\\Compact Format" --> F{export_compact};

    C -- "wildcarding=False, format_type='default'" --> G[YaraExporter.export_to_clipboard];
    D -- "wildcarding=True, format_type='default'" --> G;
    E -- "wildcarding=True, format_type='rule'" --> G;
    F -- "wildcarding=False, format_type='compact'" --> G;

    style A fill:#ececff,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ccf,stroke:#333,stroke-width:2px;
    style D fill:#ccf,stroke:#333,stroke-width:2px;
    style E fill:#ccf,stroke:#333,stroke-width:2px;
    style F fill:#ccf,stroke:#333,stroke-width:2px;
    style G fill:#cfc,stroke:#333,stroke-width:2px;
```
Sources: [__init__.py:34-51]()

## Selection Context

Once a command is invoked, the first step in the export flow is to capture the current selection context from Binary Ninja's UI. The `SelectionContext` class [exporter.py:21]() is responsible for extracting information such as the active function and the selected address range. This context is crucial for determining which instructions need to be processed for YARA generation. The `SelectionContext` also performs validation to ensure that a meaningful selection exists before proceeding.

For details, see [Selection Context](#2.2).

## YaraExporter and Clipboard

The `YaraExporter` class [exporter.py:9]() orchestrates the entire export process. It takes the `BinaryView` as input during initialization and uses a `YaraGenerator` instance to perform the core YARA pattern generation. The `export_to_clipboard()` method [exporter.py:17-49]() is the central function that handles the flow: it retrieves the `SelectionContext`, extracts instructions, applies wildcarding if requested, formats the output, and finally copies the generated YARA text to the system clipboard using `PySide6.QtGui.QGuiApplication.clipboard()` [exporter.py:43-44](). Error logging is integrated throughout this process to provide feedback on any issues encountered.

For details, see [YaraExporter and Clipboard](#2.3).

### Export Flow Diagram
```mermaid
graph TD
    A[User Clicks Plugin Command] --> B{export_normal/export_with_wildcards/export_as_rule/export_compact};
    B --> C[YaraExporter(bv)];
    C --> D[YaraExporter.export_to_clipboard(wildcarding, format_type)];
    D -- "1. Get SelectionContext" --> E[SelectionContext.from_current_context()];
    E -- "2. Validate Context" --> F{context.is_valid()};
    F -- "Invalid" --> G[log_error("No valid selection!")];
    F -- "Valid" --> H[YaraGenerator.extract_instructions(context)];
    H -- "3. Extract Instructions" --> I{Extraction Success?};
    I -- "Fail" --> J[log_error("Failed to extract instructions")];
    I -- "Success" --> K[YaraGenerator.apply_wildcards(wildcarding)];
    K -- "4. Apply Wildcards" --> L[YaraGenerator.format_as_yara(format_type)];
    L -- "5. Format as YARA" --> M{Formatting Success?};
    M -- "Fail" --> N[log_error("Failed to generate YARA pattern")];
    M -- "Success" --> O[QGuiApplication.clipboard().setText(yara_text)];
    O -- "6. Copy to Clipboard" --> P[log_debug("Copied ...")];

    style A fill:#ececff,stroke:#333,stroke-width:2px;
    style B fill:#ccf,stroke:#333,stroke-width:2px;
    style C fill:#cfc,stroke:#333,stroke-width:2px;
    style D fill:#cfc,stroke:#333,stroke-width:2px;
    style E fill:#f9f,stroke:#333,stroke-width:2px;
    style F fill:#f9f,stroke:#333,stroke-width:2px;
    style G fill:#fcc,stroke:#333,stroke-width:2px;
    style H fill:#f9f,stroke:#333,stroke-width:2px;
    style I fill:#f9f,stroke:#333,stroke-width:2px;
    style J fill:#fcc,stroke:#333,stroke-width:2px;
    style K fill:#f9f,stroke:#333,stroke-width:2px;
    style L fill:#f9f,stroke:#333,stroke-width:2px;
    style M fill:#f9f,stroke:#333,stroke-width:2px;
    style N fill:#fcc,stroke:#333,stroke-width:2px;
    style O fill:#f9f,stroke:#333,stroke-width:2px;
    style P fill:#ccf,stroke:#333,stroke-width:2px;
```
Sources: [__init__.py:9-30](), [exporter.py:17-49]()

---

# Page: Command Registration (__init__.py)

# Command Registration (__init__.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [old_init.py](old_init.py)

</details>



This page details how the "Copy as YARA" plugin registers its commands within Binary Ninja, focusing on the `__init__.py` file. It covers the `PluginCommand.register` calls, the handler functions associated with each command, and how these handlers map user selections to specific wildcarding and formatting options.

## Plugin Command Registration

The `__init__.py` file serves as the entry point for the Binary Ninja plugin. It defines the functions that will be executed when a user selects one of the plugin's commands from the Binary Ninja UI. The `register_plugin` function orchestrates the registration of these commands using `PluginCommand.register` [__init__.py:34-51]().

Each `PluginCommand.register` call takes three primary arguments:
1.  **Menu Path**: A string defining where the command will appear in the Binary Ninja menu. For this plugin, all commands are nested under "Copy for YARA\\" [__init__.py:36, 40, 45, 49]().
2.  **Description**: A brief string describing the command's functionality, displayed in the UI [__init__.py:36, 41, 46, 50]().
3.  **Handler Function**: The Python function to be executed when the command is invoked [__init__.py:36, 42, 47, 51](). This function receives a `BinaryView` object as its sole argument.

The `register_plugin` function is called directly at the end of the `__init__.py` file to ensure commands are registered when the plugin loads [__init__.py:54]().

### Command Registration Flow

```mermaid
graph TD
    A["Binary Ninja Plugin Load"] --> B["__init__.py executed"]
    B --> C["register_plugin() called"]
    C --> D["PluginCommand.register('Copy for YARA\\Normal', ..., export_normal)"]
    C --> E["PluginCommand.register('Copy for YARA\\Address Wildcards', ..., export_with_wildcards)"]
    C --> F["PluginCommand.register('Copy for YARA\\Complete Rule', ..., export_as_rule)"]
    C --> G["PluginCommand.register('Copy for YARA\\Compact Format', ..., export_compact)"]
    D --> H["'Copy for YARA\\Normal' menu item available"]
    E --> I["'Copy for YARA\\Address Wildcards' menu item available"]
    F --> J["'Copy for YARA\\Complete Rule' menu item available"]
    G --> K["'Copy for YARA\\Compact Format' menu item available"]
```
Sources: [__init__.py:34-54]()

## Command Handler Functions

The `__init__.py` file defines four handler functions, each corresponding to a specific menu command. These functions are responsible for instantiating a `YaraExporter` and calling its `export_to_clipboard` method with appropriate parameters to control wildcarding and output format.

### `export_normal`

This handler exports the selected disassembly as a YARA pattern without applying any wildcards [__init__.py:9-12](). It creates a `YaraExporter` instance and calls `export_to_clipboard` with `wildcarding=False`.

### `export_with_wildcards`

This handler exports the selected disassembly as a YARA pattern, replacing addresses with wildcards [__init__.py:15-18](). It instantiates `YaraExporter` and calls `export_to_clipboard` with `wildcarding=True`.

### `export_as_rule`

This handler generates a complete YARA rule from the selected disassembly [__init__.py:21-24](). It uses `YaraExporter` and calls `export_to_clipboard` with `wildcarding=True` and `format_type="rule"`.

### `export_compact`

This handler exports the selected disassembly as a compact hexadecimal pattern [__init__.py:27-30](). It uses `YaraExporter` and calls `export_to_clipboard` with `wildcarding=False` and `format_type="compact"`.

### Handler Function Data Flow

```mermaid
graph TD
    subgraph "Binary Ninja UI"
        A["User selects 'Copy for YARA\\Normal'"]
        B["User selects 'Copy for YARA\\Address Wildcards'"]
        C["User selects 'Copy for YARA\\Complete Rule'"]
        D["User selects 'Copy for YARA\\Compact Format'"]
    end

    subgraph "__init__.py"
        E[export_normal(bv)]
        F[export_with_wildcards(bv)]
        G[export_as_rule(bv)]
        H[export_compact(bv)]
    end

    subgraph "YaraExporter (from .exporter)"
        I[YaraExporter(bv)]
        J[export_to_clipboard(wildcarding=False, format_type="default")]
        K[export_to_clipboard(wildcarding=True, format_type="default")]
        L[export_to_clipboard(wildcarding=True, format_type="rule")]
        M[export_to_clipboard(wildcarding=False, format_type="compact")]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    E --> I
    F --> I
    G --> I
    H --> I

    I --> J
    E -- "Calls" --> J
    F -- "Calls" --> K
    G -- "Calls" --> L
    H -- "Calls" --> M

    J --> N["Clipboard (Normal Output)"]
    K --> O["Clipboard (Wildcarded Output)"]
    L --> P["Clipboard (Complete YARA Rule)"]
    M --> Q["Clipboard (Compact Hex Output)"]
```
Sources: [__init__.py:9-30]()

## Parameter Mapping to `YaraExporter`

The `export_to_clipboard` method of the `YaraExporter` class is central to the plugin's functionality. The handler functions in `__init__.py` effectively map the user's menu selection to specific `wildcarding` and `format_type` parameters for this method.

| Menu Command                 | Handler Function          | `wildcarding` Parameter | `format_type` Parameter |
| :--------------------------- | :------------------------ | :---------------------- | :---------------------- |
| `Copy for YARA\Normal`       | `export_normal`           | `False`                 | `"default"` (implicit)  |
| `Copy for YARA\Address Wildcards` | `export_with_wildcards`   | `True`                  | `"default"` (implicit)  |
| `Copy for YARA\Complete Rule` | `export_as_rule`          | `True`                  | `"rule"`                |
| `Copy for YARA\Compact Format` | `export_compact`          | `False`                 | `"compact"`             |

Sources: [__init__.py:9-30]()

---

# Page: Selection Context

# Selection Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [context.py](context.py)

</details>



The `SelectionContext` class is responsible for capturing the currently active function and the user's selected address range within the Binary Ninja UI. This information is crucial for the YARA rule generation process, as it defines the scope of instructions to be extracted and analyzed. This page details its implementation, how it integrates with Binary Ninja's UI context, and its validation mechanism.

## Capturing UI Context

The `SelectionContext` class acts as an adapter to extract relevant information from Binary Ninja's UI context objects. When a user initiates a "Copy as YARA" action, the plugin needs to know which function is currently being viewed and what specific range of bytes or instructions the user has highlighted.

### `SelectionContext` Class

The `SelectionContext` class [context.py:6-28]() is initialized with a `UIActionContext` object.

```python
class SelectionContext:
    def __init__(self, context: UIActionContext):
        self.function = context.function
        if context.address is not None and isinstance(context.length, int):
            self.selection = (context.address, context.address + context.length)
        else:
            self.selection = None
```

*   **`__init__(self, context: UIActionContext)`**: The constructor takes a `UIActionContext` [context.py:9]() as input.
    *   It directly assigns `context.function` to `self.function` [context.py:10](). This captures the `Function` object currently active in the UI.
    *   It then attempts to determine the selected address range. If `context.address` is not `None` and `context.length` is an integer, it calculates the `self.selection` tuple as `(start_address, end_address)` [context.py:11-12](). Otherwise, `self.selection` is set to `None` [context.py:14]().

### Retrieving Current Context

The `from_current_context` class method [context.py:17-24]() provides a convenient way to instantiate `SelectionContext` from the currently active Binary Ninja UI.

```python
    @classmethod
    def from_current_context(cls) -> "SelectionContext":
        """Get the current selection context from Binary Ninja UI"""
        ctx = UIContext.activeContext()
        handler = ctx.contentActionHandler()
        if handler:
            action_context = handler.actionContext()
            return cls(action_context)
        return None
```

*   **`UIContext.activeContext()`**: This Binary Ninja API call retrieves the currently active `UIContext` [context.py:19]().
*   **`ctx.contentActionHandler()`**: From the `UIContext`, the `contentActionHandler()` is obtained [context.py:20](). This handler is responsible for providing context-specific actions.
*   **`handler.actionContext()`**: If a handler exists, its `actionContext()` method is called to get the `UIActionContext` [context.py:22](), which contains details about the current selection and function.
*   Finally, a new `SelectionContext` instance is created using this `action_context` [context.py:23](). If no handler is found, `None` is returned [context.py:24]().

### Selection Context Data Flow

The following diagram illustrates how the `SelectionContext` is derived from the Binary Ninja UI components.

```mermaid
graph TD
    A["User Action (e.g., Right-Click)"] --> B["Binary Ninja UI"]
    B --> C["UIContext.activeContext()"]
    C --> D["UIContext.contentActionHandler()"]
    D -- "if handler exists" --> E["ContentActionHandler.actionContext()"]
    E --> F["UIActionContext"]
    F -- "context.function" --> G["SelectionContext.function"]
    F -- "context.address, context.length" --> H["SelectionContext.selection"]
    G & H --> I["SelectionContext instance"]
```
Title: Selection Context Data Flow
Sources: [context.py:17-24]()

## Validation

Before proceeding with YARA rule generation, it's essential to ensure that the captured selection context is valid. A valid context implies that both an active function and a defined selection range are present.

### `is_valid()` Method

The `is_valid()` method [context.py:26-28]() performs this check.

```python
    def is_valid(self) -> bool:
        """Check if the selection context is valid"""
        return self.function is not None and self.selection is not None
```

*   It returns `True` only if both `self.function` and `self.selection` are not `None` [context.py:28](). If either is missing, it indicates an invalid context, and the YARA generation process should not proceed.

### Integration with `YaraExporter`

The `SelectionContext` is typically the first step in the `YaraExporter`'s workflow. The `YaraExporter` will obtain a `SelectionContext` and then call `is_valid()` to determine if it can proceed.

```mermaid
graph TD
    A["User Initiates 'Copy as YARA'"] --> B["PluginCommand.register Handler"]
    B --> C["YaraExporter.export_to_clipboard()"]
    C --> D["SelectionContext.from_current_context()"]
    D --> E["SelectionContext instance"]
    E --> F["SelectionContext.is_valid()"]
    F -- "False" --> G["Error/Abort"]
    F -- "True" --> H["YaraGenerator.generate_yara_rule()"]
```
Title: Selection Context in Export Workflow
Sources: [context.py:26-28]()

Sources:
[context.py:6-28]()

---

# Page: YaraExporter and Clipboard

# YaraExporter and Clipboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporter.py](exporter.py)

</details>



This page details the `YaraExporter` class, which orchestrates the process of generating YARA patterns and copying them to the system clipboard. It covers the `export_to_clipboard` method's workflow, error handling, and the integration with PySide6's `QGuiApplication` for clipboard operations.

## YaraExporter Class

The `YaraExporter` class [exporter.py:9-10]() is the primary entry point for initiating the YARA pattern generation and export process. It encapsulates the `YaraGenerator` [exporter.py:14]() and manages the overall flow from selection context acquisition to clipboard output.

### Initialization

The constructor `__init__` [exporter.py:12-14]() takes a `BinaryView` object as input, which is then passed to the `YaraGenerator` instance it creates.

Sources:
* [exporter.py:9-14]()

### `export_to_clipboard` Method

The `export_to_clipboard` method [exporter.py:16-49]() is responsible for the entire export pipeline. It takes two parameters: `wildcarding` (a boolean indicating whether to apply wildcards) and `format_type` (a string specifying the desired output format).

The method performs the following steps:

1.  **Context Acquisition**: It first obtains the current selection context using `SelectionContext.from_current_context()` [exporter.py:21](). If the context is invalid, an error is logged, and the process stops [exporter.py:23-25]().
2.  **Instruction Extraction**: It calls `self.generator.extract_instructions(context)` [exporter.py:28]() to retrieve the selected instructions. Failure to extract instructions results in an error log and termination [exporter.py:29-30]().
3.  **Wildcard Application**: If `wildcarding` is `True`, `self.generator.apply_wildcards(wildcarding)` is invoked to modify instruction bytes for wildcarding [exporter.py:33]().
4.  **YARA Formatting**: The extracted and potentially wildcarded instructions are then formatted into a YARA string using `self.generator.format_as_yara(format_type)` [exporter.py:36](). If the generation fails, an error is logged [exporter.py:38-40]().
5.  **Clipboard Copy**: The generated YARA text is copied to the system clipboard using `QGuiApplication.clipboard().setText(yara_text)` [exporter.py:43-44]().
6.  **Logging**: A debug message is logged indicating the number of instructions copied [exporter.py:46-48]().

#### `export_to_clipboard` Data Flow
```mermaid
sequenceDiagram
    participant UI as "Binary Ninja UI"
    participant EX as "YaraExporter"
    participant SC as "SelectionContext"
    participant YG as "YaraGenerator"
    participant CB as "System Clipboard"

    UI->>EX: export_to_clipboard(wildcarding, format_type)
    EX->>SC: from_current_context()
    SC-->>EX: context (SelectionContext)
    alt Invalid Context
        EX->>EX: log_error("No valid selection!")
        EX-->>UI: False
    end
    EX->>YG: extract_instructions(context)
    alt Extraction Failed
        YG-->>EX: False
        EX->>EX: log_error("Failed to extract instructions...")
        EX-->>UI: False
    end
    YG-->>EX: True (instructions stored internally)
    EX->>YG: apply_wildcards(wildcarding)
    YG-->>EX: (instructions modified internally)
    EX->>YG: format_as_yara(format_type)
    YG-->>EX: yara_text (str)
    alt Formatting Failed
        EX->>EX: log_error("Failed to generate YARA pattern")
        EX-->>UI: False
    end
    EX->>CB: setText(yara_text)
    EX->>EX: log_debug("Copied X instructions...")
    EX-->>UI: True
```
Sources:
* [exporter.py:16-49]()
* [exporter.py:21]()
* [exporter.py:23-25]()
* [exporter.py:28]()
* [exporter.py:29-30]()
* [exporter.py:33]()
* [exporter.py:36]()
* [exporter.py:38-40]()
* [exporter.py:43-44]()
* [exporter.py:46-48]()

## Clipboard Usage with PySide6

The plugin leverages PySide6 for interacting with the system clipboard. Specifically, `QGuiApplication.clipboard()` [exporter.py:43]() is used to obtain a reference to the global clipboard object. The `setText()` method of this object is then called to place the generated YARA pattern onto the clipboard [exporter.py:44](). This ensures cross-platform compatibility for clipboard operations within the Binary Ninja environment.

Sources:
* [exporter.py:3]()
* [exporter.py:43-44]()

## Error Logging

Throughout the `export_to_clipboard` method, `binaryninja.log.log_error` [exporter.py:2]() is used to report issues such as invalid selections, failures in instruction extraction, or problems during YARA pattern generation. Debug information, such as the number of instructions copied, is logged using `binaryninja.log.log_debug` [exporter.py:2]().

Sources:
* [exporter.py:2]()
* [exporter.py:24]()
* [exporter.py:29]()
* [exporter.py:39]()
* [exporter.py:46-48]()

## `YaraExporter` Class Diagram
```mermaid
classDiagram
    class YaraExporter {
        -BinaryView bv
        -YaraGenerator generator
        +__init__(bv: BinaryView)
        +export_to_clipboard(wildcarding: bool, format_type: str): bool
    }
    class YaraGenerator {
        +extract_instructions(context: SelectionContext): bool
        +apply_wildcards(wildcarding: bool)
        +format_as_yara(format_type: str): str
    }
    class SelectionContext {
        +from_current_context(): SelectionContext
        +is_valid(): bool
    }
    class QGuiApplication {
        +clipboard(): QClipboard
    }
    class QClipboard {
        +setText(text: str)
    }
    class BinaryView {
        // ...
    }

    YaraExporter "1" *-- "1" YaraGenerator : "uses"
    YaraExporter --> SelectionContext : "creates/uses"
    YaraExporter --> QGuiApplication : "uses"
    YaraGenerator --> BinaryView : "uses"
```
Sources:
* [exporter.py:9-14]()
* [exporter.py:16-49]()
* [exporter.py:21]()
* [exporter.py:28]()
* [exporter.py:33]()
* [exporter.py:36]()
* [exporter.py:43]()

---

# Page: Core Generation Engine

# Core Generation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generator.py](generator.py)
- [instruction.py](instruction.py)

</details>



This page provides a high-level overview of the core components responsible for generating YARA signatures within the `copy-as-yara` plugin. It focuses on the `YaraGenerator` class, which orchestrates the entire process from extracting instructions to applying wildcards and formatting the final output. We will also introduce the `InstructionInfo` data model, which represents individual instructions and their associated metadata.

For detailed information on each stage of the generation process, please refer to the child pages linked below.

## YaraGenerator Pipeline

The `YaraGenerator` class [generator.py:11-14]() is the central orchestrator for creating YARA signatures. It takes a `BinaryView` object upon initialization [generator.py:14-20]() and manages the sequence of operations required to transform selected instructions into a YARA rule. The pipeline consists of three main stages: instruction extraction, wildcard application, and YARA formatting.

### Diagram: YaraGenerator Pipeline Overview

```mermaid
graph TD
    A[SelectionContext] --> B{YaraGenerator.extract_instructions};
    B -- "List of InstructionInfo" --> C{YaraGenerator.apply_wildcards};
    C -- "Mutated InstructionInfo.hex_str" --> D{YaraGenerator.format_as_yara};
    D -- "Formatted YARA String" --> E[YaraExporter.export_to_clipboard];

    subgraph "YaraGenerator Class"
        B; C; D;
    end
```
Sources: [generator.py:11-72]()

The `extract_instructions` method [generator.py:21-56]() is responsible for reading the raw instruction bytes from the `BinaryView` based on the user's selection. These raw bytes are then encapsulated into `InstructionInfo` objects. Following extraction, `apply_wildcards` [generator.py:58-65]() selectively modifies the hexadecimal representation of these instructions to introduce wildcards, depending on the user's preference and the instruction's architecture. Finally, `format_as_yara` [generator.py:67-72]() takes the processed `InstructionInfo` objects and converts them into a human-readable YARA rule string using a specialized formatter.

For a detailed breakdown of each step, including instruction size computation and byte reads from `BinaryView`, see [YaraGenerator Pipeline](#3.1).

Sources: [generator.py:21-72]()

## InstructionInfo Data Model

The `InstructionInfo` class [instruction.py:4-5]() serves as the data model for representing a single instruction within the `copy-as-yara` plugin. Each instance stores crucial information about an instruction, including its memory address, raw bytes, mnemonic, and tokenized representation.

### Diagram: InstructionInfo Data Model

```mermaid
classDiagram
    class InstructionInfo {
        +int address
        +bytes bytes_data
        +str mnemonic
        +List~Any~ tokens
        +str hex_str
        +str formatted_hex()
    }
```
Sources: [instruction.py:4-20]()

The `hex_str` field [instruction.py:14]() is particularly important as it holds the hexadecimal string representation of the instruction's bytes. This field is directly manipulated by the wildcarding process. The `formatted_hex()` method [instruction.py:16-20]() provides a convenient way to retrieve a space-separated hexadecimal string, which is often used in the final YARA output.

For a comprehensive understanding of the `InstructionInfo` fields and how wildcards mutate the `hex_str`, refer to [InstructionInfo Data Model](#3.2).

Sources: [instruction.py:4-20]()

---

# Page: YaraGenerator Pipeline

# YaraGenerator Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generator.py](generator.py)

</details>



This page details the core YARA generation pipeline implemented by the `YaraGenerator` class. It covers the steps involved in extracting instructions from a Binary Ninja selection, applying architecture-specific wildcards, and formatting the resulting instruction data into a YARA rule string. Key aspects include instruction size computation, byte reading from `BinaryView`, and the interaction with `InstructionInfo` objects.

## YaraGenerator Class Overview

The `YaraGenerator` class [generator.py:11-11]() orchestrates the process of converting a selected range of instructions within Binary Ninja into a YARA signature. It initializes with a `BinaryView` object, capturing the architecture details, and prepares to store a list of `InstructionInfo` objects. It also obtains an appropriate `WildcardHandler` based on the architecture [generator.py:19-19]().

```mermaid
graph TD
    subgraph "YaraGenerator Pipeline"
        A[YaraGenerator.init(bv)] --> B{bv.arch.name};
        B --> C[get_wildcard_handler(bv)];
        C --> D[self.wildcard_handler];
        D --> E[self.inst_list = []];
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
```
"YaraGenerator Initialization"
Sources: [generator.py:11-20]()

## Instruction Extraction

The `extract_instructions` method [generator.py:21-56]() is responsible for populating the `self.inst_list` with `InstructionInfo` objects. It iterates through the basic blocks of the selected function and then through the disassembled instructions within those blocks. For each instruction falling within the user's selection range, it calculates its size and reads the corresponding bytes from the `BinaryView`.

The instruction size is determined by subtracting the current instruction's address from the address of the next instruction [generator.py:41-41](). If it's the last instruction in a block, the size is calculated from the instruction's address to the end of the block [generator.py:43-43](). The raw bytes are then read using `self.bv.read(inst.address, size)` [generator.py:45-45](). An `InstructionInfo` object is created with the address, raw bytes, mnemonic, and tokens, and appended to `self.inst_list` [generator.py:47-54]().

```mermaid
graph TD
    subgraph "Instruction Extraction"
        A[extract_instructions(context)] --> B{context.is_valid()};
        B -- "No" --> F[log_error];
        B -- "Yes" --> C[self.inst_list = []];
        C --> D{For each block in context.function};
        D --> E{For each inst in block.get_disassembly_text()};
        E -- "inst.address in selection" --> G[Calculate size];
        G --> H[bytes_data = self.bv.read(inst.address, size)];
        H --> I[Create InstructionInfo];
        I --> J[self.inst_list.append(inst_info)];
        J --> E;
        E -- "End of instructions" --> D;
        D -- "End of blocks" --> K[Return len(self.inst_list) > 0];
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
"Instruction Extraction Flow"
Sources: [generator.py:21-56]()

## Applying Wildcards

The `apply_wildcards` method [generator.py:58-65]() conditionally applies wildcarding to the extracted instructions. If `wildcarding` is `False`, the method returns immediately [generator.py:60-61](). Otherwise, it iterates through each `InstructionInfo` object in `self.inst_list` and calls the `apply_wildcards` method of the `self.wildcard_handler` [generator.py:63-64](). The `wildcard_handler` is an instance of an architecture-specific `WildcardHandler` obtained during `YaraGenerator` initialization via `get_wildcard_handler` [generator.py:19-19](). This handler modifies the `hex_str` attribute of the `InstructionInfo` objects to introduce wildcards.

```mermaid
graph TD
    subgraph "Wildcard Application"
        A[apply_wildcards(wildcarding)] --> B{wildcarding is False?};
        B -- "Yes" --> C[Return];
        B -- "No" --> D{For each inst in self.inst_list};
        D --> E[self.wildcard_handler.apply_wildcards(inst)];
        E --> D;
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
```
"Wildcard Application Flow"
Sources: [generator.py:58-65]()

## Formatting as YARA

The `format_as_yara` method [generator.py:67-72]() takes the processed list of `InstructionInfo` objects and formats them into a YARA rule string. It first checks if `self.inst_list` is empty [generator.py:68-69](). If not, it retrieves the appropriate formatter based on the `format_type` parameter using `get_formatter` [generator.py:71-71](). Finally, it calls the `format` method of the obtained formatter, passing the `self.inst_list` and the architecture name `self.arch_name` [generator.py:72-72]().

```mermaid
graph TD
    subgraph "YARA Formatting"
        A[format_as_yara(format_type)] --> B{self.inst_list is empty?};
        B -- "Yes" --> C[Return ""];
        B -- "No" --> D[formatter = get_formatter(format_type)];
        D --> E[Return formatter.format(self.inst_list, self.arch_name)];
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
```
"YARA Formatting Flow"
Sources: [generator.py:67-72]()

## Overall YaraGenerator Pipeline

The `YaraGenerator` combines these steps into a coherent pipeline to produce YARA rules.

```mermaid
graph TD
    subgraph "YaraGenerator Pipeline"
        A[YaraGenerator(bv)] --> B[extract_instructions(context)];
        B -- "inst_list populated" --> C[apply_wildcards(wildcarding)];
        C --> D[format_as_yara(format_type)];
        D --> E[YARA Rule String];
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
```
"Overall YaraGenerator Pipeline"
Sources: [generator.py:11-72]()

---

# Page: InstructionInfo Data Model

# InstructionInfo Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instruction.py](instruction.py)

</details>



This page details the `InstructionInfo` data model, which serves as the core representation for individual instructions within the `copy-as-yara` plugin. It covers the fields that store instruction metadata and the `formatted_hex()` method. A key aspect discussed is how wildcarding operations modify the `hex_str` field.

## InstructionInfo Class

The `InstructionInfo` class [instruction.py:4-20]() encapsulates all relevant information for a single instruction extracted from the Binary Ninja view. This object is passed through the `YaraGenerator` pipeline, where its `hex_str` field can be modified by wildcarding handlers.

### Fields

The `InstructionInfo` class has the following fields:

*   `address` (`int`): The virtual address of the instruction [instruction.py:10]().
*   `bytes_data` (`bytes`): The raw byte sequence of the instruction [instruction.py:11]().
*   `mnemonic` (`str`): The instruction's mnemonic (e.g., "mov", "call") [instruction.py:12]().
*   `tokens` (`List[Any]`): A list of Binary Ninja instruction tokens, providing a more granular representation of the instruction's components [instruction.py:13]().
*   `hex_str` (`str`): A string representation of the instruction's bytes in hexadecimal format. This field is initialized from `bytes_data.hex()` [instruction.py:14]() and is the primary target for modification during the wildcarding process.

### `formatted_hex()` Method

The `formatted_hex()` method [instruction.py:16-20]() returns the `hex_str` field with spaces inserted between each byte. This formatting is useful for generating human-readable YARA rule byte patterns.

```python
# Example of formatted_hex() output
# If self.hex_str is "9090c3", formatted_hex() returns "90 90 c3"
```

### Wildcarding and `hex_str`

The `hex_str` field is crucial because it is directly manipulated by the architecture-specific wildcarding handlers. When a wildcarding operation is applied, specific byte pairs within `hex_str` are replaced with `??` to indicate a wildcard. This modification allows the generated YARA rule to match variations of the instruction.

For example, an instruction's `hex_str` might initially be `"e8c0000000"` (a `call` instruction). After wildcarding the address operand, it could become `"e8????????`".

The following diagram illustrates the `InstructionInfo` data model and its key components:

```mermaid
classDiagram
    class InstructionInfo {
        +int address
        +bytes bytes_data
        +str mnemonic
        +List~Any~ tokens
        +str hex_str
        +formatted_hex(): str
    }
    InstructionInfo --> "1" bytes_data : "initializes hex_str"
    InstructionInfo --> "1" hex_str : "modified by wildcarding"
```
Sources: [instruction.py:4-20]()

The next diagram shows the flow of data into the `InstructionInfo` constructor and how `hex_str` is derived and subsequently modified.

```mermaid
graph TD
    subgraph "Binary Ninja API"
        BN_Instruction_Address["Instruction Address (int)"]
        BN_Instruction_Bytes["Instruction Bytes (bytes)"]
        BN_Instruction_Mnemonic["Instruction Mnemonic (str)"]
        BN_Instruction_Tokens["Instruction Tokens (List[Any])"]
    end

    subgraph "copy-as-yara Plugin"
        InstructionInfo_Constructor["InstructionInfo(address, bytes_data, mnemonic, tokens)"]
        InstructionInfo_Object["InstructionInfo Object"]
        InstructionInfo_hex_str["InstructionInfo.hex_str (str)"]
        WildcardHandler_Apply["WildcardHandler.apply_wildcards()"]
        Modified_hex_str["InstructionInfo.hex_str (modified)"]
    end

    BN_Instruction_Address --> InstructionInfo_Constructor
    BN_Instruction_Bytes --> InstructionInfo_Constructor
    BN_Instruction_Mnemonic --> InstructionInfo_Constructor
    BN_Instruction_Tokens --> InstructionInfo_Constructor

    InstructionInfo_Constructor --> InstructionInfo_Object
    InstructionInfo_Object -- "initializes" --> InstructionInfo_hex_str
    InstructionInfo_hex_str -- "passed to" --> WildcardHandler_Apply
    WildcardHandler_Apply -- "modifies" --> Modified_hex_str
```
Sources: [instruction.py:4-14]()

---

# Page: Architecture-Specific Wildcarding

# Architecture-Specific Wildcarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wildcarding/__init__.py](wildcarding/__init__.py)
- [wildcarding/base.py](wildcarding/base.py)

</details>



This page provides an overview of the `wildcarding` package, which is responsible for applying architecture-specific wildcards to instruction bytes. It details how the appropriate wildcard handler is selected based on the target architecture and introduces the base class contract for these handlers. Specific wildcarding strategies for different architectures are covered in child pages.

The `YaraGenerator`'s `apply_wildcards` method [yara_generator.py:46-46]() orchestrates the use of these handlers to modify the `hex_str` field of `InstructionInfo` objects [instruction.py:19-19]().

## WildcardHandler Base and Factory

The `wildcarding` package defines a base class, `WildcardHandler` [wildcarding/base.py:5-5](), which establishes the contract for all architecture-specific wildcarding implementations. This base class requires subclasses to implement the `apply_wildcards` method [wildcarding/base.py:12-14](), which takes an `InstructionInfo` object and modifies its `hex_str` field to include wildcards.

To select the correct handler for a given BinaryView (`bv`), a factory function `get_wildcard_handler` [wildcarding/__init__.py:6-6]() is provided. This function inspects the architecture name of the BinaryView and dispatches to the appropriate concrete `WildcardHandler` implementation. If the architecture is not explicitly handled, it defaults to the `X86WildcardHandler` [wildcarding/__init__.py:17-18]().

For details on the `WildcardHandler` base class and the `get_wildcard_handler` factory function, see [WildcardHandler Base and Factory](#4.1).

### Wildcard Handler Dispatch
```mermaid
graph TD
    subgraph "wildcarding/__init__.py"
        get_wildcard_handler(get_wildcard_handler(bv))
    end

    subgraph "wildcarding/base.py"
        WildcardHandlerBase["WildcardHandler (Base Class)"]
    end

    subgraph "wildcarding/x86.py"
        X86Handler[X86WildcardHandler]
    end

    subgraph "wildcarding/arm.py"
        ArmHandler[ArmWildcardHandler]
    end

    subgraph "wildcarding/mips.py"
        MipsHandler[MipsWildcardHandler]
    end

    get_wildcard_handler --> |bv.arch.name.lower() == "x86"| X86Handler
    get_wildcard_handler --> |bv.arch.name.lower() == "arm" or "aarch64"| ArmHandler
    get_wildcard_handler --> |bv.arch.name.lower() == "mips"| MipsHandler
    get_wildcard_handler --> |Else (Default)| X86Handler

    X86Handler --implements--> WildcardHandlerBase
    ArmHandler --implements--> WildcardHandlerBase
    MipsHandler --implements--> WildcardHandlerBase
```
Sources: [wildcarding/__init__.py:6-18](), [wildcarding/base.py:5-14]()

## x86 / x86_64 Wildcarding

The `X86WildcardHandler` is responsible for applying wildcards to x86 and x86_64 instructions. This handler focuses on common patterns where parts of an instruction, such as immediate values or addresses, are likely to change between different compilations or environments. Key strategies include masking call instruction targets and wildcarding struct-packed addresses using `PossibleAddressToken`s.

For a detailed explanation of the x86/x64 wildcarding strategies, see [x86 / x86_64 Wildcarding](#4.2).

Sources: [wildcarding/__init__.py:10-11]()

## ARM and MIPS Wildcarding

The `ArmWildcardHandler` and `MipsWildcardHandler` provide architecture-specific wildcarding for ARM/AArch64 and MIPS instructions, respectively. These handlers primarily focus on wildcarding branch and link instruction offsets, which are frequently relative and can vary depending on the code's position in memory.

For a detailed explanation of the ARM and MIPS wildcarding strategies, see [ARM and MIPS Wildcarding](#4.3).

Sources: [wildcarding/__init__.py:12-15]()

---

# Page: WildcardHandler Base and Factory

# WildcardHandler Base and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wildcarding/__init__.py](wildcarding/__init__.py)
- [wildcarding/base.py](wildcarding/base.py)

</details>



This page details the foundational `WildcardHandler` base class and the factory function responsible for dispatching to architecture-specific implementations. The `WildcardHandler` defines the contract for applying wildcards to instruction bytes, while the `get_wildcard_handler` factory ensures the correct handler is instantiated based on the BinaryView's architecture.

## WildcardHandler Base Class

The `WildcardHandler` class [wildcarding/base.py:5-14]() serves as an abstract base class for all architecture-specific wildcarding logic. It establishes a common interface for applying wildcards to instruction data.

### Class Definition

```python
class WildcardHandler:
    """Base class for architecture-specific wildcarding"""

    def __init__(self, bv):
        self.bv = bv
        self.arch = bv.arch

    def apply_wildcards(self, inst: InstructionInfo) -> None:
        """Apply wildcards to the instruction bytes"""
        raise NotImplementedError("Subclasses must implement this method")
```
Sources: [wildcarding/base.py:5-14]()

### Key Components

*   `__init__(self, bv)`: The constructor takes a Binary Ninja `BinaryView` object [wildcarding/base.py:8-10]() as an argument, storing it as `self.bv` and its associated architecture as `self.arch`. This provides access to architecture-specific details and the underlying binary data.
*   `apply_wildcards(self, inst: InstructionInfo) -> None`: This is an abstract method that must be implemented by all concrete `WildcardHandler` subclasses [wildcarding/base.py:12-14](). Its purpose is to modify the `hex_str` attribute of an `InstructionInfo` object to introduce YARA wildcards (e.g., `??`). The `InstructionInfo` object contains the instruction's address, original bytes, mnemonic, and tokens, which are all relevant for determining where to apply wildcards.

### WildcardHandler Class Diagram
```mermaid
classDiagram
    class WildcardHandler {
        +bv: BinaryView
        +arch: Architecture
        +__init__(bv)
        +apply_wildcards(inst: InstructionInfo)
    }
    class InstructionInfo {
        +address: int
        +bytes_data: bytes
        +mnemonic: str
        +tokens: List[InstructionTextToken]
        +hex_str: str
        +formatted_hex(): str
    }
    WildcardHandler "1" -- "1" InstructionInfo : modifies >
```
Sources: [wildcarding/base.py:5-14](), [instruction.py:6-20]()

## Wildcard Handler Factory

The `get_wildcard_handler` function [wildcarding/__init__.py:6-18]() acts as a factory, responsible for instantiating the correct `WildcardHandler` subclass based on the architecture of the provided `BinaryView`.

### Function Definition

```python
def get_wildcard_handler(bv):
    """Factory function to get the appropriate wildcard handler"""
    arch_name = bv.arch.name.lower()

    if "x86" in arch_name:
        return X86WildcardHandler(bv)
    elif "arm" in arch_name or "aarch64" in arch_name:
        return ArmWildcardHandler(bv)
    elif "mips" in arch_name:
        return MipsWildcardHandler(bv)
    else:
        # Default to x86 if unknown
        return X86WildcardHandler(bv)
```
Sources: [wildcarding/__init__.py:6-18]()

### Logic and Dispatch

1.  **Architecture Name Extraction**: The function first retrieves the architecture name from the `BinaryView` object and converts it to lowercase [wildcarding/__init__.py:8]().
2.  **Conditional Instantiation**: It then uses a series of `if/elif` statements to check for specific architecture substrings:
    *   If `"x86"` is in `arch_name` (e.g., "x86", "x86_64"), an `X86WildcardHandler` is returned [wildcarding/__init__.py:10-11]().
    *   If `"arm"` or `"aarch64"` is in `arch_name`, an `ArmWildcardHandler` is returned [wildcarding/__init__.py:12-13]().
    *   If `"mips"` is in `arch_name`, a `MipsWildcardHandler` is returned [wildcarding/__init__.py:14-15]().
3.  **x86 Fallback**: If none of the specific architecture checks match, the function defaults to returning an `X86WildcardHandler` [wildcarding/__init__.py:17-18](). This ensures that even for unsupported or unknown architectures, a handler is provided, albeit one designed for x86.

### Wildcard Handler Factory Dispatch Diagram
```mermaid
graph TD
    A[Call get_wildcard_handler(bv)] --> B{bv.arch.name.lower()};
    B --> C{Is "x86" in arch_name?};
    C -- Yes --> D[Return X86WildcardHandler(bv)];
    C -- No --> E{Is "arm" or "aarch64" in arch_name?};
    E -- Yes --> F[Return ArmWildcardHandler(bv)];
    E -- No --> G{Is "mips" in arch_name?};
    G -- Yes --> H[Return MipsWildcardHandler(bv)];
    G -- No --> I[Return X86WildcardHandler(bv) (Fallback)];
```
Sources: [wildcarding/__init__.py:6-18]()

### Integration with YaraGenerator

The `YaraGenerator` utilizes this factory function to obtain the appropriate `WildcardHandler` for the current `BinaryView` [yara_generator.py:40](). This allows the `apply_wildcards` method of the selected handler to be called during the YARA rule generation pipeline, ensuring architecture-specific wildcarding is applied.

Sources: [wildcarding/__init__.py:6-18](), [wildcarding/base.py:5-14]()

---

# Page: x86 / x86_64 Wildcarding

# x86 / x86_64 Wildcarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wildcarding/x86.py](wildcarding/x86.py)

</details>



This page details the implementation of wildcarding strategies specifically for x86 and x86_64 architectures. The primary focus is on masking call instructions and wildcarding address references identified by `InstructionTextTokenType.PossibleAddressToken`.

## X86WildcardHandler Implementation

The `X86WildcardHandler` class [wildcarding/x86.py:7-36]() is responsible for applying architecture-specific wildcards to `InstructionInfo` objects for x86 and x86_64. It inherits from `WildcardHandler` [wildcarding/x86.py:7]() and implements the `apply_wildcards` method [wildcarding/x86.py:10-36]().

### Call Instruction Wildcarding

When a `call` instruction is encountered, the handler applies a specific wildcarding pattern. It preserves the first two hexadecimal characters (representing the opcode) and replaces the rest of the instruction's hexadecimal string with question marks. This ensures that the opcode is matched, but the call target (which is often an address or offset) is wildcarded.

```python
# Handle call instructions
for token in inst.tokens:
    if str(token) == "call":
        # Wildcard most of the instruction (preserve opcode)
        inst.hex_str = inst.hex_str[:2] + "?" * (len(inst.hex_str) - 2)
        return
```
[wildcarding/x86.py:13-17]()

### Possible Address Token Wildcarding

For tokens identified as `InstructionTextTokenType.PossibleAddressToken` [wildcarding/x86.py:20](), the handler attempts to wildcard the address value within the instruction's hexadecimal representation.

The process involves:
1.  **Determining Pointer Size**: The handler checks the architecture name (`self.arch.name`) to determine if it's a 64-bit or 32-bit architecture. If "64" is present in the name, it uses a 64-bit little-endian format (`<Q`); otherwise, it defaults to a 32-bit little-endian format (`<I`) [wildcarding/x86.py:23-26]().
2.  **Converting Address**: The hexadecimal string of the `PossibleAddressToken` is converted to an integer, then packed into bytes using `struct.pack` with the determined format, and finally converted back to a hexadecimal string [wildcarding/x86.py:28-29]().
3.  **Replacing with Wildcards**: The converted address's hexadecimal string is then replaced with an equivalent number of question marks within the `inst.hex_str` [wildcarding/x86.py:32-34](). Error handling is included to skip the process if conversion fails [wildcarding/x86.py:35-36]().

```python
# Handle address references
if token.type == InstructionTextTokenType.PossibleAddressToken:
    try:
        # Handle different pointer sizes based on architecture
        if "64" in self.arch.name:
            fmt = "<Q"  # 64-bit little endian
        else:
            fmt = "<I"  # 32-bit little endian

        addr_value = int(token.text, 16)
        converted_addr = struct.pack(fmt, addr_value).hex()

        # Replace the address with wildcards
        inst.hex_str = inst.hex_str.replace(
            converted_addr, "?" * len(converted_addr)
        )
    except (ValueError, struct.error):
        pass  # Skip if conversion fails
```
[wildcarding/x86.py:20-36]()

### `X86WildcardHandler` Data Flow

```mermaid
graph TD
    A[InstructionInfo inst] --> B{Loop through inst.tokens};
    B -- "token == 'call'" --> C{Wildcard Call Instruction};
    C --> D[inst.hex_str = inst.hex_str[:2] + '?' * (len(inst.hex_str) - 2)];
    B -- "token.type == PossibleAddressToken" --> E{Determine Pointer Size};
    E -- "arch.name contains '64'" --> F[fmt = "<Q"];
    E -- "else" --> G[fmt = "<I"];
    F --> H{Convert Address};
    G --> H;
    H[addr_value = int(token.text, 16); converted_addr = struct.pack(fmt, addr_value).hex()] --> I{Replace Address with Wildcards};
    I[inst.hex_str = inst.hex_str.replace(converted_addr, '?' * len(converted_addr))] --> J[Return];
    C --> J;
    H -- "ValueError or struct.error" --> K[Skip];
    K --> J;

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: `X86WildcardHandler.apply_wildcards` Data Flow**

Sources:
* [wildcarding/x86.py:10-36]()

## Key Classes and Their Roles

```mermaid
classDiagram
    direction LR
    class InstructionInfo {
        +address
        +bytes_data
        +mnemonic
        +tokens
        +hex_str
        +formatted_hex()
    }
    class WildcardHandler {
        <<abstract>>
        +apply_wildcards(inst: InstructionInfo)
    }
    class X86WildcardHandler {
        +apply_wildcards(inst: InstructionInfo)
    }
    class InstructionTextTokenType {
        <<enum>>
        +PossibleAddressToken
        // ... other token types
    }

    WildcardHandler <|-- X86WildcardHandler
    X86WildcardHandler ..> InstructionInfo : modifies hex_str
    X86WildcardHandler ..> InstructionTextTokenType : checks token type
    X86WildcardHandler ..> struct : uses for packing
```
**Diagram: Key Classes and Interactions for x86 Wildcarding**

Sources:
* [wildcarding/x86.py:1-4]()
* [wildcarding/x86.py:7-8]()
* [wildcarding/x86.py:10-11]()
* [wildcarding/x86.py:20]()
* [wildcarding/x86.py:29]()

---

# Page: ARM and MIPS Wildcarding

# ARM and MIPS Wildcarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wildcarding/arm.py](wildcarding/arm.py)
- [wildcarding/mips.py](wildcarding/mips.py)

</details>



This page details the wildcarding strategies implemented for ARM/AArch64 and MIPS architectures within the `copy-as-yara` plugin. The primary goal is to mask out variable parts of instructions, such as branch offsets and address references, to create more robust YARA signatures.

## ARM/AArch64 Wildcarding Strategy

The `ArmWildcardHandler` class [wildcarding/arm.py:7-37]() implements the wildcarding logic for ARM and AArch64 instructions. It focuses on two main types of instruction components: branch instructions and general address references.

### Branch Instruction Wildcarding

For ARM branch instructions (`b`, `bl`, `blx`), the handler preserves the first byte, which typically contains condition codes, and wildcards the rest of the instruction. This allows the YARA signature to match the branch instruction regardless of its target offset.

**Example:**
An ARM `bl` instruction might look like `eb000000` (hex). After wildcarding, it becomes `eb??????`.

```python
# wildcarding/arm.py
# ...
            if str(token) in ["b", "bl", "blx"]:
                # For ARM, preserve the first byte (condition codes)
                inst.hex_str = inst.hex_str[:2] + "?" * (len(inst.hex_str) - 2)
                return
# ...
```
Sources: [wildcarding/arm.py:13-18]()

### Address Reference Wildcarding

The handler also identifies and wildcards `InstructionTextTokenType.PossibleAddressToken` types. This is crucial for instructions that embed direct memory addresses, such as `ldr` or `adrp` instructions, where the absolute address value is likely to change between different compilations or memory layouts.

The process involves:
1.  Determining the pointer size based on the architecture name (`64` for AArch64, otherwise 32-bit ARM).
2.  Packing the address value into its byte representation using `struct.pack`.
3.  Converting the packed bytes to a hexadecimal string.
4.  Replacing the original hexadecimal representation of the address within the instruction's `hex_str` with wildcards (`?`).

```python
# wildcarding/arm.py
# ...
            if token.type == InstructionTextTokenType.PossibleAddressToken:
                try:
                    # Handle different pointer sizes based on architecture
                    if "64" in self.arch.name:
                        fmt = "<Q"  # 64-bit little endian
                    else:
                        fmt = "<I"  # 32-bit little endian

                    addr_value = int(token.text, 16)
                    converted_addr = struct.pack(fmt, addr_value).hex()

                    # Replace the address with wildcards
                    inst.hex_str = inst.hex_str.replace(
                        converted_addr, "?" * len(converted_addr)
                    )
                except (ValueError, struct.error):
                    pass  # Skip if conversion fails
# ...
```
Sources: [wildcarding/arm.py:21-37]()

### Diagram: ARM Wildcarding Data Flow

```mermaid
graph TD
    A["InstructionInfo inst"] --> B{Is token a branch instruction?};
    B -- Yes (b, bl, blx) --> C["Preserve first byte: inst.hex_str = inst.hex_str[:2] + '?' * (len(inst.hex_str) - 2)"];
    B -- No --> D{Is token a PossibleAddressToken?};
    D -- Yes --> E{Determine pointer size (32-bit or 64-bit)};
    E --> F["Convert token.text (hex string) to integer addr_value"];
    F --> G["Pack addr_value to bytes (struct.pack)"];
    G --> H["Convert packed bytes to hex string (converted_addr)"];
    H --> I["Replace converted_addr in inst.hex_str with '?' * len(converted_addr)"];
    D -- No --> J["No wildcarding for this token"];
    C --> K["Return"];
    I --> K;
    J --> K;

    style A fill:#ECECFF,stroke:#333,stroke-width:2px;
    style C fill:#D4EDDA,stroke:#28A745,stroke-width:2px;
    style I fill:#D4EDDA,stroke:#28A745,stroke-width:2px;
```
**Diagram: ARM Wildcarding Data Flow**
Sources: [wildcarding/arm.py:10-37]()

## MIPS Wildcarding Strategy

The `MipsWildcardHandler` class [wildcarding/mips.py:7-28]() handles wildcarding for MIPS instructions. Similar to ARM, it targets branch/jump instructions and general address references.

### Jump/Branch Instruction Wildcarding

For MIPS jump and branch instructions (`j`, `jal`, `b`, `beq`, `bne`), the handler preserves the opcode (the first byte) and wildcards the rest of the instruction. This ensures that the YARA signature matches the instruction type regardless of its target.

**Example:**
A MIPS `j` instruction might be `08000000` (hex). After wildcarding, it becomes `08??????`.

```python
# wildcarding/mips.py
# ...
            if str(token) in ["j", "jal", "b", "beq", "bne"]:
                # Preserve opcode
                inst.hex_str = inst.hex_str[:2] + "?" * (len(inst.hex_str) - 2)
                return
# ...
```
Sources: [wildcarding/mips.py:13-18]()

### Address Reference Wildcarding

MIPS address references, identified by `InstructionTextTokenType.PossibleAddressToken`, are also wildcarded. The process is similar to ARM, but MIPS typically uses 32-bit addresses, so the `struct.pack` format is fixed to `<I` (32-bit little-endian).

The steps are:
1.  Pack the address value into its 32-bit little-endian byte representation.
2.  Convert the packed bytes to a hexadecimal string.
3.  Replace the original hexadecimal representation of the address within the instruction's `hex_str` with wildcards.

```python
# wildcarding/mips.py
# ...
            if token.type == InstructionTextTokenType.PossibleAddressToken:
                try:
                    converted_addr = struct.pack("<I", int(token.text, 16)).hex()
                    inst.hex_str = inst.hex_str.replace(
                        converted_addr, "?" * len(converted_addr)
                    )
                except (ValueError, struct.error):
                    pass  # Skip if conversion fails
# ...
```
Sources: [wildcarding/mips.py:20-28]()

### Diagram: MIPS Wildcarding Data Flow

```mermaid
graph TD
    A["InstructionInfo inst"] --> B{Is token a jump/branch instruction?};
    B -- Yes (j, jal, b, beq, bne) --> C["Preserve opcode: inst.hex_str = inst.hex_str[:2] + '?' * (len(inst.hex_str) - 2)"];
    B -- No --> D{Is token a PossibleAddressToken?};
    D -- Yes --> E["Convert token.text (hex string) to integer"];
    E --> F["Pack integer to 32-bit little-endian bytes (struct.pack('<I', ...))"];
    F --> G["Convert packed bytes to hex string (converted_addr)"];
    G --> H["Replace converted_addr in inst.hex_str with '?' * len(converted_addr)"];
    D -- No --> I["No wildcarding for this token"];
    C --> J["Return"];
    H --> J;
    I --> J;

    style A fill:#ECECFF,stroke:#333,stroke-width:2px;
    style C fill:#D4EDDA,stroke:#28A745,stroke-width:2px;
    style H fill:#D4EDDA,stroke:#28A745,stroke-width:2px;
```
**Diagram: MIPS Wildcarding Data Flow**
Sources: [wildcarding/mips.py:10-28]()

---

# Page: Output Formatters

# Output Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [formatters/__init__.py](formatters/__init__.py)
- [formatters/base.py](formatters/base.py)

</details>



The `formatters` package is responsible for converting a list of processed `InstructionInfo` objects into a YARA rule string. This package defines a common interface for formatters, provides a factory function to retrieve specific formatter implementations, and includes concrete implementations for various output styles.

This page provides a high-level overview of the `formatters` package, including the `BaseFormatter` contract, the `get_formatter` factory function, and the different concrete formatter types available. For detailed information on each component, please refer to the linked child pages.

## BaseFormatter Contract and Factory

All formatters adhere to the `BaseFormatter` abstract interface, which defines a single `format` method. This method takes a list of `InstructionInfo` objects and the architecture name as input, and returns a formatted YARA string. The `get_formatter` factory function acts as a dispatcher, returning the appropriate formatter instance based on a specified `format_type` string. If an unknown `format_type` is provided, it gracefully falls back to the `DefaultFormatter`.

For details on the `BaseFormatter` interface and the `get_formatter` factory, see [BaseFormatter and Factory](#5.1).

```mermaid
graph TD
    subgraph "formatters package"
        A["get_formatter(format_type)"] --> B{format_type};
        B -- "default" --> C[DefaultFormatter];
        B -- "compact" --> D[CompactFormatter];
        B -- "rule" --> E[RuleFormatter];
        B -- "other" --> C;
        C -- "inherits" --> F[BaseFormatter];
        D -- "inherits" --> F;
        E -- "inherits" --> F;
        F -- "abstract method" --> G["format(instructions, arch_name)"];
    end
```
**Diagram: Formatter Factory and Inheritance**

Sources:
[formatters/__init__.py:6-14]()
[formatters/base.py:5-10]()

## Default and Compact Formatters

The `formatters` package includes two basic output styles: `DefaultFormatter` and `CompactFormatter`. The `DefaultFormatter` produces a human-readable output where each instruction's bytes are presented on a new line, often with comments. In contrast, the `CompactFormatter` generates a more condensed output, typically a continuous stream of hexadecimal bytes, suitable for direct inclusion in YARA string definitions without additional commentary.

For a detailed comparison and examples of these formatters, see [Default and Compact Formatters](#5.2).

## Complete Rule Formatter

The `RuleFormatter` is designed to generate a complete YARA rule, encapsulating the formatted instruction bytes within a full rule template. This includes defining `meta` information, `strings` sections, and the `condition` block. It also handles the naming convention for the generated YARA rule.

For an in-depth explanation of the `RuleFormatter`'s capabilities and how it constructs a full YARA rule, see [Complete Rule Formatter](#5.3).

```mermaid
graph TD
    subgraph "YaraGenerator Pipeline"
        A[extract_instructions] --> B[apply_wildcards];
        B --> C{format_as_yara};
    end

    subgraph "format_as_yara (formatters package)"
        C --> D["get_formatter(format_type)"];
        D --> E["BaseFormatter.format(instructions, arch_name)"];
        E -- "Implemented by" --> F[DefaultFormatter];
        E -- "Implemented by" --> G[CompactFormatter];
        E -- "Implemented by" --> H[RuleFormatter];
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Integration of Formatters in the YaraGenerator Pipeline**

Sources:
[formatters/__init__.py:1-3]()
[formatters/__init__.py:6-14]()
[formatters/base.py:5-10]()

---

# Page: BaseFormatter and Factory

# BaseFormatter and Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [formatters/__init__.py](formatters/__init__.py)
- [formatters/base.py](formatters/base.py)

</details>



This page details the `BaseFormatter` abstract class and the `get_formatter` factory function, which together define the interface for output formatting and dispatch the correct formatter based on the requested `format_type`. This system allows the plugin to support various YARA output styles.

## BaseFormatter Abstract Interface

The `BaseFormatter` class [formatters/base.py:5-10]() establishes the contract for all YARA formatters within the plugin. It defines a single abstract method, `format`, which concrete formatter implementations must override.

```python
class BaseFormatter:
    """Base class for YARA formatters"""

    def format(self, instructions: List[InstructionInfo], arch_name: str) -> str:
        """Format instructions into YARA pattern"""
        raise NotImplementedError("Subclasses must implement this method")
```

The `format` method [formatters/base.py:8-10]() takes two arguments:
*   `instructions`: A list of `InstructionInfo` objects [instruction.py:2-2]() representing the processed instructions, potentially with wildcards applied.
*   `arch_name`: A string indicating the architecture name (e.g., "x86", "x86_64", "armv7"). This can be used by formatters that need architecture-specific considerations in their output.

It is expected to return a string containing the formatted YARA pattern.

Sources:
* [formatters/base.py:5-10]()

## Formatter Factory (`get_formatter`)

The `get_formatter` function [formatters/__init__.py:6-14]() acts as a factory, responsible for instantiating and returning the appropriate `BaseFormatter` subclass based on a given `format_type` string.

```python
def get_formatter(format_type):
    """Factory function to get the appropriate formatter"""
    formatters = {
        "default": DefaultFormatter(),
        "compact": CompactFormatter(),
        "rule": RuleFormatter(),
    }

    return formatters.get(format_type, DefaultFormatter())
```

### `get_formatter` Logic

1.  **Mapping**: A dictionary named `formatters` [formatters/__init__.py:8-12]() maps `format_type` strings to instances of concrete formatter classes:
    *   `"default"` maps to `DefaultFormatter()` [formatters/__init__.py:9]().
    *   `"compact"` maps to `CompactFormatter()` [formatters/__init__.py:10]().
    *   `"rule"` maps to `RuleFormatter()` [formatters/__init__.py:11]().
2.  **Dispatch**: The `dict.get()` method [formatters/__init__.py:14]() is used to retrieve the formatter instance associated with the provided `format_type`.
3.  **Default Fallback**: If the `format_type` is not found in the `formatters` dictionary, `DefaultFormatter()` [formatters/__init__.py:14]() is returned as a fallback, ensuring that a valid formatter is always provided.

### `get_formatter` Data Flow
```mermaid
graph TD
    A["User Action (e.g., 'Copy as YARA (Compact)')"] --> B{{"YaraExporter.export_to_clipboard()"}}
    B --> C{"YaraGenerator.format_as_yara(format_type, ...)"}
    C -- "format_type string" --> D["formatters.get_formatter(format_type)"]
    D -- "format_type='default'" --> E["DefaultFormatter()"]
    D -- "format_type='compact'" --> F["CompactFormatter()"]
    D -- "format_type='rule'" --> G["RuleFormatter()"]
    D -- "Unknown format_type" --> E
    E --> H["formatter.format(instructions, arch_name)"]
    F --> H
    G --> H
    H --> I["Formatted YARA String"]
```
Sources:
* [formatters/__init__.py:6-14]()

---

# Page: Default and Compact Formatters

# Default and Compact Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [formatters/compact.py](formatters/compact.py)
- [formatters/default.py](formatters/default.py)

</details>



This page details the implementation of the `DefaultFormatter` and `CompactFormatter` classes, which are responsible for converting a list of `InstructionInfo` objects into a YARA-compatible hexadecimal string. The primary distinction between these two formatters lies in their output style: `DefaultFormatter` provides a human-readable, commented output, while `CompactFormatter` produces a condensed byte stream.

## Default Formatter

The `DefaultFormatter` [formatters/default.py:6-7]() generates a YARA string where each instruction's hexadecimal representation is accompanied by its mnemonic as a comment. This format is designed for readability and ease of understanding the disassembled code within the YARA rule.

The `format` method [formatters/default.py:9-24]() takes a list of `InstructionInfo` objects and the architecture name as input. It first extracts the formatted hexadecimal bytes (`opcodes`) and mnemonics for each instruction [formatters/default.py:13-14](). To ensure a clean, aligned output, it calculates the maximum length of the `opcodes` to determine the necessary padding [formatters/default.py:17](). Finally, it iterates through the `opcodes` and `mnemonics`, constructing a string where each line contains the hexadecimal bytes, followed by spaces for alignment, a `//` comment delimiter, and the instruction's mnemonic [formatters/default.py:20-23]().

```mermaid
graph TD
    A[List of InstructionInfo] --> B{DefaultFormatter.format()};
    B --> C{Extract formatted_hex() and mnemonic};
    C --> D{Calculate padding for alignment};
    D --> E{Iterate and build output string};
    E --> F[Commented Hex String Output];
```
**Default Formatter Data Flow**
Sources: [formatters/default.py:9-24]()

Sources: [formatters/default.py:6-24]()

## Compact Formatter

The `CompactFormatter` [formatters/compact.py:6-7]() provides a more concise output, presenting only the hexadecimal byte stream without any comments or additional formatting. This is useful when a compact representation is preferred, for instance, when the YARA rule needs to be as short as possible.

The `format` method [formatters/compact.py:9-13]() also takes a list of `InstructionInfo` objects and the architecture name. It directly joins the `formatted_hex()` representation of each instruction with a space, resulting in a continuous string of hexadecimal bytes [formatters/compact.py:13]().

```mermaid
graph TD
    A[List of InstructionInfo] --> B{CompactFormatter.format()};
    B --> C{Call inst.formatted_hex() for each instruction};
    C --> D{Join results with spaces};
    D --> E[Compact Hex String Output];
```
**Compact Formatter Data Flow**
Sources: [formatters/compact.py:9-13]()

Sources: [formatters/compact.py:6-13]()

---

# Page: Complete Rule Formatter

# Complete Rule Formatter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [formatters/rule.py](formatters/rule.py)

</details>



The `RuleFormatter` is responsible for generating a complete YARA rule, including `meta`, `strings`, and `condition` sections, from a list of `InstructionInfo` objects. This formatter is used when the "Copy as YARA Rule" command is selected in Binary Ninja.

## Purpose and Scope

This page details the implementation of the `RuleFormatter` class, which constructs a full YARA rule template. It covers how the rule name is derived, how the instruction bytes are formatted into a YARA string, and the overall structure of the generated YARA rule.

## `RuleFormatter` Implementation

The `RuleFormatter` class inherits from `BaseFormatter` [formatters/rule.py:6]() and implements the `format` method [formatters/rule.py:9-36]().

### Data Flow

The `format` method receives a list of `InstructionInfo` objects and the architecture name (`arch_name`). It processes these inputs to construct the YARA rule string.

1.  **Opcode Extraction**: For each `InstructionInfo` object in the input list, its `formatted_hex()` method is called to retrieve the hexadecimal representation of the instruction bytes, potentially including wildcards [formatters/rule.py:13]().
2.  **Hex Pattern Assembly**: The extracted opcodes are joined together with spaces to form the `$bytes` string pattern for the YARA rule [formatters/rule.py:16]().
3.  **Rule Naming**: A default rule name `binary_ninja_export` is used. If the first instruction in the list has a `function_name` attribute (which is populated when the selection is within a function), the rule name is set to `func_` followed by the function's name [formatters/rule.py:19-22]().
4.  **YARA Rule Construction**: A f-string template is used to assemble the complete YARA rule, incorporating the generated `rule_name`, `arch_name`, and `hex_pattern` [formatters/rule.py:24-34]().

### Key Functions and Classes

*   `RuleFormatter` [formatters/rule.py:6-36](): The main class responsible for this formatting type.
*   `format(self, instructions: List[InstructionInfo], arch_name: str) -> str` [formatters/rule.py:9-36](): The core method that performs the formatting.
*   `InstructionInfo.formatted_hex()`: This method (defined in `instruction.py`) provides the hexadecimal string for an instruction, handling any applied wildcards.

### YARA Rule Template

The `RuleFormatter` uses a fixed template for the YARA rule structure:

```yara
rule {rule_name} {
    meta:
        description = "Auto generated by Binary Ninja YARA plugin"
        architecture = "{arch_name}"
        
    strings:
        $bytes = {{ {hex_pattern} }}
        
    condition:
        $bytes
}
```

This template includes:
*   A `meta` section with a description and the architecture.
*   A `strings` section defining a single byte string `$bytes` containing the instruction sequence.
*   A `condition` section that simply requires the `$bytes` string to be present.

### Diagram: `RuleFormatter` Data Flow

```mermaid
graph TD
    A["List[InstructionInfo], arch_name"] --> B{RuleFormatter.format()};
    B --> C["inst.formatted_hex() for each InstructionInfo"];
    C --> D["List of formatted hex strings"];
    D --> E["Join hex strings with spaces (hex_pattern)"];
    B --> F{Check instructions[0].function_name};
    F -- Yes --> G["rule_name = func_{function_name}"];
    F -- No --> H["rule_name = binary_ninja_export"];
    E --> I["YARA Rule Template"];
    G --> I;
    H --> I;
    I --> J["Complete YARA Rule String"];
```
Sources: [formatters/rule.py:9-36]()

### Diagram: `RuleFormatter` Class Structure

```mermaid
classDiagram
    direction LR
    BaseFormatter <|-- RuleFormatter
    class BaseFormatter {
        <<abstract>>
        +format(instructions, arch_name)
    }
    class RuleFormatter {
        +format(instructions: List~InstructionInfo~, arch_name: str): str
        - _get_rule_name(instructions: List~InstructionInfo~): str
        - _build_hex_pattern(instructions: List~InstructionInfo~): str
    }
    class InstructionInfo {
        +formatted_hex(): str
        +function_name: str
    }
    RuleFormatter ..> InstructionInfo : uses
```
Sources: [formatters/rule.py:6-36](), [instruction.py]() (conceptual)

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [formatters/base.py](formatters/base.py)
- [generator.py](generator.py)
- [instruction.py](instruction.py)
- [wildcarding/base.py](wildcarding/base.py)

</details>



This page provides definitions for key terms used within the `copy-as-yara` plugin, Binary Ninja, and YARA, along with references to their implementation in the codebase. The goal is to bridge the gap between conceptual understanding and the actual code.

## Binary Ninja Core Concepts

### `BinaryView`
The `BinaryView` is a core Binary Ninja object representing the loaded binary file. It provides access to the binary's architecture, sections, functions, and raw bytes. In `copy-as-yara`, it's primarily used to read instruction bytes and determine the architecture.
Sources: [generator.py:2-3](), [generator.py:14-17]()

### `UIActionContext`
A Binary Ninja object that provides context about the current UI state when an action is triggered. It contains information such as the active `BinaryView`, the current function, and selection details. The `copy-as-yara` plugin uses it indirectly via `SelectionContext` to get the user's selection.
Sources: [context.py:1-2]()

### `PluginCommand`
A Binary Ninja class used to register new commands that appear in the UI (e.g., in the "Plugins" menu). Each `PluginCommand` is associated with a handler function that is executed when the command is invoked. The `copy-as-yara` plugin registers four `PluginCommand` instances for its different export options.
Sources: [__init__.py:1-2](), [__init__.py:10-13]()

### `arch_name`
A string representing the name of the current architecture (e.g., "x86", "x86_64", "armv7", "aarch64"). This is crucial for dispatching to architecture-specific wildcarding handlers and for including in the YARA rule metadata.
Sources: [generator.py:17](), [wildcarding/base.py:10](), [formatters/rule.py:20]()

## `copy-as-yara` Plugin Components

### `SelectionContext`
A custom class that encapsulates and validates the user's selection within Binary Ninja. It extracts the active function and the start/end addresses of the selected range from the `UIActionContext`. This ensures that the plugin operates on a valid and meaningful selection.
Sources: [context.py:4-27]()

```mermaid
graph TD
    A[UIActionContext] --> B{SelectionContext.from_context()};
    B --> C{Validate Selection};
    C -- Valid --> D[SelectionContext Object];
    C -- Invalid --> E[Error Log];
    D --> F[YaraGenerator.extract_instructions()];
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Selection Context Data Flow**
Sources: [context.py:4-27](), [generator.py:22-25]()

### `YaraGenerator`
The central class responsible for orchestrating the YARA signature generation process. It takes a `BinaryView` and a `SelectionContext`, then performs instruction extraction, wildcard application, and formatting.
Sources: [generator.py:11-13]()

```mermaid
graph TD
    A[SelectionContext] --> B[YaraGenerator.extract_instructions()];
    B --> C[InstructionInfo List];
    C --> D[YaraGenerator.apply_wildcards(wildcarding)];
    D --> E[InstructionInfo List (wildcarded)];
    E --> F[YaraGenerator.format_as_yara(format_type)];
    F --> G[Formatted YARA String];
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: YaraGenerator Pipeline**
Sources: [generator.py:21-72]()

### `InstructionInfo`
A data model class representing a single disassembled instruction. It stores the instruction's address, raw bytes, mnemonic, tokens, and a formatted hexadecimal string (`hex_str`). This object is passed through the generation pipeline, and its `hex_str` field is modified during wildcarding.
Sources: [instruction.py:4-20]()

### `hex_str`
A string field within the `InstructionInfo` class that stores the hexadecimal representation of an instruction's bytes. This string is initially derived from `bytes_data.hex()` and is subsequently modified by `WildcardHandler` implementations to insert `??` for wildcarded bytes.
Sources: [instruction.py:14](), [wildcarding/x86.py:30-31]()

### `YaraExporter`
(Implicitly, this refers to the overall export mechanism, not a specific class named `YaraExporter` in the provided code. The `export_to_clipboard` function in `__init__.py` serves this role.)
The function responsible for taking the generated YARA string and placing it onto the system clipboard. It also handles error logging if the generation fails.
Sources: [__init__.py:30-42]()

## Wildcarding Concepts

### `wildcarding` (package)
The Python package containing the logic for applying architecture-specific wildcards to instruction bytes. It includes a base `WildcardHandler` and concrete implementations for different architectures.
Sources: [generator.py:7](), [wildcarding/base.py:1-3]()

### `WildcardHandler`
An abstract base class defining the interface for architecture-specific wildcarding. Subclasses must implement the `apply_wildcards` method, which modifies the `hex_str` of an `InstructionInfo` object. The `get_wildcard_handler` function dispatches to the correct handler based on the `arch_name`.
Sources: [wildcarding/base.py:5-14]()

### `PossibleAddressToken`
A `namedtuple` used in the x86 wildcarding handler to represent a potential address within an instruction's tokens. It stores the token's value, start index, and length, helping to identify and wildcard address-related bytes.
Sources: [wildcarding/x86.py:10-11]()

## Formatting Concepts

### `format_type`
A string parameter passed to the `YaraGenerator.format_as_yara` method and `get_formatter` function, which determines the desired output format for the YARA signature. Possible values include "default", "compact", and "rule".
Sources: [generator.py:66](), [formatters/__init__.py:10]()

### `RuleFormatter`
A concrete implementation of `BaseFormatter` that generates a complete YARA rule, including `meta`, `strings`, and `condition` sections. It constructs a rule name and includes architecture information.
Sources: [formatters/rule.py:1-3](), [formatters/rule.py:10-30]()

### `compact format`
An output format that presents the YARA bytes as a single, space-separated string without any comments or mnemonics. This is useful for concise YARA patterns.
Sources: [README.md:41-47](), [formatters/compact.py:1-12]()

### `full rule`
An output format that generates a complete YARA rule structure, including `rule`, `meta`, `strings`, and `condition` blocks. This provides a ready-to-use YARA rule.
Sources: [README.md:61-77](), [formatters/rule.py:10-30]()

## YARA Specific Terms

### `wildcarding`
In the context of YARA, this refers to replacing specific bytes in a signature with `??` to match any byte value. This makes rules more robust against minor variations, especially for addresses or immediate values that might change between compilations or environments. The plugin implements this for addresses in call instructions and other address-related tokens.
Sources: [README.md:15-39]()

```mermaid
graph TD
    A[InstructionInfo.hex_str] --> B{WildcardHandler.apply_wildcards()};
    B -- Identify Address Tokens --> C[PossibleAddressToken];
    C --> D{Replace Bytes with '??'};
    D --> E[InstructionInfo.hex_str (wildcarded)];
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Wildcarding Process**
Sources: [instruction.py:14](), [wildcarding/base.py:12](), [wildcarding/x86.py:10-11](), [wildcarding/x86.py:30-31]()

Sources:
* [README.md:1-85]()
* [__init__.py:1-42]()
* [context.py:1-27]()
* [formatters/__init__.py:10]()
* [formatters/base.py:1-10]()
* [formatters/compact.py:1-12]()
* [formatters/rule.py:1-30]()
* [generator.py:1-72]()
* [instruction.py:1-20]()
* [wildcarding/base.py:1-14]()
* [wildcarding/x86.py:10-11]()
* [wildcarding/x86.py:30-31]()