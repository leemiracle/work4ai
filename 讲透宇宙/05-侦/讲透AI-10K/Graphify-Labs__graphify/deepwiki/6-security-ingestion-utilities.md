<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · page 6 Security, Ingestion & Utilities · fetched 2026-11-19 -->

# Security, Ingestion & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [graphify/__init__.py](graphify/__init__.py)
- [graphify/extractors/commonlisp.py](graphify/extractors/commonlisp.py)
- [graphify/extractors/terraform.py](graphify/extractors/terraform.py)
- [graphify/ingest.py](graphify/ingest.py)
- [graphify/security.py](graphify/security.py)
- [tests/test_ingest.py](tests/test_ingest.py)
- [tests/test_ingest_capture_race.py](tests/test_ingest_capture_race.py)
- [tests/test_ingest_url_type.py](tests/test_ingest_url_type.py)
- [tests/test_rationale.py](tests/test_rationale.py)
- [tests/test_security.py](tests/test_security.py)
- [tests/test_terraform.py](tests/test_terraform.py)
- [tests/test_terraform_modules.py](tests/test_terraform_modules.py)

</details>



This page provides a high-level overview of the system’s cross-cutting concerns focused on security validation, URL ingestion, multimedia transcription, and miscellaneous utility modules. These modules support the safe intake of data from diverse sources (local files, remote URLs, multimedia) and ensure proper sanitization and normalization before integration into the knowledge graph [graphify/security.py:1-33](), [graphify/ingest.py:1-15]().

It acts as a foundational layer behind the core pipeline stages by safeguarding against malicious inputs, expanding ingestion capabilities across media formats, and providing supporting helpers that unify common tasks [SECURITY.md:23-45]().

The details and implementation specifics of each concern are covered in the child pages linked below.

---

## Security & Input Validation

The `graphify/security.py` module is the core security enforcement layer. It prevents attacks such as Server-Side Request Forgery (SSRF), path traversal, memory exhaustion via oversized graph inputs, and prompt injection risks during LLM pipeline operations [graphify/security.py:1-33](), [SECURITY.md:27-45]().

Key features include:
- **URL Validation and SSRF Protection**: Uses allowlisted URI schemes (`http`, `https`) and DNS resolution combined with IP address filtering in `validate_url()` to reject private, reserved, loopback, or cloud metadata source IPs before opening any network connection [graphify/security.py:20-158]().
- **Resource Size Caps**: Strict caps protect against memory bombs: binary fetches are limited to 50MB (`_MAX_FETCH_BYTES`), text fetches to 10MB (`_MAX_TEXT_BYTES`), and graph JSON files default to a 512 MiB limit governed by `_max_graph_file_bytes()` and `GRAPHIFY_MAX_GRAPH_BYTES` [graphify/security.py:21-66]().
- **Path Guards**: Enforces that all graph file paths reside within the intended `graphify-out` directory subtree using `validate_graph_path()` [graphify/security.py:18-19](), [SECURITY.md:34]().
- **Label and Metadata Sanitization**: Strips control characters and enforces length caps on node labels and metadata [graphify/security.py:1-12](), [SECURITY.md:35-36]().

### Security Validation Pipeline

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        URLInput["URL Input String"] --> ValidateUrl["validate_url()"]
        SizeInput["Graph JSON File"] --> SizeCheck["_max_graph_file_bytes()"]
    end

    subgraph "Code_Entity_Space"
        ValidateUrl --> Guard["_SSRFGuardedHTTPConnection"]
        Guard --> SafeFetch["safe_fetch()"]
        SizeCheck --> LoadGraph["build_from_json()"]
    end
