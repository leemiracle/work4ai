<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 3 Documentation System · fetched 2026-11-17 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [settings/APIFY_ACTORS.md](settings/APIFY_ACTORS.md)
- [settings/fetch_apify_actors.js](settings/fetch_apify_actors.js)
- [settings/generate_readme_clean.js](settings/generate_readme_clean.js)

</details>



## Purpose and Scope

This document explains the automated documentation generation pipeline that maintains the API Mega List repository. The system synchronizes API catalog data from the Apify platform and transforms it into organized markdown documentation across multiple files and directories.

For information about navigating the generated documentation, see [Getting Started](#2). For details on specific API categories, see pages [4](#4) through [14](#14).

---

## System Overview

The documentation system is a two-stage automated pipeline that operates without manual intervention. It fetches raw actor metadata from the Apify Store API, applies filtering and categorization logic, and generates a complete documentation hierarchy consisting of a main README and 18 category-specific subdirectories.

The system processes approximately 10,577 actors from the Apify platform, filtering out ~79 test/placeholder entries to produce a clean catalog of 10,498 production-ready APIs. All generated links include affiliate tracking parameters for monetization.

**Sources:** [settings/generate_readme_clean.js:1-399](), [settings/fetch_apify_actors.js:1-278]()

---

## Pipeline Architecture

The following diagram shows the complete data flow through the documentation system, from the external API through transformation to final output files.

```mermaid
graph TD
    API["api.apify.com/v2/store"]
    FETCH["fetch_apify_actors.js"]
    JSON["apify_actors.json"]
    GEN["generate_readme_clean.js"]
    FILTER["shouldFilterActor()"]
    CATEGORY["actorsByCategory{}"]
    MAIN["README.md"]
    FOLDERS["18 Category Folders"]
    
    API -->|"HTTP GET paginated"| FETCH
    FETCH -->|"saveToJSON()"| JSON
    JSON -->|"fs.readFileSync()"| GEN
    GEN -->|"Filter loop"| FILTER
    FILTER -->|"Organize"| CATEGORY
    CATEGORY -->|"generateCategoryReadme()"| FOLDERS
    CATEGORY -->|"Main content generation"| MAIN
    
    FETCH -.->|"makeRequest()"| API
    GEN -.->|"formatCategoryName()"| CATEGORY
    GEN -.->|"fs.mkdirSync()"| FOLDERS
```

**Pipeline Stages**

| Stage | Component | Input | Output | Key Functions |
|-------|-----------|-------|--------|---------------|
| **Fetch** | `fetch_apify_actors.js` | Apify API endpoints | `apify_actors.json` | `fetchAllActors()`, `makeRequest()` |
| **Transform** | `generate_readme_clean.js` | `apify_actors.json` | Filtered data structures | `shouldFilterActor()`, `formatCategoryName()` |
| **Generate** | `generate_readme_clean.js` | Filtered structures | Markdown files | `generateCategoryReadme()` |

**Sources:** [settings/fetch_apify_actors.js:53-134](), [settings/generate_readme_clean.js:8-110]()

---

## Data Fetching Pipeline

### API Communication

The `fetch_apify_actors.js` script establishes HTTPS connections to the Apify Store API using Node's native `https` module. The `makeRequest()` function handles HTTP GET requests with proper headers and error handling.

```mermaid
sequenceDiagram
    participant Script as "fetch_apify_actors.js"
    participant HTTP as "https.request()"
    participant API as "api.apify.com"
    participant FS as "File System"
    
    Script->>Script: "main()"
    Script->>Script: "fetchAllActors(limit=100)"
    loop "While actors remain"
        Script->>HTTP: "makeRequest(url, path)"
        HTTP->>API: "GET /v2/store?limit=100&offset=N"
        API-->>HTTP: "JSON response"
        HTTP-->>Script: "Parsed data object"
        Script->>Script: "Process actors array"
        Script->>Script: "Add to allActors[]"
        Script->>Script: "setTimeout(500ms)"
    end
    Script->>Script: "saveToJSON(actors)"
    Script->>FS: "fs.writeFileSync(apify_actors.json)"
```

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134]()

### Pagination Logic

The fetching process uses offset-based pagination to retrieve all actors:

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `limit` | Actors per request | Set to 100 in [fetch_apify_actors.js:65]() |
| `offset` | Starting position | Incremented by `limit` in [fetch_apify_actors.js:119]() |
| `totalCount` | Available actors | Extracted from `data?.data?.total` in [fetch_apify_actors.js:110]() |

