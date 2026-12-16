<!-- source: DeepWiki mcp.deepwiki.com · repo nokka/d2s · page 4 Character Data Model · fetched 2026-11-16 -->

# Character Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [character.go](character.go)

</details>



The purpose of this section is to outline the Go data structures and JSON presentation layers that represent a fully parsed Diablo II character save (`.d2s`) file. At the core of the library is the `Character` aggregate type [character.go:9-18](), which aggregates metadata, attributes, skill trees, inventories, and quests. 

Because this is a parent page, detailed struct layouts, offset mappings, and bitflag rules are deferred to the child pages. For a complete structural breakdown, consult the following child topics:
- [Character and Header Structs](#4.1)
- [Attributes and Skills](#4.2)
- [Enumerations and Value Types](#4.3)
- [Quest Progression](#4.4)

---

## Character Aggregate and Serialization Overview

The top-level `Character` struct [character.go:9-18]() acts as the unified container holding all parsed sections of the save file. Serialization to JSON is managed by custom marshalers—notably `Header.MarshalJSON()` [character.go:21-87]()—which translate internal numeric identifiers, raw skill IDs, and bitflags into human-readable strings and structured sub-objects.

```mermaid
graph TD
    CharacterStruct["Character struct\ncharacter.go:9-18"] --> HeaderField["Header struct\ncharacter.go:90-147"]
    CharacterStruct --> AttributesField["Attributes struct\ncharacter.go:11"]
    CharacterStruct --> SkillsField["Skill slice\ncharacter.go:12"]
    CharacterStruct --> ItemsField["Item slice\ncharacter.go:13"]
    CharacterStruct --> CorpseField["CorpseItems slice\ncharacter.go:14"]
    CharacterStruct --> MercField["MercItems slice\ncharacter.go:15"]
    CharacterStruct --> GolemField["GolemItem pointer\ncharacter.go:16"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Character Aggregate Mapping to Code Entities*

Sources: `character.go:9-18`, `character.go:90-147`

---

## Header Marshaling and Presentation Layer

The `Header` struct contains character configuration, stats, waypoint bytes, and quest records. To provide clean JSON outputs, `Header.MarshalJSON()` [character.go:21-87]() maps raw fields like `LeftSkill` and `RightSkill` through `skillMap`, converts status bytes via `readableStatus`, and nests per-difficulty quest structures.

```mermaid
graph TD
    HeaderMarshal["Header.MarshalJSON()\ncharacter.go:21-87"] --> SkillLookups["skillMap conversions\ncharacter.go:24-42"]
    HeaderMarshal --> AssignedList["AssignedSkills iteration\ncharacter.go:44-50"]
    HeaderMarshal --> AnonymousStruct["Anonymous JSON Struct\ncharacter.go:52-86"]
    AnonymousStruct --> QuestsNormal["QuestsNormal\ncharacter.go:65"]
    AnonymousStruct --> QuestsNm["QuestsNm\ncharacter.go:66"]
    AnonymousStruct --> QuestsHell["QuestsHell\ncharacter.go:67"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Header JSON Serialization Pipeline*

Sources: `character.go:21-87`

---

## Component Details and Child Pages

### 4.1 Character and Header Structs
The root container `Character` [character.go:9-18]() combines metadata with item lists such as `Items`, `CorpseItems`, `MercItems`, and `GolemItem`. The `Header` struct [character.go:90-147]() defines fixed-size byte arrays for save identifiers, mercenary attributes, waypoint markers, and NPC introductory states. 

For full binary offsets and JSON field mappings, see [Character and Header Structs](#4.1).

Sources: `character.go:9-18`, `character.go:90-147`

### 4.2 Attributes and Skills
Character attributes and skill allocations are stored following the header block. The `skillData` helper [character.go:149-152]() parses raw skill points preceding item lists. 

For the complete layout of stat bit maps, attribute counts, and class-specific skill offset maps, see [Attributes and Skills](#4.2).

Sources: `character.go:149-152`

### 4.3 Enumerations and Value Types
Fields inside `Header` make heavy use of custom value types such as `class` [character.go:100](), `status` [character.go:97](), `name` [character.go:96](), `progression` [character.go:98](), and `difficulty` [character.go:112](). These types implement custom serialization logic and string conversion methods like `h.Name.String()` [character.go:72]() and `h.Status.Readable()` [character.go:73]().

For detailed string mapping rules, see [Enumerations and Value Types](#4.3).

Sources: `character.go:72-74`, `character.go:96-112`

### 4.4 Quest Progression
Quest data is segregated by difficulty (`QuestsNormal`, `QuestsNm`, `QuestsHell`) within the `Header` struct [character.go:123-125]() and exposed via custom `quests` types during JSON marshalling [character.go:65-67](). 

For bitflag definitions across acts and specific side quests like the Prison of Ice, see [Quest Progression](#4.4).

Sources: `character.go:65-67`, `character.go:123-125`

---

