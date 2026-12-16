<!-- source: DeepWiki mcp.deepwiki.com · repo bobeff/open-source-games · page 2 Game Categories Overview · fetched 2026-11-12 -->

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

