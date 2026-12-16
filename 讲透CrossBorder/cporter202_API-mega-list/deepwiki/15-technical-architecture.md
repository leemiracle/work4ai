<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 15 Technical Architecture · fetched 2026-11-17 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [settings/APIFY_ACTORS.md](settings/APIFY_ACTORS.md)
- [settings/fetch_apify_actors.js](settings/fetch_apify_actors.js)
- [settings/generate_readme_clean.js](settings/generate_readme_clean.js)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the API Mega List repository's architecture, including its data ingestion pipeline, documentation generation system, and artifact structure. The system is designed to automatically fetch actor data from the Apify platform API, filter and organize it by category, and generate a hierarchical markdown documentation structure consisting of a main README and 18 category-specific subdirectories.

For information about the specific data fetching process, see [Data Fetching Pipeline](#3.1). For documentation generation details, see [Documentation Generation](#3.2).

---

## System Architecture Overview

The repository implements a two-stage pipeline architecture: (1) data ingestion from the Apify Store API, and (2) markdown documentation generation with automated filtering and categorization.

```mermaid
graph TB
    subgraph "External Data Source"
        APIFY_API["Apify Store API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Data Ingestion Layer"
        FETCH_SCRIPT["fetch_apify_actors.js<br/>makeRequest()<br/>fetchAllActors()"]
        RAW_JSON["apify_actors.json<br/>10,577 actors<br/>Raw JSON storage"]
    end
    
    subgraph "Processing Layer"
        GEN_SCRIPT["generate_readme_clean.js<br/>shouldFilterActor()<br/>formatCategoryName()<br/>generateCategoryReadme()"]
        FILTER_LOGIC["Filter Logic<br/>Test actor patterns<br/>79 actors filtered"]
        CATEGORY_ORG["Category Organizer<br/>actorsByCategory map<br/>18 categories"]
    end
    
    subgraph "Output Layer"
        MAIN_README["README.md<br/>Main catalog<br/>10,498 actors"]
        CAT_FOLDERS["Category Folders<br/>{category}-apis-{count}/<br/>18 directories"]
        CAT_READMES["Category READMEs<br/>README.md per folder<br/>Filtered actor tables"]
    end
    
    APIFY_API -->|"HTTP GET<br/>pagination limit=100"| FETCH_SCRIPT
    FETCH_SCRIPT -->|"JSON.stringify()"| RAW_JSON
    RAW_JSON -->|"fs.readFileSync()"| GEN_SCRIPT
    GEN_SCRIPT --> FILTER_LOGIC
    FILTER_LOGIC --> CATEGORY_ORG
    CATEGORY_ORG --> MAIN_README
    CATEGORY_ORG --> CAT_FOLDERS
    CAT_FOLDERS --> CAT_READMES
```

**Sources:** [settings/fetch_apify_actors.js:1-277](), [settings/generate_readme_clean.js:1-399]()

---

## Data Flow Architecture

### Request-Response Cycle

The system fetches data through a paginated API interface using the native Node.js `https` module without external dependencies.

```mermaid
sequenceDiagram
    participant Script as fetch_apify_actors.js
    participant API as api.apify.com/v2/store
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant FS as File System
    
    Script->>API: makeRequest(url, "/v2/store?limit=100&offset=0")
    API-->>Script: {data: {items: [...], total: 10577}}
    
    loop Pagination (offset += 100)
        Script->>API: GET /v2/store?limit=100&offset=N
        API-->>Script: {data: {items: [...]}}
        Note over Script: Add affiliate_url<br/>Extract metadata
    end
    
    Script->>JSON: fs.writeFileSync(actors, null, 2)
    Note over JSON: 10,577 raw actors stored
    
    Gen->>JSON: fs.readFileSync(jsonPath, 'utf-8')
    JSON-->>Gen: Complete actor dataset
    
    Gen->>Gen: shouldFilterActor(actor)
    Note over Gen: Filter 79 test actors<br/>Result: 10,498 actors
    
    Gen->>Gen: Organize by categories[]
    Note over Gen: Build actorsByCategory map
    
    Gen->>FS: fs.writeFileSync(README.md)
    Gen->>FS: fs.mkdirSync(category folders)
    Gen->>FS: fs.writeFileSync(category READMEs)
```

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134](), [settings/generate_readme_clean.js:8-11](), [settings/generate_readme_clean.js:85-107]()

