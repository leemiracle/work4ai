<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-dsh · extra page Production Intents, Prompts and Runtime · fetched 2026-11-12 -->

# Production Intents, Prompts and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dsh-plugin/src/client/production-intents.ts
- packages/dsh-plugin/src/client/production-prompts.ts
- packages/dsh-plugin/src/client/production-runtime.ts
- packages/dsh-plugin/tests/production-prompts.test.ts
- packages/dsh-plugin/tests/production-runtime.test.ts

</details>



This page details the process of initiating production tasks for short dramas within the DSH environment. It covers how "prepare-only" `/short-drama-produce` requests are injected via the `ConversationController`, the lifecycle of a production job through its state machine (`awaiting_confirmation` -> `running` -> `dispatched_unknown`), the integration with DSH's queue and cancellation mechanisms, and the construction of prompts for various production types.

## Production Intent Injection

The plugin leverages DSH's `ConversationController` to inject production intents. These intents are represented by `ToolCallBlock` objects within the chat snapshot. The `settledProductionIntents` function [packages/dsh-plugin/src/client/production-intents.ts:31-40]() is responsible for replaying durable successful Agent UI intents in the official DSH Chat order. It iterates through the `chat.order` and `chat.nodes` to find `tool-call` nodes, specifically those related to the `OH_STORY_PRODUCTION_TOOL_NAME` [packages/dsh-plugin/src/production-intent.ts:4-7]().

Each `ToolCallBlock` is parsed by `parsedIntent` [packages/dsh-plugin/src/client/production-intents.ts:14-22]() to extract `ProductionIntentArgs` after validating the tool call and its arguments. This ensures that only valid production intents are processed.

```mermaid
graph TD
    A[DSH ChatSnapshot] --> B{Iterate chat.order};
    B --> C{Get node from chat.nodes};
    C -- node.kind == "tool-call" --> D{Extract root ToolCallBlock};
    D -- root exists --> E{Visit ToolCallBlock recursively};
    E --> F{Parse ToolCallBlock for ProductionIntent};
    F -- Valid Intent --> G[Add to SettledProductionIntent list];
    F -- Invalid Intent --> H[Skip];
    G --> E;
    E --> I[Return SettledProductionIntent[]];

    subgraph "packages/dsh-plugin/src/client/production-intents.ts"
        B -- "chat.order" --> C;
        C -- "chat.nodes" --> D;
        D -- "root" --> E;
        E -- "visit()" --> F;
        F -- "parsedIntent()" --> G;
        G -- "output" --> I;
    end
```
**Diagram: Production Intent Extraction from DSH Chat Snapshot**
Sources:
- [packages/dsh-plugin/src/client/production-intents.ts:14-22]()
- [packages/dsh-plugin/src/client/production-intents.ts:31-40]()
- [packages/dsh-plugin/src/production-intent.ts:4-7]()

## Job State Machine and Reconciliation

Production jobs within the plugin follow a defined state machine, managed by the `ProductionJob` interface [packages/dsh-plugin/src/client/production-runtime.ts:13-31](). The key statuses are:
- `awaiting_confirmation`: The job has been proposed but not yet confirmed by the user.
- `pending`: The job is waiting to be dispatched to the DSH queue.
- `running`: The job is actively being processed by DSH.
- `dispatched_unknown`: The job has been dispatched, but its exact status in the DSH queue is unknown.
- `succeeded`: The job completed successfully.
- `failed`: The job encountered an error and failed.
- `canceled`: The job was explicitly canceled by the user.

The `createPendingJob` function [packages/dsh-plugin/src/client/production-runtime.ts:48-68]() initializes a new job with a `pending` status.

The `reconcileProductionJobs` function [packages/dsh-plugin/src/client/production-runtime.ts:161-254]() is crucial for synchronizing the plugin's internal job state with the actual DSH Queue and workspace outputs. It takes into account the current list of jobs, the DSH queue entries, whether the DSH session is running, and the available media versions in the workspace. This reconciliation process updates job statuses based on external events, such as a job appearing in the DSH queue or new media outputs being generated.

