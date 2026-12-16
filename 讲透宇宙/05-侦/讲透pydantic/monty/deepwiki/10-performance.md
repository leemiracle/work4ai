<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 10 Performance · fetched 2026-11-25 -->

# Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-js/action.yml](.github/actions/install-js/action.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [crates/monty-bench/Cargo.toml](crates/monty-bench/Cargo.toml)
- [crates/monty-bench/benches/decode.rs](crates/monty-bench/benches/decode.rs)
- [crates/monty-bench/benches/main.rs](crates/monty-bench/benches/main.rs)
- [crates/monty-bench/benches/medium_response.json](crates/monty-bench/benches/medium_response.json)
- [crates/monty-bench/benches/pool.rs](crates/monty-bench/benches/pool.rs)
- [crates/monty-bench/build.rs](crates/monty-bench/build.rs)

</details>



This page documents Monty's performance strategy, focusing on execution speed, startup latency, benchmark infrastructure, and runtime optimization techniques. As a parent page, it provides a high-level overview of performance characteristics and delegates deep technical details to its child pages:

- [Runtime Optimizations](#10.1) — Immediate values, `SmallVec`, interning, hash caching, contains refs, GC tuning, string caches.
- [Benchmarking and Build Optimization](#10.2) — `monty-bench` suites, CodSpeed CI, startup latency scripts, PGO and release profiles.

---

## Performance Characteristics and Startup Latency

Monty emphasizes ultra-low startup latency, achieving sub-millisecond startup times as a native Rust library without dynamic linking overhead. The entire compilation process—parsing, preparation, and bytecode compilation—executes in-process in Rust, avoiding process spawning or dynamic module loading.

| Implementation | Startup Time | Notes |
|----------------|--------------|-------|
| **Monty** | **~0.06ms** | Parse + compile + execute expression (`1 + 1`) |
| Python `eval()` | 0.1ms | Direct evaluation, no process spawn |
| Starlark | 1.7ms | Embedded interpreter comparison |
| Python subprocess | ~30ms | Process startup overhead |
| Docker | ~195ms | Container initialization |
| Pyodide | ~2800ms | WASM runtime startup |

Startup timing is measured by scripts [scripts/startup_performance.py:23-32](). Key architectural factors contributing to this performance include:
- **In-process execution:** Avoids OS process spawning overhead.
- **No dynamic loading:** Statically linked dependencies without C extensions.
- **Fast compilation:** Bytecode compilation runs within microseconds.
- **No implicit stdlib imports:** Minimal initial state and no dynamic filesystem discovery.

Sources: [scripts/startup_performance.py:23-32]()

---

## Benchmark Infrastructure

Monty maintains a comprehensive benchmarking suite across `monty-bench`, evaluating core interpreter performance, isolation process overhead, and wire-protocol serialization throughput [crates/monty-bench/benches/main.rs:1-67](), [crates/monty-bench/benches/pool.rs:1-127](), [crates/monty-bench/benches/decode.rs:23-40]().

```mermaid
graph LR
    subgraph "monty-bench"
        MAIN["main.rs<br/>criterion_benchmark"]
        POOL["pool.rs<br/>session_checkout_run"]
        DECODE["decode.rs<br/>decode_benchmark"]
    end
    
    subgraph "CI & Protocol"
        CODSPEED[".github/workflows/codspeed.yml"]
        PROTO["monty_proto::decode_frame"]
    end
    
    MAIN --> CODSPEED
    POOL --> CODSPEED
    DECODE --> PROTO
```

Sources: [.github/workflows/codspeed.yml:1-113](), [crates/monty-bench/benches/main.rs:53-67](), [crates/monty-bench/benches/pool.rs:114-165](), [crates/monty-bench/benches/decode.rs:23-40]()

---

## Performance Strategy Summary

### Runtime Optimizations
Runtime efficiency is achieved through minimizing heap allocations and optimizing dispatch loops. For comprehensive coverage of these mechanisms, see [Runtime Optimizations](#10.1). Key topics include:
- Immediate values for small primitives.
- `SmallVec` utilization for arguments and collections.
- String, bytes, and long integer interning.
- Heap memory management and cycle collection.

### Benchmarking and Build Tuning
Performance regression testing and compilation tuning leverage modern tooling and Profile-Guided Optimization (PGO). For details, see [Benchmarking and Build Optimization](#10.2). Key topics include:
- Criterion and CodSpeed integration [.github/workflows/codspeed.yml:85-113]().
- `monty-bench` suite structure [crates/monty-bench/Cargo.toml:47-58]().
- Release profiles and PGO build workflows.

---

## Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["StartupLatency"]
        NL2["InterpreterBench"]
        NL3["IsolationOverhead"]
        NL4["PayloadDecoding"]
        NL5["CodSpeedCI"]
    end
    
    subgraph "CodeEntitySpace"
        CE1["scripts/startup_performance.py"]
        CE2["crates/monty-bench/benches/main.rs"]
        CE3["crates/monty-bench/benches/pool.rs"]
        CE4["crates/monty-bench/benches/decode.rs"]
        CE5[".github/workflows/codspeed.yml"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
```

Sources: [scripts/startup_performance.py:23-32](), [crates/monty-bench/benches/main.rs:53-67](), [crates/monty-bench/benches/pool.rs:114-165](), [crates/monty-bench/benches/decode.rs:23-40](), [.github/workflows/codspeed.yml:1-113]()

---

