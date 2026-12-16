<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page Built-in File System Tools · fetched 2026-11-19 -->

# Built-in File System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/acp-integration/service/filesystem.test.ts](packages/cli/src/acp-integration/service/filesystem.test.ts)
- [packages/cli/src/acp-integration/service/filesystem.ts](packages/cli/src/acp-integration/service/filesystem.ts)
- [packages/core/scripts/postinstall.js](packages/core/scripts/postinstall.js)
- [packages/core/src/services/fileSystemService.test.ts](packages/core/src/services/fileSystemService.test.ts)
- [packages/core/src/services/fileSystemService.ts](packages/core/src/services/fileSystemService.ts)
- [packages/core/src/tools/edit.test.ts](packages/core/src/tools/edit.test.ts)
- [packages/core/src/tools/edit.ts](packages/core/src/tools/edit.ts)
- [packages/core/src/tools/glob.test.ts](packages/core/src/tools/glob.test.ts)
- [packages/core/src/tools/glob.ts](packages/core/src/tools/glob.ts)
- [packages/core/src/tools/grep.test.ts](packages/core/src/tools/grep.test.ts)
- [packages/core/src/tools/grep.ts](packages/core/src/tools/grep.ts)
- [packages/core/src/tools/ls.test.ts](packages/core/src/tools/ls.test.ts)
- [packages/core/src/tools/ls.ts](packages/core/src/tools/ls.ts)
- [packages/core/src/tools/read-file.test.ts](packages/core/src/tools/read-file.test.ts)
- [packages/core/src/tools/read-file.ts](packages/core/src/tools/read-file.ts)
- [packages/core/src/tools/ripGrep.test.ts](packages/core/src/tools/ripGrep.test.ts)
- [packages/core/src/tools/ripGrep.ts](packages/core/src/tools/ripGrep.ts)
- [packages/core/src/tools/write-file.test.ts](packages/core/src/tools/write-file.test.ts)
- [packages/core/src/tools/write-file.ts](packages/core/src/tools/write-file.ts)
- [packages/core/src/utils/fileUtils.test.ts](packages/core/src/utils/fileUtils.test.ts)
- [packages/core/src/utils/fileUtils.ts](packages/core/src/utils/fileUtils.ts)
- [packages/core/src/utils/ripgrepUtils.test.ts](packages/core/src/utils/ripgrepUtils.test.ts)
- [packages/core/src/utils/ripgrepUtils.ts](packages/core/src/utils/ripgrepUtils.ts)

</details>



This page documents the built-in file system tools available to the agent: `EditTool`, `WriteFileTool`, `ReadFileTool`, `ReadManyFilesTool`, `GlobTool`, `GrepTool` (with `ripGrep`), and `LsTool`. These tools reside in `packages/core/src/tools/` and are the primary means by which the agent reads and modifies files on disk.

For how tools are registered with the agent and exposed to the LLM, see the Tool System Architecture page [4.5](). For how the scheduler handles confirmation dialogs before execution, see Tool Execution and Scheduling [4.5.4](). For the Shell tool, see [4.5.2]().

---

## Tool Overview

| Tool | Kind | Class | Source file | Requires Confirmation |
|---|---|---|---|---|
| `edit` | `Kind.Edit` | `EditTool` | `tools/edit.ts` | Yes (unless `AUTO_EDIT` or `YOLO`) |
| `write_file` | `Kind.Edit` | `WriteFileTool` | `tools/write-file.ts` | Yes (unless `AUTO_EDIT` or `YOLO`) |
| `read_file` | `Kind.Read` | `ReadFileTool` | `tools/read-file.ts` | No (if within workspace) |
| `read_many_files` | `Kind.Read` | `ReadManyFilesTool` | `tools/read-many-files.ts` | No (if within workspace) |
| `glob` | `Kind.Search` | `GlobTool` | `tools/glob.ts` | No (if within workspace) |
| `grep` | `Kind.Search` | `GrepTool` | `tools/grep.ts` | No (if within workspace) |
| `rip_grep` | `Kind.Search` | `RipGrepTool` | `tools/ripGrep.ts` | No (if within workspace) |
| `ls` | `Kind.Search` | `LsTool` | `tools/ls.ts` | No (if within workspace) |

