<!-- source: DeepWiki mcp.deepwiki.com · repo assimp/assimp · page 5 Tools and Utilities · fetched 2026-11-12 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- CREDITS
- cmake-modules/FindDirectX.cmake
- cmake-modules/FindPkgMacros.cmake
- cmake-modules/FindZLIB.cmake
- code/CMakeLists.txt
- code/Common/assbin_chunks.h
- contrib/zlib/CMakeLists.txt
- contrib/zlib/zconf.h.included
- doc/Doxyfile_Cmd
- doc/dox.h
- doc/dox_cmd.h
- packaging/windows-innosetup/howto-build-setup.txt
- packaging/windows-innosetup/readme_installer.txt
- packaging/windows-innosetup/readme_installer_vieweronly.txt
- packaging/windows-innosetup/script_vieweronly.iss
- samples/SimpleOpenGL/CMakeLists.txt
- samples/SimpleOpenGL/Sample_SimpleOpenGL.c
- samples/SimpleTexturedDirectx11/CMakeLists.txt
- samples/SimpleTexturedOpenGL/CMakeLists.txt
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/SimpleTexturedOpenGL.vcproj
- samples/SimpleTexturedOpenGL/SimpleTexturedOpenGL/src/model_loading.cpp
- test/CMakeLists.txt
- tools/assimp_cmd/CMakeLists.txt
- tools/assimp_view/CMakeLists.txt

</details>



This section provides a high-level overview of the utility applications and code-generation scripts that are distributed with Assimp. These tools serve as practical examples of how to use Assimp in various contexts and offer convenient ways to inspect, process, and generate code related to 3D asset handling.

This page acts as a parent page linking to more detailed child pages covering:

- The **Assimp Viewer**, a Windows DirectX 9-based model visualization tool.
- The **Command-Line Tools** suite, providing a range of subcommands for working with model files.
- The **Code Generation Scripts**, which automate generation of source code for specific importers and format support.

## Overview of Tools and Utilities

Assimp ships with multiple tools that complement its core library functionality:

