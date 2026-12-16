<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 5 Agent SDKs · fetched 2026-11-13 -->

# Agent SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/modules/a2ui_agent.blueprint.md](blueprints/modules/a2ui_agent.blueprint.md)
- [conformance/agent/express/response_parser.yaml](conformance/agent/express/response_parser.yaml)
- [dart/a2ui_agent/CHANGELOG.md](dart/a2ui_agent/CHANGELOG.md)
- [dart/a2ui_agent/lib/src/inference_format.dart](dart/a2ui_agent/lib/src/inference_format.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/prompt_generator.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/prompt_generator.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart](dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/decompiler.dart](dart/a2ui_agent/lib/src/inference_formats/express/decompiler.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/prompt_generator.dart](dart/a2ui_agent/lib/src/inference_formats/express/prompt_generator.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/schema_helper.dart](dart/a2ui_agent/lib/src/inference_formats/express/schema_helper.dart)
- [dart/a2ui_agent/lib/src/processor/generator.dart](dart/a2ui_agent/lib/src/processor/generator.dart)
- [dart/a2ui_agent/lib/src/utils/catalog_resolver.dart](dart/a2ui_agent/lib/src/utils/catalog_resolver.dart)
- [dart/a2ui_agent/test/conformance/express_conformance_test.dart](dart/a2ui_agent/test/conformance/express_conformance_test.dart)
- [dart/a2ui_agent/test/express_decompiler_test.dart](dart/a2ui_agent/test/express_decompiler_test.dart)
- [dart/a2ui_agent/test/express_test.dart](dart/a2ui_agent/test/express_test.dart)
- [dart/a2ui_agent/test/generator_test.dart](dart/a2ui_agent/test/generator_test.dart)
- [python/a2ui_agent/CHANGELOG.md](python/a2ui_agent/CHANGELOG.md)
- [python/a2ui_agent/src/a2ui/inference_formats/express/parser.py](python/a2ui_agent/src/a2ui/inference_formats/express/parser.py)
- [python/a2ui_agent/src/a2ui/parser/lexer.py](python/a2ui_agent/src/a2ui/parser/lexer.py)
- [python/a2ui_agent/tests/conformance/test_conformance.py](python/a2ui_agent/tests/conformance/test_conformance.py)
- [python/a2ui_agent/tests/parser/test_lexer.py](python/a2ui_agent/tests/parser/test_lexer.py)
- [typescript/agents/a2ui_agent/CHANGELOG.md](typescript/agents/a2ui_agent/CHANGELOG.md)
- [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts](typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts)
- [typescript/agents/a2ui_agent/src/parser/lexer.ts](typescript/agents/a2ui_agent/src/parser/lexer.ts)
- [typescript/agents/a2ui_agent/tests/unit/parser/lexer.test.ts](typescript/agents/a2ui_agent/tests/unit/parser/lexer.test.ts)

</details>



Overview of agent-side libraries (Python, Dart, TypeScript, Kotlin, Swift) that generate, validate, and stream A2UI: generators, request processors, catalog configs/transformers, and inference formats. Links to child pages.

## Core Architecture

The A2UI Agent SDKs provide unified abstractions across multiple programming languages to help Large Language Models (LLMs) and autonomous agents understand available UI capabilities and ensure generated payloads conform strictly to negotiated contracts [blueprints/modules/a2ui_agent.blueprint.md:7-21]().

### Natural Language to Code Entities

The following diagrams illustrate how high-level agent concepts map to specific classes and files within the SDK architecture.

**SDK Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Instruction[""System Instructions""]
        Components[""UI Components""]
        Output[""LLM Output Stream""]
    end

    subgraph "CodeEntitySpace"
        Generator[""A2uiGenerator""]
        Processor[""A2uiRequestProcessor""]
        Format[""InferenceFormatFactory""]
        Validator[""PayloadValidator""]
    end

    Instruction --> Generator
    Components --> Processor
    Output --> Format
    Format --> Validator
