<!-- source: DeepWiki mcp.deepwiki.com · repo bobeff/open-source-games · page 1 Home · fetched 2026-11-12 -->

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

