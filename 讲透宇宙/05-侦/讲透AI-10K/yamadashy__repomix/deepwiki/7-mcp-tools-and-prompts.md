<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 7 MCP Tools and Prompts · fetched 2026-11-19 -->

# MCP Tools and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llms-install.md](llms-install.md)
- [src/mcp/mcpServer.ts](src/mcp/mcpServer.ts)
- [src/mcp/prompts/packRemoteRepositoryPrompts.ts](src/mcp/prompts/packRemoteRepositoryPrompts.ts)
- [src/mcp/tools/attachPackedOutputTool.ts](src/mcp/tools/attachPackedOutputTool.ts)
- [tests/mcp/mcpServer.test.ts](tests/mcp/mcpServer.test.ts)
- [tests/mcp/tools/attachPackedOutputTool.test.ts](tests/mcp/tools/attachPackedOutputTool.test.ts)

</details>



This page provides a high-level overview of the Model Context Protocol (MCP) server implementation in Repomix. Repomix includes a built-in MCP server that enables AI assistants (such as Claude Desktop, Cline, or Claude Code) to interact with repositories programmatically through a standardized protocol, leveraging specialized tools and pre-configured prompt templates.

Sources: [src/mcp/mcpServer.ts:1-87](), [llms-install.md:1-52]()

## MCP Server Overview

Repomix implements an MCP server activated via the `--mcp` CLI flag, which invokes `runMcpServer()` [src/mcp/mcpServer.ts:95-125](). The server relies on the `@modelcontextprotocol/sdk` library [src/mcp/mcpServer.ts:1-2]() using `StdioServerTransport` for stdio communication [src/mcp/mcpServer.ts:101]().

The server supports a **Sandbox Mode** (via `--sandbox`), which restricts tools to a specified workspace root, virtualizes paths, and prevents host path disclosure [src/mcp/mcpServer.ts:30-51]().

### Server Initialization Flow

The MCP server initializes through a structured sequence managed by `createMcpServer()` [src/mcp/mcpServer.ts:53-87]():
1. CLI triggers `runMcpServer()` [src/mcp/mcpServer.ts:95-125]().
2. `createMcpServer()` configures the `McpServer` instance with appropriate instructions based on the sandbox state [src/mcp/mcpServer.ts:53-62]().
3. Read-only core tools (`pack_codebase`, `read_repomix_output`, `grep_repomix_output`) are registered [src/mcp/mcpServer.ts:65-67]().
4. Conditional tools are registered depending on sandbox constraints (e.g., file system exploration tools under sandbox, or remote packing, skill generation, and output attachment when unrestricted) [src/mcp/mcpServer.ts:72-84]().
5. The server connects via `StdioServerTransport` [src/mcp/mcpServer.ts:101,119]().

Diagram: MCP Server Architecture

```mermaid
graph TB
    subgraph "Natural_Language_Space" ["Natural Language Space (AI Client)"]
        AI_Assistant["AI Assistant"] -- "JSON-RPC (stdio)" --> StdioServerTransport["StdioServerTransport"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space (MCP Server Layer)"]
        McpServer_Instance["McpServer"]
        registerPackCodebaseTool["registerPackCodebaseTool"]
        registerPackRemoteRepositoryTool["registerPackRemoteRepositoryTool"]
        registerGenerateSkillTool["registerGenerateSkillTool"]
        registerAttachPackedOutputTool["registerAttachPackedOutputTool"]
        registerReadRepomixOutputTool["registerReadRepomixOutputTool"]
        registerGrepRepomixOutputTool["registerGrepRepomixOutputTool"]
        registerFileSystemReadFileTool["registerFileSystemReadFileTool"]
        registerFileSystemReadDirectoryTool["registerFileSystemReadDirectoryTool"]
        registerPackRemoteRepositoryPrompt["registerPackRemoteRepositoryPrompt"]
    end

    subgraph "Runtime_Entities" ["Runtime & Core (Internal Entities)"]
        createToolWorkspace["createToolWorkspace"]
        outputFileRegistry_Map["outputFileRegistry"]
        formatPackToolResponse["formatPackToolResponse"]
        runCli_Function["runCli"]
    end

    McpServer_Instance --> registerPackCodebaseTool
    McpServer_Instance --> registerReadRepomixOutputTool
    McpServer_Instance --> registerGrepRepomixOutputTool
    McpServer_Instance --> registerFileSystemReadFileTool
    McpServer_Instance --> registerFileSystemReadDirectoryTool
    McpServer_Instance --> registerPackRemoteRepositoryTool
    McpServer_Instance --> registerGenerateSkillTool
    McpServer_Instance --> registerAttachPackedOutputTool
    McpServer_Instance --> registerPackRemoteRepositoryPrompt

    registerPackCodebaseTool --> createToolWorkspace
    registerPackCodebaseTool --> runCli_Function
    runCli_Function --> formatPackToolResponse
    formatPackToolResponse --> outputFileRegistry_Map
    registerReadRepomixOutputTool --> outputFileRegistry_Map
    registerGrepRepomixOutputTool --> outputFileRegistry_Map
    registerAttachPackedOutputTool --> outputFileRegistry_Map
```

