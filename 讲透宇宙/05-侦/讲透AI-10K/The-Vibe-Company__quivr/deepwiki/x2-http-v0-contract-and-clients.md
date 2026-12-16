<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · extra page HTTP v0 Contract and Clients · fetched 2026-11-19 -->

# HTTP v0 Contract and Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [contracts/http/v0/README.md](contracts/http/v0/README.md)
- [contracts/http/v0/checks/roundtrip.cjs](contracts/http/v0/checks/roundtrip.cjs)
- [contracts/http/v0/checks/roundtrip_test.go](contracts/http/v0/checks/roundtrip_test.go)
- [contracts/http/v0/checks/validate.py](contracts/http/v0/checks/validate.py)
- [contracts/http/v0/checks/webhook.cjs](contracts/http/v0/checks/webhook.cjs)
- [contracts/http/v0/client_schema.py](contracts/http/v0/client_schema.py)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [contracts/http/v0/webhook-vector.json](contracts/http/v0/webhook-vector.json)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/app/run.go](internal/app/run.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)

</details>



## Purpose and Scope

Section 2.2.1 covers the HTTP v0 transport contract (`contracts/http/v0/openapi.yaml`), its reference fixtures (`contracts/http/v0/examples.json`), roundtrip validation suites (`contracts/http/v0/checks/roundtrip_test.go`), generated client SDKs (`client/`), server transport bindings (`internal/transport/generated/transport.gen.go`), and public API reference documentation (`docs/reference/http-api.md`). The HTTP v0 contract defines the rigid wire boundaries for Quivr's continuous content streams, ingestion pipelines, search queries, change feeds, and administrative operations.

Sources: [contracts/http/v0/openapi.yaml:1-10](), [contracts/http/v0/README.md:1-11](), [internal/transport/httpapi/api.go:1-42]()

---

## 1. The Transport Contract (`openapi.yaml` and Shared Schemas)

The core specification governing all HTTP interactions is defined in `contracts/http/v0/openapi.yaml` as an OpenAPI 3.1.0 document (`[contracts/http/v0/openapi.yaml:1-10]()`). It establishes the public text foundation contract, detailing endpoint paths, request bodies, response envelopes, authentication requirements via Bearer API keys, and error mappings.

A key aspect of the transport contract is the integration of shared manifest schemas. Components like `SourceIdentity`, `Extensions`, `TextContent`, `BlobContent`, `Part`, `RelationInput`, `ManifestContent`, and `Provenance` are aliased directly from `contracts/shared/v0/manifest.schema.json`, maintaining structural parity with the Quivr Plugin Protocol (`[contracts/http/v0/README.md:12-22]()`).

The contract embeds an explicit public error catalog (`x-public-errors`) mapping domain failure codes to HTTP status classes, retry flags, and affected operations (`[contracts/http/v0/openapi.yaml:16-47]()`). For example:
- `record_count_too_broad`: status class `422`, retryable `false`, operation `countRecords` (`[contracts/http/v0/openapi.yaml:17-20]()`).
- `corpus_archived`: status class `409`, retryable `false`, operations including `searchRecords` and `pollChanges` (`[contracts/http/v0/openapi.yaml:21-24]()`).
- `batch_too_large`: status class `413`, retryable `false`, operation `ingestBatch` (`[contracts/http/v0/openapi.yaml:52-55]()`).

```mermaid
graph TD
    subgraph "Contract Sources"
        O["openapi.yaml"]
        M["manifest.schema.json"]
    end
    subgraph "Validation & Generation"
        V["validate.py & roundtrip_test.go"]
        CG["oapi-codegen & OpenAPI Generator"]
    end
    subgraph "Code & Docs Artifacts"
        TG["transport.gen.go"]
        CL["client/client.gen.go"]
        DOC["http-api.md"]
    end
    O --> V
    M --> V
    O --> CG
    CG --> TG
    CG --> CL
    O --> DOC
```
*Sources: [contracts/http/v0/openapi.yaml:1-47](), [contracts/http/v0/README.md:12-38]()*

---

## 2. Fixtures and Roundtrip Validation (`examples.json` and Checks)

