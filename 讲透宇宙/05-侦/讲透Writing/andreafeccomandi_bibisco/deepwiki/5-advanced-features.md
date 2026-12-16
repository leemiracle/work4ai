<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 5 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/assets/icons/mac/icon.icns
- bibisco/app/assets/icons/mac/icon.square.icns
- bibisco/app/components/analysis/analysis-chapter-length.html
- bibisco/app/components/analysis/analysis-chapter-length.js
- bibisco/app/components/analysis/analysis.html
- bibisco/app/components/common/uielements/words-characters-counter/words-characters-counter.html
- bibisco/app/components/search/search.html
- bibisco/app/components/search/search.js
- bibisco/app/custom_node_modules/findAndReplaceDOMText.js
- bibisco/app/package-lock.json
- bibisco/app/package.json
- bibisco/app/services/AnalysisService.js
- bibisco/app/services/BibiscoPropertiesService.js
- bibisco/app/services/SearchService.js
- bibisco/app/services/StrandService.js
- bibisco/app/services/TimelineService.js

</details>



This document provides a technical overview of bibisco's advanced writing tools that extend beyond the basic editing capabilities. It covers the global search and replace functionality, timeline view, analysis tools, and export features that help writers gain insights into their work and optimize their writing process.

For information on core novel management and writing features, see [Novel Management Features](#4).

## Search and Replace Functionality

The global search and replace system allows users to find content across the entire project and optionally replace it, with comprehensive options for controlling the search behavior.

### Search Architecture

The search functionality is implemented through the `SearchService`, which recursively examines all text content in the project, including chapters, scenes, characters, locations, notes, and other elements.

```mermaid
flowchart TD
    A["SearchService.search()"] --> B["Text Search Input"]
    B -->|"Case Sensitive"| C["Search Options"]
    B -->|"Whole Word"| C
    B -->|"Only Scenes"| C
    C --> D["Content Processing"]
    D --> E["Chapters/Scenes"]
    D --> F["Architecture Items"]
    D --> G["Characters"]
    D --> H["Locations"]
    D --> I["Objects"]
    D --> J["Groups"]
    D --> K["Notes"]
    E --> L["Search Results"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [bibisco/app/services/SearchService.js:37-55](), [bibisco/app/components/search/search.js:76-86]()

The search process:
1. Accepts a search string and options (case sensitivity, whole word, search only scenes)
2. Searches through all project content categories (configurable)
3. Produces a structured result object with occurrences and locations
4. Enables navigation to any location where matches are found

### Global Replace

The global replace functionality extends the search to replace text throughout the project, with safeguards to prevent unintended changes.

```mermaid
flowchart TD
    A["User Input"] --> B["Search Text"]
    A --> C["Replace Text"]
    A --> D["Search Options"]
    B --> E["SearchService.globalReplace()"]
    C --> E
    D --> E
    E --> F["Backup Confirmation"]
    F -->|"Yes"| G["Create Project Backup"]
    F -->|"No"| H["Skip Backup"]
    G --> I["Execute Replace"]
    H --> I
    I --> J["Replace in Chapters"]
    I --> K["Replace in Architecture"]
    I --> L["Replace in Characters"]
    I --> M["Replace in Other Elements"]
    J --> N["Update Database"]
    K --> N
    L --> N
    M --> N
```

Sources: [bibisco/app/services/SearchService.js:401-457](), [bibisco/app/components/search/search.js:88-96]()

Key implementation details:
- Uses a DOM-based search and replace library (`findAndReplaceDOMText`) to handle HTML content
- Creates project backups before global replacements (optional but recommended)
- Updates word and character counts after replacements
- Ensures proper handling of rich text formatting during replacement

## Timeline View

The timeline feature provides a chronological view of events in the story, including scenes and character events, helping writers visualize and maintain the novel's chronology.

### Timeline Architecture

The timeline system coordinates data from multiple entity types to create a unified chronological view.

```mermaid
flowchart TD
    A["TimelineService.getTimeline()"] --> B["Filter Options"]
    A --> C["Data Collection"]
    C --> D["Scene Events"]
    C --> E["Character Events"]
    C --> F["Location Events"]
    C --> G["Object Events"]
    C --> H["Group Events"]
    D --> I["Time Calculation"]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["Sort Timeline"]
    J --> K["Formatted Timeline Data"]
```

Sources: [bibisco/app/services/TimelineService.js:23-53](), [bibisco/app/services/TimelineService.js:219-298]()

The timeline implementation:
- Collects timeline data from various entity types (scenes, characters, locations, objects, groups)
- Calculates and normalizes time information from different sources
- Sorts events chronologically, handling both Gregorian dates and custom time formats
- Provides filtering options to focus on specific entity types

### Timeline Event Management

```mermaid
flowchart TD
    A["Event Management"] --> B["Add Event"]
    A --> C["Edit Event"]
    A --> D["Delete Event"]
    B --> E["TimelineService.addEvent()"]
    C --> F["TimelineService.editEvent()"]
    D --> G["TimelineService.deleteEvent()"]
    E --> H["Update Entity Data"]
    F --> H
    G --> H
    H --> I["Persist to Database"]
```

Sources: [bibisco/app/services/TimelineService.js:301-354]()

Timeline events can be:
- Added to any supported entity (characters, locations, objects, settings, groups)
- Edited to change time, description, or other attributes
- Deleted when no longer needed
- Filtered in the timeline view to focus on specific entity types

## Analysis Tools

The analysis tools provide writers with insights into their work by visualizing various aspects of the novel's structure and content.

### Analysis Data Flow

```mermaid
flowchart TD
    A["AnalysisService"] --> B["Data Collection"]
    B --> C["Chapter Data"]
    B --> D["Character Data"]
    B --> E["Location Data"]
    B --> F["Strand Data"]
    B --> G["Point of View Data"]
    B --> H["Object Data (Supporter Edition)"]
    C --> I["Chapter Length Analysis"]
    D --> J["Character Distribution Analysis"]
    E --> K["Location Distribution Analysis"]
    F --> L["Strand Distribution Analysis"]
    G --> M["Point of View Analysis"]
    H --> N["Object Distribution Analysis"]
    I --> O["Analysis Visualizations"]
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
```

Sources: [bibisco/app/services/AnalysisService.js:33-81](), [bibisco/app/components/analysis/analysis.html:1-36]()

The analysis system provides several types of visualizations:

| Analysis Type | Description | Data Source |
|---------------|-------------|-------------|
| Chapter Length | Visualizes word count per chapter and parts | `getChaptersLength()` |
| Character Distribution | Shows character appearances across chapters | `getCharacterChapterDistribution()` |
| Character Appearances | Lists chronological appearances of each character | `getCharactersListOfAppearance()` |
| Location Distribution | Shows location usage across chapters | `getLocationChapterDistribution()` |
| Strand Distribution | Shows narrative strand distribution | `getStrandChapterDistribution()` |
| Point of View Distribution | Analyzes narration perspective usage | `getPointOfViewChapterDistribution()` |
| Object Distribution* | Shows object appearances in chapters | `getObjectChapterDistribution()` |
| Object Appearances* | Lists chronological appearances of objects | `getObjectsListOfAppearance()` |

*Available only in Supporter Edition

Sources: [bibisco/app/services/AnalysisService.js:82-619](), [bibisco/app/components/analysis/analysis-chapter-length.js:25-177]()

### Key Analysis Implementation Details

1. **Chapter Length Analysis**:
   - Calculates total word and character counts
   - Shows distribution across chapters and parts
   - Visualizes using chart.js bar charts

2. **Character Distribution**:
   - Tracks character appearances across chapters
   - Calculates percentage of chapters where each character appears
   - Provides both visual and tabular representations

3. **Point of View Analysis**:
   - Identifies all point of view types used (1st person, 3rd limited, etc.)
   - Shows distribution across chapters
   - Helps identify inconsistencies in narrative perspective

Sources: [bibisco/app/components/analysis/analysis-chapter-length.html:1-35]()

## Export Functionality

The export system allows writers to create formatted documents from their novel content in various formats including PDF, DOCX, TXT, and EPUB.

### Export Architecture

```mermaid
flowchart TD
    A["Export Process"] --> B["Content Selection"]
    A --> C["Format Selection"]
    B --> D["Chapter Selection"]
    B --> E["Content Options"]
    C --> F["Format Options"]
    D --> G["Content Collection"]
    E --> G
    F --> G
    G --> H["Format-specific Export"]
    H --> I["DOCX Export"]
    H --> J["PDF Export"]
    H --> K["TXT Export"]
    H --> L["EPUB Export"]
    I --> M["Output File"]
    J --> M
    K --> M
    L --> M
```

Sources: [bibisco/app/package.json:69-86]()

The export system provides several configuration options:

| Option Category | Available Settings |
|-----------------|-------------------|
| Content Selection | Chapters, parts, prologue/epilogue inclusion |
| Text Elements | Notes, comments, scene titles, highlighted text |
| Formatting | Line spacing, paragraph spacing, page numbering, TOC |
| Notes Handling | Footnotes, endnotes, chapter-end notes |
| Font Settings | Font size, typeface |

Sources: [bibisco/app/services/BibiscoPropertiesService.js:86-166]()

Export format-specific implementations:
- DOCX: Uses the docx library for Word document generation
- PDF: Uses pdfmake for PDF generation
- TXT: Custom plain text formatting
- EPUB: Uses epub-gen for e-book creation

### Export Configuration Management

The system stores export-related preferences in the application properties:
- Export path preferences
- Page numbering options
- Table of contents format
- Note export handling preferences
- Font and formatting settings

Sources: [bibisco/app/services/BibiscoPropertiesService.js:94-166]()

## Supporter Edition Features

Some advanced features are available only in the Supporter Edition of bibisco:

| Feature | Community Edition | Supporter Edition |
|---------|-------------------|------------------|
| Search & Replace | Yes | Yes |
| Timeline View | Yes | Yes |
| Basic Analysis | Yes | Yes |
| Object Analysis | No | Yes |
| Object Timeline | No | Yes |
| Advanced Export Options | Limited | Full |

Sources: [bibisco/app/components/analysis/analysis.html:19-24](), [bibisco/app/services/AnalysisService.js:75-79]()

## Technical Implementation

### Search and Replace

The search and replace functionality is implemented in `SearchService.js` which handles:
- DOM-based text searching across HTML content
- Regular expression handling with support for case sensitivity and whole word matching
- Transaction management for batch updates
- Backup creation before global replacements

```mermaid
flowchart TD
    A["SearchService"] --> B["search()"]
    A --> C["globalReplace()"]
    B --> D["searchInChapters()"]
    B --> E["searchInArchitecture()"]
    B --> F["searchInStrands()"]
    B --> G["searchInCharacters()"]
    B --> H["searchInLocations()"]
    B --> I["searchInObjects()"]
    B --> J["searchInGroups()"]
    B --> K["searchInNotes()"]
    C --> L["executeGlobalReplace()"]
    L --> M["replaceInChapters()"]
    L --> N["replaceInArchitecture()"]
    L --> O["replaceInStrands()"]
    L --> P["replaceInCharacters()"]
    L --> Q["replaceInLocations()"]
    L --> R["replaceInObjects()"]
    L --> S["replaceInGroups()"]
    L --> T["replaceInNotes()"]
    L --> U["saveDatabase()"]
```

Sources: [bibisco/app/services/SearchService.js:27-766](), [bibisco/app/components/search/search.html:1-285]()

### Analysis Tools

The analysis tools are implemented through:
- `AnalysisService.js`: Core data collection and calculation logic
- Chart.js: Visualization library for rendering graphs
- Angular components: UI components for displaying analysis results

Each analysis type follows a common pattern:
1. Data collection from the respective services
2. Calculation of metrics and statistics
3. Generation of chart configurations
4. Rendering through chart.js and Angular templates

Sources: [bibisco/app/services/AnalysisService.js:16-673](), [bibisco/app/components/analysis/analysis-chapter-length.js:1-178]()

---

