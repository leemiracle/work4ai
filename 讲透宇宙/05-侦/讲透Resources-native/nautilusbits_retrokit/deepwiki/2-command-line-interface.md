<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 2 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/cli.py](retrokit/cli.py)

</details>



The `retrokit` command-line interface acts as the central command dispatcher for the toolkit, driving headless Ghidra automation, project workspace lifecycle management, format analysis, and standalone utility pipelines. The entire CLI architecture is anchored in `retrokit/cli.py`, which parses arguments and delegates tasks to specialized modules [retrokit/cli.py:1-46]().

## Subcommand Catalog

The dispatcher supports a broad catalog of subcommands ranging from environment validation (`doctor`) and binary introspection (`info`) to full workspace analysis (`analyze`), targeted exports (`show`, `tables`, `entries`), signature generation (`sigs`), format conversion (`convert`), and MCP agent integration (`mcp`) [retrokit/cli.py:3-25]().

| Subcommand | Purpose / Action | Code Reference |
| :--- | :--- | :--- |
| `doctor` | Check Python, Ghidra, Java, loader, and cspecs environment | [retrokit/cli.py:3]() |
| `install-loader` | Build and install LE/LX loader and Watcom cspecs into Ghidra | [retrokit/cli.py:4]() |
| `info` | Inspect format, extender, compiler, and calling conventions | [retrokit/cli.py:5]() |
| `analyze` | Run full headless Ghidra pipeline into a workspace | [retrokit/cli.py:6]() |
| `reexport` | Run fix-up passes and re-export artifacts from an existing workspace | [retrokit/cli.py:7]() |
| `names` | Apply custom `names_*.csv` proposals and trigger re-export | [retrokit/cli.py:8]() |
| `show` | Print decompiled functions for specified addresses or symbols | [retrokit/cli.py:9]() |
| `tables` | Extract pointer tables from `fixups.txt` for LE binaries | [retrokit/cli.py:10]() |
| `entries` | Find code addresses lacking function boundaries (PE binaries) | [retrokit/cli.py:11]() |
| `modules` | Map functions to source files via assert paths | [retrokit/cli.py:12]() |
| `strings` | Perform string inventory scan without Ghidra | [retrokit/cli.py:13]() |
| `classes` | Scan MSVC C++ classes, vtables, and bases via RTTI | [retrokit/cli.py:14]() |
| `libs` | Identify linked period libraries and evidence | [retrokit/cli.py:15]() |
| `sigs` | Match or build signature catalogs (`.sig.gz`) | [retrokit/cli.py:16-19]() |
| `le` | Direct inspection of Linear Executable internal tables | [retrokit/cli.py:21]() |
| `mcp` | Start Model Context Protocol server (stdio) for AI agents | [retrokit/cli.py:22]() |
| `convert` | Convert XMIDI/HMI/HMP, VOC, Smacker, Bink, and FLIC media | [retrokit/cli.py:23]() |
| `rnc` | Decompress RNC ProPack files | [retrokit/cli.py:24]() |

Sources: [retrokit/cli.py:1-26]()

### CLI Dispatch Architecture

```mermaid
graph TD
    User([UserTerminal]) -->|Calls| MainCLI[cli.py:main]
    MainCLI -->|Dispatches| CmdInfo[cli.py:cmd_info]
    MainCLI -->|Dispatches| CmdAnalyze[cli.py:cmd_analyze]
    MainCLI -->|Dispatches| CmdConvert[cli.py:cmd_convert]
    MainCLI -->|Dispatches| ToolExec[cli.py:_tool]
    
    CmdInfo -->|Identifies| FormatMod[formats.identify]
    CmdAnalyze -->|Orchestrates| PipelineMod[pipeline.run]
    CmdConvert -->|Processes| MediaMod[media.convert]
    ToolExec -->|ShellsInto| PathRes[paths.tool_cmd]

    subgraph "Code Entity Space"
        MainCLI
        CmdInfo
        CmdAnalyze
        CmdConvert
        ToolExec
    end
```

Sources: [retrokit/cli.py:27-51]()

---

## Workspace Model and Paths

Workspaces are persistent directories containing state files (`retrokit.json`), decompiled C outputs (`_decompiled.c`), raw symbol notes, logs, and exported CSV artifacts. The CLI validates workspaces using helper functions like `_workspace()` which verify the existence of workspace markers [retrokit/cli.py:53-58]().

For detailed information on workspace directory conventions, state serialization, and path resolution via `paths.py`, see [Workspace Model and Paths (#2.1)](../2.1).

Sources: [retrokit/cli.py:53-58](), [retrokit/workspace.py:1-45]()

---

## Standalone Tools (`retrokit/tools`)

Certain diagnostic and utility scripts reside as standalone executable scripts under `retrokit/tools/`. The CLI invokes these via subprocess helpers (`_tool()`), passing environment variables and arguments directly to scripts such as `showfn`, `find_entries`, `find_tables`, `rnc`, and `flic` [retrokit/cli.py:48-51]().

For details on individual tool scripts, invocation syntax, and tool resolution, see [Standalone Tools (retrokit/tools) (#2.2)](../2.2).

Sources: [retrokit/cli.py:48-51]()

---

## Media and Compression Conversion

The `retrokit convert` and `retrokit rnc` commands provide media transcoding and data decompression services. They handle legacy game assets by routing requests through `media.py` (translating XMIDI/HMI/HMP to MIDI, VOC to WAV, and invoking FFmpeg for Smacker/Bink/FLIC videos) as well as decompressing RNC ProPack data [retrokit/cli.py:23-24]().

For detailed format specs and conversion pipelines, see [Media and Compression Conversion (#2.3)](../2.3).

Sources: [retrokit/cli.py:23-25](), [retrokit/media.py:1-60]()

---

