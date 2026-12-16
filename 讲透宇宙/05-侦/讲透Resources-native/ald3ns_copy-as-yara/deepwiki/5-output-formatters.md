<!-- source: DeepWiki mcp.deepwiki.com · repo ald3ns/copy-as-yara · page 5 Output Formatters · fetched 2026-11-16 -->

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

