<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Linsight Skills and Tools · fetched 2026-11-19 -->

# Linsight Skills and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/pack_linsight_skill.sh](scripts/pack_linsight_skill.sh)
- [src/backend/bisheng/common/errcode/linsight.py](src/backend/bisheng/common/errcode/linsight.py)
- [src/backend/bisheng/linsight/api/endpoints/skill.py](src/backend/bisheng/linsight/api/endpoints/skill.py)
- [src/backend/bisheng/linsight/domain/models/linsight_skill.py](src/backend/bisheng/linsight/domain/models/linsight_skill.py)
- [src/backend/bisheng/linsight/domain/schemas/skill_schema.py](src/backend/bisheng/linsight/domain/schemas/skill_schema.py)
- [src/backend/bisheng/linsight/domain/services/github_skill_fetcher.py](src/backend/bisheng/linsight/domain/services/github_skill_fetcher.py)
- [src/backend/bisheng/linsight/domain/services/skill_service.py](src/backend/bisheng/linsight/domain/services/skill_service.py)
- [src/backend/bisheng/linsight/domain/services/skill_store.py](src/backend/bisheng/linsight/domain/services/skill_store.py)
- [src/backend/bisheng/linsight/domain/services/workspace_backend.py](src/backend/bisheng/linsight/domain/services/workspace_backend.py)
- [src/backend/bisheng_langchain/gpts/load_tools.py](src/backend/bisheng_langchain/gpts/load_tools.py)
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py](src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py)
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py](src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py)
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py](src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py)
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/tool.py](src/backend/bisheng_langchain/gpts/tools/code_interpreter/tool.py)
- [src/backend/bisheng_langchain/gpts/tools/dalle_image_generator/tool.py](src/backend/bisheng_langchain/gpts/tools/dalle_image_generator/tool.py)
- [src/backend/bisheng_langchain/utils/azure_dalle_image_generator.py](src/backend/bisheng_langchain/utils/azure_dalle_image_generator.py)
- [src/backend/test/linsight/fixtures/skill_api_mock.json](src/backend/test/linsight/fixtures/skill_api_mock.json)
- [src/backend/test/linsight/test_code_interpreter_boundary_prompt.py](src/backend/test/linsight/test_code_interpreter_boundary_prompt.py)
- [src/backend/test/linsight/test_code_interpreter_output_path.py](src/backend/test/linsight/test_code_interpreter_output_path.py)
- [src/backend/test/linsight/test_code_interpreter_timeout.py](src/backend/test/linsight/test_code_interpreter_timeout.py)
- [src/backend/test/linsight/test_github_skill_import.py](src/backend/test/linsight/test_github_skill_import.py)
- [src/backend/test/linsight/test_skill_api.py](src/backend/test/linsight/test_skill_api.py)
- [src/backend/test/linsight/test_skill_dao.py](src/backend/test/linsight/test_skill_dao.py)
- [src/backend/test/linsight/test_skill_service.py](src/backend/test/linsight/test_skill_service.py)
- [src/backend/test/linsight/test_skill_store.py](src/backend/test/linsight/test_skill_store.py)
- [src/backend/test/linsight/test_workspace_backend.py](src/backend/test/linsight/test_workspace_backend.py)
- [src/backend/test/linsight/test_workspace_path_namespace.py](src/backend/test/linsight/test_workspace_path_namespace.py)
- [src/frontend/platform/public/locales/en-US/tool.json](src/frontend/platform/public/locales/en-US/tool.json)
- [src/frontend/platform/public/locales/ja/tool.json](src/frontend/platform/public/locales/ja/tool.json)
- [src/frontend/platform/public/locales/zh-Hans/tool.json](src/frontend/platform/public/locales/zh-Hans/tool.json)
- [src/frontend/platform/src/components/LinSight/ToolSelector.tsx](src/frontend/platform/src/components/LinSight/ToolSelector.tsx)
- [src/frontend/platform/src/components/LinSight/skill/SkillManagement.tsx](src/frontend/platform/src/components/LinSight/skill/SkillManagement.tsx)
- [src/frontend/platform/src/components/LinSight/skill/SkillUploadDialog.tsx](src/frontend/platform/src/components/LinSight/skill/SkillUploadDialog.tsx)
- [src/frontend/platform/src/components/LinSight/skill/skillErrors.ts](src/frontend/platform/src/components/LinSight/skill/skillErrors.ts)
- [src/frontend/platform/src/components/bs-comp/sheets/ToolsSheet.tsx](src/frontend/platform/src/components/bs-comp/sheets/ToolsSheet.tsx)
- [src/frontend/platform/src/controllers/API/assistant.ts](src/frontend/platform/src/controllers/API/assistant.ts)
- [src/frontend/platform/src/controllers/API/linsight.ts](src/frontend/platform/src/controllers/API/linsight.ts)
- [src/frontend/platform/src/controllers/API/tools.ts](src/frontend/platform/src/controllers/API/tools.ts)
- [src/frontend/platform/src/pages/BuildPage/bench/DialogueWork.tsx](src/frontend/platform/src/pages/BuildPage/bench/DialogueWork.tsx)
- [src/frontend/platform/src/pages/BuildPage/bench/FormInput.tsx](src/frontend/platform/src/pages/BuildPage/bench/FormInput.tsx)
- [src/frontend/platform/src/pages/BuildPage/bench/RecommendedAppsConfig.tsx](src/frontend/platform/src/pages/BuildPage/bench/RecommendedAppsConfig.tsx)
- [src/frontend/platform/src/pages/BuildPage/bench/ToggleSection.tsx](src/frontend/platform/src/pages/BuildPage/bench/ToggleSection.tsx)
- [src/frontend/platform/src/pages/BuildPage/bench/WebSearchConfig.tsx](src/frontend/platform/src/pages/BuildPage/bench/WebSearchConfig.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/FlowNode/component/ModelItem.tsx](src/frontend/platform/src/pages/BuildPage/flow/FlowNode/component/ModelItem.tsx)
- [src/frontend/platform/src/pages/BuildPage/flow/Sidebar.tsx](src/frontend/platform/src/pages/BuildPage/flow/Sidebar.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/EditMcp.tsx](src/frontend/platform/src/pages/BuildPage/tools/EditMcp.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/EditTool.tsx](src/frontend/platform/src/pages/BuildPage/tools/EditTool.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/ToolItem.tsx](src/frontend/platform/src/pages/BuildPage/tools/ToolItem.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/ToolSet.tsx](src/frontend/platform/src/pages/BuildPage/tools/ToolSet.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx](src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/index.tsx](src/frontend/platform/src/pages/BuildPage/tools/index.tsx)
- [src/frontend/platform/src/pages/BuildPage/tools/webSearchStore.ts](src/frontend/platform/src/pages/BuildPage/tools/webSearchStore.ts)

