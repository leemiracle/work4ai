<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 1 Ray Overview · fetched 2026-11-13 -->

# Ray Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [ci/lint/pydoclint-baseline.txt](ci/lint/pydoclint-baseline.txt)
- [doc/source/_static/img/run-on-anyscale.svg](doc/source/_static/img/run-on-anyscale.svg)
- [doc/source/_templates/index.html](doc/source/_templates/index.html)
- [doc/source/_templates/navbar-anyscale.html](doc/source/_templates/navbar-anyscale.html)
- [doc/source/cluster/vms/user-guides/community/yarn.md](doc/source/cluster/vms/user-guides/community/yarn.md)
- [doc/source/data/examples/batch_inference_object_detection.ipynb](doc/source/data/examples/batch_inference_object_detection.ipynb)
- [doc/source/data/examples/huggingface_vit_batch_prediction.ipynb](doc/source/data/examples/huggingface_vit_batch_prediction.ipynb)
- [doc/source/data/examples/pytorch_resnet_batch_prediction.ipynb](doc/source/data/examples/pytorch_resnet_batch_prediction.ipynb)
- [doc/source/ray-overview/getting-started.md](doc/source/ray-overview/getting-started.md)
- [doc/source/rllib/images/offline/docs_rllib_offline_bc_episode_return_mean.svg](doc/source/rllib/images/offline/docs_rllib_offline_bc_episode_return_mean.svg)
- [doc/source/rllib/images/offline/docs_rllib_offline_prelearner.svg](doc/source/rllib/images/offline/docs_rllib_offline_prelearner.svg)
- [doc/source/rllib/images/offline/key_layers.svg](doc/source/rllib/images/offline/key_layers.svg)
- [doc/source/serve/doc_code/stable_diffusion.py](doc/source/serve/doc_code/stable_diffusion.py)
- [doc/source/serve/tutorials/stable-diffusion.md](doc/source/serve/tutorials/stable-diffusion.md)
- [java/test/src/main/java/io/ray/test/NodeLabelSchedulingTest.java](java/test/src/main/java/io/ray/test/NodeLabelSchedulingTest.java)
- [python/ray/_common/constants.py](python/ray/_common/constants.py)
- [python/ray/_common/ray_option_utils.py](python/ray/_common/ray_option_utils.py)
- [python/ray/_common/tests/test_ray_option_utils.py](python/ray/_common/tests/test_ray_option_utils.py)
- [python/ray/_private/label_utils.py](python/ray/_private/label_utils.py)
- [python/ray/_private/node.py](python/ray/_private/node.py)
- [python/ray/_private/parameter.py](python/ray/_private/parameter.py)
- [python/ray/_private/ray_constants.py](python/ray/_private/ray_constants.py)
- [python/ray/_private/resource_and_label_spec.py](python/ray/_private/resource_and_label_spec.py)
- [python/ray/_private/services.py](python/ray/_private/services.py)
- [python/ray/_private/utils.py](python/ray/_private/utils.py)
- [python/ray/_private/worker.py](python/ray/_private/worker.py)
- [python/ray/actor.py](python/ray/actor.py)
- [python/ray/remote_function.py](python/ray/remote_function.py)
- [python/ray/runtime_context.py](python/ray/runtime_context.py)
- [python/ray/scripts/scripts.py](python/ray/scripts/scripts.py)
- [python/ray/serve/tests/test_persistence.py](python/ray/serve/tests/test_persistence.py)
- [python/ray/serve/tests/test_serve_ha.py](python/ray/serve/tests/test_serve_ha.py)
- [python/ray/tests/test_actor.py](python/ray/tests/test_actor.py)
- [python/ray/tests/test_basic.py](python/ray/tests/test_basic.py)
- [python/ray/tests/test_cli.py](python/ray/tests/test_cli.py)
- [python/ray/tests/test_client_terminate.py](python/ray/tests/test_client_terminate.py)
- [python/ray/tests/test_label_utils.py](python/ray/tests/test_label_utils.py)
- [python/ray/tests/test_node_label_scheduling_strategy.py](python/ray/tests/test_node_label_scheduling_strategy.py)
- [python/ray/tests/test_node_labels.py](python/ray/tests/test_node_labels.py)
- [python/ray/tests/test_runtime_context.py](python/ray/tests/test_runtime_context.py)
- [python/ray/tests/test_utils.py](python/ray/tests/test_utils.py)
- [python/ray/tests/unit/test_decorator_validation.py](python/ray/tests/unit/test_decorator_validation.py)
- [python/ray/tests/unit/test_resource_and_label_spec.py](python/ray/tests/unit/test_resource_and_label_spec.py)
- [src/ray/common/ray_config_def.h](src/ray/common/ray_config_def.h)

</details>



Ray is a unified distributed computing platform designed to scale Python applications and AI workloads from a single machine to a large cluster [doc/source/ray-overview/getting-started.md:11-18](). It provides a general-purpose core distributed runtime along with an ecosystem of specialized domain-specific libraries for AI and machine learning.

**Core Value Proposition:**
- **Unified API**: Use consistent primitives (`@ray.remote`, `ray.put`, `ray.get`) across tasks, actors, and distributed objects [python/ray/_private/worker.py:151-185](), [python/ray/actor.py:91-110]().
- **Composable Libraries**: Ray Data, Serve, Train, Tune, RLlib, and LLM libraries share the same underlying execution runtime.
- **Production-Ready Infrastructure**: Built-in cluster management, autoscaling, fault tolerance, and observability [doc/source/ray-overview/getting-started.md:18]().