---

## Core Components

### Component 1: Data Fetcher (`fetch_apify_actors.js`)

The fetcher implements a resilient HTTP client with retry logic and rate limiting.

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `makeRequest(url, path)` | HTTP GET wrapper | Returns Promise, parses JSON response |
| `fetchAllActors(limit=100)` | Paginated fetcher | Loops until `offset >= totalCount`, adds 500ms delay |
| `saveToJSON(actors, filename)` | Persistence | Writes to parent directory with 2-space indent |
| `generateMarkdownList(actors, filename)` | APIFY_ACTORS.md generator | Groups by category, sorts alphabetically |
| `generateSimpleList(actors, filename)` | Flat list generator | Pipe-separated format: `title|url` |

**Actor Data Transformation:**

```mermaid
graph LR
    RAW["API Response<br/>{name, username, title,<br/>description, url, stats,<br/>categories, createdAt}"]
    
    TRANSFORM["Transform Logic<br/>lines 79-104"]
    
    ENRICHED["Enriched Actor Object<br/>{...raw fields,<br/>affiliate_url,<br/>url construction}"]
    
    RAW -->|"actor object"| TRANSFORM
    
    TRANSFORM -->|"Check url"| URL_CHECK{"url exists?"}
    URL_CHECK -->|"No"| CONSTRUCT["Construct from<br/>username + name"]
    URL_CHECK -->|"Yes"| ADD_PARAM["Add ?fpr=p2hrc6<br/>or &fpr=p2hrc6"]
    
    CONSTRUCT --> ENRICHED
    ADD_PARAM --> ENRICHED
```

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134](), [settings/fetch_apify_actors.js:79-104]()

### Component 2: Documentation Generator (`generate_readme_clean.js`)

The generator implements a multi-pass processing strategy: filter → categorize → generate artifacts.

| Function | Purpose | Returns |
|----------|---------|---------|
| `shouldFilterActor(actor)` | Test actor detection | `boolean` - true if actor should be filtered |
| `formatCategoryName(category)` | Category formatter | `{readable, anchor}` - formatted names |
| `generateCategoryReadme(categoryName, categoryActors, anchor)` | Per-category docs | Markdown string with table |

**Filtering Patterns:**

The `shouldFilterActor()` function uses regex patterns to identify placeholder actors:

```javascript
// From lines 16-49
const filterPatterns = [
    /^my actor/i,           // "My Actor", "My Actor 1", "My Actor 29"
    /^testactor/i,          // "testactor", "TestActor"
    /^test crawler/i,       // "test Crawler", "TEST CRAWLER"
    /^test actor/i,         // "Test Actor"
    /^my actorrr/i,         // "My Actorrr"
    /^my actor\s*\d+$/i,   // "My Actor 1", "My Actor 29"
    /^test\s*$/i,          // Just "test"
    /^test\s+crawler/i     // "test crawler", "TEST CRAWLER CMS"
];
```

**Sources:** [settings/generate_readme_clean.js:15-49](), [settings/generate_readme_clean.js:52-78](), [settings/generate_readme_clean.js:184-239]()

---

## Data Storage Schema

### JSON Storage Format (`apify_actors.json`)

The raw storage file contains an array of actor objects with the following structure:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `name` | String | Actor identifier | `"youtube-channel-comment-collector"` |
| `username` | String | Owner username | `"n.nobar"` |
| `title` | String | Display title | `"▶️ YouTube Channel Comment Collector"` |
| `description` | String | Full description | `"Collect recent comments..."` |
| `url` | String | Base URL | `"https://apify.com/n.nobar/..."` |
| `affiliate_url` | String | URL with affiliate param | `"https://apify.com/...?fpr=p2hrc6"` |
| `stats` | Object | Usage statistics | `{users: 123, runs: 456}` |
| `categories` | Array\<String\> | Category assignments | `["AGENTS", "SOCIAL_MEDIA"]` |
| `createdAt` | String | ISO timestamp | `"2023-01-15T10:30:00.000Z"` |
| `modifiedAt` | String | ISO timestamp | `"2023-12-01T14:22:00.000Z"` |

