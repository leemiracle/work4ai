<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Zygisk-Il2CppDumper · page 5 Building the Module · fetched 2026-11-16 -->

# Building the Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [build.gradle](build.gradle)
- [module.gradle](module.gradle)
- [module/build.gradle](module/build.gradle)

</details>



This page provides detailed instructions for building the Zygisk-Il2CppDumper module from source code. The document covers both automated and manual build methods, along with customization options for targeting specific games. For information about installing and using the built module, see [Installation and Usage](#6).

## Overview

Zygisk-Il2CppDumper can be built using two different approaches:

1. **GitHub Actions** - A simple, web-based method requiring no local development environment
2. **Android Studio** - A local build method offering more control and customization options

The following diagram illustrates the build workflow for both methods:

```mermaid
flowchart TD
    A["Source Code"] --> B{"Build Method"}
    
    B -->|"GitHub Actions"| C["Fork Repository"]
    B -->|"Android Studio"| D["Clone Repository"]
    
    C --> C1["Go to Actions Tab"]
    C1 --> C2["Run Build Workflow"]
    C2 --> C3["Input Game Package Name"]
    C3 --> C4["Download Artifact"]
    
    D --> D1["Edit game.h"]
    D1 --> D2["Run Gradle Task\n:module:assembleRelease"]
    D2 --> D3["Get ZIP from out/ folder"]
    
    C4 --> E["Magisk Module ZIP"]
    D3 --> E
    
    E --> F["Install in Magisk"]
```

Sources: [README.md:7-19](), [README.zh-CN.md:6-17]()

## Prerequisites

Before building the module, ensure you have:

- For GitHub Actions build:
  - A GitHub account
  - A fork of the Zygisk-Il2CppDumper repository

- For Android Studio build:
  - Android Studio (latest version recommended)
  - Android NDK (version 25.2.9519653 is used in the project)
  - JDK 11+
  - The package name of the target game

Sources: [module/build.gradle:11-11]()

## Module Structure

The built module follows the Magisk module structure with specific Zygisk components:

```mermaid
flowchart TD
    A["Magisk Module ZIP"] --> B["META-INF/"]
    A --> C["zygisk/"]
    A --> D["module.prop"]
    A --> E["customize.sh"]
    
    C --> C1["arm64-v8a.so"]
    C --> C2["armeabi-v7a.so"]
    C --> C3["x86.so"]
    C --> C4["x86_64.so"]
    
    D --> D1["id: zygisk_il2cppdumper"]
    D --> D2["name: Il2CppDumper"]
    D --> D3["version: v1.2.0"]
    D --> D4["versionCode: 1"]
    D --> D5["author: Perfare"]
    D --> D6["description: Il2CppDumper Zygisk version."]
```

Sources: [module/build.gradle:44-79](), [module.gradle:1-9]()

## Building with GitHub Actions

GitHub Actions provides a simple way to build the module without setting up a local development environment.

1. **Fork the repository**
   - Visit the [Zygisk-Il2CppDumper repository](https://github.com/Perfare/Zygisk-Il2CppDumper)
   - Click the "Fork" button in the top-right corner

2. **Access GitHub Actions**
   - Navigate to the "Actions" tab in your forked repository
   - In the left sidebar, click the "Build" workflow

3. **Run the workflow**
   - Above the list of workflow runs, select "Run workflow"
   - In the dialog that appears, enter the package name of your target game
   - Click "Run workflow" to start the build process

4. **Download the module**
   - Once the workflow completes (typically 2-5 minutes), click on the completed run
   - In the "Artifacts" section, download the ZIP file containing your built module

Sources: [README.md:9-15](), [README.zh-CN.md:8-13]()

## Building with Android Studio

Building locally with Android Studio gives you more control over the build process and allows for easier debugging and customization.

1. **Clone the repository**
   - Clone the repository using Git:
     ```
     git clone https://github.com/Perfare/Zygisk-Il2CppDumper.git
     ```
   - Or download and extract the source code ZIP from GitHub

2. **Configure the target game**
   - Open the project in Android Studio
   - Navigate to the `game.h` file
   - Modify the `GamePackageName` to match your target game's package name

3. **Build the module**
   - In Android Studio, open the Gradle sidebar (usually on the right)
   - Navigate to `module` > `Tasks` > `build` 
   - Run the `assembleRelease` task
   - Alternatively, run the following command in the terminal:
     ```
     ./gradlew :module:assembleRelease
     ```

4. **Locate the output**
   - The built module will be available in the `out` directory as a ZIP file
   - The filename will be in the format: `zygisk-il2cppdumper-v1.2.0-release.zip`

Sources: [README.md:16-19](), [README.zh-CN.md:14-17](), [module/build.gradle:84-85](), [build.gradle:30-31]()

## Build Process Details

The following diagram illustrates the technical build process that transforms the source code into a Magisk module:

```mermaid
flowchart TD
    A["Source Code"] --> B["CMake Build"]
    B --> C["Native Libraries (libil2cppdumper.so)"]
    C --> D["Prepare Magisk Files"]
    
    E["Template Files"] --> D
    F["Module Configuration"] --> D
    
    D --> G["Move Libraries to zygisk directory"]
    G --> H["Create ZIP Archive"]
    
    subgraph "Gradle Tasks"
        B
        C
        D["prepareMagiskFiles${variantCapped}"]
        G
        H["zip${variantCapped}"]
    end
```

Sources: [module/build.gradle:36-105]()

During the build process, the following key steps occur:

1. **Native compilation**: CMake compiles the C++ code into libraries for different architectures
2. **Module preparation**: Gradle tasks copy template files and configure the module properties
3. **Library organization**: The built libraries are moved to the appropriate Zygisk directories
4. **ZIP creation**: The final Magisk module ZIP is assembled

The build system supports multiple CPU architectures:
- arm64-v8a (64-bit ARM)
- armeabi-v7a (32-bit ARM)
- x86_64 (64-bit x86)
- x86 (32-bit x86)

Sources: [module/build.gradle:67-78]()

## Customizing the Target Game

To customize the module for a specific game, you need to modify the `GamePackageName` constant in the `game.h` file:

1. Open `game.h` in your code editor
2. Locate the `GamePackageName` definition
3. Replace the existing package name with your target game's package name
4. Save the file and rebuild the module

This constant is used by the module to determine which process to attach to and where to store the dumped data.

### Advanced Customization

For more advanced customization, you can modify:

- **Module metadata**: Edit `module.gradle` to change the module name, version, author, or description
- **Native code**: Modify the C++ code in the `src/main/cpp` directory to change the dumping behavior
- **Build settings**: Edit `module/build.gradle` to change build configurations

Sources: [module.gradle:1-9]()

## Troubleshooting

Common build issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Build fails with NDK error | Missing or incompatible NDK | Install NDK version 25.2.9519653 via Android Studio SDK Manager |
| `game.h` not found | Incorrect project structure | Ensure you're opening the correct root project in Android Studio |
| Permission errors during build | File permission issues | Run `chmod +x gradlew` to make the Gradle wrapper executable |
| ZIP task fails | Output directory issue | Ensure the `out` directory exists and is writable |

## Related Pages

- For information about installing and using the built module, see [Installation and Usage](#6)
- For details about the Zygisk module implementation, see [Zygisk Module Implementation](#3)
- For information about architecture handling, see [Architecture Handling](#4)

---

