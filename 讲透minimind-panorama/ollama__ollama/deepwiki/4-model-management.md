<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 4 Model Management · fetched 2026-11-26 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create/qwen35_decision.go](create/qwen35_decision.go)
- [manifest/manifest.go](manifest/manifest.go)
- [manifest/manifest_test.go](manifest/manifest_test.go)
- [manifest/paths.go](manifest/paths.go)
- [mlx/stream.go](mlx/stream.go)
- [mlxrunner/cache/cache.go](mlxrunner/cache/cache.go)
- [mlxrunner/score.go](mlxrunner/score.go)
- [mlxrunner/score_hidden_test.go](mlxrunner/score_hidden_test.go)
- [mlxrunner/score_test.go](mlxrunner/score_test.go)
- [parser/expandpath_test.go](parser/expandpath_test.go)
- [parser/parser.go](parser/parser.go)
- [parser/parser_test.go](parser/parser_test.go)
- [server/capabilities_test.go](server/capabilities_test.go)
- [server/create.go](server/create.go)
- [server/gguf_metadata.go](server/gguf_metadata.go)
- [server/model.go](server/model.go)
- [server/model_list.go](server/model_list.go)
- [server/routes_create_test.go](server/routes_create_test.go)
- [server/routes_delete_test.go](server/routes_delete_test.go)
- [server/routes_list_test.go](server/routes_list_test.go)
- [types/model/config.go](types/model/config.go)

</details>



Model management in Ollama handles how models are defined, imported, converted, stored, and synchronized across local storage and cloud registries. This parent page provides a high-level overview of Ollama's model lifecycle architecture.

For comprehensive details, see the child pages:
- [Modelfiles](#4.1) — Complete reference for Modelfile syntax, parameters, templates, and the parser state machine [parser/parser.go:32-188]().
- [Model Registry and Layers](#4.2) — Manifest/layer architecture, manifest lists, content addressing, and name parsing [manifest/manifest.go:31-58]().
- [Model Conversion and Import](#4.3) — HuggingFace/Safetensors format conversion pipeline and MLX model builders [server/create.go:132-207]().
- [Model File Formats](#4.4) — GGUF format, GGML tensor types, metadata, and per-tensor safetensors blobs [manifest/manifest.go:39-41]().
- [Blob Transfer and Authentication](#4.5) — Blob upload/download protocols, sparse files, progress, and challenge-response flows [server/create.go:55-58]().
- [Quantization](#4.6) — Quantization types, process, MLX quantization support, and impact on performance [server/routes_create_test.go:232-269]().
- [Cloud Models](#4.7) — `:cloud` suffixes, signin integration, `OLLAMA_NO_CLOUD`, and cloud proxy routing [server/routes_delete_test.go:109-134]().
- [Legacy Store Compatibility Migration](#4.8) — The `compatmigrate/` package converting older GGUF manifests into llama.cpp-compatible manifest-list children [server/create.go:28-38]().

Sources: [parser/parser.go:32-188](), [server/create.go:28-207](), [manifest/manifest.go:31-58](), [server/routes_create_test.go:232-269](), [server/routes_delete_test.go:109-134]()

---

## Modelfiles

Modelfiles define model configurations, base parameters, system prompts, chat templates, and adapters using a declarative script format. The server parses incoming model creation payloads via `Server.CreateHandler` [server/create.go:72-82]() and resolves model names using `model.ParseName` [server/create.go:120-124](). Capabilities and configuration metadata are bound directly into `model.ConfigV2` structures [server/create.go:73-97]().

Title: "Modelfile Creation Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    MF["ModelfileScript"]
    end

    subgraph "CodeEntitySpace"
    CH["server.Server.CreateHandler"]
    MN["model.ParseName"]
    CV["model.ConfigV2"]
    end

    MF --> CH
    CH --> MN
    CH --> CV
```
Sources: [server/create.go:72-124]()

For complete syntax and command definitions, see [Modelfiles](#4.1).

---

## Model Registry and Layers

Ollama employs a content-addressable storage model inspired by OCI image specifications. Models consist of a JSON manifest (`manifest.Manifest`) and immutable binary layers stored as content-addressable blobs [manifest/manifest.go:43-58](). Manifest lists support multi-runner configurations via `MediaTypeManifestList`, allowing single model names to resolve to runner-specific variants like GGUF or Safetensors [manifest/manifest.go:31-38](). Path resolution handles legacy and v2 directory structures [manifest/manifest.go:43-106]().

Title: "Content-Addressable Model Registry Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    ModelRef["ModelReference"]
    end

    subgraph "CodeEntitySpace"
    PN["model.ParseName"]
    PM["manifest.ParseNamedManifest"]
    NL["manifest.NewLayer"]
    end

    ModelRef --> PN
    PN --> PM
    PM --> NL
```
Sources: [manifest/manifest.go:31-106]()

For details on manifests, layer media types, and registry layouts, see [Model Registry and Layers](#4.2).

---

## Model Conversion and Import

Ollama supports importing model weights from external formats such as HuggingFace Safetensors and standard GGUF files. The conversion pipeline inspects user-supplied file maps via `detectModelTypeFromFiles`, validates options, and builds appropriate layers via `createSafetensorsModel` or manifest lists [server/create.go:132-207]().

For details on the conversion pipeline, supported architectures, and MLX builders, see [Model Conversion and Import](#4.3).

Sources: [server/create.go:132-207]()

---

## Model File Formats

Model weights are predominantly structured around the GGUF binary specification, embedding key-value metadata alongside tensor descriptors. For Apple Silicon environments, Ollama also utilizes content-addressable safetensors blob formats [manifest/manifest.go:39-41](). Configuration structures track format metadata, family types, and quantization levels [server/model.go:27-97]().

For deep dives into tensor layouts, quantization identifiers, and metadata parsing, see [Model File Formats](#4.4).

Sources: [manifest/manifest.go:39-41](), [server/model.go:27-97]()

---

## Blob Transfer and Authentication

Pushing and pulling models requires robust blob transfer protocols incorporating content hashing, resume capabilities, and authentication challenges. Ollama interacts with registries via chunked upload/download handlers validating blobs against canonical digests [server/create.go:55-58]().

For protocol specifications, retry strategies, and progress reporting, see [Blob Transfer and Authentication](#4.5).

Sources: [server/create.go:55-58]()

---

## Quantization

Quantization reduces memory footprints and accelerates inference by casting high-precision weights down to lower-bit representations (e.g., `Q4_K_M`). Ollama validates create-time quantization options and rejects unsupported configurations during model creation requests [server/routes_create_test.go:232-269]().

For mathematical breakdowns of quantization types and their performance impacts, see [Quantization](#4.6).

Sources: [server/routes_create_test.go:232-269]()

---

## Cloud Models

Cloud-hosted models enable seamless execution through remote proxy infrastructure, often designated by `:cloud` suffixes [server/routes_delete_test.go:109-134](). Authentication is managed via signin workflows, routing execution securely through cloud proxy endpoints.

For configuration flags like `OLLAMA_NO_CLOUD` and proxy routing mechanics, see [Cloud Models](#4.7).

Sources: [server/routes_delete_test.go:109-134]()

---

## Legacy Store Compatibility Migration

Ollama includes migration machinery via the `compatmigrate/` package to update older Ollama-format GGUF manifests found on disk into llama.cpp-compatible manifest-list children [server/create.go:28-38](). This handles family-specific converters, tensor layout rewrites, and background storage verification.

For implementation details on disk migrations and headroom checks, see [Legacy Store Compatibility Migration](#4.8).

Sources: [server/create.go:28-38]()

---

