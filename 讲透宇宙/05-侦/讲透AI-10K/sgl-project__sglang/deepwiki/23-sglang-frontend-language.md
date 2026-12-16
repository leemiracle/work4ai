<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 23 SGLang Frontend Language · fetched 2026-11-19 -->

# SGLang Frontend Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/sglang-diffusion/.gitignore](assets/sglang-diffusion/.gitignore)
- [assets/sglang-diffusion/README.md](assets/sglang-diffusion/README.md)
- [assets/sglang-diffusion/adoption.html](assets/sglang-diffusion/adoption.html)
- [assets/sglang-diffusion/adoption.png](assets/sglang-diffusion/adoption.png)
- [assets/sglang-diffusion/logo-dark.svg](assets/sglang-diffusion/logo-dark.svg)
- [assets/sglang-diffusion/logo.svg](assets/sglang-diffusion/logo.svg)
- [assets/sglang-diffusion/logos/ant-group.png](assets/sglang-diffusion/logos/ant-group.png)
- [assets/sglang-diffusion/logos/baseten.png](assets/sglang-diffusion/logos/baseten.png)
- [assets/sglang-diffusion/logos/black-forest-labs.svg](assets/sglang-diffusion/logos/black-forest-labs.svg)
- [assets/sglang-diffusion/logos/boson-ai.svg](assets/sglang-diffusion/logos/boson-ai.svg)
- [assets/sglang-diffusion/logos/fal.svg](assets/sglang-diffusion/logos/fal.svg)
- [assets/sglang-diffusion/logos/google.png](assets/sglang-diffusion/logos/google.png)
- [assets/sglang-diffusion/logos/infinigence.svg](assets/sglang-diffusion/logos/infinigence.svg)
- [assets/sglang-diffusion/logos/krea.svg](assets/sglang-diffusion/logos/krea.svg)
- [docs/cookbook/diffusion/intro.mdx](docs/cookbook/diffusion/intro.mdx)
- [docs/cookbook/intro.mdx](docs/cookbook/intro.mdx)
- [docs/cookbook/vla/intro.mdx](docs/cookbook/vla/intro.mdx)
- [docs/docs/sglang-diffusion/compatibility_matrix.mdx](docs/docs/sglang-diffusion/compatibility_matrix.mdx)
- [docs/docs/sglang-diffusion/index.mdx](docs/docs/sglang-diffusion/index.mdx)
- [docs/docs/sglang-diffusion/installation.mdx](docs/docs/sglang-diffusion/installation.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/src/snippets/diffusion/logo.jsx](docs/src/snippets/diffusion/logo.jsx)
- [python/sglang/README.md](python/sglang/README.md)
- [python/sglang/multimodal_gen/README.md](python/sglang/multimodal_gen/README.md)

</details>



### Purpose and Scope

This page introduces SGLang’s domain-specific language (DSL) for composing LLM programs and outlines the contents of the `examples/` directory [python/sglang/lang/ir.py:141-152](). The frontend language provides a Pythonic abstraction for writing complex LLM workflows (such as multi-turn conversations, parallel generation, and branching logic) and executing them against SGLang runtime backends or OpenAI-compatible APIs [python/sglang/lang/ir.py:141-152](), [python/sglang/lang/backend/runtime_endpoint.py:159-196]().

As a parent page, this section provides a high-level overview. For deep technical details, refer to the child pages:
- [Language IR and Interpreter](#23.1) — Covers the SGLang IR primitives (`gen`, `select`, `fork`), interpreter execution model, program composition, and `examples/frontend_language`.
- [Backend Integrations for Frontend Language](#23.2) — Covers runtime endpoint and OpenAI backends, how frontend programs map to server calls, and `examples/runtime` monitoring examples.

Sources: [python/sglang/lang/ir.py:141-152](), [python/sglang/lang/backend/runtime_endpoint.py:159-196]()

### Frontend Language Workflow and Core Abstractions

The SGLang frontend language allows developers to define prompts and control flow programmatically using decorators and expression primitives [python/sglang/lang/ir.py:141-152](). Programs are encapsulated as functions (`SglFunction`), which build up a graph of expressions (`SglExpr`) executed by the interpreter (`StreamExecutor`) while maintaining prompt variables and state (`ProgramState`) [python/sglang/lang/ir.py:141-152](), [python/sglang/lang/interpreter.py:71-80]().

**Diagram: Program Composition Space Mapping**

```mermaid
flowchart LR
    UserPrompt["User Prompt & Workflow (Natural Language Space)"] -->|Composed via Decorator| SglFunction["sglang.lang.ir.SglFunction"]
    SglFunction -->|Builds Expression Tree| SglExpr["sglang.lang.ir.SglExpr"]
    SglExpr -->|Interpreted by| StreamExecutor["sglang.lang.interpreter.StreamExecutor"]
    StreamExecutor -->|Mutates State| ProgramState["sglang.lang.interpreter.ProgramState"]
```

Sources: [python/sglang/lang/ir.py:141-152](), [python/sglang/lang/interpreter.py:71-80]()

### Language and Backend Integration Architecture

Once a frontend program is interpreted, its execution requests are dispatched through a backend interface [python/sglang/lang/backend/runtime_endpoint.py:26-55](). SGLang supports native runtime endpoints (`RuntimeEndpoint`) communicating directly with local SGLang Runtime (SRT) instances, as well as third-party or OpenAI backends (`OpenAIBackend`) [python/sglang/lang/backend/runtime_endpoint.py:159-196]().

**Diagram: Backend Execution Space Mapping**

```mermaid
flowchart LR
    StreamExecutor["sglang.lang.interpreter.StreamExecutor"] -->|Dispatches Calls| RuntimeEndpoint["sglang.lang.backend.runtime_endpoint.RuntimeEndpoint"]
    StreamExecutor -->|Alternative Target| OpenAIBackend["sglang.lang.backend.openai.OpenAIBackend"]
    RuntimeEndpoint -->|Sends Requests To| SRTServer["SGLang Runtime SRT Server"]
    OpenAIBackend -->|Sends Requests To| OpenAIAPI["OpenAI-Compatible API Endpoint"]
```

Sources: [python/sglang/lang/ir.py:141-152](), [python/sglang/lang/interpreter.py:71-80](), [python/sglang/lang/backend/runtime_endpoint.py:26-55](), [python/sglang/lang/backend/runtime_endpoint.py:159-196]()

### Examples and Further Reading

The repository's `examples/` directory contains structured samples demonstrating frontend language capabilities, runtime integrations, and advanced workflows [docs/docs/get-started/examples.mdx:6-14](). 

| Area | Where to continue |
|---|---|
| DSL primitives, interpretation, and program composition | [Language IR and Interpreter](#23.1) |
| Frontend-language source examples | `examples/frontend_language` |
| Runtime endpoint and OpenAI backend mapping | [Backend Integrations for Frontend Language](#23.2) |
| Runtime and monitoring examples | `examples/runtime` |

Sources: [docs/docs/get-started/examples.mdx:6-14](), [python/sglang/lang/ir.py:1-41](), [python/sglang/lang/backend/runtime_endpoint.py:26-55]()

---

