<!-- source: DeepWiki mcp.deepwiki.com · repo ViRb3/magisk-frida · page 3 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [build.py](build.py)
- [main.py](main.py)
- [util.py](util.py)

</details>



The build system is an automated pipeline that monitors Frida releases and creates MagiskFrida module packages. It handles version management, multi-architecture binary downloads, module packaging, and release artifact generation. The system operates through three main Python scripts that orchestrate the entire build process from Frida version detection to final module distribution.

For information about the CI/CD pipeline that executes this build system, see [CI/CD Pipeline](#3.3). For details about the runtime module components that get packaged by this system, see [Runtime Components](#4.1).

## Build System Architecture

The build system consists of three interconnected Python modules that handle different aspects of the build process:

```mermaid
graph TB
    subgraph "Build System Components"
        main["main.py<br/>Build Orchestrator"]
        util["util.py<br/>Version & Git Utilities"]
        build["build.py<br/>Module Builder"]
    end
    
    subgraph "External APIs"
        frida_api["GitHub API<br/>frida/frida releases"]
        frida_releases["GitHub Releases<br/>Frida binaries"]
    end
    
    subgraph "Build Artifacts"
        new_tag["NEW_TAG.txt<br/>Release trigger"]
        module_zip["MagiskFrida-{tag}.zip<br/>Module package"]
        updater_json["updater.json<br/>Update metadata"]
    end
    
    subgraph "Input Sources"
        base_module["base/<br/>Module template"]
        git_tags["Git tags<br/>Version history"]
    end
    
    main --> util
    main --> build
    util --> frida_api
    util --> git_tags
    build --> frida_releases
    build --> base_module
    
    main --> new_tag
    build --> module_zip
    build --> updater_json
    
    util --> main
    build --> main
```

**Build Orchestration Flow**

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant util as "util.py" 
    participant build as "build.py"
    participant github as "GitHub API"
    participant git as "Git Repository"
    
    main->>util: "get_last_frida_tag()"
    util->>github: "GET /repos/frida/frida/releases/latest"
    github-->>util: "latest release tag"
    util-->>main: "frida_tag"
    
    main->>util: "get_last_project_tag()"
    util->>git: "git tag -l"
    git-->>util: "project tags"
    util-->>main: "project_tag"
    
    main->>main: "Compare versions"
    
    alt "Update needed"
        main->>util: "get_next_revision(frida_tag)"
        util-->>main: "new_project_tag"
        main->>main: "Write NEW_TAG.txt"
    else "No update needed"
        main->>main: "new_project_tag = '0'"
    end
    
    main->>build: "do_build(frida_tag, new_project_tag)"
    build->>build: "Multi-arch build process"
    build-->>main: "Build complete"
```

Sources: [main.py:22-42](), [util.py:20-31](), [build.py:126-144]()

## Version Management System

The version management system automatically tracks Frida releases and determines when new MagiskFrida releases are needed. It uses a sophisticated tagging strategy that combines Frida version numbers with revision suffixes.

**Version Decision Logic**

```mermaid
flowchart TD
    start["main() entry point"] --> get_versions["Get version information"]
    
    get_versions --> frida_tag["get_last_frida_tag()<br/>Latest Frida release"]
    get_versions --> project_tag["get_last_project_tag()<br/>Latest MagiskFrida tag"]
    get_versions --> commit_tag["get_last_commit_tag()<br/>Current commit tag"]
    
    frida_tag --> compare["Compare versions"]
    project_tag --> compare
    commit_tag --> compare
    
    compare --> version_check{"frida_tag != strip_revision(project_tag)"}
    compare --> manual_check{"Manual release?<br/>commit_tag != frida_tag && commit_message == 'release'"}
    
    version_check -->|"Yes"| need_update["Update needed"]
    manual_check -->|"Yes"| need_update
    version_check -->|"No"| manual_check
    manual_check -->|"No"| no_update["No update needed"]
    
    need_update --> next_rev["get_next_revision(frida_tag)<br/>Generate new tag"]
    next_rev --> write_tag["Write NEW_TAG.txt"]
    write_tag --> build_new["do_build(frida_tag, new_tag)"]
    
    no_update --> build_placeholder["do_build(frida_tag, '0')"]
    
    build_new --> end_process["Build complete"]
    build_placeholder --> end_process
```

The system implements two update triggers:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_last_frida_tag()` | Fetch latest Frida release | GitHub API call to `/repos/frida/frida/releases/latest` |
| `get_last_project_tag()` | Get current MagiskFrida version | Git command `git tag -l` with tag sorting |
| `strip_revision()` | Extract base version from tag | Split on `-` to separate version from revision number |
| `get_next_revision()` | Generate new revision tag | Increment revision suffix (e.g., `16.1.4-1`, `16.1.4-2`) |

Sources: [main.py:23-33](), [util.py:6-31](), [util.py:69-77]()

## Multi-Architecture Build Process

The build system downloads and packages Frida server binaries for all supported Android architectures using concurrent processing to improve build performance.

**Architecture Download and Packaging**

```mermaid
graph TB
    subgraph "do_build() orchestration"
        setup["Setup build directories<br/>PATH_DOWNLOADS, PATH_BUILD"]
        create_mod["create_module(project_tag)<br/>Copy base module template"]
        concurrent["Concurrent architecture processing"]
        package["package_module(project_tag)<br/>Create ZIP archive"]
        updater["create_updater_json(project_tag)<br/>Generate update metadata"]
    end
    
    subgraph "fill_module() for each arch"
        arm["fill_module('arm', frida_tag, project_tag)"]
        arm64["fill_module('arm64', frida_tag, project_tag)"]
        x86["fill_module('x86', frida_tag, project_tag)"]
        x86_64["fill_module('x86_64', frida_tag, project_tag)"]
    end
    
    subgraph "Per-architecture processing"
        download["download_file()<br/>Get frida-server-{tag}-android-{arch}.xz"]
        extract["extract_file()<br/>Decompress LZMA archive"]
        place["Place in files/frida-server-{arch}"]
    end
    
    setup --> create_mod
    create_mod --> concurrent
    concurrent --> arm
    concurrent --> arm64
    concurrent --> x86
    concurrent --> x86_64
    
    arm --> download
    arm64 --> download
    x86 --> download
    x86_64 --> download
    
    download --> extract
    extract --> place
    
    place --> package
    package --> updater
```

**Build Directory Structure**

| Path | Purpose | Created By |
|------|---------|------------|
| `PATH_DOWNLOADS/` | Cache for downloaded Frida binaries | `do_build()` |
| `PATH_BUILD_TMP/` | Temporary module assembly area | `create_module()` |
| `PATH_BUILD_TMP/files/` | Architecture-specific Frida binaries | `fill_module()` |
| `PATH_BUILD/MagiskFrida-{tag}.zip` | Final module package | `package_module()` |
| `PATH_BUILD/updater.json` | Update metadata for module managers | `create_updater_json()` |

The concurrent processing is implemented using `concurrent.futures.ProcessPoolExecutor` to download and extract all four architecture binaries in parallel, significantly reducing build time.

Sources: [build.py:126-144](), [build.py:78-92](), [build.py:132-140]()

## Module Assembly Process

The build system assembles the final module by combining the base module template with architecture-specific Frida binaries and generated metadata files.

**Module Creation Pipeline**

```mermaid
flowchart LR
    subgraph "Input Components"
        base_template["base/<br/>Module template files"]
        arch_binaries["files/<br/>frida-server-{arch}"]
        version_info["project_tag<br/>Version string"]
    end
    
    subgraph "Assembly Process"
        copy_base["shutil.copytree(PATH_BASE_MODULE, PATH_BUILD_TMP)"]
        create_prop["create_module_prop()<br/>Generate module.prop"]
        add_binaries["Add architecture binaries<br/>to files/ directory"]
        filter_files["Filter placeholder files<br/>during ZIP creation"]
    end
    
    subgraph "Output Artifacts"
        module_prop["module.prop<br/>Module metadata"]
        final_zip["MagiskFrida-{tag}.zip<br/>Complete module"]
        updater_meta["updater.json<br/>Update configuration"]
    end
    
    base_template --> copy_base
    version_info --> create_prop
    arch_binaries --> add_binaries
    
    copy_base --> create_prop
    create_prop --> add_binaries
    add_binaries --> filter_files
    
    create_prop --> module_prop
    filter_files --> final_zip
    version_info --> updater_meta
```

**Generated module.prop Structure**

The `create_module_prop()` function generates the module metadata file with the following template:

```
id=magisk-frida
name=MagiskFrida
version={project_tag}
versionCode={numeric_version}
author=ViRb3 & enovella
updateJson=https://github.com/ViRb3/magisk-frida/releases/latest/download/updater.json
description=Run frida-server on boot
```

The `versionCode` is computed by removing dots and dashes from the version string, creating a numeric identifier for version comparison.

Sources: [build.py:55-66](), [build.py:68-76](), [build.py:108-124]()

## Release Artifact Generation

The build system produces two primary artifacts for distribution: the module ZIP file and update metadata for automatic update systems.

**Updater.json Configuration**

```mermaid
graph LR
    subgraph "create_updater_json() inputs"
        proj_tag["project_tag<br/>Version string"]
        repo_url["GitHub repository<br/>Release URL pattern"]
        changelog["CHANGELOG.md<br/>Update notes reference"]
    end
    
    subgraph "JSON structure"
        version_field["version: project_tag"]
        code_field["versionCode: numeric conversion"]
        zip_url["zipUrl: GitHub release download"]
        change_url["changelog: Raw GitHub URL"]
    end
    
    subgraph "Output"
        updater_file["updater.json<br/>Update metadata"]
    end
    
    proj_tag --> version_field
    proj_tag --> code_field
    proj_tag --> zip_url
    repo_url --> zip_url
    changelog --> change_url
    
    version_field --> updater_file
    code_field --> updater_file
    zip_url --> updater_file
    change_url --> updater_file
```

The updater.json file enables automatic updates in Magisk Manager and compatible module managers by providing:

- Current version information for comparison
- Direct download URL for the module ZIP
- Changelog reference for update notes
- Numeric version code for proper version ordering

**Build Output Summary**

| Artifact | Purpose | Consumer |
|----------|---------|----------|
| `MagiskFrida-{tag}.zip` | Installable module package | Magisk/KernelSU/APatch |
| `updater.json` | Automatic update metadata | Module managers |
| `NEW_TAG.txt` | CI/CD release trigger | GitHub Actions workflow |

Sources: [build.py:94-106](), [build.py:108-124](), [main.py:35-37]()

---