</details>



This page details the Linsight skill store and service, skill packaging, the tool selector UI, code interpreter executors, and web search tooling within the Bisheng platform. These components enable users to extend the capabilities of Linsight agents by providing custom tools and managing their lifecycle.

## Skill Store and Service

The Linsight skill store and service manage the creation, storage, retrieval, and lifecycle of custom skills. Skills are essentially encapsulated functionalities that Linsight agents can leverage to perform specific tasks.

### Skill Packaging

Skills are packaged as bundles, typically containing a `SKILL.md` file and other associated files. The `SKILL.md` file defines the skill's metadata, such as its name, display name, and description, and its core logic.

The `SkillService` [src/backend/bisheng/linsight/domain/services/skill_service.py:1-10]() is responsible for handling skill operations. When a skill is created or updated, it undergoes a validation chain [src/backend/bisheng/linsight/domain/services/skill_service.py:3-6]():
1.  **Size Gate**: Checks if the skill bundle size is within limits defined by `MAX_BUNDLE_SIZE` and `MAX_UNPACKED_SIZE` [src/backend/bisheng/linsight/domain/services/skill_store.py:43-44]().
2.  **Unpack/Parse**: The skill bundle (e.g., a `.zip` or `.skill` file) is unpacked, and the `SKILL.md` file is parsed to extract frontmatter and content [src/backend/bisheng/linsight/domain/services/skill_store.py:51-52]().
3.  **Frontmatter and Name Checks**: Validates the skill's name, display name, and description against defined constraints [src/backend/bisheng/linsight/domain/services/skill_store.py:45-47]().
4.  **Duplicate Checks**: Ensures no existing skill has the same name [src/backend/bisheng/linsight/domain/services/skill_service.py:200-201]().
5.  **Disk Bundle Write**: The skill files are written to the `SkillStore` [src/backend/bisheng/linsight/domain/services/skill_service.py:129-130](), which uses MinIO as its backend storage [src/backend/bisheng/linsight/domain/services/skill_store.py:10-11]().
6.  **DB Metadata**: Skill metadata is stored in the `linsight_skill` table via `LinsightSkillDao` [src/backend/bisheng/linsight/domain/models/linsight_skill.py:20-21]().
7.  **Durable F048 Protected-Owner Projection**: Permissions are set for the skill owner using the F048 ReBAC model [src/backend/bisheng/linsight/domain/services/skill_service.py:78-92]().

