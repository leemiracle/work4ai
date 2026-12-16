<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 6 Business Process Management (BPM) · fetched 2026-11-17 -->

# Business Process Management (BPM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/api/event/BpmProcessInstanceStatusEvent.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/api/event/BpmProcessInstanceStatusEvent.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/comment/BpmCommentController.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/comment/BpmCommentController.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/comment/vo/BpmCommentCreateReqVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/comment/vo/BpmCommentCreateReqVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/comment/vo/BpmCommentRespVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/comment/vo/BpmCommentRespVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/BpmProcessInstanceController.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/BpmProcessInstanceController.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/BpmTaskController.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/BpmTaskController.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/instance/BpmApprovalDetailRespVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/instance/BpmApprovalDetailRespVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/instance/BpmProcessPrintDataRespVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/instance/BpmProcessPrintDataRespVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/task/BpmTaskApproveReqVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/task/BpmTaskApproveReqVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/task/BpmTaskRejectReqVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/task/BpmTaskRejectReqVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/task/BpmTaskRespVO.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/vo/task/BpmTaskRespVO.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/convert/task/BpmProcessInstanceConvert.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/convert/task/BpmProcessInstanceConvert.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/convert/task/BpmTaskConvert.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/convert/task/BpmTaskConvert.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/DictTypeConstants.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/DictTypeConstants.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmAttachmentTypeEnum.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmAttachmentTypeEnum.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmCommentTypeEnum.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmCommentTypeEnum.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmProcessInstanceStatusEnum.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmProcessInstanceStatusEnum.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/enums/BpmTaskCandidateStrategyEnum.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/enums/BpmTaskCandidateStrategyEnum.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/enums/BpmnVariableConstants.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/enums/BpmnVariableConstants.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/listener/BpmTaskEventListener.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/listener/BpmTaskEventListener.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/util/BpmnModelUtils.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/util/BpmnModelUtils.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/comment/BpmCommentService.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/comment/BpmCommentService.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/comment/BpmCommentServiceImpl.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/comment/BpmCommentServiceImpl.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmProcessInstanceService.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmProcessInstanceService.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmProcessInstanceServiceImpl.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmProcessInstanceServiceImpl.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskService.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskService.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskServiceImpl.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskServiceImpl.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/listener/BpmCallActivityListener.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/listener/BpmCallActivityListener.java)
- [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/listener/BpmUserTaskListener.java](yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/listener/BpmUserTaskListener.java)
- [yudao-module-system/src/test/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImplTest.java](yudao-module-system/src/test/java/cn/iocoder/yudao/module/system/service/oauth2/OAuth2TokenServiceImplTest.java)

</details>



## Purpose and Scope

The Business Process Management (BPM) module provides comprehensive workflow and approval capabilities powered by the Flowable 6.8.0 BPMN engine. This module enables organizations to design, deploy, and execute business processes ranging from complex BPMN workflows to simplified approval chains similar to DingTalk's approval system.

This document serves as the high-level entry point for the BPM module. It covers the core architecture, service relationships, and integration patterns.

