<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 19 YAML Wire Format · fetched 2026-11-19 -->

# YAML Wire Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/yaml/package.json](packages/yaml/package.json)

</details>



The `YAML Wire Format` (implemented in `@json-render/yaml`) provides a high-performance, human-readable alternative to the standard JSONL patch protocol. It is designed specifically for Large Language Models (LLMs) that exhibit higher token efficiency and lower error rates when generating YAML compared to dense JSON structures. This package enables streaming UI generation, multi-turn refinement through specialized edit modes, and seamless integration with the Vercel AI SDK [packages/yaml/package.json:1-15]().

## Overview

While `json-render` defaults to [Streaming and JSONL Protocol](#3.3), the YAML wire format offers several advantages for complex Generative UI tasks:
- **Token Efficiency**: YAML's lack of repetitive quotes and braces reduces the total token count for UI specs [packages/yaml/package.json:5-15]().
- **Edit Semantics**: It supports advanced `merge`, `patch`, and `diff` modes, allowing the AI to update existing UI components without re-sending the entire specification [packages/yaml/package.json:5-15]().
- **Fenced Parsing**: Uses Markdown-style code fences (e.g., `yaml-spec`, `yaml-edit`, `yaml-patch`) to isolate UI definitions from conversational prose [packages/yaml/package.json:5-15]().

### System Architecture

The following diagram illustrates how the YAML wire format bridges the gap between the LLM's natural language output and the executable code registry.

**YAML Generation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"] -- "Triggers" --> LLM_Generation["LLM Generation"]
        LLM_Generation -- "Outputs" --> ConversationalProse["Conversational Prose"]
        LLM_Generation -- "Outputs" --> YAML_Fences["YAML Fences (e.g., yaml-spec)"]
    end

    subgraph "CodeEntitySpace_yaml"
        YAML_Fences -- "Parsed by" --> createYamlTransform["createYamlTransform"]
        createYamlTransform -- "Compiles to" --> SpecObject["Spec Object"]
        SpecObject -- "Fed to" --> RendererComponent["Renderer Component"]
    end

    subgraph "RegistryAndCatalog"
        Catalog["Catalog"] -- "Generates" --> yamlPrompt["yamlPrompt"]
        yamlPrompt -- "Informs" --> LLM_Generation
        RendererComponent -- "Uses" --> ComponentRegistry["ComponentRegistry"]
    end
```
Sources: [packages/yaml/package.json:1-15]()

## YAML Prompt Generation

The `@json-render/yaml` package provides the `yamlPrompt` utility to generate system instructions tailored for YAML output. This utility extracts component definitions from the `Catalog` and formats them into a schema the LLM can follow by introspecting Zod types [packages/yaml/package.json:1-58]().

- **Standalone Mode**: The AI is instructed to output the full spec within a `yaml-spec` fence without any conversational text [packages/yaml/package.json:1-15]().
- **Edit Modes**: If a previous UI state exists, prompt builders provide the AI with the current spec (serialized as YAML) and instructions on how to apply updates using `yaml-patch` or `yaml-merge` [packages/yaml/package.json:5-15]().
- **Zod Introspection**: The prompt generator includes parsing logic to convert complex TypeScript types into human-readable YAML examples for the LLM [packages/yaml/package.json:47-58]().

For details, see [YAML Prompt Generation](#19.1).

Sources: [packages/yaml/package.json:1-58]()

## YAML Streaming and Edit Modes

Streaming YAML requires specialized parsers that can handle partial blocks and incremental updates. The library provides compilation and stream transformation functions to integrate with standard web streams and the Vercel AI SDK [packages/yaml/package.json:1-15]().

### Multi-Turn Refinement
One of the primary strengths of the YAML format is its support for `EditMode`. This allows the AI to perform surgical updates to a UI rather than regenerating the entire tree [packages/yaml/package.json:5-15]():
- **`merge`**: Deep merges new properties into the existing spec.
- **`patch`**: Applies RFC 6902-style operations expressed in YAML syntax.
- **`diff`**: Calculates the difference between the current state and the desired state to minimize token usage.

**Edit Mode Resolution Logic**
```mermaid
graph LR
    subgraph "InputProcessing"
        LLM_textStream["LLM Text Stream"] --> createYamlTransform["createYamlTransform"]
    end

    subgraph "ModeDetection"
        createYamlTransform --> FenceTypeCheck["Fence Type Check"]
        FenceTypeCheck -- "yaml-spec" --> FullReplace["Full Replace"]
        FenceTypeCheck -- "yaml-edit / yaml-merge" --> DeepMerge["Deep Merge"]
        FenceTypeCheck -- "yaml-patch" --> JSON_Patch["JSON Patch (RFC 6902)"]
    end

    subgraph "StateUpdate"
        FullReplace --> applySpecPatch_full["applySpecPatch"]
        DeepMerge --> deepMergeSpec["deepMergeSpec"]
        JSON_Patch --> applySpecPatch_patch["applySpecPatch"]
    end
```
Sources: [packages/yaml/package.json:1-15]()

For details, see [YAML Streaming and Edit Modes](#19.2).

## AI SDK Integration

Integrating YAML mode with the Vercel AI SDK involves wrapping text streams in transforms that identify and extract the YAML blocks. The package provides integration utilities to handle this pipeline automatically, ensuring that UI updates are processed as they arrive from the model [packages/yaml/package.json:1-15]().

| Feature | JSONL (Standard) | YAML Wire Format |
| :--- | :--- | :--- |
| **Primary Use** | High-speed progressive rendering | Complex UI refinement & editing |
| **Readability** | Low (dense patches) | High (structured blocks) |
| **LLM Token Usage** | Higher (syntax overhead) | Lower (cleaner structure) |
| **Edit Support** | Append-only patches | Merge, Patch, and Diff modes |

Sources: [packages/yaml/package.json:1-15]()

---

