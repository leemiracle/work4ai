<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 4 Novel Management Features · fetched 2026-11-12 -->

# Novel Management Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/analysis/analysis-character-appearances.js
- bibisco/app/components/chapters/scene-tags.html
- bibisco/app/components/chapters/scene-tags.js
- bibisco/app/components/characters/main-character-detail.html
- bibisco/app/components/characters/main-character-detail.js
- bibisco/app/components/characters/main-character-info-without-question.js
- bibisco/app/services/ChapterService.js
- bibisco/app/services/CollectionUtilService.js
- bibisco/app/services/DatetimeService.js
- bibisco/app/services/MainCharacterService.js
- bibisco/app/services/SecondaryCharacterService.js

</details>



## Overview and Purpose

This document describes bibisco's novel management features, which enable writers to organize and develop the narrative structure of their novels. These features include chapter and scene management, character development and tracking, tagging and organization tools, and related analytics.

For information about the rich text editor used for content creation, see [Rich Text Editor](#3.1). For export functionality, see [Export Functionality](#5.4).

## Core Data Model

The novel management system in bibisco is built around a hierarchical data model that organizes content from the highest level (parts) down to the most detailed elements (scene revisions and tags).

### Novel Structure Hierarchy

```mermaid
graph TD
    A["Project"] --> B["Parts"]
    A --> CP["Prologue"]
    A --> CE["Epilogue"]
    
    B --> C["Chapters"]
    C --> D["Scenes"]
    D --> E["Scene Revisions"]
    E --> F1["Scene Content"]
    E --> F2["Scene Tags"]
    
    F2 --> G1["POV (Point of View)"]
    F2 --> G2["Characters"]
    F2 --> G3["Location"]
    F2 --> G4["Time"]
    F2 --> G5["Strands"]
    F2 --> G6["Objects"]
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F2 stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:16-1035](), [bibisco/app/components/chapters/scene-tags.js:16-367]()

## Chapter Management

Chapters are the main organizational units of a novel. In bibisco, chapters can be regular chapters within parts, or special chapters like prologues and epilogues.

### Chapter Types and Organization

- **Regular Chapters**: Numbered chapters that form the main content
- **Prologue**: Optional introductory chapter (position -1)
- **Epilogue**: Optional concluding chapter (position -2)
- **Parts**: Optional groupings of chapters

### Chapter Operations

```mermaid
graph TD
    A["ChapterService"] --> B["Insert Chapter"]
    A --> C["Update Chapter"]
    A --> D["Move Chapter"]
    A --> E["Remove Chapter"]
    A --> F["Get Chapters"]
    
    B --> B1["insert()"]
    B --> B2["insertPrologue()"]
    B --> B3["insertEpilogue()"]
    
    C --> C1["update()"]
    C --> C2["updateChapterStatusWordsCharactersWithoutCommit()"]
    
    D --> D1["move()"]
    D --> D2["moveToPart()"]
    
    F --> F1["getChapters()"]
    F --> F2["getChaptersWithPrologueAndEpilogue()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:24-548]()

### Parts Management

Parts provide a higher-level organizational structure for chapters. A novel can have multiple parts, each containing multiple chapters.

```mermaid
sequenceDiagram
    participant User
    participant ChapterService
    participant PartsCollection
    participant ChaptersCollection
    
    User->>ChapterService: Insert Part
    ChapterService->>PartsCollection: insertPart()
    PartsCollection-->>ChapterService: New Part
    
    User->>ChapterService: Move Chapter to Part
    ChapterService->>PartsCollection: Update Source Part
    ChapterService->>PartsCollection: Update Target Part
    ChapterService->>ChaptersCollection: Update Chapter Position
```

Sources: [bibisco/app/services/ChapterService.js:246-515]()

### Chapter Status Tracking

Chapters have a status that reflects the completion state of both the chapter's reason card and all its scenes:

- **todo**: All scenes and reason card are marked as "to do"
- **done**: All scenes and reason card are marked as "done"
- **tocomplete**: Mixed status (some done, some to do)

```javascript
// Status calculation logic
if (totalTodo === totalStatuses) {
  chapter.status = 'todo';
} else if (totalDone === totalStatuses) {
  chapter.status = 'done';
} else {
  chapter.status = 'tocomplete';
}
```

Sources: [bibisco/app/services/ChapterService.js:568-623]()

## Scene Management

Scenes are the building blocks of chapters. Each scene represents a distinct narrative unit, has its own content and metadata, and can be managed independently.

### Scene Structure and Revisions

A key feature of bibisco's scene management is the revision system, allowing writers to maintain multiple versions of each scene.

```mermaid
classDiagram
    class Scene {
        $loki: number
        chapterid: number
        position: number
        title: string
        revision: number
        revisions: SceneRevision[]
        status: string
        words: number
        characters: number
    }
    
    class SceneRevision {
        text: string
        povid: string
        povcharacterid: string
        locationid: number
        time: string
        timegregorian: boolean
        scenecharacters: string[]
        scenestrands: number[]
        sceneobjects: number[]
        words: number
        characters: number
    }
    
    Scene "1" --> "*" SceneRevision : contains
```

Sources: [bibisco/app/services/ChapterService.js:746-904](), [bibisco/app/components/chapters/scene-tags.js:22-366]()

### Scene Operations

```mermaid
graph TD
    A["ChapterService"] --> B["Scene Operations"]
    
    B --> C["insertScene()"]
    B --> D["updateScene()"]
    B --> E["removeScene()"]
    B --> F["moveScene()"]
    B --> G["moveSceneToAnotherChapter()"]
    
    B --> H["Revision Operations"]
    H --> I["insertSceneRevision()"]
    H --> J["changeSceneRevision()"]
    H --> K["deleteActualSceneRevision()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style H stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:763-951]()

## Scene Tagging System

The scene tagging system is a powerful feature that allows writers to associate metadata with scenes for better organization and analysis. Tags include POV, characters, locations, objects, time, and narrative strands.

### Scene Tags Interface

The scene tags interface allows writers to associate each scene with:

1. **Point of View (POV)**: First person on major character, first person on minor character, third person limited, third person omniscient, third person objective, or second person
2. **POV Character**: If using a POV type that requires a focal character
3. **Characters**: All characters appearing in the scene
4. **Location**: Where the scene takes place
5. **Objects**: Items relevant to the scene (Supporter Edition)
6. **Time**: When the scene takes place (date/time)
7. **Narrative Strands**: Story threads the scene belongs to

```mermaid
graph TD
    A["SceneTagsController"] --> B["Initialize Tags"]
    A --> C["Toggle Tag Functions"]
    A --> D["Save Tags"]
    
    B --> B1["initPointOfViews()"]
    B --> B2["initSceneCharacters()"]
    B --> B3["initLocations()"]
    B --> B4["initObjects()"]
    B --> B5["initStrands()"]
    
    C --> C1["togglePov()"]
    C --> C2["togglePovCharacter()"]
    C --> C3["toggleSceneCharacter()"]
    C --> C4["toggleLocation()"]
    C --> C5["toggleObject()"]
    C --> C6["toggleStrand()"]
    
    D --> D1["executeSave()"]
    D1 --> D2["ChapterService.updateScene()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [bibisco/app/components/chapters/scene-tags.js:22-366](), [bibisco/app/components/chapters/scene-tags.html:1-174]()

### Tag Structure in Scene Revisions

Each scene revision stores the following tag information:

```javascript
scenerevision = {
  characters: 0,
  locationid: null,
  povid: null,
  povcharacterid: null,
  scenecharacters: [],    // Format: ['m_123', 's_456']
  sceneobjects: [],       // Format: [123, 456]
  scenestrands: [],       // Format: [123, 456]
  text: '',
  time: null,
  timegregorian: true,
  words: 0
};
```

Sources: [bibisco/app/services/ChapterService.js:792-827](), [bibisco/app/components/chapters/scene-tags.js:58-186]()

## Character Management

Characters are a fundamental element of any novel. Bibisco provides comprehensive tools for managing both main and secondary characters and tracking their appearances throughout the story.

### Character Types and Hierarchy

```mermaid
graph TD
    A["Characters"] --> B["Main Characters"]
    A --> C["Secondary Characters"]
    
    B --> B1["Personal Data"]
    B --> B2["Physionomy"]
    B --> B3["Behaviors"]
    B --> B4["Psychology"]
    B --> B5["Sociology"]
    B --> B6["Ideas/Passions"]
    B --> B7["Life Before Story"]
    B --> B8["Conflict"]
    B --> B9["Evolution"]
    B --> B10["Custom Info (Supporter Edition)"]
    B --> B11["Notes (Supporter Edition)"]
    
    C --> C1["Description"]
    C --> C2["Images"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [bibisco/app/components/characters/main-character-detail.html:1-166](), [bibisco/app/services/MainCharacterService.js:16-357]()

### Character Transformation

Bibisco supports transformation between main and secondary characters, preserving character data during the conversion:

```mermaid
sequenceDiagram
    participant User
    participant MainCharacterService
    participant SecondaryCharacterService
    participant ChapterService
    participant GroupService
    
    User->>MainCharacterService: transformIntoSecondary(id)
    MainCharacterService->>SecondaryCharacterService: insertWithoutCommit(character)
    MainCharacterService->>SecondaryCharacterService: Populate details
    MainCharacterService->>GroupService: Copy group memberships
    MainCharacterService->>ChapterService: Update scene references
    MainCharacterService->>MainCharacterService: Remove main character
    SecondaryCharacterService-->>User: Return new secondary character
    
    User->>SecondaryCharacterService: transformIntoMain(id)
    SecondaryCharacterService->>MainCharacterService: insertWithoutCommit(character)
    SecondaryCharacterService->>MainCharacterService: Populate details
    SecondaryCharacterService->>GroupService: Copy group memberships
    SecondaryCharacterService->>ChapterService: Update scene references
    SecondaryCharacterService->>SecondaryCharacterService: Remove secondary character
    MainCharacterService-->>User: Return new main character
```

Sources: [bibisco/app/services/MainCharacterService.js:280-337](), [bibisco/app/services/SecondaryCharacterService.js:127-178]()

### Character References in Scenes

Characters are referenced in scenes using a prefix system:

- Main characters: `m_<characterId>`
- Secondary characters: `s_<characterId>`

This system allows the application to distinguish between character types while maintaining a unified tagging interface.

```javascript
// Example of referencing main and secondary characters in a scene
for (let i = 0; i < mainCharacters.length; i++) {
  let itemid = 'm_' + mainCharacters[i].$loki;
  characters.push({
    id: itemid,
    name: mainCharacters[i].name,
    selected: isselected
  });
}

for (let i = 0; i < secondaryCharacters.length; i++) {
  let itemid = 's_' + secondaryCharacters[i].$loki;
  characters.push({
    id: itemid,
    name: secondaryCharacters[i].name,
    selected: isselected
  });
}
```

Sources: [bibisco/app/components/chapters/scene-tags.js:203-243]()

## Word Count Tracking

Bibisco provides comprehensive word counting features to help authors track their writing progress over time.

### Word Count Data Collection

The system tracks word counts at multiple levels:

- **Scene level**: Individual scene word counts
- **Chapter level**: Aggregated word counts from all scenes in a chapter
- **Novel level**: Total word count across all chapters
- **Daily tracking**: Word counts written per day

### Word Count Analysis

```mermaid
graph LR
    A["ChapterService"] --> B["Word Count Methods"]
    
    B --> C["getTotalWordsAndCharacters()"]
    B --> D["checkWordsWrittenInit()"]
    B --> E["getWordsWrittenLast30Days()"]
    B --> F["getWordsWrittenMonthAvg()"]
    B --> G["getWordsWrittenDayOfWeek()"]
    B --> H["updateWordsWrittenTodayWithoutCommit()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:73-230](), [bibisco/app/services/ChapterService.js:626-650]()

### Word Count Calculation Process

```mermaid
sequenceDiagram
    participant Scene
    participant Chapter
    participant ChapterService
    
    Scene->>Scene: Update content
    Scene->>Scene: Calculate word count
    Scene->>ChapterService: updateScene()
    ChapterService->>ChapterService: updateSceneWithoutCommit()
    ChapterService->>ChapterService: updateChapterStatusWordsCharactersWithoutCommit()
    ChapterService->>Chapter: Update total word count
    ChapterService->>ChapterService: updateWordsWrittenTodayWithoutCommit()
```

Sources: [bibisco/app/services/ChapterService.js:868-904](), [bibisco/app/services/ChapterService.js:568-650]()

## Group and Collection Management

Bibisco uses a collection-based data model with utilities for managing groups of elements (chapters, scenes, characters, etc.).

### Collection Utility Operations

```mermaid
graph TD
    A["CollectionUtilService"] --> B["Data Operations"]
    A --> C["CRUD Operations"]
    A --> D["Position Management"]
    
    B --> B1["getData()"]
    B --> B2["getDataSortedByPosition()"]
    B --> B3["getDataSortedByField()"]
    
    C --> C1["insert()"]
    C --> C2["update()"]
    C --> C3["remove()"]
    
    D --> D1["move()"]
    D --> D2["shiftUp()"]
    D --> D3["shiftDown()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [bibisco/app/services/CollectionUtilService.js:16-285]()

### Scene Groups and Chapter Groups

Scenes can be associated with groups through their tags (characters, locations, objects, strands). ChapterService provides methods to find all groups associated with a scene or chapter:

```mermaid
graph TD
    A["Scene Tags"] --> B["Character Groups"]
    A --> C["Location Groups"]
    A --> D["Object Groups"]
    A --> E["Strand Groups"]
    
    B --> F["getSceneGroups()"]
    C --> F
    D --> F
    E --> F
    
    F --> G["getChapterGroups()"]
    
    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:953-1015]()

## Integration with Other Components

Novel management features integrate with other components of the bibisco system, providing a comprehensive writing environment.

### Core Dependencies and Interactions

```mermaid
graph TD
    A["Novel Management"] --> B["Chapter Service"]
    A --> C["Character Services"]
    A --> D["Location Service"]
    A --> E["Strand Service"]
    
    B --> F["Scene Tags"]
    B --> G["Scene Revisions"]
    B --> H["Word Count Tracking"]
    
    C --> I["Main Character Service"]
    C --> J["Secondary Character Service"]
    C --> K["Character Detail Components"]
    
    F --> L["Date/Time Service"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:16-1035](), [bibisco/app/components/chapters/scene-tags.js:22-366](), [bibisco/app/services/MainCharacterService.js:16-357](), [bibisco/app/services/DatetimeService.js:16-41]()

## Configuration and Properties

Novel management features can be configured through application settings:

| Property | Description | Default |
|----------|-------------|---------|
| autoSaveEnabled | Automatically save when navigating away | false |
| wordCountMode | Method used for counting words | Standard |
| lastScenetimeTag | Last time setting used in a scene | "" |

Sources: [bibisco/app/components/chapters/scene-tags.js:359-364](), [bibisco/app/services/ChapterService.js:916-918]()

## Summary

Bibisco's novel management features provide a comprehensive system for organizing, developing, and tracking a novel's structure, characters, and progress. The hierarchical organization of parts, chapters, and scenes, combined with the rich tagging system and character management tools, offers writers powerful ways to develop and visualize their stories.

These features are interconnected with other components of the application to provide a seamless writing experience, from initial planning to final draft tracking.

---