The `SkillStore` [src/backend/bisheng/linsight/domain/services/skill_store.py:10-11]() handles the physical storage of skill bundles. It uses MinIO to store skill files under a tenant-specific prefix (`linsight_skill/{tenant_id}/`).

### Skill Management API

The frontend interacts with the skill service through the `skillApi` [src/frontend/platform/src/controllers/API/linsight.ts:55-113](). This API provides endpoints for:
*   `getUploadLimit`: Retrieves the maximum allowed size for skill uploads [src/frontend/platform/src/controllers/API/linsight.ts:59-61]().
*   `getSkillList`: Fetches a paginated list of skills [src/frontend/platform/src/controllers/API/linsight.ts:63-65]().
*   `getSkillDetail`: Retrieves detailed information about a specific skill, including its preview and source text [src/frontend/platform/src/controllers/API/linsight.ts:67-69]().
*   `getSkillFile`: Reads the content of a specific file within a skill bundle [src/frontend/platform/src/controllers/API/linsight.ts:71-73]().
*   `createSkillForm`: Creates a new skill from a form submission [src/frontend/platform/src/controllers/API/linsight.ts:75-79]().
*   `createSkillUpload`: Uploads a skill bundle file [src/frontend/platform/src/controllers/API/linsight.ts:81-85]().
*   `importSkillFromGithub`: Imports a skill directly from a public GitHub repository [src/frontend/platform/src/controllers/API/linsight.ts:88-90]().
*   `updateSkillForm`: Updates an existing skill [src/frontend/platform/src/controllers/API/linsight.ts:92-96]().
*   `setSkillStatus`: Enables or disables a skill [src/frontend/platform/src/controllers/API/linsight.ts:98-100]().
*   `setSkillDefaultChecked`: Sets whether a skill is pre-selected in new conversations [src/frontend/platform/src/controllers/API/linsight.ts:102-104]().
*   `deleteSkill`: Deletes a skill [src/frontend/platform/src/controllers/API/linsight.ts:106-108]().
*   `slugify`: Generates a URL-friendly slug from a given text [src/frontend/platform/src/controllers/API/linsight.ts:110-112]().

### Skill Data Flow

