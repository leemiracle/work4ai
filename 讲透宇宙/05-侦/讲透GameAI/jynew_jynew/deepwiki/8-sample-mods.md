<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 8 Sample Mods · fetched 2026-11-12 -->

# Sample Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/101.png
- jyx2/Assets/Mods/SAMPLE/BuildSource/head/60.png
- jyx2/Assets/Mods/SAMPLE/Lua/0.lua
- jyx2/Assets/Mods/SAMPLE/Lua/102.lua
- jyx2/Assets/Mods/SAMPLE/Lua/2.lua
- jyx2/Assets/Mods/SAMPLE/Lua/618.lua
- jyx2/Assets/Mods/SAMPLE/Lua/619.lua
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/01_moqiaoshanzhuang.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/02_wanzhushuyuan.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/03_chaensi.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/04_zhongmingge.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/07_yingsugu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/08_gezilou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling/NavMesh.asset
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/10_binhumaolu.unity
- jyx2/Assets/Mods/SAMPLE/Terrain/05_yilinlou.asset
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Lua/init.lua
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity

</details>



The Jyx2 (金庸群侠传3D重制版) project includes sample mods that demonstrate the modding capabilities of the framework. This document provides an overview of the included sample mods, their structure, and key features. For information about creating your own mods, see [Mod Configuration](#4.2).

## Overview of Sample Mods

Jyx2 comes with two main sample mods:

1. **SAMPLE Mod** - A story-driven traditional RPG experience
2. **Roguelike Mod** - A roguelike gameplay variant with procedurally generated battles

These mods demonstrate different approaches to gameplay and show how the modding system can be used to create varied experiences within the same framework.

### Mod Structure Diagram

```mermaid
graph TD
    subgraph "Mods Directory"
        SAMPLE["SAMPLE Mod"]
        Roguelike["xiastart_roguelike Mod"]
    end
    
    SAMPLE --> SAMPLE_Maps["Maps/GameMaps/*.unity"]
    SAMPLE --> SAMPLE_Lua["Lua/*.lua"]
    SAMPLE --> SAMPLE_BuildSource["BuildSource/RELEASE_NOTE.txt"]
    
    Roguelike --> Roguelike_Maps["Maps/GameMaps/0_wumingshangu.unity"]
    Roguelike --> Roguelike_Lua["Lua/wumingshangu.lua"]
    Roguelike --> Roguelike_BattleMaps["Maps/BattlesMaps/Jyx2Battle_*.unity"]
    Roguelike --> Roguelike_BuildSource["BuildSource/RELEASE_NOTE.txt"]
    
    SAMPLE_Maps --> MapScenes["Multiple Game Scenes<br>00_mochuanlinju<br>01_moqiaoshanzhuang<br>etc."]
    SAMPLE_Lua --> LuaScripts["Story & Event Scripts<br>0.lua<br>618.lua<br>619.lua<br>etc."]
    
    Roguelike_Lua --> RoguelikeScript["Battle Generation<br>Enemy Scaling<br>Reward System"]
```

Sources:
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/
- jyx2/Assets/Mods/SAMPLE/Lua/
- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity
- jyx2/Assets/Mods/xiastart_roguelike/Maps/BattlesMaps/Jyx2Battle_12.unity
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt

## SAMPLE Mod

The SAMPLE mod is a traditional story-based RPG experience that showcases the core gameplay of Jyx2. It serves as a reference implementation for mod creators.

### Map Structure

The SAMPLE mod contains multiple map scenes representing different locations in the game world:

| Map Scene File | Description |
|----------------|-------------|
| 00_mochuanlinju.unity | Mo Chuan Lin Residence |
| 01_moqiaoshanzhuang.unity | Mo Qiao Mountain Manor |
| 02_wanzhushuyuan.unity | Wan Zhu Academy |
| 03_chaensi.unity | Cha En Temple |
| 04_zhongmingge.unity | Zhong Ming Pavilion |
| 05_yilinlou.unity | Yi Lin Tower |
| 06_jiangjunfu.unity | General's Mansion |
| 07_yingsugu.unity | Ying Su Valley |
| 08_gezilou.unity | Ge Zi Tower |
| 09_niutouling.unity | Niu Tou Mountain |
| 10_binhumaolu.unity | Lakeside Path |

Each map contains game objects for:
- Terrain and environmental elements
- Interactive NPCs
- Event triggers
- Navigation meshes for character movement

Sources:
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/00_mochuanlinju.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/01_moqiaoshanzhuang.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/02_wanzhushuyuan.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/03_chaensi.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/04_zhongmingge.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/05_yilinlou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/06_jiangjunfu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/07_yingsugu.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/08_gezilou.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/09_niutouling.unity
- jyx2/Assets/Mods/SAMPLE/Maps/GameMaps/10_binhumaolu.unity

### Lua Scripts

The SAMPLE mod includes Lua scripts that control game events, dialogues, and story progression:

```mermaid
graph LR
    subgraph "Event Scripting"
        Start["Game Event Triggered"] --> LuaScript["Lua Script Executed"]
        LuaScript --> DialogEvents["Character Dialogue<br>Talk() function"]
        LuaScript --> BattleEvents["Battle Events<br>TryBattle() function"]
        LuaScript --> SceneManipulation["Scene Manipulation<br>jyx2_ReplaceSceneObject()"]
        LuaScript --> StateManagement["Game State Management<br>ModifyEvent()"]
    end
```

For example, script `0.lua` shows the game's introduction:

[jyx2/Assets/Mods/SAMPLE/Lua/0.lua:1-26]()

This script uses the following key functions:
- `ScreenVignette()` - Controls screen effects
- `Talk()` - Displays character dialogue
- `jyx2_ReplaceSceneObject()` - Manipulates scene objects
- `jyx2_PlayTimelineSimple()` - Plays cinematic sequences

Script `618.lua` demonstrates a more complex battle scenario and choice-driven narrative:

[jyx2/Assets/Mods/SAMPLE/Lua/618.lua:1-53]()

This script showcases:
- Battle initiation with `TryBattle()`
- Scene object manipulation with `jyx2_ReplaceSceneObject()`
- Player choices with `ShowSelectPanel()`
- Game ending handling with cutscenes and menu returns

Sources:
- jyx2/Assets/Mods/SAMPLE/Lua/0.lua
- jyx2/Assets/Mods/SAMPLE/Lua/618.lua
- jyx2/Assets/Mods/SAMPLE/Lua/619.lua

### Development Timeline

The SAMPLE mod has been continuously improved, as shown in its release notes:

| Date | Key Updates |
|------|-------------|
| 2022-12-06 | Fixed connection issues in Ge Zi Tower rooms |
| 2022-12-05 | Fixed path issues, animations, and map bugs |
| 2022-12-03 | Performance optimizations for mobile platforms |
| 2022-10-08 | Added Niu Niu Niu side quest |
| 2022-10-05 | Added Xu Ji side quest |
| 2022-10-01 | Added AI medical system |
| 2022-09-25 | Added sword skills acquisition |
| 2022-09-24 | Added Tong Si Er side quest |
| 2022-09-03 | Added Tao Liu Yi's memories and ending animations |

Sources:
- jyx2/Assets/Mods/SAMPLE/BuildSource/RELEASE_NOTE.txt

## Roguelike Mod

The Roguelike mod demonstrates how to create a completely different gameplay style within the Jyx2 framework, featuring procedurally generated battles and roguelike progression.

### Core Features

The Roguelike mod implements:
- Procedurally generated battles with scaling difficulty
- Dynamic enemy generation based on player level
- A reward system offering items, skill books, or companions
- Automatic saving to prevent save scumming

### Roguelike Gameplay Flow

```mermaid
flowchart TD
    StartGame["Start Game in<br>Nameless Valley"] --> TalkToNPC["Talk to NPC (South Sage)"]
    TalkToNPC --> StartBattle["Start Next Battle"]
    StartBattle --> GenerateEnemies["Generate Random Enemies<br>Based on Level"]
    GenerateEnemies --> BattleScene["Battle Scene"]
    BattleScene --> BattleResult{"Victory?"}
    BattleResult -->|"Yes"| AutoSave["Auto Save Game"]
    BattleResult -->|"No"| GameOver["Game Over"]
    AutoSave --> Rewards["Choose Reward:<br>Equipment, Book,<br>or Companion"]
    Rewards --> LevelUp["Level Increased"]
    LevelUp --> TalkToNPC
```

Sources:
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua
- jyx2/Assets/Mods/xiastart_roguelike/Maps/GameMaps/0_wumingshangu.unity
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt

### Key Script Function: Enemy Generation

The heart of the Roguelike mod is its enemy generation system:

[jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:75-89]()

The system creates enemies based on the current level:

[jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:93-138]()

Key features of this system:
- Randomly selects character IDs from the base game
- Clones and modifies them to fit the current level
- Scales character stats and skills based on level
- Adds additional skills at higher levels
- Ensures skills don't break animation systems

### Reward System

After each battle, players can choose from one of three rewards:

[jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua:253-292]()

Rewards include:
- Equipment items
- Martial arts skill books
- New companion characters (on odd-numbered levels only)

All rewards scale with the player's current level, and the game automatically saves after each reward selection to prevent save scumming.

Sources:
- jyx2/Assets/Mods/xiastart_roguelike/Lua/wumingshangu.lua

### Development Timeline

The Roguelike mod has been under active development:

| Date | Updates |
|------|---------|
| 2023-01-07 | Removed character-specific skill learning restrictions |
| 2023-01-03 | Fixed unlimited potion consumption bug |
| 2022-12-16 | Fixed battle freeze issues |
| 2022-12-15 | Adjusted difficulty and improved auto-battle speed |
| 2022-12-14 | Fixed package dependencies and gameplay balance |
| 2022-12-08 | Initial development |

Sources:
- jyx2/Assets/Mods/xiastart_roguelike/BuildSource/RELEASE_NOTE.txt

## Comparison of Mod Types

The following table compares the key differences between the two sample mods:

| Feature | SAMPLE Mod | Roguelike Mod |
|---------|------------|---------------|
| Gameplay Style | Story-driven traditional RPG | Procedural roguelike |
| Maps | Multiple detailed locations | Single main hub location |
| Progression | Linear narrative with choices | Level-based random battles |
| Content Focus | Character interactions and story | Combat and character building |
| Saving System | Manual saves | Forced auto-saves |
| Replayability | Based on story choices | Procedural content variation |
| Enemy Design | Pre-designed encounters | Dynamically generated |
| Reward System | Story-based | Choice of three rewards after each battle |

## Using Sample Mods as References

These sample mods provide valuable reference material for creating your own mods:

1. **For story-driven mods**: Study the SAMPLE mod's Lua scripts to learn how to:
   - Create character dialogues
   - Implement choice-driven narratives
   - Design battle encounters
   - Manipulate scene objects
   - Create cinematics

2. **For procedural/roguelike mods**: Analyze the Roguelike mod to understand:
   - Dynamic enemy generation
   - Scaling difficulty systems
   - Reward structures
   - Auto-save mechanisms
   - Replayable content design

These mods demonstrate the flexibility of the Jyx2 modding system and provide a solid foundation for creating your own unique gameplay experiences.

---

