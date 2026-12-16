<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCity2k/OpenCity2k · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



## Purpose and Scope
OpenCity2k is a free and open-source re-implementation of the classic city-building game *SimCity 2000*. The core goal of the project is to provide a faithful recreation of the original game's simulation and rendering behavior, while introducing modern enhancements such as infinite cities, expanded graphical customization, additional network types, new buildings, history tracking, replays, and multiplayer support [README.md:1-2]. 

This page serves as a high-level parent guide to the project. For detailed setup guides, see [Getting Started](#1.1). For an in-depth tour of the codebase layout, see [Repository Map](#1.2).

Sources: `README.md:1-2`

---

## Project Goals and Architecture
The architecture of OpenCity2k is designed with a separation between simulation logic and client rendering to facilitate future multiplayer capabilities [README.md:8-11]. The system is split into two primary components:
- **Server**: Runs the core simulation loop and handles game state updates, implemented primarily in Python [README.md:8-9].
- **Client**: Manages the game engine, user interface, and communication with the server [README.md:10-11].

To achieve compatibility with original game assets, OpenCity2k includes parsing modules capable of reading native file formats such as `.sc2` city files, `.mif` tilesets, `.scn` scenarios, and data archives (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`, `TEXT_USA.DAT`, `DATA_USA.DAT`) [README.md:13-25].

```mermaid
graph TD
    ClientEngine["ClientEngine (Panda3D/Kivy)"] -->|Communication| ServerSimulation["ServerSimulation (Python)"]
    ServerSimulation -->|Loads| Sc2Parser["sc2_parse.py:parse_city()"]
    ServerSimulation -->|Reads IFF| IffParser["sc2_iff_parse.py:parse_iff()"]
    ServerSimulation -->|Parses Assets| ImageParser["image_parse.py"]
    ServerSimulation -->|Extracts Tiles| TilesetParser["tileset_parse.py"]
```
*Figure 1: High-level architectural mapping of OpenCity2k components to core Python parsing modules.*

Sources: `README.md:8-15`, `README.md:28-45`

---

## Dependencies and Licensing
OpenCity2k is written for **Python 3.6+** and relies on the **Pillow** library for image manipulation and sprite rendering [README.md:16-19]. 

The project is licensed under the **GNU Affero General Public License v3 (AGPLv3)**, ensuring that modifications made to network-accessible server instances remain open-source for the community [README.md:80-81], [LICENSE.md:1-48].

```mermaid
graph LR
    OpenCity2kCode["OpenCity2k Codebase"] -->|Requires| PythonEnv["Python 3.6+"]
    OpenCity2kCode -->|Requires| PillowLib["Pillow (Image Processing)"]
    OpenCity2kCode -->|Licensed Under| AGPL["AGPLv3 LICENSE.md"]
```
*Figure 2: Dependency and licensing structure of OpenCity2k.*

Sources: `README.md:16-19`, `README.md:80-81`, `LICENSE.md:1-48`

---

## Repository Layout & Child Pages
The repository organizes core game libraries, command-line utilities, and parsing scripts into distinct directories. Detailed documentation for specific areas of the codebase is split into the following child pages:

- **[Getting Started](#1.1)**: Covers Python 3.6+/Pillow setup instructions, acquiring original game assets (`.sc2`, `.mif`, `LARGE.DAT`, `PAL_MSTR.BMP`), repository conventions, and `.gitignore` rules.
- **[Repository Map](#1.2)**: Provides a structural tour of core modules (`Data/`, `Data Parsing Scripts/`, `Examples & Utilities/`) and their interdependencies.

Sources: `README.md:27-75`

---