Sources: [packages/core/src/tools/edit.ts:512-518](), [packages/core/src/tools/write-file.ts:375-381](), [packages/core/src/tools/read-file.ts:207-213](), [packages/core/src/tools/glob.ts:241-247](), [packages/core/src/tools/grep.ts:431-437](), [packages/core/src/tools/ripGrep.ts](), [packages/core/src/tools/ls.ts]()

---

## Class Hierarchy and Shared Patterns

**Diagram: Tool Class Hierarchy (Natural Language to Code Entity Space)**

```mermaid
classDiagram
    class "BaseDeclarativeTool" as BDT {
        +validateToolParams(params)
        +build(params) ToolInvocation
        #validateToolParamValues(params) string|null
        #createInvocation(params) ToolInvocation
    }
    class "ModifiableDeclarativeTool" as MDT {
        <<interface>>
        +getModifyContext(signal) ModifyContext
    }
    class "ToolInvocation" as TI {
        <<interface>>
        +shouldConfirmExecute(signal)
        +execute(signal) ToolResult
        +getDescription() string
        +toolLocations() ToolLocation[]
    }
    class "BaseToolInvocation" as BTI {
        +params
        +shouldConfirmExecute(signal) false
    }

    BDT <|-- EditTool
    BDT <|-- WriteFileTool
    BDT <|-- ReadFileTool
    BDT <|-- GlobTool
    BDT <|-- GrepTool
    BDT <|-- RipGrepTool
    BDT <|-- LsTool
    MDT <|.. EditTool
    MDT <|.. WriteFileTool
    TI <|.. EditToolInvocation
    TI <|.. WriteFileToolInvocation
    BTI <|-- ReadFileToolInvocation
    BTI <|-- GlobToolInvocation
    BTI <|-- GrepToolInvocation
```

Sources: [packages/core/src/tools/edit.ts:485-608](), [packages/core/src/tools/write-file.ts:372-483](), [packages/core/src/tools/read-file.ts:63-202](), [packages/core/src/tools/glob.ts:85-233](), [packages/core/src/tools/grep.ts:70-450](), [packages/core/src/tools/ripGrep.ts](), [packages/core/src/tools/ls.ts]()

### Common Validation Pattern

Every tool enforces **workspace boundary** constraints in `validateToolParamValues`. The guard differs slightly per tool:

| Tool | Boundary check |
|---|---|
| `EditTool` | `workspaceContext.isPathWithinWorkspace(file_path)` [packages/core/src/tools/edit.ts:543-545]() |
| `WriteFileTool` | `workspaceContext.isPathWithinWorkspace(file_path)` + directory check [packages/core/src/tools/write-file.ts:411-426]() |
| `ReadFileTool` | workspace OR project temp dir OR user skills dir OR OS temp dir [packages/core/src/tools/read-file.ts:101-126]() |
| `GlobTool` | `resolveAndValidatePath(config, path)` [packages/core/src/tools/glob.ts:189-193]() |
| `GrepTool` | `resolveAndValidatePath(config, path)` + regex validity [packages/core/src/tools/grep.ts:544-570]() |
| `LsTool` | `resolveAndValidatePath(config, path)` [packages/core/src/tools/ls.ts]() |

All paths must be **absolute**. Relative paths are rejected with a clear error before the invocation is created. `BaseDeclarativeTool.build()` calls `validateToolParamValues` and throws immediately if validation fails, so bad parameters never reach `execute()`.

Sources: [packages/core/src/tools/edit.ts:540-558](), [packages/core/src/tools/write-file.ts:404-439](), [packages/core/src/tools/read-file.ts:174-219](), [packages/core/src/tools/glob.ts:268-289](), [packages/core/src/tools/grep.ts:531-590](), [packages/core/src/tools/ls.ts]()

### Telemetry

All write tools (`EditTool`, `WriteFileTool`) and `ReadFileTool` call `logFileOperation` after execution, emitting a `FileOperationEvent` that carries:

- Tool name (`EditTool.Name`, etc.)
- `FileOperation` enum value: `READ`, `WRITE`, or `DELETE`
- Line count of the written/read content
- MIME type, file extension, and programming language (from `getSpecificMimeType` and `getProgrammingLanguage`)

Sources: [packages/core/src/tools/edit.ts:418-437](), [packages/core/src/tools/write-file.ts:296-313](), [packages/core/src/tools/read-file.ts:185-195]()

