<!-- source: DeepWiki mcp.deepwiki.com · repo data-privacy-stack/presidio · page 6 Presidio CLI · fetched 2026-11-28 -->

# Presidio CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presidio-cli/README.md](presidio-cli/README.md)
- [presidio-cli/presidio_cli/analyzer.py](presidio-cli/presidio_cli/analyzer.py)
- [presidio-cli/presidio_cli/cli.py](presidio-cli/presidio_cli/cli.py)
- [presidio-cli/presidio_cli/config.py](presidio-cli/presidio_cli/config.py)
- [presidio-cli/tests/test_analyzer.py](presidio-cli/tests/test_analyzer.py)
- [presidio-cli/tests/test_cli.py](presidio-cli/tests/test_cli.py)
- [presidio-cli/tests/test_config.py](presidio-cli/tests/test_config.py)

</details>



The Presidio CLI (`presidio-cli`) is a command-line interface tool designed to analyze text files, directories, and standard input for PII (Personally Identifiable Information) entities using the Presidio Analyzer engine [presidio-cli/README.md:8-9](). It integrates PII detection into terminal workflows, CI/CD pipelines, and automated scripts without requiring a full REST API deployment.

As a parent page, this document provides a high-level overview of the CLI architecture, configuration model, and output formatting. For detailed invocation patterns, YAML schemas, and internals, see [CLI Usage and Configuration](#6.1) and [CLI Internals](#6.2).

## Architecture and Design

The CLI acts as a lightweight wrapper around the Python SDK, translating command-line flags and configuration files into parameters consumed by `AnalyzerEngine` [presidio-cli/presidio_cli/config.py:24](). It recursively scans paths using pathspec-based ignore rules, splits files into line-by-line buffers, and evaluates text against configured PII entities and confidence thresholds [presidio-cli/presidio_cli/cli.py:181-199](), [presidio-cli/presidio_cli/config.py:136-138]().

### CLI Component Mapping

The following diagram bridges natural language configuration and execution concepts to their concrete code entities within the `presidio-cli` package.

**CLI Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["'presidio' executable"] -- "invokes" --> ["cli.run()"]
        ["'.presidiocli' YAML"] -- "defines" --> ["PresidioCLIConfig"]
        ["Output Format Flag (-f)"] -- "selects" --> ["Format class"]
    end

    subgraph "Code Entity Space"
        ["cli.run()"] --> ["presidio_cli/cli.py"]
        ["PresidioCLIConfig"] --> ["presidio_cli/config.py"]
        ["Format class"] --> ["presidio_cli/cli.py"]
        ["analyze()"] --> ["presidio_cli/analyzer.py"]
    end

    ["cli.run()"] --> ["analyze()"]
    ["PresidioCLIConfig"] -.-> ["cli.run()"]
```
Sources: [presidio-cli/presidio_cli/cli.py:186-187](), [presidio-cli/README.md:59-61](), [presidio-cli/presidio_cli/__init__.py:11-11]()

## Configuration and Execution

Configuration files (typically named `.presidiocli` or passed via `-c` / `-d`) define target languages, entity lists, file ignore patterns, allow-lists, and score thresholds [presidio-cli/README.md:63-74](). The `PresidioCLIConfig` class parses these YAML inputs, validates requested entities against the analyzer's supported types, and handles configuration inheritance (`extends`) [presidio-cli/presidio_cli/config.py:83-154]().

For detailed configuration schemas, validation logic, and runtime threshold overrides, see [CLI Usage and Configuration](#6.1).

Sources: [presidio-cli/README.md:63-94](), [presidio-cli/presidio_cli/config.py:15-33]()

## Output Formatting and Internals

The CLI processes findings through the `Format` class, which supports multiple rendering modes (`standard`, `colored`, `parsable`, `github`, and `auto`) to format `PIIProblem` objects [presidio-cli/presidio_cli/cli.py:16-86](). The `auto` mode intelligently detects GitHub Actions runner environments or terminal color capabilities [presidio-cli/presidio_cli/cli.py:144-149]().

For details on the underlying `cli.py` entry point, `PIIProblem` severity mapping, and output serializers, see [CLI Internals](#6.2).

Sources: [presidio-cli/presidio_cli/cli.py:16-88](), [presidio-cli/presidio_cli/cli.py:126-178]()

## Data Flow Architecture

The end-to-end execution flow involves loading configuration, resolving target files, analyzing text line-by-line, and rendering formatted findings with appropriate exit codes.

**CLI Execution Flow**
```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant CLI as "cli.py:run()"
    participant Config as "PresidioCLIConfig"
    participant Analyzer as "analyzer.py:_analyze()"
    participant Formatter as "Format Class"

    User->>CLI: presidio [path] -f [format]
    CLI->>Config: Load YAML / .presidiocli
    CLI->>CLI: find_files_recursively()
    loop For each text file
        CLI->>Analyzer: Call analyze(text, entities, language)
        Analyzer-->>CLI: Return Generator[PIIProblem]
        CLI->>Formatter: show_problems()
        Formatter-->>User: Print formatted output
    end
```
Sources: [presidio-cli/presidio_cli/cli.py:181-203](), [presidio-cli/presidio_cli/analyzer.py:68-90](), [presidio-cli/presidio_cli/config.py:18-32]()

---