| Tool / Utility         | Description                                             | Details Page  |
|-----------------------|---------------------------------------------------------|--------------|
| **Assimp Viewer**      | A Windows application leveraging Direct3D 9 to visualize and inspect 3D models with GUI controls for rendering options, materials, animation, and scene navigation. | See [Assimp Viewer](#5.1) |
| **Command-line Tools** | A set of utilities exposing various Assimp import/export features through terminal commands with subcommands like `info`, `dump`, `extract`, and `cmpdump`. Useful for scripting, debugging, and regression testing. | See [Command-Line Tools](#5.2) |
| **Code Generation Scripts** | Scripts and generators under the `scripts/` directory that automate generation of importers and related code for complex formats (e.g., STEP/IFC, Blender DNA, Ogre). | See [Code Generation Scripts](#5.3) |

The following diagram associates the natural language tool names to their code entities and their role in the system:

```mermaid
flowchart LR
    CoreLib["Assimp Core Library\n(code/, include/)"]

    subgraph Tools_and_Scripts
        AssimpViewer["Assimp Viewer\n(tools/assimp_view)"]
        AssimpCmd["Command-line Tools\n(tools/assimp_cmd)"]
        CodeGen["Code Generation Scripts\n(scripts/)"]
    end

    CoreLib --> AssimpViewer
    CoreLib --> AssimpCmd
    CoreLib --> CodeGen
```

Sources: [tools/assimp_view/CMakeLists.txt:36-114](), [tools/assimp_cmd/CMakeLists.txt:36-80](), [doc/dox_cmd.h:29-153]().

---

## 5.1. Assimp Viewer

The Assimp Viewer is a Windows GUI application that serves as a practical demonstration of Assimp's import capabilities combined with real-time rendering. It uses Direct3D 9 for graphics and provides a broad range of features for exploring loaded 3D scenes.

### Highlights:

- Loads any format supported by Assimp and shows scenes including meshes, materials, textures, lights, and cameras.
- Provides options to view wireframe, normals visualization, skeleton overlay, and animation playback.
- Allows users to modify import post-processing settings.
- Provides a hierarchical scene browser showing nodes and meshes.
- Displays detailed model statistics.
- Supports drag-and-drop model loading and multiple rendering options.

### Code Architecture Overview

```mermaid
flowchart TD
    UI["User Interface (Windows Dialog)"]
    D3D["Direct3D 9 Renderer"]
    MaterialMgr["CMaterialManager"]
    AssetHelper["AssetHelper (Scene & Mesh Helpers)"]
    AnimationSys["SceneAnimator & AnimEvaluator"]
    DisplaySys["Display Controller (CDisplay)"]
    LogWindow["Log Display Windows"]
    PostProcessing["Post-processing Options"]

    CoreAssimp["Assimp Import System"]

    UI --> DisplaySys
    UI --> LogWindow
    UI --> PostProcessing
    DisplaySys --> D3D
    DisplaySys --> AssetHelper
    AssetHelper --> CoreAssimp
    AssetHelper --> MaterialMgr
    AssetHelper --> AnimationSys
    MaterialMgr --> D3D
    AnimationSys --> DisplaySys
```

For implementation detail and usage instructions, see the child page [Assimp Viewer](#5.1).

Sources: [tools/assimp_view/assimp_view.cpp:41-95](), [tools/assimp_view/assimp_view.cpp:147-282](), [tools/assimp_view/Display.cpp:59-103](), [tools/assimp_view/assimp_view.rc:56-108]().

---

## 5.2. Command-Line Tools

Assimp offers a versatile command-line interface encapsulated in the `assimp` executable (sometimes named `assimp_cmd`). This tool exposes multiple subcommands for inspecting and manipulating 3D model files.

### Key Subcommands:

| Subcommand | Functionality                                       | Basic Command Syntax                   |
|------------|---------------------------------------------------|--------------------------------------|
| `version`  | Display Assimp version information                 | `assimp version`                     |
| `help`     | Show help and details on commands                  | `assimp help`                        |
| `info`     | Load a model and output detailed statistics        | `assimp info <file> [-r]`            |
| `dump`     | Generate a human-readable or binary dump of a model | `assimp dump <file> [options]`        |
| `extract`  | Extract embedded textures from a model             | `assimp extract <file> [options]`     |
| `cmpdump`  | Compare two dump files for regression testing      | `assimp cmpdump <actual> <expected>` |

### Usage Flow

```mermaid
flowchart LR
    CmdParse["Parse Command-line Arguments"]
    LoadModel["Load Model with Assimp API"]
    ProcessCmd["Execute Command (info, dump, extract, cmpdump)"]
    OutputResults["Produce Output (text, binary files, stats)"]

    CmdParse --> LoadModel
    LoadModel --> ProcessCmd
    ProcessCmd --> OutputResults
```

Each subcommand interfaces directly with the Assimp core library to perform operations like inspecting mesh data, dumping scene contents, or extracting textures. For detailed usage and options for each subcommand, consult the child page [Command-Line Tools](#5.2).

Sources: [tools/assimp_cmd/CMakeLists.txt:36-80](), [doc/dox_cmd.h:29-173]().

---

## 5.3. Code Generation Scripts

Assimp includes several scripts and automated generators located in the `scripts/` directory. These support developers by automating the creation of source code needed for complex format importers or data structure bindings.

### Key Areas Supported:

- **STEP/IFC Reader Generation**: Automation scripts generate C++ code for STEP-based IFC import support.
- **Blender DNA Generation**: Scripts convert Blender DNA (the structure description for Blender .blend files) into Assimp-readable C++ code, facilitating Blender support.
- **Ogre Importer Scripts**: Scripts that assist in generating the Ogre 3D importer and related material/export code.

The code generation system allows the Assimp project to maintain complex format support more easily by avoiding manual, error-prone code replication. For more information on the scripts, dependencies, and usage, see the child page [Code Generation Scripts](#5.3).

Sources: [doc/dox_cmd.h:100-153](), [code/CMakeLists.txt:72-110]() — referencing scripts indirectly; precise script files are in `scripts/` (not shown here).

---

# Summary

Assimp's Tools and Utilities package provides a triad of user-facing and developer-oriented support:

- The **Viewer** offers an interactive GUI model inspection environment.
- The **Command-line tools** enable batch processing and detailed model analysis.
- The **Code generation scripts** automate foundational code for complex format importers.

This layered approach allows users of all levels to effectively utilize and extend Assimp's rich format support.

---

For detailed documentation on each component, please see the following child pages:

- [Assimp Viewer](#5.1)
- [Command-Line Tools](#5.2)
- [Code Generation Scripts](#5.3)

---

