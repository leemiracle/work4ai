<!-- source: DeepWiki mcp.deepwiki.com · repo cocos2d/cocos2d-x · page 7 Project Organization · fetched 2026-11-12 -->

# Project Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/CMakeLists.txt
- cocos/scripting/lua-bindings/manual/lua_module_register.h
- external/config.json
- setup.py
- templates/cocos2dx_files.json
- tests/cpp-empty-test/.cocos-project.json
- tests/cpp-tests/.cocos-project.json
- tests/cpp-tests/Classes/controller.cpp
- tests/cpp-tests/Classes/controller.h
- tests/cpp-tests/Classes/tests.h
- tests/lua-empty-test/.cocos-project.json
- tests/lua-tests/.cocos-project.json

</details>



This page explains how projects are structured in Cocos2d-x, including the templating system, configuration files, and directory conventions. Understanding this organization is essential for effectively creating, maintaining, and building Cocos2d-x projects. For information about building projects with the build system, see [Build System](#6.2), and for details on the command-line tools for project management, see [Cocos2d-console](#6.1).

## Environment Variables and Initial Setup

Cocos2d-x relies on several environment variables to locate resources and tools. These variables are set during installation using the `setup.py` script.

```mermaid
flowchart TD
    subgraph "Environment Variables"
        COCOS_X_ROOT["COCOS_X_ROOT<br>(Engine Root Directory)"]
        COCOS_CONSOLE_ROOT["COCOS_CONSOLE_ROOT<br>(Console Tools Directory)"]
        COCOS_TEMPLATES_ROOT["COCOS_TEMPLATES_ROOT<br>(Templates Directory)"]
        ANDROID_SDK_ROOT["ANDROID_SDK_ROOT<br>(Optional - Android SDK)"]
        NDK_ROOT["NDK_ROOT<br>(Optional - Android NDK)"]
    end
    
    Setup["setup.py"] --> COCOS_X_ROOT
    Setup --> COCOS_CONSOLE_ROOT
    Setup --> COCOS_TEMPLATES_ROOT
    Setup --> ANDROID_SDK_ROOT
    Setup --> NDK_ROOT
    
    COCOS_TEMPLATES_ROOT --> Templates["Project Templates"]
    COCOS_CONSOLE_ROOT --> Tools["cocos Command-line Tools"]
    
    Templates --> NewProject["New Project Creation"]
    Tools --> NewProject
```

Sources: [setup.py:58-62](), [setup.py:448-513]()

The environment setup is handled automatically by the `setup.py` script, which:
- Sets `COCOS_X_ROOT` pointing to the root directory of the Cocos2d-x installation
- Sets `COCOS_CONSOLE_ROOT` pointing to the console tools directory
- Sets `COCOS_TEMPLATES_ROOT` pointing to the templates directory
- Optionally sets Android-related variables if developing for Android

## Project Configuration File

Every Cocos2d-x project contains a `.cocos-project.json` file that defines its structure, type, and platform-specific settings.

Example structure of a `.cocos-project.json` file:

```json
{
    "win32_cfg": {
        "project_path": "proj.win32",
        "project_name": "project-name"
    },
    "ios_cfg": {
        "project_path": "proj.ios",
        "project_name": "project-name"
    },
    "project_type": "cpp",
    "android_cfg": {
        "project_path": "proj.android",
        "studio_proj_path": "proj.android-studio"
    },
    "engine_dir": "../../"
}
```

This configuration file is used by the Cocos2d-console tools to:
- Identify the project type (C++, Lua, JS)
- Locate platform-specific project files
- Determine the relative path to the engine
- Set project names for different platforms

Sources: [tests/cpp-empty-test/.cocos-project.json:1-24](), [tests/cpp-tests/.cocos-project.json:1-24](), [tests/lua-empty-test/.cocos-project.json:1-29](), [tests/lua-tests/.cocos-project.json:1-29]()

## Project Structure Overview

Cocos2d-x projects follow a standardized directory structure that organizes source code, resources, and platform-specific project files.

```mermaid
flowchart TD
    Root["Project Root"] --> Classes["Classes/<br>(C++ Source Code)"]
    Root --> Resources["Resources/<br>(Game Assets)"]
    Root --> ProjDirs["Platform-specific<br>Project Directories"]
    
    ProjDirs --> ProjWin["proj.win32/<br>(Visual Studio)"]
    ProjDirs --> ProjIOS["proj.ios/<br>(Xcode - iOS)"]
    ProjDirs --> ProjMac["proj.mac/<br>(Xcode - macOS)"]
    ProjDirs --> ProjAndroid["proj.android/<br>(Eclipse)"]
    ProjDirs --> ProjAndroidStudio["proj.android-studio/<br>(Android Studio)"]
    ProjDirs --> ProjLinux["proj.linux/<br>(CMake)"]
    
    Classes --> AppDelegate["AppDelegate<br>(Application Entry)"]
    Classes --> GameClasses["Game-specific<br>Classes"]
    
    Resources --> Images["Images"]
    Resources --> Sounds["Sounds"]
    Resources --> Fonts["Fonts"]
    Resources --> DataFiles["Data Files"]
    
    Root --> CocosProjJson[".cocos-project.json<br>(Project Configuration)"]
```

Sources: [tests/cpp-tests/.cocos-project.json:2-22](), [tests/lua-tests/.cocos-project.json:2-27]()

## Template System

The template system provides starter projects that serve as the foundation for new Cocos2d-x applications. Templates are stored in the `templates` directory, which is referenced by the `COCOS_TEMPLATES_ROOT` environment variable.

```mermaid
flowchart TD
    subgraph "Template System"
        TemplatesRoot["templates/"] --> CPPTemplates["cpp-template-default/<br>C++ Templates"]
        TemplatesRoot --> LuaTemplates["lua-template-default/<br>Lua Templates"]
        TemplatesRoot --> JSTemplates["js-template-default/<br>JavaScript Templates"]
        TemplatesRoot --> CocosList["cocos2dx_files.json<br>(Engine Files Manifest)"]
    end
    
    subgraph "Console Tools"
        CocosCmd["cocos command"] --> CreateCmd["cocos new"]
    end
    
    CreateCmd --> |"Uses templates to<br>create new projects"| TemplatesRoot
    
    CPPTemplates --> |"Copy"| NewCPPProject["New C++ Project"]
    LuaTemplates --> |"Copy"| NewLuaProject["New Lua Project"]
    JSTemplates --> |"Copy"| NewJSProject["New JS Project"]
    CocosList --> |"Lists files to<br>include from engine"| NewCPPProject
    CocosList --> |"Lists files to<br>include from engine"| NewLuaProject
    CocosList --> |"Lists files to<br>include from engine"| NewJSProject
```

Sources: [templates/cocos2dx_files.json:1-1000](), [setup.py:493-513]()

The `cocos2dx_files.json` is a comprehensive manifest that lists all the engine files that should be included when creating a new project. This ensures that projects have access to all necessary engine components.

## Project Types and Scripting Interfaces

Cocos2d-x supports multiple programming language interfaces for development:

```mermaid
flowchart TD
    subgraph "Project Types"
        CPP["C++ Projects"]
        Lua["Lua Projects"]
        JS["JavaScript Projects"]
    end
    
    subgraph "Engine Core (C++)"
        CoreEngine["Cocos2d-x Engine<br>C++ Implementation"]
    end
    
    subgraph "Bindings"
        LuaBindings["Lua Bindings"]
        JSBindings["JavaScript Bindings"]
    end
    
    CoreEngine --> CPP
    CoreEngine --> LuaBindings --> Lua
    CoreEngine --> JSBindings --> JS
```

Sources: [cocos/scripting/lua-bindings/CMakeLists.txt:1-191](), [cocos/scripting/lua-bindings/manual/lua_module_register.h:1-34]()

Different project types use different configuration approaches:

| Project Type | Configuration | Scripting Engine | Main File |
| ------------ | ------------ | ---------------- | --------- |
| C++ | Native C++ with direct engine access | None (direct C++) | `AppDelegate.cpp` |
| Lua | C++ core with Lua bindings | Lua | `main.lua` |
| JavaScript | C++ core with JS bindings | JavaScript (JSB) | `main.js` |

Sources: [tests/cpp-empty-test/.cocos-project.json:14](), [tests/lua-empty-test/.cocos-project.json:17-18]()

## Test Organization

The test projects in Cocos2d-x demonstrate the recommended project organization patterns and provide examples for various engine features.

```mermaid
classDiagram
    class TestList {
        +std::string _childTestNames
        +std::vector<callbackFunction> _testCallbacks
        +runThisTest()
        +addTest(name, callback)
    }
    
    class TestSuite {
        +std::string _childTestNames
        +std::vector<callbackFunction> _testCallbacks
        +runThisTest()
        +addTestCase(name, callback)
    }
    
    class TestCase {
        +TestSuite* _parentTest
        +runThisTest()
        +getDuration()
        +getTestCaseName()
    }
    
    TestList <-- TestSuite: parent-child
    TestSuite <-- TestCase: parent-child
```

Sources: [tests/cpp-tests/Classes/controller.h:34-36](), [tests/cpp-tests/Classes/controller.cpp:41-131](), [tests/cpp-tests/Classes/tests.h:1-121]()

The tests are organized hierarchically:
- `TestList`: A top-level collection of test categories
- `TestSuite`: A group of related test cases
- `TestCase`: Individual tests demonstrating specific functionality

This hierarchical organization is also recommended for structuring large Cocos2d-x projects, with logical grouping of related features.

## Third-Party Libraries Management

Cocos2d-x manages third-party dependencies through a separate repository, referenced by the `external/config.json` file.

```mermaid
flowchart LR
    subgraph "Project Structure"
        ProjectRoot["Project Root"]
        External["external/"]
        Config["external/config.json"]
    end
    
    subgraph "Remote Repository"
        ThirdPartyRepo["cocos2d-x-3rd-party-libs-bin"]
    end
    
    Config --> |"References"| ThirdPartyRepo
    ThirdPartyRepo --> |"Downloaded to"| External
```

Sources: [external/config.json:1-10]()

The `external/config.json` file contains:
- The version of third-party libraries
- The repository name where libraries are stored
- The parent repository URL
- Optional directory moving instructions

## Platform-Specific Project Files

Each platform supported by Cocos2d-x has its own project directory with specific build files and settings.

| Platform | Directory | Build System | IDE |
| -------- | --------- | ----------- | --- |
| Windows | proj.win32 | Visual Studio | Visual Studio |
| iOS | proj.ios | Xcode | Xcode |
| macOS | proj.mac | Xcode | Xcode |
| Android (legacy) | proj.android | Ant | Eclipse |
| Android (modern) | proj.android-studio | Gradle | Android Studio |
| Linux | proj.linux | CMake | Various |

Sources: [tests/cpp-tests/.cocos-project.json:2-22](), [tests/lua-tests/.cocos-project.json:2-27]()

## Common Directory Structure of a Cocos2d-x Project

A typical Cocos2d-x project has this structure:

```
project-root/
├── Classes/                  # C++ source code
│   ├── AppDelegate.cpp       # Application entry point
│   ├── AppDelegate.h
│   └── [Game-specific .cpp/.h files]
├── Resources/                # Game assets
│   ├── fonts/
│   ├── images/
│   ├── music/
│   ├── sfx/
│   └── [Other asset files]
├── proj.win32/              # Windows project files
├── proj.ios/                # iOS project files
├── proj.mac/                # macOS project files
├── proj.android/            # Eclipse Android project
├── proj.android-studio/     # Android Studio project
├── proj.linux/              # Linux project files
└── .cocos-project.json      # Project configuration
```

For Lua or JavaScript projects, additional directories for scripts are included:

```
# For Lua projects
project-root/
├── src/                     # Lua script files
│   └── main.lua             # Lua entry point
├── res/                     # Resources
└── [Platform project directories]

# For JavaScript projects
project-root/
├── src/                     # JavaScript files
│   └── main.js              # JavaScript entry point
├── res/                     # Resources
└── [Platform project directories]
```

Sources: [tests/lua-empty-test/.cocos-project.json:17-18](), [tests/cpp-empty-test/.cocos-project.json:14]()

## Summary

Cocos2d-x's project organization is designed to support cross-platform development while maintaining clear separation between:

1. Game-specific code (in `Classes/`)
2. Resources (in `Resources/` or `res/`)
3. Platform-specific project files (in `proj.*` directories)
4. Scripting code (for Lua/JS projects, in `src/`)

The `.cocos-project.json` file serves as the central configuration that ties these elements together, letting the Cocos2d-console tools correctly handle the project across different platforms. The template system provides consistent starting points for new projects, ensuring proper organization from the beginning.