The loop terminates when `offset + actors.length >= totalCount` ([fetch_apify_actors.js:114]()).

**Rate Limiting:** A 500ms delay is inserted between requests at [fetch_apify_actors.js:122]() to respect API rate limits.

**Error Handling:** Connection failures trigger a 5-second retry delay at [fetch_apify_actors.js:127]() before continuing pagination.

**Sources:** [settings/fetch_apify_actors.js:53-134]()

### Data Structure Extraction

Each actor record is transformed into a normalized structure:

```mermaid
graph LR
    RAW["API Response Object"]
    EXTRACT["Actor Processing Loop"]
    INFO["actorInfo Object"]
    
    RAW -->|"actors.forEach()"| EXTRACT
    EXTRACT -->|"Extract fields"| INFO
    
    INFO -->|"name"| N["actor.name"]
    INFO -->|"username"| U["actor.username"]
    INFO -->|"title"| T["actor.title"]
    INFO -->|"description"| D["actor.description"]
    INFO -->|"url"| URL["actor.url"]
    INFO -->|"categories"| C["actor.categories[]"]
    INFO -->|"stats"| S["actor.stats"]
    
    INFO -->|"Computed"| AFFILIATE["affiliate_url"]
    AFFILIATE -->|"Add ?fpr=p2hrc6"| URL
```

**Affiliate URL Construction:**
- If URL contains `?`: append `&fpr=p2hrc6` ([fetch_apify_actors.js:96]())
- Otherwise: append `?fpr=p2hrc6` ([fetch_apify_actors.js:96]())
- If URL missing: construct from `username` and `name` ([fetch_apify_actors.js:100-103]())

**Sources:** [settings/fetch_apify_actors.js:79-107]()

---

## Documentation Generation Pipeline

### Filtering Logic

The `shouldFilterActor()` function removes test and placeholder actors before documentation generation. This function is called for every actor in the processing loop at [generate_readme_clean.js:87]().

**Filter Pattern Matching**

```mermaid
graph TD
    ACTOR["Actor Object"]
    CHECK["shouldFilterActor()"]
    TITLE["Extract title/name"]
    PATTERNS["Test filter patterns"]
    DESC["Check description"]
    
    ACTOR --> CHECK
    CHECK --> TITLE
    TITLE --> PATTERNS
    
    PATTERNS -->|"Match found"| FILTER_YES["return true - Filter out"]
    PATTERNS -->|"No match"| DESC
    DESC -->|"Placeholder text"| FILTER_YES
    DESC -->|"Valid content"| FILTER_NO["return false - Keep"]
    
    FILTER_YES --> COUNT["filteredCount++"]
    FILTER_NO --> PROCESS["Add to actorsByCategory{}"]
```

**Filter Patterns Table**

| Pattern | Regex | Matches |
|---------|-------|---------|
| My Actor variants | `/^my actor/i` | "My Actor", "My Actor 1", "My Actor 29" |
| Test Actor | `/^test actor/i` | "Test Actor", "TEST ACTOR" |
| Test Crawler | `/^test crawler/i` | "test Crawler", "TEST CRAWLER" |
| TestActor | `/^testactor/i` | "testactor", "TestActor" |
| My Actorrr | `/^my actorrr/i` | "My Actorrr" |
| Numbered variants | `/^my actor\s*\d+$/i` | "My Actor 1", "My Actor 29" |
| Test only | `/^test\s*$/i` | "test" |

Additional filtering at [generate_readme_clean.js:40-46]() checks for empty descriptions combined with placeholder titles.

**Sources:** [settings/generate_readme_clean.js:16-49]()

### Category Organization

Actors are organized into the `actorsByCategory` object, which maps category names to arrays of actor objects.

```mermaid
graph TD
    LOOP["Actor processing loop"]
    FILTER["shouldFilterActor()"]
    CATS["actor.categories[]"]
    MAP["actorsByCategory{}"]
    
    LOOP -->|"For each actor"| FILTER
    FILTER -->|"Not filtered"| CATS
    CATS -->|"Length > 0"| NESTED["Nested loop"]
    CATS -->|"Length == 0"| UNCAT["uncategorized[]"]
    
    NESTED -->|"For each category"| CHECK["Category exists?"]
    CHECK -->|"No"| CREATE["actorsByCategory[cat] = []"]
    CHECK -->|"Yes"| DUPE["Check duplicate"]
    CREATE --> DUPE
    DUPE -->|"Not duplicate"| ADD["Push to array"]
    DUPE -->|"Duplicate"| SKIP["Skip"]
```

