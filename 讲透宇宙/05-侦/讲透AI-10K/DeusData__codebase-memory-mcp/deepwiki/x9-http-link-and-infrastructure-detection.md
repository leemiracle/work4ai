<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page HTTP Link and Infrastructure Detection · fetched 2026-11-19 -->

# HTTP Link and Infrastructure Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cbm/extract_k8s.c](internal/cbm/extract_k8s.c)
- [internal/cbm/service_patterns.c](internal/cbm/service_patterns.c)
- [internal/cbm/service_patterns.h](internal/cbm/service_patterns.h)
- [src/pipeline/pass_configlink.c](src/pipeline/pass_configlink.c)
- [src/pipeline/pass_envscan.c](src/pipeline/pass_envscan.c)
- [src/pipeline/pass_infrascan.c](src/pipeline/pass_infrascan.c)
- [src/pipeline/pass_k8s.c](src/pipeline/pass_k8s.c)
- [src/pipeline/pass_route_nodes.c](src/pipeline/pass_route_nodes.c)
- [src/pipeline/pass_semantic.c](src/pipeline/pass_semantic.c)
- [src/pipeline/pass_usages.c](src/pipeline/pass_usages.c)
- [src/pipeline/path_alias.c](src/pipeline/path_alias.c)
- [src/pipeline/path_alias.h](src/pipeline/path_alias.h)
- [tests/test_configlink.c](tests/test_configlink.c)
- [tests/test_incremental.c](tests/test_incremental.c)
- [tests/test_infrascan.c](tests/test_infrascan.c)
- [tests/test_integration.c](tests/test_integration.c)
- [tests/test_path_alias.c](tests/test_path_alias.c)
- [tests/test_store_checkpoint.c](tests/test_store_checkpoint.c)
- [tests/test_store_pragmas.c](tests/test_store_pragmas.c)

</details>



This page provides a detailed technical overview of the HTTP Link and Infrastructure Detection subsystem within the `codebase-memory-mcp` project. It covers the implementation of route matching, confidence scoring, and handling of infrastructure configuration files such as Dockerfiles, Kubernetes manifests, and environment files. The subsystems include passes like `pass_route_nodes`, `pass_infrascan`, `pass_k8s`, and `pass_envscan`, and auxiliary linking through `pass_configlink` and `doclinks`.

---

## Purpose and Scope

This subsystem aims to detect and correlate HTTP routes, service calls, and infrastructure configurations to enrich the knowledge graph with:

- **Route nodes** representing HTTP endpoint handlers.
- **HTTP_CALLS** and **ASYNC_CALLS** edges representing client calls and async message enqueuing, linked to canonical Route nodes.
- **Infrastructure maps** and resources discovered from Docker, Kubernetes/Kustomize, Terraform, and environment files.
- **Config and documentation links** aiding navigation between code and infra configurations.

By linking service routes, call sites, and infra resources, this subsystem enables cross-service dependency analysis and infrastructure-aware code intelligence.

---

## Architecture and Data Flow

The HTTP Link & Infrastructure Detection spans multiple passes in the indexing pipeline, integrated with:

