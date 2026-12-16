<!-- source: DeepWiki mcp.deepwiki.com · repo panda3d/panda3d · page 7 Deployment and Distribution · fetched 2026-11-12 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- direct/src/dist/FreezeTool.py
- direct/src/dist/_android.py
- direct/src/dist/commands.py
- direct/src/dist/installers.py
- direct/src/dist/pefile.py
- direct/src/dist/pfreeze.py
- dtool/src/dtoolutil/load_dso.cxx
- dtool/src/dtoolutil/load_dso.h
- makepanda/installer.nsi
- makepanda/installpanda.py
- makepanda/makepackage.py
- makepanda/makepanda.py
- makepanda/makepandacore.py
- makepanda/makewheel.py
- makepanda/pstats.desktop
- panda/src/android/PandaActivity.java
- panda/src/android/PythonActivity.java
- panda/src/android/android_native_app_glue.c
- panda/src/android/android_native_app_glue.h
- panda/src/android/config_android.cxx
- panda/src/android/config_android.h
- panda/src/android/jni_PandaActivity.cxx
- panda/src/android/p3android_composite1.cxx
- panda/src/express/zipArchive.cxx
- panda/src/express/zipArchive.h
- pandatool/src/deploy-stub/NativeInvocationHandler.java
- pandatool/src/deploy-stub/android_main.cxx
- pandatool/src/deploy-stub/android_support.cxx
- pandatool/src/deploy-stub/deploy-stub.c
- samples/asteroids/requirements.txt
- samples/asteroids/setup.py
- tests/build_samples.py
- tests/express/cert.pem
- tests/express/private.pem
- tests/express/test_zip.py
- tests/main.py
- tests/requirements.txt
- tests/setup.py

</details>



This document explains how to package and distribute Panda3D applications to end-users across different platforms. It covers the tools and processes for converting your Python application into standalone executables or installable packages for Windows, macOS, Linux, and Android platforms.

