<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 9 APIs and Contracts · fetched 2026-11-19 -->

# APIs and Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/controllers/console/__init__.py](api/controllers/console/__init__.py)
- [api/controllers/console/admin.py](api/controllers/console/admin.py)
- [api/controllers/console/agent/api_access.py](api/controllers/console/agent/api_access.py)
- [api/controllers/console/app/app_import.py](api/controllers/console/app/app_import.py)
- [api/controllers/console/notification.py](api/controllers/console/notification.py)
- [api/controllers/files/__init__.py](api/controllers/files/__init__.py)
- [api/controllers/inner_api/__init__.py](api/controllers/inner_api/__init__.py)
- [api/controllers/inner_api/app/dsl.py](api/controllers/inner_api/app/dsl.py)
- [api/controllers/inner_api/app/file_grants.py](api/controllers/inner_api/app/file_grants.py)
- [api/controllers/inner_api/mail.py](api/controllers/inner_api/mail.py)
- [api/controllers/inner_api/plugin/plugin.py](api/controllers/inner_api/plugin/plugin.py)
- [api/controllers/inner_api/runtime_credentials.py](api/controllers/inner_api/runtime_credentials.py)
- [api/controllers/inner_api/workspace/workspace.py](api/controllers/inner_api/workspace/workspace.py)
- [api/controllers/mcp/__init__.py](api/controllers/mcp/__init__.py)
- [api/controllers/service_api/__init__.py](api/controllers/service_api/__init__.py)
- [api/core/plugin/backwards_invocation/base.py](api/core/plugin/backwards_invocation/base.py)
- [api/extensions/application_services/agent.py](api/extensions/application_services/agent.py)
- [api/repositories/app/agent_app_queries.py](api/repositories/app/agent_app_queries.py)
- [api/repositories/app/agent_app_repository.py](api/repositories/app/agent_app_repository.py)
- [api/services/app/agent_app_contracts.py](api/services/app/agent_app_contracts.py)
- [api/services/app/agent_app_service.py](api/services/app/agent_app_service.py)
- [api/services/notification_service.py](api/services/notification_service.py)
- [api/tests/unit_tests/controllers/console/test_notification.py](api/tests/unit_tests/controllers/console/test_notification.py)
- [api/tests/unit_tests/controllers/inner_api/app/test_dsl.py](api/tests/unit_tests/controllers/inner_api/app/test_dsl.py)
- [api/tests/unit_tests/services/test_notification_service.py](api/tests/unit_tests/services/test_notification_service.py)
- [packages/contracts/generated/api/console/notification/orpc.gen.ts](packages/contracts/generated/api/console/notification/orpc.gen.ts)
- [packages/contracts/generated/api/console/notification/types.gen.ts](packages/contracts/generated/api/console/notification/types.gen.ts)
- [packages/contracts/generated/api/console/notification/zod.gen.ts](packages/contracts/generated/api/console/notification/zod.gen.ts)
- [web/app/components/app/in-site-message/__tests__/index.spec.tsx](web/app/components/app/in-site-message/__tests__/index.spec.tsx)
- [web/app/components/app/in-site-message/__tests__/notification.spec.tsx](web/app/components/app/in-site-message/__tests__/notification.spec.tsx)
- [web/app/components/app/in-site-message/index.tsx](web/app/components/app/in-site-message/index.tsx)
- [web/app/components/app/in-site-message/notification.tsx](web/app/components/app/in-site-message/notification.tsx)
- [web/app/components/base/markdown-with-directive/components/markdown-with-directive-schema.ts](web/app/components/base/markdown-with-directive/components/markdown-with-directive-schema.ts)
- [web/app/components/base/markdown-with-directive/components/with-icon-card-item.tsx](web/app/components/base/markdown-with-directive/components/with-icon-card-item.tsx)

</details>



## Purpose and scope

This parent page maps Dify’s API surfaces to their contracts and code entities. It introduces the Console, Service, Web, and Inner API categories, then links to child pages for request behavior, endpoint families, SDKs, and generated contracts. The available API specifications and generated contracts show distinct Service and Web API surfaces, plus Console contract packages for specific areas such as datasets, installed apps, and notifications. [api/controllers/console/__init__.py:30-38]() [api/controllers/service_api/__init__.py:16-25]() [api/controllers/inner_api/__init__.py:9-25]() [packages/contracts/generated/api/console/datasets/types.gen.ts:1-5]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]()

Sources: [api/controllers/console/__init__.py:30-38]() [api/controllers/service_api/__init__.py:16-25]() [api/controllers/inner_api/__init__.py:9-25]() [packages/contracts/generated/api/console/datasets/types.gen.ts:1-5]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]()