```mermaid
graph TD
    UserFrontend[User Frontend] -->|1. Create/Update Skill (Form/Upload/GitHub)| SkillAPI[skillApi (src/frontend/platform/src/controllers/API/linsight.ts)]
    SkillAPI -->|2. HTTP POST/PUT/PATCH| FastAPI[FastAPI Backend (bisheng/linsight/api/endpoints/skill.py)]
    FastAPI -->|3. Call SkillService| SkillService[SkillService (bisheng/linsight/domain/services/skill_service.py)]
    SkillService -->|4. Validate & Process| SkillStore[SkillStore (bisheng/linsight/domain/services/skill_store.py)]
    SkillStore -->|5. Store/Retrieve Files| MinIO[MinIO Object Storage]
    SkillService -->|6. Store/Update Metadata| LinsightSkillDao[LinsightSkillDao (bisheng/linsight/domain/models/linsight_skill.py)]
    LinsightSkillDao --> MySQL[MySQL/Dameng Database]
    SkillService -->|7. Authorize Owner| F048[F048 ReBAC System]
    FastAPI -->|8. Return SkillDetail/PageData| UserFrontend
    UserFrontend -->|9. Display Skills| SkillManagement[SkillManagement Component (src/frontend/platform/src/components/LinSight/skill/SkillManagement.tsx)]

    subgraph Skill Creation/Update
        SkillAPI -- createSkillForm --> SkillService
        SkillAPI -- createSkillUpload --> SkillService
        SkillAPI -- importSkillFromGithub --> SkillService
        SkillAPI -- updateSkillForm --> SkillService
    end

    subgraph Skill Retrieval
        SkillAPI -- getSkillList --> SkillService
        SkillAPI -- getSkillDetail --> SkillService
        SkillAPI -- getSkillFile --> SkillService
    end

    subgraph Skill Packaging
        UserFrontend -- SkillUploadDialog --> SkillAPI
        SkillService -- unpack_zip_bytes --> SkillStore
        SkillService -- compose_skill_md --> SkillStore
        SkillService -- parse_skill_md --> SkillStore
    end
```
Sources:
- [src/backend/bisheng/linsight/domain/services/skill_service.py:1-10]()
- [src/backend/bisheng/linsight/domain/services/skill_service.py:3-6]()
- [src/backend/bisheng/linsight/domain/services/skill_store.py:43-44]()
- [src/backend/bisheng/linsight/domain/services/skill_store.py:51-52]()
- [src/backend/bisheng/linsight/domain/services/skill_store.py:45-47]()
- [src/backend/bisheng/linsight/domain/services/skill_service.py:200-201]()
- [src/backend/bisheng/linsight/domain/services/skill_service.py:129-130]()
- [src/backend/bisheng/linsight/domain/services/skill_store.py:10-11]()
- [src/backend/bisheng/linsight/domain/models/linsight_skill.py:20-21]()
- [src/backend/bisheng/linsight/domain/services/skill_service.py:78-92]()
- [src/frontend/platform/src/controllers/API/linsight.ts:55-113]()
- [src/frontend/platform/src/controllers/API/linsight.ts:59-61]()
- [src/frontend/platform/src/controllers/API/linsight.ts:63-65]()
- [src/frontend/platform/src/controllers/API/linsight.ts:67-69]()
- [src/frontend/platform/src/controllers/API/linsight.ts:71-73]()
- [src/frontend/platform/src/controllers/API/linsight.ts:75-79]()
- [src/frontend/platform/src/controllers/API/linsight.ts:81-85]()
- [src/frontend/platform/src/controllers/API/linsight.ts:88-90]()
- [src/frontend/platform/src/controllers/API/linsight.ts:92-96]()
- [src/frontend/platform/src/controllers/API/linsight.ts:98-100]()
- [src/frontend/platform/src/controllers/API/linsight.ts:102-104]()
- [src/frontend/platform/src/controllers/API/linsight.ts:106-108]()
- [src/frontend/platform/src/controllers/API/linsight.ts:110-112]()

## Tool Selector UI

The `ToolSelector` component [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:13-36]() provides a user interface for selecting and managing tools available to Linsight agents. This component is used in various parts of the platform, including the Linsight workbench and assistant configuration.

