<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 14 Human-in-the-Loop (HITL) · fetched 2026-11-19 -->

# Human-in-the-Loop (HITL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/docs/tutorial/hitl.rst](airflow-core/docs/tutorial/hitl.rst)
- [airflow-core/src/airflow/api_fastapi/core_api/datamodels/hitl.py](airflow-core/src/airflow/api_fastapi/core_api/datamodels/hitl.py)
- [airflow-core/src/airflow/api_fastapi/core_api/datamodels/task_instance_history.py](airflow-core/src/airflow/api_fastapi/core_api/datamodels/task_instance_history.py)
- [airflow-core/src/airflow/api_fastapi/core_api/routes/public/hitl.py](airflow-core/src/airflow/api_fastapi/core_api/routes/public/hitl.py)
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/hitl.py](airflow-core/src/airflow/api_fastapi/execution_api/routes/hitl.py)
- [airflow-core/src/airflow/ui/public/i18n/locales/en/hitl.json](airflow-core/src/airflow/ui/public/i18n/locales/en/hitl.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/admin.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/admin.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/assets.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/assets.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/browse.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/browse.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/common.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/common.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/components.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/components.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/dag.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/dag.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/dags.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/dags.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/dashboard.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/dashboard.json)
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/hitl.json](airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/hitl.json)
- [airflow-core/src/airflow/ui/src/components/FlexibleForm/FieldAdvancedArray.tsx](airflow-core/src/airflow/ui/src/components/FlexibleForm/FieldAdvancedArray.tsx)
- [airflow-core/src/airflow/ui/src/components/FlexibleForm/FieldDateTime.test.tsx](airflow-core/src/airflow/ui/src/components/FlexibleForm/FieldDateTime.test.tsx)
- [airflow-core/src/airflow/ui/src/components/FlexibleForm/FieldDateTime.tsx](airflow-core/src/airflow/ui/src/components/FlexibleForm/FieldDateTime.tsx)
- [airflow-core/src/airflow/ui/src/components/HITLReview/HITLReviewDetail.tsx](airflow-core/src/airflow/ui/src/components/HITLReview/HITLReviewDetail.tsx)
- [airflow-core/src/airflow/ui/src/pages/HITLTaskInstances/HITLFilters.tsx](airflow-core/src/airflow/ui/src/pages/HITLTaskInstances/HITLFilters.tsx)
- [airflow-core/src/airflow/ui/src/pages/HITLTaskInstances/HITLResponseForm.test.tsx](airflow-core/src/airflow/ui/src/pages/HITLTaskInstances/HITLResponseForm.test.tsx)
- [airflow-core/src/airflow/ui/src/pages/HITLTaskInstances/HITLResponseForm.tsx](airflow-core/src/airflow/ui/src/pages/HITLTaskInstances/HITLResponseForm.tsx)
- [airflow-core/src/airflow/ui/src/queries/useUpdateHITLDetail.ts](airflow-core/src/airflow/ui/src/queries/useUpdateHITLDetail.ts)
- [airflow-core/src/airflow/ui/src/utils/hitl.test.ts](airflow-core/src/airflow/ui/src/utils/hitl.test.ts)
- [airflow-core/src/airflow/ui/src/utils/hitl.ts](airflow-core/src/airflow/ui/src/utils/hitl.ts)
- [airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_hitl.py](airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_hitl.py)
- [scripts/ci/prek/check_openapi_exception_doc_in_sync.py](scripts/ci/prek/check_openapi_exception_doc_in_sync.py)
- [scripts/tests/ci/prek/test_check_openapi_exception_doc_in_sync.py](scripts/tests/ci/prek/test_check_openapi_exception_doc_in_sync.py)

</details>



Human-in-the-Loop (HITL) functionality in Apache Airflow enables workflows to pause execution and await human input, decision-making, or validation [airflow-core/docs/tutorial/hitl.rst:23-24](). This system allows tasks to enter a dedicated awaiting state without holding worker slots, resuming only when a response is received or a timeout occurs [airflow-core/docs/tutorial/hitl.rst:28-35](). 

This page provides a high-level overview of the HITL architecture. For deep technical details, refer to the following child pages:
- [HITL Operators and Triggers](#14.1) — Documenting `HITLOperator`, `HITLTrigger`, the `HITLDetail` model, and task resumption mechanics.
- [HITL API and UI](#14.2) — Documenting the Execution and Public API routes, data models, and React UI components.

---

## Architecture Overview

The HITL system spans several layers of the Airflow codebase, bridging user-facing interfaces with core task execution and scheduling.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HumanDecision["Human Approval / Input"]
        TimeoutEvent["Timeout Expiry"]
    end

    subgraph "Code Entity Space"
        Op["HITLOperator<br/>(airflow/providers/standard/operators/hitl.py)"]
        Trig["HITLTrigger<br/>(airflow/providers/standard/triggers/hitl.py)"]
        Model["HITLDetail<br/>(airflow/models/hitl.py)"]
        ExecAPI["Execution API<br/>(airflow/api_fastapi/execution_api/routes/hitl.py)"]
        CoreAPI["Core API<br/>(airflow/api_fastapi/core_api/routes/public/hitl.py)"]
    end

    HumanDecision -- "Submitted via" --> CoreAPI
    CoreAPI -- "Updates" --> Model
    TimeoutEvent -- "Triggered by" --> Trig
    Op -- "Persists via" --> ExecAPI
    ExecAPI -- "Stores in" --> Model
    Trig -- "Polls" --> Model
```

**Sources:**
- [airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_hitl.py:1-48]()
- [airflow-core/src/airflow/api_fastapi/core_api/routes/public/hitl.py:73-82]()

---

## 14.1. HITL Operators and Triggers

The operator and trigger layer provides the abstractions for workflow authors to introduce human intervention points. 

`HITLOperator` and its specialized variants allow tasks to define subjects, option lists, authorized users, and structured parameters. Tasks park in an awaiting state without occupying worker or triggerer resources when appropriate, while fallback mechanisms handle asynchronous deferral via `HITLTrigger`.

Persistence is handled by the `HITLDetail` ORM model, which maintains a relationship with task instances to track configuration and user responses.

For detailed documentation on operators, triggers, and the data model, see [HITL Operators and Triggers](#14.1).

**Sources:**
- [airflow-core/tests/unit/api_fastapi/core_api/routes/public/test_hitl.py:31-48]()
- [airflow-core/src/airflow/api_fastapi/core_api/routes/public/hitl.py:73-82]()

---

## 14.2. HITL API and UI

The API and UI layer exposes endpoints and visual components for interacting with pending HITL tasks.

- **Execution API**: Used internally by the task runner and scheduler to create, update, and manage `HITLDetail` records [airflow-core/src/airflow/api_fastapi/execution_api/routes/hitl.py:50-116]().
- **Core API (Public)**: Used by external clients and the Airflow UI to submit human responses and query pending actions with strict database row-locking for concurrency safety [airflow-core/src/airflow/api_fastapi/core_api/routes/public/hitl.py:172-196]().
- **React UI**: Provides views for reviewing pending requests and rendering dynamic input forms [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/common.json:33]().

For detailed documentation on API routes, payloads, and UI components, see [HITL API and UI](#14.2).

**Sources:**
- [airflow-core/src/airflow/api_fastapi/core_api/routes/public/hitl.py:172-196]()
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/hitl.py:50-116]()
- [airflow-core/src/airflow/ui/public/i18n/locales/zh-TW/common.json:33-33]()

---

