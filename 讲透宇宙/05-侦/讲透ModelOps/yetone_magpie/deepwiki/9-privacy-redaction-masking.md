<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 9 Privacy, Redaction & Masking · fetched 2026-11-28 -->

# Privacy, Redaction & Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/gateway/keepalive_masked_test.go](internal/gateway/keepalive_masked_test.go)
- [internal/gateway/masked_ping_split_test.go](internal/gateway/masked_ping_split_test.go)
- [internal/gateway/redact.go](internal/gateway/redact.go)
- [internal/gateway/redact_heldback_test.go](internal/gateway/redact_heldback_test.go)
- [internal/gateway/redact_roundtrip_test.go](internal/gateway/redact_roundtrip_test.go)
- [internal/redact/argstail_test.go](internal/redact/argstail_test.go)
- [internal/redact/dateword.go](internal/redact/dateword.go)
- [internal/redact/escape_test.go](internal/redact/escape_test.go)
- [internal/redact/eval_cases_test.go](internal/redact/eval_cases_test.go)
- [internal/redact/eval_test.go](internal/redact/eval_test.go)
- [internal/redact/export_test.go](internal/redact/export_test.go)
- [internal/redact/fieldvalue.go](internal/redact/fieldvalue.go)
- [internal/redact/fieldvalue_test.go](internal/redact/fieldvalue_test.go)
- [internal/redact/hexliteral_test.go](internal/redact/hexliteral_test.go)
- [internal/redact/identname_test.go](internal/redact/identname_test.go)
- [internal/redact/json.go](internal/redact/json.go)
- [internal/redact/keepalive_held_test.go](internal/redact/keepalive_held_test.go)
- [internal/redact/known.go](internal/redact/known.go)
- [internal/redact/model.go](internal/redact/model.go)
- [internal/redact/model_test.go](internal/redact/model_test.go)
- [internal/redact/modelfits_test.go](internal/redact/modelfits_test.go)
- [internal/redact/more.go](internal/redact/more.go)
- [internal/redact/nextfield_test.go](internal/redact/nextfield_test.go)
- [internal/redact/package_known_test.go](internal/redact/package_known_test.go)
- [internal/redact/package_names_test.go](internal/redact/package_names_test.go)
- [internal/redact/publicid_test.go](internal/redact/publicid_test.go)
- [internal/redact/redact.go](internal/redact/redact.go)
- [internal/redact/redact_test.go](internal/redact/redact_test.go)
- [internal/redact/restore_reporter_test.go](internal/redact/restore_reporter_test.go)
- [internal/redact/restore_test.go](internal/redact/restore_test.go)
- [internal/redact/rules_test.go](internal/redact/rules_test.go)
- [internal/redact/scrub.go](internal/redact/scrub.go)
- [internal/redact/scrub_memo_test.go](internal/redact/scrub_memo_test.go)
- [internal/redact/testdata/eval-astrlink.json](internal/redact/testdata/eval-astrlink.json)
- [internal/redact/testdata/eval-model.json](internal/redact/testdata/eval-model.json)
- [internal/redact/thingname.go](internal/redact/thingname.go)
- [internal/redact/thingname_test.go](internal/redact/thingname_test.go)
- [internal/redact/token_count_test.go](internal/redact/token_count_test.go)
- [internal/redact/writer.go](internal/redact/writer.go)
- [internal/redact/zhname.go](internal/redact/zhname.go)
- [internal/redact/zhname_test.go](internal/redact/zhname_test.go)
- [internal/redact/zhword_known_test.go](internal/redact/zhword_known_test.go)

</details>



## Purpose & Scope
Magpie’s privacy plane intercepts outbound AI requests and inbound responses to keep sensitive information—such as API keys, private tokens, passwords, and personal data (PII)—securely on the local machine [internal/redact/redact.go:1-6](). Rather than sending raw text to model vendors, Magpie substitutes sensitive spans with consistent deterministic placeholders (e.g., `{{SECRET_k3v9x2mq}}`) and restores them on the return stream [internal/redact/redact.go:8-16](). 