For detailed architecture and core concepts, see [Architecture and Core Concepts](#1.1). For contribution workflows, see [Contributing and Documentation Workflow](#1.2).

Sources: [doc/source/ray-overview/getting-started.md:11-18](), [python/ray/_private/worker.py:151-185](), [python/ray/actor.py:91-110]()

---

## High-Level Architecture

Ray abstracts a physical cluster of nodes into a uniform pool of compute and memory resources. The architecture divides cleanly into a core execution layer and an upper library ecosystem.

### System Topology

The following diagram maps high-level system subsystems to their primary implementation entities in the codebase.

```mermaid
graph TB
    subgraph "User Application Layer"
        UserCode["User Application Code"]
    end
    
    subgraph "Ray Libraries"
        RayData["Ray Data python/ray/data/"]
        RayServe["Ray Serve python/ray/serve/"]
        RayTrain["Ray Train python/ray/train/"]
        RLlib["RLlib python/ray/rllib/"]
        RayTune["Ray Tune python/ray/tune/"]
    end
    
    subgraph "Ray Core Runtime"
        CoreWorker["CoreWorker python/_raylet"]
        Raylet["Raylet python/ray/_private/node.py"]
        GCS["GCS python/ray/_private/services.py"]
        ObjectStore["Plasma Object Store python/ray/_private/parameter.py"]
    end
    
    subgraph "Infrastructure"
        RayParams["RayParams python/ray/_private/parameter.py"]
        Dashboard["Dashboard python/ray/dashboard/"]
    end
    
    UserCode --> RayData
    UserCode --> RayServe
    UserCode --> RayTrain
    UserCode --> RLlib
    UserCode --> RayTune
    
    RayData --> CoreWorker
    RayServe --> CoreWorker
    RayTrain --> CoreWorker
    RLlib --> CoreWorker
    RayTune --> CoreWorker
    
    CoreWorker --> Raylet
    CoreWorker --> ObjectStore
    Raylet --> GCS
    Raylet --> ObjectStore
    RayParams --> Raylet
```

Sources: [python/ray/_private/parameter.py:14-124](), [python/ray/_private/services.py:59-66]()

---

## Major Subsystems

Ray is structured around a foundational core infrastructure and several specialized domain libraries:

| Subsystem | Primary Role | Code Base Entry Point / Module |
|-----------|--------------|--------------------------------|
| **Ray Core** | Tasks, actors, objects, scheduling, and process management | `python/ray/_private/worker.py` [python/ray/_private/worker.py:1-60]() |
| **Ray Data** | Scalable batch data processing and LLM data ingestion | `python/ray/data/` |
| **Ray Serve** | Scalable and programmable model serving | `python/ray/serve/` |
| **Ray Train** | Distributed deep learning training across frameworks | `python/ray/train/` |
| **Ray Tune** | Scalable hyperparameter tuning | `python/ray/tune/` |
| **RLlib** | Scalable reinforcement learning | `python/ray/rllib/` |

Sources: [python/ray/_private/worker.py:1-60]()

---

## Code Entity Mapping

The following diagram bridges natural language runtime concepts ("Remote Functions", "Actors", "Workers") to their concrete code entities and binding classes in Python and C++.

```mermaid
graph LR
    subgraph "Python API Space"
        PyRemoteFunc["RemoteFunction python/ray/remote_function.py"]
        PyActorClass["ActorClass python/ray/actor.py"]
        PyWorker["Worker python/ray/_private/worker.py"]
    end

    subgraph "Cython Binding Space"
        CyCoreWorker["CCoreWorker python/ray/_raylet.pyx"]
        CyObjectRef["ObjectRef python/ray/_raylet.py"]
    end

    subgraph "C++ Engine Space"
        CppCoreWorker["ray::core::CoreWorker src/ray/core_worker/core_worker.h"]
        TaskManager["ray::core::TaskManager src/ray/core_worker/task_manager.cc"]
        GcsClient["ray::gcs::GcsClient src/ray/gcs/gcs_client.h"]
    end

    PyRemoteFunc -->|Submits tasks via| PyWorker
    PyActorClass -->|Spawns via| PyWorker
    PyWorker -->|Invokes| CyCoreWorker
    CyCoreWorker -->|Delegates to| CppCoreWorker
    CppCoreWorker -->|Coordinates with| TaskManager
    CppCoreWorker -->|Publishes metadata to| GcsClient
    CyObjectRef -->|Tracks reference| CyCoreWorker
```

Sources: [python/ray/_private/worker.py:55-60](), [python/ray/actor.py:26-30](), [python/ray/remote_function.py:40-45]()

---

## Getting Started and Node Lifecycle

Nodes and local clusters are initialized via the Python API (`ray.init()`) or the command-line interface (`ray start`) [python/ray/_private/node.py:80-110](), [python/ray/scripts/scripts.py:1-25](). 

To start a head node from the CLI:
```bash
ray start --head
```
This command invokes the CLI entrypoint in `python/ray/scripts/scripts.py` [python/ray/scripts/scripts.py:180-195](), instantiating the `Node` manager in `python/ray/_private/node.py` [python/ray/_private/node.py:68-115]() which sets up process configurations via `RayParams` [python/ray/_private/parameter.py:14-45]().

For deeper architectural details, see [Architecture and Core Concepts](#1.1). For developer workflow and documentation guidelines, see [Contributing and Documentation Workflow](#1.2).

Sources: [python/ray/_private/node.py:68-115](), [python/ray/_private/parameter.py:14-45](), [python/ray/scripts/scripts.py:180-195]()

---