**Sources:** [settings/fetch_apify_actors.js:79-104]()

### In-Memory Data Structures

The generator script uses several key data structures:

```mermaid
graph TD
    subgraph "Input: apify_actors.json"
        JSON_ARRAY["actors: Array<Actor><br/>Length: 10,577"]
    end
    
    subgraph "Processing: generate_readme_clean.js"
        ACTORS_BY_CAT["actorsByCategory: Object<br/>Key: category string<br/>Value: Array<Actor>"]
        UNCAT["uncategorized: Array<Actor><br/>Actors with empty categories[]"]
        FILTERED_COUNT["filteredCount: number<br/>79 actors removed"]
    end
    
    subgraph "Output Calculation"
        TOTAL["totalActors<br/>10,577 - 79 = 10,498"]
        CAT_COUNT["sortedCategories.length<br/>18 categories"]
    end
    
    JSON_ARRAY -->|"Loop + filter"| ACTORS_BY_CAT
    JSON_ARRAY -->|"If categories.length === 0"| UNCAT
    JSON_ARRAY -->|"If shouldFilterActor()"| FILTERED_COUNT
    
    ACTORS_BY_CAT --> TOTAL
    UNCAT --> TOTAL
    FILTERED_COUNT --> TOTAL
    ACTORS_BY_CAT --> CAT_COUNT
```

**Sources:** [settings/generate_readme_clean.js:81-107](), [settings/generate_readme_clean.js:109-110]()

---

## Generated Artifact Structure

### File System Hierarchy

The generator creates the following directory structure:

```
repository-root/
├── README.md                           # Main catalog (generated)
├── apify_actors.json                   # Raw data (10,577 actors)
├── APIFY_ACTORS.md                     # Alternative list format
├── agents-apis-697/
│   └── README.md                       # Category-specific docs
├── ai-apis-1208/
│   └── README.md
├── automation-apis-4825/
│   └── README.md
├── [13 more category folders...]
└── settings/
    ├── fetch_apify_actors.js           # Fetcher script
    └── generate_readme_clean.js        # Generator script
```

**Folder Naming Convention:**

```javascript
// From line 247
const folderName = `${readable.toLowerCase().replace(/\s+/g, '-')}-apis-${categoryActors.length}`;
```

Format: `{category-name}-apis-{count}/`

Examples:
- `social-media-apis-3268/`
- `lead-generation-apis-3452/`
- `mcp-servers-apis-131/`

**Sources:** [settings/generate_readme_clean.js:242-260]()

### Markdown Generation Logic

#### Main README Structure

```mermaid
graph TD
    START["Generate Main README"]
    
    HEADER["Header Section<br/>lines 113-133<br/>Title, image, badges"]
    STATS["Statistics Section<br/>lines 138-145<br/>Table with counts"]
    USAGE["Use Cases Section<br/>lines 150-162<br/>Bullet list"]
    TOC["Table of Contents<br/>lines 167-180<br/>Category links"]
    
    LOOP_START["For each category<br/>lines 242-310"]
    CAT_SECTION["Category Section<br/>Anchor + heading<br/>Sample table (all actors)"]
    
    FOOTER["Footer Section<br/>lines 384-389<br/>Stats + timestamp"]
    
    START --> HEADER
    HEADER --> STATS
    STATS --> USAGE
    USAGE --> TOC
    TOC --> LOOP_START
    LOOP_START --> CAT_SECTION
    CAT_SECTION -->|"Next category"| LOOP_START
    LOOP_START -->|"Done"| FOOTER
    FOOTER --> END["Write to README.md<br/>line 393"]
```

**Sources:** [settings/generate_readme_clean.js:113-162](), [settings/generate_readme_clean.js:167-180](), [settings/generate_readme_clean.js:242-310]()

#### Category README Structure

Each category folder contains a README.md with:

```markdown
# {Category Name}

<p align="right"><a href="../README.md#-table-of-contents">← Back to main list</a></p>

**Organized APIs by Category**

**{count} APIs in this category**

| API Name | Description |
|----------|-------------|
| [{title}]({affiliate_url}) | {truncated_description} |
...

---

<p align="center"><a href="../README.md">← Back to main API list</a></p>
```

**Description Truncation Logic:**

