<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 13 Common Pitfalls and Errors · fetched 2026-11-28 -->

# Common Pitfalls and Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/errors/batching-not-implemented.md](docs/errors/batching-not-implemented.md)
- [docs/errors/cannot-access-outside-interleaving.md](docs/errors/cannot-access-outside-interleaving.md)
- [docs/errors/debug-mode.md](docs/errors/debug-mode.md)
- [docs/errors/invoke-during-execution.md](docs/errors/invoke-during-execution.md)
- [docs/errors/out-of-order-error.md](docs/errors/out-of-order-error.md)
- [docs/errors/save-outside-trace.md](docs/errors/save-outside-trace.md)
- [docs/errors/symptom-index.md](docs/errors/symptom-index.md)
- [docs/errors/with-block-not-found.md](docs/errors/with-block-not-found.md)
- [docs/reference/migrating-to-0.8.md](docs/reference/migrating-to-0.8.md)

</details>





This page catalogs common errors, gotchas, and troubleshooting strategies when using NNsight. Because NNsight uses deferred execution, greenlet-based interleaving, and proxy objects, runtime behavior can diverge significantly from standard PyTorch code. This page provides a high-level overview of common failure categories, while detailed failure modes and remediation strategies are documented in the child pages.

Sources: [src/nnsight/intervention/interleaver.py:71-120](), [docs/errors/out-of-order-error.md:23-35]()

---

## 13.1 Ordering, Deadlocks, and Missed Providers

NNsight's `Interleaver` (`[src/nnsight/intervention/interleaver.py:1-50]()`) and `Mediator` (`[src/nnsight/intervention/interleaver.py:51-100]()`) coordinate execution between the model forward pass (running on the main execution path) and user intervention code running inside greenlet workers. Because workers park and wait for specific modules to fire, access order matters critically. Requesting values out of forward-pass order or missing provider modules leads to `OutOfOrderError` (`[src/nnsight/intervention/interleaver.py:718-720]()`) or missed provider warnings. Deadlocks can also occur in complex cross-invoke scenarios. The symptom index (`docs/errors/symptom-index.md`) can help diagnose issues where no explicit error is raised.

