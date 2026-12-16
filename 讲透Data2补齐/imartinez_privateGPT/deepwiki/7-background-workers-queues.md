<!-- source: DeepWiki mcp.deepwiki.com · repo imartinez/privateGPT · page 7 Background Workers & Queues · fetched 2026-11-24 -->

# Background Workers & Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [private_gpt/arq/enqueue.py](private_gpt/arq/enqueue.py)
- [private_gpt/arq/liveness.py](private_gpt/arq/liveness.py)
- [private_gpt/arq/runner.py](private_gpt/arq/runner.py)
- [private_gpt/arq/settings.py](private_gpt/arq/settings.py)
- [private_gpt/celery/base.py](private_gpt/celery/base.py)
- [scripts/ingest_folder.py](scripts/ingest_folder.py)
- [scripts/set_version.py](scripts/set_version.py)
- [tests/arq/test_enqueue.py](tests/arq/test_enqueue.py)
- [tests/arq/test_liveness.py](tests/arq/test_liveness.py)
- [tests/arq/test_runner.py](tests/arq/test_runner.py)
- [tests/events/interceptors/test_ping_event_interceptor.py](tests/events/interceptors/test_ping_event_interceptor.py)

</details>



This page provides an overview of the asynchronous execution infrastructure within privateGPT. The system relies on two primary task runner frameworks—**Celery** and **Arq**—backed by message brokers and storage providers to handle long-running operations like document ingestion, tool scheduling, and iterative chat execution.

For detailed technical specifications, configuration options, and deep dives into each subsystem, refer to the child pages:
- [Celery Task Infrastructure](#7.1)
- [Arq Runtime](#7.2)
- [Message Broker & Storage Backends](#7.3)

---

## Architecture Overview

PrivateGPT segregates background tasks by workload characteristics. Lightweight, low-latency stateful operations (such as chat start and resume tasks) are managed by an Arq runtime over Redis, while robust task graphs and worker queues (such as tool execution or bulk processing) use Celery.

```mermaid
graph TD
    API["API Layer / Client"] -->|Enqueue Async Chat| ArqEnqueue[private_gpt/arq/enqueue.py]
    API -->|Dispatch Celery Task| CeleryBase[private_gpt/celery/base.py]
    
    subgraph ArqInfrastructure ["Arq Runtime"]
        ArqEnqueue --> Redis[(Redis Database)]
        Redis --> HeartbeatWorker[private_gpt/arq/liveness.py:HeartbeatWorker]
        HeartbeatWorker --> ArqRunner[private_gpt/arq/runner.py:run_arq_worker]
    end

    subgraph CeleryInfrastructure ["Celery Task Infrastructure"]
        CeleryBase --> CeleryWorker[Makefile:celery-worker]
        CeleryWorker --> BackgroundTask[private_gpt/celery/base.py:_BackgroundTask]
    end
```
Sources: [private_gpt/arq/enqueue.py:72-108](), [private_gpt/arq/runner.py:75-181](), [private_gpt/arq/liveness.py:81-194](), [private_gpt/celery/base.py:126-208](), [Makefile:110-138]()

---

## 7.1 Celery Task Infrastructure

Celery handles robust, stateless or stateful task queues used heavily across tools and worker endpoints. Tasks inherit from the abstract base class `_BackgroundTask` defined in [private_gpt/celery/base.py:126-208](), providing built-in controlled retries, failure tracking via `RedisFailureRetryTracker`, and automated memory cleanup.

Workers can be spun up using make targets such as `celery-worker` or `tools-worker` [Makefile:116-138](). To prevent memory bloat during prolonged execution of heavy LLM pipelines, workers periodically invoke `release_unused_worker_memory()` which triggers garbage collection and `malloc_trim` on POSIX systems [private_gpt/celery/base.py:33-47]().

For details, see [Celery Task Infrastructure](#7.1).

Sources: [private_gpt/celery/base.py:33-208](), [Makefile:116-138]()

---

## 7.2 Arq Runtime

The Arq runtime provides an asynchronous task queue built directly on top of Redis connections, optimized for handling concurrent chat sessions and asynchronous request pipelines. Jobs are dispatched using `enqueue_job` in [private_gpt/arq/enqueue.py:72-108]() which handles Redis pool reuse and route publishing.

Workers run via `run_arq_worker` [private_gpt/arq/runner.py:75-181]() utilizing `HeartbeatWorker` [private_gpt/arq/liveness.py:81-194]() to maintain native health checks, lease management, and recovery of stale in-progress jobs. 

```mermaid
graph TD
    ClientReq["Client Request"] -->|enqueue_job| EnqueueMod[private_gpt/arq/enqueue.py]
    EnqueueMod --> RedisPool[(Redis Pool)]
    RedisPool --> WorkerLoop[private_gpt/arq/runner.py:run_arq_worker]
    WorkerLoop --> Heartbeat[private_gpt/arq/liveness.py:HeartbeatWorker]
    Heartbeat --> TaskExec["Execute Chat / Resume Task"]
```
Sources: [private_gpt/arq/enqueue.py:72-108](), [private_gpt/arq/runner.py:75-181](), [private_gpt/arq/liveness.py:81-194]()

For details, see [Arq Runtime](#7.2).

---

## 7.3 Message Broker & Storage Backends

Both Celery and Arq rely on Redis and message broker layers for queueing, state persistence, and pub/sub routing. Redis connection parameters and database offset calculations are centralized in modules like `private_gpt/arq/settings.py`, which shifts ARQ databases to higher index ranges to prevent collisions with cache or broker layers.

Object storage options (such as S3, SMB) and SQLite clients support persistent artifacts, document collections, and state management across worker boundaries.

For details, see [Message Broker & Storage Backends](#7.3).

Sources: [private_gpt/arq/settings.py:1-51]()

---