**Deduplication Logic:** At [generate_readme_clean.js:97-102](), the system checks if an actor with the same `name` and `username` already exists in the category array before adding.

**Sources:** [settings/generate_readme_clean.js:80-107]()

### Category Name Formatting

The `formatCategoryName()` function transforms category identifiers into human-readable names and URL anchors.

**Transformation Rules:**

| Input | Readable Output | Anchor Output |
|-------|----------------|---------------|
| `AGENTS` | `Agents` | `agents` |
| `AI` | `AI` | `ai` |
| `MCP_SERVERS` | `MCP Servers` | `mcp-servers` |
| `SEO_TOOLS` | `SEO Tools` | `seo-tools` |
| `SOCIAL_MEDIA` | `Social Media` | `social-media` |

**Acronym Preservation:** Special handling at [generate_readme_clean.js:53-74]() ensures acronyms like AI, MCP, SEO, and API remain uppercase.

**Sources:** [settings/generate_readme_clean.js:52-78]()

---

## Output Generation

### File Structure Creation

The system generates a hierarchical file structure with the main README at the root and category subdirectories.

```mermaid
graph TD
    ROOT["Repository Root"]
    MAIN["README.md"]
    FOLDER1["agents-apis-697/"]
    FOLDER2["ai-apis-1208/"]
    FOLDER3["automation-apis-4825/"]
    FOLDER18["videos-apis-979/"]
    
    CAT1["README.md"]
    CAT2["README.md"]
    CAT3["README.md"]
    CAT18["README.md"]
    
    ROOT --> MAIN
    ROOT --> FOLDER1
    ROOT --> FOLDER2
    ROOT --> FOLDER3
    ROOT --> FOLDER18
    
    FOLDER1 --> CAT1
    FOLDER2 --> CAT2
    FOLDER3 --> CAT3
    FOLDER18 --> CAT18
```

**Folder Naming Convention:** 
Format: `{readable-name}-apis-{count}`
Example: `automation-apis-4825`
Implementation: [generate_readme_clean.js:247]()

**Directory Creation:** The system uses `fs.mkdirSync(categoryDir, { recursive: true })` at [generate_readme_clean.js:252]() to create directories if they don't exist.

**Sources:** [settings/generate_readme_clean.js:242-260]()

### Main README Generation

The main README contains statistics, table of contents, and embedded category tables.

**Content Sections:**

| Section | Generation Logic | Location |
|---------|-----------------|----------|
| Header | Centered div with title and image | [generate_readme_clean.js:113-133]() |
| Statistics | Collection stats and badges | [generate_readme_clean.js:137-145]() |
| Use Cases | Bullet list of possibilities | [generate_readme_clean.js:149-162]() |
| Table of Contents | Links to category folders | [generate_readme_clean.js:166-180]() |
| Category Sections | Tables with actor listings | [generate_readme_clean.js:242-310]() |
| Usage Guide | Step-by-step instructions | [generate_readme_clean.js:363-370]() |

**Actor Listing Format:**
```
| [Actor Title](affiliate_url) | Truncated description... |
```

Description truncation logic at [generate_readme_clean.js:280-290]() limits text to 200 characters, breaking at word boundaries.

**Sources:** [settings/generate_readme_clean.js:112-390]()

### Category README Generation

The `generateCategoryReadme()` function creates individual README files for each category.

```mermaid
graph TD
    FUNC["generateCategoryReadme()"]
    HEADER["Header with back link"]
    COUNT["Actor count badge"]
    SORT["Sort actors alphabetically"]
    TABLE["Generate table"]
    FOOTER["Footer with back link"]
    
    FUNC --> HEADER
    HEADER --> COUNT
    COUNT --> SORT
    SORT --> TABLE
    TABLE -->|"For each actor"| ROW["Create table row"]
    ROW --> NEXT["Next actor"]
    NEXT --> TABLE
    TABLE --> FOOTER
    FOOTER --> RETURN["Return markdown string"]
```

**Table Structure:**

```markdown
| API Name | Description |
|----------|-------------|
| [Title](affiliate_url) | Description text... |
```

**Sorting:** Actors are sorted alphabetically by title at [generate_readme_clean.js:192-194]().