For information about the build system used to build Panda3D itself, see [Build System](#2).

## Overview of the Deployment System

Panda3D's deployment system allows developers to package their applications for distribution to end-users. The system handles the complexities of:

1. **Freezing** - Converting Python modules into standalone executables
2. **Asset Management** - Packaging game assets along with code
3. **Platform-specific Packaging** - Creating platform-appropriate distributions
4. **Virtual File System Integration** - Allowing access to packaged assets

```mermaid
flowchart TD
    A["Setup.py Configuration"] --> B["build_apps Command"]
    B --> C["Freezing Python Code"]
    B --> D["Asset Collection"]
    B --> E["Dependency Resolution"]
    
    C --> F["Platform-specific Packaging"]
    D --> F
    E --> F
    
    F --> G1["Windows EXE/Installer"]
    F --> G2["macOS App Bundle"]
    F --> G3["Linux Package"]
    F --> G4["Android APK/AAB"]
    
    subgraph "Key Components"
        H1["FreezeTool"] --- C
        H2["deploy-stub"] --- C
        H3["VFSImporter"] --- D
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style F stroke-width:2px
```

Sources:
- [direct/src/dist/commands.py:284-636]()
- [direct/src/dist/FreezeTool.py:1-50]()

## Core Concepts

### The Freezing Process

"Freezing" is the process of converting Python modules into a form that can be packaged into a standalone executable. This process:

1. Analyzes module dependencies to determine what to include
2. Compiles Python modules to bytecode
3. Bundles the bytecode in a format that can be loaded at runtime
4. Generates a stub executable that acts as the entry point

```mermaid
flowchart TD
    A["Python Application"] --> B["Module Finder"]
    B --> C["Module Dependencies"]
    C --> D["FreezeTool"]
    
    D --> E["Generated Code"]
    D --> F["Frozen Modules"]
    
    E --> G["Compilation"]
    F --> G
    
    G --> H["Standalone Executable"]
    
    I["deploy-stub.c"] --> H
    
    subgraph "Additional Resources"
        J["Asset Files"]
        K["Python Runtime"]
        L["Panda3D Libraries"]
    end
    
    J --> H
    K --> H
    L --> H
```

Sources:
- [direct/src/dist/FreezeTool.py:754-815]()
- [pandatool/src/deploy-stub/deploy-stub.c:380-552]()

### Virtual File System and Module Importing

The deployed applications use Panda3D's virtual file system (VFS) to access files, which provides a unified interface across platforms and allows accessing files embedded in the application package.

```mermaid
flowchart TD
    A["Python Import System"] --> B["VFSImporter"]
    B --> C["Virtual File System"]
    
    C --> D["Regular Files"]
    C --> E["Embedded Files"]
    C --> F["Multifiles"]
    
    G["Application"] --> A
    
    H["Game Assets"] --> C
    I["Configuration Files"] --> C
    J["Python Modules"] --> C
    
    subgraph "Runtime Components"
        K["FileLoader"]
        L["StreamReader/Writer"]
        M["Path Resolution"]
    end
    
    C --> K
    K --> L
    C --> M
```

Sources:
- [direct/src/showbase/VFSImporter.py:1-30]()
- [direct/src/stdpy/file.py:1-25]()

## Setting Up Deployment

### Basic Setup with setup.py

To deploy a Panda3D application, you need to create a `setup.py` file that configures the deployment options:

```python
from setuptools import setup

setup(
    name="myapp",
    options = {
        'build_apps': {
            'include_patterns': [
                '**/*.png',
                '**/*.jpg',
                '**/*.egg',
            ],
            'gui_apps': {
                'myapp': 'main.py',
            },
            'plugins': [
                'pandagl',
                'p3openal_audio',
            ],
            'platforms': [
                'manylinux2014_x86_64',
                'macosx_10_9_x86_64',
                'win_amd64'
            ]
        }
    }
)
```

This basic configuration specifies:
- The application name and entry point
- Asset files to include
- Required Panda3D plugins
- Target platforms

Sources:
- [samples/asteroids/setup.py:1-23]()
- [direct/src/dist/commands.py:284-508]()

### Building and Distributing

To build your application and create distributable packages:

1. **Build the application**:
   ```
   python setup.py build_apps
   ```

2. **Create distributable packages**:
   ```
   python setup.py bdist_apps
   ```

These commands process your application according to the configuration in `setup.py`.

Sources:
- [direct/src/dist/commands.py:565-637]()
- [tests/build_samples.py:1-33]()

## Deployment Architecture

The deployment system consists of several key components that work together:

```mermaid
graph TD
    subgraph "Build and Packaging System"
        A["commands.py"] -->|extends| B["setuptools"]
        A -->|calls| C["FreezeTool"]
        A -->|uses| D["installers.py"]
        D -->|creates platform packages| D1["Windows NSIS"]
        D -->|creates platform packages| D2["macOS DMG"]
        D -->|creates platform packages| D3["Linux Tarball"]
        D -->|creates platform packages| D4["Android AAB"]
    end
    
    subgraph "Runtime Components"
        E["deploy-stub"] -->|loads| F["Frozen Modules"]
        E -->|initializes| G["Python Interpreter"]
        G -->|imports from| H["VFSImporter"]
        H -->|reads| I["Virtual File System"]
    end
    
    C -->|generates| F
    C -->|configures| E
    
    subgraph "Support Libraries"
        J["pefile.py"] -->|manipulates| K["Windows PE Files"]
        L["icon.py"] -->|creates| M["Application Icons"]
    end
    
    D -->|uses| J
    D -->|uses| L
```

Sources:
- [direct/src/dist/commands.py]()
- [direct/src/dist/FreezeTool.py]()
- [pandatool/src/deploy-stub/deploy-stub.c]()
- [direct/src/showbase/VFSImporter.py]()

## Configuration Options

The `build_apps` command offers many configuration options to customize your deployment:

| Option | Description |
|--------|-------------|
| `gui_apps` | Dictionary mapping app names to their main Python files for GUI applications |
| `console_apps` | Dictionary mapping app names to their main Python files for console applications |
| `include_patterns` | List of glob patterns for files to include in the distribution |
| `exclude_patterns` | List of glob patterns for files to exclude from the distribution |
| `include_modules` | Dictionary mapping app names to lists of Python modules to include |
| `exclude_modules` | Dictionary mapping app names to lists of Python modules to exclude |
| `platforms` | List of platforms to build for (e.g., 'manylinux2014_x86_64', 'win_amd64') |
| `plugins` | List of Panda3D plugins to include (e.g., 'pandagl', 'p3openal_audio') |
| `requirements_path` | Path to requirements.txt for dependencies |
| `use_optimized_wheels` | Whether to use optimized wheels for better performance |
| `log_filename` | Path to log file for the application |
| `icons` | Dictionary mapping app names to icon file paths |

Sources:
- [direct/src/dist/commands.py:284-354]()
- [direct/src/dist/commands.py:390-566]()

## Platform-Specific Features

### Windows Deployment

Windows deployment creates standalone `.exe` files and optionally NSIS installers. Special features include:

- PE file manipulation for icons and resources
- Support for GPU preferences (NVIDIA/AMD)
- DLL management

Sources:
- [direct/src/dist/commands.py:718-737]()
- [direct/src/dist/installers.py:79-199]()
- [direct/src/dist/pefile.py:1-35]()

### macOS Deployment

macOS deployment creates `.app` bundles with the proper structure:

- Generates Info.plist automatically
- Organizes files into Contents/MacOS, Contents/Resources, and Contents/Frameworks
- Creates application icons as .icns files

Sources:
- [direct/src/dist/commands.py:739-791]()
- [direct/src/dist/icon.py:146-272]()

### Linux Deployment

Linux deployment creates standalone executables or distributable archives:

- Supports various archive formats (tar.gz, tar.bz2, etc.)
- Preserves executable permissions

Sources:
- [direct/src/dist/installers.py:14-77]()

### Android Deployment

Android deployment creates APK or AAB files:

- Handles Android manifest generation
- Supports multiple ABIs (arm64-v8a, armeabi-v7a, etc.)
- Configures application properties

Sources:
- [direct/src/dist/commands.py:583-628]()
- [direct/src/dist/commands.py:793-890]()
- [direct/src/dist/_android.py:216-285]()

## Asset Management

Assets are a crucial part of any application. Panda3D's deployment system provides several ways to include and access assets:

### Including Assets

Assets are included using the `include_patterns` option, which accepts glob patterns:

```python
'include_patterns': [
    '**/*.png',
    '**/*.jpg',
    '**/*.egg',
    'models/**',
    'audio/**',
]
```

This tells the build system which files to include in the package.

Sources:
- [direct/src/dist/commands.py:308-310]()
- [samples/asteroids/setup.py:7-11]()

### Accessing Assets at Runtime

In a deployed application, assets are accessed through Panda3D's virtual file system:

```python
from direct.stdpy import file
from panda3d.core import Filename, VirtualFileSystem

# Load a texture
texture = loader.loadTexture("textures/mytexture.png")

# Open a config file
with file.open("config/settings.txt") as f:
    settings = f.read()
```

The virtual file system makes it transparent whether files are on disk or embedded in the application.

Sources:
- [direct/src/stdpy/file.py:21-100]()
- [direct/src/showbase/VFSImporter.py:42-105]()

## Advanced Topics

### Custom Module Freezing

You can customize how modules are frozen by using the include_modules and exclude_modules options:

```python
'include_modules': {
    'myapp': ['numpy', 'scipy.special'],
},
'exclude_modules': {
    'myapp': ['tkinter', 'unittest'],
}
```

This is useful for controlling exactly which Python modules are included in your application.

Sources:
- [direct/src/dist/FreezeTool.py:74-105]()
- [direct/src/dist/commands.py:437-446]()

### Dependency Management

The build system resolves dependencies from a requirements.txt file:

```python
'requirements_path': 'requirements.txt',
'use_optimized_wheels': True,
'optimized_wheel_index': 'https://archive.panda3d.org/simple/opt'
```

These options control how dependencies are resolved and which versions are used.

Sources:
- [direct/src/dist/commands.py:636-709]()
- [samples/asteroids/requirements.txt:1-2]()

### Customizing the Deploy Stub

The deploy-stub is the C program that loads the frozen modules and starts the Python interpreter. It can be customized by setting environment variables:

- `PYTHONINSPECT`: Enter interactive mode after running the main script (in debug builds)
- `PYTHONUNBUFFERED`: Run with unbuffered I/O

Sources:
- [pandatool/src/deploy-stub/deploy-stub.c:380-430]()

## Conclusion

Panda3D's deployment system provides a comprehensive solution for packaging and distributing applications across platforms. By using the `build_apps` and `bdist_apps` commands, developers can create standalone applications that include all necessary code, assets, and dependencies.

For more detailed information on specific aspects of deployment, see:
- [FreezeTool and Application Deployment](#7.1)
- [Packaging System](#7.2)
- [Cross-platform Deployment](#7.3)

---