---

## EditTool

`EditTool` performs targeted text replacement inside a file. It can also create a new file when `old_string` is empty and the target path does not exist.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file_path` | `string` | Yes | Absolute path to the target file |
| `old_string` | `string` | Yes | Exact literal text to replace (empty = create new file) |
| `new_string` | `string` | Yes | Exact literal text to write in its place |
| `replace_all` | `boolean` | No | Replace all occurrences instead of requiring a unique match (default `false`) |
| `modified_by_user` | `boolean` | No | Set by the scheduler if the user edited the proposed diff |
| `ai_proposed_content` | `string` | No | Original AI-proposed content for diff-stat calculation |

Sources: [packages/core/src/tools/edit.ts:84-114]()

### Execution Flow

**Diagram: EditTool Execution Flow**

```mermaid
flowchart TD
    A["build(params)"] --> B["validateToolParamValues()"]
    B --> |"invalid"| ERR1["throw Error"]
    B --> |"valid"| C["EditToolInvocation created"]

    C --> D["shouldConfirmExecute(signal)"]
    D --> E{"ApprovalMode == AUTO_EDIT?"}
    E --> |"yes"| F["return false (skip confirm)"]
    E --> |"no"| G["calculateEdit(params)"]
    G --> H{"editData.error?"}
    H --> |"yes"| F
    H --> |"no"| I["Diff.createPatch()"]
    I --> J{"IdeMode && isDiffingEnabled?"}
    J --> |"yes"| K["ideClient.openDiff()"]
    J --> |"no"| L["return ToolEditConfirmationDetails"]
    K --> L

    C --> M["execute(signal)"]
    M --> G2["calculateEdit(params)"]
    G2 --> N{"error?"}
    N --> |"yes"| O["return error ToolResult"]
    N --> |"no"| P["ensureParentDirectoriesExist()"]
    P --> Q["fileSystemService.writeTextFile()"]
    Q --> R["logFileOperation()"]
    R --> S["return success ToolResult with FileDiff"]
```

Sources: [packages/core/src/tools/edit.ts:248-313](), [packages/core/src/tools/edit.ts:342-469]()

### `calculateEdit` Logic

`calculateEdit` is a private method called both by `shouldConfirmExecute` (for diff preview) and `execute` (for actual write). It:

1. **Prior-read enforcement**: Checks `checkPriorRead` to ensure the model has seen the file before editing [packages/core/src/tools/edit.ts:172-194]().
2. Reads current file content via `fileSystemService.readTextFile()` [packages/core/src/tools/edit.ts:197-199]().
3. Normalizes line endings to LF (`\r\n` → `\n`) [packages/core/src/tools/edit.ts:211]().
4. Calls `normalizeEditStrings` to align whitespace between `old_string` and file content [packages/core/src/tools/edit.ts:223-227]().
5. Counts occurrences with `countOccurrences` [packages/core/src/tools/edit.ts:248]().
6. Calls `maybeAugmentOldStringForDeletion` to expand context for line deletions [packages/core/src/tools/edit.ts:242-246]().
7. Returns a `CalculatedEdit` struct: `{ currentContent, newContent, occurrences, error, isNewFile, encoding, bom, lineEnding }` [packages/core/src/tools/edit.ts:116-128]().

The final replacement uses `applyReplacement` → `safeLiteralReplace`, which prevents JavaScript's `String.replace` from interpreting `$`-sequences in `new_string` as special tokens (e.g. `$&`, `$'`, `$1`) [packages/core/src/tools/edit.ts:78]().

Sources: [packages/core/src/tools/edit.ts:116-248]()

### Error Types

| Error | `ToolErrorType` | Condition |
|---|---|---|
| File not found | `FILE_NOT_FOUND` | File missing and `old_string` is not empty [packages/core/src/tools/edit.ts:236-240]() |
| Create existing | `ATTEMPT_TO_CREATE_EXISTING_FILE` | `old_string` is empty but file already exists [packages/core/src/tools/edit.ts:251-255]() |
| No occurrence | `EDIT_NO_OCCURRENCE_FOUND` | `old_string` not found in file [packages/core/src/tools/edit.ts:257-261]() |
| Multiple occurrences | `EDIT_EXPECTED_OCCURRENCE_MISMATCH` | `old_string` matches > 1 location and `replace_all` is false [packages/core/src/tools/edit.ts:263-267]() |
| No change | `EDIT_NO_CHANGE` | Resulting content is identical to current [packages/core/src/tools/edit.ts:269-273]() |
| Prior read required | `EDIT_REQUIRES_PRIOR_READ` | Model attempts to edit file it hasn't read [packages/core/src/tools/edit.ts:184-186]() |