**Special Character Handling:** 
- Pipe characters: Escaped to `&#124;` at [generate_readme_clean.js:225-226]()
- Newlines: Replaced with spaces at [generate_readme_clean.js:225-226]()
- Extra brackets: Cleaned at [generate_readme_clean.js:220-222]()

**Sources:** [settings/generate_readme_clean.js:184-239]()

---

## Data Flow Through Code Entities

This diagram maps the complete journey of data from API response to final files, using actual code symbols.

```mermaid
graph LR
    subgraph "fetch_apify_actors.js"
        MAIN1["main()"]
        FETCH_ALL["fetchAllActors()"]
        MAKE_REQ["makeRequest()"]
        SAVE_JSON["saveToJSON()"]
    end
    
    subgraph "File System"
        JSON_FILE["apify_actors.json"]
    end
    
    subgraph "generate_readme_clean.js"
        READ["fs.readFileSync()"]
        PARSE["JSON.parse()"]
        FILTER_FUNC["shouldFilterActor()"]
        FORMAT_CAT["formatCategoryName()"]
        GEN_CAT["generateCategoryReadme()"]
        WRITE_MAIN["fs.writeFileSync(README.md)"]
        WRITE_CATS["fs.writeFileSync(category/README.md)"]
    end
    
    MAIN1 --> FETCH_ALL
    FETCH_ALL --> MAKE_REQ
    MAKE_REQ --> SAVE_JSON
    SAVE_JSON --> JSON_FILE
    
    JSON_FILE --> READ
    READ --> PARSE
    PARSE --> FILTER_FUNC
    FILTER_FUNC --> FORMAT_CAT
    FORMAT_CAT --> GEN_CAT
    GEN_CAT --> WRITE_CATS
    FORMAT_CAT --> WRITE_MAIN
```

**Key Variables:**

| Variable | Type | Purpose | Initialized |
|----------|------|---------|-------------|
| `allActors` | Array | Stores all fetched actors | [fetch_apify_actors.js:56]() |
| `actors` | Array | Parsed JSON data | [generate_readme_clean.js:10]() |
| `actorsByCategory` | Object | Maps categories to actor arrays | [generate_readme_clean.js:81]() |
| `uncategorized` | Array | Actors without categories | [generate_readme_clean.js:82]() |
| `filteredCount` | Number | Count of filtered actors | [generate_readme_clean.js:83]() |
| `sortedCategories` | Array | Alphabetically sorted category names | [generate_readme_clean.js:109]() |
| `content` | String | Accumulated markdown content | [generate_readme_clean.js:113]() |

**Sources:** [settings/fetch_apify_actors.js:56-133](), [settings/generate_readme_clean.js:10-393]()

---

## Execution Flow

### Script Entry Points

Both scripts are designed to run independently via Node.js.

**Fetch Script Execution:**
```bash
node settings/fetch_apify_actors.js
```
Entry point: [fetch_apify_actors.js:243-276]()

**Generation Script Execution:**
```bash
node settings/generate_readme_clean.js
```
Immediate execution starts at [generate_readme_clean.js:10]()

**Sources:** [settings/fetch_apify_actors.js:243-276](), [settings/generate_readme_clean.js:10]()

### Update Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer/Scheduler"
    participant Fetch as "fetch_apify_actors.js"
    participant JSON as "apify_actors.json"
    participant Gen as "generate_readme_clean.js"
    participant Files as "Documentation Files"
    
    Dev->>Fetch: "node fetch_apify_actors.js"
    Fetch->>Fetch: "fetchAllActors(100)"
    loop "Pagination"
        Fetch->>Fetch: "makeRequest()"
        Fetch->>Fetch: "Process actors"
    end
    Fetch->>JSON: "saveToJSON()"
    
    Dev->>Gen: "node generate_readme_clean.js"
    Gen->>JSON: "fs.readFileSync()"
    Gen->>Gen: "shouldFilterActor() for each"
    Gen->>Gen: "Organize actorsByCategory"
    Gen->>Gen: "Sort categories"
    loop "For each category"
        Gen->>Gen: "formatCategoryName()"
        Gen->>Gen: "generateCategoryReadme()"
        Gen->>Files: "Write category/README.md"
    end
    Gen->>Files: "Write main README.md"
