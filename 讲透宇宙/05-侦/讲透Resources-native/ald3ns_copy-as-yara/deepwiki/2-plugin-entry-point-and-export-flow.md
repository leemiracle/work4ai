<!-- source: DeepWiki mcp.deepwiki.com · repo ald3ns/copy-as-yara · page 2 Plugin Entry Point and Export Flow · fetched 2026-11-16 -->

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