```
*Figure 1: Bridging natural language and URL inputs to secure fetch routines and graph loading validations.*

Sources: [graphify/security.py:20-66](), [graphify/security.py:105-158](), [SECURITY.md:27-45]()

For full details on all security validations and defenses, see the child page: **[Security & Input Validation](#6.1)**.

---

## URL Ingestion & Multimedia Transcription

The ingestion pipeline enables graphify to extend its analysis beyond local files by downloading, normalizing, and annotating content from diverse URL types and media formats [graphify/ingest.py:1-15]():

- **URL Ingestion**: The `graphify/ingest.py` module detects URL types (e.g., arXiv, Twitter/X, generic web pages) via `_detect_url_type()` and dispatches to specialized fetchers that convert resources into annotated Markdown files containing YAML frontmatter metadata generated with `_yaml_str()` [graphify/ingest.py:17-92]().
- **Audio/Video Transcription**: Multimedia files and streams are converted into text transcripts using `faster-whisper`, integrating spoken content into the knowledge graph.
- **Query/Memory Logging**: Persistent query logs and AI interaction data are handled via helper routines like `save_query_result()` to support iterative learning [tests/test_ingest.py:1-112]().

### Ingestion and Transcription Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RemoteURL["Remote URL Input"] --> Detect["_detect_url_type()"]
        MediaFile["Audio/Video Stream"] --> Transcribe["transcribe()"]
    end

    subgraph "Code_Entity_Space"
        Detect --> ArxivFetch["_fetch_arxiv()"]
        Detect --> TweetFetch["_fetch_tweet()"]
        ArxivFetch --> YamlWriter["_yaml_str()"]
        TweetFetch --> YamlWriter
        Transcribe --> Whisper["faster-whisper"]
        YamlWriter --> MarkdownOut["Annotated Markdown"]
    end
```
*Figure 2: Flow from natural language URLs and media streams into specialized ingestion handlers and normalized Markdown outputs.*

Sources: [graphify/ingest.py:1-190](), [tests/test_ingest.py:1-112]()

For comprehensive information about ingestion workflows and multimedia transcription, see the child page: **[URL Ingestion, Transcription & Utility Modules](#6.2)**.

---

## Utility Modules

Several supplementary utility modules operate across the codebase to streamline common concerns and enforce consistency:

| Module                      | Purpose                                                  | Important Symbols/Functions                                  |
|-----------------------------|----------------------------------------------------------|-------------------------------------------------------------|
| `paths.py`                  | Centralizes filesystem path conventions (e.g., output dirs) | `GRAPHIFY_OUT`, `GRAPHIFY_OUT_NAME` [graphify/security.py:18]() |
| `ids.py`                    | Deterministic node/edge ID generation and management     | `hash_id()`, `path_to_id()` [graphify/extractors/base.py:10]() |
| `file_slice.py`             | Read and manage file content slices for context queries  | `read_lines()`                                              |
| `querylog.py`               | Persists user query logs and AI interaction data         | `save_query_result()` [tests/test_ingest.py:1-10]()          |
| `manifest_ingest.py`        | Handles manifest format ingestion                         | -                                                           |
| `mcp_ingest.py`             | Supports MCP protocol ingestion/serving aspects          | -                                                           |
| `semantic_cleanup.py`       | Post-processing of semantic extraction results           | Sanitization utils                                          |
| `benchmark.py`              | Tracks time/resource usage for pipeline phases            | `BenchmarkContext`                                          |
| `security.py`               | Core security validation (covered above)                  | `validate_url()`, `safe_fetch()`, `sanitize_label()` [graphify/security.py:1-18](). |

Sources: [graphify/security.py:18](), [graphify/extractors/base.py:10](), [tests/test_ingest.py:1-10]()

---

For detailed technical information on each topic presented here, consult the corresponding child pages:

- **[Security & Input Validation](#6.1)** — Deep dive into URL validation, SSRF-safe fetches, path guards, label & metadata sanitization, graph file size limits, and prompt injection defenses.
- **[URL Ingestion, Transcription & Utility Modules](#6.2)** — Detailed explanation of URL content fetching and normalization, multimedia transcription with faster-whisper, and auxiliary utilities supporting ingestion and query logging.

---

