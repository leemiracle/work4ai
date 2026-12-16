<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 7 HTTP Processing and Transformation · fetched 2026-11-22 -->

# HTTP Processing and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/http/ext_authz.rs](crates/agentgateway/src/http/ext_authz.rs)
- [crates/agentgateway/src/http/ext_authz_tests.rs](crates/agentgateway/src/http/ext_authz_tests.rs)
- [crates/agentgateway/src/http/ext_proc.rs](crates/agentgateway/src/http/ext_proc.rs)
- [crates/agentgateway/src/http/ext_proc_tests.rs](crates/agentgateway/src/http/ext_proc_tests.rs)
- [crates/agentgateway/src/http/mod.rs](crates/agentgateway/src/http/mod.rs)
- [crates/agentgateway/src/http/remoteratelimit.rs](crates/agentgateway/src/http/remoteratelimit.rs)
- [crates/agentgateway/src/http/remoteratelimit_tests.rs](crates/agentgateway/src/http/remoteratelimit_tests.rs)

</details>



This page provides a high-level overview of how Agentgateway handles HTTP request and response processing, header manipulation, and body transformation. It outlines the core concepts and key subsystems involved in processing HTTP messages within the gateway data plane. Detailed technical information is covered in dedicated child pages linked below.

Agentgateway implements a comprehensive pipeline to process and transform HTTP traffic passing through the gateway. This includes support for manipulating request and response messages, handling HTTP headers and pseudo-headers, modifying message bodies, and integrating with external gRPC-based processing services.

The HTTP pipeline unifies request and response handling via robust abstractions such as `RequestOrResponse`, ensuring consistent treatment of headers and bodies across exchanges [crates/agentgateway/src/http/mod.rs:104-110]().

For further technical depth, each aspect of HTTP processing is covered in its own focused child page:

- [Request and Response Processing](#7.1) — covers request/response abstractions, error handling, policy responses, and body buffering.  
- [Header and Pseudo-Header Handling](#7.2) — details the handling of HTTP/2 pseudo-headers and header mutations.  
- [Body Transformation](#7.3) — explains CEL-based body rewriting, buffering strategies, and size limits.  
- [External Processing (ExtProc)](#7.4) — describes the integration with external processing services via Envoy's gRPC `ext_proc` protocol.  

---

## Transformation Pipeline Architecture

The transformation pipeline bridges natural language concepts with concrete code entities across the data plane.

Diagram: Transformation Pipeline Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Req["HTTP Request"]
        Res["HTTP Response"]
        Trans["Transformation Logic"]
        Ext["External Service"]
    end

    subgraph "CodeEntitySpace"
        ReqOrResp["RequestOrResponse enum<br/>(crates/agentgateway/src/http/mod.rs:104-110)"]
        ApplyHeader["apply_header fn<br/>(crates/agentgateway/src/http/mod.rs:144-221)"]
        ExtProcMod["ext_proc module<br/>(crates/agentgateway/src/http/ext_proc.rs:1-30)"]
    end

    Req --> ReqOrResp
    Res --> ReqOrResp
    Trans --> ApplyHeader
    Ext --> ExtProcMod
```

This mapping illustrates how incoming requests and responses utilize the managed `RequestOrResponse` abstraction (`[crates/agentgateway/src/http/mod.rs:104-110]()`), while header mutations are applied through helper functions (`[crates/agentgateway/src/http/mod.rs:144-221]()`).

Sources:  
[crates/agentgateway/src/http/mod.rs:104-110]()  
[crates/agentgateway/src/http/mod.rs:144-221]()  
[crates/agentgateway/src/http/ext_proc.rs:1-30]()

---

## Request and Response Processing

Request and response processing is anchored around the mutable `RequestOrResponse` abstraction, which unifies manipulation of request headers, methods, URIs, and response statuses [crates/agentgateway/src/http/mod.rs:104-122](). Policies can inspect bodies, set deadlines, and short-circuit request flows.

For complete technical details, see [Request and Response Processing](#7.1).

Sources:  
[crates/agentgateway/src/http/mod.rs:104-122]()

---

## Header and Pseudo-Header Handling

Agentgateway manages standard HTTP headers alongside HTTP/2 pseudo-headers such as method, scheme, authority, path, and status [crates/agentgateway/src/http/mod.rs:150-221](). Header operations normalize mutations (such as mapping `Host` header modifications to the `:authority` pseudo-header for requests) and validate header names and values.

Header mutations are coordinated across requests and responses while preserving protocol semantics.

For full implementation details, see [Header and Pseudo-Header Handling](#7.2).

Sources:  
[crates/agentgateway/src/http/mod.rs:144-221]()

---

## Body Transformation

Body transformation allows inspecting and rewriting message payloads. Because expressions or filters often require contiguous payloads, the gateway implements buffering strategies to safely accumulate or inspect streaming bodies before evaluation.

Diagram: Body Buffering and Transformation Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputBody["Incoming Stream Body"]
        LimitConfig["Buffer Limit Enforcement"]
        OutputBody["Inspected / Transformed Body"]
    end

    subgraph "CodeEntitySpace"
        ReqOrRespBody["RequestOrResponse body<br/>(crates/agentgateway/src/http/mod.rs:137-142)"]
        ReplaceBodyBytes["replace_body_bytes fn<br/>(crates/agentgateway/src/http/mod.rs:124-129)"]
    end

    InputBody --> ReqOrRespBody
    ReqOrRespBody --> ReplaceBodyBytes
    ReplaceBodyBytes --> OutputBody
```

For detailed information on body rewriting, buffering modes, and size thresholds, see [Body Transformation](#7.3).

Sources:  
[crates/agentgateway/src/http/mod.rs:124-142]()

---

## External Processing (ExtProc)

Agentgateway integrates with external HTTP processing services using Envoy's gRPC `ext_proc` protocol [crates/agentgateway/src/http/ext_proc.rs:1-30](). This allows external processors to participate in the request/response lifecycle by inspecting and mutating headers, bodies, and trailers over bidirectional gRPC streams.

External processors can dynamically influence routing, enforce security policies, or transform message payloads before forwarding to upstream backends.

For complete details on streaming integration and mutation rules, see [External Processing (ExtProc)](#7.4).

Sources:  
[crates/agentgateway/src/http/ext_proc.rs:1-30]()

---