---

## Overview and purpose

Dify exposes API surfaces for different consumers. The Service API describes application services and bearer API-key authorization [api/controllers/service_api/__init__.py:16-25](). The Web API covers public web-application operations, including chat, completion, conversations, and audio transcription. The Console API (`/console/api`) handles workspace management, application configuration, monitoring, and administration [api/controllers/console/__init__.py:30-38](). The Inner API (`/inner/api`) serves internal enterprise features, billing, knowledge retrieval, and plugin communication using headers like `X-Inner-Api-Key` [api/controllers/inner_api/__init__.py:9-25]().

Generated contracts provide a TypeScript-facing representation of API payloads, responses, and errors under `packages/contracts/generated/api` [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]().

Sources: [api/controllers/console/__init__.py:30-38]() [api/controllers/service_api/__init__.py:16-25]() [api/controllers/inner_api/__init__.py:9-25]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]()

### API surfaces at a glance

| Surface | Role and Base Path | Contract or Specification Pointers |
| --- | --- | --- |
| Console | Management API for app configuration, monitoring, and administration (`/console/api`). | [api/controllers/console/__init__.py:30-38]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]() |
| Service | Application-service API documented with bearer API-key authorization (`/v1`). | [api/controllers/service_api/__init__.py:16-25]() |
| Web | Public API operations for web applications, chat, and completion. | [api/controllers/service_api/__init__.py:16-25]() |
| Inner | Internal APIs for enterprise features, billing, and plugin communication (`/inner/api`). | [api/controllers/inner_api/__init__.py:9-25]() |

Sources: [api/controllers/console/__init__.py:30-38]() [api/controllers/service_api/__init__.py:16-25]() [api/controllers/inner_api/__init__.py:9-25]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]()

---

## API architecture and request flow

Authentication wrappers, user tracking, response modes (streaming vs blocking), trace ID propagation, and error conventions govern how requests move through Flask blueprints and Flask-RESTX namespaces (`console_ns`, `service_api_ns`, `inner_api_ns`). For example, `AppImportApi` handles file uploads (`.ifpkg`) and admission checks under Console routes [api/controllers/console/app/app_import.py:45-91]().

For details, see [API Architecture and Request Flow](#9.1).

Sources: [api/controllers/console/__init__.py:120-120]() [api/controllers/service_api/__init__.py:32-32]() [api/controllers/inner_api/__init__.py:29-29]() [api/controllers/console/app/app_import.py:45-91]()

### API request and contract map

```mermaid
flowchart LR
  Consumer["API consumer"]
  Surface["API blueprint"]
  Spec["Flask-RESTX Namespace"]
  Generated["packages/contracts/generated/api"]
  Consumer --> Surface
  Surface --> Spec
  Spec --> Generated
  Console["console (Blueprint /console/api)"]
  Service["service_api (Blueprint /v1)"]
  Inner["inner_api (Blueprint /inner/api)"]
  Surface --> Console
  Surface --> Service
  Surface --> Inner
  Console --> ConsoleTypes["api/console/notification/types.gen.ts"]
  Service --> ServiceTypes["api/service/types.gen.ts"]
```

Sources: [api/controllers/console/__init__.py:30-120]() [api/controllers/service_api/__init__.py:16-32]() [api/controllers/inner_api/__init__.py:9-29]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]()

### Natural-language API concepts mapped to code entities

```mermaid
flowchart TD
  Chat["Chat interaction"]
  ChatRoute["POST /chat-messages"]
  ChatPayload["ChatMessagePayload"]
  ChatRoute --> ChatPayload
  Chat --> ChatRoute

  Notification["Notification management"]
  NotificationResource["NotificationApi (GET/POST)"]
  NotificationQuery["NotificationQuery / DismissNotificationPayload"]
  NotificationResource --> NotificationQuery
  Notification --> NotificationResource

  InnerWorkspace["Enterprise Workspace Provisioning"]
  WorkspaceRoute["EnterpriseWorkspace (POST /enterprise/workspace)"]
  WorkspacePayload["WorkspaceCreatePayload"]
  WorkspaceRoute --> WorkspacePayload
  InnerWorkspace --> WorkspaceRoute
```

Sources: [api/controllers/console/notification.py:45-82]() [api/controllers/inner_api/workspace/workspace.py:97-124]() [web/app/components/app/in-site-message/notification.tsx:70-75]()

