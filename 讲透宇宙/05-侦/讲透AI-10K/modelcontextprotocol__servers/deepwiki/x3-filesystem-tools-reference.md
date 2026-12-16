<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Filesystem Tools Reference · fetched 2026-11-19 -->

# Filesystem Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filesystem/__tests__/directory-tree.mcp-sdk.test.ts](src/filesystem/__tests__/directory-tree.mcp-sdk.test.ts)
- [src/filesystem/__tests__/lib.test.ts](src/filesystem/__tests__/lib.test.ts)
- [src/filesystem/__tests__/nested-parents.test.ts](src/filesystem/__tests__/nested-parents.test.ts)
- [src/filesystem/__tests__/startup-validation.test.ts](src/filesystem/__tests__/startup-validation.test.ts)
- [src/filesystem/__tests__/structured-content.test.ts](src/filesystem/__tests__/structured-content.test.ts)
- [src/filesystem/__tests__/unicode-paths.test.ts](src/filesystem/__tests__/unicode-paths.test.ts)
- [src/filesystem/index.ts](src/filesystem/index.ts)
- [src/filesystem/lib.ts](src/filesystem/lib.ts)
- [src/filesystem/tsconfig.json](src/filesystem/tsconfig.json)

</details>



This document provides a complete reference for all tools exposed by the Filesystem Server. Each tool's input schemas, output formats, annotations, and implementation details are documented here.

For an overview of the Filesystem Server's purpose and architecture, see [Filesystem Server](#2.2). For details on security validation and access control mechanisms, see [Security Model and Access Control](#2.2.1).

## Tool Categories and Organization

The Filesystem Server exposes 14 tools organized into functional categories. All tools enforce path validation through `validatePath()` and operate only within allowed directories.

```mermaid
graph TB
    subgraph "Read Operations"
        read_text_file["read_text_file<br/>Text content with optional head/tail"]
        read_media_file["read_media_file<br/>Base64 encoded binary data"]
        read_multiple_files["read_multiple_files<br/>Batch read with error handling"]
        read_file_deprecated["read_file<br/>(Deprecated)"]
    end
    
    subgraph "Write Operations"
        write_file["write_file<br/>Create or overwrite file"]
        edit_file["edit_file<br/>Pattern-based edits with diff"]
    end
    
    subgraph "Directory Operations"
        create_directory["create_directory<br/>Recursive directory creation"]
        list_directory["list_directory<br/>Basic listing"]
        list_directory_with_sizes["list_directory_with_sizes<br/>Detailed listing with sorting"]
        directory_tree["directory_tree<br/>Recursive JSON structure"]
        move_file["move_file<br/>Move or rename"]
    end
    
    subgraph "Search and Metadata"
        search_files["search_files<br/>Glob pattern search"]
        get_file_info["get_file_info<br/>File metadata"]
        list_allowed_directories["list_allowed_directories<br/>Access control info"]
    end
    
    Client["MCP Client"] --> read_text_file
    Client --> write_file
    Client --> create_directory
    Client --> search_files
    
    read_text_file --> validatePath["validatePath function"]
    write_file --> validatePath
    create_directory --> validatePath
    
    validatePath --> allowedDirectories["allowedDirectories array<br/>Security boundary"]
```
Sources: [src/filesystem/index.ts:188-684](), [src/filesystem/README.md:67-177]()

## Tool Registration Pattern

All tools follow a consistent registration pattern using the MCP SDK's `McpServer` class and `registerTool` method with Zod schema validation.