Sources: [src/mcp/mcpServer.ts:1-125](), [src/mcp/tools/mcpToolRuntime.ts:1-126](), [llms-install.md:1-52]()

## Tool Runtime Infrastructure

The tool runtime manages execution state, workspace isolation, and security filtering. When tools generate outputs, temporary directories are provisioned via `createToolWorkspace()` within the temporary path space `getRepomixTmpDir()` [src/mcp/tools/mcpToolRuntime.ts:8,144-154]().

Generated outputs are tracked in the `outputFileRegistry` map using unique IDs generated by `generateOutputId()` [src/mcp/tools/mcpToolRuntime.ts:99,159-161](). Additionally, error messages in sandbox mode are sanitized via `sandboxErrorReason()` to prevent host path leaks [src/mcp/tools/mcpToolRuntime.ts:39-62]().

Sources: [src/mcp/tools/mcpToolRuntime.ts:1-161]()

## Core Pack and Retrieve Tools

Repomix provides tools for packing codebases into consolidated files and retrieving content incrementally. This architecture prevents context window exhaustion through a "pack-then-retrieve" pattern using unique `outputId` references. These tools include `pack_codebase`, `pack_remote_repository`, `read_repomix_output`, and `grep_repomix_output`. The `attach_packed_output` tool also integrates with this flow.

For complete technical details, implementation specifics, and lifecycle management, see [Core Pack and Retrieve Tools](#7.1).

Sources: [src/mcp/tools/packCodebaseTool.ts:1-224](), [src/mcp/tools/packRemoteRepositoryTool.ts:1-136](), [src/mcp/tools/readRepomixOutputTool.ts:1-157](), [src/mcp/tools/grepRepomixOutputTool.ts:1-335](), [src/mcp/tools/attachPackedOutputTool.ts:1-319](), [llms-install.md:54-149]()

## File System and Skill Tools

In addition to repository packing, Repomix exposes file system interaction tools and agent skill generators. These tools allow AI assistants to inspect individual files or directories directly, and to generate Claude Agent Skills from analyzed codebases. These include `file_system_read_file`, `file_system_read_directory`, and `generate_skill`.

For complete technical details, security scanning implementation, and sandbox rules, see [File System and Skill Tools](#7.2).

Diagram: Tool to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space" ["Natural Language Intent"]
        Read_File_Intent["Read File Intent"]
        Read_Directory_Intent["Read Directory Intent"]
        Search_Code_Intent["Search Code Intent"]
        Pack_Remote_Intent["Pack Remote Intent"]
        Attach_Output_Intent["Attach Output Intent"]
        Generate_Skill_Intent["Generate Skill Intent"]
    end

    subgraph "Code_Entity_Space" ["Code Entity Space"]
        registerFileSystemReadFileTool["registerFileSystemReadFileTool"]
        registerFileSystemReadDirectoryTool["registerFileSystemReadDirectoryTool"]
        registerGrepRepomixOutputTool["registerGrepRepomixOutputTool"]
        registerPackRemoteRepositoryTool["registerPackRemoteRepositoryTool"]
        registerAttachPackedOutputTool["registerAttachPackedOutputTool"]
        registerGenerateSkillTool["registerGenerateSkillTool"]
        runSecretLint["runSecretLint"]
        performGrepSearch["performGrepSearch"]
        runCli["runCli"]
        registerOutputFile["registerOutputFile"]
        formatPackToolResponse["formatPackToolResponse"]
        requiresSecretScan["requiresSecretScan"]
        generateSkill["generateSkill"]
    end

    Read_File_Intent --> registerFileSystemReadFileTool
    registerFileSystemReadFileTool --> runSecretLint

    Read_Directory_Intent --> registerFileSystemReadDirectoryTool
    registerFileSystemReadDirectoryTool --> runSecretLint

    Search_Code_Intent --> registerGrepRepomixOutputTool
    registerGrepRepomixOutputTool --> performGrepSearch
    registerGrepRepomixOutputTool --> requiresSecretScan

    Pack_Remote_Intent --> registerPackRemoteRepositoryTool
    registerPackRemoteRepositoryTool --> runCli

    Attach_Output_Intent --> registerAttachPackedOutputTool
    registerAttachPackedOutputTool --> registerOutputFile
    registerAttachPackedOutputTool --> formatPackToolResponse

    Generate_Skill_Intent --> registerGenerateSkillTool
    registerGenerateSkillTool --> generateSkill
```

Sources: [src/mcp/tools/fileSystemReadFileTool.ts:1-126](), [src/mcp/tools/fileSystemReadDirectoryTool.ts:1-117](), [src/mcp/tools/attachPackedOutputTool.ts:1-319](), [src/mcp/mcpServer.ts:72-84](), [src/mcp/tools/grepRepomixOutputTool.ts:1-335](), [src/mcp/tools/generateSkillTool.ts:1-100]()

## MCP Prompts

Repomix includes prompt templates designed to guide AI assistants through complex workflows. For example, the `pack_remote_repository` prompt provides a guided structure for fetching external GitHub repositories and executing systemic code reviews [src/mcp/prompts/packRemoteRepositoryPrompts.ts:23-52]().

Sources: [src/mcp/prompts/packRemoteRepositoryPrompts.ts:1-54]()

---