```
Sources: [blueprints/modules/a2ui_agent.blueprint.md:24-42]()

**Agent Processing Pipeline**
```mermaid
graph LR
    subgraph "Capabilities"
        Config[""CatalogConfig""]
    end
    subgraph "Execution"
        ReqProc[""A2uiRequestProcessor""]
    end
    subgraph "ParsingAndTransport"
        Parser[""DirectJsonParser / ExpressParser""]
    end

    Config --> ReqProc
    ReqProc --> Parser
```
Sources: [blueprints/modules/a2ui_agent.blueprint.md:44-55]()

## Child Pages & Sub-topics

### 5.1 Python SDKs (core, agent, a2a, adk)
The Python SDK libraries (`python/a2ui_core`, `python/a2ui_agent`, plus `a2ui_a2a` and `a2ui_adk`) provide reference implementations for catalog modeling, payload validation via `PayloadValidator` [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-38](), RPC handling (`RpcHandler`), Pydantic schema generation, inference formats, A2A extensions, and Google ADK toolsets.
For details, see [Python SDKs (core, agent, a2a, adk)](#5.1).
Sources: [python/a2ui_agent/CHANGELOG.md:1-50](), [python/a2ui_core/CHANGELOG.md:1-40]()

### 5.2 Dart SDKs (a2ui_core, a2ui_agent, a2ui_cli)
The Dart packages (`a2ui_core` runtime, `a2ui_agent` containing `A2uiGenerator`, `A2uiRequestProcessor`, Express/Direct JSON formats, catalog providers, and validation) alongside the `a2ui_cli` catalog analyzer tool deliver robust agent capabilities for Dart and Flutter developers.
For details, see [Dart SDKs (a2ui_core, a2ui_agent, a2ui_cli)](#5.2).
Sources: [dart/a2ui_agent/CHANGELOG.md:1-40](), [dart/a2ui_core/pubspec.yaml:15-20]()

### 5.3 TypeScript Agent SDK & Catalog Packages
Located under `typescript/agents/a2ui_agent` and `typescript/catalogs`, these packages support agent-side generation in TypeScript, shared catalog packages, Model Context Protocol (MCP) catalog bindings, and publishing automation scripts.
For details, see [TypeScript Agent SDK & Catalog Packages](#5.3).
Sources: [blueprints/modules/a2ui_agent.blueprint.md:1-21]()

### 5.4 Swift Core SDK
The Swift core library (`swift/core`) provides A2UICore components (`MessageProcessor`, `SurfaceViewModel`, `NodeResolver`, and `DataModel`), an A2UIJSON schema registry, BasicCatalog functions, Package.swift layouts, and conformance test runners.
For details, see [Swift Core SDK](#5.4).
Sources: [conformance/conformance_schema.json:1-30]()

### 5.5 Kotlin Agent SDK (legacy)
The legacy Kotlin agent SDK (`kotlin/agent_sdk_legacy`) provides streaming parsers, block lexers, payload fixers, inference strategies, Express format support, and A2A/ADK conformance test suites.
For details, see [Kotlin Agent SDK (legacy)](#5.5).
Sources: [conformance/conformance_schema.json:1-30]()

### 5.6 Inference Formats & Streaming Parsers
Covers the inference format abstraction layer: Direct JSON prompt generation, streaming chunk healing, Express, Elemental, and Atom formats, multi-catalog prompting, macros, and prompt fixtures.
For details, see [Inference Formats & Streaming Parsers](#5.6).
Sources: [python/a2ui_agent/CHANGELOG.md:25-68](), [dart/a2ui_agent/CHANGELOG.md:5-15]()

### 5.7 Conformance Suite
The shared YAML conformance suite located in `conformance/` covers core validation, expressions, data models, RPC, node resolution, agent inference formats (direct JSON, express, builder, macros), extensions, test data fixtures, and per-language test harnesses.
For details, see [Conformance Suite](#5.7).
Sources: [python/a2ui_core/tests/test_conformance.py:80-99](), [conformance/conformance_schema.json:1-30]()

---