For details, see [Ordering, Deadlocks, and Missed Providers](#13.1).

### Diagram: Ordering Flow to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["OutOfOrderAccess"]
        N2["MissedProviderModule"]
        N3["CrossInvokeDeadlock"]
        N4["SilentFailure_WrongResult"]
    end

    subgraph "CodeEntitySpace"
        Interleaver["Interleaver (src/nnsight/intervention/interleaver.py)"]
        Mediator["Mediator (src/nnsight/intervention/interleaver.py)"]
        OutOfOrderError["OutOfOrderError (src/nnsight/intervention/interleaver.py)"]
        SymptomIndex["Symptom Index (docs/errors/symptom-index.md)"]
    end

    N1 --> OutOfOrderError
    N2 --> Interleaver
    N3 --> Interleaver
    N4 --> SymptomIndex
    Interleaver --> Mediator
```
Sources: [src/nnsight/intervention/interleaver.py:718-911](), [docs/errors/out-of-order-error.md:23-55](), [docs/errors/symptom-index.md:9-14]()

---

## 13.2 Iteration and Generation Pitfalls

When working with multi-token generation via `model.generate()`, users often interact with generation loops using `tracer.iter` (`[src/nnsight/intervention/iterator.py:1-40]()`) or open-ended iteration primitives provided by `Iterator` (`[src/nnsight/intervention/iterator.py:1-40]()`). Mismanaging loop bounds, expecting `.next()` semantics, or running unbounded loops without handling trailing code can cause silent loop truncation or hanging behavior. For example, a loop that asks for steps the run does not make might be cut short, or a per-step list might be shorter than expected (`[docs/errors/symptom-index.md:27-28]()`, `[docs/errors/symptom-index.md:29-29]()`, `[docs/reference/migrating-to-0.8.md:40-41]()`).

For details, see [Iteration and Generation Pitfalls](#13.2).

### Diagram: Iteration Logic to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        I1["UnboundedIteration"]
        I2["GenerationStepMismatch"]
        I3["LoopCutShort"]
    end

    subgraph "CodeEntitySpace"
        Iterator["Iterator (src/nnsight/intervention/iterator.py)"]
        TracerIter["tracer.iter (src/nnsight/intervention/iterator.py)"]
        TracerAll["tracer.all() (src/nnsight/intervention/iterator.py)"]
        SymptomIndex["Symptom Index (docs/errors/symptom-index.md)"]
    end

    I1 --> Iterator
    I2 --> TracerIter
    I3 --> SymptomIndex
    TracerIter --> TracerAll
```
Sources: [src/nnsight/intervention/iterator.py:1-50](), [docs/errors/symptom-index.md:27-28](), [docs/errors/symptom-index.md:29-29](), [docs/reference/migrating-to-0.8.md:40-41]()

---

## 13.3 Values, Types, and .save()

Values captured inside a trace are proxy objects or live tensors that require explicit saving via `.save()` to persist across the trace boundary. The global state managed by `Globals.saves` (`[src/nnsight/intervention/tracing/globals.py:22-30]()`) tracks these objects. Misunderstanding value lifetimes, garbage collection of unsaved references, or interacting with `FakeTensor` objects during model scanning (`model.scan()`) leads to common type and visibility surprises. For instance, `.save()` now raises an error outside a trace instead of silently doing nothing (`[docs/reference/migrating-to-0.8.md:39-39]()`). Also, a saved value is the value itself, so `.value` on it will raise an `AttributeError` (`[docs/reference/migrating-to-0.8.md:19-19]()`).

For details, see [Values, Types, and .save()](#13.3).

Sources: [src/nnsight/intervention/tracing/globals.py:22-30](), [docs/errors/symptom-index.md:33-33](), [docs/reference/migrating-to-0.8.md:19-19](), [docs/reference/migrating-to-0.8.md:39-39]()

---

## 13.4 Setup, Backend, and Integration Errors

Configuration mistakes—such as invoking run methods without a `with` block (`[docs/errors/symptom-index.md:21-21]()`, `[docs/errors/with-block-not-found.md:61-68]()`), calling `save()` outside a trace (`[docs/reference/migrating-to-0.8.md:39-39]()`), attempting batching on unsupported architectures (`[docs/errors/batching-not-implemented.md:13-23]()`), or encountering source parsing issues managed by `Tracer` (`[src/nnsight/tracing/tracer.py:1-50]()`)—frequently disrupt execution initialization. Third-party integrations (such as vLLM or diffusion models) also introduce specialized integration gotchas. Errors like `WithBlockNotFoundError` (`[docs/errors/with-block-not-found.md:15-45]()`) indicate issues with NNsight's ability to capture the intervention code. Additionally, attempting to open a `tracer.invoke()` inside another invoke's body or a `tracer.iter` loop will result in a `ValueError: Cannot invoke while the model is already running` (`[docs/errors/invoke-during-execution.md:13-25]()`). Accessing Envoy values outside a trace will raise `ValueError: Cannot access <location> outside of interleaving` (`[docs/errors/cannot-access-outside-interleaving.md:13-14]()`).

For details, see [Setup, Backend, and Integration Errors](#13.4).

### Diagram: Setup and Backend Execution Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        S1["WithBlockNotFound"]
        S2["InvokeDuringExecution"]
        S3["SaveOutsideTrace"]
        S4["BatchingNotImplemented"]
        S5["AccessOutsideInterleaving"]
    end

    subgraph "CodeEntitySpace"
        Tracer["Tracer (src/nnsight/tracing/tracer.py)"]
        ExecutionBackend["ExecutionBackend (src/nnsight/tracing/tracer.py)"]
        WithBlockNotFoundError["WithBlockNotFoundError (src/nnsight/tracing/tracer.py)"]
        InvokeDuringExecutionError["ValueError: Cannot invoke while the model is already running (src/nnsight/intervention/tracer.py)"]
        CannotAccessOutsideInterleavingError["ValueError: Cannot access <location> outside of interleaving (src/nnsight/intervention/interleaver.py)"]
        BatchingNotImplementedError["NotImplementedError: <ModelClass> does not support batching multiple invokes (src/nnsight/intervention/envoy.py)"]
    end

    S1 --> WithBlockNotFoundError
    S2 --> InvokeDuringExecutionError
    S3 --> Tracer
    S4 --> BatchingNotImplementedError
    S5 --> CannotAccessOutsideInterleavingError
    WithBlockNotFoundError --> Tracer
```
Sources: [src/nnsight/tracing/tracer.py:1-50](), [docs/errors/symptom-index.md:21-21](), [docs/errors/with-block-not-found.md:15-45](), [docs/errors/with-block-not-found.md:61-68](), [docs/reference/migrating-to-0.8.md:39-39](), [docs/errors/batching-not-implemented.md:13-23](), [docs/errors/invoke-during-execution.md:13-25](), [docs/errors/cannot-access-outside-interleaving.md:13-14]()

---