```mermaid
graph LR
    subgraph "Tool Definition Pattern"
        ToolName["Tool Name<br/>(e.g., 'read_text_file')"]
        Metadata["Metadata Object<br/>title, description<br/>inputSchema, outputSchema<br/>annotations"]
        Handler["Handler Function<br/>async (args) => CallToolResult"]
    end
    
    subgraph "Schema Validation"
        ZodSchema["Zod Schema<br/>(e.g., ReadTextFileArgsSchema)"]
        TypeInference["TypeScript Type<br/>z.infer<typeof Schema>"]
    end
    
    subgraph "Execution Flow"
        validatePath_call["validatePath(args.path)"]
        Operation["File System Operation<br/>(fs.readFile, fs.writeFile, etc.)"]
        Response["CallToolResult<br/>content + structuredContent"]
    end
    
    McpServer["server.registerTool()"] --> ToolName
    ToolName --> Metadata
    ToolName --> Handler
    
    ZodSchema --> Metadata
    ZodSchema --> TypeInference
    TypeInference --> Handler
    
    Handler --> validatePath_call
    validatePath_call --> Operation
    Operation --> Response
```
Each tool registration follows this pattern from [src/filesystem/index.ts:213-247]():
- Define Zod schema (e.g., `ReadTextFileArgsSchema`) [src/filesystem/index.ts:96-100]()
- Register with `server.registerTool(name, metadata, handler)` [src/filesystem/index.ts:213]()
- Handler validates path, performs operation, returns structured result [src/filesystem/index.ts:191-211]()

Sources: [src/filesystem/index.ts:96-161](), [src/filesystem/index.ts:213-247]()

## Read-Only Tools

### read_text_file

Reads complete file contents as UTF-8 text with optional line range filtering.

**Input Schema:** [src/filesystem/index.ts:96-100]()
```typescript
{
  path: string,
  tail?: number,  // Returns last N lines
  head?: number   // Returns first N lines
}
```

**Behavior:**
- Cannot specify both `head` and `tail` simultaneously [src/filesystem/index.ts:194-196]()
- Always treats file as text regardless of extension [src/filesystem/README.md:77]()
- If `tail` specified, calls `tailFile(validPath, args.tail)` [src/filesystem/index.ts:200]()
- If `head` specified, calls `headFile(validPath, args.head)` [src/filesystem/index.ts:202]()
- Otherwise, calls `readFileContent(validPath)` [src/filesystem/index.ts:204]()

**Annotations:** `readOnlyHint: true` [src/filesystem/index.ts:225]()

**Implementation:** [src/filesystem/index.ts:191-211](), [src/filesystem/index.ts:213-227]()

### read_media_file

Reads binary files (images, audio) and returns Base64-encoded data with MIME type detection.

**Input Schema:** [src/filesystem/index.ts:102-104]()
```typescript
{
  path: string
}
```

**MIME Type Mapping:** [src/filesystem/index.ts:267-272]()
| Extension | MIME Type |
|-----------|-----------|
| `.png` | `image/png` |
| `.jpg`, `.jpeg` | `image/jpeg` |
| `.gif` | `image/gif` |
| `.webp` | `image/webp` |
| `.mp3` | `audio/mpeg` |
| `.wav` | `audio/wav` |
| `.ogg` | `audio/ogg` |
| `.flac` | `audio/flac` |
| Other | `application/octet-stream` |

**Output Type:** `"image"`, `"audio"`, or `"resource"` (fallback for arbitrary binary data) [src/filesystem/index.ts:267-272](), [src/filesystem/README.md:85]().

**Implementation Details:**
- Uses `readFileAsBase64Stream()` for memory-efficient streaming [src/filesystem/index.ts:173-186]()
- Reads file as buffers, concatenates, then encodes to Base64 [src/filesystem/index.ts:180-182]()
- Returns content item with `{ type, data, mimeType }` [src/filesystem/index.ts:275]()

Sources: [src/filesystem/index.ts:173-186](), [src/filesystem/index.ts:229-279](), [src/filesystem/README.md:80-87]()

### read_multiple_files

Batch reads multiple files with per-file error handling.

**Input Schema:** [src/filesystem/index.ts:106-111]()
```typescript
{
  paths: string[]  // Minimum 1 path required
}
```