Sources: [packages/core/src/tools/edit.ts:184-273]()

### BOM and Encoding

When creating a **new file**, `EditTool` checks `config.getDefaultFileEncoding()`:
- If `FileEncoding.UTF8_BOM`, the file is written with a UTF-8 BOM prefix [packages/core/src/tools/edit.ts:417-429]().
- Otherwise, no BOM is added.

When editing an **existing file**, the `detectedEncoding` and `bom` flag are preserved from the initial read [packages/core/src/tools/edit.ts:201-210]().

Sources: [packages/core/src/tools/edit.ts:201-229](), [packages/core/src/tools/edit.ts:417-429]()

### Modifiable Tool Interface

`EditTool` implements `ModifiableDeclarativeTool<EditToolParams>`. This allows the UI to let a user modify the proposed content inline before confirming. The `getModifyContext()` method returns a `ModifyContext` with:

- `getFilePath` — returns `params.file_path` [packages/core/src/tools/edit.ts:570]()
- `getCurrentContent` — reads the existing file content [packages/core/src/tools/edit.ts:572-574]()
- `getProposedContent` — applies the replacement to compute the would-be content [packages/core/src/tools/edit.ts:575-585]()
- `createUpdatedParams` — rebuilds params with `old_string = oldContent`, `new_string = modifiedContent`, and `modified_by_user = true` [packages/core/src/tools/edit.ts:586-606]()

Sources: [packages/core/src/tools/edit.ts:566-607]()

---

## WriteFileTool

