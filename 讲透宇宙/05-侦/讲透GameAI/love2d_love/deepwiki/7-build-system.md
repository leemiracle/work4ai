<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 7 Build System · fetched 2026-11-12 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- extra/windows/love.rc
- platform/unix/love.6
- platform/xcode/ios/love-ios.plist
- platform/xcode/liblove.xcodeproj/project.pbxproj
- platform/xcode/love.xcodeproj/project.pbxproj
- platform/xcode/macosx/liblove-macosx.plist
- platform/xcode/macosx/love-macosx.plist
- readme-iOS.rtf
- readme.md
- src/common/version.h

</details>



The LÖVE build system is responsible for compiling the LÖVE game framework for multiple platforms: Windows, macOS, Linux, iOS, and Android. This document explains the architecture of the build system, module structure, platform-specific build procedures, and configuration options.

For information about cross-platform building specifics, see [Cross-Platform Building](#7.1).

## Build System Architecture

LÖVE uses different build systems depending on the target platform:

```mermaid
graph TD
    subgraph "Build Configuration"
        CMake["CMakeLists.txt (Linux/Unix)"]
        XcodeProj["platform/xcode/*.xcodeproj (macOS/iOS)"]
        Megasource["megasource repository (Windows)"]
        AndroidRepo["love-android repository (Android)"]
    end
    
    subgraph "Platform Targets"
        Windows["Windows (love.exe + DLLs)"]
        Linux["Linux/Unix (love executable)"]
        macOS["macOS (love.app)"]
        iOS["iOS (love.app)"]
        Android["Android (APK)"]
    end
    
    CMake --> Linux
    XcodeProj --> macOS
    XcodeProj --> iOS
    Megasource --> Windows
    AndroidRepo --> Android
    
    subgraph "Module Organization"
        CommonCode["Common Code"]
        PlatformCode["Platform-specific Implementations"]
        ModuleInterfaces["Module Interface Libraries"]
    end
    
    CommonCode --> ModuleInterfaces
    PlatformCode --> ModuleInterfaces
    ModuleInterfaces --> Windows
    ModuleInterfaces --> Linux
    ModuleInterfaces --> macOS
    ModuleInterfaces --> iOS
    ModuleInterfaces --> Android
```

Sources: [CMakeLists.txt:21-44](), [readme.md:50-83]()

## Version Information

The build system extracts version information from the source code to ensure consistency across all platforms. This is handled by CMake for Linux/Unix builds and by the project configuration for other platforms.

```mermaid
flowchart TD
    VersionHeader["src/common/version.h"]
    
    subgraph "CMake Build Process"
        CMakeExtract["Extract version from header
        VERSION_MAJOR = 12
        VERSION_MINOR = 0
        VERSION_REV = 0"]
        
        VersionVariables["Set CMake variables
        LOVE_VERSION_STR = 12.0"]
    end
    
    subgraph "Other Platform Builds"
        WindowsRC["Windows Resource File
        (extra/windows/love.rc)"]
        
        MacPlist["macOS Info.plist
        (platform/xcode/macosx/love-macosx.plist)"]
        
        iOSPlist["iOS Info.plist
        (platform/xcode/ios/love-ios.plist)"]
    end
    
    VersionHeader --> CMakeExtract
    CMakeExtract --> VersionVariables
    VersionHeader --> WindowsRC
    VersionHeader --> MacPlist
    VersionHeader --> iOSPlist
```

Sources: [CMakeLists.txt:48-62](), [src/common/version.h:27-34](), [extra/windows/love.rc:37-43](), [platform/xcode/macosx/love-macosx.plist:64-65](), [platform/xcode/ios/love-ios.plist:38-39]()

## Module Structure

LÖVE is organized into multiple modules, each built as a separate library. The module structure in the CMake build system looks like this:

```mermaid
flowchart TD
    subgraph "Module Example: Graphics"
        Root["love_graphics_root
        (Common Interface)"]
        
        subgraph "Backend Implementations"
            OpenGL["love_graphics_opengl"]
            Vulkan["love_graphics_vulkan"]
            Metal["love_graphics_metal"]
        end
        
        Interface["love_graphics
        (Interface Library)"]
        
        Root --> Interface
        OpenGL --> Interface
        Vulkan --> Interface
        Metal --> Interface
    end
    
    subgraph "Final Executable"
        LoveExe["love executable"]
    end
    
    Interface --> LoveExe
    OtherModules["Other LÖVE Modules"] --> LoveExe
```

Each module generally follows this pattern:
1. A root component with common code and interfaces
2. One or more backend implementations for different platforms
3. An interface library that combines them

For example, in CMakeLists.txt, the graphics module is defined with:

```
add_library(love_graphics_root STATIC
    src/modules/graphics/*.cpp
    src/modules/graphics/*.h
)

add_library(love_graphics_opengl STATIC
    src/modules/graphics/opengl/*.cpp
    src/modules/graphics/opengl/*.h
)

add_library(love_graphics INTERFACE)
target_link_libraries(love_graphics INTERFACE
    love_graphics_root
    love_graphics_opengl
)
```

The main modules defined in the build system are:

| Module | Description | Backend Implementations |
|--------|-------------|------------------------|
| love_common | Core utilities and base classes | - |
| love_audio | Audio playback system | null, openal |
| love_data | Data handling and compression | - |
| love_event | Event handling | sdl |
| love_filesystem | File I/O | physfs |
| love_font | Font rendering | freetype |
| love_graphics | Graphics rendering | opengl, vulkan, metal |
| love_image | Image loading | magpie |
| love_joystick | Joystick input | sdl |
| love_keyboard | Keyboard input | sdl |
| love_math | Math utilities | - |
| love_mouse | Mouse input | sdl |
| love_physics | Physics simulation | box2d |
| love_sensor | Device sensors | sdl |
| love_sound | Sound loading | lullaby |
| love_system | System information | sdl |
| love_thread | Threading | sdl |
| love_timer | Timing | - |
| love_touch | Touch input | sdl |
| love_video | Video playback | theora |
| love_window | Window management | sdl |

Sources: [CMakeLists.txt:243-1227]()

## Platform-specific Build Procedures

### Windows (Megasource)

Windows builds use the Megasource repository, which bundles LÖVE with all its dependencies:

1. Clone the Megasource repository: https://github.com/love2d/megasource
2. Follow the instructions in the repository to build the dependencies
3. Build LÖVE using Visual Studio

The CMakeLists.txt has special handling for Megasource builds, with a `MEGA` conditional section that handles dependencies differently.

Sources: [CMakeLists.txt:115-166](), [readme.md:53-55]()

### Linux/Unix (CMake)

Linux builds use CMake with an out-of-tree build:

1. Install the required dependencies using your package manager
2. Run:
   ```bash
   cmake -B build -S. --install-prefix $PWD/prefix
   cmake --build build --target install -j$(nproc)
   ```
3. The built files will be in the `prefix/` directory

The CMake build system finds system-installed dependencies and builds each module as a separate library.

Sources: [CMakeLists.txt:174-223](), [readme.md:56-63]()

### macOS (Xcode)

macOS builds use Xcode:

1. Download the dependencies repository
2. Place the Frameworks and shared folders in the correct locations
3. Open the Xcode project at `platform/xcode/love.xcodeproj`
4. Select the "love-macosx" target and build

The Xcode project references the required frameworks and builds both the LÖVE framework and the application bundle.

Sources: [platform/xcode/love.xcodeproj](), [readme.md:65-69]()

### iOS (Xcode)

iOS builds also use Xcode:

1. Download the dependencies repository
2. Place the libraries and shared folders in the correct locations
3. Open the Xcode project at `platform/xcode/love.xcodeproj`
4. Select the "love-ios" target and build
5. Deploy to a simulator or device

The iOS build includes special handling for touch input, app lifecycle, and game distribution.

Sources: [platform/xcode/love.xcodeproj](), [readme.md:70-78](), [readme-iOS.rtf]()

### Android

Android builds use a separate repository:

1. Visit https://github.com/love2d/love-android for build instructions

Sources: [readme.md:82-83]()

## Build Configuration Options

The build system supports several configuration options:

| Option | Description | Default Value | Defined In |
|--------|-------------|---------------|------------|
| `LOVE_JIT` | Use LuaJIT instead of standard Lua | True (False on Apple platforms) | CMakeLists.txt:91 |
| `LOVE_EXE_NAME` | The name of the executable | love | CMakeLists.txt:66 |
| `LOVE_LIB_NAME` | The name of the library | liblove (or love-X.Y on Linux) | CMakeLists.txt:73 |

These options can be set when configuring the build. For example, with CMake:

```bash
cmake -B build -S. -DLOVE_JIT=OFF -DLOVE_EXE_NAME=mylove
```

Sources: [CMakeLists.txt:66-100]()

## Dependencies

LÖVE depends on several third-party libraries:

```mermaid
graph TD
    LOVE["LÖVE Framework"]
    
    LOVE --> SDL["SDL3
    (Window/Input)"]
    LOVE --> Lua["Lua/LuaJIT
    (Scripting)"]
    LOVE --> Graphics["Graphics API"]
    LOVE --> OpenAL["OpenAL
    (Audio)"]
    LOVE --> FreeType["FreeType
    (Font Rendering)"]
    LOVE --> Harfbuzz["Harfbuzz
    (Text Shaping)"]
    LOVE --> Audio["Audio Libraries"]
    LOVE --> PhysFS["PhysFS
    (File System)"]
    LOVE --> Box2D["Box2D
    (Physics)"]
    LOVE --> Zlib["Zlib
    (Compression)"]
    
    Graphics --> OpenGL["OpenGL 3.3+"]
    Graphics --> GLES["OpenGL ES 3.0+"]
    Graphics --> Vulkan["Vulkan"]
    Graphics --> Metal["Metal (Apple)"]
    
    Audio --> ModPlug["ModPlug"]
    Audio --> Vorbis["Vorbisfile"]
    Audio --> Ogg["Ogg"]
    Audio --> Theora["Theora"]
```

The dependencies are handled differently based on the platform:
- On Windows (Megasource), they are built as part of the Megasource repository
- On Linux/Unix, they are found using CMake's `find_package` system
- On macOS and iOS, they are provided by the love-apple-dependencies repository

Sources: [CMakeLists.txt:104-223](), [readme.md:85-97]()

## Troubleshooting

### Common Issues

- **In-tree build error**: The CMake build system requires an out-of-tree build. Use `-B build` to create a separate build directory.
- **Missing dependencies**: Make sure all required dependencies are installed.
- **LuaJIT issues on Apple platforms**: LuaJIT is not fully supported on Apple platforms. Use `-DLOVE_JIT=OFF`.

Sources: [CMakeLists.txt:21-23](), [CMakeLists.txt:85-100]()

### Platform-specific Issues

#### Windows
- Make sure to use Megasource with Visual Studio, not MinGW.
- Check that all DLLs are properly copied to the output directory.

Sources: [CMakeLists.txt:40-44](), [readme.md:53-55]()

#### macOS/iOS
- Ensure the dependencies are correctly installed in the Xcode project folders.
- For iOS, use the appropriate build scheme for simulator or device.

Sources: [readme.md:65-78](), [readme-iOS.rtf]()

#### Linux
- Check that all development libraries are installed.
- Use the correct CMake command with out-of-tree build.

Sources: [CMakeLists.txt:174-223](), [readme.md:56-63]()

## Continuous Integration

LÖVE uses GitHub Actions for continuous integration, which builds the framework on multiple platforms and runs the test suite.

Sources: [readme.md:25-32]()

## Related Resources

- For testing LÖVE, see the [Testing and CI](#9) page.
- For platform-specific integration details, see [Platform Integration](#6).
- For cross-platform building details, see [Cross-Platform Building](#7.1).

---