### Features

*   **Tool Listing**: Displays a categorized list of tools, including built-in, custom, and MCP (Multi-Cloud Platform) tools [src/frontend/platform/src/pages/BuildPage/tools/index.tsx:120-142]().
*   **Search and Filtering**: Allows users to search for tools by keyword [src/frontend/platform/src/frontend/platform/src/pages/BuildPage/tools/index.tsx:114-116]().
*   **Selection and Ordering**: Users can select tools and reorder them via drag-and-drop [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:6]().
*   **Tool Details**: Provides tool descriptions and configuration options.
*   **Dynamic Sizing**: Adjusts its height dynamically based on content and window size [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:46-59]().
*   **Scrolling to Selected Tool**: When a tool is clicked in the "Selected Tools" panel, the selector automatically opens to the correct category and scrolls to the tool's position [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:83-109]().

### Tool Categories

Tools are broadly categorized into:
*   **Built-in Tools**: Core functionalities provided by the platform (e.g., `Dalle3绘画`, `Bing web搜索`, `代码执行器`) [src/frontend/platform/src/pages/BuildPage/tools/index.tsx:23-26]().
*   **Custom Tools**: User-defined tools, often created via OpenAPI specifications.
*   **MCP Tools**: Tools integrated from Multi-Cloud Platforms.

### Tool Selector UI Flow

```mermaid
graph TD
    User[User Interaction] -->|1. Open Tool Selector| ToolSelectorComponent[ToolSelector (src/frontend/platform/src/components/LinSight/ToolSelector.tsx)]
    ToolSelectorComponent -->|2. Fetch Tools Data| getToolsApi[getToolsApi (src/frontend/platform/src/controllers/API/tools.ts)]
    getToolsApi -->|3. Return Tools Data| ToolSelectorComponent
    ToolSelectorComponent -->|4. Render Categorized Tools| ToolCategories[Built-in, Custom, MCP]
    ToolCategories -->|5. Search/Filter| SearchInput[SearchInput (src/frontend/platform/src/components/bs-ui/input.tsx)]
    ToolCategories -->|6. Select/Deselect Tool| ToggleTool[toggleTool prop]
    ToolCategories -->|7. Reorder Tools| DragDropContext[DragDropContext (src/frontend/platform/src/components/LinSight/ToolSelector.tsx)]
    ToolSelectorComponent -->|8. Display Selected Tools| SelectedToolsPanel[Selected Tools Panel]
    SelectedToolsPanel -->|9. Click Selected Tool| HandleSelectedToolClick[handleSelectedToolClick (src/frontend/platform/src/components/LinSight/ToolSelector.tsx)]
    HandleSelectedToolClick -->|10. Set Active Tab & Scroll| ToolSelectorComponent
```
Sources:
- [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:13-36]()
- [src/frontend/platform/src/pages/BuildPage/tools/index.tsx:120-142]()
- [src/frontend/platform/src/frontend/platform/src/pages/BuildPage/tools/index.tsx:114-116]()
- [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:6]()
- [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:46-59]()
- [src/frontend/platform/src/components/LinSight/ToolSelector.tsx:83-109]()
- [src/frontend/platform/src/pages/BuildPage/tools/index.tsx:23-26]()

## Code Interpreter Executors

Linsight agents can execute code using specialized code interpreters. The platform supports two primary executors: `LocalExecutor` and `E2bCodeExecutor`. Both executors adhere to a common `BaseExecutor` interface [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:3-4](), ensuring consistent behavior and output handling.

### BaseExecutor

