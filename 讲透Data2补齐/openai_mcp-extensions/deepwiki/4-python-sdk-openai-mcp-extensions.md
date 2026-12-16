<!-- source: DeepWiki mcp.deepwiki.com · repo openai/mcp-extensions · page 4 Python SDK (openai-mcp-extensions) · fetched 2026-11-22 -->

# Python SDK (openai-mcp-extensions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [AGENTS.md](AGENTS.md)
- [python/README.md](python/README.md)
- [python/pyproject.toml](python/pyproject.toml)

</details>



This section provides a high-level overview of the Python SDK for OpenAI MCP Extensions. It focuses on the key Python packages that implement the extensions specification for MCP (Model Context Protocol) and how they facilitate building and integrating ChatGPT-specific extension features. The page introduces the main Python packages, their role in the overall architecture, packaging and tooling configurations, and links to more detailed child pages covering APIs and protocols.

---

## Overview

The Python SDK consists primarily of two interrelated packages, currently versioned at `0.2.1` `[.release-please-manifest.json:1-4]()`:
- `openai_mcp_extensions`
- `openai_mcp_form_protocol`

These packages provide the Python API surface that mirrors the MCP extensions specification, enabling developers to implement, consume, and extend MCP Apps and services in a Python environment. The SDK serves as a complement to the TypeScript SDK and supports Python-based MCP Server backends or tools that integrate deeply with ChatGPT’s platform extensions.

Sources:
- `.release-please-manifest.json:1-4`
- `python/pyproject.toml:1-10`

---

## Package Structure, Packaging & Tooling

### `openai_mcp_extensions` & `openai_mcp_form_protocol`

Both packages are bundled in the `python/` directory using standard setuptools configuration under `src/` `[python/pyproject.toml:18-20]()`. The project requires Python `>=3.10` and depends on core libraries including `mcp>=2.0.0,<3`, `mcp-types>=2.0.0,<3`, and `pydantic>=2.12` `[python/pyproject.toml:6-9]`.

### Tooling & Type Checking

The SDK employs strict type checking and linting standards:
- **Pyright**: Configured with `strict` type-checking mode and custom stub paths `[python/pyproject.toml:25-31]()`.
- **Ruff**: Configured for linting and import sorting (`isort` with `known-first-party = ["openai_mcp_extensions"]`) `[python/pyproject.toml:33-42]()`.
- **Pytest**: Configured with `pythonpath = ["src"]` for running test suites `[python/pyproject.toml:43-44]()`.

Sources:
- `python/pyproject.toml:1-45`

---

## Relationship to MCP Extensions Specification

The Python SDK implements key parts of the OpenAI MCP extensions spec by translating the JSON-centric specification into typed Python objects, utility functions, and protocols. This makes it easier to build MCP Servers and clients in Python that follow the spec's defined entrypoints, display modes, resource representations, forms, and settings.

The SDK closely aligns with the spec documented at `docs/spec.md`, covering topics such as:

- Global, thread, and file entrypoints for MCP Apps
- UI extension points and deep linking
- Mentions and resource search integrations
- OpenAI form elicitation protocols
- Structured settings management

Sources:
- `python/README.md:1-228`

---

## Diagrams: Bridging Natural Language Concepts to Code Entities

### 1. System Overview: Python SDK Packages and Spec Features

```mermaid
graph LR
  NLSpec["Natural Language: MCP Extensions Spec"]
  PySDK["Python SDK (openai-mcp-extensions)"]
  ExtensionsPkg["Package: openai_mcp_extensions"]
  FormProtocolPkg["Package: openai_mcp_form_protocol"]

  NLSpec -->|implements| PySDK
  PySDK --> ExtensionsPkg
  PySDK --> FormProtocolPkg

  ExtensionsPkg --> ExtensionsPy["Modules: extensions.py, mentions.py, resources.py, settings.py, ui.py, _models.py"]
  FormProtocolPkg --> FormModules["_elicitation.py, _resource_picker.py, _schema.py"]

  ExtensionsPkg -.->|mirrors spec features| NLSpec
  FormProtocolPkg -.->|supports forms & elicitation| NLSpec
```

Sources:
- `python/pyproject.toml:1-21`
- `python/README.md:1-195`

### 2. Code Entities in Python SDK and Build Configuration

```mermaid
graph TD
  PyProject["pyproject.toml"]
  Setuptools["setuptools.build_meta"]
  ExtensionsPkg["openai_mcp_extensions"]
  FormProtocolPkg["openai_mcp_form_protocol"]
  PyrightConfig["tool.pyright"]
  RuffConfig["tool.ruff"]

  PyProject -->|builds| Setuptools
  Setuptools -->|finds package| ExtensionsPkg
  Setuptools -->|finds package| FormProtocolPkg
  PyProject --> PyrightConfig
  PyProject --> RuffConfig
```

Sources:
- `python/pyproject.toml:14-42`

---

## Links to Child Pages

For detailed API references, usage examples, and module descriptions, please see the following child pages:

- ### [Extension Helpers](#4.1)
  Covers `extensions.py`, `mentions.py`, `resources.py`, `settings.py`, `ui.py` and `_models.py`. This page details the Python API surface that corresponds to the MCP Extensions specification’s various extension categories.

- ### [Form Protocol Package](#4.2)
  Details the `openai_mcp_form_protocol` package, as well as the form-related modules in `openai_mcp_extensions/form`. Includes `_elicitation.py`, `_resource_picker.py`, and `_schema.py`; focused on implementing the OpenAI form elicitation protocol and schema constructs.

---

## Summary

The Python SDK for OpenAI MCP Extensions offers a robust, typed API surface that mirrors the comprehensive MCP Extensions specification. Together, `openai_mcp_extensions` and `openai_mcp_form_protocol` packages enable Python developers to build and extend MCP Apps that work seamlessly within the ChatGPT platform and its multi-client environment.

By splitting core extension helper modules and form protocol concerns into distinct packages, the Python SDK maintains modularity and clarity, easing maintenance and adoption.

For hands-on usage and API details, refer to [Extension Helpers](#4.1) and [Form Protocol Package](#4.2).

---

Sources:  
- `.release-please-manifest.json:1-4`  
- `python/pyproject.toml:1-45`  
- `python/README.md:1-228`

---