This page provides a high-level architectural overview of Magpie's privacy subsystems. Detailed implementation specifics are covered in the following child pages:
- [Redaction Engine](#9.1) — internal/redact rule models, JSON-aware rewriting, known words, and streaming rewrites [internal/redact/redact.go:1-17]().
- [PII Detection & Native Privacy Filter](#9.2) — internal/pii token finding, AstrLink Guard BERT/CoreML models, and the `pf-serve` C++ binary [internal/redact/model.go:11-30]().
- [Masking Records & UI](#9.3) — internal/maskrec store, gateway routing integration, and frontend UI views [internal/gateway/redact.go:15-19]().

Sources: [internal/redact/redact.go:1-17](), [internal/gateway/redact.go:15-29]()

---

## 1. Redaction Engine
The redaction engine (`internal/redact`) processes request bodies, headers, and tool arguments before they are transmitted to any upstream AI provider. It relies on a combination of regular expression rule sets, structural JSON inspection, and known-value tracking to ensure placeholders remain consistent across multi-turn conversations.

Key responsibilities managed by the redaction engine include:
- **Rule-Based Scrubbing**: Identifying secrets (`PRIVATE_KEY`, `API_KEY`) and personal identifiers using regex patterns and token boundaries [internal/redact/redact.go:123-162]().
- **JSON-Aware Rewriting**: Respecting vendor schemas, tool argument definitions, and sealed cryptographic signatures (`signature`, `encrypted_content`, `tool_use_id`) to prevent schema validation failures (HTTP 400s) [internal/redact/json.go:19-51]().
- **Deterministic Placeholders**: Maintaining keyed HMAC-derived placeholder hashes so that identical inputs map to identical placeholders throughout a session [internal/redact/redact.go:8-13]().
- **Known-Value Caching**: Remembering previously scrubbed tokens via `addKnown` and `knownSpans` so that un-patterned words referenced by a model are consistently masked [internal/redact/known.go:53-74]().
- **Heuristic Chinese Name Recognition**: Combining surname catalogs (`zhSurnames`) and grammatical contextual rules (`zhWordNotName`) to detect names in free-form Chinese text [internal/redact/zhname.go:19-131]().

For deep technical details, see [Redaction Engine](#9.1).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural_Language_Space"]
        A["RawOutboundPrompt: \"Deploying key sk-ant-api03-xyz... for Alice\""]
    end

    subgraph Code_Entity_Space ["Code_Entity_Space"]
        B["redact.Mask()"] --> C["redact.scan()"]
        C --> D["redact.knownSpans()"]
        D --> E["redact.Replace()"]
    end

    subgraph Protected_Payload_Space ["Protected_Payload_Space"]
        F["ScrubbedPayload: \"Deploying key {{SECRET_a8f1b2c3}} for {{PERSON_9e8d7c6b}}\""]
    end

    A --> B
    E --> F

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 1: Transformation flow from natural language to protected payload via redaction code entities.*

Sources: [internal/redact/redact.go:1-88](), [internal/redact/json.go:19-75](), [internal/redact/known.go:52-74](), [internal/redact/zhname.go:19-27]()

---

## 2. PII Detection Models & Native Privacy Filter
Beyond static regex rules, Magpie incorporates local machine learning models (`internal/pii`) to detect unstructured Personal Identifiable Information (PII) such as unlabelled names, unstructured addresses, and passwords without key prefixes [internal/redact/model.go:11-15](). 

The architecture supports model backends including AstrLink Guard and the Privacy Filter C++ binary (`pf-serve`), which work in tandem with text chunking strategies, bounded timeouts, and LRU caching handled by model wrappers [internal/redact/model.go:26-30]().

For deep technical details, see [PII Detection & Native Privacy Filter](#9.2).

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural_Language_Space"]
        T["TextChunk: \"Contact user John Doe at 555-0199\""]
    end

    subgraph Code_Entity_Space ["Code_Entity_Space"]
        T --> F["redact.Model"]
        F --> B{"BackendSelector"}
        B -->|AstrLinkGuard| G["guard.Load()"]
        B -->|PrivacyFilter| S["pf-serve binary"]
        G --> Res["[]redact.Found Spans"]
        S --> Res
    end

    subgraph Redaction_Integration ["Redaction_Integration"]
        Res --> M["redact.modelSpans()"]
    end

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Figure 2: PII detection engine mapping text chunks to model inference backends.*

Sources: [internal/redact/model.go:11-50]()

---

## 3. Masking Records & User Interface
Magpie logs and tracks redaction operations to provide audit visibility and runtime configuration settings. The gateway integrates these components to manage user interactions, live statistics, and diagnostic traces via `gateway.redacted` and related handlers [internal/gateway/redact.go:21-38]().

Key user-facing and storage subsystems include:
- **Masking Store (`internal/maskrec`)**: Persists audit trails and records of masked entities for session auditing [internal/gateway/redact.go:19-119]().
- **Gateway Masking Handlers (`gateway/masked.go`)**: Manages the lifecycle of request/response interception middleware points [internal/gateway/redact.go:32-60]().
- **Redaction Plugin Page & UI (`plugins/redact`)**: Exposes interactive components and configuration panels allowing users to fine-tune active rules, adjust model sensitivity sliders, and view masked replacement mappings.

For deep technical details, see [Masking Records & UI](#9.3).

Sources: [internal/gateway/redact.go:15-119]()

---

