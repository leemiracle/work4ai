<!-- source: DeepWiki mcp.deepwiki.com · repo openai/retro · page 6 Development and Contribution · fetched 2026-11-13 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/build_images.sh](docker/build_images.sh)
- [docs/conf.py](docs/conf.py)
- [docs/developing.rst](docs/developing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [retro/enums.py](retro/enums.py)

</details>



This document provides guidance for developers who want to contribute to Gym Retro, a framework that turns classic video games into reinforcement learning environments. It covers building from source, understanding the project architecture, adding new games, and extending the system with new emulator cores. For information about using Gym Retro as a reinforcement learning environment, see [Overview](#1).

## Project Status and Contribution Scope

Gym Retro is in "Maintenance" status, which means it's in a stable state primarily receiving bug fixes and minor updates. Contributions that align with this status are most welcome, including:

- Bug fixes and minor improvements
- New game integrations
- Documentation enhancements
- Compatibility improvements
- New emulator core support

For information on specific integration file formats, see [Integration Files Format](#3.1). For details on working with ROMs, see [ROM Import and Management](#5.2).

## Development Environment Setup

To contribute to Gym Retro, you'll need to build the project from source. This section provides instructions for setting up your development environment.

### Development Environment Setup Process

Below is an overview of the typical development environment setup process:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Prerequisites"]
    B --> C["Build Gym Retro"]
    C --> D["Install in Development Mode"]
    D --> E["Make and Test Changes"]
    E --> F["Submit Contribution"]
```

### Prerequisites

Building Gym Retro requires at least gcc 5 or clang 3.4, along with CMake. You can install CMake through your package manager, download from the official site, or install via pip with `pip3 install cmake`.

Platform-specific prerequisites are detailed below.

#### Platform-Specific Requirements

| Platform | Requirements |
|----------|--------------|
| **macOS** | `brew install pkg-config lua@5.1` (LuaJIT doesn't work properly on macOS)<br>For Mojave (10.14), you may need to install macOS SDK headers |
| **Windows** | Git (configured to use from Command Prompt)<br>MSYS2 x86_64 with specific setup<br>See detailed instructions below |
| **Linux** | `sudo apt-get install zlib1g-dev` |

##### Windows Setup Details

After installing MSYS2, open an MSYS2 MinGW 64-bit prompt and run:
```
pacman -Sy make mingw-w64-x86_64-gcc
```

Then open a Git CMD prompt and run:
```
path %PATH%;C:\msys64\mingw64\bin;C:\msys64\usr\bin
set MSYSTEM=MINGW64
```

### Building Process

Once you have the prerequisites installed, build Gym Retro with:

```
git clone https://github.com/openai/retro.git gym-retro
cd gym-retro
pip3 install -e .
```

This installs Gym Retro in development mode, allowing you to modify the code and see changes immediately.

Sources: [docs/developing.rst:8-69](), [README.md:7-20]()

## Building the Integration UI

The Integration UI is a tool for creating and managing game integrations. Building it requires additional steps after building Gym Retro from source.

### UI Build Instructions by Platform

#### macOS

```
brew install pkg-config capnp lua@5.1 qt5
cmake . -DCMAKE_PREFIX_PATH=/usr/local/opt/qt -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(sysctl hw.ncpu | cut -d: -f2)
open "Gym Retro Integration.app"
```

#### Linux

```
sudo apt-get install capnproto libcapnp-dev libqt5opengl5-dev qtbase5-dev zlib1g-dev
cmake . -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(grep -c ^processor /proc/cpuinfo)
./gym-retro-integration
```

#### Windows

Building the UI from source on Windows is currently difficult to configure. Docker containers for cross-compiling are available at `openai/travis-build`.

Sources: [docs/developing.rst:70-102]()

## Project Architecture for Contributors

Understanding Gym Retro's architecture is essential for effective contribution. The diagram below shows key components that developers might interact with:

```mermaid
graph TD
    subgraph "Developer Interface"
        RetroEnv["retro.RetroEnv Class"]
        Make["retro.make() Function"]
        Data["retro.data Module"]
        Tests["Test Suite"]
        BuildSystem["CMake Build System"]
    end
    
    subgraph "C++ Core"
        EmulatorCore["Emulator Core"]
        MemoryMgmt["Memory Management"]
        LibretroAPI["Libretro API"]
        PythonBindings["Python Bindings"]
    end
    
    subgraph "Game Data"
        IntegrationsSystem["Integrations Class"]
        GameDataClass["GameData Class"]
        ScenarioClass["Scenario Class"]
    end
    
    subgraph "Tools"
        IntegrationUI["Integration UI"]
        MoviePlayback["Movie Playback"]
    end
    
    RetroEnv --> PythonBindings
    PythonBindings --> EmulatorCore
    PythonBindings --> MemoryMgmt
    Make --> RetroEnv
    Data --> IntegrationsSystem
    IntegrationsSystem --> GameDataClass
    GameDataClass --> ScenarioClass
    
    BuildSystem --> EmulatorCore
    BuildSystem --> PythonBindings
    BuildSystem --> IntegrationUI
    
    Tests --> RetroEnv
    Tests --> EmulatorCore
    
    IntegrationUI --> GameDataClass
    IntegrationUI --> ScenarioClass
    MoviePlayback --> EmulatorCore
```

### Key Components for Development

1. **Python Interface**: Primary entry point via `retro.RetroEnv` and `retro.make()`
2. **C++ Core**: Handles emulation through Libretro API and manages memory access
3. **Game Data System**: Manages game integrations, memory addresses, and scenarios
4. **Tools**: Includes the Integration UI for creating/testing integrations

Sources: [README.md:21-24](), [CHANGES.md:29-46]()

## Contribution Workflow

When contributing to Gym Retro, follow this standard workflow:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Your Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Your Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["Changes Merged"]
```

### Contribution Guidelines

1. **Code Style**: Follow the existing code style in the project
2. **Testing**: Include tests for new code and ensure existing tests pass
3. **Documentation**: Update documentation to reflect your changes
4. **Pull Requests**: Create focused PRs that address specific issues

Sources: [README.md:31-33]()

## Adding New Games

One of the most common contributions is adding new game integrations. Gym Retro supports approximately 1000 games, but there's always room for more.

```mermaid
flowchart TD
    A["Obtain ROM"] --> B["Verify ROM Hash"]
    B --> C["Create Integration Files"]
    C --> D["Test Integration"]
    D --> E["Submit Pull Request"]
    
    subgraph "Integration Files"
        F["data.json - Memory Addresses"]
        G["scenario.json - Rewards & Done Conditions"]
        H["metadata.json - Game Info"]
        I["State Files (.state) - Starting Points"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

### Integration Process

1. **Obtain ROM**: You must obtain the ROM yourself; they're not included in Gym Retro
2. **Verify ROM**: Ensure your ROM's hash matches those in the integration files
3. **Create Integration Files**: Define memory addresses, rewards, and done conditions
4. **Test**: Use the Integration UI to test your integration thoroughly

### Integration Directories

Gym Retro has multiple integration directories with different stability levels:

| Directory | Purpose |
|-----------|---------|
| `stable` | Well-tested, reliable integrations |
| `experimental` | Newer or less-tested integrations |
| `contrib` | Community-contributed integrations |
| Custom directories | User-defined integration locations |

Sources: [README.md:21-23](), [CHANGES.md:20-26]()

## Adding New Emulator Cores

Gym Retro supports several emulator cores through the Libretro API. Adding a new core involves:

```mermaid
flowchart TD
    A["Implement Libretro API"] --> B["Add Core to CMake Build"]
    B --> C["Add Core to System List"]
    C --> D["Test with ROMs"]
    D --> E["Document License Info"]
    E --> F["Submit Pull Request"]
```

### Supported Emulator Systems

Gym Retro currently supports:
- Atari 2600 (via Stella)
- TurboGrafx-16/PC Engine (via Mednafen/Beetle PCE Fast)
- Game Boy/Game Boy Color (via gambatte)
- Game Boy Advance (via mGBA)
- Nintendo Entertainment System (via FCEUmm)
- Super Nintendo Entertainment System (via Snes9x)
- GameGear, Genesis/Mega Drive, Master System (via Genesis Plus GX)

When adding a new core, ensure you document its license in the LICENSES.md file.

Sources: [README.md:39-55]()

## Cross-Platform Considerations

Gym Retro supports Windows, macOS, and Linux, requiring specific considerations for each platform:

| Platform | Supported Versions | Build Considerations |
|----------|-------------------|----------------------|
| Windows | 7, 8, 10 | MSYS2 environment, mingw-w64 compiler |
| macOS | 10.13, 10.14 | Lua 5.1 instead of LuaJIT, potential header issues |
| Linux | manylinux1 | Standard build process with zlib dependencies |

All platforms require a CPU with SSSE3 or better instruction support.

Sources: [README.md:7-13](), [docs/developing.rst:20-59]()

## Documentation Development

Documentation improvements are welcome contributions. Gym Retro uses Sphinx for documentation:

1. Documentation source is in the `docs/` directory
2. Written in reStructuredText (.rst) format
3. Can be built locally to test changes
4. Published to Read the Docs

To build documentation locally:
```
cd docs
pip install -r requirements.txt
make html
```

The documentation will be built in `docs/_build/html/`.

Sources: [docs/conf.py:1-183](), [docs/index.rst:1-12]()

## Working with Docker for Development

For consistent development environments, especially for cross-platform building, Gym Retro provides Docker containers:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Use Docker Container"]
    B --> C["Build in Container"]
    C --> D["Test in Container"]
    D --> E["Export Built Artifacts"]
```

The `openai/retro-build:linux-v2` and `openai/retro-build:win64-v2` containers provide pre-configured environments for building on Linux and Windows respectively.

Sources: [docker/build_images.sh:1-8]()

---

By following this guide, you should be able to set up a development environment, understand the project architecture, and contribute to Gym Retro effectively.

---