- **Edge scanning and route node creation** (`pass_route_nodes.c`)
- **HTTP & async call pattern detection** (`service_patterns.c`)
- **Infrastructure file detection and parsing** (`pass_infrascan.c`)
- **Kubernetes manifest and Kustomize overlay extraction and graph linking** (`pass_k8s.c`)
- **Environment-based URL extraction and linking** (`pass_envscan.c`)
- **Configuration file linking & documentation linking** (`pass_configlink.c` and doclinks)

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Concepts"]
        API["API Route Definitions"]
        Clients["HTTP/Async Client Calls"]
        Infra["Infrastructure Files and Resources"]
        Env["Environment Variables/URLs"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PRN["pass_route_nodes.c\n- route_edge_visitor\n- cbm_route_canon_path()"]
        SP["service_patterns.c\n- lib_pattern_t\n- cbm_service_pattern_match()"]
        IS["pass_infrascan.c\n- cbm_is_dockerfile()\n- cbm_is_env_file()\n- cbm_is_kustomize_file()"]
        PK["pass_k8s.c\n- handle_kustomize()\n- K8s label matching"]
        PES["pass_envscan.c\n- env URL/secret extraction"]
        PCL["pass_configlink.c\n- config linking edge creation"]
        DOC["doclinks\n- doc reference linking"]
    end

    NaturalLanguageSpace -->|defines| PRN
    NaturalLanguageSpace -->|makes calls| SP
    Infra -->|detected and parsed by| IS
    Infra -->|manifest extraction & label mapping| PK
    Env -->|URL extraction| PES
    Infra -->|links| PCL
    API -->|documented| DOC

    PRN -->|creates| RouteNodes["Route Nodes"]
    SP -->|classifies| HttpCalls["HTTP_CALLS / ASYNC_CALLS Edges"]
    PK -->|creates| InfraMaps["INFRA_MAPS Edges"]
    PCL -->|creates| ConfigLinks["CONFIG_LINK Edges"]
    DOC -->|creates| DocLinks["Documentation Links"]
```

Sources:  
[src/pipeline/pass_route_nodes.c:1-196](), [internal/cbm/service_patterns.c:1-183](),  
[src/pipeline/pass_infrascan.c:139-227](), [src/pipeline/pass_k8s.c:1-188](),  
[src/pipeline/pass_envscan.c:1-15](), [src/pipeline/pass_configlink.c:_](), doclinks related files

---

## Route Extraction and Canonicalization

### Route Edge Visitor and Pass Behavior

The core of route detection lies in `pass_route_nodes.c`. After `HTTP_CALLS` and `ASYNC_CALLS` edges are resolved in prior steps, this pass scans these edges to:

1. Extract the `url_path` property from edge metadata.
2. Canonicalize the route path into a normalized form so that routes with differing path parameter formats match.
3. Generate deterministic route Qualified Names (QNs) for Route nodes.
4. Create or upsert Route nodes and retarget edges from library functions to these Route nodes.

This enables multiple services to share and link to common route nodes regardless of parameter syntax or framework conventions.

### Canonicalization of Route Paths (`cbm_route_canon_path`)

This function replaces all route parameter placeholders with a uniform `{}` token to normalize parameter notation across various frameworks:

| Placeholder Style                    | Examples            | Output   |
|------------------------------------|---------------------|----------|
| `:name` (Express, React Router)    | `/api/:id`          | `/api/{}`|
| `{name}` (Axum, Spring)             | `/item/{slug}`      | `/item/{}`|
| `<name>` (Flask, Rocket)             | `/user/<id>`        | `/user/{}`|
| `${...}` (JavaScript template)      | `/product/${id}`    | `/product/{}`|

This allows linking services with different routing syntax to the same normalized route QN.

```c
const char *cbm_route_canon_path(const char *in, char *out, size_t out_sz);
```

The output buffer `out` receives the canonical route string truncated safely if necessary.

### Route QN Format

- **HTTP routes:** `__route__METHOD__/canonicalized_path` (e.g. `__route__GET__/api/orders/{}`)
- **Async routes:** `__route__BROKER__path` (e.g. `__route__pubsub__orders`)

This deterministic naming ensures route nodes will match client call edges from any service.

Sources:  
[src/pipeline/pass_route_nodes.c:40-129](), [src/pipeline/pass_route_nodes.c:163-196]()

---

## Service Pattern Matching (`service_patterns.c`)

Service library calls are matched by scanning the **resolved qualified names** (QNs) of callees to detect known HTTP clients and async messaging brokers.

### Pattern Definitions

The static arrays `http_libraries[]` and `async_libraries[]` contain substrings of library identities to match against resolved QNs:

| Category    | Examples of Library Substrings                                                              | Resulting Edge |
|-------------|---------------------------------------------------------------------------------------------|----------------|
| **HTTP**    | `requests`, `httpx`, `aiohttp`, `axios`, `net/http`, `OkHttp`, `RestTemplate`, `reqwest`, `curl`, `Alamofire`, `Dio`, `HTTPoison`, `sttp` | `HTTP_CALLS`    |
| **Async**   | `cloudtasks`, `pubsub`, `sqs`, `sns`, `lambda`, `kafka`, `rabbitmq`, `amqp`, `celery`, `sidekiq`, `resque`, `ActiveJob`, `dramatiq`        | `ASYNC_CALLS`   |

### Matching Algorithm

- The matching looks for **library identifiers as independent segments** within QNs to avoid false positives (`cbm_service_pattern_match`).
- The suffix of the method name (e.g., `.get`, `.post`) is used to determine HTTP method when applicable.
- Brokers for async are recorded as properties for correct routing.

This classification guides edge labeling and enriches call site metadata with protocol and broker info.

Sources:  
[internal/cbm/service_patterns.c:20-83](), [internal/cbm/service_patterns.c:160-183]()

---

## Infrastructure File Scanning and Linking

### General Infrastructure Detection (`pass_infrascan.c`)

The `pass_infrascan.c` module identifies infrastructure-related files and extracts relevant data:

- **Dockerfiles**: Identified by name `Dockerfile` or variants (e.g., `Dockerfile.dev`, `.dockerfile` suffix).
- **Docker Compose**: Files like `docker-compose.yml`.
- **Cloud Build Config**: Files like `cloudbuild.yaml`.
- **Env Files**: `.env` and `.env.*` files.
- **Kustomize**: `kustomization.yaml` / `.yml` manifest overlays.
- **Terraform files**: via content heuristics.

Heuristics use case-insensitive matching, file extension checking, and content line prefix parsing.

### Kubernetes and Kustomize Pass (`pass_k8s.c`)

This pass processes YAML or Kustomize overlay files discovered in the repo:

1. **Kustomize overlays**:
   - Emits `Module` nodes representing overlays.
   - Inserts `IMPORTS` edges to referenced resources in `resources`, `bases`, `patches`, or `components`.
2. **Kubernetes manifests**:
   - Emits one `Resource` node per manifest (only the first YAML document tracked currently).
   - Records labels for services and workloads.
3. **Cross-manifest label selector mapping**:
   - Matches Services to workload Pods by matching Service `spec.selector` label values to Pod label values or Pod names.
   - Creates `INFRA_MAPS` edges linking Service resource nodes to workload nodes, modeling actual runtime traffic routing.

This pass facilitates deeper linkages from code and config to infrastructure semantics.

```mermaid
flowchart TD
    subgraph InfraScan
        Files["Discovered Files"]
        Dockerfile["Dockerfile & Compose"]
        Envfiles[".env Files"]
        K8sYAML["Kubernetes YAML"]
        Terraform["Terraform Files"]
    end

    Files -->|Dockerfile Detection| Dockerfile
    Files -->|Env File Detection| Envfiles
    Files -->|K8s / Kustomize Detection| K8sYAML
    Files -->|Terraform Detection| Terraform

    K8sYAML -->|Creates| ModuleNodes["Module Nodes (Kustomize)"]
    K8sYAML -->|Creates| ResourceNodes["Resource Nodes (K8s)"]
    K8sYAML -->|INFRA_MAPS Edges| ServiceToWorkloads["Service → Workloads"]

    Dockerfile -->|Detected & Parsed| InfraEntities["Infra Entities"]
    Envfiles -->|Env URL Extraction| EnvEntities["Env URL Nodes"]
    Terraform -->|Parsed| TerraformEntities["Terraform Resources"]
```

Sources:  
[src/pipeline/pass_infrascan.c:130-226](), [src/pipeline/pass_k8s.c:1-188]()

---

## Environment Variable Scanning (`pass_envscan.c`)

This lightweight pass scans `.env` files and shell scripts for environment variable entries likely to describe service URLs or connection strings:

- Looks for variable names ending in `_URL`, `_ENDPOINT`, `_HOST`, `_BROKER`, or similar.
- Parses values for URL substrings and secrets patterns.
- Associates detected URLs with route nodes or config entries to create linking metadata.
- Enables static hints for dynamic service configurations, complementing code-side static analysis.

Sources:  
[src/pipeline/pass_envscan.c:1-15]()

---

## Configuration Linking and Documentation Links

Beyond infra file detection, the pipeline supports adding **config linking edges** with `pass_configlink`, which link configuration files or sections to service nodes or route nodes, improving navigation and understanding of config-to-service mappings.

Additionally, **doclinks** connect source nodes or infra entities to documentation references, bolstering contextual knowledge.

Sources:  
[src/pipeline/pass_configlink.c:_]() (implementation details not shown but invoked in pipeline)

---

## Summary: Data Flow in HTTP Link and Infra Detection

```mermaid
flowchart LR
    subgraph DiscoveryPhase
        DirScan["File Discovery (discover)"]
        DetectInfra["pass_infrascan: Infer infra file types"]
    end

    subgraph ParsingPhase
        ParseInfra["Parse Dockerfiles, Terraform, .env"]
        ParseK8s["pass_k8s: Parse K8s / Kustomize Manifests"]
        ParseEnv["pass_envscan: Parse env vars and URLs"]
    end

    subgraph RouteEdgeProcessing
        ServicePattern["service_patterns.c: classify HTTP/Async libs"]
        RouteNodes["pass_route_nodes.c: create Route nodes, canonicalize"]
    end

    subgraph GraphUpdate
        InsertNodes["Upsert Route / Module / Resource nodes"]
        InsertEdges["Create HTTP_CALLS, ASYNC_CALLS, INFRA_MAPS, CONFIG_LINK edges"]
    end

    DirScan --> DetectInfra
    DetectInfra -->|Infra classification| ParseInfra
    DirScan --> ParseK8s
    ParseInfra --> InsertNodes
    ParseK8s --> InsertNodes
    ParseEnv --> InsertNodes
    ServicePattern --> RouteNodes
    RouteNodes --> InsertNodes
    InsertNodes --> InsertEdges
```

---

# Key Functions and Classes

| File                     | Function/Type                          | Description                                              |
|--------------------------|-------------------------------------|----------------------------------------------------------|
| `pass_route_nodes.c`     | `route_edge_visitor`                 | Scans graph edges for HTTP/Async calls, creates Route nodes and retargets edges. |
|                          | `cbm_route_canon_path`               | Canonicalizes route path parameters into `{}` tokens.   |
| `service_patterns.c`     | `cbm_service_pattern_match`          | Classifies resolved QNs into HTTP/Async call edge types.|
|                          | `http_libraries`, `async_libraries` | Arrays of known libraries to detect.                     |
| `pass_infrascan.c`       | `cbm_is_dockerfile`                  | Detects Dockerfile by filename.                           |
|                          | `cbm_is_kustomize_file`              | Detects kustomization.yaml files.                         |
|                          | `cbm_is_env_file`                    | Detects .env files.                                       |
| `pass_k8s.c`             | `handle_kustomize`                   | Creates Module nodes for Kustomize overlays and IMPORTS edges. |
|                          | K8s label selector matching structs | Stores Service and workload labels, matches on selector/value basis. |
| `pass_envscan.c`         | (various parsers)                    | Extract environment URLs/secrets for linking.            |
| `pass_configlink.c`      | (not shown)                         | Adds config linking edges in the knowledge graph.        |

---

# Summary

The HTTP Link and Infrastructure Detection subsystem tightly integrates route extraction, canonicalization, HTTP/async call classification, and infrastructure file scanning to produce key `Route` nodes and edges in the knowledge graph. This multi-pass pipeline uses service patterns, JSON property extraction, YAML manifest parsing, and environment scanning to link code, service definitions, and infrastructure configurations.

---

## Sources

- [src/pipeline/pass_route_nodes.c:1-196]()
- [internal/cbm/service_patterns.c:1-183]()
- [src/pipeline/pass_infrascan.c:130-227]()
- [src/pipeline/pass_k8s.c:1-188]()
- [src/pipeline/pass_envscan.c:1-15]()
- [src/pipeline/pass_configlink.c:_]()

---

