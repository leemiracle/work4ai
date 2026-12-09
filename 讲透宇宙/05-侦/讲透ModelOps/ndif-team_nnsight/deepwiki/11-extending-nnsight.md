<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 11 Extending NNsight · fetched 2026-11-28 -->

# Extending NNsight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/developing/batching-internals.md](docs/developing/batching-internals.md)
- [docs/developing/contributing.md](docs/developing/contributing.md)
- [docs/developing/extending-envoy.md](docs/developing/extending-envoy.md)
- [docs/developing/extending.md](docs/developing/extending.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/usage/index.md](docs/usage/index.md)

</details>



## Purpose and Scope

This page serves as a high-level guide for developers extending `NNsight` with custom model wrappers, hookable values, batch layouts, and execution backends. `NNsight` provides a layered extension architecture where core behaviors are implemented as clean protocols and default methods on base classes like `Envoy` [src/nnsight/intervention/envoy.py:1-50]() and `Backend` [src/nnsight/tracing/backend.py:1-28]().

As a PARENT page, this document provides an architectural overview of extension points. For deep technical details, implementations, and comprehensive walkthroughs, refer to the child pages:
- [Custom Envoys and eproperty](#11.1)
- [Adding New Backends and Runtimes](#11.2)

Sources: [docs/developing/index.md:60-62](), [src/nnsight/intervention/envoy.py:1-50]()

---

## Overview of Extension Architecture

Extending NNsight typically involves subclassing `NNsight` or `Envoy` [src/nnsight/modeling/base.py:1-10]() [src/nnsight/intervention/envoy.py:13-20](), overriding underscore-prefixed extension hooks, or implementing custom descriptors for activation capture. The `NNsight` class itself is a thin subclass of `Envoy`, which forms the node type for the model tree [docs/developing/extending.md:11-14]().

Diagram: Architectural mapping of extension points to code entities
```mermaid
graph TD
    UserRequest["User Request"] --> NNsightModelSubclass["NNsight Model Subclass (e.g., VLLM)"]
    NNsightModelSubclass --> EnvoyProxyTree["Envoy Proxy Tree (Envoy)"]
    EnvoyProxyTree --> BatcherSubclass["Batcher Subclass (e.g., DiffusionBatcher)"]
    EnvoyProxyTree --> epropertyDescriptors["eproperty Descriptors (e.g., VLLM.logits)"]
    NNsightModelSubclass --> BackendExecution["Backend Execution (Backend protocol)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Architectural mapping of extension points to core code entities.*

Sources: [docs/developing/extending.md:11-14](), [docs/developing/extending.md:155-169](), [docs/developing/extending-envoy.md:107-122]()

---

## 11.1 Custom Envoys and eproperty

For details, see [Custom Envoys and eproperty](#11.1).

Customizing how values are exposed, preprocessed, or transformed on a model or module is achieved using the `eproperty` descriptor protocol [src/nnsight/intervention/eproperty.py:1-45]() and custom `Envoy` subclasses [src/nnsight/intervention/envoy.py:15-30](). An `eproperty` is the read/write descriptor over a single location, handling both the read-side preprocess and optional write-side postprocess/transform [docs/developing/extending-envoy.md:10-16]().

Diagram: Bridging natural language concepts of value interception to code entities
```mermaid
graph TD
    CustomValueRead["Read Custom Value (e.g., model.heads)"] --> EpropertyGet["eproperty.__get__ (preprocess)"]
    ValuePreprocessing["Value Preprocessing (e.g., reshape)"] --> EpropertyPreprocess["@eproperty (stub function)"]
    ActivationTransform["Activation Transformation (e.g., write-back)"] --> EpropertyTransform["@name.transform"]
    EpropertyGet --> MediatorValue["Mediator.value(location)"]
    EpropertyPreprocess --> MediatorValue
    EpropertyTransform --> MediatorSwap["Mediator.swap(location, value)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Bridging natural language concepts of value interception to `eproperty` code entities.*

An `eproperty` manages the read and write pipelines for locations in the interleaver [docs/developing/extending-envoy.md:20-27](). By overriding preprocess, postprocess, or transform hooks, developers can reshape tensors (e.g., exposing individual attention heads) while ensuring write-backs map correctly back to the model's underlying layout [docs/developing/extending-envoy.md:66-106](). Furthermore, per-module-type `Envoy` subclasses can be specified via the `envoys=` keyword argument during model initialization [docs/developing/extending-envoy.md:1-106]().

Sources: [docs/developing/extending-envoy.md:1-106](), [src/nnsight/intervention/eproperty.py:1-60](), [src/nnsight/intervention/envoy.py:15-30]()

---

## 11.2 Adding New Backends and Runtimes

For details, see [Adding New Backends and Runtimes](#11.2).

Integrating new inference engines or remote execution targets requires implementing the `Backend` protocol [src/nnsight/tracing/backend.py:1-28]() and extending model wrappers using mixins like `Loadable` [src/nnsight/modeling/mixins/loadable.py:1-30]() or specialized batchers (`Batcher` [src/nnsight/intervention/batching.py:25-40]`). This involves defining how inputs are prepared, how batching occurs, and how values are serialized for remote execution [docs/developing/index.md:53-55]().

Diagram: Bridging runtime concepts to backend and batcher classes
```mermaid
graph TD
    ExecutionEngine["New Inference Engine (e.g., custom C++ runtime)"] --> BackendProtocol["Backend Protocol (src/nnsight/tracing/backend.py)"]
    BackendProtocol --> NNsightSubclass["NNsight Subclass (e.g., VLLM)"]
    NNsightSubclass --> LoadableMixin["Loadable Mixin (src/nnsight/modeling/mixins/loadable.py)"]
    NNsightSubclass --> RemotableMixin["Remotable Mixin (src/nnsight/modeling/mixins/remotable.py)"]
    BatchCombination["Custom Batching Logic"] --> BatcherSubclass["Batcher Subclass (src/nnsight/intervention/batching.py)"]
    BatcherSubclass --> NNsightSubclass
    SerializationHook["Custom Serialization"] --> CustomCloudPickler["CustomCloudPickler"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Bridging runtime concepts to backend and batcher classes.*

To support batched invokes under custom tensor layouts (such as diffusion model guidance or tensor-parallel sharding), developers override `_batch_size` and `_batch` on their `NNsight` subclass [docs/developing/extending.md:47-51]() and supply a custom `Batcher` implementation by setting `_batcher_class` [docs/developing/extending.md:155-169](). The `Backend` protocol defines the interface for execution, while serialization hooks ensure that intervention code and data can be transmitted to remote environments [docs/developing/index.md:68]().

Sources: [docs/developing/index.md:53-55](), [docs/developing/index.md:68](), [docs/developing/extending.md:47-51](), [docs/developing/extending.md:155-169](), [src/nnsight/intervention/batching.py:23-50](), [src/nnsight/modeling/mixins/loadable.py:1-30]()

---