**Behavior:**
- Processes all paths with `Promise.all()` [src/filesystem/index.ts:297]()
- Individual file failures don't stop overall operation [src/filesystem/README.md:91]()
- Failed reads return error message in format: `${filePath}: Error - ${errorMessage}` [src/filesystem/index.ts:308]()
- Successful reads return: `${filePath}:\n${content}\n` [src/filesystem/index.ts:305]()
- Results joined with `\n---\n` separator [src/filesystem/index.ts:312]()

**Use Case:** Efficient for analyzing or comparing multiple files simultaneously.

**Implementation:** [src/filesystem/index.ts:281-318]()

Sources: [src/filesystem/index.ts:281-318](), [src/filesystem/README.md:88-92]()

### read_file (Deprecated)

Deprecated alias for `read_text_file`. Uses identical handler function `readTextFileHandler`.

**Migration:** Use `read_text_file` instead.

Sources: [src/filesystem/index.ts:191-211](), [src/filesystem/index.ts:213-227]()

## Write Operations

### write_file

Creates new file or completely overwrites existing file.

**Input Schema:** [src/filesystem/index.ts:113-116]()
```typescript
{
  path: string,
  content: string
}
```

**Behavior:**
- Validates path, then calls `writeFileContent(validPath, args.content)` [src/filesystem/index.ts:337]()
- No confirmation prompt for overwrites [src/filesystem/README.md:94]()
- Employs atomic rename or exclusive creation flags to prevent symlink attacks [src/filesystem/lib.ts:163-180]().

**Annotations:** 
- `readOnlyHint: false` [src/filesystem/index.ts:340]()
- `idempotentHint: true` (same args produce same result) [src/filesystem/index.ts:341]()
- `destructiveHint: true` (overwrites existing files) [src/filesystem/index.ts:342]()

**Warning:** Use with caution as it silently overwrites existing files.

Sources: [src/filesystem/index.ts:320-344](), [src/filesystem/README.md:93-98](), [src/filesystem/lib.ts:161-185]()

### edit_file

Performs pattern-based edits with search-and-replace operations and optional diff preview.

**Input Schema:** [src/filesystem/index.ts:118-127]()
```typescript
{
  path: string,
  edits: Array<{
    oldText: string,  // Must match exactly
    newText: string   // Replacement text
  }>,
  dryRun?: boolean  // Default: false
}
```

**Features:**
- Line-based and multi-line content matching [src/filesystem/README.md:102]()
- Whitespace normalization with indentation preservation [src/filesystem/README.md:103]()
- Multiple simultaneous edits with correct positioning [src/filesystem/README.md:104]()
- Git-style diff output with context [src/filesystem/README.md:106]()
- Preview changes with `dryRun: true` [src/filesystem/README.md:107]()

**Best Practice:** Always use `dryRun: true` first to preview changes before applying. [src/filesystem/README.md:115]()

**Implementation:**
- Calls `applyFileEdits(validPath, args.edits, args.dryRun)` [src/filesystem/index.ts:367]()
- Returns detailed diff showing changes made [src/filesystem/index.ts:368]()

**Annotations:**
- `readOnlyHint: false` [src/filesystem/index.ts:369]()
- `idempotentHint: false` (re-applying can fail or double-apply) [src/filesystem/index.ts:370]()
- `destructiveHint: true` [src/filesystem/index.ts:371]()

Sources: [src/filesystem/index.ts:346-373](), [src/filesystem/README.md:99-116]()

## Directory Operations

### create_directory

Creates directory with recursive parent creation.

**Input Schema:** [src/filesystem/index.ts:129-131]()
```typescript
{
  path: string
}
```

**Behavior:**
- Validates path, then calls `fs.mkdir(validPath, { recursive: true })` [src/filesystem/index.ts:392]()
- Succeeds silently if directory already exists [src/filesystem/README.md:121]()
- Creates all parent directories as needed [src/filesystem/README.md:120]()

