<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/apktool-mcp-server · page 3 MCP Tools Reference · fetched 2026-11-16 -->

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document provides comprehensive technical documentation for all 13 MCP tools exposed by the `apktool-mcp-server`. These tools enable AI clients to interact with Android APK files through APKTool's command-line interface via the Model Context Protocol.

The tools are organized into four functional categories: APK lifecycle management, Smali code analysis, Android resource management, and project inspection utilities. For client integration examples and setup instructions, see [Client Integrations](#4). For development and contribution guidelines, see [Development Guide](#5).

## Tool Architecture Overview

The MCP tools are implemented as FastMCP server endpoints that interface with the APKTool CLI and file system operations within a designated workspace.

```mermaid
graph TB
    subgraph "MCP Client Layer"
        CLAUDE["Claude Desktop"]
        CHERRY["Cherry Studio"] 
        OLLAMA["ZIN-MCP-Client + Ollama"]
    end
    
    subgraph "FastMCP Server (apktool_mcp_server.py)"
        MCP_SERVER["FastMCP Instance"]
        
        subgraph "13 MCP Tool Functions"
            DECODE["@mcp.tool decode_apk()"]
            BUILD["@mcp.tool build_apk()"]
            CLEAN["@mcp.tool clean_project()"]
            
            LIST_SMALI_DIRS["@mcp.tool list_smali_directories()"]
            LIST_SMALI_FILES["@mcp.tool list_smali_files()"]
            GET_SMALI["@mcp.tool get_smali_file()"]
            MODIFY_SMALI["@mcp.tool modify_smali_file()"]
            
            LIST_RES["@mcp.tool list_resources()"]
            GET_RES["@mcp.tool get_resource_file()"]
            MODIFY_RES["@mcp.tool modify_resource_file()"]
            
            GET_MANIFEST["@mcp.tool get_manifest()"]
            GET_YML["@mcp.tool get_apktool_yml()"]
            SEARCH["@mcp.tool search_in_files()"]
        end
        
        HELPER["run_command() helper function"]
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["APKTool CLI executable"]
        WORKSPACE["WORKSPACE_DIR = apktool_mcp_server_workspace/"]
        FILESYSTEM["File System I/O"]
    end
    
    CLAUDE --> MCP_SERVER
    CHERRY --> MCP_SERVER
    OLLAMA --> MCP_SERVER
    
    DECODE --> HELPER
    BUILD --> HELPER
    HELPER --> APKTOOL_CLI
    
    GET_SMALI --> FILESYSTEM
    MODIFY_SMALI --> FILESYSTEM
    LIST_RES --> FILESYSTEM
    GET_RES --> FILESYSTEM
    MODIFY_RES --> FILESYSTEM
    GET_MANIFEST --> FILESYSTEM
    GET_YML --> FILESYSTEM
    SEARCH --> FILESYSTEM
    
    FILESYSTEM --> WORKSPACE
```

**Sources:** [apktool_mcp_server.py:30-31](), [apktool_mcp_server.py:84-761](), [apktool_mcp_server.py:41-80]()

## Tool Categories and Functions

The 13 MCP tools are organized into four functional categories based on their primary operations:

| Category | Tool Functions | Primary Purpose |
|----------|----------------|-----------------|
| **APK Lifecycle** | `decode_apk`, `build_apk`, `clean_project` | APK file processing and project management |
| **Code Analysis** | `list_smali_directories`, `list_smali_files`, `get_smali_file`, `modify_smali_file` | Smali bytecode inspection and modification |
| **Resource Management** | `list_resources`, `get_resource_file`, `modify_resource_file` | Android resource file operations |
| **Project Inspection** | `get_manifest`, `get_apktool_yml`, `search_in_files` | Metadata analysis and content search |

**Sources:** [README.md:50-66](), [apktool_mcp_server.py:84-761]()

## APK Lifecycle Tools

These tools manage the fundamental APK processing workflow using APKTool commands.

### decode_apk Function
```mermaid
graph LR
    INPUT["APK File Path"] --> DECODE_FUNC["decode_apk(apk_path, force=True, no_res=False, no_src=False)"]
    DECODE_FUNC --> COMMAND["run_command(['apktool', 'd', apk_path, '-o', output_dir])"]
    COMMAND --> WORKSPACE["WORKSPACE_DIR/apk_name/"]
    WORKSPACE --> OUTPUT["{'success': bool, 'output_dir': str}"]
```

**Function Signature:** [apktool_mcp_server.py:85]()  
**APKTool Command:** `apktool d <apk_path> -o <output_dir> [-f] [-r] [-s]`  
**Workspace Location:** `WORKSPACE_DIR = apktool_mcp_server_workspace/`

### build_apk Function  
```mermaid
graph LR
    PROJECT_DIR["Decoded Project Directory"] --> BUILD_FUNC["build_apk(project_dir, output_apk=None, debug=True, force_all=False)"]
    BUILD_FUNC --> COMMAND["run_command(['apktool', 'b', project_dir])"]
    COMMAND --> OUTPUT_APK["project_dir/dist/project_name.apk"]
    OUTPUT_APK --> RESULT["{'success': bool, 'apk_path': str}"]
```

**Function Signature:** [apktool_mcp_server.py:126]()  
**APKTool Command:** `apktool b <project_dir> [-d] [-f] [-o <output_apk>]`

### clean_project Function
**Function Signature:** [apktool_mcp_server.py:709]()  
**Cleaned Directories:** `["build", "dist"]`  
**Backup Pattern:** `{dir_path}_backup_{timestamp}`

**Sources:** [apktool_mcp_server.py:84-124](), [apktool_mcp_server.py:125-168](), [apktool_mcp_server.py:708-759]()

## Code Analysis Tools  

These tools provide inspection and modification capabilities for Smali bytecode files generated by APKTool.

### Smali Directory Structure
```mermaid
graph TB
    PROJECT["APKTool Project Directory"]
    PROJECT --> SMALI1["smali/"]
    PROJECT --> SMALI2["smali_classes2/"] 
    PROJECT --> SMALI3["smali_classes3/"]
    PROJECT --> SMALIN["smali_classesN/"]
    
    SMALI1 --> PKG1["com/example/app/"]
    PKG1 --> CLASS1["MainActivity.smali"]
    PKG1 --> CLASS2["LoginActivity.smali"]
    
    SMALI2 --> PKG2["androidx/support/"]
    PKG2 --> CLASS3["SupportClass.smali"]
```

### Function Mapping
| Function | Returns | Primary Use Case |
|----------|---------|------------------|
| `list_smali_directories(project_dir)` | `smali_dirs: List[str]` | Enumerate all smali directories |
| `list_smali_files(project_dir, smali_dir, package_prefix)` | `smali_files: List[Dict]` | Find classes by package |
| `get_smali_file(project_dir, class_name)` | `content: str, file_path: str` | Read specific class implementation |
| `modify_smali_file(project_dir, class_name, new_content)` | `success: bool, backup_path: str` | Patch bytecode with backup |

**Class Name Format:** `com.example.MyClass` → `smali/com/example/MyClass.smali`  
**Search Pattern:** [apktool_mcp_server.py:369-378]()

**Sources:** [apktool_mcp_server.py:239-272](), [apktool_mcp_server.py:274-347](), [apktool_mcp_server.py:348-402](), [apktool_mcp_server.py:403-470]()

## Resource Management Tools

These tools handle Android resource files in the `res/` directory structure.

### Resource Directory Structure
```mermaid
graph TB
    RES["res/"] 
    RES --> LAYOUT["layout/"]
    RES --> VALUES["values/"]
    RES --> DRAWABLE["drawable/"]
    RES --> MIPMAP["mipmap/"]
    RES --> RAW["raw/"]
    
    LAYOUT --> ACTIVITY_MAIN["activity_main.xml"]
    VALUES --> STRINGS["strings.xml"]
    VALUES --> COLORS["colors.xml"]
    DRAWABLE --> ICON["icon.png"]
```

### Resource Tool Functions
| Function | Parameters | Return Structure |
|----------|------------|------------------|
| `list_resources(project_dir, resource_type?)` | Optional type filter | `resource_types: List[Dict]` or `resources: List[Dict]` |
| `get_resource_file(project_dir, resource_type, resource_name)` | Type + name required | `content: str, path: str, size: int` |
| `modify_resource_file(project_dir, resource_type, resource_name, new_content)` | Content + backup option | `success: bool, backup_path: str` |

**Resource Path Pattern:** `project_dir/res/{resource_type}/{resource_name}`  
**Binary File Handling:** Returns `is_binary: True` for non-text resources  
**Backup Extension:** `.bak` suffix [apktool_mcp_server.py:627]()

**Sources:** [apktool_mcp_server.py:471-549](), [apktool_mcp_server.py:551-598](), [apktool_mcp_server.py:599-646]()

## Project Inspection Tools

These tools provide metadata analysis and content search capabilities across APKTool projects.

### Metadata File Locations
```mermaid
graph TB
    PROJECT_ROOT["APKTool Project Root"]
    PROJECT_ROOT --> MANIFEST["AndroidManifest.xml"]
    PROJECT_ROOT --> YML["apktool.yml"] 
    PROJECT_ROOT --> RES_DIR["res/"]
    PROJECT_ROOT --> SMALI_DIR["smali*/"]
    
    MANIFEST --> PERMISSIONS["<uses-permission>"]
    MANIFEST --> ACTIVITIES["<activity>"]
    MANIFEST --> SERVICES["<service>"]
    
    YML --> VERSION_INFO["version: '2.x.x'"]
    YML --> APK_INFO["apkFileName: 'app.apk'"]
    YML --> COMPRESSION["compressionType: false"]
```

### Inspection Tool Functions
| Function | File Target | Key Information |
|----------|-------------|-----------------|
| `get_manifest(project_dir)` | `AndroidManifest.xml` | Permissions, components, metadata |
| `get_apktool_yml(project_dir)` | `apktool.yml` | APKTool version, original APK metadata |
| `search_in_files(project_dir, pattern, extensions, max_results)` | Multiple files | Pattern matches across file types |

**Search Extensions Default:** `[".smali", ".xml"]` [apktool_mcp_server.py:648]()  
**Max Results Default:** `100` [apktool_mcp_server.py:648]()  
**Search Algorithm:** `os.walk()` recursive traversal [apktool_mcp_server.py:671-672]()

**Sources:** [apktool_mcp_server.py:169-203](), [apktool_mcp_server.py:204-238](), [apktool_mcp_server.py:647-707]()

## Error Handling and Return Structures

All MCP tools follow a consistent return structure pattern for error handling and result reporting.

### Standard Return Format
```python
# Success Response
{
    "success": True,
    "data_field": "tool-specific-data",
    "metadata_field": "additional-info"
}

# Error Response  
{
    "success": False,
    "error": "descriptive error message"
}
```

### Common Error Patterns
| Error Type | Condition | Example Functions |
|------------|-----------|-------------------|
| `Directory not found` | Missing project directory | All tools except `decode_apk` |
| `File not found` | Missing APK/resource/smali file | `decode_apk`, `get_*_file` functions |
| `Command failed` | APKTool CLI execution error | `decode_apk`, `build_apk` via `run_command` |
| `Timeout expired` | Process exceeds 300s timeout | `run_command` helper [apktool_mcp_server.py:50]() |
| `Unicode decode error` | Binary file read as text | `get_resource_file` [apktool_mcp_server.py:583-591]() |

**Timeout Configuration:** `timeout: int = 300` seconds [apktool_mcp_server.py:41]()  
**Logging Level:** `logging.INFO` [apktool_mcp_server.py:22]()

**Sources:** [apktool_mcp_server.py:41-80](), [apktool_mcp_server.py:59-67](), [apktool_mcp_server.py:68-73](), [apktool_mcp_server.py:583-591]()

## Tool Usage Patterns

The MCP tools support common Android reverse engineering workflows through coordinated function calls.

### Complete Analysis Workflow
```mermaid
graph TD
    START["APK File"] --> DECODE["decode_apk(apk_path)"]
    DECODE --> GET_MANIFEST["get_manifest(project_dir)"]
    DECODE --> LIST_SMALI["list_smali_directories(project_dir)"]
    DECODE --> LIST_RES["list_resources(project_dir)"]
    
    GET_MANIFEST --> ANALYZE_PERMS["Analyze Permissions"]
    LIST_SMALI --> GET_CLASSES["get_smali_file(class_name)"]
    LIST_RES --> GET_STRINGS["get_resource_file('values', 'strings.xml')"]
    
    GET_CLASSES --> SEARCH["search_in_files(pattern, ['.smali'])"]
    SEARCH --> MODIFY["modify_smali_file(class_name, patched_content)"]
    
    MODIFY --> CLEAN["clean_project(project_dir)"]
    CLEAN --> BUILD["build_apk(project_dir)"]
    BUILD --> FINAL_APK["Modified APK"]
```

### Workspace Directory Structure
The `WORKSPACE_DIR` environment variable controls where decoded projects are stored:

```
apktool_mcp_server_workspace/
├── app1/                    # decode_apk() output
│   ├── AndroidManifest.xml  # get_manifest() target
│   ├── apktool.yml         # get_apktool_yml() target  
│   ├── smali/              # list_smali_directories() result
│   ├── smali_classes2/     
│   └── res/                # list_resources() target
└── app2/
    └── ...
```

**Environment Variable:** `APKTOOL_WORKSPACE` [apktool_mcp_server.py:34]()  
**Default Value:** `apktool_mcp_server_workspace` [apktool_mcp_server.py:34]()  
**Directory Creation:** `os.makedirs(WORKSPACE_DIR, exist_ok=True)` [apktool_mcp_server.py:37]()

**Sources:** [apktool_mcp_server.py:34-37](), [README.md:70-143]()

---