```javascript
// From lines 206-216
const maxDescLength = 200;
let shortDescription = description;
if (description.length > maxDescLength) {
    let cutPoint = maxDescLength;
    const lastSpace = description.lastIndexOf(' ', maxDescLength);
    if (lastSpace > maxDescLength * 0.8) {
        cutPoint = lastSpace;
    }
    shortDescription = description.substring(0, cutPoint).trim() + '...';
}
```

**Sources:** [settings/generate_readme_clean.js:184-239](), [settings/generate_readme_clean.js:206-216]()

---

## Actor Filtering System

### Filter Execution Flow

```mermaid
graph TD
    INPUT["Actor Object<br/>{title, name, description}"]
    
    EXTRACT["Extract Fields<br/>lines 17-18<br/>title.toLowerCase()<br/>name.toLowerCase()"]
    
    PATTERN_LOOP["For each filterPattern<br/>lines 33-36"]
    
    PATTERN_TEST{"pattern.test(title)<br/>OR<br/>pattern.test(name)"}
    
    DESC_CHECK{"description === 'test'<br/>AND<br/>title contains placeholder?<br/>lines 40-46"}
    
    FILTER_TRUE["Return true<br/>Actor will be filtered"]
    FILTER_FALSE["Return false<br/>Actor will be included"]
    
    INPUT --> EXTRACT
    EXTRACT --> PATTERN_LOOP
    PATTERN_LOOP --> PATTERN_TEST
    PATTERN_TEST -->|"Match found"| FILTER_TRUE
    PATTERN_TEST -->|"No match"| PATTERN_LOOP
    PATTERN_LOOP -->|"All patterns checked"| DESC_CHECK
    DESC_CHECK -->|"Yes"| FILTER_TRUE
    DESC_CHECK -->|"No"| FILTER_FALSE
```

**Filter Pattern Details:**

| Pattern | Regex | Matches Examples |
|---------|-------|------------------|
| My Actor variants | `/^my actor/i` | "My Actor", "my actor 1" |
| TestActor | `/^testactor/i` | "TestActor", "testactor" |
| Test Crawler | `/^test crawler/i` | "Test Crawler", "TEST CRAWLER" |
| Test Actor | `/^test actor/i` | "Test Actor" |
| My Actorrr | `/^my actorrr/i` | "My Actorrr" |
| Numbered variants | `/^my actor\s*\d+$/i` | "My Actor 29" |
| Just test | `/^test\s*$/i` | "test", "TEST" |
| Test + crawler | `/^test\s+crawler/i` | "test crawler CMS" |

**Filter Impact:**

```javascript
// From lines 85-90, 395-397
// Initial: 10,577 actors
// Filtered: 79 actors
// Final: 10,498 actors (displayed in documentation)

console.log(`   - ${(actors.length - filteredCount).toLocaleString()} total APIs (${filteredCount} filtered out)`);
```

**Sources:** [settings/generate_readme_clean.js:15-49](), [settings/generate_readme_clean.js:85-90]()

---

## Category Organization System

### Category Processing Pipeline

The system supports multi-category assignment (one actor can belong to multiple categories):

```mermaid
graph TD
    ACTOR["Actor Object<br/>categories: Array<String>"]
    
    CHECK_LENGTH{"categories.length > 0?"}
    
    LOOP_CATS["For each category<br/>in categories[]<br/>lines 93-101"]
    
    INIT_ARRAY["Initialize<br/>actorsByCategory[category] = []<br/>if not exists"]
    
    DUPE_CHECK{"Actor already in<br/>this category?<br/>Check name + username"}
    
    ADD_TO_CAT["Add to<br/>actorsByCategory[category]"]
    
    ADD_TO_UNCAT["Add to<br/>uncategorized[]<br/>line 105"]
    
    ACTOR --> CHECK_LENGTH
    CHECK_LENGTH -->|"Yes"| LOOP_CATS
    CHECK_LENGTH -->|"No"| ADD_TO_UNCAT
    
    LOOP_CATS --> INIT_ARRAY
    INIT_ARRAY --> DUPE_CHECK
    DUPE_CHECK -->|"No"| ADD_TO_CAT
    DUPE_CHECK -->|"Yes, skip"| LOOP_CATS
    LOOP_CATS -->|"Next category"| LOOP_CATS
```

