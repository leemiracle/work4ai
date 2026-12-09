<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 4 User Guide · fetched 2026-11-28 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/usage/access-and-modify.md](docs/usage/access-and-modify.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/iteration.md](docs/usage/iteration.md)
- [docs/usage/save.md](docs/usage/save.md)
- [docs/usage/scan.md](docs/usage/scan.md)
- [docs/usage/trace.md](docs/usage/trace.md)

</details>



## Purpose and Scope

This page provides practical guidance for common NNsight operations and serves as the entry point for hands-on usage. It covers the essential patterns needed to work with neural network models effectively, including choosing the right context manager, reading and modifying activations, managing batching, and handling generation.

For detailed instructions and advanced use cases, see the child pages:
- **[Accessing Activations](#4.1)** — Reading module outputs/inputs and intermediate values via `.output`, `.input`, `.inputs`; `save()` and value lifetimes.
- **[Modifying Activations](#4.2)** — Swap/assignment semantics, in-place edits, tuple outputs, rename-modules, and the modification pitfalls.
- **[Working with Gradients](#4.3)** — `backward()` context, `wrap_grad`, and accessing/monitoring gradients during backpropagation.
- **[Batching with Invokers](#4.4)** — `tracer.invoke()` batching, Batcher narrow/widen, batch groups, and `barrier()` for cross-invoke synchronization.
- **[Multi-Token Generation](#4.5)** — `model.generate()`, `tracer.iter[]`, iterator occurrence tagging, and per-step interventions.
- **[Sessions and Control Flow](#4.6)** — `session()` for cross-trace state, conditionals and loops inside traces, `stop()` and early exit.
- **[Caching Activations](#4.7)** — `tracer.cache()`: CacheDict, cache hooks, attribute-style access, avoiding redundant traces.
- **[Skip, Edit, and Persistent Modifications](#4.8)** — `module.skip()` to bypass forward computation and `model.edit()` for persistent modifications; EditingTracer/EditingBackend and export/import of edits.
- **[Pipelines: pipe() and scan()](#4.9)** — Running full HuggingFace pipelines end-to-end with `model.pipe()`, and lightweight shape/metadata validation with `model.scan()` under `FakeTensorMode`.

Sources: [docs/usage/access-and-modify.md:1-5](), [docs/usage/trace.md:1-5](), [docs/usage/save.md:1-5](), [docs/usage/iteration.md:1-5]()

---

## User-Facing Components

NNsight exposes a layered interface consisting of model wrappers, execution context managers, proxy trees (`Envoy`), and trace controls.

### Component Overview Diagram

```mermaid
graph TB
    subgraph "Model Wrappers"
        NNsight["NNsight<br/>(src/nnsight/modeling/base.py)"]
        TransformersModel["TransformersModel<br/>(src/nnsight/modeling/transformers.py)"]
    end
    
    subgraph "Context Managers"
        trace["model.trace()<br/>(src/nnsight/intervention/tracer.py)"]
        generate["model.generate()<br/>(src/nnsight/modeling/base.py)"]
        scan["model.scan()<br/>(src/nnsight/modeling/base.py)"]
        edit["model.edit()<br/>(src/nnsight/intervention/envoy.py)"]
    end
    
    subgraph "Envoy Proxy Tree"
        envoy["Envoy<br/>(src/nnsight/intervention/envoy.py)"]
        output["module.output<br/>(eproperty)"]
        input["module.input<br/>(eproperty)"]
    end
    
    NNsight --> trace
    TransformersModel --> generate
    trace --> envoy
    envoy --> output
    envoy --> input
```
Sources: [src/nnsight/modeling/base.py](), [src/nnsight/modeling/transformers.py](), [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/envoy.py]()

### Key Classes and Their Roles

| Class | Role | Code Entity |
|-------|------|-------------|
| **NNsight Base** | Root model wrapper orchestrating execution and tracing. | `nnsight.modeling.base.NNsight` |
| **Envoy** | Proxy mirroring `nn.Module` submodule hierarchies. | `nnsight.intervention.envoy.Envoy` |
| **Tracer** | Captures intervention statements inside with-blocks. | `nnsight.intervention.tracer.Tracer` |
| **Mediator** | Thread-local synchronization manager for hook execution. | `nnsight.intervention.interleaver.Mediator` |
| **eproperty** | Descriptor backing `.output`, `.input`, and `.inputs`. | `nnsight.intervention.interleaver.eproperty` |

Sources: [src/nnsight/modeling/base.py](), [src/nnsight/intervention/envoy.py](), [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/interleaver.py]()

---

## Basic Usage Pattern

Tracing follows a Capture-Compile-Execute lifecycle. User code inside a context manager is inspected, converted into an operation graph, and interleaved with model execution via greenlets.

```mermaid
sequenceDiagram
    participant User
    participant Model as TransformersModel
    participant Tracer as Tracer
    participant Mediator as Mediator
    participant Exec as PyTorch Forward
    
    User->>Model: model.trace("input")
    Model->>Tracer: Enter context
    Note over Tracer: Capture code statements
    User->>Tracer: model.layer.output.save()
    Model->>Tracer: Exit context
    Tracer->>Exec: Run forward pass
    Exec->>Mediator: Hook triggered
    Mediator->>User: Return activation Tensor
```
Sources: [src/nnsight/intervention/tracer.py](), [src/nnsight/intervention/interleaver.py]()

### Code Pattern Example

```python
from nnsight.modeling.transformers import TransformersModel
import torch

model = TransformersModel("openai-community/gpt2", dispatch=True)

with model.trace("Hello world"):
    # In-place modification
    model.transformer.h[0].output[:] = 0
    
    # Read and save intermediate activation
    hidden = model.transformer.h[-1].output.save()

assert tuple(hidden.shape) == (1, 2, 768)
```
Sources: [docs/usage/access-and-modify.md:26-38]()

---

## Overview of Operation Guides (Child Pages)

### 4.1 Accessing Activations
NNsight provides `.output`, `.input`, and `.inputs` properties on wrapped modules (`Envoy`) to read runtime values during a traced run. These properties return the actual runtime objects, allowing direct inspection and manipulation. Values intended for use outside the trace context must be marked with `.save()`. For details, see [Accessing Activations](#4.1).
Sources: [docs/usage/access-and-modify.md:11-17](), [docs/usage/save.md:10-11]()

### 4.2 Modifying Activations
Activations can be modified either in-place (e.g., `module.output[:] = 0`) or by replacement (e.g., `module.output = my_new_tensor`). In-place modifications mutate the existing tensor, preserving the autograd graph, while replacements can sever it if the new tensor is unrelated. Special considerations apply to tuple outputs and modifying inputs via `.input` or `.inputs`. For details, see [Modifying Activations](#4.2).
Sources: [docs/usage/access-and-modify.md:49-50](), [docs/usage/access-and-modify.md:56-66](), [docs/usage/access-and-modify.md:70-81]()

### 4.3 Working with Gradients
NNsight allows access to gradients during backpropagation. This typically involves using a `backward()` context on a loss tensor and then accessing the `.grad` attribute of an activation. For details, see [Working with Gradients](#4.3).
Sources: [docs/usage/save.md:74-79]()

### 4.4 Batching with Invokers
When `model.trace()` is called without an input, it requires explicit `tracer.invoke(...)` blocks to define inputs. This allows for multiple inputs to be processed in a single batched forward pass. The `tracer.invoke()` method adds another input to the batch, enabling complex batching strategies and cross-invoke synchronization with `tracer.barrier(n)`. For details, see [Batching with Invokers](#4.4).
Sources: [docs/usage/trace.md:35-36](), [docs/usage/trace.md:78-79]()

### 4.5 Multi-Token Generation
For autoregressive tasks, `model.generate(...)` runs the model forward once per generated token. Interventions can be targeted at specific generation steps using `for step in tracer.iter[...]` or `tracer.all()`. This allows for per-step modifications or data collection. For details, see [Multi-Token Generation](#4.5).
Sources: [docs/usage/iteration.md:10-14](), [docs/usage/iteration.md:27-30]()

### 4.6 Sessions and Control Flow
NNsight supports standard Python control flow (e.g., `if`, `for` loops) directly within trace contexts. This enables dynamic interventions based on runtime values. The `tracer.stop()` method can be used to exit the current forward pass early. For details, see [Sessions and Control Flow](#4.6).
Sources: [docs/usage/trace.md:100](), [docs/usage/trace.md:82]()

### 4.7 Caching Activations
The `tracer.cache(...)` method provides a way to bulk cache activations. This can be useful for collecting many intermediate values efficiently and avoiding redundant traces. For details, see [Caching Activations](#4.7).
Sources: [docs/usage/trace.md:80]()

### 4.8 Skip, Edit, and Persistent Modifications
Modules can be bypassed entirely using `module.skip()`, preventing their forward computation. For persistent modifications that apply across multiple traces, `model.edit()` can be used. This allows for more permanent alterations to the model's behavior. For details, see [Skip, Edit, and Persistent Modifications](#4.8).
Sources: [docs/usage/access-and-modify.md:120]()

### 4.9 Pipelines: pipe() and scan()
NNsight integrates with HuggingFace pipelines via `model.pipe()` for end-to-end task execution. For lightweight shape and metadata validation without actual computation, `model.scan()` can be used, which operates under `FakeTensorMode`. For details, see [Pipelines: pipe() and scan()](#4.9).
Sources: [docs/usage/trace.md:11]()

---