A specific check, `compositionInFlight` [packages/dsh-plugin/src/client/production-runtime.ts:108-116](), prevents multiple composition jobs from being dispatched simultaneously, as they all target the same output path and could lead to race conditions or incorrect state.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> AwaitingConfirmation: User initiates production
    AwaitingConfirmation --> Pending: User confirms
    Pending --> Running: DSH dispatches job
    Running --> DispatchedUnknown: Job dispatched, status unknown
    Running --> Succeeded: Job completes successfully
    Running --> Failed: Job encounters error
    Running --> Canceled: User cancels job
    DispatchedUnknown --> Succeeded: DSH reports success
    DispatchedUnknown --> Failed: DSH reports failure
    DispatchedUnknown --> Canceled: DSH reports cancellation
    Succeeded --> [*]
    Failed --> [*]
    Canceled --> [*]

    state "Reconciliation Loop" as Reconciliation {
        direction LR
        Reconciliation_Start --> CheckQueue: Periodically
        CheckQueue --> UpdateJobStatus: Based on DSH Queue
        UpdateJobStatus --> CheckWorkspaceOutputs: Based on new media
        CheckWorkspaceOutputs --> UpdateJobStatus: Update job output
        UpdateJobStatus --> Reconciliation_End
    }

    AwaitingConfirmation --> Reconciliation
    Pending --> Reconciliation
    Running --> Reconciliation
    DispatchedUnknown --> Reconciliation