**Sources:** [settings/generate_readme_clean.js:91-107]()

### Category Name Formatting

The `formatCategoryName()` function transforms raw category strings into human-readable and URL-friendly formats:

| Input | Output `readable` | Output `anchor` |
|-------|-------------------|-----------------|
| `"SOCIAL_MEDIA"` | `"Social Media"` | `"social-media"` |
| `"AI"` | `"AI"` | `"ai"` |
| `"MCP_SERVERS"` | `"MCP Servers"` | `"mcp-servers"` |
| `"SEO_TOOLS"` | `"SEO Tools"` | `"seo-tools"` |
| `"LEAD_GENERATION"` | `"Lead Generation"` | `"lead-generation"` |

**Acronym Preservation Logic:**

```javascript
// From lines 53-73
const acronyms = {
    'AI': 'AI',
    'MCP': 'MCP',
    'SEO': 'SEO',
    'API': 'API'
};

let readable = category
    .split('_')
    .map(word => {
        const upper = word.toUpperCase();
        if (acronyms[upper]) {
            return acronyms[upper];
        }
        return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
    })
    .join(' ');
```

**Sources:** [settings/generate_readme_clean.js:52-78]()

---

## URL and Link Generation Strategy

### Affiliate URL Construction

The system applies affiliate tracking to all actor URLs:

```mermaid
graph LR
    ACTOR_URL["actor.url<br/>from API"]
    
    CHECK_URL{"url exists<br/>and not empty?"}
    
    HAS_PARAMS{"url.includes('?')"}
    
    USE_AMP["separator = '&'<br/>line 96"]
    USE_QUEST["separator = '?'<br/>line 96"]
    
    CONSTRUCT_URL["Construct from<br/>username + name<br/>lines 100-102"]
    
    AFFILIATE["affiliate_url =<br/>url + separator + 'fpr=p2hrc6'<br/>line 97"]
    
    ACTOR_URL --> CHECK_URL
    CHECK_URL -->|"Yes"| HAS_PARAMS
    CHECK_URL -->|"No"| CONSTRUCT_URL
    
    HAS_PARAMS -->|"Yes"| USE_AMP
    HAS_PARAMS -->|"No"| USE_QUEST
    
    USE_AMP --> AFFILIATE
    USE_QUEST --> AFFILIATE
    CONSTRUCT_URL --> AFFILIATE
```

**Affiliate Parameter:** `?fpr=p2hrc6`

This parameter is appended to all actor URLs for tracking purposes. If the URL already contains query parameters, `&fpr=p2hrc6` is used instead.

**Sources:** [settings/fetch_apify_actors.js:94-104]()

### Markdown Link Escaping

The generator escapes special characters to ensure valid markdown table syntax:

```javascript
// From lines 225-226, 299-300
cleanTitle = cleanTitle.replace(/\|/g, '&#124;').replace(/\n/g, ' ');
const safeDescription = (shortDescription || '').replace(/\|/g, '&#124;').replace(/\n/g, ' ');
```

**Escaped Characters:**

| Character | Replacement | Reason |
|-----------|-------------|--------|
| `\|` | `&#124;` | Would break markdown table columns |
| `\n` | ` ` (space) | Would break table row structure |

**Sources:** [settings/generate_readme_clean.js:225-226](), [settings/generate_readme_clean.js:299-300]()

---

## Actor Execution Model

The repository documents actors that run on the Apify platform, but does not execute them directly. The architecture is purely documentation-oriented:

```mermaid
graph LR
    subgraph "This Repository"
        DOCS["Documentation<br/>README.md<br/>Category folders"]
        LINKS["Actor Links<br/>affiliate_url<br/>to apify.com"]
    end
    
    subgraph "Apify Platform"
        STORE["Apify Store<br/>Actor hosting"]
        RUNTIME["Apify Runtime<br/>Actor execution"]
    end
    
    subgraph "End User Workflow"
        USER["User"]
        BROWSE["Browse Docs"]
        CLICK["Click Link"]
        RUN["Run Actor<br/>on Apify"]
    end
    
    DOCS --> BROWSE
    BROWSE --> USER
    USER --> CLICK
    CLICK --> LINKS
    LINKS -->|"Navigate to"| STORE
    STORE --> RUN
    RUN --> RUNTIME
```