```

**Console Output:**

The scripts provide detailed progress information:

| Script | Output Type | Example |
|--------|-------------|---------|
| Fetch | Progress logs | `Fetched 1000 actors so far... (Total available: 10577)` |
| Fetch | Completion | `Total actors fetched: 10577` |
| Generate | Filtering | `Filtering out test/placeholder actors...` |
| Generate | Folder creation | `Created folder: automation-apis-4825/` |
| Generate | Success | `✅ Clean README.md generated successfully!` |

**Sources:** [settings/fetch_apify_actors.js:60-133](), [settings/generate_readme_clean.js:12-397]()

---

## Configuration and Constants

### Hardcoded Values

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `API_BASE_URL` | `api.apify.com` | [fetch_apify_actors.js:10]() | Apify API hostname |
| `AFFILIATE_PARAM` | `?fpr=p2hrc6` | [fetch_apify_actors.js:11]() | Affiliate tracking parameter |
| Pagination limit | `100` | [fetch_apify_actors.js:65]() | Actors per API request |
| Rate limit delay | `500` | [fetch_apify_actors.js:122]() | Milliseconds between requests |
| Retry delay | `5000` | [fetch_apify_actors.js:127]() | Milliseconds before retry |
| Description max | `200` | [generate_readme_clean.js:207]() | Character limit for descriptions |
| Truncation threshold | `0.8` | [generate_readme_clean.js:212]() | Word boundary break ratio |

**Sources:** [settings/fetch_apify_actors.js:10-11](), [settings/fetch_apify_actors.js:65](), [settings/generate_readme_clean.js:207-212]()

---

## Error Handling

### Fetch Pipeline

**Network Errors:** Caught at [fetch_apify_actors.js:124-129](), trigger retry with 5-second delay.

**JSON Parse Errors:** Caught at [fetch_apify_actors.js:38-40](), reject promise with error message.

**Fatal Errors:** Caught at [fetch_apify_actors.js:269-272](), exit process with code 1.

### Generation Pipeline

**Missing Data:** Fallback logic provides default values:
- Title: `actor.title || actor.name || 'Unknown'` at [generate_readme_clean.js:202]()
- URL: Constructed from username and name if missing at [fetch_apify_actors.js:100-103]()
- Description: Empty string if undefined at [generate_readme_clean.js:204]()

**File System Operations:** No explicit error handling for `fs.writeFileSync()` - failures will throw and halt execution.

**Sources:** [settings/fetch_apify_actors.js:38-40](), [settings/fetch_apify_actors.js:124-129](), [settings/generate_readme_clean.js:202-204]()

---

## Statistics and Metrics

The system maintains counters throughout the generation process:

```mermaid
graph TD
    START["Start Processing"]
    TOTAL["actors.length = 10577"]
    FILTERED["filteredCount = 79"]
    FINAL["totalActors = 10498"]
    CATEGORIES["sortedCategories.length = 18"]
    
    START --> TOTAL
    TOTAL -->|"shouldFilterActor() removes"| FILTERED
    TOTAL -->|"Subtract filtered"| FINAL
    FINAL -->|"Unique categories"| CATEGORIES
    
    FINAL --> OUTPUT["Display in README"]
    CATEGORIES --> OUTPUT
```

**Metric Display:**

All statistics appear in the main README at [generate_readme_clean.js:138-144]():
- Total APIs: `${totalActors.toLocaleString()}` (10,498)
- Categories: `${sortedCategories.length}` (18)
- Last Updated: `${new Date().toISOString().split('T')[0]}`

**Sources:** [settings/generate_readme_clean.js:83](), [settings/generate_readme_clean.js:110](), [settings/generate_readme_clean.js:138-144]()

---

## Integration Points

### For Data Fetching

The system is designed to be scheduler-friendly for automated updates:

**Daily/Weekly Execution:** Run `fetch_apify_actors.js` followed by `generate_readme_clean.js` via cron or CI/CD pipeline.

**Output Validation:** Check console output for `✅ Clean README.md generated successfully!` message at [generate_readme_clean.js:394]().

### For Documentation Consumption

The generated structure enables various integration patterns:

| Integration | File | Format | Access Method |
|-------------|------|--------|---------------|
| JSON API | `apify_actors.json` | Raw data | Direct file read |
| Web display | `README.md` | Markdown | GitHub rendering |
| Category browse | Category folders | Markdown | Relative links |
| Simple list | `apify_actors_simple.txt` | Pipe-delimited | Text parsing |

**Sources:** [settings/generate_readme_clean.js:391-397](), [settings/fetch_apify_actors.js:254-261]()

---