```
**Diagram: Production Job State Machine and Reconciliation**
Sources:
- [packages/dsh-plugin/src/client/production-runtime.ts:13-31]()
- [packages/dsh-plugin/src/client/production-runtime.ts:48-68]()
- [packages/dsh-plugin/src/client/production-runtime.ts:108-116]()
- [packages/dsh-plugin/src/client/production-runtime.ts:161-254]()

## Queue and Cancellation Integration

The plugin integrates with the DSH queue to track the status of dispatched jobs. The `queuedItemForJob` function [packages/dsh-plugin/src/client/production-runtime.ts:139-146]() identifies if a specific job is present in the DSH queue by matching its ID within the `preview` text of queue entries. This is crucial because the prompts explicitly include the job ID, allowing for reliable tracking.

The `activeProductionJobId` function [packages/dsh-plugin/src/client/production-runtime.ts:148-158]() determines if there's an active job that is not yet reflected in the DSH queue, indicating it's either `awaiting_confirmation`, `pending`, or `running` but not yet fully processed by DSH's external queue.

Cancellation is handled by updating the job's status to `canceled`. The reconciliation logic ensures that once a job is marked as `canceled` or `failed`, it cannot be revived by subsequent output changes [packages/dsh-plugin/tests/production-runtime.test.ts:65-87]().

## Prompt Construction

The plugin constructs specific prompts for different production intents, which are then sent to the DSH `ConversationController`. These prompts are carefully crafted to instruct the DSH agent to perform "prepare-only" actions, avoiding immediate confirmation or execution of the underlying provider. This allows the user to review the proposed production plan before committing.

Three main prompt types are generated:

1.  **`nativeProductionPrompt`** [packages/dsh-plugin/src/client/production-prompts.ts:6-31](): Used for single-item production tasks (e.g., generating a single image or video shot). It specifies the job ID, type, suggested adapter, target ID, creative document directory, reference materials, and output directory. Crucially, it includes instructions to "只准备当前单项生产任务，不运行 Provider" (only prepare the current single production task, do not run the Provider) and "不得 confirm 或 run" (must not confirm or run).

    ```
    /short-drama-produce

    只准备当前单项生产任务，不运行 Provider。
    - 任务 ID：${job.id}
    - 任务类型：${job.kind === "image" ? "图片/关键帧" : "镜头视频"}
    - 建议 adapter 契约：${job.kind === "image" ? "gpt-image-2" : "seedance"}（实际配置与模型以当前 DSH 运行环境为准）
    - 投产对象：${job.targetId}
    - 创作文档目录：${production.episodeDirectory}
    - 参考素材：
    ${referenceText}
    - 输出目录：${production.episodeDirectory}/制作成果/${job.targetId}
    - 输出文件名必须同时包含投产对象 ID 与任务 ID ${job.id}，以便 DSH 工作台关联版本。

    待预检提示词：
    ${job.prompt}

    按 short-drama-produce 的硬闸门建立临时 job 并执行 prepare，在 Chat 中完整展示 adapter、模型/profile、数量、参数、references、outputs 与 overwrite。此按钮只表达“准备预览”，不构成看到预览后的生产确认；不得 confirm 或 run。用户在后续消息明确确认这份预览后，才可调用 oh_story_production track_job 登记同一个任务 ID，并运行 Provider。只使用当前 DSH Preset 可见的工具；所有文件、网络、生成和命令操作继续遵守 DSH 权限与审批。
    ```

2.  **`nativeBatchPrompt`** [packages/dsh-plugin/src/client/production-prompts.ts:33-51](): Used for batch production tasks. Similar to single production, but emphasizes batch ID and output correlation. It also includes the "prepare-only" and "no confirm/run" directives.

    ```
    /short-drama-produce

    只准备当前批量生产任务，不运行 Provider。
    - 批次任务 ID：${job.id}
    - 任务类型：${job.kind === "image" ? "批量关键帧" : "批量镜头视频"}
    - 建议 adapter 契约：${job.kind === "image" ? "gpt-image-2" : "seedance"}（实际配置与模型以当前 DSH 运行环境为准）
    - 创作文档目录：${production.episodeDirectory}
    - 输出根目录：${production.episodeDirectory}/制作成果
    - 每个输出文件名必须包含对应镜头 ID 与批次任务 ID ${job.id}。

    ${candidates.map((item) => `## ${item.id}\n${item.prompt}`).join("\n\n")}

    把数量、逐项输出和成本边界完整展示给创作者。此按钮只表达“准备预览”，不构成看到预览后的生产确认；不得 confirm 或 run。用户在后续消息明确确认这份预览后，才可调用 oh_story_production track_job 登记同一个批次任务 ID，并运行 Provider。只使用当前 DSH Preset 可见的工具；所有文件、网络、生成和命令操作继续遵守 DSH 权限与审批。
    ```

3.  **`nativeCompositionPrompt`** [packages/dsh-plugin/src/client/production-prompts.ts:53-69](): Used for composition tasks (assembling a final video). This prompt is different as it instructs the agent to "执行创作者已明确确认的成片装配任务" (execute the composition task explicitly confirmed by the creator), implying that this action is intended to be run directly after user confirmation. It specifies the ordered paths for composition and the output location.

    ```
    /short-drama-edit

    执行创作者已明确确认的成片装配任务。
    - 任务 ID：${job.id}
    - 剧集：${production.episodeDirectory}
    - 创作者在成片视图排定的镜序，不得自行换序：
    ${orderedPaths.map((path, index) => `${String(index + 1)}. ${path}`).join("\n")}
    - 剪辑单：${production.episodeDirectory}/剪辑单.md
    - 输出：${production.episodeDirectory}/制作成果/成片/

    先写剪辑单再渲染。逐段看完素材后写下真实的入出点、取舍理由、声音处理与字幕，不要按镜序凭空填时间；字幕逐字取自剧本.md。剪辑单落盘后依次运行 edit_tool.py 的 check 与 render，check 报出的问题先改文档再重跑。缺失或不可用的素材写进「未采用镜头」并说明属于哪一类，不要退回去生成新素材，也不要改动剧本、分镜或视频提示词的语义。字幕默认走零依赖的 ffmpeg 路线；改用 Remotion 需要先安装 Node 依赖并逐帧过无头浏览器，只有创作者明确同意这次安装时才走。ffmpeg 与 ffprobe 通过当前 DSH 执行环境调用，不可用时如实报出来，不要把「没测」写成「通过」。所有命令和写入继续遵守 DSH 权限与审批，不得伪造成功。
    ```

These prompts ensure that the DSH agent understands the specific intent and constraints of each production task, especially the "prepare-only" nature of initial requests. The `authorityBoundary` constant [packages/dsh-plugin/src/client/production-prompts.ts:4]() is appended to all prompts to reinforce DSH's security and permission model.

```mermaid
graph TD
    A[User Action: Produce Single Shot] --> B{nativeProductionPrompt()};
    A[User Action: Produce Batch Shots] --> C{nativeBatchPrompt()};
    A[User Action: Compose Episode] --> D{nativeCompositionPrompt()};

    B --> E[Construct /short-drama-produce prompt];
    C --> E;
    D --> F[Construct /short-drama-edit prompt];

    E -- "Prepare-only, no run/confirm" --> G[DSH ConversationController];
    F -- "Execute confirmed task" --> G;

    G --> H[DSH Agent];
    H --> I[DSH Queue];
    I --> J[Production Job State Machine];

    subgraph "packages/dsh-plugin/src/client/production-prompts.ts"
        B -- "nativeProductionPrompt" --> E;
        C -- "nativeBatchPrompt" --> E;
        D -- "nativeCompositionPrompt" --> F;
    end
    subgraph "packages/dsh-plugin/src/client/production-runtime.ts"
        J -- "reconcileProductionJobs" --> I;
    end
```
**Diagram: Prompt Construction and DSH Interaction Flow**
Sources:
- [packages/dsh-plugin/src/client/production-prompts.ts:4]()
- [packages/dsh-plugin/src/client/production-prompts.ts:6-31]()
- [packages/dsh-plugin/src/client/production-prompts.ts:33-51]()
- [packages/dsh-plugin/src/client/production-prompts.ts:53-69]()
- [packages/dsh-plugin/tests/production-prompts.test.ts:11-33]()
- [packages/dsh-plugin/tests/production-prompts.test.ts:35-54]()

---

