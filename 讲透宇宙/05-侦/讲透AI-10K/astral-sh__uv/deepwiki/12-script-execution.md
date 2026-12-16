<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 12 Script Execution · fetched 2026-11-19 -->

# Script Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-requirements/src/sources.rs](crates/uv-requirements/src/sources.rs)
- [crates/uv-requirements/src/specification.rs](crates/uv-requirements/src/specification.rs)
- [crates/uv-scripts/Cargo.toml](crates/uv-scripts/Cargo.toml)
- [crates/uv-scripts/src/lib.rs](crates/uv-scripts/src/lib.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of uv's support for running single-file Python scripts with embedded dependency metadata, as defined by [PEP 723](https://peps.python.org/pep-0723/). The script execution system allows users to specify dependencies inline within a Python script, together with Python version constraints, indexes, and other metadata, enabling a streamlined single-file workflow without the need for separate project or requirements files [crates/uv-requirements/src/specification.rs:108-123](), [crates/uv-scripts/src/lib.rs:32-41]().

Key capabilities include robust parsing of inline metadata via `uv-scripts`, creation and caching of ephemeral virtual environments tailored to the script's dependency footprint, and execution of the script in an isolated environment [crates/uv-requirements/src/specification.rs:108-123](), [crates/uv-scripts/src/lib.rs:172-200](). This approach facilitates easy script distribution, reproducibility, and dependency management.

For detailed technical information on metadata parsing, script lockfiles, and the `uv-scripts` crate, see [PEP 723 Inline Script Metadata](#12.1). For an in-depth explanation of ephemeral environment creation, overlay layers, caching, and script execution, see [Script Environment Lifecycle](#12.2).

Sources: [crates/uv-requirements/src/specification.rs:108-123](), [crates/uv-scripts/src/lib.rs:32-41](), [crates/uv-scripts/src/lib.rs:172-200]()

---

## Overview of Script Execution

The script execution subsystem orchestrates multiple phases starting from detecting the script source via `RequirementsSource` [crates/uv-requirements/src/sources.rs:11-34](), reading and parsing the PEP 723 inline metadata into `Pep723Item` [crates/uv-scripts/src/lib.rs:32-41](), converting that metadata into a structured internal dependency specification using `RequirementsSpecification::from_pep723_metadata` [crates/uv-requirements/src/specification.rs:108-123](), provisioning a suitable Python environment, and finally executing the script within it.

The system supports scripts originating from local files, standard input, or remote URLs, normalizing all inputs into a common representation `Pep723Item` [crates/uv-scripts/src/lib.rs:32-41](). This metadata is then mapped into a `RequirementsSpecification` [crates/uv-requirements/src/specification.rs:59-96]() reflecting dependencies, constraints, overrides, and indexes.

Once dependencies are resolved, uv creates or reuses an ephemeral virtual environment keyed by the script's requirements and environment parameters. The script is then executed within this isolated environment with proper working directory and Python interpreter context [crates/uv-scripts/src/lib.rs:91-100]().

### Script Execution Flow Architecture

```mermaid
graph TD
    InputSources["RequirementsSource<br/>crates/uv-requirements/src/sources.rs:11-34"] --> ItemParsing["Pep723Item<br/>crates/uv-scripts/src/lib.rs:32-41"]
    ItemParsing --> SpecConversion["RequirementsSpecification::from_pep723_metadata<br/>crates/uv-requirements/src/specification.rs:108-123"]
    SpecConversion --> EnvProvisioning["ScriptEnvironment / CachedEnvironment (provision ephemeral venv)"]
    EnvProvisioning --> Execution["Python Interpreter Execution"]
```

Sources: [crates/uv-requirements/src/sources.rs:11-34](), [crates/uv-scripts/src/lib.rs:32-41](), [crates/uv-requirements/src/specification.rs:59-123](), [crates/uv-scripts/src/lib.rs:91-100]()

---

## PEP 723 Inline Script Metadata

PEP 723 standardizes embedding TOML blocks in Python scripts using special comment delimiters:

- Begins with `# /// script`
- Ends with `# ///` [crates/uv-scripts/src/lib.rs:29-30]()

This block provides a rich, expressive metadata format inline with the script source, allowing specification of `dependencies`, `requires-python` version constraints, indexes, override dependencies, and custom source overrides (`tool.uv.sources`) [crates/uv-requirements/src/specification.rs:108-153](), [crates/uv-scripts/src/lib.rs:102-138]().

uv detects and extracts this metadata using the parsing routines in the `uv-scripts` crate, specifically via `Pep723Script::read` [crates/uv-scripts/src/lib.rs:172-200](), which reads a Python file, extracts the metadata block, and parses it into the `Pep723Metadata` struct [crates/uv-scripts/src/lib.rs:157-168]().

This metadata is then converted into a `RequirementsSpecification` via `RequirementsSpecification::from_pep723_metadata` [crates/uv-requirements/src/specification.rs:108-123]() which collects dependencies, constraints, overrides, and excludes as unresolved requirements ready for resolution and environment creation.

For comprehensive details on the PEP 723 script format, parsing, lockfile generation, and how uv interprets script metadata, see [PEP 723 Inline Script Metadata](#12.1).

Sources: [crates/uv-requirements/src/specification.rs:108-153](), [crates/uv-scripts/src/lib.rs:29-30](), [crates/uv-scripts/src/lib.rs:102-168](), [crates/uv-scripts/src/lib.rs:172-200]()

---

## Script Environment Lifecycle

Executing a PEP 723 script involves provisioning an ephemeral virtual environment customized per the dependency metadata. This environment lifecycle includes:

- Computing a cache key based on the script metadata, Python interpreter, indexes, and platform
- Creating a new virtual environment or reusing an existing cached one if parameters match
- Using an overlay mechanism to layer package installations and environment customizations
- Isolating the script execution with proper working directory and interpreter context [crates/uv-scripts/src/lib.rs:91-100]()

These ephemeral virtual environments ensure minimal overhead for scripting workflows and reproducible dependency setups for each script invocation.

The environment management is tightly integrated with uv's core services that manage Python discovery, environment creation (`venv`), caching, and execution orchestration.

For a detailed explanation of ephemeral environment creation, caching strategies, overlay handling, and script execution flow, see [Script Environment Lifecycle](#12.2).

Sources: [crates/uv-scripts/src/lib.rs:91-100](), [crates/uv-requirements/src/specification.rs:59-96]()

---

## Child Pages

- [PEP 723 Inline Script Metadata](#12.1) — Deep dive into the PEP 723 script format, inline metadata parsing, created script lockfiles, and the implementation inside the `uv-scripts` crate.
- [Script Environment Lifecycle](#12.2) — Exploration of ephemeral environment provisioning, caching, overlay mechanics, and the end-to-end script execution flow within uv.

---

