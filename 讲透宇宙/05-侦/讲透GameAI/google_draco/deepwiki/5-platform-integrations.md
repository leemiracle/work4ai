<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 5 Platform Integrations · fetched 2026-11-12 -->

# Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- javascript/npm/draco3d/package.json
- javascript/npm/draco3dgltf/package.json
- maya/draco_maya_wrapper_macos.tar.bz
- maya/draco_maya_wrapper_windows.tar.bz
- src/draco/core/draco_version.h
- src/draco/scene/scene_utils.cc
- src/draco/scene/scene_utils.h
- unity/Plugin/libdracodec_unity_android.tar.bz
- unity/Plugin/libdracodec_unity_ios.tar.bz
- unity/Plugin/libdracodec_unity_macos.tar.bz

</details>



This page provides an overview of how the Draco compression library can be integrated with various platforms and software frameworks. It covers the official platform-specific implementations that extend Draco's core compression functionality to different environments.

For information about the core compression algorithms, see [Core Library Architecture](#3). For details on web-specific JavaScript APIs, see [Web Integration](#4).

## Overview of Integration Options

Draco provides several methods for integrating its compression technology across different platforms and environments:

Title: Draco Platform Architecture
```mermaid
flowchart TD
    subgraph "Core_Draco_Library"
        Encoder["Encoder"]
        Decoder["Decoder"]
        Transcoder["Transcoder [DRACO_TRANSCODER_SUPPORTED]"]
    end
    
    subgraph "Platform_Integrations"
        Web["Web Integration"]
        Maya["Maya Plugin"]
        Unity["Unity Plugin"]
        CMD["Command Line Tools"]
    end
    
    subgraph "Distribution_Formats"
        CPP["C++ Library"]
        JS["JavaScript API"]
        WASM["WebAssembly Module"]
        NPM["NPM Packages"]
        Plugins["Binary Plugins (.tar.bz)"]
    end
    
    Encoder --> CPP
    Decoder --> CPP
    Transcoder --> CPP
    
    CPP --> CMD
    CPP --> Maya
    CPP --> Unity
    
    CPP --> WASM
    WASM --> Web
    JS --> Web
    
    Web --> NPM
    Maya --> Plugins
    Unity --> Plugins
```
Sources: [src/draco/scene/scene_utils.h:20-27](), [javascript/npm/draco3d/package.json:1-21]()

## Web Integration

Draco provides comprehensive web integration through JavaScript and WebAssembly, allowing efficient decompression of 3D models in web browsers. Two primary NPM packages are available:

- **draco3d**: Full implementation containing all Draco features for meshes and point clouds [javascript/npm/draco3d/package.json:2-5]().
- **draco3dgltf**: A specialized version optimized for the glTF Draco mesh compression extension [javascript/npm/draco3dgltf/package.json:2-5]().

The library versioning is synchronized across these platforms, currently at version `1.5.7` [src/draco/core/draco_version.h:21]().

Sources: [javascript/npm/draco3d/package.json:1-21](), [javascript/npm/draco3dgltf/package.json:1-21](), [src/draco/core/draco_version.h:15-25]()

## Maya Plugin

The Maya plugin enables Maya users to import and export Draco-compressed 3D models directly within the Maya environment.

For details, see [Maya Plugin](#5.1).

Title: Maya Wrapper Data Flow
```mermaid
flowchart TD
    subgraph "Maya_Host"
        MUI["Maya UI"]
        PyEnv["Python Environment"]
    end

    subgraph "Draco_Maya_Wrapper"
        Wrapper["draco_maya_wrapper"]
        DrcMesh["struct Drc2PyMesh"]
        DecodeFn["drc2py_decode()"]
        EncodeFn["drc2py_encode()"]
    end

    subgraph "Draco_Core_Entities"
        DrMesh["draco::Mesh"]
        DrEncoder["draco::Encoder"]
        DrDecoder["draco::Decoder"]
    end

    MUI --> PyEnv
    PyEnv --> Wrapper
    Wrapper --> DrcMesh
    DrcMesh <--> DecodeFn
    DrcMesh <--> EncodeFn
    DecodeFn --> DrDecoder
    EncodeFn --> DrEncoder
    DrDecoder --> DrMesh
    DrEncoder --> DrMesh
```
Sources: [maya/draco_maya_wrapper_windows.tar.bz](), [maya/draco_maya_wrapper_macos.tar.bz]()

The plugin utilizes a wrapper to facilitate the transfer of geometric data (vertices, faces, normals, and UVs) between Maya's internal representation and Draco's compressed format. Binary distributions are provided for both Windows and macOS.

Sources: [maya/draco_maya_wrapper_windows.tar.bz](), [maya/draco_maya_wrapper_macos.tar.bz]()

## Unity Integration

Draco provides a Unity plugin to enable high-performance decompression within Unity projects, supporting a wide range of mobile and desktop platforms.

For details, see [Unity Integration](#5.2).

Title: Unity Native Plugin Architecture
```mermaid
flowchart TD
    subgraph "Unity_Engine"
        CS["C# Scripts / Unity API"]
        PluginImport["Native Plugin Importer"]
    end

    subgraph "Native_Binaries"
        Android["libdracodec_unity_android.so"]
        IOS["libdracodec_unity_ios.a"]
        MacOS["libdracodec_unity_macos.bundle"]
    end

    subgraph "Draco_Native_Core"
        UnityDecoder["Draco Unity Decoder Entry Point"]
    end

    CS --> PluginImport
    PluginImport --> Android
    PluginImport --> IOS
    PluginImport --> MacOS
    Android --> UnityDecoder
    IOS --> UnityDecoder
    MacOS --> UnityDecoder
```
Sources: [unity/Plugin/libdracodec_unity_android.tar.bz](), [unity/Plugin/libdracodec_unity_ios.tar.bz](), [unity/Plugin/libdracodec_unity_macos.tar.bz]()

The integration relies on platform-specific native libraries:
* `libdracodec_unity_android` for Android devices [unity/Plugin/libdracodec_unity_android.tar.bz]().
* `libdracodec_unity_ios` for iOS devices [unity/Plugin/libdracodec_unity_ios.tar.bz]().
* `libdracodec_unity_macos` for macOS development and deployment [unity/Plugin/libdracodec_unity_macos.tar.bz]().

Sources: [unity/Plugin/libdracodec_unity_android.tar.bz](), [unity/Plugin/libdracodec_unity_ios.tar.bz](), [unity/Plugin/libdracodec_unity_macos.tar.bz]()

## Scene and Transcoder Integration

For platforms requiring full scene graph support (like glTF processing), Draco includes a `Scene` subsystem. This is primarily used by the `draco_transcoder`.

The `SceneUtils` class provides high-level operations for these integrations:
* **MeshToScene**: Converts a `draco::Mesh` into a `draco::Scene` [src/draco/scene/scene_utils.h:113-114]().
* **InstantiateMesh**: Creates a specific mesh instance within a scene context [src/draco/scene/scene_utils.h:119-120]().
* **ComputeAllInstances**: Traverses the scene hierarchy to find all mesh placements and their global transforms [src/draco/scene/scene_utils.cc:36-49]().

This infrastructure allows integrations to handle complex assets with multiple materials and instanced geometry.

Sources: [src/draco/scene/scene_utils.h:27-158](), [src/draco/scene/scene_utils.cc:36-93]()

---

