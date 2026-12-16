<!-- source: DeepWiki mcp.deepwiki.com · repo bobeff/open-source-games · page 3 Open Source Game Project Types · fetched 2026-11-12 -->

# Open Source Game Project Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides a technical overview of the different categories of open-source game projects found in the repository. It explains the distinct approaches to open-source game development, including original games, reimplementations, reverse engineering projects, ports, and demakes, with concrete examples of each type from the repository. For information about specific game categories organized by genre, see [Game Categories Overview](#2).

## Overview of Project Types

Open-source game projects can be classified into several distinct categories based on their relationship to existing intellectual property, their development approach, and their technical goals. Each type represents a different philosophy and methodology within the open-source game development ecosystem.

```mermaid
flowchart TD
    types["Open Source Game Project Types"]
    types --> original["Original Games"]
    types --> reimplementation["Engine Reimplementations"]
    types --> reverse["Reverse Engineering Projects"]
    types --> port["Platform Ports"]
    types --> demake["Demakes"]

    original --> veloren["Veloren: Original voxel RPG"]
    reimplementation --> openmw["OpenMW: Morrowind Engine Reimplementation"]
    reverse --> sm64["Super Mario 64 Decompilation"]
    port --> devilutionx["DevilutionX: Diablo Port"]
    demake --> portal64["Portal64: Portal on N64"]
```

Sources: [README.md:3-3](), [README.md:195-195](), [README.md:185-185](), [README.md:103-103](), [README.md:169-169](), [README.md:109-109]()

## Original Open Source Games

Original open-source games are projects created from scratch, without being based on pre-existing commercial titles. These games feature both original code and original content, making them fully free and open-source.

### Technical Characteristics

- Complete ownership of codebase
- No dependency on proprietary game assets
- Often developed by community-driven teams
- Generally use permissive open-source licenses
- May leverage open-source game engines or create custom engines

### Notable Examples

