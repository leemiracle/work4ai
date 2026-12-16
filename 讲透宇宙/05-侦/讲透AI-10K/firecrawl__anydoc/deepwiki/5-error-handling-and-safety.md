<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 5 Error Handling and Safety · fetched 2026-11-19 -->

# Error Handling and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/error.rs](src/error.rs)
- [src/package/limits.rs](src/package/limits.rs)

</details>



This page provides a high-level overview of how `anydoc` ensures robustness, security, and predictable error management when processing untrusted document inputs across all supported formats. The system follows a fail-fast philosophy for safety constraints while gracefully recovering from minor producer quirks.

For detailed information on specific subsystems, see the child pages:
- For resource caps, decompression budgets, and hardening fixtures, see [Resource Limits and Hardening](#5.1).
- For scanned PDF handling, page range reporting, and hosted OCR fallback, see [OCR and Hosted Fallback](#5.2).

## The ConvertError Model

When conversion is impossible due to unreadable inputs, encryption, or security violations, `anydoc` halts the pipeline and returns a structured [`ConvertError`](src/error.rs:14-52)() enum. Each variant provides machine-readable error codes used by bindings (`error.code`), alongside descriptive messages.

| Variant | Description | FFI Error Code |
| :--- | :--- | :--- |
| [`ConvertError::Unsupported`](src/error.rs:16-16)() | The input format is unknown or lacks a parser implementation. | `unsupported` |
| [`ConvertError::NeedsOcr`](src/error.rs:20-25)() | PDF pages are scanned or image-only and require OCR processing. | `needsOcr` |
| [`ConvertError::Malformed`](src/error.rs:28-33)() | The document structure is corrupt or unusable, with an optional part name. | `malformed` |
| [`ConvertError::Encrypted`](src/error.rs:35-35)() | The document is password-protected or encrypted. | `encrypted` |
| [`ConvertError::ResourceLimit`](src/error.rs:39-44)() | A fixed safety budget (decompression, XML depth, node count) was exceeded. | `resourceLimit` |
| [`ConvertError::MissingPart`](src/error.rs:46-49)() | A mandatory archive part or stream is absent. | `missingPart` |
| [`ConvertError::Io`](src/error.rs:51-51)() | Low-level system or file read errors. | `io` |

The [`is_fatal()`]() method on [`ConvertError`]() distinguishes between errors that can be swallowed during optional part recovery and those that must immediately halt the pipeline, with [`ResourceLimit`]() always classified as fatal `[src/error.rs:120-125]()`.

Sources: [src/error.rs:1-125]()

---

## Fixed Resource Limits and Hardening

To protect host applications against denial-of-service vectors such as ZIP bombs, XML entity expansion attacks ("billion laughs"), and memory exhaustion, `anydoc` enforces non-configurable limits defined in [`src/package/limits.rs`](src/package/limits.rs:1-44)(). Because real-world documents operate well below these thresholds, these caps provide strict security guarantees without impacting valid documents.

For a comprehensive breakdown of archive caps, XML depth restrictions, spreadsheet grid slots, and the abuse test suites, see [Resource Limits and Hardening](#5.1).

"Safety Enforcement Flow"
```mermaid
graph TD
    subgraph "src/package/limits.rs"
        L1["MAX_ENTRY_BYTES"]
        L2["MAX_XML_DEPTH"]
        L3["MAX_ASSET_TOTAL_BYTES"]
    end

    subgraph "src/error.rs"
        CE["ConvertError::ResourceLimit"]
        FATAL["is_fatal() == true"]
    end

    subgraph "Parser Implementation"
        P1["Archive Extraction"]
        P2["XML Walk"]
        P3["Asset Accumulation"]
    end

    P1 -- "Exceeds 128MB" --> CE
    P2 -- "Depth > 256" --> CE
    P3 -- "Total > 128MB" --> CE
    
    CE --> FATAL
    L1 -.-> P1
    L2 -.-> P2
    L3 -.-> P3
```
Sources: [src/package/limits.rs:1-44](), [src/error.rs:120-125]()

---

## Recovery Policy and Panic Safety

`anydoc` separates terminal safety violations from benign producer non-compliance. While resource limits and missing mandatory parts trigger an immediate conversion failure, optional parts and minor malformations are logged and skipped to maximize successful extractions.

For details on OCR fallback workflows, scanned page detection, and hosted integrations, see [OCR and Hosted Fallback](#5.2).

"Parser Recovery and Error Propagation"
```mermaid
graph TD
    subgraph "src/error.rs"
        ERR["ConvertError"]
        IS_FATAL["is_fatal()"]
    end

    subgraph "src/formats/mod.rs"
        PARSE["parse()"]
    end

    subgraph "Recovery Policy"
        REC["Recover/Log"]
        SKIP["Skip Optional"]
        FAIL["Terminal Error"]
    end

    PARSE --> ERR
    ERR --> IS_FATAL
    IS_FATAL -- "true (ResourceLimit)" --> FAIL
    IS_FATAL -- "false (Malformed/Missing)" --> BRANCH{"Is Part Required?"}
    BRANCH -- "Yes" --> FAIL
    BRANCH -- "No" --> REC
    REC --> SKIP
```
Sources: [src/error.rs:96-125](), [src/formats/mod.rs:1-38]()

---