**No Direct Execution:** The repository contains no code for running actors, only for documenting them. Actual actor execution occurs on the Apify platform after users navigate via the affiliate links.

**Sources:** [README.md:72-73](), [settings/generate_readme_clean.js:364-369]()

---

## System Design Patterns

### Stateless Regeneration

The system is designed for complete regeneration on each run:

```javascript
// From lines 242-260
// Generator creates folders if they don't exist
if (!fs.existsSync(categoryDir)) {
    fs.mkdirSync(categoryDir, { recursive: true });
    console.log(`Created folder: ${folderName}/`);
}

// Always overwrites existing files
fs.writeFileSync(categoryReadmePath, categoryReadme, 'utf-8');
```

**Characteristics:**
- No incremental updates
- No state persistence between runs
- Idempotent: running multiple times produces identical output
- All artifacts are derived from `apify_actors.json`

**Sources:** [settings/generate_readme_clean.js:242-260]()

### Rate Limiting Strategy

The fetcher implements cooperative rate limiting:

```javascript
// From line 122
await new Promise(resolve => setTimeout(resolve, 500));
```

**Parameters:**
- Delay: 500ms between API requests
- Retry delay: 5000ms on error (line 127)
- Batch size: 100 actors per request (line 55)

**Sources:** [settings/fetch_apify_actors.js:122](), [settings/fetch_apify_actors.js:127]()

### Error Handling Patterns

Both scripts implement different error handling strategies:

| Script | Error Handling | Behavior |
|--------|---------------|----------|
| `fetch_apify_actors.js` | Try-catch with retry | Logs error, waits 5s, continues loop |
| `generate_readme_clean.js` | No explicit error handling | Assumes valid JSON input, fails fast |

**Fetcher Error Flow:**

```javascript
// From lines 124-129
catch (error) {
    console.error(`Error fetching actors at offset ${offset}: ${error.message}`);
    console.log('Retrying in 5 seconds...');
    await new Promise(resolve => setTimeout(resolve, 5000));
    continue;
}
```

**Sources:** [settings/fetch_apify_actors.js:124-129]()

---

## Scalability Characteristics

### Performance Metrics

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Fetch actors | O(n/batch_size) | Paginated API calls, n=10,577, batch=100 |
| Filter actors | O(n * p) | n actors × p filter patterns (8 patterns) |
| Categorize | O(n * c) | n actors × c categories per actor |
| Generate main README | O(n) | Single pass through all actors |
| Generate category READMEs | O(n) | One pass per category, actors counted once each |
| Sort actors | O(n log n) | Per category, JavaScript `.sort()` |

### Memory Footprint

```javascript
// Entire actor dataset loaded into memory
const actors = JSON.parse(fs.readFileSync(jsonPath, 'utf-8'));
// ~10,577 actors × ~1KB each ≈ 10MB
```

The system loads the entire dataset into memory for processing, suitable for datasets up to ~100K actors before memory optimization is needed.

**Sources:** [settings/generate_readme_clean.js:10]()

### File I/O Operations

```mermaid
graph TD
    START["Script Start"]
    
    READ["Read apify_actors.json<br/>~10MB file<br/>line 10"]
    
    PROCESS["In-memory processing<br/>Filter + categorize"]
    
    WRITE_MAIN["Write README.md<br/>~1MB file<br/>line 393"]
    
    LOOP_CATS["For each of 18 categories"]
    MKDIR["fs.mkdirSync()<br/>Create folder<br/>line 252"]
    WRITE_CAT["Write category README<br/>~50KB each<br/>line 259"]
    
    START --> READ
    READ --> PROCESS
    PROCESS --> WRITE_MAIN
    WRITE_MAIN --> LOOP_CATS
    LOOP_CATS --> MKDIR
    MKDIR --> WRITE_CAT
    WRITE_CAT -->|"Next"| LOOP_CATS
    LOOP_CATS -->|"Done"| END["Script Complete"]
```

**Total I/O:** 1 read + 19 writes (1 main + 18 category READMEs)

**Sources:** [settings/generate_readme_clean.js:10](), [settings/generate_readme_clean.js:252](), [settings/generate_readme_clean.js:259](), [settings/generate_readme_clean.js:393]()