| Game | Description | Source Repository |
|------|-------------|-------------------|
| Freeciv | Empire-building strategy game inspired by Civilization | [freeciv/freeciv](https://github.com/freeciv/freeciv) |
| The Battle for Wesnoth | Turn-based strategy game with fantasy theme | [wesnoth/wesnoth](https://github.com/wesnoth/wesnoth) |
| Veloren | Multiplayer voxel RPG written in Rust | [veloren/veloren](https://github.com/veloren/veloren) |
| 0 A.D. | Real-time strategy game of ancient warfare | [0ad/0ad](https://github.com/0ad/0ad) |
| Mindustry | Sandbox tower-defense game | [Anuken/Mindustry](https://github.com/Anuken/Mindustry) |

```mermaid
graph TD
    subgraph "Original Open Source Game Architecture"
        direction TB
        gameLogic["Game Logic"]
        rendering["Rendering System"]
        audio["Audio System"]
        physics["Physics Engine"]
        input["Input Processing"]
        ai["AI Systems"]
        assets["Original Assets"]
        
        gameLogic --- rendering
        gameLogic --- audio
        gameLogic --- physics
        gameLogic --- input
        gameLogic --- ai
        rendering --- assets
        audio --- assets
    end
```

Sources: [README.md:243-243](), [README.md:249-249](), [README.md:195-195](), [README.md:117-117](), [README.md:135-135]()

## Engine Reimplementations

Engine reimplementations create new, open-source game engines that can run the assets and data from commercial games. These projects typically require the user to own a legitimate copy of the original game for its assets.

### Technical Characteristics

- Rewrite the game engine from scratch without using original code
- Maintain compatibility with the original game's data formats
- Generally focus on cross-platform support
- Often add modern features not present in the original (widescreen support, enhanced graphics, etc.)
- Clean-room development to avoid copyright issues

### Notable Examples

| Game | Original Game | Description | Source Repository |
|------|--------------|-------------|-------------------|
| OpenMW | The Elder Scrolls III: Morrowind | Free, open-source engine reimplementation | [OpenMW/openmw](https://github.com/OpenMW/openmw) |
| OpenRCT2 | RollerCoaster Tycoon 2 | Open-source reimplementation with additional features | [OpenRCT2/OpenRCT2](https://github.com/OpenRCT2/OpenRCT2) |
| OpenTTD | Transport Tycoon Deluxe | Transport simulation game based on the original | [OpenTTD/OpenTTD](https://github.com/OpenTTD/OpenTTD) |
| Julius | Caesar III | Open-source reimplementation of the city-building game | [bvschaik/julius](https://github.com/bvschaik/julius) |
| OpenRA | Command & Conquer, Red Alert | RTS engine rebuild for classic Westwood Studios games | [OpenRA/OpenRA](https://github.com/OpenRA/OpenRA) |

```mermaid
flowchart TD
    subgraph "Engine Reimplementation Process"
        direction TB
        research["Research Game Behavior"]
        dataAnalysis["Analyze Data Formats"]
        implementation["Implement New Engine"]
        testing["Test Compatibility"]
        extension["Add New Features"]

        research --> dataAnalysis
        dataAnalysis --> implementation
        implementation --> testing
        testing --> extension
    end

    subgraph "Runtime Components"
        direction TB
        engine["Open Source Engine"]
        originalAssets["Original Game Assets"]
        gamePlay["Game Experience"]
        
        engine --> gamePlay
        originalAssets --> gamePlay
    end
```

Sources: [README.md:185-185](), [README.md:41-41](), [README.md:43-43](), [README.md:55-55](), [README.md:141-141]()

## Reverse Engineering Projects

Reverse engineering projects decompile and analyze the original game code to create functionally identical source code that can be modified. These projects often begin with disassembly of the binary and work toward creating human-readable source code.

### Technical Characteristics

- Involve decompilation of original binaries
- May raise legal questions depending on jurisdiction and methodology
- Focus on perfect reproduction of original behavior
- Enable gameplay modifications not possible with the original
- Often target older games with simpler codebases

### Notable Examples

| Game | Description | Source Repository |
|------|-------------|-------------------|
| Super Mario 64 | Full decompilation of Nintendo's 3D platformer | [n64decomp/sm64](https://github.com/n64decomp/sm64) |
| Zelda 3 | Reverse engineered clone of The Legend of Zelda: A Link to the Past | [snesrev/zelda3](https://github.com/snesrev/zelda3) |
| The Legend of Zelda: Twilight Princess | Decompilation project for the Zelda title | [zeldaret/tp](https://github.com/zeldaret/tp) |
| RE3 | Reversed source code for GTA III and GTA Vice City | [halpz/re3](https://github.com/halpz/re3) |
| DOOM64-RE | Complete reverse engineering of Doom 64 | [Erick194/DOOM64-RE](https://github.com/Erick194/DOOM64-RE) |

```mermaid
graph TD
    subgraph "Reverse Engineering Workflow"
        direction LR
        binary["Original Game Binary"]
        disassembly["Disassembled Code"]
        analysis["Code Analysis"]
        decompilation["Decompiled Source"]
        cleanup["Source Code Cleanup"]
        documentation["Documentation"]
        restructuring["Code Restructuring"]
        
        binary --> disassembly
        disassembly --> analysis
        analysis --> decompilation
        decompilation --> cleanup
        cleanup --> documentation
        documentation --> restructuring
    end
```

Sources: [README.md:103-103](), [README.md:37-37](), [README.md:35-35](), [README.md:225-225](), [README.md:73-73]()

## Platform Ports

Platform ports adapt existing games to run on platforms they weren't originally designed for, often bringing classic games to modern operating systems or devices.

### Technical Characteristics

- Focus on maintaining the original gameplay
- Adapt to new hardware and operating systems
- May include technical improvements (higher resolution, better performance)
- Often address limitations of the original platform
- Handle differences in input methods between platforms

### Notable Examples

| Game | Original Game | Description | Source Repository |
|------|--------------|-------------|-------------------|
| DevilutionX | Diablo | Port of Diablo and Hellfire with engine improvements | [diasurgical/devilutionX](https://github.com/diasurgical/devilutionX) |
| ScummVM | Various adventure games | Program allowing classic adventure games to run on modern systems | [scummvm/scummvm](https://github.com/scummvm/scummvm) |
| SDL Sopwith | Sopwith | Port of classic biplane shoot 'em-up to modern systems | [fragglet/sdl-sopwith](https://github.com/fragglet/sdl-sopwith) |
| Rigel Engine | Duke Nukem II | Reimplementation of the 1993 MS-DOS game | [lethal-guitar/RigelEngine](https://github.com/lethal-guitar/RigelEngine) |
| wipEout | wipEout (PSX) | Reimplementation of the 1995 PlayStation racing game | [phoboslab/wipeout-rewrite](https://github.com/phoboslab/wipeout-rewrite) |

```mermaid
flowchart TD
    subgraph "Platform Port Architecture"
        direction TB
        originalCode["Original Game Logic"]
        platformLayer["Platform Abstraction Layer"]
        renderingLayer["Modern Rendering System"]
        inputLayer["Input System Adaptation"]
        audioLayer["Audio System Adaptation"]
        
        originalCode --- platformLayer
        platformLayer --- renderingLayer
        platformLayer --- inputLayer
        platformLayer --- audioLayer
    end
```

Sources: [README.md:169-169](), [README.md:33-33](), [README.md:203-203](), [README.md:99-99](), [README.md:113-113]()

## Demakes

Demakes are recreations of games for platforms with more limited capabilities than the original was designed for, often creating a retro version of a modern game.

### Technical Characteristics

- Simplify modern games for older hardware platforms
- Recreate core gameplay concepts with technical limitations
- Often involve creative solutions to technical constraints
- Appeal to retro gaming enthusiasts
- May use modern tools to create games for vintage platforms

### Notable Examples

| Game | Original Game | Description | Source Repository |
|------|--------------|-------------|-------------------|
| Portal64 | Portal | A demake of Portal for the Nintendo 64 | [lambertjamesd/portal64](https://github.com/lambertjamesd/portal64) |

```mermaid
graph TD
    subgraph "Demake Development Process"
        direction LR
        originalConcepts["Original Game Concepts"]
        simplification["Gameplay Simplification"]
        graphicAdaptation["Graphics Adaptation"]
        soundAdaptation["Sound Adaptation"]
        technicalLimitations["Platform Technical Limitations"]
        optimization["Hardware-Specific Optimization"]
        
        originalConcepts --> simplification
        technicalLimitations --> simplification
        technicalLimitations --> graphicAdaptation
        technicalLimitations --> soundAdaptation
        simplification --> optimization
        graphicAdaptation --> optimization
        soundAdaptation --> optimization
    end
```

Sources: [README.md:109-109]()

## Relationship Between Project Types

The boundaries between these project types are not always distinct, and some projects may belong to multiple categories or evolve from one type to another as they develop.

```mermaid
graph TD
    subgraph "Project Type Relationships"
        direction TB
        original["Original Games"]
        reimplementation["Engine Reimplementations"]
        reverse["Reverse Engineering"]
        port["Platform Ports"]
        demake["Demakes"]
        
        original <--> reimplementation
        reimplementation <--> reverse
        reverse <--> port
        port <--> demake
        
        original <-- "May inspire" --> demake
        reimplementation <-- "Often leads to" --> port
        reverse <-- "Can enable" --> reimplementation
    end
```

Sources: [README.md:25-268]()

## Legal Considerations

Different types of open-source game projects face varying legal challenges based on their relationship to existing intellectual property.

| Project Type | Primary Legal Considerations |
|--------------|------------------------------|
| Original Games | Copyright of created assets, licensing of contributions |
| Engine Reimplementations | Clean-room design to avoid copyright infringement, patent issues |
| Reverse Engineering | Copyright law, DMCA anti-circumvention provisions, fair use doctrines |
| Platform Ports | Copyright of original code, licensing of ported code |
| Demakes | Copyright of original game concepts, fair use considerations |

Sources: [README.md:255-269]()

---

