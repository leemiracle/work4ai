<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 6 Statistics System · fetched 2026-11-12 -->

# Statistics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/statistics.ts
- webviews/src/charts/line.js
- webviews/src/stats.html
- webviews/src/stats.js

</details>



The Statistics System provides comprehensive analysis and visualization of screenplay metrics. It calculates character dialogue statistics, scene durations, location breakdowns, and length measurements, then presents them in an interactive webview panel with D3.js charts and data tables. The system synchronizes with the editor, allowing users to navigate between statistics and source code.

For detailed information about the chart implementation, see [Chart System](#6.3). For the statistics calculation algorithms, see [Statistics Calculation](#6.1). For the webview UI and interactions, see [Statistics Webview](#6.2).

## Architecture Overview

The Statistics System consists of three major components: a calculation engine ([src/statistics.ts]()), a webview frontend ([webviews/src/stats.js]()), and a chart rendering library ([webviews/src/charts/line.js]()). The extension core triggers statistics calculation when documents change, generates PDF for page mapping, and sends the results to the webview panel where they are displayed through interactive charts and tables.

### System Components

```mermaid
graph TB
    subgraph "Extension Host"
        ExtCore["extension.ts<br/>Command Handler"]
        StatCalc["statistics.ts<br/>retrieveScreenPlayStatistics()"]
        PDFGen["pdf/pdfmaker.ts<br/>GeneratePdf()"]
        Parser["afterwriting-parser.ts<br/>parseoutput"]
    end
    
    subgraph "Webview Panel"
        StatsJS["stats.js<br/>State & Message Handler"]
        StatsHTML["stats.html<br/>UI Template"]
        LineChart["charts/line.js<br/>D3.js Renderer"]
        TableChart["charts/table.js<br/>DataTables Wrapper"]
    end
    
    subgraph "Data Types"
        ScreenPlayStats["screenPlayStatistics<br/>characterStats<br/>locationStats<br/>sceneStats<br/>lengthStats<br/>durationStats<br/>pdfmap"]
    end
    
    ExtCore -->|"command: statistics"| StatCalc
    Parser -->|"parseoutput"| StatCalc
    StatCalc -->|"$STATS$"| PDFGen
    PDFGen -->|"pdfstats.linemap"| StatCalc
    StatCalc -->|"returns"| ScreenPlayStats
    
    ExtCore -->|"postMessage(updateStats)"| StatsJS
    ScreenPlayStats -.->|"serialized"| StatsJS
    
    StatsJS -->|"renders"| StatsHTML
    StatsJS -->|"render()"| LineChart
    StatsJS -->|"render()"| TableChart
    
    StatsJS -->|"postMessage(revealLine)"| ExtCore
    StatsJS -->|"postMessage(refresh)"| ExtCore
    
    style StatCalc fill:#e1f5ff
    style StatsJS fill:#fff4e1
    style LineChart fill:#f0e1ff
```

**Diagram: Statistics System Architecture**

The extension host calculates statistics through `retrieveScreenPlayStatistics()`, which processes the parsed document and generates a PDF to obtain page mapping data. The results are serialized and sent to the webview via `postMessage`. The webview manages state, renders the UI, and creates interactive charts using D3.js. Bidirectional communication allows the webview to trigger document navigation and refresh operations.

Sources: [src/statistics.ts:438-455](), [webviews/src/stats.js:105-141](), [extension.ts]()

### Statistics Data Types

The system calculates five categories of statistics, each with a specific TypeScript interface:

| Category | Type | Key Properties | Purpose |
|----------|------|----------------|---------|
| **Character** | `characterStatistics` | `characters[]`, `complexity`, `characterCount`, `monologues` | Dialogue analysis per character |
| **Location** | `locationStatistics` | `locations[]`, `locationsCount` | Scene location tracking |
| **Scene** | `sceneStatistics` | `scenes[]` | Scene metadata |
| **Length** | `lengthStatistics` | `words`, `characters`, `lines`, `pages`, `pagesreal`, `scenes` | Document metrics |
| **Duration** | `durationStatistics` | `dialogue`, `action`, `total`, `lengthchart_*`, `characters[][]`, `scenes[]` | Time-based analysis |

Sources: [src/statistics.ts:95-114]()

### Calculation Pipeline

```mermaid
graph LR
    Input["Fountain Document<br/>(string)"]
    Parsed["parseoutput<br/>tokens[]<br/>properties"]
    
    Input --> Parsed
    
    Parsed --> CharCalc["createCharacterStatistics()<br/>lines 124-221"]
    Parsed --> LocCalc["createLocationStatistics()<br/>lines 223-249"]
    Parsed --> SceneCalc["createSceneStatistics()<br/>lines 251-264"]
    Parsed --> DurCalc["createDurationStatistics()<br/>lines 422-436"]
    
    CharCalc --> CharStats["characterStatistics<br/>dialoguePieces analysis<br/>readability scoring"]
    LocCalc --> LocStats["locationStatistics<br/>scene mapping<br/>time/location grouping"]
    SceneCalc --> SceneStats["sceneStatistics<br/>scene titles"]
    DurCalc --> DurStats["durationStatistics<br/>lengthchart data<br/>scene breakdown"]
    
    Parsed --> PDFGen["GeneratePdf('$STATS$')<br/>lines 447"]
    PDFGen --> PDFStats["pdfstats<br/>linemap<br/>pagecountReal"]
    
    Input --> LengthCalc["createLengthStatistics()<br/>lines 409-420"]
    PDFStats --> LengthCalc
    Parsed --> LengthCalc
    LengthCalc --> LengthStats["lengthStatistics<br/>word/char counts"]
    
    CharStats --> Output
    LocStats --> Output
    SceneStats --> Output
    DurStats --> Output
    LengthStats --> Output
    PDFStats --> Output
    
    Output["screenPlayStatistics<br/>JSON serialized<br/>sent to webview"]
    
    style CharCalc fill:#e1f5ff
    style LocCalc fill:#e1f5ff
    style SceneCalc fill:#e1f5ff
    style DurCalc fill:#e1f5ff
    style LengthCalc fill:#e1f5ff
```

**Diagram: Statistics Calculation Data Flow**

The `retrieveScreenPlayStatistics()` function orchestrates five specialized calculation functions that process the parsed document. Each function produces a specific statistics type. A PDF is generated with the special identifier `"$STATS$"` solely to obtain page mapping data (`pdfstats.linemap`), which maps line numbers to page numbers and cumulative duration. The results are combined into a `screenPlayStatistics` object and serialized for transmission to the webview.

Sources: [src/statistics.ts:438-455]()

## Message Protocol

The Statistics System uses VS Code's webview message passing API for bidirectional communication between the extension host and the webview panel.

### Extension to Webview Messages

```mermaid
graph LR
    subgraph "Extension Commands"
        UpdateStats["updateStats<br/>{content: stats, version}"]
        UpdateVersion["updateversion<br/>{version, loading}"]
        SetState["setstate<br/>{uri}"]
        UpdateCaret["updatecaret<br/>{content: line}"]
        UpdateSelection["updateselection<br/>{start, end}"]
        UpdateUIPersist["updateUiPersistence<br/>{key, value}"]
    end
    
    subgraph "Webview Handlers"
        HandleStats["Update state.stats<br/>Call updateStats()<br/>lines 113-119"]
        HandleVersion["Update state.latestversion<br/>Call versionIndicator()<br/>lines 107-111"]
        HandleState["Update state.docuri<br/>line 122"]
        HandleCaret["charts[i].updatecaret()<br/>lines 126-129"]
        HandleSelection["charts[i].updateselection()<br/>lines 131-134"]
        HandleUIPersist["Update state.uipersistence<br/>lines 136-137"]
    end
    
    UpdateStats --> HandleStats
    UpdateVersion --> HandleVersion
    SetState --> HandleState
    UpdateCaret --> HandleCaret
    UpdateSelection --> HandleSelection
    UpdateUIPersist --> HandleUIPersist
```

**Diagram: Extension-to-Webview Message Flow**

The extension sends six message types to the webview. The `updateStats` message delivers calculated statistics and triggers a full UI refresh. The `updatecaret` and `updateselection` messages synchronize the editor's cursor and selection with visual indicators in the charts. The `updateversion` message manages the loading state and staleness indicator.

Sources: [webviews/src/stats.js:105-141]()

### Webview to Extension Messages

| Message Command | Content | Purpose | Handler Location |
|----------------|---------|---------|------------------|
| `refresh` | `{uri}` | Request statistics recalculation | Extension core |
| `revealLine` | `{content: line, uri}` | Jump to line in editor | `editor.revealRange()` |
| `selectLines` | `{content: {start, end}, uri}` | Select line range in editor | `editor.selection` |
| `saveUiPersistence` | `{key, value, uri}` | Persist UI setting | `context.globalState.update()` |

Sources: [webviews/src/stats.js:177-224]()

## State Management

The webview maintains application state using VS Code's `getState()` and `setState()` APIs, enabling state persistence across panel reloads.

### State Structure

```typescript
// webviews/src/stats.js:77-90
state = {
    stats: {},                    // screenPlayStatistics object
    uipersistence: {
        chartFreeSelection: false,
        chartSnapToSection1: true,
        chartSnapToSection2: true,
        chartSnapToSection3: true,
        chartSnapToScene: true
    },
    latestversion: undefined,     // Latest document version
    activeversion: undefined,     // Version of displayed stats
    docuri: "",                   // Document URI
    selectedCategory: "overview"  // Active tab (overview/characters/scenes)
}
```

The `stats` property contains the full `screenPlayStatistics` object received from the extension. The `uipersistence` object tracks chart snapping preferences, which determine whether the chart selection brush snaps to structural boundaries (sections/scenes) or allows free-form selection.

The `latestversion` and `activeversion` fields implement a version tracking system. When the document changes, `latestversion` increments. If `latestversion !== activeversion`, the UI displays a "stale" indicator prompting the user to refresh.

Sources: [webviews/src/stats.js:77-98](), [webviews/src/stats.js:156-176]()

## Display Categories

The statistics panel organizes information into three categories, each with its own tab in the sidebar:

### Overview Category

Displays length and duration metrics with an interactive timeline chart showing cumulative action and dialogue duration.

```mermaid
graph TB
    Overview["Overview Tab"]
    
    Overview --> LengthSection["Length Section"]
    Overview --> DurationSection["Duration Section"]
    
    LengthSection --> Pages["Pages<br/>pages + pagesFractional<br/>pagesReal"]
    LengthSection --> Scenes["Scenes Count"]
    LengthSection --> Words["Word Count"]
    LengthSection --> Chars["Character Count<br/>with/without spaces"]
    LengthSection --> Lines["Line Count<br/>with/without spaces"]
    
    DurationSection --> TotalDur["Total Duration<br/>action + dialogue"]
    DurationSection --> ActionDur["Action Duration"]
    DurationSection --> DialogueDur["Dialogue Duration"]
    DurationSection --> Summary["Natural Language Summary<br/>action/dialogue balance<br/>film length category"]
    DurationSection --> Chart["Line Chart<br/>lengthchart_action<br/>lengthchart_dialogue<br/>structure overlay"]
    
    style Chart fill:#f0e1ff
```

**Diagram: Overview Category Structure**

The length section displays basic document metrics calculated by `createLengthStatistics()`. The duration section shows time-based analysis with a D3.js line chart that visualizes cumulative duration over the screenplay's progression. The chart overlays structural markers (sections and scenes) and supports brushing for range selection.

Sources: [webviews/src/stats.html:465-512](), [webviews/src/stats.js:229-453]()

### Characters Category

Displays character dialogue analysis with a multi-line chart showing speaking time per character and a sortable data table.

**Key Metrics per Character:**
- **Duration**: Total seconds of dialogue (`secondsSpoken`)
- **Lines**: Number of speaking parts (`speakingParts`)
- **Words**: Total words spoken (`wordsSpoken`)
- **Complexity**: Readability score using 6 readability algorithms (`averageComplexity`)
- **Monologues**: Count of speeches longer than 30 seconds

The character table synchronizes with the chart: hovering over a table row highlights the corresponding line in the chart. The table supports filtering, which also hides non-matching chart lines.

Sources: [webviews/src/stats.html:513-532](), [webviews/src/stats.js:350-385](), [webviews/src/stats.js:425-477]()

### Scenes Category

Displays scene and location analysis with a barcode chart visualizing scene types (INT/EXT) and times of day.

**Scene Metrics:**
- Scene count and location count
- Duration by scene type (interior, exterior, mixed)
- Duration by time of day (dawn, morning, day, dusk, evening, night)
- Natural language summary describing scene distribution

The barcode chart displays two horizontal bands: the top band shows scene type (interior/exterior), the bottom band shows time of day. Each scene is represented as a colored rectangle spanning its line range.

Sources: [webviews/src/stats.html:534-588](), [webviews/src/stats.js:481-622]()

## Chart Features

The D3.js charts provide rich interaction capabilities implemented in [webviews/src/charts/line.js]().

### Brushing and Selection

Users can click and drag to select a range in any chart. The selection behavior depends on the snapping settings:

```mermaid
graph TD
    BrushStart["User initiates brush<br/>mousedown"]
    
    BrushStart --> CheckFree{"chartFreeSelection?"}
    
    CheckFree -->|"true"| FreeBrush["Free-form selection<br/>exact pixel positions<br/>lines 376-383"]
    CheckFree -->|"false"| SnapBrush["Snap to structure<br/>lines 376-383"]
    
    SnapBrush --> CalcSnap["Calculate snap positions<br/>structurePositions array<br/>d3.bisectLeft()"]
    
    CalcSnap --> SnapCheck1{"chartSnapToSection1?"}
    CalcSnap --> SnapCheck2{"chartSnapToSection2?"}
    CalcSnap --> SnapCheck3{"chartSnapToSection3?"}
    CalcSnap --> SnapCheckScene{"chartSnapToScene?"}
    
    SnapCheck1 -->|"true"| AddSection1["Add # section positions"]
    SnapCheck2 -->|"true"| AddSection2["Add ## section positions"]
    SnapCheck3 -->|"true"| AddSection3["Add ### section positions"]
    SnapCheckScene -->|"true"| AddScenes["Add scene positions"]
    
    FreeBrush --> DisplayFooter
    AddSection1 --> DisplayFooter
    AddSection2 --> DisplayFooter
    AddSection3 --> DisplayFooter
    AddScenes --> DisplayFooter
    
    DisplayFooter["Display selection footer<br/>page range, duration range<br/>select and zoom buttons<br/>lines 388-452"]
```

**Diagram: Chart Selection and Snapping Logic**

When brushing is enabled (default), the selection snaps to structural boundaries unless free selection mode is active. The `structurePositions` array contains x-coordinates of all structural markers (sections and scenes) based on which snap settings are enabled. The `d3.bisectLeft()` function finds the nearest snap position to the mouse coordinates.

Sources: [webviews/src/charts/line.js:369-483]()

### Zoom Functionality

After selecting a range, users can click the zoom button to focus on that portion of the screenplay:

1. Extract x-domain (line range) from brush selection
2. Calculate new y-domain by finding min/max values within selected range
3. Transition chart scales to new domains over 500ms using `d3.easeCubic`
4. Update line paths and barcode rectangles with new positions
5. Reposition structure markers, caret line, and selection box
6. Show "unzoom" button to restore full view

Sources: [webviews/src/charts/line.js:627-663]()

### Editor Synchronization

The charts maintain visual synchronization with the editor through two mechanisms:

**Caret Line Indicator:**
- Extension sends `updatecaret` message when cursor moves
- Each chart updates its vertical caret line to show current editing position
- Implemented by `updatecaret()` function on each chart instance

**Selection Box:**
- Extension sends `updateselection` message when text is selected
- Charts display a colored box spanning the selected line range
- Allows users to see which screenplay section corresponds to their editor selection

Sources: [webviews/src/stats.js:125-134](), [webviews/src/charts/line.js:697-707]()

## Readability Complexity

Character dialogue complexity is calculated using six readability formulas from the `readability-scores` library:

```mermaid
graph TB
    DialoguePieces["Character dialogue pieces<br/>extracted from tokens"]
    
    DialoguePieces --> CombineSentences["Combine sentences<br/>per character<br/>lines 174-180"]
    
    CombineSentences --> ReadabilityLib["readability-scores library<br/>line 182"]
    
    ReadabilityLib --> DaleChall["Dale-Chall Formula<br/>gradeToAge()"]
    ReadabilityLib --> ARI["Automated Readability Index<br/>gradeToAge()"]
    ReadabilityLib --> Coleman["Coleman-Liau Index<br/>gradeToAge()"]
    ReadabilityLib --> FleschKincaid["Flesch-Kincaid<br/>gradeToAge()"]
    ReadabilityLib --> SMOG["SMOG Formula<br/>gradeToAge()"]
    ReadabilityLib --> GunningFog["Gunning Fog Index<br/>gradeToAge()"]
    
    DaleChall --> Average["Average of 6 scores<br/>lines 184-190"]
    ARI --> Average
    Coleman --> Average
    FleschKincaid --> Average
    SMOG --> Average
    GunningFog --> Average
    
    Average --> AgeScore["Age score<br/>capped at 22<br/>lines 116-122"]
    
    AgeScore --> CharacterComplexity["Per-character complexity<br/>averageComplexity"]
    
    CharacterComplexity --> MedianCalc["Median of all characters<br/>line 217"]
    
    MedianCalc --> OverallComplexity["Overall complexity score"]
```

**Diagram: Dialogue Complexity Calculation**

Each readability formula outputs a grade level, which is converted to an age using `gradeToAge()` (grade + 5, capped at 22). The six age scores are averaged to produce each character's `averageComplexity`. The overall screenplay complexity is the median of all character complexities.

Sources: [src/statistics.ts:116-221]()

## Duration Calculation

Duration statistics track action and dialogue time throughout the screenplay, producing data for timeline visualizations.

### Length Chart Generation

The `getLengthChart()` function processes tokens to build cumulative duration arrays:

```mermaid
graph TD
    TokenStream["Token stream iteration<br/>lines 317-361"]
    
    TokenStream --> CheckType{"Token type?"}
    
    CheckType -->|"action"| ActionToken["Action token<br/>element.time property"]
    CheckType -->|"dialogue"| DialogueToken["Dialogue token<br/>element.time property<br/>element.character"]
    CheckType -->|"other"| Skip["Skip token"]
    
    ActionToken --> UpdateAction["Accumulate to<br/>previousLengthAction<br/>Push to action array<br/>lines 322-330"]
    
    DialogueToken --> UpdateDialogue["Accumulate to<br/>previousLengthDialogue<br/>Push to dialogue array<br/>lines 324-333"]
    
    DialogueToken --> CharacterTrack["Track per character<br/>characters Map<br/>lengthTimeGlobal<br/>lengthWordsGlobal<br/>lines 334-360"]
    
    DialogueToken --> MonologueCheck{"time > 30 seconds?"}
    MonologueCheck -->|"yes"| IncrementMonologues["monologue = true<br/>monologues++<br/>lines 347-349"]
    
    UpdateAction --> ActionArray["action: lengthchartitem[]<br/>{line, length, scene}"]
    UpdateDialogue --> DialogueArray["dialogue: lengthchartitem[]<br/>{line, length, scene}"]
    CharacterTrack --> CharArrays["characters: dialoguechartitem[][]"]
    
    ActionArray --> Output
    DialogueArray --> Output
    CharArrays --> Output
    IncrementMonologues --> Output
    
    Output["Return data for charts<br/>lines 390"]
```

**Diagram: Duration Data Structure Generation**

The function iterates through all tokens, accumulating duration (`element.time` property) into running totals. For action tokens, the cumulative sum is pushed to the `action` array. For dialogue tokens, both the global dialogue array and per-character arrays are updated. Dialogues exceeding 30 seconds are flagged as monologues. Each array entry includes the line number, enabling synchronization with the editor.

Sources: [src/statistics.ts:307-391]()

### Scene Duration Breakdown

Scene properties are analyzed to compute duration by type and time:

```typescript
// Lines 363-382
parsed.properties.scenes.forEach(scene => {
    var deconstructedSlug = regex.scene_heading.exec(scene.text);
    const sceneType = locationtype(deconstructedSlug?.[1]);  // int/ext/mixed/other
    const sceneTime = locationtime(afterdash(deconstructedSlug?.[2]));  // dawn/day/night/etc
    
    // Accumulate duration by scene type
    let currentLength = scenepropDurations.get('type_'+sceneType) || 0;
    scenepropDurations.set('type_'+sceneType, 
        currentLength + scene.actionLength + scene.dialogueLength);
    
    // Accumulate duration by time of day
    currentLength = scenepropDurations.get('time_'+sceneTime) || 0;
    scenepropDurations.set('time_'+sceneTime, 
        currentLength + scene.actionLength + scene.dialogueLength);
});
```

The `locationtype()` helper parses the INT/EXT prefix using regex. The `locationtime()` helper extracts and normalizes the time of day from after the dash in the scene heading. Durations are accumulated in the `scenepropDurations` Map with keys like `"type_int"` and `"time_night"`.

Sources: [src/statistics.ts:363-382](), [src/statistics.ts:266-305]()

## Location Statistics

Location tracking analyzes where scenes take place and what times of day are used.

### Location Extraction

Locations are extracted from `parsed.properties.locations`, which is a Map of location slugs to reference arrays:

```mermaid
graph LR
    LocationMap["parsed.properties.locations<br/>Map<slug, reference[]>"]
    
    LocationMap --> Iterate["Iterate location slugs<br/>lines 224-248"]
    
    Iterate --> ExtractRefs["Get references array<br/>each reference has:<br/>- name<br/>- scene_number<br/>- line<br/>- time_of_day<br/>- interior/exterior"]
    
    ExtractRefs --> ProcessTimes["Extract unique times<br/>locationtime() normalization<br/>lines 229-231"]
    
    ExtractRefs --> ProcessType["Determine INT/EXT<br/>if both: 'mixed'<br/>if interior: 'int'<br/>if exterior: 'ext'<br/>else: 'other'<br/>lines 232-237"]
    
    ProcessTimes --> LocationObj["locationStatisticPerLocation<br/>{name, scene_numbers,<br/>times_of_day, color}"]
    ProcessType --> LocationObj
    
    LocationObj --> ColorAssign["Assign color<br/>wordToColor(location_slug)<br/>rgbToHex()<br/>line 239"]
    
    ColorAssign --> Output["locations array<br/>locationsCount<br/>lines 225-248"]
```

**Diagram: Location Statistics Generation**

The parser maintains a locations Map where each key is a normalized location slug and each value is an array of references (one per scene using that location). The statistics calculator processes this Map to extract unique times of day, determine if locations are interior/exterior/mixed, and assign colors for visualization. The `wordToColor()` utility generates deterministic colors based on the location name.

Sources: [src/statistics.ts:223-249](), [src/utils.ts]()

### Location Table Display

The locations table in the webview is implemented with DataTables and includes custom rendering:

```javascript
// webviews/src/stats.js:388-408
let locationsTable = TableChart.render("#locationStats-table", {
    data: state.stats.locationStats.locations,
    unit: "locations",
    columns: [
        { data:'name', name:"name", title:"Name" },
        { data:'number_of_scenes', name:"number_of_scenes", title:"Number of Scenes", render: renderInteger},
        { data:'times_of_day', name:"times_of_day", title:"Time", render: renderTimesOfDay, className: 'location-time'},
        { data:'interior_exterior', name:"interior_exterior", title:"INT./EXT.", render: renderIntExt, className: 'location-type'},
    ],
    createdRow: function(row, data, dataIndex) {
        // Color the first column with location color
        $(row).find("td").first().css("color", data.color);
        
        // Color each time of day tag
        $(row).find("td.location-time").html(data.times_of_day.map((it, index) => {
            return $(`<span>${it.toUpperCase()}</span>`).css('color', `var(--scenecolor-${it})`);
        }));
        
        // Color INT/EXT indicator
        $(row).find("td.location-type").first().css("color", `var(--scenecolor-${data.interior_exterior})`);
    }
});
```

The table supports sorting and filtering. When hovering over a table row, the corresponding scene rectangles in the barcode chart are highlighted.

Sources: [webviews/src/stats.js:388-421]()

## PDF Page Mapping

To display page numbers in charts and enable page-based navigation, the system generates a PDF and extracts line-to-page mappings.

### PDF Generation for Mapping

```mermaid
graph LR
    CalcStats["retrieveScreenPlayStatistics()"]
    
    CalcStats --> GenPDF["GeneratePdf()<br/>identifier: '$STATS$'<br/>line 447"]
    
    GenPDF --> PDFMaker["pdfmaker.ts<br/>builds PDF document"]
    
    PDFMaker --> ProcessLines["Process each line<br/>track page numbers<br/>track cumulative duration"]
    
    ProcessLines --> LineMap["pdfstats.linemap<br/>Map<lineNumber, info>"]
    
    LineMap --> Info["Per-line info:<br/>- page: number<br/>- cumulativeDuration: seconds<br/>- scene: string<br/>- sections: string[]"]
    
    Info --> Serialize["mapToObject(linemap)<br/>Convert Map to Object<br/>JSON.stringify()<br/>lines 448-453"]
    
    Serialize --> SendWebview["Include in<br/>screenPlayStatistics.pdfmap<br/>sent to webview"]
```

**Diagram: PDF Page Mapping Pipeline**

The special identifier `"$STATS$"` signals the PDF generator to build the line map without creating an actual output file. The `pdfstats.linemap` structure maps each line number to metadata including page number, cumulative duration, current scene, and section breadcrumbs. This data enables the charts to display contextual information when hovering or selecting.

Sources: [src/statistics.ts:447-453](), [src/pdf/pdfmaker.ts]()

### Chart Integration

The webview deserializes the PDF map and passes it to each chart:

```javascript
// webviews/src/stats.js:230
let pdfmap = objectToMap(JSON.parse(state.stats.pdfmap));

// webviews/src/stats.js:433
map: pdfmap  // passed to LineChart.render()
```

The chart's hover function queries the map to display page and time information:

```javascript
// webviews/src/charts/line.js:538-547
if (config.map) {
    let lineNb = Math.floor(xval).toString();
    if (config.map.has(lineNb)) {
        let lineinfo = config.map.get(lineNb);
        mouseG.select(".pageNumber").text("p." + lineinfo.page);
        mouseG.select(".currentTime").text(secondsToString(lineinfo.cumulativeDuration));
        mouseG.select(".scene").text(lineinfo.scene);
        mouseG.select(".breadcrumbs").html(lineinfo.sections.join("<tspan>...</tspan>"));
    }
}
```

Sources: [webviews/src/stats.js:230](), [webviews/src/charts/line.js:538-547]()

## Refresh and Versioning

The system tracks document versions to indicate when statistics are stale and need refreshing.

### Version Tracking

```mermaid
stateDiagram-v2
    [*] --> Loading: Panel opens
    Loading --> UpToDate: Stats received
    UpToDate --> Stale: Document edited
    Stale --> Loading: User clicks refresh
    Loading --> UpToDate: Stats received
    
    note right of Loading
        state.latestversion = N
        state.activeversion = undefined
        loading = true
        Display: "Loading..."
    end note
    
    note right of UpToDate
        state.latestversion = N
        state.activeversion = N
        loading = false
        Display: "Up to date"
    end note
    
    note right of Stale
        state.latestversion = N+1
        state.activeversion = N
        loading = false
        Display: "Refresh / The screenplay has been edited"
    end note
```

**Diagram: Statistics Version State Machine**

The extension increments a version counter each time the document changes. It sends `updateversion` messages to notify the webview of the latest version. When statistics are calculated, they're tagged with the version. If `state.latestversion !== state.activeversion`, the status bar shows a "stale" indicator prompting refresh.

Sources: [webviews/src/stats.js:156-176]()

### Refresh Operation

When the user clicks the refresh button:

1. Set `loading = true` and update version indicator
2. Send `postMessage({command: 'refresh', uri: state.docuri})`
3. Extension receives message and triggers statistics recalculation
4. Extension sends `updateStats` message with new statistics
5. Webview updates state and re-renders all charts and tables

Sources: [webviews/src/stats.js:177-181]()

## Summary Display

The system generates natural language summaries describing the screenplay's characteristics.

### Duration Summary

The overview tab displays a human-readable summary based on runtime and action/dialogue balance:

```javascript
// webviews/src/stats.js:267-299
let runtime = state.stats.durationStats.total / 60;
let summary = "The screenplay is ";

// Length classification
if(runtime > 260) summary += "the length of an extraordinarily long feature film. ";
else if(runtime > 240) summary += "the length of an extremely long feature film. ";
else if(runtime > 180) summary += "the length of a very long feature film. ";
else if(runtime > 140) summary += "the length of a long feature film. ";
else if(runtime > 85) summary += "the length of a feature film. ";
// ... more classifications

// Action/dialogue balance
const actionPercent = Math.round((100 * durationStats.action) / durationStats.total);
if(actionPercent > 90) summary += "It is extremely action-heavy (" + actionPercent + "% of the runtime).";
else if(actionPercent > 75) summary += "It is very action-heavy (" + actionPercent + "% of the runtime).";
// ... more balance descriptions
```

The summary classifies films into 9 length categories (from "very short film" to "extraordinarily long feature film") and 9 balance categories (from "extremely action-heavy" to "extremely dialogue-heavy").

Sources: [webviews/src/stats.js:267-299]()

### Scene Summary

The scenes tab generates a summary describing interior/exterior distribution:

```javascript
// webviews/src/stats.js:558-622
let arrayLocations = [];
for(var prop of Object.keys(durationStats.durationBySceneProp)) {
    if(prop.startsWith('type_')) {
        arrayLocations.push({
            type: prop, 
            length: val, 
            percent: Math.round((val * 100) / durationStats.total)
        });
    }
}

arrayLocations.sort((a, b) => b.length - a.length);

if(arrayLocations.length == 1) {
    sceneSummary = `The entire screenplay takes place ${humanizeSceneType(arrayLocations[0].type)}.`;
}
else if(arrayLocations.length >= 2) {
    let firstTwoDiff = arrayLocations[0].percent - arrayLocations[1].percent;
    if(firstTwoDiff > 50) {
        sceneSummary = `The vast majority of the screenplay takes place ${humanizeSceneType(arrayLocations[0].type)}...`;
    }
    // ... more summary variations
}
```

The summary analyzes the distribution of interior/exterior/mixed scenes and generates descriptions like "The majority of the screenplay takes place outside (65% of the runtime)."

Sources: [webviews/src/stats.js:558-622]()

---

**Key Files:**
- [src/statistics.ts]() - Core calculation engine
- [webviews/src/stats.js]() - Webview state and message handling
- [webviews/src/stats.html]() - UI template
- [webviews/src/charts/line.js]() - D3.js chart implementation
- [webviews/src/charts/table.js]() - DataTables wrapper
- [src/utils.ts]() - Helper functions (wordToColor, calculateDialogueDuration, etc.)

---