- For process definition and modeling, see [Process Design and Model Management](#6.1).
- For task routing and candidate resolution, see [Task Management and Assignment Strategy](#6.2).
- For execution state and lifecycle, see [Process Instance Lifecycle and Operations](#6.3).
- For advanced workflows like signing and delegation, see [Advanced Task Features](#6.4).
- For integration and webhooks, see [Event Listeners and HTTP Integration](#6.5).

The BPM module is organized into:
- `yudao-module-bpm-api`: Public contracts and DTOs for inter-module communication.
- `yudao-module-bpm-biz`: Implementation layer containing Flowable engine integration, controllers, and services.

---

## Module Architecture

The BPM module bridges the gap between the standard Flowable engine and business-specific requirements through a set of wrapper services and listeners.

### Natural Language to Code Entity Space

The following diagram maps high-level business concepts to specific classes and components within the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Process["Process Model"]
        NL_Instance["Running Process"]
        NL_Task["Approval Task"]
        NL_Assign["Who can approve?"]
    end

    subgraph "Code Entity Space"
        direction LR
        BpmModel["BpmModelService<br/>(cn.iocoder.yudao.module.bpm.service.definition)"]
        BpmInstance["BpmProcessInstanceService<br/>(cn.iocoder.yudao.module.bpm.service.task)"]
        BpmTask["BpmTaskService<br/>(cn.iocoder.yudao.module.bpm.service.task)"]
        BpmAssign["BpmTaskCandidateInvoker<br/>(cn.iocoder.yudao.module.bpm.framework.flowable.core.candidate)"]
        
        FlowableEngine["Flowable Engine<br/>(RuntimeService, TaskService)"]
    end

    NL_Process -.-> BpmModel
    NL_Instance -.-> BpmInstance
    NL_Task -.-> BpmTask
    NL_Assign -.-> BpmAssign

    BpmModel --> FlowableEngine
    BpmInstance --> FlowableEngine
    BpmTask --> FlowableEngine
```

**Sources:** [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskServiceImpl.java:84-115](), [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmProcessInstanceServiceImpl.java:98-126]()

---

## Core Components and Sub-pages

### 1. Process Design and Model Management
The system supports both standard BPMN 2.0 XML and a "Simple Model" abstraction. The `BpmModelService` manages these definitions, while `BpmnModelUtils` provides utilities for parsing extension elements like candidate strategies [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/util/BpmnModelUtils.java:118-132]().

For details, see [Process Design and Model Management](#6.1).

### 2. Task Management and Assignment
Tasks are managed via `BpmTaskService` [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskService.java:27-28](). The system uses `BpmTaskCandidateStrategyEnum` to determine if a task should be assigned to a specific user, a role, a department, or a self-selected user [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/enums/BpmTaskCandidateStrategyEnum.java:1-20]().

For details, see [Task Management and Assignment Strategy](#6.2).

### 3. Process Instance Lifecycle
The `BpmProcessInstanceService` handles the creation and state management of workflows. It tracks the status of instances using `BpmProcessInstanceStatusEnum` (e.g., RUNNING, APPROVE, REJECT, CANCEL) [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/enums/task/BpmProcessInstanceStatusEnum.java:1-20](). It also manages the association between Flowable's `ProcessInstance` and business-level data [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmProcessInstanceServiceImpl.java:130-152]().

For details, see [Process Instance Lifecycle and Operations](#6.3).

### 4. Advanced Task Features
The engine supports complex operations beyond simple approval, including:
- **Delegation**: `delegateTask` reassigns a task temporarily [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskService.java:267-268]().
- **Transfer**: `transferTask` changes ownership permanently [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskService.java:243-243]().
- **Return/Rollback**: `returnTask` allows moving the process back to a specific node [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskService.java:259-259]().

For details, see [Advanced Task Features](#6.4).

### 5. Event Listeners and HTTP Integration
The system integrates with Flowable's event bus via `BpmTaskEventListener` [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/listener/BpmTaskEventListener.java:40-40](). It captures events like `TASK_CREATED`, `TASK_COMPLETED`, and `TIMER_FIRED` (for timeouts) to trigger business logic or external HTTP callbacks [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/framework/flowable/core/listener/BpmTaskEventListener.java:49-55]().

For details, see [Event Listeners and HTTP Integration](#6.5).

---

## Data Flow and Integration

The following diagram illustrates how a user request flows through the BPM controllers into the Flowable engine and back to the database.

```mermaid
sequenceDiagram
    participant User as User / Frontend
    participant Controller as BpmTaskController
    participant Service as BpmTaskServiceImpl
    participant Flowable as Flowable TaskService
    participant DB as MySQL (ACT_RU_TASK / bpm_task)

    User->>Controller: POST /bpm/task/approve
    Controller->>Service: approveTask(userId, reqVO)
    Service->>Service: validateTask(userId, taskId)
    Service->>Flowable: complete(taskId, variables)
    Flowable->>DB: Update Task State
    Service->>DB: Update bpm_task status
    Service-->>Controller: void
    Controller-->>User: CommonResult.success(true)
```

**Sources:** [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/controller/admin/task/BpmTaskController.java:138-144](), [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/task/BpmTaskServiceImpl.java:227-230]()

---

## Key Data Entities

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `BpmTaskRespVO` | View object for task details, including assignee and process info | [cn.iocoder.yudao.module.bpm.controller.admin.task.vo.task.BpmTaskRespVO]() |
| `BpmProcessInstanceRespVO` | View object for process instance status and variables | [cn.iocoder.yudao.module.bpm.controller.admin.task.vo.instance.BpmProcessInstanceRespVO]() |
| `BpmCommentDO` | Stores approval comments and reasons | [cn.iocoder.yudao.module.bpm.service.comment.BpmCommentServiceImpl]() |
| `BpmFormDO` | Metadata for dynamic forms associated with tasks | [cn.iocoder.yudao.module.bpm.dal.dataobject.definition.BpmFormDO]() |

**Sources:** [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/convert/task/BpmTaskConvert.java:1-50](), [yudao-module-bpm/src/main/java/cn/iocoder/yudao/module/bpm/service/comment/BpmCommentServiceImpl.java:23-48]()

---

