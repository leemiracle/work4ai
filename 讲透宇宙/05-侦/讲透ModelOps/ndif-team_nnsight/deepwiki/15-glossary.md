<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 15 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/errors/index.md](docs/errors/index.md)
- [docs/index.md](docs/index.md)
- [docs/models/diffusion-model.md](docs/models/diffusion-model.md)
- [docs/models/index.md](docs/models/index.md)
- [docs/models/language-model.md](docs/models/language-model.md)
- [docs/models/nnsight-base.md](docs/models/nnsight-base.md)
- [docs/models/vision-language-model.md](docs/models/vision-language-model.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [docs/reference/index.md](docs/reference/index.md)
- [src/nnsight/intervention/envoy.py](src/nnsight/intervention/envoy.py)
- [src/nnsight/intervention/interleaver.py](src/nnsight/intervention/interleaver.py)
- [src/nnsight/modeling/base.py](src/nnsight/modeling/base.py)
- [src/nnsight/modeling/language.py](src/nnsight/modeling/language.py)
- [src/nnsight/modeling/mixins/loadable.py](src/nnsight/modeling/mixins/loadable.py)
- [src/nnsight/modeling/mixins/meta.py](src/nnsight/modeling/mixins/meta.py)

</details>



This page provides full technical definitions, architecture roles, and code pointers for codebase-specific terms, abbreviations, and domain concepts used throughout the `nnsight` library. It serves as an exhaustive reference for understanding the internal mechanics of the tracing, interleaving, batching, and remote execution systems.

---

## 1. Core System Entities & Proxies

### Envoy
A proxy class (`Envoy`) defined in `src/nnsight/intervention/envoy.py` that wraps a `torch.nn.Module` to mirror its submodule tree and expose its internal state (`input`, `output`, gradients) during a model run [src/nnsight/intervention/envoy.py:1-132](). Envoys intercept module boundaries and communicate with the shared `Interleaver` to coordinate deferred intervention code.

### Loadable
A mixin/base class (`Loadable`) defined in `src/nnsight/modeling/mixins/loadable.py` that handles model loading states, weights instantiation, and device placement (`dispatch=True` vs lazy meta builds) [src/nnsight/modeling/mixins/loadable.py:30-50](). It provides `_wrap` for already-instantiated modules and `_load` for building modules from arguments like repo IDs [src/nnsight/modeling/mixins/loadable.py:51-66]().

### Remotable
A serialization and execution trait (`Remotable`) defined in `src/nnsight/modeling/mixins/remotable.py` allowing model wrappers and associated states to be dispatched over network boundaries to remote backends.

### SourceEnvoy / OperationEnvoy
Specialized envoy wrappers created during source tracing (`.source`) that represent individual Python operations and statements inside a module's `forward` pass, rather than just module boundaries.

### eproperty
A descriptor class (`eproperty`) defined in `src/nnsight/intervention/eproperty.py` that defines hookable attributes on `Envoy` and model instances (e.g., `.output`, `.input`, `.inputs`, `tracer.result`) [src/nnsight/intervention/envoy.py:68](). Reading an `eproperty` issues a blocking request to the interleaver; assignment issues a `SWAP` event [src/nnsight/intervention/interleaver.py:69]().

Sources: [src/nnsight/intervention/envoy.py:1-132](), [src/nnsight/intervention/interleaver.py:69](), [src/nnsight/modeling/mixins/loadable.py:30-66]()

---

## 2. Execution, Interleaving, and Flow Control

### Interleaver
The model-side driver component (`Interleaver`) defined in `src/nnsight/intervention/interleaver.py` that instruments PyTorch modules with forward pre/post hooks, tracks active worker greenlets (`Mediator`), and handles runtime activation offerings via `handle()` [src/nnsight/intervention/interleaver.py:25-31](). It manages the mapping of module IDs to `Envoy` instances and installs controllers on modules [src/nnsight/intervention/envoy.py:155-161]().

### Mediator
A per-block execution controller (`Mediator`) defined in `src/nnsight/intervention/interleaver.py` that runs user intervention code inside a dedicated cooperative greenlet ("worker"), parking whenever it waits for an activation or barrier [src/nnsight/intervention/interleaver.py:118-134](). It holds at most one pending event at a time [src/nnsight/intervention/interleaver.py:33]().

### greenlet
A cooperative, single-threaded coroutine library (`greenlet`) used by NNsight to interleave intervention code with the model forward pass without OS thread overhead or locks [src/nnsight/intervention/interleaver.py:10-11](). Each `Mediator` runs in its own greenlet [src/nnsight/intervention/interleaver.py:122]().

### Event types (VALUE / SWAP / SKIP / BARRIER)
An enumeration (`Event`) defined in `src/nnsight/intervention/interleaver.py` defining what a parked worker is requesting from the model execution context:
* `VALUE`: Read an activation at a given location [src/nnsight/intervention/interleaver.py:68]().
* `SWAP`: Replace an activation value at a given location [src/nnsight/intervention/interleaver.py:69]().
* `SKIP`: Bypass a gated module execution entirely using a replacement value [src/nnsight/intervention/interleaver.py:70]().
* `BARRIER`: Synchronize execution across multiple concurrent invoke blocks without depending on a model location [src/nnsight/intervention/interleaver.py:71]().

### Pending
A named tuple (`Pending`) defined in `src/nnsight/intervention/interleaver.py` recording the exact state a worker is parked on, combining an `Event`, an optional provider location string, an occurrence iteration counter, and any associated payload value [src/nnsight/intervention/interleaver.py:73-96]().

### controller forward
The dynamic hook or wrapper installed on every instrumented module by the `Interleaver` [src/nnsight/intervention/envoy.py:160](). This controller intercepts live inputs and outputs, matching them against active worker requests by calling `Interleaver.handle(location, value)` [src/nnsight/intervention/interleaver.py:25-26]().

### deferred execution
The execution model where user code inside a `with model.trace():` block is captured as source/AST and compiled into a deferred function executed *after* the context block exits. This allows interventions to be specified declaratively and then executed in lockstep with the model.

### ExitTracingException
A control-flow exception raised internally when a trace context manager exits, preventing normal execution of the with-block in the main thread while passing the captured AST to the backend.

### BLOCKS
A memoization and caching mechanism used during source parsing and AST transformation of intervention code blocks. The result is memoized by code location.

### OutOfOrderError
An exception (`OutOfOrderError`) defined in `src/nnsight/intervention/interleaver.py` raised when intervention code requests an activation location that the model has already passed or never reached, violating the strict execution order [src/nnsight/intervention/interleaver.py:108-116](). This is thrown into the worker by `Interleaver.check_dangling_mediators` [src/nnsight/intervention/interleaver.py:114]().

Sources: [src/nnsight/intervention/envoy.py:155-161](), [src/nnsight/intervention/interleaver.py:10-134]()

**System Entity & Code Architecture Bridge Diagram**
This diagram bridges natural language system concepts to their concrete code entities in the `nnsight` codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Envoy["Module Proxy (Envoy)"]
        NL_Interleaver["Model Interleaver"]
        NL_Mediator["Worker Greenlet (Mediator)"]
        NL_Event["Runtime Event"]
        NL_OutOfOrder["Execution Order Violation"]
    end

    subgraph "CodeEntitySpace"
        CE_Envoy["Envoy src/nnsight/intervention/envoy.py"]
        CE_Interleaver["Interleaver src/nnsight/intervention/interleaver.py"]
        CE_Mediator["Mediator src/nnsight/intervention/interleaver.py"]
        CE_Event["Event src/nnsight/intervention/interleaver.py"]
        CE_OutOfOrderError["OutOfOrderError src/nnsight/intervention/interleaver.py"]
    end

    NL_Envoy --> CE_Envoy
    NL_Interleaver --> CE_Interleaver
    NL_Mediator --> CE_Mediator
    NL_Event --> CE_Event
    NL_OutOfOrder --> CE_OutOfOrderError
```
Sources: [src/nnsight/intervention/envoy.py:1-132](), [src/nnsight/intervention/interleaver.py:10-134]()

---

## 3. Batching, Tensor Slicing, and Parallelism

### Batcher
A management utility (`Batcher`) defined in `src/nnsight/intervention/batching.py` that combines inputs from multiple `invoke()` contexts into a single batched model forward pass and slices outputs back out per invoke.

### narrow / widen
Core batching helper functions defined in `src/nnsight/intervention/batching.py`: `narrow()` extracts a specific invoke's slice from a batched tensor using a batch group range; `widen()` (or `gather_skip()`) splices modified activations back into the correct rows of the batched tensor.

### Fragments
A tensor-parallelism submodule defined in `src/nnsight/intervention/fragments.py` handling distributed sharding, gathering, and splitting so that user interventions perceive unified, unsharded global tensors across tensor-parallel ranks.

### taps
Diagnostic or caching attachment points on models or runtimes that record intermediate activation states without altering forward control flow. Used in vLLM integration to collect NNsight data.

### slab / token span
Token-level memory layouts used in vLLM execution engines and batchers to track non-contiguous generation sequences and chunked prefill buffers.

### chunked task
An execution unit where long prompts or generation sequences are broken into smaller chunks to fit GPU memory constraints during prefill.

### CFG (Classifier-Free Guidance)
A conditioning technique used in diffusion models where conditional and unconditional forward passes are batched together, managed via diffusion batch layouts. For `DiffusionModel`, each invoke's denoiser view accounts for CFG doubling [docs/models/diffusion-model.md:144]().

Sources: [docs/models/diffusion-model.md:144]()

---

## 4. Tracing, Compilation, and Inspection Modes

### Source tracing
Interception of granular operations inside a module's `forward` method using AST transformation and custom accessors rather than module boundaries [src/nnsight/intervention/envoy.py:8-9]().

### dispatch
The action of loading real model weights onto a computation device. Models initialized with `dispatch=False` remain uninstantiated on the meta device until dispatched [src/nnsight/modeling/mixins/meta.py:147-149](). This is triggered on the first `interleave` that isn't a scan [src/nnsight/modeling/mixins/meta.py:148]().

### meta build
Constructing a model instance entirely from config files on the `meta` device to inspect architecture and shapes without consuming GPU RAM for weights [src/nnsight/modeling/mixins/meta.py:3-8](). The `MetaDevice` context manager forces tensors onto the meta device [src/nnsight/modeling/mixins/meta.py:58-61]().

### scan
A lightweight dry-run mode (`model.scan()`) that validates tensor shapes and intervention logic under `FakeTensorMode` without executing real computation or loading weights [src/nnsight/modeling/mixins/meta.py:19-20]().

### FakeTensorMode
A PyTorch dispatch mode used during scanning to track tensor shapes and devices symbolically without allocating memory. `scan` uses `ScanningTracer` which leverages `FakeTensorMode` [src/nnsight/modeling/mixins/meta.py:39]().

Sources: [src/nnsight/intervention/envoy.py:8-9](), [src/nnsight/modeling/mixins/meta.py:3-149]()

---

## 5. Remote Execution, Serialization, and Serving Runtimes

### NDIF
Neural Network Distributed Inference Framework; the remote infrastructure allowing users to execute `nnsight` traces on large-scale models hosted on remote cluster nodes.

### model key
An identifier string used by remote backends and server instances to route requests to the correct loaded model instance. For `LanguageModel` (deprecated), the task is part of the key [src/nnsight/modeling/language.py:55-58]().

### LocalSimulationBackend
A backend implementation that serializes and deserializes a trace locally in-process to validate payloads and mimic remote execution behavior (`remote="local"`).

### CustomCloudPickler
A specialized pickler subclassing `cloudpickle` that handles source code serialization, ensuring custom local functions, scripts, and registered packages are serialized as source code rather than object references.

### PYMOUNT / py_mount
A configuration option (`CONFIG.APP.PYMOUNT`) and C extension mechanism that mounts local code directories into execution environments so custom helper functions can be shipped dynamically to remote workers.

### nnsight-serve
An HTTP server application built on FastAPI and vLLM that exposes an endpoint for serving intervention-capable inference requests.

### collective RPC
Remote Procedure Call mechanisms used across tensor-parallel workers in vLLM to coordinate weight sharing, activation gathering, and gradient synchronization in distributed settings.

Sources: [src/nnsight/modeling/language.py:55-58]()

**Remote & Serving Architecture Bridge Diagram**
This diagram bridges remote execution concepts to their implementation files and classes.

```mermaid
graph TD
    subgraph "ConceptSpace"
        CS_Remote["Remote Client Backend"]
        CS_Pickler["Source Pickling"]
        CS_Mount["Code Mounting"]
        CS_Serve["HTTP Serving"]
        CS_ModelKey["Model Identifier"]
    end

    subgraph "ImplementationSpace"
        IS_Backend["RemoteBackend src/nnsight/intervention/backends/remote.py"]
        IS_Pickler["CustomCloudPickler src/nnsight/intervention/backends/remote.py"]
        IS_Mount["mount src/nnsight/__init__.py"]
        IS_Serve["serve src/nnsight/server/serve.py"]
        IS_ModelKey["_remoteable_class()._model_key()"]
    end

    CS_Remote --> IS_Backend
    CS_Pickler --> IS_Pickler
    CS_Mount --> IS_Mount
    CS_Serve --> IS_Serve
    CS_ModelKey --> IS_ModelKey
```
Sources: [src/nnsight/modeling/language.py:55-58]()