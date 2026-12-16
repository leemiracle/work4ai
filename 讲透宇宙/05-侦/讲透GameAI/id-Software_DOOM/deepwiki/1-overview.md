<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE.TXT
- README.TXT

</details>



This document provides an introduction to the DOOM source code, its historical significance, licensing, and high-level architecture. It serves as an entry point for understanding the codebase structure before diving into specific systems. For detailed information about the networking components, see [Networking Architecture](#2).

## Introduction to DOOM

DOOM is a groundbreaking first-person shooter game developed by id Software and originally released in 1993. The source code was released to the public in 1997, allowing developers to examine, modify, and learn from one of the most influential game engines in history.

The source code represents the original DOOM engine that powered DOOM and DOOM II, showcasing innovative techniques for 3D rendering, game physics, networking, and audio that were revolutionary for their time.

Sources: [README.TXT:1-9]()

## Source Code Release and Licensing

The DOOM source code was released on December 23, 1997, by John Carmack. It is licensed under the GNU General Public License version 2.0 (GPL-2.0), making it free software that can be used, modified, and shared for non-profit purposes as long as derivative works also adhere to the same license terms.

When initially released, the code was only configured to compile and run on Linux systems due to the original DOS version using a copyrighted sound library. However, the code was designed to be portable and has since been adapted to run on numerous platforms.

Sources: [README.TXT:1-19](), [README.TXT:80-81](), [LICENSE.TXT:1-341]()

## High-Level Architecture

### System Architecture Overview

```mermaid
graph TD
    subgraph "DOOM Engine Core"
        Renderer["Rendering System"]
        GameLogic["Game Logic"]
        Physics["Physics/Movement"]
        Sound["Sound System"]
        UserInput["User Input"]
    end

    subgraph "Resource Management"
        WADReader["WAD File Reader"]
        AssetManager["Game Assets"]
    end

    subgraph "Multiplayer"
        NetCode["Network Code"]
        SerialDriver["Serial/Modem Driver"]
        IPXDriver["IPX Network Driver"]
    end

    GameLogic --> Renderer
    GameLogic --> Physics
    GameLogic --> Sound
    UserInput --> GameLogic
    WADReader --> AssetManager
    AssetManager --> Renderer
    AssetManager --> Sound
    NetCode --> GameLogic
    SerialDriver --> NetCode
    IPXDriver --> NetCode
```

The DOOM engine is organized into several major systems that work together to create the game experience. The central component is the game logic, which orchestrates the interactions between rendering, physics, sound, and user input. The resource management system handles loading game assets from WAD files, while the multiplayer system enables networked gameplay through either serial connections or IPX networking.

Sources: [README.TXT:21-45]()

### Rendering Architecture

```mermaid
graph TD
    subgraph "BSP Tree Processing"
        BSPTree["Binary Space Partition Tree"]
        Subsector["Subsectors"]
    end

    subgraph "Rendering Pipeline"
        WallRenderer["Wall Rendering"]
        FloorRenderer["Floor/Ceiling Rendering"]
        SpriteRenderer["Sprite Rendering"]
    end

    subgraph "Visual Effects"
        Lighting["Lighting System"]
        TextureMapping["Texture Mapping"]
    end

    BSPTree --> Subsector
    Subsector --> WallRenderer
    Subsector --> FloorRenderer
    Subsector --> SpriteRenderer
    WallRenderer --> TextureMapping
    FloorRenderer --> TextureMapping
    SpriteRenderer --> TextureMapping
    TextureMapping --> Lighting
```

DOOM's rendering system uses a Binary Space Partition (BSP) tree to efficiently determine visible walls, floors, and ceilings from the player's perspective. The rendering pipeline processes walls, floors/ceilings, and sprites in sequence, applying texture mapping and lighting calculations. John Carmack noted that a more efficient approach would be to process everything in a subsector during a single traversal of the BSP tree.

Sources: [README.TXT:26-35]()

## Code Structure and Design Philosophy

DOOM's code was written in C and originally designed for DOS, though the released version was adapted for Linux. The codebase demonstrates several important design principles from early game development:

1. **Efficient rendering techniques** - Using horizontal and vertical lines of constant Z with fixed light shading per band.

2. **Binary Space Partition (BSP)** - Used for rendering but, as Carmack notes, could have been more thoroughly utilized for collision detection and line-of-sight calculations.

3. **Modular networking architecture** - Supporting both serial/modem connections and IPX networking through a common interface.

4. **Data-driven design** - Game content stored in WAD files that are loaded at runtime, separating code from data.

Sources: [README.TXT:21-45]()

## Original Developer's Retrospective

John Carmack provided valuable insights about the code design in the README file included with the source release. He noted several aspects that were well-conceived:

- The basic rendering concept using horizontal and vertical lines of constant Z with fixed light shading per band was "dead-on"

As well as areas he felt could have been improved:

- The rendering pipeline could be more efficient by collapsing walls, floors, and sprites processing into a single front-to-back BSP tree traversal
- Movement and line-of-sight checking could have used the BSP tree instead of the more complex line-based approach implemented
- Using polar coordinates for clipping was unnecessary in retrospect

These retrospective comments provide valuable lessons for game engine development, showing the evolution of Carmack's thinking that would later influence the design of Quake and other id Software games.

Sources: [README.TXT:21-45]()

## Suggested Projects

In the README file, Carmack suggested several projects that developers might undertake with the DOOM source code:

1. Port the code to different operating systems
2. Add new rendering features (transparency, look up/down, slopes)
3. Add new game features (weapons, jumping, ducking, flying)
4. Create internet-based multiplayer using packet servers or client/server architecture
5. Implement 3D acceleration

These suggestions have inspired countless DOOM source ports over the years, many of which have implemented these features and more.

Sources: [README.TXT:47-75]()

## Technical Limitations and Considerations

The original DOOM engine had several technical constraints that influenced its design:

- Fixed height walls and floors (no true 3D capabilities like bridges over corridors)
- 35Hz internal timebase
- Non-power-of-two texture sizes that can complicate hardware acceleration
- Walls composed of multiple textures

Understanding these limitations is important when working with the original code or developing source ports.

Sources: [README.TXT:60-65]()

---