The `BaseExecutor` [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:3-4]() defines the fundamental contract for code execution. Key aspects include:
*   **Execution Boundary Rules**: Strict rules are enforced to prevent code from accessing sensitive system resources or files outside the designated workspace [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:100-109]().
*   **Workspace Management**: Defines `output/` for deliverables and `scratch/` for intermediate files within the working directory [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:115-116]().
*   **Path Namespace Rules**: Guides the model on how to correctly reference files within the workspace, distinguishing between absolute and relative paths [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:119]().
*   **Absolute Path Detection**: Identifies attempts to write to absolute paths like `/output/...` or `/scratch/...` and appends corrective notices to the output [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:19-36]().
*   **Workspace Escape Detection**: Rejects runs that attempt to access host directories (`/root`, `/etc`, etc.) or expand user home directories (`~`) [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:69-89]().

### LocalExecutor

The `LocalExecutor` [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:72-76]() executes Python code in a native environment, typically a subprocess on the backend host.
*   **Environment**: Runs code in a local Python environment with pre-installed libraries like pandas, numpy, matplotlib, etc. [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:61-68]().
*   **File Handling**: Emphasizes writing final deliverables to `output/` and intermediate files to `scratch/` using relative paths [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:50-55]().
*   **Language Inference**: Can infer the language of a code block (e.g., Python, shell) [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:81-95]().
*   **Matplotlib Font Injection**: Automatically inserts code to set Chinese fonts for matplotlib plots if the library is imported [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:98-114]().
*   **Code Extraction**: Extracts code blocks from text, supporting both multi-line and single-line code [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:117-153]().

### E2bCodeExecutor

The `E2bCodeExecutor` [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:49-59]() executes code within an E2B sandbox environment, providing enhanced isolation and security.
*   **Sandbox Environment**: Utilizes `e2b.sandbox.Sandbox` for isolated code execution [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:111-113]().
*   **Workspace Integration**: Mediates file transfer between the Linsight workspace (MinIO) and the E2B sandbox. Files are copied in before execution and new files are copied out afterward [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:137-147]().
*   **Copy-in/Copy-out Thresholds**: Defines `SIZE_AUTOPUSH` and `SIZE_INLINE` to manage the automatic transfer and inlining of files based on their size [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:25-27]().
*   **Log Clipping**: Caps the size of stdout/stderr logs to prevent excessive output from overwhelming the model context [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:32-46]().

### Code Interpreter Execution Flow

```mermaid
graph TD
    Agent[Linsight Agent] -->|1. Request Code Execution| CodeInterpreterTool[CodeInterpreterTool (bisheng_langchain/gpts/tools/code_interpreter/tool.py)]
    CodeInterpreterTool -->|2. Select Executor (local/e2b)| LoadTools[load_tools (bisheng_langchain/gpts/load_tools.py)]
    LoadTools --> LocalExecutor[LocalExecutor (bisheng_langchain/gpts/tools/code_interpreter/local_executor.py)]
    LoadTools --> E2bCodeExecutor[E2bCodeExecutor (bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py)]

    subgraph LocalExecutor Flow
        LocalExecutor -->|3a. Prepare Environment| TempDir[Temporary Directory]
        LocalExecutor -->|4a. Execute Code (subprocess)| Subprocess[Python Subprocess]
        Subprocess -->|5a. Capture Output/Errors| StdoutStderr[stdout/stderr]
        LocalExecutor -->|6a. Detect Absolute Paths| AbsolutePathAdvisory[absolute_path_advisory (base_executor.py)]
        LocalExecutor -->|7a. Return Results| Agent
    end

    subgraph E2bCodeExecutor Flow
        E2bCodeExecutor -->|3b. Initialize Sandbox| E2bSandbox[E2b Sandbox]
        E2bCodeExecutor -->|4b. Copy-in Files| WorkspaceBackend[WorkspaceBackend (bisheng/linsight/domain/services/workspace_backend.py)]
        WorkspaceBackend --> MinIO[MinIO Object Storage]
        E2bSandbox -->|5b. Execute Code| E2bRunCode[sandbox.run_code]
        E2bRunCode -->|6b. Capture Output/Errors| E2bLogs[logs.stdout/stderr]
        E2bCodeExecutor -->|7b. Copy-out New Files| WorkspaceBackend
        E2bCodeExecutor -->|8b. Return Results| Agent
    end
```
Sources:
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:3-4]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:100-109]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:115-116]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:119]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:19-36]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/base_executor.py:69-89]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:72-76]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:61-68]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:50-55]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:81-95]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:98-114]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/local_executor.py:117-153]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:49-59]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:111-113]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:137-147]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:25-27]()
- [src/backend/bisheng_langchain/gpts/tools/code_interpreter/e2b_executor.py:32-46]()