`WriteFileTool` overwrites an entire file with a new `content` string. Unlike `EditTool`, it does not perform a search-and-replace; it replaces the whole file.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file_path` | `string` | Yes | Absolute path to the target file |
| `content` | `string` | Yes | Complete content to write |
| `modified_by_user` | `boolean` | No | Set by the scheduler if the user edited content |
| `ai_proposed_content` | `string` | No | Original AI content for diff-stat calculation |

Sources: [packages/core/src/tools/write-file.ts:60-80]()

### Key Behaviors

- **Prior-read enforcement**: `checkPriorRead` is called before computing diffs or executing writes to prevent clobbering bytes the model hasn't seen [packages/core/src/tools/write-file.ts:153-165]().
- Creates parent directories if they don't exist (`fs.mkdirSync` with `recursive: true`) [packages/core/src/tools/write-file.ts:258]().
- Detects BOM on existing files and preserves it [packages/core/src/tools/write-file.ts:224-230]().
- Computes a unified diff (`Diff.createPatch`) for display in the confirmation dialog [packages/core/src/tools/write-file.ts:182-189]().
- `getCorrectedFileContent(config, filePath, proposedContent)` is an exported helper that reads the current file content, returning `{ originalContent, correctedContent, fileExists, error? }` [packages/core/src/tools/write-file.ts:485-535]().

Sources: [packages/core/src/tools/write-file.ts:78-110](), [packages/core/src/tools/write-file.ts:200-257]()

---

## ReadFileTool

`ReadFileTool` reads a single file and returns its content to the LLM. It is read-only and never requests user confirmation for workspace files.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `file_path` | `string` | Yes | Absolute path to the file |
| `offset` | `number` | No | 0-based line number to start reading from |
| `limit` | `number` | No | Maximum number of lines to read |
| `pages` | `string` | No | Page range for PDF extraction (e.g. "1-5") |

Sources: [packages/core/src/tools/read-file.ts:39-61]()

### Supported File Types and Behavior

The core logic is in `processSingleFileContent` in `packages/core/src/utils/fileUtils.ts`:

| File type | Handling |
|---|---|
| Text (`.ts`, `.py`, `.md`, etc.) | Read with BOM-aware `readFileWithEncodingInfo()`, apply line/char truncation |
| Image (PNG, JPG, GIF, WEBP, BMP) | Returned as `inlineData` Part (base64-encoded) |
| PDF | Text extraction via `extractPDFText` or `inlineData` Part |
| Audio / Video | Returned as `inlineData` Part |

Sources: [packages/core/src/utils/fileUtils.ts:313-511](), [packages/core/src/tools/read-file.ts:128-146]()

### Text Truncation

For text files, limits are applied:

1. **Line limit** (`config.getTruncateToolOutputLines()`): Only lines `[offset, offset+limit)` are selected [packages/core/src/utils/fileUtils.ts:386-461]().
2. **Character limit** (`config.getTruncateToolOutputThreshold()`): If the text exceeds the character budget, it is truncated [packages/core/src/tools/read-file.ts:149-152]().

Sources: [packages/core/src/utils/fileUtils.ts:386-461](), [packages/core/src/tools/read-file.ts:149-152]()

### Path Validation Exceptions

`ReadFileTool` accepts a path if it is within **any** of:
- The workspace directories (`workspaceContext.isPathWithinWorkspace`)
- The project temp directory (`config.storage.getProjectTempDir()`)
- The global temp directory (`Storage.getGlobalTempDir()`)
- The OS temp directory (`os.tmpdir()`)
- The user skills directory (`config.storage.getUserSkillsDirs()`)
- The user extensions directory (`Storage.getUserExtensionsDir()`)
- Managed auto-memory paths (`isAnyAutoMemPath`)

Sources: [packages/core/src/tools/read-file.ts:101-126]()

### BOM-Aware Text Reading

`decodeBufferWithEncodingInfo` in `fileUtils.ts` detects Unicode BOMs:

| BOM bytes | Encoding |
|---|---|
| `EF BB BF` | UTF-8 [packages/core/src/utils/fileUtils.ts:77-78]() |
| `FF FE` | UTF-16 LE [packages/core/src/utils/fileUtils.ts:84-88]() |
| `FE FF` | UTF-16 BE [packages/core/src/utils/fileUtils.ts:91-93]() |
| `FF FE 00 00` | UTF-32 LE [packages/core/src/utils/fileUtils.ts:57-63]() |
| `00 00 FE FF` | UTF-32 BE [packages/core/src/utils/fileUtils.ts:66-72]() |

Sources: [packages/core/src/utils/fileUtils.ts:168-209]()

---

## ReadManyFilesTool

`ReadManyFilesTool` accepts a list of file paths and returns the content of each in a single call. It reuses `processSingleFileContent` internally, applying the same file type detection, size limits, and truncation logic as `ReadFileTool`.

Sources: [packages/core/src/utils/readManyFiles.ts:1-160]()

---

## GlobTool

`GlobTool` finds files by glob pattern.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `pattern` | `string` | Yes | Glob pattern (e.g. `**/*.ts`) |
| `path` | `string` | No | Directory to search in (defaults to workspace) |

Sources: [packages/core/src/tools/glob.ts:73-83]()

### Execution Details

1. Resolves search directory via `resolveAndValidatePath(config, params.path)` [packages/core/src/tools/glob.ts:189-193]().
2. Calls `glob(pattern, { cwd, nodir: true, stat: true, nocase: true, dot: true })` [packages/core/src/tools/glob.ts:140-149]().
3. Filters results via `fileService.filterFilesWithReport()` to respect `.gitignore` and `.qwenignore` [packages/core/src/tools/glob.ts:160-163]().
4. Sorts results via `sortFileEntries()`: files modified within a recency threshold appear first [packages/core/src/tools/glob.ts:41-64]().
5. Truncates to **100 files** maximum [packages/core/src/tools/glob.ts:32]().

Sources: [packages/core/src/tools/glob.ts:129-181]()

---

## GrepTool and ripGrep

`GrepTool` searches file contents for a regular expression pattern. It uses a **three-strategy cascade** for performance, interacting with system grep tools and `ripGrep`.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `pattern` | `string` | Yes | Regular expression pattern |
| `path` | `string` | No | Directory to search in |
| `glob` | `string` | No | Glob filter to restrict files |
| `limit` | `number` | No | Max matching lines to return |

Sources: [packages/core/src/tools/grep.ts:38-58]()

### Search Strategy Cascade

**Diagram: GrepTool Search Strategy**

```mermaid
flowchart TD
    A["performGrepSearch()"] --> B{"isGitRepository() &&\nisCommandAvailable('git')"}
    B --> |"yes"| C["spawn git grep -n -E --ignore-case"]
    C --> D{"exit code?"}
    D --> |"0 = matches"| E["parseGrepOutput()"]
    D --> |"1 = no matches"| F["return []"]
    D --> |"other = error"| G["fallback"]

    B --> |"no"| G
    G --> H{"isCommandAvailable('grep')"}
    H --> |"yes"| I["spawn grep -r -n -H -E"]
    I --> J{"exit code?"}
    J --> |"0 = matches"| E
    J --> |"1 = no matches"| F
    J --> |"other"| K["JS fallback"]
    H --> |"no"| K

    K --> L["globStream() + file reads\n(JS implementation)"]
    L --> E
    E --> M["GrepMatch[]"]
```

Sources: [packages/core/src/tools/grep.ts:278-450](), [packages/core/src/tools/ripGrep.ts]()

### Output Format and Truncation

Results are grouped by file [packages/core/src/tools/grep.ts:197-210]().

Two truncation limits apply:
1. **Line limit**: `Math.min(config.getTruncateToolOutputLines(), params.limit ?? Infinity)` [packages/core/src/tools/grep.ts:178-181]().
2. **Character limit**: `config.getTruncateToolOutputThreshold()` [packages/core/src/tools/grep.ts:177]().

Sources: [packages/core/src/tools/grep.ts:177-210]()

---

## LS Tool

`LsTool` provides directory listing functionality for exploring directory structures within workspace boundaries.

### Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | `string` | No | Absolute or relative directory path to list (defaults to workspace root) |

Sources: [packages/core/src/tools/ls.ts]()

---

## At Command Integration

The `@` file reference syntax in the UI leverages the `read_many_files` tool logic to inject file content directly into the prompt before it reaches the LLM.

**Diagram: At Command Processing**

```mermaid
sequenceDiagram
    participant UI as "InputPrompt"
    participant Processor as "atCommandProcessor"
    participant Discovery as "FileDiscoveryService"
    participant FS as "StandardFileSystemService"

    UI->>Processor: handleAtCommand("@src/main.ts")
    Processor->>Discovery: isPathWithinWorkspace("src/main.ts")
    Processor->>Discovery: shouldIgnoreFile("src/main.ts")
    alt "not ignored"
        Processor->>FS: readTextFile("src/main.ts")
        FS-->>Processor: content
        Processor-->>UI: PartListUnion (query + file content)
    else "ignored"
        Processor-->>UI: query only (debug message)
    end
```

Sources: [packages/cli/src/ui/hooks/atCommandProcessor.ts:129-240](), [packages/cli/src/ui/hooks/atCommandProcessor.ts:41-118]()

---

## Diff Confirmation Flow (EditTool and WriteFileTool)

**Diagram: Confirmation Flow for Mutating File Tools**

```mermaid
sequenceDiagram
    participant Scheduler as "CoreToolScheduler"
    participant Tool as "EditToolInvocation |\nWriteFileToolInvocation"
    participant Config as "Config"
    participant IDE as "IdeClient"
    participant User as "User (UI)"

    Scheduler->>Tool: "shouldConfirmExecute(signal)"
    Tool->>Config: "getApprovalMode()"
    alt "ApprovalMode.AUTO_EDIT or YOLO"
        Tool-->>Scheduler: "false (skip)"
    else "needs confirmation"
        Tool->>Tool: "calculateEdit() or getCorrectedFileContent()"
        Tool->>Tool: "Diff.createPatch()"
        Tool->>IDE: "getInstance()"
        alt "getIdeMode() && isDiffingEnabled()"
            Tool->>IDE: "openDiff(filePath, newContent)"
            IDE-->>Tool: "Promise<DiffUpdateResult>"
        end
        Tool-->>Scheduler: "ToolEditConfirmationDetails"
        Scheduler->>User: "show diff + confirm dialog"
        User-->>Scheduler: "ToolConfirmationOutcome"
        alt "ProceedAlways"
            Scheduler->>Config: "setApprovalMode(AUTO_EDIT)"
        end
        alt "IDE accepted with content"
            Scheduler->>Tool: "update params with IDE content"
        end
    end
    Scheduler->>Tool: "execute(signal)"
```

Sources: [packages/core/src/tools/edit.ts:248-313](), [packages/core/src/tools/write-file.ts:118-166]()

---