To guarantee contract compliance across language ecosystems, `contracts/http/v0/examples.json` provides a comprehensive catalog of JSON fixtures covering every request and response schema (`[contracts/http/v0/examples.json:1-36]()`). Fixtures include structured inline ingest commands, manifest inputs, blob inputs, pending and resolved receipts, mixed batch requests, and search queries (`[contracts/http/v0/examples.json:3-252]()`).

Contract integrity is automatically tested using `contracts/http/v0/checks/roundtrip_test.go` (`[contracts/http/v0/checks/roundtrip_test.go:11-153]()`). The test harness reads `examples.json`, unmarshals each fixture into its corresponding generated Go struct target based on its declared schema name (such as `IngestCommand`, `Receipt`, `SearchRequest`, `SearchResponse`, `BatchRequest`, or `Error`), performs specialized field normalization (such as facet numeric bucket checks), marshals the object back to JSON, and verifies lossless roundtripping via `reflect.DeepEqual` (`[contracts/http/v0/checks/roundtrip_test.go:23-152]()`).

```mermaid
graph TD
    subgraph "Test Execution"
        EX["examples.json"] --> RT["TestContractRoundTrips"]
        RT --> SW["Switch Schema Selector"]
        SW -->|IngestCommand| IC["&IngestCommand{}"]
        SW -->|Receipt| RC["&Receipt{}"]
        SW -->|SearchRequest| SR["&SearchRequest{}"]
        IC & RC & SR --> UM["json.Unmarshal()"]
        UM --> MA["json.Marshal()"]
        MA --> DE["reflect.DeepEqual()"]
    end
```
*Sources: [contracts/http/v0/examples.json:1-252](), [contracts/http/v0/checks/roundtrip_test.go:11-153]()*

---

## 3. Code Generation and Client SDKs (`client/` and `transport.gen.go`)

Quivr utilizes automated code generators (`oapi-codegen` for Go and OpenAPI Generator for Python/TypeScript) to derive strongly typed client and server stubs directly from `openapi.yaml` (`[contracts/http/v0/README.md:32-38](), [internal/transport/generated/transport.gen.go:1-6]()`).

### Generated Go Client (`client/`)
The `client/` package provides primitives and request methods allowing external Go applications to interact securely with the Quivr HTTP API. It defines enum types with validation methods (e.g., `AdminDocumentEvaluation.Valid()`, `AdminDocumentState.Valid()`, `AvailabilityState.Valid()`) and complete request/response bindings (`[client/client.gen.go:1-67]()`).

### Server Transport Bindings (`transport.gen.go`)
Internal server routing and handler interfaces are generated into `internal/transport/generated/transport.gen.go` (`[internal/transport/generated/transport.gen.go:1-6]()`). The engine initializes its HTTP routes by combining a strict server implementation with middleware routers (`[internal/transport/httpapi/api.go:98-125]()`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        API_GO["internal/transport/httpapi/api.go:New()"] -->|registers routes| MUX["routing.New()"]
        MUX -->|binds strict server| TRANS["transport.HandlerWithOptions()"]
        TRANS --> STG["transport.NewStrictHandler()"]
        STG -->|implements interface| TGEN["internal/transport/generated/transport.gen.go"]
        CLI["client/client.gen.go"] -->|invokes endpoints| API_GO
    end
```
*Sources: [client/client.gen.go:1-40](), [internal/transport/generated/transport.gen.go:1-19](), [internal/transport/httpapi/api.go:98-125]()*

---

## 4. Documentation Generation and API Reference

Documentation for human developers and AI agent integration is synchronized with the transport contract. The primary reference document `docs/reference/http-api.md` is automatically generated from `contracts/http/v0/openapi.yaml` via `make generate` and verified for freshness by `make contracts` (`[docs/reference/http-api.md:1-10]()`). 

Additionally, `docs-site/openapi.yaml` serves as the OpenAPI specification utilized by frontend documentation portals and developer tooling, mirroring the structural requirements, authentication schemes, and public error mappings of the core engine contract (`[docs-site/openapi.yaml:1-10]()`).

Sources: [docs/reference/http-api.md:1-10](), [docs-site/openapi.yaml:1-15](), [contracts/http/v0/README.md:1-11]()

---

