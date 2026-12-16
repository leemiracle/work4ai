<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/dtk-template · page 4 Tools and Utilities · fetched 2026-11-16 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [tools/changes_fmt.py](tools/changes_fmt.py)
- [tools/decompctx.py](tools/decompctx.py)
- [tools/download_tool.py](tools/download_tool.py)
- [tools/transform_dep.py](tools/transform_dep.py)

</details>



This page provides an overview of the supporting tools and utilities included in the DTK Template repository. These tools assist in various aspects of the decompilation process, such as downloading necessary dependencies, generating context files for decompilation, formatting objdiff reports, and transforming dependency files.

For information about the core build system, see [Build System](#2), and for details about the configuration system, see [Configuration](#3).

## Overview of Tools

The DTK Template includes several utility scripts that help with various aspects of the decompilation workflow:

```mermaid
graph TD
    subgraph "Tools & Utilities"
        download["download_tool.py"]
        decompctx["decompctx.py"]
        changes_fmt["changes_fmt.py"]
        transform_dep["transform_dep.py"]
    end
    
    subgraph "Build System"
        configure["configure.py"]
        project["project.py"]
        ninja["Ninja Build System"]
    end
    
    subgraph "External Resources"
        github["GitHub Releases"]
        decomp_me["decomp.me Platform"]
        objdiff["objdiff Tool"]
    end
    
    download -->|"Downloads"| github
    github -->|"Provides"| tools["Build Tools"]
    tools -->|"Used by"| configure
    
    decompctx -->|"Creates Context for"| decomp_me
    
    changes_fmt -->|"Formats Reports from"| objdiff
    
    transform_dep -->|"Converts"| dep_files["Dependency Files"]
    
    configure -->|"Uses"| tools
```

Sources: [tools/download_tool.py:1-139](), [tools/decompctx.py:1-134](), [tools/changes_fmt.py:1-154](), [tools/transform_dep.py:1-84]()

## Tool Download Utility

The `download_tool.py` script is responsible for downloading various tools required for the build process from GitHub releases. It handles platform detection to download the appropriate binaries for the user's operating system.

### Supported Tools

The script can download the following tools:

```mermaid
graph TD
    download_tool["download_tool.py"]
    
    subgraph "Downloadable Tools"
        binutils["gc-wii-binutils"]
        compilers["Compilers"]
        dtk["decomp-toolkit (DTK)"]
        objdiff["objdiff-cli"]
        sjiswrap["sjiswrap"]
        wibo["wibo (Windows binary on Linux)"]
    end
    
    download_tool -->|"Downloads"| binutils
    download_tool -->|"Downloads"| compilers
    download_tool -->|"Downloads"| dtk
    download_tool -->|"Downloads"| objdiff
    download_tool -->|"Downloads"| sjiswrap
    download_tool -->|"Downloads"| wibo
```

Sources: [tools/download_tool.py:85-92]()

### Usage

The tool is invoked with the following syntax:

```
python3 tools/download_tool.py <tool_name> <output_path> --tag <version_tag>
```

For example:
```
python3 tools/download_tool.py wibo build/tools/wibo --tag 1.0.0
```

Sources: [tools/download_tool.py:6-8]()

### Implementation Details

The script:

1. Takes a tool name, output path, and GitHub tag as parameters
2. Constructs the URL for the appropriate platform-specific binary
3. Downloads the file or ZIP archive
4. If it's a ZIP archive, extracts all files to the output directory
5. Makes the downloaded files executable

```mermaid
flowchart TD
    start["Start"]
    parse["Parse Arguments"]
    get_url["Get URL for Tool and Platform"]
    download["Download File"]
    check["Is ZIP?"]
    extract["Extract ZIP to Output Dir"]
    copy["Copy File to Output Path"]
    make_exec["Make File Executable"]
    finish["End"]
    
    start --> parse
    parse --> get_url
    get_url --> download
    download --> check
    check -- "Yes" --> extract --> make_exec
    check -- "No" --> copy --> make_exec
    make_exec --> finish
```

Sources: [tools/download_tool.py:94-109](), [tools/download_tool.py:110-139]()

## Context Generation for decomp.me

The `decompctx.py` script generates context files for the decomp.me decompilation platform. It processes source files and their included headers to create a single context file that can be used when working on a function in decomp.me.

### Usage

```
python3 tools/decompctx.py src/file.cpp -I include/dir1 -I include/dir2 -o ctx.c -d ctx.d
```

Arguments:
- Source file path
- Include directories with `-I`
- Output file with `-o` (defaults to `ctx.c`)
- Optional dependency file with `-d`

Sources: [tools/decompctx.py:89-115]()

### How It Works

The script:

1. Reads the input source file
2. Processes all `#include` directives recursively
3. Keeps track of include guards and `#pragma once` to avoid duplicate includes
4. Generates a single context file with all necessary code
5. Optionally creates a dependency file

```mermaid
flowchart TD
    start["Start"]
    read_src["Read Source File"]
    process_file["Process File"]
    include_found["#include Found?"]
    process_include["Process Include File"]
    check_guard["Check Include Guards"]
    already_included["Already Included?"]
    add_to_output["Add to Output"]
    next_line["Next Line"]
    write_output["Write Output File"]
    write_deps["Write Dependency File"]
    finish["End"]
    
    start --> read_src --> process_file
    process_file --> include_found
    include_found -- "Yes" --> process_include --> check_guard --> already_included
    already_included -- "Yes" --> next_line
    already_included -- "No" --> add_to_output --> next_line
    include_found -- "No" --> add_to_output --> next_line
    next_line --> process_file
    process_file -- "Finished" --> write_output --> write_deps --> finish
```

Sources: [tools/decompctx.py:31-82](), [tools/decompctx.py:122-131]()

This tool is particularly useful when working on complex functions that depend on many header files, as it automatically gathers all the necessary context into a single file that can be uploaded to decomp.me.

## objdiff Report Formatting

The `changes_fmt.py` script processes the JSON output from the objdiff-cli tool and formats it in a more readable way, highlighting regressions and progressions in the matching percentage between original and decompiled code.

### Usage

```
python3 tools/changes_fmt.py report_changes.json -o formatted_changes.md --all
```

Arguments:
- Input JSON file with objdiff changes
- Output file with `-o` (prints to console if not specified)
- `--all` flag to include progressions as well as regressions

Sources: [tools/changes_fmt.py:117-136]()

### How It Works

The script:

1. Reads the JSON file containing objdiff-cli report changes
2. Extracts regressions and progressions by comparing "from" and "to" values for various metrics
3. Formats the changes in plain text or Markdown format
4. Outputs the formatted changes to a file or the console

The tool tracks changes in the following metrics:
- Fuzzy match percentage
- Matched code percentage
- Matched data percentage
- Complete code percentage
- Complete data percentage

```mermaid
flowchart TD
    start["Start"]
    read_json["Read JSON Changes File"]
    extract_changes["Extract Regressions & Progressions"]
    check_output["Output to File?"]
    format_markdown["Format as Markdown"]
    format_text["Format as Plain Text"]
    write_file["Write to File"]
    print_console["Print to Console"]
    finish["End"]
    
    start --> read_json --> extract_changes --> check_output
    check_output -- "Yes" --> format_markdown --> write_file --> finish
    check_output -- "No" --> format_text --> print_console --> finish
```

Sources: [tools/changes_fmt.py:13-57](), [tools/changes_fmt.py:62-83](), [tools/changes_fmt.py:86-114]()

This tool is useful for continuous integration environments to highlight changes in matching percentages between different versions of the code.

## Dependency File Transformation

The `transform_dep.py` script converts dependency files (`.d` files) generated by the compiler, transforming Windows paths to Unix paths. This allows the use of the mwcc compiler's `-MMD` flag on platforms other than Windows.

### Usage

```
python3 tools/transform_dep.py build/src/file.d build/src/file.d
```

Arguments:
- Input dependency file
- Output dependency file (can be the same as input)

Sources: [tools/transform_dep.py:8-9](), [tools/transform_dep.py:63-76]()

### How It Works

The script:

1. Reads the input dependency file
2. Transforms Windows-style paths to Unix-style paths
3. Handles Wine path mappings
4. Handles WSL (Windows Subsystem for Linux) paths
5. Writes the transformed paths to the output file

```mermaid
flowchart TD
    start["Start"]
    read_dep["Read Dependency File"]
    process_line["Process Line"]
    is_first_line["Is First Line?"]
    transform_target["Transform Target Path"]
    transform_dep["Transform Dependency Path"]
    check_drive["Check Drive Letter"]
    handle_z["Handle Z: Drive"]
    handle_wsl["Handle WSL Path"]
    handle_wine["Handle Wine Path"]
    write_line["Write Transformed Line"]
    next_line["Next Line"]
    write_file["Write Output File"]
    finish["End"]
    
    start --> read_dep --> process_line --> is_first_line
    is_first_line -- "Yes" --> transform_target --> next_line
    is_first_line -- "No" --> transform_dep --> check_drive
    check_drive -- "Z:" --> handle_z --> write_line
    check_drive -- "WSL" --> handle_wsl --> write_line
    check_drive -- "Other" --> handle_wine --> write_line
    write_line --> next_line
    next_line --> process_line
    process_line -- "Finished" --> write_file --> finish
```

Sources: [tools/transform_dep.py:28-61](), [tools/transform_dep.py:77-80]()

This tool is essential when using the mwcc compiler in cross-platform development environments, ensuring that dependency tracking works correctly regardless of the host operating system.

## Integration with the Build System

The utility tools integrate with the build system in several ways:

```mermaid
graph TD
    subgraph "Core Build System"
        configure["configure.py"]
        project["tools/project.py"]
        ninja["Ninja Build System"]
    end
    
    subgraph "Tools & Utilities"
        download["tools/download_tool.py"]
        decompctx["tools/decompctx.py"]
        changes_fmt["tools/changes_fmt.py"]
        transform_dep["tools/transform_dep.py"]
    end
    
    subgraph "CI/CD"
        actions["GitHub Actions"]
    end
    
    subgraph "Development Tools"
        decomp_me["decomp.me"]
        objdiff["objdiff Tool"]
    end
    
    configure -->|"Invokes"| download
    project -->|"Defines Rules for"| decompctx
    project -->|"Defines Rules for"| transform_dep
    
    download -->|"Provides Tools for"| ninja
    
    decompctx -->|"Generates Context for"| decomp_me
    decomp_me -->|"Assists"| developer["Developer"]
    
    objdiff -->|"Generates Reports"| changes_fmt
    changes_fmt -->|"Formats Reports for"| actions
    
    transform_dep -->|"Processes Dependencies for"| ninja
```

Sources: [tools/download_tool.py:1-139](), [tools/decompctx.py:1-134](), [tools/changes_fmt.py:1-154](), [tools/transform_dep.py:1-84]()

## Tool Dependencies and Environment

The utility tools have specific dependencies and environmental considerations:

| Tool | Dependencies | Environment Considerations |
|------|--------------|----------------------------|
| `download_tool.py` | `certifi` (optional) | Platform detection for correct binary download |
| `decompctx.py` | None | Include paths must be specified with `-I` |
| `changes_fmt.py` | None | Can output Markdown for GitHub Actions |
| `transform_dep.py` | None | Needs WINEPREFIX for non-Windows platforms |

Sources: [tools/download_tool.py:124-136](), [tools/decompctx.py:116-120](), [tools/transform_dep.py:18-21]()

## References

For more detailed information about specific tools:

- For detailed information about the Tool Download process, see [Tool Download](#4.1)
- For detailed information about Context Generation, see [Context Generation](#4.2)
- For detailed information about Object Diff Formatting, see [Object Diff Formatting](#4.3)
- For detailed information about Dependency Transformation, see [Dependency Transformation](#4.4)

---