## Web Search Tooling

The platform integrates various web search providers to enable Linsight agents to access real-time information. The `WebSearchForm` [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:50-56]() component in the frontend allows users to configure and manage these search tools.

### Supported Search Providers

The `WebSearchForm` supports configuration for several web search providers, each with its own set of parameters (e.g., API keys, base URLs) [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:13-42]():
*   **Bing**: Requires an API key and base URL.
*   **Bocha**: Requires an API key.
*   **Jina**: Requires an API key.
*   **Serp**: Requires an API key and an engine (e.g., 'baidu').
*   **Tavily**: Requires an API key.
*   **Cloudsway**: Requires an API key and an endpoint.
*   **SearXNG**: Requires a server URL.

### Configuration and Management

*   **Initialization**: The form initializes its state either by fetching existing configurations from the API (`getToolsApi`) or by using provided `formData` [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:67-114]().
*   **Dynamic Fields**: The input fields dynamically change based on the selected search provider [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:142-145]().
*   **Validation**: Each provider has specific validation rules for its parameters [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:116-140]().
*   **Submission**: When submitted, the form validates the inputs and then calls `updateToolApi` to persist the configuration [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:163-198]().

### Backend Integration

On the backend, the `_get_web_search` function in `load_tools` [src/backend/bisheng_langchain/gpts/load_tools.py:67-71]() is responsible for initializing the correct `WebSearchTool` based on the configured type and parameters. It uses `SearchTool.init_search_tool` to create an instance of the specific search provider's API wrapper.

```mermaid
graph TD
    UserFrontend[User Frontend] -->|1. Open Web Search Config| WebSearchForm[WebSearchForm (src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx)]
    WebSearchForm -->|2. Fetch/Load Config| getToolsApi[getToolsApi (src/frontend/platform/src/controllers/API/tools.ts)]
    getToolsApi -->|3. Return Web Search Tool Config| WebSearchForm
    WebSearchForm -->|4. User Selects Provider & Enters Params| SelectedProvider[Bing, Bocha, Jina, etc.]
    WebSearchForm -->|5. Validate Inputs| ValidationRules[validationRules (src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx)]
    WebSearchForm -->|6. Submit Configuration| updateToolApi[updateToolApi (src/frontend/platform/src/controllers/API/tools.ts)]
    updateToolApi -->|7. Persist Config| FastAPI[FastAPI Backend]
    FastAPI -->|8. Store in DB| MySQL[MySQL/Dameng Database]

    subgraph Agent Execution
        LinsightAgent[Linsight Agent] -->|9. Requires Web Search| LoadTools[load_tools (bisheng_langchain/gpts/load_tools.py)]
        LoadTools -->|_get_web_search| WebSearchTool[WebSearchTool (bisheng_langchain/gpts/tools/web_search/tool.py)]
        WebSearchTool -->|10. Initialize Specific Search Tool| SearchToolInit[SearchTool.init_search_tool]
        SearchToolInit -->|11. Execute Search Query| ExternalSearchAPI[Bing, Serp, etc. API]
        ExternalSearchAPI -->|12. Return Results| LinsightAgent
    end
```
Sources:
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:50-56]()
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:13-42]()
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:67-114]()
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:142-145]()
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:116-140]()
- [src/frontend/platform/src/pages/BuildPage/tools/builtInTool/WebSearchFrom.tsx:163-198]()
- [src/backend/bisheng_langchain/gpts/load_tools.py:67-71]()

---

