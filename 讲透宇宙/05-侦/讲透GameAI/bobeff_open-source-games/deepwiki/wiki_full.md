# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md

</details>



## Purpose and Scope

This document provides a technical overview of the open-source-games repository, which serves as a comprehensive index of open-source video games and open-source remakes of commercial games. The repository catalogues hundreds of games across various genres, providing links to their source code repositories and websites. This wiki page explains the repository's structure, content organization, and purpose.

For information about specific game categories, see [Game Categories Overview](#2). For details on open-source reimplementations of commercial games, see [Commercial Games and Open Source Reimplementations](#4).

Sources: [README.md:1-3]()

## Repository Structure

The open-source-games repository has a simple structure, primarily consisting of a README.md file that catalogs games organized by genre. The repository is licensed under CC0 1.0 Universal, placing it in the public domain.

```mermaid
graph TD
    repo["bobeff/open-source-games"] --> readme["README.md - Game Index"]
    repo --> license["LICENSE - CC0 1.0 Universal"]
    
    readme --> toc["Table of Contents"]
    readme --> categories["Game Categories"]
    readme --> external["Other Lists Section"]
    
    toc --> genre_links["Links to Genre Sections"]
    categories --> genre_sections["Genre Sections"]
    genre_sections --> game_entries["Game Entries"]
    game_entries --> description["Game Description"]
    game_entries --> source_link["Source Repository Link"]
    game_entries --> website_link["Website Link (if available)"]
    
    external --> resource_links["Links to External Resources"]
```
Title: Repository Structure Overview

Sources: [README.md:1-270](), [LICENSE:1-122]()

## Game Categorization System

The repository organizes games by genre, creating a structured way to navigate the diverse ecosystem of open-source games. The README.md file includes 17 distinct genre categories, each containing relevant game entries.

```mermaid
graph TD
    root["Open Source Games Index"] --> action["Action Games"]
    root --> adventure["Adventure Games"]
    root --> business["Business/Tycoon Games"]
    root --> city["City-Building Games"]
    root --> fps["First-Person Games"]
    root --> platform["Platformers"]
    root --> puzzle["Puzzle Games"]
    root --> racing["Racing Games"]
    root --> rts["Real-Time Strategies"]
    root --> roguelike["Roguelikes"]
    root --> rpg["Role-Playing Games"]
    root --> sandbox["Sandbox Games"]
    root --> shmup["Shoot 'em up Games"]
    root --> sport["Sport Games"]
    root --> tps["Third-Person Games"]
    root --> towerdef["Tower Defense Games"]
    root --> tbs["Turn-Based Strategies"]
```
Title: Game Genre Categorization

Sources: [README.md:4-23](), [README.md:25-253]()

## Game Entry Format

Each game entry in the repository follows a consistent format, providing key information about the game.

| Element | Description | Example |
|---------|-------------|---------|
| Game Name | Name of the game, often with link to official website | **[OpenRCT2](https://openrct2.org)** |
| Description | Brief description of the game | An open-source re-implementation of RollerCoaster Tycoon 2 |
| Source Code Link | Link to the game's source code repository | [[source]](https://github.com/OpenRCT2/OpenRCT2) |

Sources: [README.md:41-42]()

## Types of Open-Source Game Projects

The repository includes various types of open-source game projects with different relationships to existing intellectual property.

```mermaid
graph TD
    types["Types of Game Projects"] --> original["Original Open-Source Games"]
    types --> reimplementation["Open-Source Reimplementations"]
    types --> ports["Ports to New Platforms"]
    types --> reverse["Reverse Engineering Projects"]
    
    original --> eg1["Freeciv - Original 4X strategy game"]
    original --> eg2["Veloren - Original voxel RPG"]
    original --> eg3["The Battle for Wesnoth - Fantasy strategy"]
    
    reimplementation --> eg4["OpenMW - Morrowind engine remake"]
    reimplementation --> eg5["OpenRCT2 - RollerCoaster Tycoon 2"]
    reimplementation --> eg6["OpenTTD - Transport Tycoon Deluxe"]
    
    ports --> eg7["DevilutionX - Diablo port"]
    
    reverse --> eg8["Super Mario 64 - Full decompilation"]
    reverse --> eg9["Zelda 3 - A Link to the Past clone"]
```
Title: Open Source Game Project Types

Sources: [README.md:25-253]()

## Game Engines and Relationships

Some games in the repository share common open-source engines, creating sub-ecosystems within the larger open-source games landscape.

```mermaid
graph TD
    subgraph "Game Engines"
        godot["Godot Engine"]
        bevy["Bevy Engine"]
        spring["Spring RTS Engine"]
        unity["Unity Engine"]
        custom["Custom Engines"]
    end
    
    godot --> liblast["Liblast - FPS Game"]
    godot --> uhp["Unknown Horizons Port"]
    
    bevy --> jumpy["Fish Folk: Jumpy"]
    
    spring --> zerok["Zero-K - RTS Game"]
    spring --> bar["Beyond All Reason - RTS Game"]
    
    unity --> daggerfall["Daggerfall Unity - Elder Scrolls II"]
    
    custom --> openmw["OpenMW - Morrowind Engine"]
    custom --> openra["OpenRA - Command & Conquer Engine"]
    custom --> freeciv["Freeciv - 4X Strategy Game"]
```
Title: Game Engine Relationships

Sources: [README.md:77](), [README.md:95](), [README.md:119](), [README.md:147-148](), [README.md:167](), [README.md:185]()

## External Resources

The repository serves as both a direct index of open-source games and a meta-index that points to other specialized lists and resources.

| Resource | Description | URL Reference in README |
|----------|-------------|-------------------------|
| Awesome Game Remakes | Curated list of open source remakes | Line 257 |
| Games on GitHub | Collection of games hosted on GitHub | Line 259 |
| Libre Game Wiki | Wiki dedicated to libre games | Line 261 |
| FOSS Game Engine Projects | List of open source game engines | Line 263 |
| List of Open Source Games | Another comprehensive list | Line 265 |
| Open Source Game Clones | Database of open source game clones | Line 267 |
| Wikipedia list | Wikipedia's list of open source games | Line 269 |

Sources: [README.md:255-269]()

## License Information

The open-source-games repository is licensed under CC0 1.0 Universal, which effectively places it in the public domain. This means:

1. Anyone can use, modify, and distribute the content without attribution requirements
2. The repository can be freely forked, extended, or incorporated into other projects
3. There are no copyright restrictions on the use of the repository's content

This license applies to the repository's content (the game listings and categorizations), not to the individual games themselves, which have their own respective licenses.

Sources: [LICENSE:1-122]()

## Navigation Guide

To effectively use this repository:

1. Browse games by genre using the table of contents at the beginning of the README
2. Each game entry typically includes:
   - Game name (often linked to the game's website)
   - Brief description
   - Link to source code repository
3. For more comprehensive lists, refer to the "Other lists" section at the end of the README

For specific details on game categories, refer to the respective wiki pages:
- [Action and Adventure Games](#2.1)
- [Strategy Games](#2.2)
- [Role-Playing and Roguelike Games](#2.3)
- [First-Person and Third-Person Games](#2.4)
- [Other Game Genres](#2.5)

Sources: [README.md:4-23](), [README.md:255-269]()

---

# Page: Game Categories Overview

# Game Categories Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document explains the genre-based categorization system used in the open-source-games repository. It details how games are organized into various categories based on their gameplay style, mechanics, and thematic elements. For information about specific types of open-source game projects, see [Open Source Game Project Types](#3).

## Repository Categorization Structure

The open-source-games repository uses a flat, genre-based categorization system to organize its collection of open-source games and commercial game remakes. Each game is listed under a single primary genre category, with entries providing links to the game's website and source code repository.

```mermaid
graph TD
    root["Open Source Games Repository"]
    toc["Table of Contents"] 
    categories["Genre Categories"]
    games["Game Entries"]
    
    root --> toc
    root --> categories
    categories --> games
    
    games --> title["Game Title"]
    games --> description["Game Description"]
    games --> website["Game Website (Optional)"]
    games --> source["Source Code Repository"]
```

Sources: [README.md:1-23]()

## Primary Genre Categories

The repository organizes games into 17 primary genre categories that cover the spectrum of game types. These categories are used as the main organizational structure of the repository.

```mermaid
graph TD
    subgraph "Game Genre Categories"
        action["Action Games"]
        adventure["Adventure Games"]
        business["Business and Tycoon Games"]
        city["City-Building Games"]
        fps["First-Person Games"]
        platform["Platformers"]
        puzzle["Puzzle Games"]
        racing["Racing Games"]
        rts["Real-Time Strategies"]
        roguelike["Roguelikes"]
        rpg["Role-Playing Games"]
        sandbox["Sandbox Games"]
        shmup["Shoot 'em up Games"]
        sport["Sport Games"]
        tps["Third-Person Games"]
        tower["Tower Defense Games"]
        tbs["Turn-Based Strategies"]
    end
```

Sources: [README.md:6-22]()

### Category Definitions

Each genre category represents a distinct type of gameplay experience:

1. **Action Games**: Fast-paced games focused on physical challenges, reflexes, and combat
2. **Adventure Games**: Story-driven experiences with exploration and puzzle-solving
3. **Business and Tycoon Games**: Simulation games centered on building and managing businesses
4. **City-Building Games**: Games focused on constructing and managing urban environments
5. **First-Person Games**: Games presented from a first-person perspective, often shooters
6. **Platformers**: Games involving jumping between platforms and avoiding obstacles
7. **Puzzle Games**: Games that emphasize puzzle-solving mechanics
8. **Racing Games**: Competitive games focused on vehicle racing
9. **Real-Time Strategies**: Strategy games where actions occur continuously
10. **Roguelikes**: Turn-based dungeon crawlers with procedural generation and permadeath
11. **Role-Playing Games**: Character-focused games with progression systems
12. **Sandbox Games**: Open-ended games with minimal restrictions and player-directed goals
13. **Shoot 'em up Games**: Games focused on shooting large numbers of enemies
14. **Sport Games**: Simulations of traditional sports
15. **Third-Person Games**: Games presented from a third-person perspective
16. **Tower Defense Games**: Strategy games focused on defending against waves of enemies
17. **Turn-Based Strategies**: Strategy games where players take alternating turns

Sources: [README.md:25-254]()

## Game Entry Format

Each game in the repository is listed with a consistent format that provides essential information about the game and links to its resources.

```mermaid
graph LR
    entry["Game Entry"]
    entry --> title["Game Title (Bold)"]
    entry --> website["Game Website (Optional)"]
    entry --> description["Game Description"]
    entry --> source["Source Code Link"]
    
    subgraph "Example Entry Format"
        direction TB
        example["- **[Game Name](https://game-website.com)** - A description of the game. [[source]](https://github.com/username/repo)"]
    end
```

### Entry Components

Each game entry typically contains the following components:

| Component | Format | Purpose |
|-----------|--------|---------|
| Game Title | Bold text, optionally linked to game website | Identifies the game |
| Game Description | Plain text | Briefly describes the game |
| Source Code Link | Link labeled "source" | Provides access to the game's source code |
| Engine Information | Optional additional links | For games using specific engines |

Sources: [README.md:27-31](), [README.md:147-148]()

## Category Distribution and Patterns

The distribution of games across categories reveals certain patterns in the open-source game ecosystem. Some categories have significantly more entries than others, reflecting the popularity of certain genres among open-source developers.

```mermaid
flowchart TD
    subgraph "Category Size Distribution"
        large["Larger Categories"]
        medium["Medium Categories"]
        small["Smaller Categories"]
        
        large --> rts["Real-Time Strategies"]
        large --> rpg["Role-Playing Games"]
        large --> fps["First-Person Games"]
        
        medium --> tbs["Turn-Based Strategies"]
        medium --> city["City-Building Games"]
        medium --> platform["Platformers"]
        
        small --> racing["Racing Games"]
        small --> sandbox["Sandbox Games"]
        small --> tower["Tower Defense Games"]
    end
```

Sources: [README.md:25-254]()

## Special Category Patterns

### Commercial Remakes

Many entries in the repository are open-source reimplementations or remakes of commercial games. These are distributed across various genre categories but share the common trait of recreating commercial titles with open-source code.

```mermaid
graph TD
    subgraph "Commercial Game Reimplementations"
        direction LR
        openmw["OpenMW (RPG)"]
        openrct["OpenRCT2 (Business)"]
        openttd["OpenTTD (Business)"]
        openra["OpenRA (RTS)"]
        julius["Julius (City-Building)"]
        fheroes["fheroes2 (TBS)"]
        devilution["DevilutionX (RPG)"]
        openxcom["OpenXcom (TBS)"]
    end
    
    subgraph "Original Commercial Games"
        direction LR
        morrowind["The Elder Scrolls III: Morrowind"]
        rct2["RollerCoaster Tycoon 2"]
        ttd["Transport Tycoon Deluxe"]
        cnc["Command & Conquer"]
        caesar["Caesar III"]
        homm2["Heroes of Might and Magic II"]
        diablo["Diablo"]
        xcom["X-COM: UFO Defense"]
    end
    
    morrowind --> openmw
    rct2 --> openrct
    ttd --> openttd
    cnc --> openra
    caesar --> julius
    homm2 --> fheroes
    diablo --> devilution
    xcom --> openxcom
```

Sources: [README.md:32-35](), [README.md:40-43](), [README.md:55](), [README.md:123-142](), [README.md:167-169](), [README.md:239](), [README.md:247]()

### id Software Games

The repository contains a notable collection of id Software's first-person shooter games that have had their source code released, forming a sub-category within the First-Person Games section.

```mermaid
graph TD
    subgraph "id Software Open-Source FPS Games"
        direction LR
        wolf["Wolfenstein 3D"]
        doom["DOOM"]
        doom64["DOOM64-RE"]
        doom3["Doom 3 BFG Edition"]
        quake["Quake"]
        quake2["Quake 2"]
        quake3["Quake III Arena"]
    end
```

Sources: [README.md:71-87]()

## Cross-Referencing with External Resources

The repository also includes links to other game categorization systems and lists, which can be referenced for additional open-source games.

```mermaid
graph LR
    repo["Open Source Games Repository"]
    
    repo --> awesome["Awesome Game Remakes"]
    repo --> githubgames["Games on GitHub"]
    repo --> libregame["Libre Game Wiki"]
    repo --> fossgame["FOSS Game Engine Projects"]
    repo --> trilarion["List of Open Source Games"]
    repo --> osgameclones["Open Source Game Clones"]
    repo --> wikipedia["Wikipedia List"]
```

Sources: [README.md:255-269]()

## Categorization Challenges

The categorization system faces certain challenges inherent to game genre classification:

1. **Genre Overlap**: Many games span multiple genres, but are listed in only one category
2. **Sub-genres**: Some categories (like First-Person Games) could be further divided into sub-genres
3. **Engine vs. Game**: Some entries are engines or frameworks rather than complete games
4. **Remake Specificity**: Some remakes are faithful recreations, while others add new features

For more detailed information on specific game categories, see the following pages:
- [Action and Adventure Games](#2.1)
- [Strategy Games](#2.2)
- [Role-Playing and Roguelike Games](#2.3)
- [First-Person and Third-Person Games](#2.4)
- [Other Game Genres](#2.5)

Sources: [README.md:25-254]()

---

# Page: Action and Adventure Games

# Action and Adventure Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides technical information about the action and adventure game entries in the open-source-games repository. The focus is on categorizing and highlighting notable open-source projects and game remakes that fall under these genres. For strategy games, see [Strategy Games](#2.2), and for role-playing and roguelike games, see [Role-Playing and Roguelike Games](#2.3).

## Overview of Action and Adventure Games in the Repository

The repository categorizes games according to genre, with action and adventure games representing two distinct but related categories. These categories are the first entries in the repository's main classification system.

```mermaid
graph TD
    root["Repository Game Categories"]
    action["Action Games"]
    adventure["Adventure Games"]
    
    root --> action
    root --> adventure
    
    action --> hyper["Hypersomnia - Competitive top-down shooter"]
    
    adventure --> pioneer["Pioneer - Space adventure"]
    adventure --> scumm["ScummVM - Classic adventure game engine"]
    adventure --> tp["Zelda: Twilight Princess - Reverse engineered"]
    adventure --> z3["Zelda 3 - A Link to the Past - Reverse engineered"]
```

Sources: [README.md:6-7](), [README.md:25-37]()

## Action Games Category

The action games category in the repository currently contains a single entry but represents an important genre in the open-source game ecosystem. Action games typically emphasize physical challenges including hand-eye coordination and reaction time.

### Hypersomnia

Hypersomnia is the sole representative of the action games category in the current repository. It is a competitive top-down shooter featuring:

- Pixel art aesthetic
- Fast-paced gameplay dynamics
- Built-in map editor functionality
- Multiplayer focus

The game exemplifies a fully open-source action game with complete development transparency through its GitHub repository.

Sources: [README.md:27]()

## Adventure Games Category

Adventure games in the repository focus on exploration, puzzle-solving, and narrative-driven gameplay. This category contains both original games and reverse-engineered commercial titles.

The repository includes four significant adventure game projects:

| Game | Type | Description |
|------|------|-------------|
| Pioneer | Original | Space adventure set in the 33rd century galaxy |
| ScummVM | Engine/Platform | Allows running classic graphical adventure games |
| Zelda: Twilight Princess | Reverse Engineering | Decompiled code from commercial game |
| Zelda 3: A Link to the Past | Reverse Engineering | Clone of commercial game |

Sources: [README.md:31-37]()

## Project Types in Action and Adventure Games

The action and adventure categories showcase different approaches to open-source game development. The following diagram illustrates the project types found in these categories:

```mermaid
flowchart TD
    subgraph "Action & Adventure Game Projects"
        original["Original Games"]
        platform["Engine/Platform Projects"]
        reverse["Reverse Engineering Projects"]
    end
    
    original --> hypersomnia["Hypersomnia"]
    original --> pioneer["Pioneer"]
    
    platform --> scummvm["ScummVM"]
    
    reverse --> zelda_tp["Zelda: Twilight Princess"]
    reverse --> zelda3["Zelda 3: A Link to the Past"]
```

Sources: [README.md:27](), [README.md:31-37]()

## ScummVM: Bridge Between Commercial and Open Source

ScummVM deserves special attention as it serves as a bridge between commercial adventure games and the open-source ecosystem. It enables players to run classic graphical adventure games on modern operating systems.

```mermaid
graph TD
    scummvm["ScummVM"]
    
    subgraph "Commercial Adventure Games"
        monkey["Monkey Island Series"]
        day["Day of the Tentacle"]
        sam["Sam & Max"]
        other["Other classic adventure games"]
    end
    
    scummvm --> monkey
    scummvm --> day
    scummvm --> sam
    scummvm --> other
    
    modern["Modern Operating Systems"] --> scummvm
```

Sources: [README.md:33]()

## Reverse Engineering Projects

The adventure games category features two significant reverse engineering projects related to The Legend of Zelda series. These projects represent an important type of open-source contribution that aims to preserve gaming history and enable game modification.

### Zelda Reverse Engineering Process

```mermaid
flowchart TD
    commercial["Commercial Game Binary"]
    disassembly["Disassembly Process"]
    decompilation["Decompilation to Human-Readable Code"]
    analysis["Code Analysis and Structure Reconstruction"]
    reimplementation["Reimplementation in Modern Codebase"]
    
    commercial --> disassembly
    disassembly --> decompilation
    decompilation --> analysis
    analysis --> reimplementation
    
    reimplementation --> mods["Mod Support"]
    reimplementation --> ports["Platform Portability"]
    reimplementation --> fixes["Bug Fixes"]
```

The Legend of Zelda: Twilight Princess project focuses on decompiling the original game code into human-readable and modifiable source code, while the Zelda 3 project creates a clone of A Link to the Past with the same functionality.

Sources: [README.md:35-37]()

## Relationship to Other Game Categories

Action and adventure games in the repository have connections with other game categories, particularly first-person games, platformers, and role-playing games. Many games combine elements from multiple categories.

```mermaid
graph TD
    action["Action Games"]
    adventure["Adventure Games"]
    
    fps["First-Person Games"]
    platform["Platformers"]
    rpg["Role-Playing Games"]
    tps["Third-Person Games"]
    
    action <--> fps
    action <--> platform
    adventure <--> rpg
    adventure <--> tps
```

Sources: [README.md:5-22]()

## Contribution and Extension

The action and adventure games categories in the repository can be extended with additional open-source projects. Currently, the action games category is particularly sparse with only one entry, presenting an opportunity for expansion.

Potential candidates for inclusion would be:

1. Additional original open-source action games
2. Open-source remakes of classic action games
3. Adventure game engines beyond ScummVM
4. Additional reverse engineering projects for commercial adventure games

Sources: [README.md:25-37]()

---

# Page: Strategy Games

# Strategy Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a detailed overview of the strategy game entries in the open-source-games repository. It covers four main subcategories: Real-Time Strategy (RTS) games, Turn-Based Strategy (TBS) games, City-Building games, and Business/Tycoon games. The document explains the organization of these games within the repository and highlights notable examples in each category.

For information about Role-Playing Games and Roguelikes, see [Role-Playing and Roguelike Games](#2.3).

Sources: [README.md:7-22](). This section shows that strategy games are separated into distinct categories in the repository.

## Strategy Game Taxonomy

Strategy games in the repository are categorized by their core timing mechanics and gameplay focus. The four main subcategories represent different approaches to strategic gameplay.

```mermaid
flowchart TD
    strategy["Strategy Games"]
    rts["Real-Time Strategies (RTS)"]
    tbs["Turn-Based Strategies (TBS)"]
    city["City-Building Games"]
    business["Business & Tycoon Games"]
    
    strategy --> rts
    strategy --> tbs
    strategy --> city
    strategy --> business
    
    rts --> rts_original["Original RTS Games"]
    rts --> rts_remake["Commercial Remakes"]
    
    rts_original --> zero_k["Zero-K"]
    rts_original --> mindustry["Mindustry"]
    rts_original --> widelands["Widelands"]
    
    rts_remake --> openra["OpenRA (C&C, Red Alert)"]
    rts_remake --> dune_maker["Dune II - The Maker"]
    
    tbs --> tbs_original["Original TBS Games"]
    tbs --> tbs_remake["Commercial Remakes"]
    
    tbs_original --> wesnoth["Battle for Wesnoth"]
    tbs_original --> freeciv["Freeciv"]
    tbs_original --> freeorion["FreeOrion"]
    
    tbs_remake --> openxcom["OpenXcom"]
    tbs_remake --> vcmi["VCMI (Heroes III)"]
    tbs_remake --> fheroes2["fheroes2"]
    
    city --> citybound["Citybound"]
    city --> cytopia["Cytopia"]
    city --> unknown_horizons["Unknown Horizons"]
    city --> julius["Julius (Caesar III)"]
    
    business --> openrct2["OpenRCT2"]
    business --> openttd["OpenTTD"]
```

Sources: [README.md:114-148](), [README.md:233-253](), [README.md:45-59](), [README.md:39-43]()

## Real-Time Strategy Games

Real-Time Strategy (RTS) games involve resource management, base building, and unit control in real-time environments. The repository contains both original open-source RTS games and open-source remakes of commercial titles.

### Original RTS Games

| Game | Description | Source Link |
|------|-------------|-------------|
| 0 A.D. | A free, open-source game of ancient warfare | [0ad/0ad](https://github.com/0ad/0ad) |
| BAR | Beyond All Reason, built on Spring engine | [beyond-all-reason/Beyond-All-Reason](https://github.com/beyond-all-reason/Beyond-All-Reason) |
| Mindustry | A sandbox tower-defense game | [Anuken/Mindustry](https://github.com/Anuken/Mindustry) |
| OpenHV | An Open Source Pixelart Science-Fiction RTS | [OpenHV/OpenHV](https://github.com/OpenHV/OpenHV) |
| Widelands | A free, open source real-time strategy game | [widelands/widelands](https://github.com/widelands/widelands) |
| Zero-K | RTS game with physical projectiles and smart units | [ZeroK-RTS/Zero-K](https://github.com/ZeroK-RTS/Zero-K) |

### Commercial Game Remakes

| Game | Original Game | Source Link |
|------|---------------|-------------|
| Dune II The Maker | Dune II | [stefanhendriks/Dune-II---The-Maker](https://github.com/stefanhendriks/Dune-II---The-Maker) |
| Freeserf.net | The Settlers I | [Pyrdacor/freeserf.net](https://github.com/Pyrdacor/freeserf.net) |
| Keeper FX | Dungeon Keeper | [dkfans/keeperfx](https://github.com/dkfans/keeperfx) |
| OpenAge | Age of Empires series | [SFTtech/openage](https://github.com/SFTtech/openage) |
| OpenRA | Command & Conquer, Red Alert, Dune 2000 | [OpenRA/OpenRA](https://github.com/OpenRA/OpenRA) |

Sources: [README.md:115-148]()

### Spring Engine Games

Several RTS games in the repository are built on the Spring RTS engine, which provides a common foundation for gameplay mechanics and physics.

```mermaid
flowchart TD
    spring["Spring RTS Engine"]
    bar["BAR (Beyond All Reason)"]
    zerok["Zero-K"]
    
    spring --> bar
    spring --> zerok
    
    subgraph "Spring Engine Games"
        bar
        zerok
    end
    
    subgraph "Engine Source"
        springSource["spring/spring"]
    end
    
    spring --- springSource
```

Sources: [README.md:118-119](), [README.md:147-148]()

## Turn-Based Strategy Games

Turn-Based Strategy (TBS) games give players time to consider moves, with gameplay proceeding in discrete turns rather than in real-time.

### Original TBS Games

| Game | Description | Source Link |
|------|-------------|-------------|
| Athena Crisis | A modern-retro turn-based tactical strategy game | [nkzw-tech/athena-crisis](https://github.com/nkzw-tech/athena-crisis) |
| C-evo | A freeware empire-building game for Windows | c-evo.org |
| FreeCol | Based on the old game Colonization, similar to Civilization | [FreeCol/freecol](https://github.com/FreeCol/freecol) |
| Freeciv | A Free and Open Source empire-building strategy game | [freeciv/freeciv](https://github.com/freeciv/freeciv) |
| FreeOrion | A turn-based space empire and galactic conquest game | [freeorion/freeorion](https://github.com/freeorion/freeorion) |
| The Battle for Wesnoth | A turn-based strategy game with high fantasy theme | [wesnoth/wesnoth](https://github.com/wesnoth/wesnoth) |
| Unciv | Open-source Android/Desktop remake of Civilization V | [yairm210/Unciv](https://github.com/yairm210/Unciv) |

### Commercial Game Remakes

| Game | Original Game | Source Link |
|------|---------------|-------------|
| fheroes2 | Heroes of Might and Magic II | [ihhub/fheroes2](https://github.com/ihhub/fheroes2) |
| OpenXcom | UFO: Enemy Unknown, X-COM: Terror From the Deep | [OpenXcom/OpenXcom](https://github.com/OpenXcom/OpenXcom) |
| VCMI Project | Heroes of Might and Magic III | [vcmi/vcmi](https://github.com/vcmi/vcmi) |

Sources: [README.md:233-253]()

### 4X Strategy Games

A subset of turn-based strategy games follows the 4X formula (eXplore, eXpand, eXploit, eXterminate).

```mermaid
flowchart TD
    tbs["Turn-Based Strategy Games"]
    fourx["4X Strategy Games"]
    tactical["Tactical Strategy Games"]
    
    tbs --> fourx
    tbs --> tactical
    
    fourx --> freeciv["Freeciv"]
    fourx --> freeorion["FreeOrion"]
    fourx --> cevo["C-evo"]
    fourx --> unciv["Unciv"]
    
    tactical --> wesnoth["Battle for Wesnoth"]
    tactical --> openxcom["OpenXcom"]
    tactical --> athena["Athena Crisis"]
    tactical --> heroes["Heroes of Might and Magic\nRemakes (fheroes2, VCMI)"]
```

Sources: [README.md:233-253]()

## City-Building Games

City-Building games focus on urban planning, resource management, and development of settlements. These games often blend aspects of both real-time and strategic gameplay.

| Game | Description | Source Link |
|------|-------------|-------------|
| Akhenaten | Egyptian city-builder based on Pharaoh + Cleopatra | [dalerank/Akhenaten](https://github.com/dalerank/Akhenaten) |
| Citybound | Microscopic simulation of city systems | [citybound/citybound](https://github.com/citybound/citybound) |
| Cytopia | Free, open source retro pixel-art city building game | [CytopiaTeam/Cytopia](https://github.com/CytopiaTeam/Cytopia) |
| Egregoria | Indie city builder inspired by Cities:Skylines | [Uriopass/Egregoria](https://github.com/Uriopass/Egregoria) |
| Julius | Open source re-implementation of Caesar III | [bvschaik/julius](https://github.com/bvschaik/julius) |
| micropolisJS | JavaScript port of Micropolis (SimCity) | [graememcc/micropolisJS](https://github.com/graememcc/micropolisJS) |
| Unknown Horizons | 2D realtime strategy simulation focusing on economy | [unknown-horizons/unknown-horizons](https://github.com/unknown-horizons/unknown-horizons) |

Sources: [README.md:45-59]()

### Unknown Horizons - Engine Migration

Unknown Horizons represents an interesting case of engine migration, with development across multiple engines.

```mermaid
flowchart LR
    uh["Unknown Horizons"]
    fife["FIFE Engine"]
    godot["Godot Engine"]
    
    uh --> fife
    uh -.-> godot
    
    fife --- fifeRepo["fifengine/fifengine"]
    godot --- godotRepo["godotengine/godot"]
    
    uhRepo["unknown-horizons/unknown-horizons"] --- uh
    uhGodot["unknown-horizons/godot-port"] --- godot
```

Sources: [README.md:59]()

## Business and Tycoon Games

Business and Tycoon games focus on economic simulation and management. The repository includes two prominent examples, both reimplementations of classic commercial titles.

| Game | Original Game | Description | Source Link |
|------|---------------|-------------|-------------|
| OpenRCT2 | RollerCoaster Tycoon 2 | Theme park management simulation | [OpenRCT2/OpenRCT2](https://github.com/OpenRCT2/OpenRCT2) |
| OpenTTD | Transport Tycoon Deluxe | Transportation network simulation | [OpenTTD/OpenTTD](https://github.com/OpenTTD/OpenTTD) |

Sources: [README.md:39-43]()

## Commercial Game Reimplementations

A significant portion of the strategy games in the repository are open-source reimplementations of commercial titles. These projects provide modernized engines that can run the original game assets.

```mermaid
flowchart TD
    reimplementations["Commercial Game Reimplementations"]
    
    reimplementations --> rts["RTS Games"]
    reimplementations --> tbs["TBS Games"]
    reimplementations --> city["City-Building Games"]
    reimplementations --> business["Business/Tycoon Games"]
    
    rts --> openra["OpenRA\n(Command & Conquer, Red Alert,\nDune 2000)"]
    rts --> dune["Dune II The Maker"]
    rts --> keeper["Keeper FX\n(Dungeon Keeper)"]
    
    tbs --> openxcom["OpenXcom\n(X-COM series)"]
    tbs --> vcmi["VCMI\n(Heroes of Might and Magic III)"]
    tbs --> fheroes["fheroes2\n(Heroes of Might and Magic II)"]
    
    city --> julius["Julius\n(Caesar III)"]
    city --> micropolis["micropolisJS\n(SimCity)"]
    city --> pharaoh["Akhenaten\n(Pharaoh + Cleopatra)"]
    
    business --> openrct2["OpenRCT2\n(RollerCoaster Tycoon 2)"]
    business --> openttd["OpenTTD\n(Transport Tycoon Deluxe)"]
```

Sources: [README.md:39-43](), [README.md:45-59](), [README.md:115-148](), [README.md:233-253]()

## Engine Development and Game Relationship

Many of the strategy games in the repository represent significant software engineering projects that involve creating or extending game engines.

```mermaid
flowchart TD
    classification["Engine Development Approach"]
    
    classification --> custom["Custom Engine Development"]
    classification --> framework["Using Game Frameworks"]
    classification --> extension["Extending Existing Engine"]
    
    custom --> openra["OpenRA"]
    custom --> freeciv["Freeciv"]
    custom --> wesnoth["Battle for Wesnoth"]
    
    framework --> godot["Godot-based"]
    framework --> unity["Unity-based"]
    
    godot --> uh_godot["Unknown Horizons\n(Godot port)"]
    unity --> vcmi["VCMI"]
    
    extension --> spring["Spring RTS Engine"]
    extension --> fife["FIFE Engine"]
    
    spring --> bar["BAR\n(Beyond All Reason)"]
    spring --> zerok["Zero-K"]
    
    fife --> uh["Unknown Horizons\n(Original)"]
```

Sources: [README.md:59](), [README.md:118-119](), [README.md:147-148]()

## Contribution Opportunities

For those interested in contributing to these open-source strategy games, all the projects mentioned have GitHub repositories where developers can contribute code, report issues, or suggest improvements. The links to these repositories are provided in the repository README.

Sources: [README.md:7-253]()

---

# Page: Role-Playing and Roguelike Games

# Role-Playing and Roguelike Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document catalogs the role-playing games (RPGs) and roguelike games included in the open-source-games repository. It focuses on both original open-source RPGs and roguelikes, as well as open-source reimplementations of commercial titles. The document provides technical information about each game's architecture, implementation approach, and relationship to original commercial titles where applicable.

For information about strategy games that may have RPG elements, see [Strategy Games](#2.2). For first-person RPGs, see [First-Person and Third-Person Games](#2.4).

Sources: [README.md:150-161, 163-195]()

## Overview of RPGs and Roguelikes in Open Source

Role-playing games and roguelikes represent a significant portion of the open-source game ecosystem. RPGs typically feature character development, narrative progression, and complex game mechanics, while roguelikes are characterized by procedural generation, permanent death, and turn-based gameplay.

```mermaid
graph TD
    subgraph "Open Source RPG & Roguelike Ecosystem"
        direction LR
        
        subgraph "Commercial Game Reimplementations"
            direction TB
            elderscrolls["Elder Scrolls Series"]
            diablo["Diablo Series"]
            fallout["Fallout Series"]
            kotor["Knights of the Old Republic"]
            mm["Might & Magic Series"]
            ultima["Ultima Series"]
        end
        
        subgraph "Original Open Source Games"
            direction TB
            veloren["Veloren"]
            naev["Naev"]
            kandria["Kandria"]
        end
        
        subgraph "Classic Roguelikes"
            direction TB
            nethack["NetHack"]
            dcss["Dungeon Crawl Stone Soup"]
            cataclysm["Cataclysm: Dark Days Ahead"]
        end
        
        subgraph "Modern Roguelikes/Roguelites"
            direction TB
            pixeldungeon["Pixel Dungeon & Forks"]
            meritous["Meritous"]
        end
    end
```

Sources: [README.md:150-161, 163-195]()

## Role-Playing Games

The repository includes a diverse collection of open-source RPGs, from reimplementations of commercial titles to original indie games. These can be broadly categorized into two groups:

1. Open-source reimplementations of commercial RPGs
2. Original open-source RPG projects

### Commercial RPG Reimplementations

Many projects in the repository aim to recreate classic commercial RPGs with modern, open-source engines. These reimplementations often offer enhanced features, cross-platform compatibility, and modding capabilities while preserving the original gameplay experience.

```mermaid
flowchart TD
    subgraph "Elder Scrolls Series"
        morrowind["The Elder Scrolls III: Morrowind"]
        daggerfall["The Elder Scrolls II: Daggerfall"]
    end
    
    subgraph "Fallout Series"
        fallout1["Fallout"]
        fallout2["Fallout 2"]
    end
    
    subgraph "Other Classic RPGs"
        diablo["Diablo"]
        ultima7["Ultima VII"]
        mm68["Might and Magic VI-VIII"]
        kotor["Knights of the Old Republic"]
        nox["Nox"]
        ambermoon["Ambermoon"]
    end
    
    subgraph "Open Source Implementations"
        openmw["OpenMW"]
        dfunity["Daggerfall Unity"]
        fallout1ce["Fallout Community Edition"]
        fallout2ce["Fallout 2 Community Edition"]
        devilutionx["DevilutionX"]
        exult["Exult"]
        u7revisited["Ultima VII: Revisited"]
        openenroth["OpenEnroth"]
        reone["reone"]
        opennox["OpenNox"]
        ambermoonnet["Ambermoon.net"]
    end
    
    morrowind --> openmw
    daggerfall --> dfunity
    fallout1 --> fallout1ce
    fallout2 --> fallout2ce
    diablo --> devilutionx
    ultima7 --> exult
    ultima7 --> u7revisited
    mm68 --> openenroth
    kotor --> reone
    nox --> opennox
    ambermoon --> ambermoonnet
```

#### Notable Commercial RPG Reimplementations

| Project | Original Game | Engine | Key Features |
|---------|---------------|--------|------------|
| OpenMW | The Elder Scrolls III: Morrowind | Custom C++ engine | Cross-platform, modding support, enhanced graphics, VR support |
| Daggerfall Unity | The Elder Scrolls II: Daggerfall | Unity Engine | Modern rendering, enhanced modding, cross-platform |
| DevilutionX | Diablo | Custom C++ engine | Modern OS support, quality-of-life improvements |
| Fallout CE | Fallout | Custom C implementation | Modern OS compatibility, bug fixes |
| reone | Knights of the Old Republic | Custom C++ engine | Modern graphics, cross-platform |

Sources: [README.md:163-195]()

##### OpenMW

OpenMW stands out as one of the most comprehensive reimplementation projects. It is a free, open-source engine that recreates the engine of the 2002 RPG The Elder Scrolls III: Morrowind. OpenMW aims to be fully compatible with the original game while offering modern features like improved rendering, physics, and mod support.

The project has also spawned OpenMW-Template, a platform for creating entirely new games using the OpenMW engine.

Sources: [README.md:185-186]()

##### Daggerfall Unity

Daggerfall Unity is a recreation of The Elder Scrolls II: Daggerfall using the Unity engine. This project makes the massive world of Daggerfall accessible on modern systems while adding new features and allowing for enhanced modding capabilities.

Sources: [README.md:167-168]()

##### DevilutionX

DevilutionX is a port of Diablo and Hellfire that focuses on maintainability and portability while preserving the authentic gameplay experience. It includes quality-of-life improvements while staying true to the original games.

Sources: [README.md:169-170]()

### Original Open-Source RPGs

The repository also features original RPG projects that were designed as open-source from inception.

```mermaid
graph TD
    subgraph "Original Open Source RPGs"
        direction LR
        
        subgraph "3D RPGs"
            veloren["Veloren - Multiplayer Voxel RPG"]
        end
        
        subgraph "2D RPGs"
            kandria["Kandria - Action RPG in Common Lisp"]
            naev["Naev - Space Action/RPG"]
        end
        
        subgraph "Space RPGs"
            oolite["Oolite - Open-world Space Opera"]
            ss14["Space Station 14 - Remake of Space Station 13"]
        end
    end
```

#### Notable Original Open-Source RPGs

| Project | Type | Implementation Language | Key Features |
|---------|------|--------------------------|-------------|
| Veloren | 3D Voxel RPG | Rust | Multiplayer, procedural generation, open world |
| Kandria | 2D Action RPG | Common Lisp | Unique engine, narrative-driven |
| Naev | 2D Space RPG | C | Open universe, trading, combat |
| Oolite | 3D Space RPG | Objective-C, C++ | Inspired by Elite, extensible |
| Space Station 14 | Simulation RPG | C# | Complex systems simulation |

Sources: [README.md:177-195]()

## Roguelike Games

Roguelikes form a distinct subgenre of RPGs characterized by procedural generation, permadeath, and typically turn-based gameplay. The term derives from the 1980 game "Rogue."

```mermaid
graph TD
    subgraph "Roguelike Taxonomy"
        direction TB
        
        traditional["Traditional Roguelikes"]
        modern["Modern Roguelikes/Roguelites"]
        
        traditional --> nethack["NetHack - Single player dungeon exploration"]
        traditional --> dcss["Dungeon Crawl Stone Soup - Tactical dungeon crawler"]
        traditional --> cataclysm["Cataclysm: DDA - Post-apocalyptic survival"]
        
        modern --> pixeldungeon["Pixel Dungeon - Mobile-friendly roguelike"]
        modern --> meritous["Meritous - Action-adventure dungeon crawl"]
        
        pixeldungeon --> forks["Forks (Shattered PD, Summoning PD, etc.)"]
    end
```

### Notable Roguelike Projects

| Project | Style | Implementation | Key Features |
|---------|-------|----------------|-------------|
| NetHack | Classic ASCII | C | Extremely deep gameplay, high difficulty |
| Dungeon Crawl Stone Soup | Traditional | C++/Lua | Balanced design, religious systems |
| Cataclysm: Dark Days Ahead | Simulation | C++ | Complex survival systems, crafting |
| Pixel Dungeon | Modern | Java/Kotlin | Accessible design, mobile-friendly |
| Meritous | Action-Roguelike | C/SDL | Real-time combat, unique PSI system |

Sources: [README.md:150-161]()

#### Traditional Roguelikes

Traditional roguelikes adhere closely to the "Berlin Interpretation" defining characteristics: turn-based gameplay, grid-based movement, permadeath, and procedural generation.

##### NetHack

NetHack is one of the oldest and most influential roguelikes still actively developed. Known for its incredible depth and difficulty, NetHack features a system where "the Dev Team thinks of everything," anticipating player actions in surprising ways.

Sources: [README.md:156]()

##### Dungeon Crawl Stone Soup

Dungeon Crawl Stone Soup (DCSS) focuses on providing a streamlined roguelike experience with balanced gameplay and meaningful decisions. It has an active development community and regular version releases.

Sources: [README.md:154-155]()

##### Cataclysm: Dark Days Ahead

Cataclysm: DDA transplants the roguelike formula to a post-apocalyptic survival setting. It features complex systems for crafting, vehicle building, NPC interaction, and survival mechanics.

Sources: [README.md:152-153]()

#### Modern Roguelikes/Roguelites

Modern takes on the roguelike formula often incorporate real-time elements, graphical interfaces, and more accessible gameplay mechanics.

##### Pixel Dungeon

Pixel Dungeon brings roguelike gameplay to mobile platforms with an accessible interface and streamlined mechanics. Its open-source nature has spawned numerous forks that add new features and gameplay tweaks, such as Shattered Pixel Dungeon and Summoning Pixel Dungeon.

Sources: [README.md:160-161]()

## Engine and Implementation Relationships

The open-source RPG and roguelike ecosystem contains diverse implementation approaches, from custom engines to games built on established frameworks.

```mermaid
graph TD
    subgraph "RPG/Roguelike Implementation Technologies"
        direction LR
        
        subgraph "Game Engines"
            unity["Unity Engine"]
            custom["Custom Engines"]
            lisp["Lisp Game Engines"]
        end
        
        subgraph "Programming Languages"
            cpp["C++"]
            c["C"]
            rust["Rust"]
            csharp["C#"]
            java["Java/Kotlin"]
            commonlisp["Common Lisp"]
        end
        
        unity --> dfunity["Daggerfall Unity"]
        
        cpp --> openmw["OpenMW"]
        cpp --> cataclysm["Cataclysm: DDA"]
        cpp --> dcss["Dungeon Crawl Stone Soup"]
        cpp --> reone["reone (KOTOR Engine)"]
        cpp --> openenroth["OpenEnroth"]
        
        c --> nethack["NetHack"]
        c --> devilutionx["DevilutionX"]
        c --> falloutce["Fallout CE"]
        
        rust --> veloren["Veloren"]
        
        csharp --> ambermoonnet["Ambermoon.net"]
        csharp --> ss14["Space Station 14"]
        
        java --> pixeldungeon["Pixel Dungeon"]
        
        commonlisp --> kandria["Kandria"]
        commonlisp --> trial["Trial Engine"]
        
        trial --> kandria
    end
```

Sources: [README.md:167-168, 177, 185-186, 195]()

## Community and Development Models

Open-source RPGs and roguelikes typically follow one of several development models:

1. **Community-driven projects** - Games like Cataclysm: DDA and Dungeon Crawl Stone Soup are developed by distributed teams of volunteers
2. **Commercial game reimplementations** - Projects like OpenMW and DevilutionX aim to recreate commercial games with open-source engines
3. **Individual passion projects** - Small-scale projects developed by individuals or small teams
4. **Fork ecosystems** - Projects like Pixel Dungeon that have spawned numerous derivative works

Many of these projects maintain active communities through platforms like GitHub, Discord, and dedicated forums.

Sources: [README.md:150-195]()

## Summary

The open-source RPG and roguelike ecosystem represents a significant portion of the open-source games repository, spanning from reimplementations of beloved commercial classics to innovative original titles. These projects vary widely in scope, implementation approach, and gameplay style, but they share a commitment to open-source development and community involvement.

The most technically advanced projects tend to be reimplementations of commercial titles, such as OpenMW, Daggerfall Unity, and DevilutionX, which must faithfully recreate complex game mechanics while adding modern enhancements. Traditional roguelikes like NetHack and Dungeon Crawl Stone Soup are notable for their development longevity and depth of gameplay systems.

Most projects welcome contributions from the community, whether in the form of code, documentation, testing, or content creation.

Sources: [README.md:150-195]()

---

# Page: First-Person and Third-Person Games

# First-Person and Third-Person Games

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of first-person and third-person video games in the open-source-games repository. It details significant open-source implementations and reimplementations of games in these perspectives, their architectural patterns, and relationships between different projects. For information about role-playing games that may use these perspectives, see [Role-Playing and Roguelike Games](#2.3).

Sources: [README.md:10-10](). [README.md:20-20](). [README.md:61-88](). [README.md:211-227]()

## Perspective Types and Technical Characteristics

First-person and third-person perspectives represent fundamentally different approaches to rendering game worlds and player interaction. These technical differences significantly impact game architecture, rendering pipeline design, and control systems.

### First-Person Perspective

In first-person games, the player views the world directly through the character's eyes. This perspective:

- Requires only rendering what's in the character's field of view
- Typically only shows the player's weapon/hands
- Demands precise collision detection for player movement
- Emphasizes rendering optimization for environment details

### Third-Person Perspective

In third-person games, the player views the character from an external vantage point. This perspective:

- Requires character model rendering and animation
- Necessitates camera management systems (following, collision avoidance)
- Often implements more complex character animation systems
- Usually includes character-environment interaction visualization

## Technical Architecture Patterns

### Common Architecture Components

```mermaid
flowchart TD
    subgraph "Game Engine Core"
        renderer["Rendering System"]
        physics["Physics/Collision"]
        input["Input Processing"]
        audio["Audio System"]
        ai["AI/NPC Logic"]
    end
    
    subgraph "First-Person Specific"
        viewmodel["Viewmodel Rendering"]
        weaponsys["Weapon Systems"]
        headbob["Head Bob Simulation"]
    end
    
    subgraph "Third-Person Specific"
        charmodel["Character Model"]
        camcontrol["Camera Controller"]
        anim["Animation System"]
        ik["Inverse Kinematics"]
    end
    
    renderer --> viewmodel
    renderer --> charmodel
    physics --> fpmovement["First-Person Movement"]
    physics --> tpmovement["Third-Person Movement"]
    input --> fpcontrols["First-Person Controls"]
    input --> tpcontrols["Third-Person Controls"]
    tpcontrols --> camcontrol
```

Sources: [README.md:61-88](). [README.md:211-227]()

## First-Person Games Collection

The repository contains a significant collection of first-person games and engines, with id Software's pioneering titles forming the cornerstone of this category.

### id Software Legacy

```mermaid
flowchart LR
    subgraph "id Software First-Person Game Evolution"
        direction LR
        wolf["Wolfenstein 3D
        (1992)"]
        doom["DOOM
        (1993)"]
        quake["Quake
        (1996)"]
        quake2["Quake II
        (1997)"]
        quake3["Quake III Arena
        (1999)"]
        doom3["Doom 3 BFG
        (2004/2012)"]
    end
    
    wolf --> doom
    doom --> quake
    quake --> quake2
    quake2 --> quake3
    quake --> doom3
    
    subgraph "Technical Advancements"
        wolf_tech["2.5D Ray Casting"]
        doom_tech["2.5D BSP Trees"]
        quake_tech["True 3D BSP + Lightmaps"]
        quake2_tech["Improved 3D + Colored Lighting"]
        quake3_tech["Shader-based Rendering"]
        doom3_tech["Dynamic Shadows + Normal Maps"]
    end
    
    wolf -.-> wolf_tech
    doom -.-> doom_tech
    quake -.-> quake_tech
    quake2 -.-> quake2_tech
    quake3 -.-> quake3_tech
    doom3 -.-> doom3_tech
```

Sources: [README.md:71-87]()

### First-Person Game Projects

| Game | Description | Source Link | Notable Technical Features |
|------|-------------|-------------|----------------------------|
| Wolfenstein 3D | Pioneering first-person shooter | [wolf3d](https://github.com/id-Software/wolf3d) | Ray casting, 2.5D rendering |
| DOOM | Landmark FPS with 2.5D engine | [DOOM](https://github.com/id-Software/DOOM) | BSP trees, VIS system, WAD files |
| DOOM64-RE | Reverse engineering of Doom 64 | [DOOM64-RE](https://github.com/Erick194/DOOM64-RE) | N64 optimized rendering |
| Doom 3 BFG | Advanced id Tech 4 engine FPS | [DOOM-3-BFG](https://github.com/id-Software/DOOM-3-BFG) | Dynamic shadows, normal mapping |
| Quake series | True 3D engine FPS games | [Quake](https://github.com/id-Software/Quake), [Quake-2](https://github.com/id-Software/Quake-2), [Quake-III-Arena](https://github.com/id-Software/Quake-III-Arena) | BSP trees, client-server multiplayer |
| .kkrieger | 96KB procedural FPS | [fr_public](https://github.com/farbrausch/fr_public/tree/master/werkkzeug3_kkrieger) | Extreme procedural content generation |
| Anarch | Authentic 90s-style FPS | [anarch](https://gitlab.com/drummyfish/anarch) | Software rendering, retro techniques |
| Cube 2: Sauerbraten | FPS with in-game map editing | [sauerbraten](https://sourceforge.net/projects/sauerbraten) | Octree world representation |
| Liblast | Godot 4-based multiplayer FPS | [liblast](https://codeberg.org/liblast/liblast) | Modern node-based architecture |
| The Dark Mod | Stealth FPS | [darkmod_src](https://svn.thedarkmod.com/publicsvn/darkmod_src/trunk) | Advanced AI and stealth mechanics |

Sources: [README.md:61-88]()

## Third-Person Games Collection

Third-person games offer different technical challenges, especially around camera control and character animation. The repository includes several notable reimplementations.

### Third-Person Game Architecture

```mermaid
flowchart TD
    subgraph "Third-Person Game Core Systems"
        charactor["Character Controller"] --> movement["Movement System"]
        charactor --> collider["Character Collider"]
        charactor --> anim["Animation System"]
        
        camera["Camera Controller"] --> cam_collision["Camera Collision"]
        camera --> cam_follow["Camera Follow Logic"]
        camera --> cam_input["Camera Input Handler"]
        
        world["World System"] --> terrain["Terrain Manager"]
        world --> objects["Interactive Objects"]
        world --> ai["AI/NPC System"]
        
        hud["UI/HUD System"]
    end
    
    anim --> anim_state["Animation State Machine"]
    anim --> anim_blend["Animation Blending"]
    anim --> ik["Inverse Kinematics System"]
    
    movement --> movement_state["Movement State Manager"]
    movement --> physics["Physics Integration"]
```

Sources: [README.md:211-227]()

### Notable Third-Person Projects

| Game | Description | Source Link | Notable Technical Features |
|------|-------------|-------------|----------------------------|
| CroftEngine | Tomb Raider 1 engine remake | [CroftEngine](https://github.com/stohrendorf/CroftEngine) | Modern rendering of classic gameplay |
| OpenLara | Classic Tomb Raider engine | [OpenLara](https://github.com/XProger/OpenLara) | Cross-platform, WebGL support |
| Tomb Engine | Engine for Tomb Raider adventures | [TombEngine](https://github.com/TombEngine/TombEngine) | Extended engine functionality |
| OpenRW | Grand Theft Auto III reimplementation | [openrw](https://github.com/rwengine/openrw) | Open world, vehicle physics |
| RE3 | Reversed GTA III and Vice City | [re3](https://github.com/halpz/re3) | Complete decompilation with enhancements |
| Lugaru | 3D action game | [lugaru](https://github.com/WolfireGames/lugaru) | Melee combat system, ragdoll physics |
| Overgrowth | Sequel to Lugaru | [overgrowth](https://github.com/WolfireGames/overgrowth) | Advanced character physics, procedural animation |
| Command & Conquer Renegade | FPS spin-off of RTS series | [CnC_Renegade](https://github.com/electronicarts/CnC_Renegade) | Combined FPS/RTS mechanics |

Sources: [README.md:211-227]()

## Technical Implementation Patterns

### Rendering Pipeline Comparison

```mermaid
flowchart LR
    subgraph "First-Person Rendering Pipeline"
        fp_input["Input Processing"] --> fp_camera["Camera Transform"]
        fp_camera --> fp_frustum["View Frustum Culling"]
        fp_frustum --> fp_render["World Rendering"]
        fp_render --> fp_weapon["Weapon/Hand Model Rendering"]
        fp_weapon --> fp_post["Post-Processing"]
    end
    
    subgraph "Third-Person Rendering Pipeline"
        tp_input["Input Processing"] --> tp_character["Character Controller"]
        tp_character --> tp_camera["Camera Controller"]
        tp_camera --> tp_frustum["View Frustum Culling"]
        tp_frustum --> tp_world["World Rendering"]
        tp_world --> tp_character_render["Character Rendering"]
        tp_character_render --> tp_post["Post-Processing"]
        
        tp_character --> tp_animation["Animation System"]
        tp_animation --> tp_character_render
    end
```

Sources: [README.md:61-88](). [README.md:211-227]()

### Common Code Components in First-Person Games

The id Software games (particularly DOOM and Quake series) established conventions that many first-person games follow:

| Component | Purpose | Common Implementation Pattern |
|-----------|---------|------------------------------|
| BSP Tree | Space partitioning for rendering optimization | Binary space partitioning to determine visible surfaces |
| View Frustum | Determining visible objects | Culling objects outside the player's view cone |
| Collision Detection | Preventing player movement through walls | Ray casting from player position |
| Weapon System | Managing weapon state and firing | State machine with animation timing |
| Enemy AI | Controlling NPC behavior | State machines, pathfinding, line-of-sight checks |
| Sound System | 3D positional audio | Distance-based attenuation, directional filtering |

Sources: [README.md:71-87]()

### Common Code Components in Third-Person Games

| Component | Purpose | Common Implementation Pattern |
|-----------|---------|------------------------------|
| Camera System | Following player character | Spring-based following with collision avoidance |
| Character Animation | Visualizing character movement | Blend trees, state machines, IK systems |
| Character Controller | Translating input to movement | State-based controller with physics integration |
| Collision System | Character-world interaction | Capsule colliders, sliding along surfaces |
| Interaction System | Enabling object interaction | Raycast detection, proximity triggers |

Sources: [README.md:211-227]()

## Notable Technical Innovations

### id Software Rendering Evolution

The DOOM and Quake series represent a significant technical evolution that influenced most 3D games:

1. **Wolfenstein 3D**: Ray casting technique for pseudo-3D rendering
2. **DOOM**: BSP trees and sector-based rendering enabling more complex environments
3. **Quake**: True 3D engine with BSP, potentially visible sets (PVS), and lightmaps
4. **Quake III**: Shader-based rendering system enabling complex surface effects

These techniques continue to influence modern first-person game design, with many open-source implementations building upon or reimplementing these foundational approaches.

Sources: [README.md:71-87]()

### Third-Person Technical Evolution

The third-person games in the repository showcase technical evolution in areas such as:

1. **Camera Control**: From fixed cameras to fully dynamic systems with obstacle avoidance
2. **Character Animation**: From simple keyframe animation to complex blend trees and IK
3. **Open World Design**: Increasingly sophisticated streaming and level-of-detail systems
4. **Physics Integration**: More realistic character-world interaction and physics responses

Sources: [README.md:211-227]()

## Summary

The repository contains a significant collection of first-person and third-person games, with projects ranging from pioneering classics like DOOM and Quake to modern reimplementations of commercial titles like Tomb Raider and Grand Theft Auto. These games demonstrate the technical evolution of 3D rendering, physics, AI, and animation systems over several decades of game development history.

The first-person games tend to focus on rendering efficiency, weapon systems, and environmental interaction, while third-person games emphasize character animation, camera control, and world visualization. Many of these projects serve as valuable references for understanding game architecture patterns and implementation techniques.

For related topics on other game genres that may incorporate these perspectives, see [Role-Playing and Roguelike Games](#2.3) or [Action and Adventure Games](#2.1).

Sources: [README.md:61-88](). [README.md:211-227]()

---

# Page: Other Game Genres

# Other Game Genres

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This page documents the diverse collection of game genres present in the open-source-games repository that are not covered in the previous genre-specific pages. While [Action and Adventure Games](#2.1), [Strategy Games](#2.2), [Role-Playing and Roguelike Games](#2.3), and [First-Person and Third-Person Games](#2.4) have dedicated pages due to their extensive representation, this page catalogs the remaining genres including platformers, puzzle games, racing games, sports games, sandbox games, shoot 'em ups, and tower defense games.

## Genre Overview

The repository contains various game genres beyond the major categories, each with distinct gameplay mechanics and styles. These genres represent important segments of the gaming ecosystem and showcase the diversity of open source game development.

```mermaid
flowchart TD
    subgraph "Other_Game_Genres"
        platformers["Platformers"]
        puzzle["Puzzle Games"]
        racing["Racing Games"]
        sandbox["Sandbox Games"]
        shmup["Shoot 'em up Games"]
        sport["Sport Games"]
        towerdef["Tower Defense Games"]
    end
    
    platformers --> sidescroll["Side-scrolling"]
    platformers --> tactical["Tactical"]
    platformers --> remake["Remakes & Ports"]
    
    puzzle --> block["Block-based"]
    puzzle --> demake["Demakes"]
    
    racing --> arcade["Arcade Racing"]
    
    sandbox --> voxel["Voxel-based"]
    
    shmup --> classic["Classic Biplane"]
    
    sport --> golf["Golf Games"]
    sport --> billiards["Billiards Games"]
    
    towerdef --> wave["Wave-based"]
```

Sources: [README.md:10-22](), [README.md:89-231]()

## Platformers

Platformers represent a significant genre in the open-source game collection, featuring both original titles and reimplementations of classic games. These games typically involve navigating characters through levels by jumping between platforms and avoiding obstacles.

### Notable Platformer Projects

The repository includes several notable platformer projects:

| Project | Description | Technology/Engine | Repository Link Reference |
|---------|-------------|-------------------|--------------------------|
| Commander Keen in Keen Dreams | Side-scrolling platformer originally developed by id Software | Custom engine | [README.md:91-92]() |
| DDraceNetwork | Cooperative 2D online platformer | Custom engine | [README.md:93-94]() |
| Fish Folk: Jumpy | Tactical 2D shooter with platforming elements | Bevy Engine | [README.md:95-96]() |
| OpenGOAL | Port of Jak & Daxter Series to PC | Custom engine | [README.md:97-98]() |
| Rigel Engine | Re-implementation of Duke Nukem II | Custom engine | [README.md:99-100]() |
| Sonic Robo Blast 2 | 3D open-source Sonic the Hedgehog fangame | Doom engine | [README.md:101-102]() |
| Super Mario 64 | Full decompilation of Super Mario 64 | Custom engine | [README.md:103-104]() |

```mermaid
graph TD
    subgraph "Platformer_Projects"
        direction LR
        keen["Commander Keen in Keen Dreams"]
        ddrace["DDraceNetwork"]
        jumpy["Fish Folk: Jumpy"]
        opengoal["OpenGOAL"]
        rigel["Rigel Engine"]
        srb2["Sonic Robo Blast 2"]
        sm64["Super Mario 64"]
    end
    
    subgraph "Original_Games"
        direction LR
        keen_orig["Commander Keen (id Software)"]
        duke_orig["Duke Nukem II (Apogee)"]
        jak_orig["Jak & Daxter (Naughty Dog)"]
        sonic_orig["Sonic the Hedgehog (SEGA)"]
        mario_orig["Super Mario 64 (Nintendo)"]
    end
    
    subgraph "Engines"
        direction LR
        custom["Custom Engines"]
        bevy["Bevy Engine"]
        doom["Doom Engine"]
    end
    
    keen_orig --> keen
    duke_orig --> rigel
    jak_orig --> opengoal
    sonic_orig --> srb2
    mario_orig --> sm64
    
    bevy --> jumpy
    doom --> srb2
    custom --> keen
    custom --> ddrace
    custom --> opengoal
    custom --> rigel
    custom --> sm64
```

Sources: [README.md:89-104]()

## Puzzle Games

Puzzle games focus on logic, pattern recognition, and problem-solving. The open-source repository includes original puzzle games and reimplementations of classic titles.

### Notable Puzzle Game Projects

| Project | Description | Technology | Repository Link Reference |
|---------|-------------|------------|--------------------------|
| BlockOut II | 3D Tetris-like game, adaptation of the original BlockOut DOS game | Custom engine | [README.md:107-108]() |
| Portal64 | Demake of Portal for the Nintendo 64 | Custom N64 engine | [README.md:109-110]() |

```mermaid
graph TD
    subgraph "Puzzle_Game_Projects"
        blockout["BlockOut II"]
        portal64["Portal64"]
    end
    
    subgraph "Original_Games"
        blockout_orig["BlockOut (1989)"]
        portal_orig["Portal (2007)"]
    end
    
    blockout_orig --> blockout
    portal_orig --> portal64
    
    portal64 --> n64["Nintendo 64 Platform"]
```

Sources: [README.md:105-110]()

## Racing Games

Racing games focus on driving vehicles in competitive environments. The repository includes reimplementations of classic racing titles.

### Notable Racing Game Projects

| Project | Description | Technology | Repository Link Reference |
|---------|-------------|------------|--------------------------|
| wipEout | Re-implementation of the 1995 PSX game wipEout | Custom engine | [README.md:113-114]() |

```mermaid
graph TD
    subgraph "Racing_Game_Projects"
        wipeout["wipEout"]
    end
    
    subgraph "Original_Games"
        wipeout_orig["wipEout (1995 PSX)"]
    end
    
    wipeout_orig --> wipeout
```

Sources: [README.md:111-114]()

## Sandbox Games

Sandbox games provide players with extensive freedom and minimal restrictions, emphasizing creative gameplay and exploration.

### Notable Sandbox Game Projects

| Project | Description | Technology | Repository Link Reference |
|---------|-------------|------------|--------------------------|
| Minosoft | Open-source Minecraft client written from scratch | Kotlin/Java | [README.md:199-200]() |

```mermaid
graph TD
    subgraph "Sandbox_Game_Projects"
        minosoft["Minosoft"]
    end
    
    subgraph "Original_Games"
        minecraft["Minecraft"]
    end
    
    minecraft --> minosoft
    
    minosoft --> kotlin["Kotlin"]
    minosoft --> java["Java"]
```

Sources: [README.md:197-200]()

## Shoot 'em up Games

Shoot 'em up games (also known as "shmups") focus on combat where the player controls a character or vehicle that fires projectiles at large numbers of enemies.

### Notable Shoot 'em up Game Projects

| Project | Description | Technology | Repository Link Reference |
|---------|-------------|------------|--------------------------|
| SDL Sopwith | Port of the classic biplane shoot 'em-up "Sopwith" | SDL | [README.md:203-204]() |

```mermaid
graph TD
    subgraph "Shoot_Em_Up_Projects"
        sopwith["SDL Sopwith"]
    end
    
    subgraph "Original_Games"
        sopwith_orig["Sopwith (1984)"]
    end
    
    sopwith_orig --> sopwith
    
    sopwith --> sdl["SDL Library"]
```

Sources: [README.md:201-204]()

## Sport Games

Sport games simulate traditional physical sports, offering players the ability to participate in virtual athletic competitions.

### Notable Sport Game Projects

| Project | Description | Technology | Repository Link Reference |
|---------|-------------|------------|--------------------------|
| Open Golf | Cross-platform minigolf game | C | [README.md:207-208]() |
| Pooltool | Sandbox billiards game with realistic physics | Custom engine | [README.md:209-210]() |

```mermaid
graph TD
    subgraph "Sport_Game_Projects"
        opengolf["Open Golf"]
        pooltool["Pooltool"]
    end
    
    subgraph "Sport_Types"
        golf["Golf/Minigolf"]
        billiards["Billiards"]
    end
    
    golf --> opengolf
    billiards --> pooltool
    
    opengolf --> c_lang["C Language"]
    pooltool --> physics["Realistic Physics"]
```

Sources: [README.md:205-210]()

## Tower Defense Games

Tower defense games involve placing defensive structures to prevent enemies from reaching a specific point, typically by organizing defenses along a path.

### Notable Tower Defense Game Projects

| Project | Description | Technology | Repository Link Reference |
|---------|-------------|------------|--------------------------|
| Izowave | Wave-based survival tower defense game set on different planets | Custom engine | [README.md:231-232]() |

```mermaid
graph TD
    subgraph "Tower_Defense_Projects"
        izowave["Izowave"]
    end
    
    subgraph "Mechanics"
        waves["Wave-based Survival"]
        planets["Planetary Setting"]
    end
    
    waves --> izowave
    planets --> izowave
```

Sources: [README.md:229-232]()

## Connections to Major Game Genres

While the genres documented on this page have fewer entries in the repository compared to major genres like first-person shooters or strategy games, they play an important role in the broader open-source game ecosystem and often share technologies or approaches with the larger categories.

```mermaid
graph TD
    subgraph "Other_Genres"
        platformers["Platformers"]
        puzzle["Puzzle Games"]
        racing["Racing Games"]
        sandbox["Sandbox Games"]
        shmup["Shoot 'em up Games"]
        sport["Sport Games"]
        towerdef["Tower Defense Games"]
    end
    
    subgraph "Major_Genres"
        action["Action Games"]
        adventure["Adventure Games"]
        strategy["Strategy Games"]
        rpg["Role-Playing Games"]
        fps["First-Person Games"]
        tps["Third-Person Games"]
    end
    
    platformers <--> action
    platformers <--> adventure
    puzzle <--> strategy
    racing <--> action
    sandbox <--> adventure
    sandbox <--> rpg
    shmup <--> action
    towerdef <--> strategy
    sport <--> simulation["Simulation Games"]
```

Sources: [README.md:4-22]()

## Relationship with Commercial Game Reimplementations

Many of the projects in these genres, particularly in the platformer category, involve reimplementations or decompilations of commercial games, similar to projects covered in [Commercial Games and Open Source Reimplementations](#4).

```mermaid
graph TD
    subgraph "Commercial_To_Open_Source"
        direction LR
        decompilation["Decompilation Projects"]
        engine_remake["Engine Remakes"]
        port["Platform Ports"]
        demake["Demakes"]
    end
    
    decompilation --> sm64["Super Mario 64"]
    engine_remake --> rigel["Rigel Engine (Duke Nukem II)"]
    port --> opengoal["OpenGOAL (Jak & Daxter)"]
    demake --> portal64["Portal64"]
    
    subgraph "Implementation_Approaches"
        clean_room["Clean-Room Implementation"]
        reverse_eng["Reverse Engineering"]
        source_port["Source Porting"]
    end
    
    reverse_eng --> decompilation
    clean_room --> engine_remake
    source_port --> port
    reverse_eng --> demake
```

Sources: [README.md:89-104](), [README.md:109-110]()

## Summary

The "Other Game Genres" category in the open-source-games repository encompasses a diverse range of game types beyond the major categories. These genres feature both original open-source games and reimplementations of commercial titles, demonstrating the breadth of the open-source game development community. While each genre has fewer entries compared to more popular categories like first-person shooters or strategy games, they represent important segments of the gaming ecosystem and often showcase innovative approaches to game development.

The projects in these genres employ various technologies, from custom engines to established frameworks like SDL, and span multiple programming languages. Many involve reimplementations of classic commercial games, contributing to game preservation and providing modern platforms access to legacy titles.

Sources: [README.md:89-232]()

---

# Page: Open Source Game Project Types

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

# Page: Commercial Games and Open Source Reimplementations

# Commercial Games and Open Source Reimplementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a detailed overview of open-source reimplementations of commercial video games listed in the open-source-games repository. It explains what reimplementations are, why they're important, categorizes different types of reimplementations, and highlights notable examples. For information about original open-source games that are not reimplementations of commercial titles, see [Open Source Game Project Types](#3).

## What Are Open Source Reimplementations?

Open source reimplementations are projects that recreate the engine of a commercial game while typically requiring the original game's data files to function. These projects enable classic games to run on modern platforms with improvements such as higher resolutions, bug fixes, and enhanced features, while preserving the original gameplay experience.

```mermaid
flowchart LR
    subgraph "Commercial Game"
        og["Original Game"]
        ge["Game Engine"]
        ad["Art & Data Files"]
    end
    
    subgraph "Open Source Reimplementation"
        ne["New Engine Code\n(Open Source)"]
        ad2["Original Art & Data Files\n(Still Copyrighted)"]
        mf["Modern Features\n- Cross-platform support\n- Bug fixes\n- HD resolutions\n- Modding support"]
    end
    
    og --> ge
    og --> ad
    ge --->|"Reimplemented"| ne
    ad --->|"Usually Required"| ad2
    ne --> mf
```

Sources: [README.md:3-3](), [README.md:40-43](), [README.md:185-185]()

## Types of Open Source Reimplementations

The repository contains several different types of reimplementations that vary in their approach to recreating commercial games:

### Complete Engine Rewrites

Full reimplementations that rewrite the entire game engine from scratch while maintaining compatibility with the original game's data files.

### Official Source Releases

Commercial games whose source code was later released by the original developers under an open-source license.

### Reverse-Engineered Projects

Projects created through reverse engineering of the original game binaries without access to the original source code.

### Enhanced Ports

Projects that port games to new platforms with enhancements while using portions of the original code.

```mermaid
graph TD
    subgraph "Open Source Game Reimplementations"
        direction LR
        rewrite["Complete Engine Rewrites"]
        official["Official Source Releases"]
        reverse["Reverse-Engineered Projects"]
        enhanced["Enhanced Ports"]
    end
    
    rewrite -->|"Examples"| rewrite_ex["OpenMW\nOpenTTD\nJulius"]
    official -->|"Examples"| official_ex["DOOM\nQuake Series\nCommand & Conquer"]
    reverse -->|"Examples"| reverse_ex["Super Mario 64\nZelda 3\nRE3 (GTA)"]
    enhanced -->|"Examples"| enhanced_ex["DevilutionX\nfheroes2\nVCMI"]
```

Sources: [README.md:31-33](), [README.md:40-43](), [README.md:55-55](), [README.md:71-87](), [README.md:101-103](), [README.md:123-127](), [README.md:169-169](), [README.md:239-239](), [README.md:253-253]()

## Notable Open Source Reimplementations

### Role-Playing Game Reimplementations

The repository includes several significant RPG reimplementations that have large communities and extensive development:

#### OpenMW (The Elder Scrolls III: Morrowind)

OpenMW is a free, open-source engine reimplementation for the 2002 game The Elder Scrolls III: Morrowind. It aims to be a fully playable, open-source implementation of the game engine and functionality.

Key features:
- Cross-platform support (Windows, macOS, Linux)
- Modern graphics renderer
- Improved physics
- Modding capabilities beyond the original engine
- VR support in development

#### Daggerfall Unity (The Elder Scrolls II: Daggerfall)

A recreation of The Elder Scrolls II: Daggerfall in the Unity engine that modernizes the classic RPG while maintaining its gameplay.

#### DevilutionX (Diablo)

A port of Diablo and Hellfire that allows the game to run on modern systems with quality-of-life improvements.

```mermaid
flowchart TD
    subgraph "RPG Reimplementations"
        openmw["OpenMW\n(Morrowind)"]
        dfu["Daggerfall Unity\n(Daggerfall)"]
        dx["DevilutionX\n(Diablo)"]
        exult["Exult\n(Ultima VII)"]
        reone["reone\n(KOTOR)"]
    end
    
    subgraph "Key Components"
        renderer["Rendering Engine"]
        physics["Physics System"]
        scripting["Scripting Engine"]
        audio["Audio System"]
        input["Input Handling"]
        ui["User Interface"]
        mod["Mod Support"]
    end
    
    openmw --> renderer
    openmw --> physics
    openmw --> scripting
    openmw --> audio
    openmw --> input
    openmw --> ui
    openmw --> mod
    
    dfu --> renderer
    dfu --> physics
    dfu --> scripting
    dfu --> audio
    dfu --> input
    dfu --> ui
    dfu --> mod
```

Sources: [README.md:167-167](), [README.md:169-169](), [README.md:183-185]()

### Strategy Game Reimplementations

Strategy games have some of the most successful and complete open-source reimplementations:

#### OpenTTD (Transport Tycoon Deluxe)

OpenTTD is a fully functional reimplementation of Transport Tycoon Deluxe with numerous enhancements that far surpass the original game's capabilities.

#### OpenRCT2 (RollerCoaster Tycoon 2)

An open-source reimplementation of RollerCoaster Tycoon 2 that adds features like multiplayer support and user interface improvements.

#### Julius (Caesar III)

An open-source reimplementation of the classic city builder Caesar III that maintains the original game's look and feel while fixing bugs and adding quality-of-life improvements.

#### OpenRA (Command & Conquer series)

OpenRA is a modern reimplementation of several Westwood Studios real-time strategy games, including Command & Conquer, Red Alert, and Dune 2000. It offers updated rendering, modern control schemes, and cross-platform support.

```mermaid
graph TD
    subgraph "Strategy Game Reimplementations"
        openttd["OpenTTD\n(Transport Tycoon Deluxe)"]
        openrct2["OpenRCT2\n(RollerCoaster Tycoon 2)"]
        julius["Julius\n(Caesar III)"]
        openra["OpenRA\n(C&C, Red Alert, Dune 2000)"]
    end
    
    subgraph "Contributions"
        bug["Bug Fixes"]
        multi["Multiplayer Support"]
        ui["UI Improvements"]
        mod["Modding Support"]
        ai["Enhanced AI"]
        res["Higher Resolutions"]
        plat["Cross-Platform"]
        content["Community Content"]
    end
    
    openttd --> bug
    openttd --> multi
    openttd --> ui
    openttd --> mod
    openttd --> ai
    openttd --> res
    openttd --> plat
    openttd --> content
    
    openrct2 --> bug
    openrct2 --> multi
    openrct2 --> ui
    openrct2 --> mod
    openrct2 --> res
    openrct2 --> plat
    
    julius --> bug
    julius --> ui
    julius --> res
    julius --> plat
    
    openra --> bug
    openra --> multi
    openra --> ui
    openra --> mod
    openra --> ai
    openra --> res
    openra --> plat
    openra --> content
```

Sources: [README.md:40-43](), [README.md:55-55](), [README.md:140-142]()

### First-Person Shooter Reimplementations

#### id Software Games

id Software has released the source code for many of their classic games, leading to numerous ports and enhancements:

- DOOM and variants
- Quake series
- Wolfenstein 3D

These official source releases have enabled the games to be ported to virtually every platform while adding modern features.

#### The Dark Mod

A first-person stealth game that began as a total conversion mod for Doom 3 but evolved into a standalone open-source game inspired by the Thief series.

```mermaid
flowchart LR
    subgraph "id Software Source Releases"
        doom["DOOM"]
        doom64["DOOM64-RE"]
        doom3["DOOM 3 BFG"]
        quake["Quake"]
        quake2["Quake 2"]
        quake3["Quake III Arena"]
        wolf3d["Wolfenstein 3D"]
    end
    
    subgraph "Community Projects"
        ports["Ports to New Platforms"]
        mods["Modding Support"]
        multiplayer["Enhanced Multiplayer"]
        graphics["Graphics Improvements"]
        fixes["Bug Fixes"]
        additions["New Game Content"]
    end
    
    doom --> ports
    doom --> mods
    doom --> multiplayer
    doom --> graphics
    doom --> fixes
    doom --> additions
    
    quake --> ports
    quake --> mods
    quake --> multiplayer
    quake --> graphics
    quake --> fixes
```

Sources: [README.md:70-87](), [README.md:79-79]()

## Technical Approaches to Reimplementation

Open-source reimplementations typically use one of these approaches:

| Approach | Description | Examples |
|----------|-------------|----------|
| Clean-Room Engineering | Developers create a new engine without examining the original source code | OpenTTD, OpenMW |
| Reverse Engineering | Analyzing the compiled binaries to understand how the original works | Super Mario 64, Zelda 3 |
| Official Source Base | Starting with officially released source code and improving it | DOOM ports, Quake engines |
| Engine Recreation | Recreating the game logic while requiring original assets | OpenRCT2, Julius |
| Port/Translation | Translating the original code to work on new platforms | DevilutionX |

```mermaid
graph TD
    subgraph "Implementation Approaches"
        clean["Clean-Room Engineering"]
        reverse["Reverse Engineering"]
        official["Official Source Code"]
        recreation["Engine Recreation"]
        port["Port/Translation"]
    end
    
    clean -->|"Uses original game specifications"| clean_spec["- Black box testing\n- Documentation analysis\n- Community knowledge"]
    reverse -->|"Uses original binaries"| reverse_spec["- Disassembly analysis\n- Memory examination\n- Behavior replication"]
    official -->|"Uses released source"| official_spec["- Code cleanup\n- Platform adaptation\n- Feature enhancement"]
    recreation -->|"Uses game assets"| recreation_spec["- Asset loading\n- Game logic recreation\n- API compatibility"]
    port -->|"Uses original code"| port_spec["- Language translation\n- API adaptation\n- Platform-specific fixes"]
```

Sources: [README.md:31-33](), [README.md:40-43](), [README.md:55-55](), [README.md:71-87](), [README.md:101-103](), [README.md:123-127](), [README.md:169-169]()

## Legal Considerations

Open-source reimplementations operate in a specific legal framework:

1. The engine code is developed as open-source software
2. The original game assets (graphics, sounds, music, levels) remain copyrighted
3. Users typically need to own a legal copy of the original game for its data files
4. Some projects have created free alternative assets to avoid copyright issues

```mermaid
flowchart TD
    subgraph "Legal Structure"
        engine["Game Engine Code"]
        assets["Game Assets"]
        distribution["Distribution Model"]
    end
    
    engine -->|"Open Source"| engine_detail["- Licensed under GPL, MIT, etc.\n- Freely modifiable\n- Community contributions"]
    assets -->|"Typically Copyrighted"| assets_detail["- Original game data required\n- Some projects create free alternatives\n- Not included in repositories"]
    distribution -->|"Common approach"| dist_detail["- Engine code distributed freely\n- Users must supply game data\n- Installation tools help users"]
```

Sources: [README.md:3-3](), [README.md:40-43](), [README.md:55-55]()

## Examples by Genre

### Business and Tycoon Games
- **OpenRCT2** - RollerCoaster Tycoon 2 reimplementation
- **OpenTTD** - Transport Tycoon Deluxe reimplementation

Sources: [README.md:40-43]()

### City-Building Games
- **Akhenaten** - Based on Pharaoh + Cleopatra
- **Julius** - Caesar III reimplementation
- **Unknown Horizons** - Inspired by Anno series

Sources: [README.md:47-59]()

### First-Person Games
- **id Software games** (DOOM, Quake series, Wolfenstein 3D)
- **The Dark Mod** - Thief-inspired stealth game

Sources: [README.md:70-87]()

### Role-Playing Games
- **OpenMW** - The Elder Scrolls III: Morrowind
- **Daggerfall Unity** - The Elder Scrolls II: Daggerfall
- **DevilutionX** - Diablo and Hellfire
- **OpenEnroth** - Might and Magic VI-VIII
- **reone** - Knights of the Old Republic

Sources: [README.md:167-189]()

### Real-Time Strategies
- **OpenRA** - Command & Conquer, Red Alert, and Dune 2000
- **Dune II The Maker** - Dune II
- **FreeSef.net** - The Settlers I
- **OpenAge** - Age of Empires series
- **KeeperFX** - Dungeon Keeper

Sources: [README.md:127-142]()

### Turn-Based Strategies
- **fheroes2** - Heroes of Might and Magic II
- **OpenXcom** - UFO: Enemy Unknown/X-COM series
- **VCMI Project** - Heroes of Might and Magic III

Sources: [README.md:239-253]()

## Benefits of Open Source Reimplementations

Open source reimplementations provide numerous advantages:

| Benefit | Description |
|---------|-------------|
| Preservation | Keeps classic games playable on modern hardware |
| Cross-platform | Enables games to run on Windows, macOS, Linux, mobile, etc. |
| Bug fixes | Fixes long-standing issues in the original games |
| Modding | Provides enhanced modding capabilities |
| Multiplayer | Often adds or improves multiplayer functionality |
| Performance | Optimized for modern hardware |
| Accessibility | Adds features for players with disabilities |
| Community | Creates active development communities |

Sources: [README.md:31-33](), [README.md:40-43](), [README.md:55-55](), [README.md:71-87](), [README.md:140-142](), [README.md:185-185]()

## Key Reimplementation Projects

The following table highlights some of the most notable and complete open-source reimplementations:

| Original Game | Reimplementation | Key Features |
|---------------|-----------------|--------------|
| The Elder Scrolls III: Morrowind | OpenMW | Cross-platform, modern rendering, extended modding |
| RollerCoaster Tycoon 2 | OpenRCT2 | Multiplayer, bug fixes, plugins, improved UI |
| Transport Tycoon Deluxe | OpenTTD | Larger maps, network play, custom AI, new features |
| Command & Conquer series | OpenRA | Modern UI, rebalanced gameplay, modding framework |
| Diablo | DevilutionX | Quality-of-life features, controller support, cross-platform |
| UFO: Enemy Unknown | OpenXcom | Moddability, bug fixes, enhanced AI, improved UI |
| Heroes of Might and Magic III | VCMI | AI improvements, new game features, mods support |
| Caesar III | Julius | Bug fixes, quality-of-life improvements, modern platforms |

Sources: [README.md:40-43](), [README.md:55-55](), [README.md:140-142](), [README.md:169-169](), [README.md:185-185](), [README.md:247-247](), [README.md:253-253]()

## Related Resources

For more information on open-source game reimplementations, the following resources are available:

- [Awesome Game Remakes](https://github.com/radek-sprta/awesome-game-remakes)
- [List of (interesting) FOSS game engine replacement projects](https://forum.openmw.org/viewtopic.php?p=57882)
- [Open Source Game Clones](https://osgameclones.com)

For information about different types of open-source game projects beyond reimplementations, see [Open Source Game Project Types](#3).

Sources: [README.md:255-269]()

---

# Page: Game Engine Relationships

# Game Engine Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides a comprehensive overview of the game engines used across the repository's projects and the relationships between games that share common engines. It focuses on identifying engine ecosystems, detailing implementation technologies, and mapping the connections between original commercial games and their open-source reimplementations. For information about specific game project types, see [Open Source Game Project Types](#3).

## Major Open Source Game Engines

Several established open-source game engines are used by multiple projects in the repository. These engines provide complete frameworks for game development that can be leveraged by different projects.

### Engine Ecosystem Overview

```mermaid
graph TD
    subgraph "Major Open Source Engines"
        godot["Godot Engine"]
        bevy["Bevy Engine"]
        spring["Spring RTS Engine"]
        unity["Unity Engine"]
    end
    
    subgraph "Games Using Godot"
        liblast["Liblast"]
        uh_port["Unknown Horizons Port"]
    end
    
    subgraph "Games Using Bevy"
        jumpy["Fish Folk: Jumpy"]
    end
    
    subgraph "Games Using Spring"
        zerok["Zero-K"]
        bar["Beyond All Reason (BAR)"]
    end
    
    subgraph "Games Using Unity"
        dfunity["Daggerfall Unity"]
    end
    
    godot --> liblast
    godot --> uh_port
    bevy --> jumpy
    spring --> zerok
    spring --> bar
    unity --> dfunity
```

Sources: [README.md:77-77](), [README.md:59-59](), [README.md:95-96](), [README.md:119-119](), [README.md:148-148](), [README.md:167-167]()

### Godot Engine Projects

The [Godot Engine](https://github.com/godotengine/godot) is a feature-rich, MIT-licensed 2D and 3D game engine that has gained significant adoption in the open-source community.

| Game | Description | Repository |
|------|-------------|------------|
| Liblast | A libre multiplayer FPS game built with Godot 4 engine | [liblast/liblast](https://codeberg.org/liblast/liblast) |
| Unknown Horizons (Godot port) | A port of the 2D realtime strategy simulation game to Godot | [unknown-horizons/godot-port](https://github.com/unknown-horizons/godot-port) |

Sources: [README.md:77-77](), [README.md:59-59]()

### Bevy Engine Projects

[Bevy](https://github.com/bevyengine/bevy) is a data-driven game engine written in Rust, focusing on developer productivity and performance.

| Game | Description | Repository |
|------|-------------|------------|
| Fish Folk: Jumpy | A tactical 2D shooter | [fishfolk/jumpy](https://github.com/fishfolk/jumpy) |

Sources: [README.md:95-96]()

### Spring RTS Engine Projects

The [Spring Engine](https://github.com/spring/spring) is an RTS game engine designed specifically for real-time strategy games with large-scale battles.

| Game | Description | Repository |
|------|-------------|------------|
| Zero-K | RTS game with physical projectiles, smart units and a powerful UI | [ZeroK-RTS/Zero-K](https://github.com/ZeroK-RTS/Zero-K) |
| Beyond All Reason (BAR) | An RTS game focusing on balance and competitive gameplay | [beyond-all-reason/Beyond-All-Reason](https://github.com/beyond-all-reason/Beyond-All-Reason) |

Sources: [README.md:119-119](), [README.md:147-148]()

### Unity Engine Projects

While Unity itself is not open-source, some projects in the repository use Unity as their underlying engine while making their own code open-source.

| Game | Description | Repository |
|------|-------------|------------|
| Daggerfall Unity | An open-source recreation of The Elder Scrolls II: Daggerfall in Unity | [Interkarma/daggerfall-unity](https://github.com/Interkarma/daggerfall-unity) |

Sources: [README.md:167-167]()

## Custom Engine Implementations

Many projects in the repository have developed their own custom engines, either from scratch or as forks of existing technology.

```mermaid
graph TD
    subgraph "Custom Engines"
        openmw["OpenMW Engine"]
        openra["OpenRA Engine"]
        freeciv["Freeciv Engine"]
        wesnoth["Wesnoth Engine"]
        veloren["Veloren Engine"]
        kandria["Trial Engine (Kandria)"]
        permafrost["Permafrost Engine"]
    end
    
    subgraph "Games"
        morrowind_game["The Elder Scrolls III: Morrowind"]
        cnc_games["Command & Conquer Series"]
        ra_games["Red Alert Series"]
        dune_games["Dune 2000"]
        civ_games["Civilization-like Games"]
        fantasy_tbs["Fantasy Turn-Based Strategy"]
        voxel_rpg["Voxel-based RPG"]
        action_rpg["Action RPG"]
        rts_games["Custom RTS Games"]
    end
    
    openmw --> morrowind_game
    openra --> cnc_games
    openra --> ra_games
    openra --> dune_games
    freeciv --> civ_games
    wesnoth --> fantasy_tbs
    veloren --> voxel_rpg
    kandria --> action_rpg
    permafrost --> rts_games
```

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:243-243](), [README.md:249-249](), [README.md:195-195](), [README.md:177-177](), [README.md:143-143]()

### Notable Custom Engines

| Engine | Description | Implementation Language | Games |
|--------|-------------|-------------------------|-------|
| OpenMW | A modern engine reimplementing and extending the Gamebryo engine | C++ | The Elder Scrolls III: Morrowind |
| OpenRA | Engine for Command & Conquer, Red Alert, and Dune 2000 | C# | C&C series, Red Alert series, Dune 2000 |
| Freeciv Engine | Engine for Civilization-like gameplay | C | Freeciv |
| Wesnoth Engine | Turn-based strategy engine | C++ | The Battle for Wesnoth |
| Veloren Engine | Voxel-based multiplayer RPG engine | Rust | Veloren |
| Trial Engine | A Common Lisp game engine | Common Lisp | Kandria |
| Permafrost Engine | RTS game engine | C | RTS games |

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:243-243](), [README.md:249-249](), [README.md:195-195](), [README.md:177-177](), [README.md:143-143]()

## Commercial Game Reimplementations

A significant portion of the repository consists of open-source reimplementations of commercial game engines, allowing the original games to be played on modern platforms with enhancements.

```mermaid
flowchart TD
    subgraph "Original Commercial Games"
        morrowind["The Elder Scrolls III: Morrowind"]
        daggerfall["The Elder Scrolls II: Daggerfall"]
        kotor["Knights of the Old Republic"]
        diablo["Diablo"]
        rct2["RollerCoaster Tycoon 2"]
        ttd["Transport Tycoon Deluxe"]
        caesar3["Caesar III"]
        hmm2["Heroes of Might and Magic II"]
        hmm3["Heroes of Might and Magic III"]
        xcom["X-COM Games"]
        doom["DOOM Series"]
        quake["Quake Series"]
        wolf3d["Wolfenstein 3D"]
        gta3["GTA III"]
        gtavc["GTA Vice City"]
        tr["Tomb Raider"]
    end
    
    subgraph "Open Source Reimplementations"
        openmw_engine["OpenMW"]
        dfunity_engine["Daggerfall Unity"]
        reone_engine["reone"]
        devilutionx["DevilutionX"]
        openrct2["OpenRCT2"]
        openttd["OpenTTD"]
        julius["Julius"]
        fheroes2["fheroes2"]
        vcmi["VCMI"]
        openxcom["OpenXcom"]
        open_doom["DOOM Source Ports"]
        open_quake["Quake Source Ports"]
        open_wolf["Wolf3D Source Ports"]
        openrw["OpenRW"]
        re3["RE3"]
        openlara["OpenLara"]
    end
    
    morrowind --> openmw_engine
    daggerfall --> dfunity_engine
    kotor --> reone_engine
    diablo --> devilutionx
    rct2 --> openrct2
    ttd --> openttd
    caesar3 --> julius
    hmm2 --> fheroes2
    hmm3 --> vcmi
    xcom --> openxcom
    doom --> open_doom
    quake --> open_quake
    wolf3d --> open_wolf
    gta3 --> openrw
    gta3 --> re3
    gtavc --> re3
    tr --> openlara
```

Sources: [README.md:185-185](), [README.md:167-167](), [README.md:189-189](), [README.md:169-169](), [README.md:41-41](), [README.md:43-43](), [README.md:55-55](), [README.md:239-239](), [README.md:253-253](), [README.md:247-247](), [README.md:71-76](), [README.md:81-85](), [README.md:87-87](), [README.md:221-221](), [README.md:225-225](), [README.md:219-219]()

### Elder Scrolls Series Engines

The Elder Scrolls series has several open-source reimplementations that allow the original games to be played on modern platforms with enhancements.

| Original Game | Reimplementation | Description |
|---------------|------------------|-------------|
| The Elder Scrolls III: Morrowind | OpenMW | A modern engine reimplementing and extending the Gamebryo engine |
| The Elder Scrolls II: Daggerfall | Daggerfall Unity | An open-source recreation in the Unity engine |

Sources: [README.md:185-185](), [README.md:167-167]()

### id Software Game Engines

id Software's games have been open-sourced and have spawned numerous source ports and reimplementations.

| Original Game | Reimplementation | Description |
|---------------|------------------|-------------|
| DOOM | Various source ports | Based on id Software's released source code |
| DOOM 64 | DOOM64-RE | Complete reverse engineering |
| Quake series | Various source ports | Based on id Software's released source code |
| Wolfenstein 3D | Wolf3D source ports | Based on id Software's released source code |

Sources: [README.md:71-76](), [README.md:81-85](), [README.md:87-87]()

### Strategy Game Engines

Several strategy game engines have been reimplemented to allow the original games to be played on modern platforms.

| Original Game | Reimplementation | Description |
|---------------|------------------|-------------|
| Transport Tycoon Deluxe | OpenTTD | Open-source simulation game based on TTD |
| RollerCoaster Tycoon 2 | OpenRCT2 | Open-source reimplementation of RCT2 |
| Caesar III | Julius | Open-source reimplementation of Caesar III |
| Heroes of Might and Magic II | fheroes2 | Recreation of the HoMM2 game engine |
| Heroes of Might and Magic III | VCMI | Open-source engine for HoMM3 |
| X-COM games | OpenXcom | Open-source clone of UFO: Enemy Unknown and X-COM: TFTD |

Sources: [README.md:43-43](), [README.md:41-41](), [README.md:55-55](), [README.md:239-239](), [README.md:253-253](), [README.md:247-247]()

## Implementation Technologies

The repository's projects utilize various programming languages and technologies to implement their engines.

```mermaid
graph TD
    subgraph "Programming Languages"
        cpp["C++"]
        c["C"]
        csharp["C#"]
        rust["Rust"]
        lisp["Common Lisp"]
        java["Java"]
        kotlin["Kotlin"]
        js["JavaScript"]
    end
    
    subgraph "Notable Engines"
        openmw["OpenMW"]
        openra["OpenRA"]
        veloren["Veloren"]
        kandria["Kandria"]
        minosoft["Minosoft"]
        micropolisjs["micropolisJS"]
        freeciv["Freeciv"]
        permafrost["Permafrost Engine"]
    end
    
    cpp --> openmw
    csharp --> openra
    rust --> veloren
    lisp --> kandria
    java --> minosoft
    kotlin --> minosoft
    js --> micropolisjs
    c --> freeciv
    c --> permafrost
```

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:195-195](), [README.md:177-177](), [README.md:199-199](), [README.md:57-57](), [README.md:243-243](), [README.md:143-143]()

### Language Distribution

The repository contains games implemented in various programming languages, each with its own characteristics and strengths.

| Language | Notable Projects | Characteristics |
|----------|------------------|-----------------|
| C++ | OpenMW, Wesnoth, OpenXcom | Performance, direct hardware access |
| C# | OpenRA, Daggerfall Unity, Ambermoon.net | Cross-platform via .NET, Unity integration |
| Rust | Veloren | Memory safety, performance, modern language features |
| Common Lisp | Kandria | Dynamic typing, metaprogramming capabilities |
| C | Freeciv, Permafrost Engine | Low-level control, performance |
| JavaScript | micropolisJS | Web platform support |
| Java/Kotlin | Minosoft | Cross-platform, JVM ecosystem |

Sources: [README.md:185-185](), [README.md:141-141](), [README.md:167-167](), [README.md:165-165](), [README.md:195-195](), [README.md:177-177](), [README.md:243-243](), [README.md:143-143](), [README.md:57-57](), [README.md:199-199]()

## Cross-Platform Support

Many of the engines in the repository are designed to be cross-platform, allowing games to run on multiple operating systems.

```mermaid
graph TD
    subgraph "Operating Systems"
        win["Windows"]
        mac["macOS"]
        linux["Linux"]
        android["Android"]
        ios["iOS"]
        web["Web Browsers"]
    end
    
    subgraph "Cross-Platform Engines"
        godot["Godot Engine"]
        bevy["Bevy Engine"]
        openmw["OpenMW"]
        openra["OpenRA"]
        openttd["OpenTTD"]
        freeciv["Freeciv"]
        wesnoth["Battle for Wesnoth"]
        unciv["Unciv"]
    end
    
    godot --> win
    godot --> mac
    godot --> linux
    godot --> android
    godot --> ios
    godot --> web
    
    bevy --> win
    bevy --> mac
    bevy --> linux
    bevy --> web
    
    openmw --> win
    openmw --> mac
    openmw --> linux
    openmw --> android
    
    openra --> win
    openra --> mac
    openra --> linux
    
    openttd --> win
    openttd --> mac
    openttd --> linux
    openttd --> android
    
    freeciv --> win
    freeciv --> mac
    freeciv --> linux
    
    wesnoth --> win
    wesnoth --> mac
    wesnoth --> linux
    
    unciv --> win
    unciv --> mac
    unciv --> linux
    unciv --> android
```

Sources: [README.md:77-77](), [README.md:95-96](), [README.md:185-185](), [README.md:141-141](), [README.md:43-43](), [README.md:243-243](), [README.md:249-249](), [README.md:251-251]()

### Notable Cross-Platform Projects

| Engine/Game | Windows | macOS | Linux | Android | iOS | Web |
|-------------|---------|-------|-------|---------|-----|-----|
| Godot Engine | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Bevy Engine | ✓ | ✓ | ✓ | - | - | ✓ |
| OpenMW | ✓ | ✓ | ✓ | ✓ | - | - |
| OpenRA | ✓ | ✓ | ✓ | - | - | - |
| OpenTTD | ✓ | ✓ | ✓ | ✓ | ✓ | - |
| Freeciv | ✓ | ✓ | ✓ | - | - | ✓ |
| Battle for Wesnoth | ✓ | ✓ | ✓ | - | - | - |
| Unciv | ✓ | ✓ | ✓ | ✓ | - | - |

Sources: [README.md:77-77](), [README.md:95-96](), [README.md:185-185](), [README.md:141-141](), [README.md:43-43](), [README.md:243-243](), [README.md:249-249](), [README.md:251-251]()

## Game Engine Feature Comparison

Different engines in the repository specialize in different types of gameplay and feature sets.

| Engine | 2D Support | 3D Support | Multiplayer | Physics | Scripting | Target Game Types |
|--------|------------|------------|------------|---------|-----------|-------------------|
| Godot | ✓ | ✓ | ✓ | ✓ | GDScript, C# | General purpose |
| Bevy | ✓ | ✓ | ✓ | ✓ | Rust | General purpose |
| Spring RTS | - | ✓ | ✓ | ✓ | Lua | RTS games |
| OpenMW | - | ✓ | - | ✓ | Lua | RPGs |
| OpenRA | ✓ | - | ✓ | Limited | C# | RTS games |
| Freeciv Engine | ✓ | - | ✓ | - | Lua | Turn-based strategy |
| Wesnoth Engine | ✓ | - | ✓ | - | Lua | Turn-based strategy |
| Veloren Engine | - | ✓ (Voxel) | ✓ | ✓ | Lua | Voxel RPG |

Sources: [README.md:77-77](), [README.md:95-96](), [README.md:119-119](), [README.md:148-148](), [README.md:185-185](), [README.md:141-141](), [README.md:243-243](), [README.md:249-249](), [README.md:195-195]()

## Summary

The open-source games repository showcases a diverse ecosystem of game engines, from general-purpose engines like Godot to specialized implementations for specific genres or commercial game reimplementations. These engines vary in their implementation technologies, cross-platform support, and feature sets, providing a rich landscape for open-source game development.

The relationships between games and engines demonstrate several patterns:
1. Commercial games reimplemented with open-source engines to run on modern platforms
2. Original games built on established open-source engines like Godot or Bevy
3. Custom engines developed for specific games or genres
4. Specialized engines shared among multiple games in the same series or genre

This diversity reflects the vibrant and collaborative nature of the open-source game development community.

Sources: [README.md:1-270]()

---

# Page: Open Source Game Discovery Resources

# Open Source Game Discovery Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document describes the external resources linked in the bobeff/open-source-games repository that provide additional options for discovering open-source games. These resources complement the main repository's direct listing of games and offer specialized collections, alternative categorization methods, or additional details about open-source game projects.

For information about the genre-based categorization used in the repository itself, see [Game Categories Overview](#2).

## Purpose of External Resources

The bobeff/open-source-games repository serves as a curated index of open-source games and game remakes, organized primarily by genre. However, the open-source game ecosystem is vast and constantly evolving. The "Other lists" section in the repository points to specialized external resources that provide complementary discovery options, alternative organizational structures, or more specific focuses.

```mermaid
flowchart TD
    subgraph "bobeff/open-source-games"
        main["Main Repository"]
        direct["Direct Game Listings by Genre"]
        other["Other Lists Section"]
    end
    
    subgraph "External Discovery Resources"
        awesome["Awesome Game Remakes"]
        github["Games on GitHub"]
        libre["Libre Game Wiki"]
        foss["FOSS Game Engine Projects"]
        trilarion["List of Open Source Games"]
        clones["Open Source Game Clones"]
        wiki["Wikipedia List"]
    end
    
    main --> direct
    main --> other
    other --> awesome
    other --> github
    other --> libre
    other --> foss
    other --> trilarion
    other --> clones
    other --> wiki
```

Sources: [README.md:255-269]()

## External Resource Breakdown

The repository links to seven external resources, each with its own focus and organizational approach:

### Awesome Game Remakes

A curated list that specifically focuses on open-source reimplementations and remakes of commercial games. This resource is particularly useful for users interested in modern, open-source versions of classic games.

### Games on GitHub

A comprehensive collection of games, game engines, and game-related resources hosted on GitHub. This resource has a technical focus and is valuable for developers looking for code examples or potential contribution opportunities.

### Libre Game Wiki

A community-maintained wiki dedicated to free/libre open-source games. The wiki provides detailed information about games, their development histories, and technical details beyond what's available in the main repository.

### FOSS Game Engine Replacement Projects

A forum thread that specifically lists open-source projects aiming to replace proprietary game engines. This specialized resource is particularly relevant for users interested in the technical aspects of game engine development and preservation efforts.

### List of Open Source Games by Trilarion

A highly structured and regularly updated collection of open-source games with additional metadata such as programming languages, platforms, and activity status. This resource provides more detailed filtering options compared to the main repository.

### Open Source Game Clones

A catalog that specifically focuses on open-source clones and reimplementations of commercial games, organized by the original game titles. This approach makes it particularly easy to find open-source alternatives to specific commercial games.

### Wikipedia List of Open-Source Video Games

A comprehensive and well-referenced list of notable open-source games with additional context and historical information. This resource benefits from Wikipedia's rigorous sourcing requirements and provides a more encyclopedic approach.

Sources: [README.md:255-269]()

## Resource Comparison

Each external resource has its own focus, strengths, and organizational approach:

| Resource | Primary Focus | Organizational Method | Update Frequency | Notable Features |
|----------|---------------|------------------------|-------------------|-----------------|
| Awesome Game Remakes | Commercial game remakes | Categorized list | Moderate | GitHub-based, curated |
| Games on GitHub | GitHub-hosted games | Programming language & type | High | Includes engines & frameworks |
| Libre Game Wiki | Free/libre games | Wiki categories | Community-driven | Detailed game articles |
| FOSS Engine Projects | Engine replacements | Forum thread | Moderate | Technical details |
| Trilarion's List | Comprehensive catalog | Multiple metadata fields | High | Advanced filtering |
| OS Game Clones | Game clones & remakes | Original game titles | High | Web-based UI with filtering |
| Wikipedia List | Notable OS games | Alphabetical & categories | Community-driven | Well-referenced |

Sources: [README.md:255-269]()

## Integration with Repository Structure

The external resources complement the main repository structure by providing alternative entry points and specialized collections:

```mermaid
graph TD
    subgraph "Discovery Pathways"
        main["Main Repository<br>Genre-based Organization"]
        external["External Resources<br>Alternative Organizations"]
    end
    
    subgraph "Game Project Types"
        original["Original Games"]
        remakes["Reimplementations"]
        clones["Clones"]
        engines["Engine Projects"]
    end
    
    main --> original
    main --> remakes
    main --> clones
    main --> engines
    
    external --> original
    external --> remakes
    external --> clones
    external --> engines
    
    specialized1["Awesome Game Remakes"] --> remakes
    specialized1 --> clones
    
    specialized2["FOSS Game Engine Projects"] --> engines
    
    specialized3["OS Game Clones"] --> clones
    specialized3 --> remakes
```

Sources: [README.md:255-269]()

## Resource Access Patterns

Different resources are more appropriate depending on a user's discovery goals:

```mermaid
flowchart TD
    start["User Discovery Need"]
    
    genreFind["Find Games by Genre"]
    platformFind["Find Games by Platform"]
    origFind["Find Games by Original Title"]
    codeFind["Find Games by Code/Implementation"]
    
    start --> genreFind
    start --> platformFind
    start --> origFind
    start --> codeFind
    
    genreFind --> main["Main Repository"]
    genreFind --> wiki["Wikipedia List"]
    
    platformFind --> trilarion["Trilarion's List"]
    platformFind --> libre["Libre Game Wiki"]
    
    origFind --> clones["OS Game Clones"]
    origFind --> awesome["Awesome Game Remakes"]
    
    codeFind --> github["Games on GitHub"]
    codeFind --> foss["FOSS Engine Projects"]
```

Sources: [README.md:255-269]()

## Direct vs. Meta-Index Function

The repository serves both as a direct index of games and as a meta-index pointing to other specialized resources:

```mermaid
graph TD
    repo["bobeff/open-source-games Repository"]
    
    direct["Direct Index Function<br>README.md Game Listings"]
    meta["Meta-Index Function<br>Other Lists Section"]
    
    repo --> direct
    repo --> meta
    
    subgraph "Direct Game Listings"
        action["Action Games"]
        adventure["Adventure Games"]
        rpg["RPGs"]
        strategy["Strategy Games"]
        etc["...Other Genres"]
    end
    
    subgraph "Meta-Index Entries"
        awesome["Awesome Game Remakes"]
        github["Games on GitHub"]
        libre["Libre Game Wiki"]
        foss["FOSS Engine Projects"]
        trilarion["Trilarion's List"]
        clones["OS Game Clones"]
        wiki["Wikipedia List"]
    end
    
    direct --> action
    direct --> adventure
    direct --> rpg
    direct --> strategy
    direct --> etc
    
    meta --> awesome
    meta --> github
    meta --> libre
    meta --> foss
    meta --> trilarion
    meta --> clones
    meta --> wiki
```

Sources: [README.md:3-23](), [README.md:255-269]()

## Resource Selection Guidelines

When looking for open-source games, consider using these resources in the following ways:

1. **Start with the main repository** for a genre-based overview of notable open-source games
2. **Use Awesome Game Remakes or OS Game Clones** if looking for open-source versions of commercial games
3. **Check Games on GitHub** for projects with active development and contribution opportunities
4. **Consult Trilarion's List** for more detailed filtering by technical criteria
5. **Visit Libre Game Wiki** for in-depth information about specific games
6. **Browse FOSS Game Engine Projects** for engine-level reimplementations
7. **Reference the Wikipedia List** for well-established, notable open-source games

## Conclusion

The external resources linked in the "Other lists" section significantly expand the discovery options beyond what's directly listed in the main repository. These complementary resources provide alternative organizational approaches, specialized focuses, and additional details that help users navigate the diverse ecosystem of open-source games.

By combining the direct listings in the repository with these external resources, users can comprehensively explore the open-source game landscape from multiple perspectives and find projects that match their specific interests, whether they're players looking for games to enjoy or developers seeking projects to study or contribute to.

Sources: [README.md:255-269]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE

</details>



This document explains the licensing of the open-source-games repository, detailing the CC0 1.0 Universal license it employs, and what this means for users and contributors. This page focuses specifically on the repository's license, not the individual licenses of the games listed within the repository.

## Repository License Overview

The open-source-games repository is released under the Creative Commons Zero (CC0) 1.0 Universal license. This is a public domain dedication that effectively waives all copyright and related rights to the greatest extent possible under law.

```mermaid
flowchart LR
    subgraph "Repository Components"
        direction TB
        readme["README.md"]
        categories["Game Categories"]
        links["Game Links"]
        metadata["Repository Metadata"]
    end
    
    license["CC0 1.0 Universal License"]
    
    license -->|"covers"| readme
    license -->|"covers"| categories
    license -->|"covers"| links
    license -->|"covers"| metadata
```

Sources: [LICENSE:1-4]()

## CC0 1.0 Universal Explained

The CC0 1.0 Universal license is designed to place works into the public domain, or as close as legally possible in jurisdictions where public domain dedication is not possible. It has a specific legal structure to ensure maximum freedom for users.

```mermaid
flowchart TD
    cc0["CC0 1.0 Universal"]
    
    cc0 -->|"consists of"| waiver["Complete Copyright Waiver"]
    cc0 -->|"includes"| fallback["Public License Fallback"]
    cc0 -->|"contains"| limitations["Limitations & Disclaimers"]
    
    waiver -->|"applies to"| copyright["Copyright"]
    waiver -->|"applies to"| related["Related Rights"]
    waiver -->|"applies to"| database["Database Rights"]
    waiver -->|"applies to"| moral["Moral Rights"]
    
    fallback -->|"activates if"| waiver_invalid["Waiver Judged Invalid"]
    
    limitations -->|"excludes"| trademarks["Trademarks & Patents"]
    limitations -->|"excludes"| warranties["Warranties"]
    limitations -->|"excludes"| thirdparty["Third-party Rights"]
```

Sources: [LICENSE:14-61](), [LICENSE:102-121]()

## Key Provisions

The license contains several key provisions that determine how the repository content can be used:

### 1. Waiver of Rights

The licensor permanently relinquishes all copyright and related rights worldwide for the maximum duration permitted by law.

Sources: [LICENSE:63-79]()

### 2. Public License Fallback

If any part of the waiver is judged legally invalid, a royalty-free, non-exclusive license is granted with essentially the same freedoms.

Sources: [LICENSE:80-100]()

### 3. Limitations and Disclaimers

The license explicitly excludes trademarks and patents from the waiver and offers no warranties.

Sources: [LICENSE:102-121]()

## License Implications

The CC0 1.0 Universal license has several important implications for users and contributors:

| Activity | Permitted Under CC0 | Notes |
|----------|---------------------|-------|
| Copy repository content | ✓ | Can be copied in whole or in part |
| Create derivative works | ✓ | No restrictions on modifications |
| Commercial use | ✓ | Can be used for commercial purposes |
| Attribution | Optional | Not required, but appreciated |
| Sublicensing | ✓ | Can be redistributed under different terms |
| Patent use | ✗ | Patents not covered by license |
| Trademark use | ✗ | Trademarks not covered by license |
| Liability | ✗ | No warranty or liability provided |

Sources: [LICENSE:14-37](), [LICENSE:102-121]()

## Repository vs. Individual Game Licenses

It's crucial to understand that the CC0 license applies only to the repository itself (the catalog of games), not to the individual games listed within it. Each game has its own separate license.

```mermaid
flowchart TD
    repo["Open-Source-Games Repository"]
    repo_license["CC0 1.0 Universal License"]
    
    game1["Game 1"]
    game2["Game 2"]
    game3["Game 3"]
    
    license1["GPL License"]
    license2["MIT License"]
    license3["Custom License"]
    
    repo -->|"lists"| game1
    repo -->|"lists"| game2
    repo -->|"lists"| game3
    
    repo -->|"governed by"| repo_license
    
    game1 -->|"governed by"| license1
    game2 -->|"governed by"| license2
    game3 -->|"governed by"| license3
    
    repo_license -.-|"does NOT apply to"| game1
    repo_license -.-|"does NOT apply to"| game2
    repo_license -.-|"does NOT apply to"| game3
```

Sources: [LICENSE:1-4]()

## Public Domain Dedication vs. Open Source Licenses

The CC0 1.0 Universal is fundamentally different from most open source licenses in that it does not impose any conditions on use.

```mermaid
flowchart LR
    subgraph "Rights Waived Under CC0"
        direction TB
        reproduce["Right to Reproduce"]
        adapt["Right to Adapt"]
        distribute["Right to Distribute"]
        perform["Right to Perform/Display"]
        moral_rights["Moral Rights"]
        database["Database Rights"]
    end
    
    subgraph "Typical Open Source License Requirements"
        direction TB
        attribution["Attribution"]
        notice["License Notice"]
        copyleft["Copyleft/Share-alike"]
        source["Source Code Provision"]
    end
    
    cc0["CC0 1.0 Universal"] -->|"waives"| reproduce
    cc0 -->|"waives"| adapt
    cc0 -->|"waives"| distribute
    cc0 -->|"waives"| perform
    cc0 -->|"waives"| moral_rights
    cc0 -->|"waives"| database
    
    cc0 -.-|"does NOT require"| attribution
    cc0 -.-|"does NOT require"| notice
    cc0 -.-|"does NOT require"| copyleft
    cc0 -.-|"does NOT require"| source
```

Sources: [LICENSE:40-61](), [LICENSE:63-79]()

## Practical Implications for Repository Users

The CC0 license provides significant freedom for users of the open-source-games repository:

1. **Forking and Modification**: You can fork the repository, add or remove games, reorganize categories, or make any other modifications without restriction.

2. **Commercial Use**: The repository content can be used for commercial purposes, such as incorporation into a commercial game discovery platform.

3. **No Attribution Required**: While attribution is appreciated, it is not legally required under CC0.

4. **No Warranty**: The repository is provided "as-is" with no warranties of any kind.

Sources: [LICENSE:14-37](), [LICENSE:106-112]()

## Contributing to the Repository

When contributing to the open-source-games repository, you should understand that your contributions will also be covered by the CC0 1.0 Universal license. This means you are permanently relinquishing all copyright and related rights to your contribution.

Sources: [LICENSE:32-38]()

## Summary

The CC0 1.0 Universal license provides maximum freedom for users of the open-source-games repository by effectively placing the repository content in the public domain. This enables unrestricted copying, modification, distribution, and use of the repository content, while explicitly disclaiming warranties and excluding trademark and patent rights.

It's important to remember that this license applies only to the repository itself, not to the individual games listed within it. Each game maintains its own separate license terms that must be respected.