For details, see [API Architecture and Request Flow](#9.1).

---

## Main API categories

### Chat and completion APIs

Endpoints such as `POST /chat-messages` and `POST /completion-messages` manage conversational sessions, prompt inputs, and response structures [api/controllers/service_api/__init__.py:38-52]().

For details, see [Chat and Completion APIs](#9.2).

Sources: [api/controllers/service_api/__init__.py:38-52]()

### Workflow execution API

The workflow execution service powers `POST /workflows/run`, providing event streaming and execution tracing [api/controllers/service_api/__init__.py:38-52]().

For details, see [Workflow Execution API](#9.3).

Sources: [api/controllers/service_api/__init__.py:38-52]()

### File upload and management APIs

File upload, preview, transfer methods (`remote_url` vs `local_file`), file access control, and file type handling are managed under file controllers [api/controllers/files/__init__.py:8-40]() and service endpoints [api/controllers/service_api/__init__.py:38-52]().

For details, see [File Upload and Management APIs](#9.4).

Sources: [api/controllers/files/__init__.py:8-40]() [api/controllers/service_api/__init__.py:38-52]()

### Conversation, annotation and feedback APIs

Message history, suggested questions, annotations, feedback submission, and conversation management endpoints are exposed under service and console APIs [api/controllers/service_api/__init__.py:38-52]().

For details, see [Conversation, Annotation and Feedback APIs](#9.5).

Sources: [api/controllers/service_api/__init__.py:38-52]()

### Advanced chat and agent APIs

Agent mode supports `agent_thought` events, workflow-backed chat apps, and detailed execution events handled via backend services and inner API plugin integrations [api/controllers/inner_api/plugin/plugin.py:99-120]().

For details, see [Advanced Chat and Agent APIs](#9.6).

Sources: [api/controllers/inner_api/plugin/plugin.py:99-120]()

### Client SDKs

Official Python, Node.js, and PHP client SDKs in `sdks/` wrap service APIs for client consumption.

For details, see [Client SDKs](#9.7).

Sources: [api/controllers/service_api/__init__.py:16-25]()

### OpenAPI contracts and generated API clients

Backend OpenAPI specs and markdown docs map to generated TypeScript contracts (`zod`/`types`/`orpc`) in `packages/contracts`, ensuring synchronization between backend routes and frontend queries.

For details, see [OpenAPI Contracts and Generated API Clients](#9.8).

Sources: [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]()

---

## Natural-language API concepts mapped to contract artifacts

```mermaid
flowchart LR
  NotificationConcept["Notification Feature"]
  NotificationSpec["packages/contracts/generated/api/console/notification/types.gen.ts"]
  NotificationZod["packages/contracts/generated/api/console/notification/zod.gen.ts"]
  NotificationOrpc["packages/contracts/generated/api/console/notification/orpc.gen.ts"]
  NotificationConcept --> NotificationSpec
  NotificationSpec --> NotificationZod
  NotificationSpec --> NotificationOrpc

  WorkspaceConcept["Inner API Workspace Provisioning"]
  WorkspaceModule["api/controllers/inner_api/workspace/workspace.py"]
  WorkspaceSchema["WorkspaceCreatePayload"]
  WorkspaceConcept --> WorkspaceModule
  WorkspaceModule --> WorkspaceSchema
```

Sources: [api/controllers/inner_api/workspace/workspace.py:26-44]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]() [packages/contracts/generated/api/console/notification/zod.gen.ts:1-4]() [packages/contracts/generated/api/console/notification/orpc.gen.ts:1-4]()

Sources: [api/controllers/inner_api/workspace/workspace.py:26-44]() [packages/contracts/generated/api/console/notification/types.gen.ts:1-5]() [packages/contracts/generated/api/console/notification/zod.gen.ts:1-4]() [packages/contracts/generated/api/console/notification/orpc.gen.ts:1-4]()

---

## Summary

Dify’s API documentation and generated contracts are organized around distinct API surfaces and consumer tasks. The specifications describe Console, Service, Web, and Inner operations; generated artifacts include typed payloads, Zod schemas, and ORPC contracts. For detailed technical implementations, see the child pages.

- [API Architecture and Request Flow](#9.1)
- [Chat and Completion APIs](#9.2)
- [Workflow Execution API](#9.3)
- [File Upload and Management APIs](#9.4)
- [Conversation, Annotation and Feedback APIs](#9.5)
- [Advanced Chat and Agent APIs](#9.6)
- [Client SDKs](#9.7)
- [OpenAPI Contracts and Generated API Clients](#9.8)

Sources: [api/controllers/console/__init__.py:30-38]() [api/controllers/service_api/__init__.py:16-25]() [api/controllers/inner_api/__init__.py:9-25]()

---

