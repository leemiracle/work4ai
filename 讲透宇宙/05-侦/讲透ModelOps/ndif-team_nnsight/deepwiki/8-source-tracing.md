<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 8 Source Tracing · fetched 2026-11-28 -->

# Source Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/generate.md](docs/usage/generate.md)
- [docs/usage/source.md](docs/usage/source.md)
- [src/nnsight/intervention/source.py](src/nnsight/intervention/source.py)
- [tests/test_source.py](tests/test_source.py)

</details>



## Purpose and Scope

Source tracing exposes operation-level observation and intervention inside a module’s `forward`, where ordinary module-level access does not expose the individual operations performed between a module’s inputs and outputs [src/nnsight/intervention/source.py:3-13](). It makes calls and assignments inside the forward addressable through `.source` [src/nnsight/intervention/source.py:15-32](), complementing access to a module’s own input and output [src/nnsight/intervention/source.py:49-50]().

This parent page summarizes the role of `.source` and points to the detailed guides. For usage patterns, operation access, recursive `.source`, and iteration, see [Using .source](#8.1). For AST rewriting and implementation details, see [Source Internals](#8.2).

Sources: [src/nnsight/intervention/source.py:3-32](), [src/nnsight/intervention/source.py:49-50]()

## Overview of Source Tracing

The interleaver observes values at locations provided to it; module inputs and outputs are two such locations. Source tracing adds locations within a module’s forward so intermediate operations can also be observed or changed [src/nnsight/intervention/source.py:3-13](). Calls and assignments are wrapped as operations, with call inputs and outputs made available for intervention and a skip gate able to bypass a call [src/nnsight/intervention/source.py:15-32]().

Source tracing is exposed as `envoy.source`; its operation handles offer `.input`, `.inputs`, `.output`, and `.skip` at a finer level than the module envoy [src/nnsight/intervention/source.py:49-50](). The two child pages cover the user-facing workflow and the machinery behind it: see [Using .source](#8.1) and [Source Internals](#8.2).

Sources: [src/nnsight/intervention/source.py:3-13](), [src/nnsight/intervention/source.py:15-32](), [src/nnsight/intervention/source.py:49-50]()

### Natural Language to Code Entity Mapping

This diagram connects the source-tracing concepts to the identifiers used by the implementation: `State`, `Controller`, `OP`, and `BIND` [src/nnsight/intervention/source.py:74-93](), alongside the operation handles exposed through `.source` [src/nnsight/intervention/source.py:49-50]().

Title: "Source Tracing Concepts and Entities"
```mermaid
graph TD
    Need["Observe operations inside forward"] --> Source["envoy.source"]
    Source --> State["State"]
    State --> Controller["Controller"]
    Controller --> OP["__nnsight_op__"]
    OP --> Handle["Interleaver.handle"]
    OP --> BIND["__nnsight_bind__"]
    Handle --> Access[".input / .inputs / .output / .skip"]
```

Sources: [src/nnsight/intervention/source.py:3-19](), [src/nnsight/intervention/source.py:49-50](), [src/nnsight/intervention/source.py:74-93]()

### Operation Interception Flow

Calls and assignments in the forward are rewritten to route values through `__nnsight_op__`; the helper brackets calls with `Interleaver.handle` and assignments use `__nnsight_bind__` [src/nnsight/intervention/source.py:15-32](), [src/nnsight/intervention/source.py:74-85]().

Title: "Forward Operation Interception"
```mermaid
graph LR
    Forward["module forward"] --> Rewrite["rewrite calls and assignments"]
    Rewrite --> OP["__nnsight_op__"]
    OP --> Handle["Interleaver.handle"]
    Rewrite --> BIND["__nnsight_bind__"]
    Handle --> Input[".input"]
    Handle --> Output[".output"]
    Handle --> Skip[".skip"]
```

Sources: [src/nnsight/intervention/source.py:15-32](), [src/nnsight/intervention/source.py:74-85]()

## Using .source

Use `.source` when the value of interest is inside a module’s forward rather than at a module boundary. The operation listing includes calls and assignments; operation names are based on the called function or assigned name, with occurrence counters [src/nnsight/intervention/source.py:15-32](). The child guide explains how to discover and access operations, read or intervene on their values, drill recursively into called functions, and work with `tracer.iter[:]`.

For practical patterns and details, see [Using .source](#8.1).

Sources: [src/nnsight/intervention/source.py:15-32]()

## Source Internals

The implementation rewrites a module’s forward so that calls and assignments pass through the operation wrapper [src/nnsight/intervention/source.py:15-32](). A per-module `State` tracks source and skip state, while the controller runs the module body and hands off module inputs and outputs; the controller is inert outside a trace [src/nnsight/intervention/source.py:40-47](), [src/nnsight/intervention/source.py:118-139]().

The source subsystem also defines `Compiled` as a record of instrumented code, operation names, source-line mappings, and original source text [src/nnsight/intervention/source.py:109-116](). For AST rewriting, accessors and envoys, caching, decorators, and `torch.compile` compatibility, see [Source Internals](#8.2).

Sources: [src/nnsight/intervention/source.py:40-47](), [src/nnsight/intervention/source.py:109-139]()

---

