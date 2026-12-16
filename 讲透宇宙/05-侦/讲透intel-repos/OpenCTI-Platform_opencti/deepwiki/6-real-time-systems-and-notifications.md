<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 6 Real-time Systems and Notifications · fetched 2026-11-19 -->

# Real-time Systems and Notifications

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



## Purpose and Scope

This document provides a high-level overview of OpenCTI's real-time systems architecture, focusing on event streaming, notification delivery, and platform synchronization. Real-time capabilities are driven by Redis Streams acting as an asynchronous event bus [opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), which powers Server-Sent Events (SSE) for clients [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](), automated notifications [opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), and instance-to-instance synchronization [opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]().

As a parent page, this section introduces the core concepts and links to detailed child pages:
- For details on SSE streaming, client connection management, and filtering, see [Server-Sent Events (SSE) Streaming](#6.1).
- For details on triggers, notification buffering, and multi-channel publishing, see [Notification and Publishing System](#6.2).
- For details on cross-instance synchronization, see [Platform Synchronization](#6.3).

Sources: 
[opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), 
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](), 
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), 
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]()

---

## High-Level System Overview

OpenCTI decouples data mutations from real-time consumers by publishing events to Redis Streams. Background managers and HTTP streaming layers consume these streams independently.

```mermaid
graph TB
    subgraph "Event Bus"
        REDIS["Redis Streams<br/>(redis.ts)"]
    end
    
    subgraph "Subsystems"
        SSE["SSE Streaming<br/>(sseMiddleware.js)"]
        NOTIF["Notification System<br/>(notificationManager.ts & publisherManager.ts)"]
        SYNC["Platform Synchronization<br/>(syncManager.js)"]
    end
    
    REDIS --> SSE
    REDIS --> NOTIF
    REDIS --> SYNC
```

Sources: 
[opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), 
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](), 
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), 
[opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-149](), 
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]()

---

## 6.1 Server-Sent Events (SSE) Streaming

The SSE subsystem handles live data delivery to web and API clients over HTTP connections. It integrates with Redis Streams to stream knowledge changes in real time. 

Key aspects covered in the child page include:
- **Middleware and Authentication:** Managing authenticated sessions via `authenticate` in `sseMiddleware.js`.
- **Stream Filtering & Collections:** Supporting both the default live stream and custom filtered `StreamCollection` entities.
- **Permission-Based Visibility:** Ensuring users only receive events for entities they are authorized to access.
- **Dependency Resolution:** Resolving missing reference objects dynamically before dispatching events.

For complete details, see [Server-Sent Events (SSE) Streaming](#6.1).

Sources: 
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151]()

---

## 6.2 Notification and Publishing System

The notification framework evaluates platform stream events against user-defined triggers, supports live or digest delivery modes, and dispatches alerts across multiple channels (UI, email, and webhooks).

Key aspects covered in the child page include:
- **Trigger Matching:** Evaluating events via `notificationManager.ts` using filter groups and scoping rules.
- **Buffering & Aggregation:** Managing digest periods and size caps for batched notifications.
- **Multi-Channel Delivery:** Rendering templates and delivering alerts via `publisherManager.ts` and SMTP/webhook integrations.
- **Activity Auditing:** Listening to security and user actions for enterprise auditing.

For complete details, see [Notification and Publishing System](#6.2).

Sources: 
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), 
[opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-149]()

---

## 6.3 Platform Synchronization

Platform synchronization allows independent OpenCTI instances to mirror data by connecting to remote SSE streams. 

Key aspects covered in the child page include:
- **SSE Client Implementation:** Consuming remote streams inside `syncManager.js` using `eventsource-parser`.
- **Event Transformation & Enrichment:** Handling payload encoding, dropping oversized attachments gracefully, and fetching remote storage files.
- **State Management:** Tracking synchronization offsets and managing configuration via the Sync UI.

For complete details, see [Platform Synchronization](#6.3).

Sources: 
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]()

---

## Diagram: System Names to Code Entities

```mermaid
graph LR
  subgraph "Real-time & Sync Code Entities"
    SSE["SSE Middleware<br/>opencti-graphql/src/graphql/sseMiddleware.js"]
    NOTIF_MGR["Notification Manager<br/>opencti-graphql/src/manager/notificationManager.ts"]
    PUB_MGR["Publisher Manager<br/>opencti-graphql/src/manager/publisherManager.ts"]
    SYNC_MGR["Sync Manager<br/>opencti-graphql/src/manager/syncManager.js"]
    REDIS_BUS["Redis Client Bus<br/>opencti-graphql/src/database/redis.ts"]
  end

  REDIS_BUS --> SSE
  REDIS_BUS --> NOTIF_MGR
  NOTIF_MGR --> PUB_MGR
  REDIS_BUS --> SYNC_MGR
```

Sources:
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](),
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](),
[opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-149](),
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108](),
[opencti-platform/opencti-graphql/src/database/redis.ts:1-148]()

---