**Annotations:**
- `idempotentHint: true` (re-creating same directory is no-op) [src/filesystem/index.ts:397]()
- `destructiveHint: false` (doesn't destroy existing data) [src/filesystem/index.ts:398]()

Sources: [src/filesystem/index.ts:375-399](), [src/filesystem/README.md:117-122]()

### list_directory

Basic directory listing with file/directory type indicators.

**Input Schema:** [src/filesystem/index.ts:133-135]()
```typescript
{
  path: string
}
```

**Output Format:** [src/filesystem/README.md:124]()
```
[FILE] filename.txt
[DIR] subdirectory
```

**Implementation:**
- Reads with `fs.readdir(validPath, { withFileTypes: true })` [src/filesystem/index.ts:418]()
- Maps entries to formatted strings with `[FILE]` or `[DIR]` prefix [src/filesystem/index.ts:420]()

Sources: [src/filesystem/index.ts:401-427](), [src/filesystem/README.md:123-126]()

### list_directory_with_sizes

Enhanced directory listing with file sizes and sorting options.

**Input Schema:** [src/filesystem/index.ts:137-140]()
```typescript
{
  path: string,
  sortBy?: "name" | "size"  // Default: "name"
}
```

**Output Includes:**
- Entry name with type indicator [src/filesystem/README.md:128]()
- File size (human-readable format via `formatSize()`) [src/filesystem/index.ts:484]()
- Summary statistics: total files, directories, combined size [src/filesystem/README.md:133]()

**Sorting:**
- `"name"`: Alphabetical by name (default) [src/filesystem/index.ts:471]()
- `"size"`: Descending by size [src/filesystem/index.ts:474-475]()

**Implementation Details:**
- Retrieves stats for each entry with `Promise.all()` [src/filesystem/index.ts:450]()
- Calculates totals: files, directories, combined size [src/filesystem/index.ts:489-491]()
- Formats sizes using `formatSize()` helper [src/filesystem/index.ts:484]()

Sources: [src/filesystem/index.ts:429-506](), [src/filesystem/README.md:127-134]()

### directory_tree

Generates recursive JSON tree structure of directory contents.

**Input Schema:** [src/filesystem/index.ts:142-145]()
```typescript
{
  path: string,
  excludePatterns?: string[]  // Glob patterns
}
```

**Output Structure:** [src/filesystem/README.md:157-162]()
```typescript
interface TreeEntry {
  name: string,
  type: "file" | "directory",
  children?: TreeEntry[]  // Only for directories
}
```

**Exclusion Pattern Matching:**
- Supports glob patterns with `minimatch` [src/filesystem/index.ts:541-547]()
- Patterns can match exact names, paths, or use wildcards [src/filesystem/README.md:155]()
- Applies to both files and directories

**Output Format:** JSON with 2-space indentation [src/filesystem/index.ts:569]()

Sources: [src/filesystem/index.ts:508-576](), [src/filesystem/README.md:151-164]()

### move_file

Moves or renames files and directories.

**Input Schema:** [src/filesystem/index.ts:147-150]()
```typescript
{
  source: string,
  destination: string
}
```

**Behavior:**
- Validates both source and destination paths [src/filesystem/index.ts:595-596]()
- Calls `fs.rename(validSourcePath, validDestPath)` [src/filesystem/index.ts:597]()
- Fails if destination already exists [src/filesystem/README.md:140]()
- Works across directories and for simple renaming [src/filesystem/README.md:136]()

**Annotations:**
- `idempotentHint: false` (repeating usually errors) [src/filesystem/index.ts:603]()
- `destructiveHint: false` (move operation, not deletion) [src/filesystem/index.ts:604]()

Sources: [src/filesystem/index.ts:578-605](), [src/filesystem/README.md:135-141]()

## Search and Metadata Tools

### search_files

Recursively searches for files/directories matching glob patterns.

**Input Schema:** [src/filesystem/index.ts:152-156]()
```typescript
{
  path: string,
  pattern: string,  // Glob pattern (e.g., "*.txt", "**/*.js")
  excludePatterns?: string[]
}
```

**Pattern Syntax:**
- `*.ext`: Match files in current directory [src/filesystem/README.md:148]()
- `**/*.ext`: Match files in all subdirectories [src/filesystem/README.md:148]()
- Glob-style pattern matching via `minimatch` [src/filesystem/index.ts:14]()

**Implementation:**
- Calls `searchFilesWithValidation(validPath, args.pattern, allowedDirectories, { excludePatterns })` [src/filesystem/index.ts:627]()
- Returns full paths to matches, or "No matches found" [src/filesystem/index.ts:628]()

Sources: [src/filesystem/index.ts:607-634](), [src/filesystem/README.md:142-150]()

### get_file_info

Retrieves detailed file/directory metadata.

**Input Schema:** [src/filesystem/index.ts:158-160]()
```typescript
{
  path: string
}
```

**Returned Information:** [src/filesystem/README.md:169-174]()
- Size
- Creation time
- Modified time
- Access time
- Type (file/directory)
- Permissions

**Implementation:**
- Calls `getFileStats(validPath)` [src/filesystem/index.ts:653]()
- Formats as key-value pairs [src/filesystem/index.ts:654-656]()

Sources: [src/filesystem/index.ts:636-662](), [src/filesystem/README.md:165-175]()

### list_allowed_directories

Returns current allowed directories for the server.

**Input Schema:** None (empty object)

**Output:** [src/filesystem/index.ts:678-681]()
```
Allowed directories:
/path/to/allowed/dir1
/path/to/allowed/dir2
```

**Use Case:** Understanding access boundaries before attempting file operations.

**Implementation:** Simply returns `allowedDirectories` array joined with newlines [src/filesystem/index.ts:678]()

Sources: [src/filesystem/index.ts:664-684](), [src/filesystem/README.md:176-181]()

## Tool Annotations Summary

The server sets MCP `ToolAnnotations` to communicate tool behavior characteristics to clients.

| Tool | readOnlyHint | idempotentHint | destructiveHint | Notes |
|------|--------------|----------------|-----------------|-------|
| `read_text_file` | `true` | – | – | Pure read operation |
| `read_media_file` | `true` | – | – | Pure read operation |
| `read_multiple_files` | `true` | – | – | Pure read operation |
| `read_file` (deprecated) | `true` | – | – | Pure read operation |
| `list_directory` | `true` | – | – | Pure read operation |
| `list_directory_with_sizes` | `true` | – | – | Pure read operation |
| `directory_tree` | `true` | – | – | Pure read operation |
| `search_files` | `true` | – | – | Pure read operation |
| `get_file_info` | `true` | – | – | Pure read operation |
| `list_allowed_directories` | `true` | – | – | Pure read operation |
| `create_directory` | `false` | `true` | `false` | Re-creating same directory is no-op |
| `write_file` | `false` | `true` | `true` | Overwrites existing files without warning |
| `edit_file` | `false` | `false` | `true` | Re-applying edits can fail or double-apply |
| `move_file` | `false` | `false` | `false` | Move/rename only; repeat usually errors |

**Annotation Semantics:**
- `readOnlyHint: true` – Tool does not modify filesystem state [src/filesystem/README.md:187]()
- `idempotentHint: true` – Safe to retry with same arguments (same result) [src/filesystem/README.md:188]()
- `destructiveHint: true` – May overwrite or heavily mutate existing data [src/filesystem/README.md:189]()

Note: `idempotentHint` and `destructiveHint` are only meaningful when `readOnlyHint` is `false` (per MCP specification).

Sources: [src/filesystem/index.ts:194-663](), [src/filesystem/README.md:182-209]()

## Schema Validation Flow

```mermaid
graph TB
    ClientRequest["Client Tool Call<br/>{name, arguments}"]
    
    subgraph "MCP SDK Validation Layer"
        ZodValidation["Zod Schema Validation<br/>(e.g., ReadTextFileArgsSchema.parse)"]
        TypeError["Type Error<br/>Invalid arguments"]
    end
    
    subgraph "Handler Execution"
        Handler["Tool Handler Function<br/>async (args: z.infer<Schema>)"]
        PathValidation["validatePath(args.path)"]
        SecurityError["Security Error<br/>Path outside allowed directories"]
        Operation["File System Operation"]
        OperationError["Operation Error<br/>(ENOENT, EACCES, etc.)"]
        Success["CallToolResult<br/>content + structuredContent"]
    end
    
    ClientRequest --> ZodValidation
    ZodValidation -->|Invalid| TypeError
    ZodValidation -->|Valid| Handler
    Handler --> PathValidation
    PathValidation -->|Unauthorized| SecurityError
    PathValidation -->|Authorized| Operation
    Operation -->|Error| OperationError
    Operation -->|Success| Success
    
    Success --> ClientResponse["Client receives structured result"]
    TypeError --> ClientResponse
    SecurityError --> ClientResponse
    OperationError --> ClientResponse
```

**Validation Stages:**

1. **Schema Validation** [src/filesystem/index.ts:96-160]()
   - Zod validates argument types and constraints.
   - Example: `ReadTextFileArgsSchema` ensures `path` is string, `head`/`tail` are optional numbers [src/filesystem/index.ts:96-100]().

2. **Path Validation** [src/filesystem/index.ts:192](), [src/filesystem/index.ts:249]()
   - `validatePath()` checks against `allowedDirectories`.
   - Resolves symlinks and normalizes paths [src/filesystem/index.ts:45-67]().
   - Handles Unicode path equivalency and ambiguity [src/filesystem/lib.ts:100-138](), [src/filesystem/__tests__/unicode-paths.test.ts:20-48]().
   - Allows creation of paths with multiple missing ancestors [src/filesystem/__tests__/nested-parents.test.ts:25-28]().
   - Throws error if path escapes allowed boundaries.

3. **Operation Execution**
   - Calls Node.js `fs` module functions or library helpers like `readFileContent` [src/filesystem/index.ts:22]().
   - Handles filesystem errors (permission denied, file not found, etc.).

Sources: [src/filesystem/index.ts:96-161](), [src/filesystem/index.ts:191-211](), [src/filesystem/index.ts:45-67](), [src/filesystem/lib.ts:100-138](), [src/filesystem/__tests__/unicode-paths.test.ts:20-48](), [src/filesystem/__tests__/nested-parents.test.ts:25-28]()

## Common Response Patterns

All tools return `CallToolResult` with consistent structure:

```typescript
{
  content: [
    { type: "text", text: string }
    // OR for media
    { type: "image" | "audio" | "resource", data: string, mimeType: string }
  ],
  structuredContent: { content: string }
}
```

**Text Response Example** [src/filesystem/index.ts:207-210]():
```typescript
return {
  content: [{ type: "text" as const, text: content }],
  structuredContent: { content }
};
```

**Media Response Example** [src/filesystem/index.ts:274-277]():
```typescript
return {
  content: [{ type: "image", data: base64String, mimeType: "image/png" }],
  structuredContent: { content: "Successfully read media file" }
};
```

Both `content` and `structuredContent` fields are included for compatibility with different MCP client implementations. To ensure compliance with specific client schemas, `structuredContent.content` is returned as a string rather than an array [src/filesystem/__tests__/structured-content.test.ts:11-17]().

Sources: [src/filesystem/index.ts:207-210](), [src/filesystem/index.ts:274-277](), [src/filesystem/index.ts:313-316](), [src/filesystem/__tests__/structured-content.test.ts:11-17]()

---

