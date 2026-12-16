<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 7 Background Processing and Automation · fetched 2026-11-19 -->

# Background Processing and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



This page provides an overview of OpenCTI's background processing and automation infrastructure, which enables asynchronous execution of long-running operations, event-driven workflows, and automated rule-based inferences. The platform coordinates these operations across GraphQL API nodes, Redis locks [opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), RabbitMQ message brokers, and Python worker processes.

For details on the worker processes that consume these tasks, see [Worker System and Message Processing](#3). For real-time streaming events that trigger automated execution, see [Redis Event Streaming](#2.3).

---

## Overview

OpenCTI decouples resource-intensive workloads from synchronous HTTP/GraphQL request-response cycles. Background processing is handled by dedicated manager services running within the backend application and dispatched via asynchronous message queues or streams.

- **Task Management System**: Manages user-initiated bulk operations on large sets of entities (`taskManager.js`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-76]().
- **Playbook Automation**: Orchestrates event-driven graph workflows and transformations (Enterprise Edition).
- **Rule Engine**: Evaluates active rules via `ruleManager.ts` to generate inference relationships and property enrichments [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:51-55]().
- **Priority Intelligence Requirements (PIR)**: Evaluates incoming streaming elements against defined criteria using `pirManager`.

---

## 7.1. Task Management System

The Task Management System handles asynchronous execution of bulk actions on knowledge entities (`TASK_TYPE_QUERY`, `TASK_TYPE_LIST`, and `TASK_TYPE_RULE`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:48-52](). The background scheduler (`taskManager.js`) periodically queries pending tasks, batches target entities, converts them into STIX bundles, and pushes them to workers or processes them via internal callbacks [opencti-platform/opencti-graphql/src/manager/taskManager.js:73-120]().

For detailed documentation on task types, task lifecycle, action processing (merge, promote, enrichment, share), scope validation, and the `DataTableToolBar` bulk action UI, see [Task Management System](#7.1).

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-135]()

---

## 7.2. Playbook Automation

The Playbook system (Enterprise Edition) provides visual workflow automation using a graph-based node and link structure edited via React Flow. Components include entry points, data matching, reducers, connectors, ingestion handlers, rule triggers, and AI agents. Playbooks consume event streams, execute transformation pipelines, and interact with RabbitMQ for message delivery.

For detailed documentation on component types, execution pipelines, configuration schemas, and the visual editor, see [Playbook Automation](#7.2).

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:15-16]()

---

## 7.3. Rule Engine and Inferences

The Rule Engine operates through `ruleManager.ts` to automatically apply inference rules, generating derived relationships and maintaining graph consistency [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:51-55](). It listens to internal data modification events or executes batch scans using distributed Redis locking (`RULE_ENGINE_KEY`) to prevent concurrent processing conflicts across clustered API nodes.

For detailed documentation on inference rules, automated enrichment via inferred relationships, and the `ruleManager` lifecycle, see [Rule Engine and Inferences](#7.3).

Sources: [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:51-55]()

---

## 7.4. PIR (Priority Intelligence Requirements)

The PIR module evaluates incoming platform data against customized intelligence requirements and criteria definitions. Managed via `pirManager`, it performs stream processing to match entities, computes scores, records PIR history (`ENTITY_TYPE_PIR_HISTORY`) [opencti-platform/opencti-graphql/src/manager/historyManager.ts:20](), and drives overview and knowledge UI dashboards.

For detailed documentation on criteria definition, stream processing, scoring, and history tracking, see [PIR (Priority Intelligence Requirements)](#7.4).

Sources: [opencti-platform/opencti-graphql/src/manager/historyManager.ts:20]()

---

## Execution Infrastructure and Coordination

### Distributed Locking and Managers

OpenCTI utilizes distributed locks via Redis (`master-lock.ts`) to ensure singleton execution of background managers across multi-node deployments. For example, `ruleManager` and `taskManager` acquire cluster-wide locks before polling or processing jobs, preventing duplicate operations.

### RabbitMQ-Based Work Distribution

Long-running tasks and connector payloads are pushed to RabbitMQ message queues (`rabbitmq.ts`), allowing Python worker containers to process bundles asynchronously while updating tracking information via `work.js` [opencti-platform/opencti-graphql/src/domain/work.js:28-46]().

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:3-8](), [opencti-platform/opencti-graphql/src/domain/work.js:28-46]()

---

# Summary Diagrams

### Mapping Background Processing System Names to Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskSystem["Task Management System"]
        RuleSystem["Rule Engine"]
        StreamSystem["Stream Processing"]
    end

    subgraph "CodeEntitySpace"
        TaskManagerCode["opencti-graphql/src/manager/taskManager.js"]
        RuleManagerCode["opencti-graphql/src/manager/ruleManager.ts"]
        RedisClientCode["opencti-graphql/src/database/redis.ts"]
        WorkDomainCode["opencti-graphql/src/domain/work.js"]
    end

    TaskSystem --> TaskManagerCode
    TaskSystem --> WorkDomainCode
    RuleSystem --> RuleManagerCode
    StreamSystem --> RedisClientCode
```

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:1-120](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:50-60](), [opencti-platform/opencti-graphql/src/database/redis.ts:1-15]()

### Background Task and Manager Architecture

```mermaid
graph TB
    subgraph "API Node"
        API["GraphQL API Server"]
        TM["taskManager.js"]
        RM["ruleManager.ts"]
    end

    subgraph "Broker & Storage"
        REDIS["Redis Lock & Stream"]
        RMQ["RabbitMQ Queues"]
    end

    subgraph "Worker"
        PYTHON_WORKER["Python Worker Process"]
    end

    API --> TM
    API --> RM
    TM --> REDIS
    RM --> REDIS
    TM --> RMQ
    RMQ --> PYTHON_WORKER
```

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-140](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:50-55](), [opencti-platform/opencti-graphql/src/database/redis.ts:1-148]()

---

