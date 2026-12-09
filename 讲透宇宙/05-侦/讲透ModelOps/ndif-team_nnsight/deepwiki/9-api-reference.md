<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 9 API Reference · fetched 2026-11-28 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/errors/index.md](docs/errors/index.md)
- [docs/index.md](docs/index.md)
- [docs/reference/index.md](docs/reference/index.md)
- [pyproject.toml](pyproject.toml)
- [src/nnsight/__init__.py](src/nnsight/__init__.py)

</details>



This page serves as the parent overview for the comprehensive API documentation of public classes, methods, and configurations within `nnsight`. As a parent page, it provides a high-level architectural summary of the library's public surface and links directly to child pages covering specific subsystems in depth.

For detailed documentation per component, see:
- [NNsight and Envoy](#9.1) — API for the base `NNsight` class, `Envoy` attributes and methods, `eproperty` descriptors, and the `envoys=` argument.
- [Tracer, Session, and Interleaver](#9.2) — API for `Tracer` classes (`invoke()`, `cache()`, `barrier()`, `iter`, `result`, `stop()`), session contexts, and the `Interleaver`/`Mediator` public surface.
- [Model Classes](#9.3) — API for `TransformersModel`, legacy aliases (`LanguageModel`, `VisionLanguageModel`), `DiffusionModel`, and `VLLM` constructor parameters and methods.
- [CONFIG and Schemas](#9.4) — Global `CONFIG` object, `config.yaml`, environment variables, API key management, and `RequestModel`/`ResponseModel`/`Status` schemas.

Sources: [docs/reference/index.md:13-17]()

---

## High-Level Architecture and Component Map

The public API surface maps user intents and high-level neural network interpretation tasks directly to core codebase entities, execution managers, and configuration schemas.

### Component to Code Entity Mapping

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language / User Intent"]
        U1[""Wrap PyTorch Module or HuggingFace Pipeline""]
        U2[""Inspect or Modify Module Outputs/Inputs""]
        U3[""Execute Batched Traces and Interventions""]
        U4[""Configure Library and API Credentials""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        M1[""NNsight / TransformersModel / DiffusionModel / VLLM (nnsight.modeling)""]
        E1[""Envoy / eproperty (nnsight.intervention.envoy)""]
        T1[""InterleavingTracer / Invoker / Interleaver (nnsight.intervention)""]
        C1[""Config / CONFIG (nnsight.schema.config)""]
    end

    U1 --> M1
    U2 --> E1
    U3 --> T1
    U4 --> C1
```

Sources: [docs/reference/index.md:15](), [docs/concepts/index.md:17-18](), [src/nnsight/__init__.py:87](), [src/nnsight/__init__.py:89](), [src/nnsight/__init__.py:142]()

### Core NNsight API Entry Points

The `nnsight` package exposes several top-level functions and classes for direct use. These include the `NNsight` base class for wrapping `torch.nn.Module` instances, the `Envoy` class for module introspection, and utility functions like `save()` for extracting values from traces. Deprecated aliases like `LanguageModel` and `VisionLanguageModel` are also handled with `NNsightDeprecationWarning`.

```mermaid
graph TD
    A[nnsight package] --> B(NNsight class)
    A --> C(Envoy class)
    A --> D(save() function)
    A --> E(Object type hint)
    A --> F(deprecated() decorator)
    A --> G(NNsightDeprecationWarning)
    A --> H(Lazy-loaded Model Classes)

    H --> H1(LanguageModel)
    H --> H2(VisionLanguageModel)
    H --> H3(TransformersModel)
    H --> H4(DiffusionModel)

    style H1 fill:#f9f,stroke:#333,stroke-width:2px
    style H2 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/nnsight/__init__.py:87](), [src/nnsight/__init__.py:89](), [src/nnsight/__init__.py:81](), [src/nnsight/__init__.py:84](), [src/nnsight/__init__.py:55](), [src/nnsight/__init__.py:94-99](), [src/nnsight/__init__.py:102-117]()

---

## Child Pages

The API reference is divided into the following child pages:

| Page | Title | Scope |
|:---|:---|:---|
| [NNsight and Envoy](#9.1) | NNsight and Envoy | API for NNsight base class, Envoy attributes/methods, eproperty descriptor, and envoys= kwarg. |
| [Tracer, Session, and Interleaver](#9.2) | Tracer, Session, and Interleaver | API for Tracer classes: invoke(), cache(), barrier(), iter, result, stop(); session contexts; Interleaver/Mediator public surface. |
| [Model Classes](#9.3) | Model Classes | API for TransformersModel, LanguageModel, VisionLanguageModel, DiffusionModel, and VLLM constructor parameters and methods. |
| [CONFIG and Schemas](#9.4) | CONFIG and Schemas | CONFIG object and config.yaml, environment variables, API key management, and the RequestModel/ResponseModel/Status schemas. |

Sources: [docs/reference/index.md:13-17]()

---

