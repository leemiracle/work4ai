<!-- source: DeepWiki mcp.deepwiki.com · repo zombieCraig/ICSim · page 4 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [meson.build](meson.build)

</details>



This guide provides developers with the information needed to modify, extend, and contribute to the ICSim (Instrument Cluster Simulator) project. It covers the development environment, build systems, and guidelines for making changes to the codebase. For information about using ICSim as an end user, see [Usage Guide](#3), and for details about the build system specifically, see [Build System](#4.1).

## Development Environment Setup

Before beginning development on ICSim, you'll need to set up your environment with the necessary dependencies:

1. C compiler (gcc)
2. SDL2 and SDL2_image libraries and development headers
3. CAN utilities (can-utils package on most Linux distributions)
4. Git for version control

The ICSim project uses virtual CAN interfaces for simulation, so no physical CAN hardware is required for development.

```mermaid
graph TD
    subgraph "Development Requirements"
        ide["Code Editor/IDE"]
        git["Git"]
        compiler["GCC Compiler"]
        libs["SDL2 & SDL2_image"]
        canutils["can-utils"]
    end
    
    subgraph "Development Process"
        clone["Clone Repository"]
        build["Build Project"]
        test["Test Changes"]
        commit["Commit Changes"]
    end
    
    git --> clone
    compiler --> build
    libs --> build
    clone --> build
    build --> test
    canutils --> test
    test --> commit
```

Sources: [Makefile:1-4](), [meson.build:10-14]()

## Build Systems

ICSim supports two build systems: the traditional Make system and Meson. Developers can use either system based on their preference.

### Make Build System

The Make build system is defined in the project's `Makefile`. It compiles the source code and links with the necessary libraries.

```mermaid
graph TD
    subgraph "Make Build System"
        makefile["Makefile"]
        makeall["make all"]
        makeicsim["make icsim"]
        makecontrols["make controls"]
        makeclean["make clean"]
    end
    
    subgraph "Compilation Units"
        icsimc["icsim.c"]
        libc["lib.c"]
        controlsc["controls.c"]
    end
    
    subgraph "Output"
        icsimbin["icsim executable"]
        controlsbin["controls executable"]
        libo["lib.o object file"]
    end
    
    makefile --> makeall
    makeall --> makeicsim
    makeall --> makecontrols
    makeicsim --> icsimc
    makeicsim --> libo
    icsimc --> icsimbin
    libc --> libo
    libo --> icsimbin
    makecontrols --> controlsc
    controlsc --> controlsbin
    makeclean --> icsimbin
    makeclean --> controlsbin
```

The Makefile defines compilation flags, linking options, and build targets:

- `all`: Builds both the `icsim` and `controls` executables
- `icsim`: Builds the instrument cluster simulator
- `controls`: Builds the control panel simulator
- `clean`: Removes all built artifacts

Sources: [Makefile:1-17]()

### Meson Build System

The Meson build system provides an alternative, modern build process defined in `meson.build`.

```mermaid
graph TD
    subgraph "Meson Build System"
        mesonbuild["meson.build"]
        mesonsetup["meson setup builddir"]
        mesoncompile["meson compile -C builddir"]
    end
    
    subgraph "Inputs"
        icsimc2["icsim.c"]
        controlsc2["controls.c"]
        libo2["lib.o (pre-compiled)"]
        subdirs["art/ and data/ subdirectories"]
    end
    
    subgraph "Dependencies"
        sdl2["SDL2"]
        sdl2image["SDL2_image"]
        candump["candump utility"]
    end
    
    subgraph "Outputs"
        icsimbin2["icsim executable"]
        controlsbin2["controls executable"]
    end
    
    mesonbuild --> mesonsetup
    mesonsetup --> mesoncompile
    icsimc2 --> mesoncompile
    controlsc2 --> mesoncompile
    libo2 --> mesoncompile
    subdirs --> mesoncompile
    sdl2 --> mesoncompile
    sdl2image --> mesoncompile
    candump --> mesoncompile
    mesoncompile --> icsimbin2
    mesoncompile --> controlsbin2
```

The Meson build system:
- Defines project metadata and licensing
- Checks for required dependencies
- Copies the pre-compiled `lib.o` object file
- Processes subdirectories for assets and data
- Compiles the executables with proper dependencies

Sources: [meson.build:1-26]()

## Project Structure

Understanding the ICSim project structure is essential for development work:

```mermaid
graph LR
    subgraph "Source Code"
        icsimc3["icsim.c (Instrument Cluster)"]
        controlsc3["controls.c (Control Panel)"]
        libc3["lib.c (CAN Frame Library)"]
    end
    
    subgraph "Build Files"
        makefile2["Makefile"]
        mesonbuild2["meson.build"]
    end
    
    subgraph "Resources"
        art["art/ (Graphics)"]
        data["data/ (Configuration)"]
    end
    
    subgraph "Runtime"
        vcan["Virtual CAN Interface"]
        icsim3["icsim process"]
        controls3["controls process"]
    end
    
    icsimc3 --> icsim3
    controlsc3 --> controls3
    libc3 --> icsim3
    controls3 --> vcan
    vcan --> icsim3
    art --> icsim3
    data --> icsim3
    art --> controls3
    data --> controls3
```

The project consists of three main components:
- **Instrument Cluster Simulator (icsim.c)**: Renders the dashboard display and responds to CAN messages
- **Control Panel (controls.c)**: Simulates user inputs and generates CAN messages
- **CAN Frame Library (lib.c)**: Provides utilities for parsing and formatting CAN frames

Sources: [Makefile:5-14](), [meson.build:22-26]()

## Extending ICSim Components

### Modifying the Instrument Cluster

The instrument cluster simulator (`icsim.c`) is responsible for receiving CAN messages and updating the dashboard display accordingly. When extending this component:

1. Understand the SDL rendering pipeline
2. Add new display elements by loading additional assets
3. Map new CAN messages to visual changes

```mermaid
flowchart TD
    subgraph "icsim.c Component Architecture"
        main["main()"]
        init["SDL Initialization"]
        loadAssets["Load Graphics Assets"]
        canSetup["CAN Interface Setup"]
        
        subgraph "Main Loop"
            processEvents["Process SDL Events"]
            readCAN["Read CAN Messages"]
            parseCAN["Parse CAN Data"]
            updateDisplay["Update Display Elements"]
            render["Render Frame"]
        end
        
        quit["Cleanup and Exit"]
    end
    
    main --> init
    init --> loadAssets
    loadAssets --> canSetup
    canSetup --> processEvents
    processEvents --> readCAN
    readCAN --> parseCAN
    parseCAN --> updateDisplay
    updateDisplay --> render
    render -->|Loop| processEvents
    processEvents -->|Exit| quit
```

Sources: This is a general overview based on the project architecture

### Extending the Controls Simulator

The control panel simulator (`controls.c`) generates CAN messages based on user input. When extending this component:

1. Add new input handlers for additional controls
2. Define CAN message formats for new vehicle functions
3. Implement the message generation logic

```mermaid
flowchart TD
    subgraph "controls.c Component Architecture"
        mainCtrl["main()"]
        initCtrl["SDL Initialization"]
        canSetupCtrl["CAN Interface Setup"]
        
        subgraph "Main Loop"
            processEventsCtrl["Process Input Events"]
            mapToVehicle["Map Input to Vehicle State"]
            generateCAN["Generate CAN Messages"]
            sendCAN["Send CAN Messages"]
        end
        
        quitCtrl["Cleanup and Exit"]
    end
    
    mainCtrl --> initCtrl
    initCtrl --> canSetupCtrl
    canSetupCtrl --> processEventsCtrl
    processEventsCtrl --> mapToVehicle
    mapToVehicle --> generateCAN
    generateCAN --> sendCAN
    sendCAN -->|Loop| processEventsCtrl
    processEventsCtrl -->|Exit| quitCtrl
```

Sources: This is a general overview based on the project architecture

### CAN Message Protocol

When extending ICSim, it's important to understand the CAN message protocol used for communication between components:

```mermaid
graph TD
    subgraph "CAN Message Structure"
        id["CAN ID (11 or 29 bits)"]
        dlc["Data Length Code (DLC)"]
        data["Data Payload (0-8 bytes)"]
    end
    
    subgraph "Common Vehicle Messages"
        speedID["Speed CAN ID"]
        rpmID["RPM CAN ID"]
        turnID["Turn Signal CAN ID"]
        doorID["Door Status CAN ID"]
    end
    
    id --> speedID
    id --> rpmID
    id --> turnID
    id --> doorID
    data --> speedData["Speed Value"]
    data --> rpmData["RPM Value"]
    data --> turnData["Turn Signal State"]
    data --> doorData["Door Open/Closed State"]
```

To add a new vehicle function:
1. Define a new CAN ID for the function
2. Implement the message generation in `controls.c`
3. Add the message handling and visualization in `icsim.c`

Sources: This is a general overview based on the project architecture

## Testing and Debugging

Effective testing and debugging are essential for ICSim development:

```mermaid
flowchart TD
    subgraph "Testing Methods"
        manual["Manual Testing"]
        canSniffer["CAN Bus Sniffing"]
        debugOutput["Debug Output"]
    end
    
    subgraph "Debugging Tools"
        candump["candump utility"]
        cansend["cansend utility"]
        gdb["GDB Debugger"]
    end
    
    subgraph "Testing Process"
        buildTest["Build with Debug Flags"]
        runComponents["Run icsim and controls"]
        monitorCAN["Monitor CAN Messages"]
        verify["Verify Behavior"]
    end
    
    manual --> runComponents
    canSniffer --> candump
    candump --> monitorCAN
    debugOutput --> gdb
    buildTest --> runComponents
    runComponents --> monitorCAN
    monitorCAN --> verify
    cansend --> verify
```

### CAN Bus Monitoring

For debugging CAN communication issues, use:
- `candump vcan0` to monitor all CAN traffic on the virtual interface
- `cansend vcan0 <id>#<data>` to manually inject CAN messages for testing

### Debugging Tips

1. Build with debug symbols: `CC=gcc CFLAGS="-g -I/usr/include/SDL2 -Wall -Wextra" make`
2. Use printf statements for simple debugging
3. Verify CAN message formats using candump
4. Test individual components in isolation when possible

Sources: This is a general overview based on standard development practices

## Contributing Guidelines

When contributing to ICSim:

1. Fork the repository and create a feature branch
2. Make your changes following the development practices outlined in this guide
3. Test your changes thoroughly
4. Submit a pull request with a clear description of the changes and their purpose

```mermaid
flowchart LR
    fork["Fork Repository"]
    branch["Create Feature Branch"]
    develop["Make Changes"]
    test["Test Changes"]
    pr["Submit Pull Request"]
    
    fork --> branch
    branch --> develop
    develop --> test
    test -->|Issues Found| develop
    test -->|Working Correctly| pr
```

## Advanced Development Topics

### Adding New Vehicle Components

To add a new component to the instrument cluster:

1. Create or obtain the graphical assets
2. Define the CAN message format for controlling the component
3. Add the rendering code to `icsim.c`
4. Add the control logic to `controls.c`

### Randomization for Training Mode

The training mode randomizes CAN message IDs and data positions. When extending this functionality:

1. Ensure that randomization is consistent between components
2. Maintain backward compatibility with the normal mode
3. Consider adding difficulty levels for new features

Sources: This is a general overview based on the project architecture

## Conclusion

This guide covers the key aspects of developing for the ICSim project. For more specific information about the build system, see [Build System](#4.1), and for details about asset management, see [Asset Management](#4.2). For questions not covered by this documentation, refer to the project's issue tracker on GitHub.

---

