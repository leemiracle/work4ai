<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 10 Utility Functions · fetched 2026-11-12 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/utils.ts

</details>



This document provides an overview of the utility functions available in `src/utils.ts`, which serves as the extension's central utility library containing helper functions for text processing, document operations, character analysis, scene manipulation, and VS Code integration. These utilities are used throughout the extension by various subsystems including the parser, PDF generator, statistics calculator, and UI providers.

For detailed information about specific utility subsystems, see:
- Document and editor management functions: [Document and Editor Utilities](#10.1)
- Scene numbering generation and manipulation: [Scene Numbering System](#10.2)  
- Character name processing and dialogue analysis: [Character and Dialogue Processing](#10.3)

**Sources:** [src/utils.ts:1-470]()

## Utility Function Categories

The `utils.ts` module organizes 30+ utility functions into nine functional categories, each serving specific needs of the extension's subsystems.

### Function Category Overview

```mermaid
graph TB
    subgraph "Document and Editor Management"
        getActiveFountainDocument["getActiveFountainDocument()"]
        getEditor["getEditor(uri)"]
    end
    
    subgraph "Text Processing"
        slugify["slugify(text)"]
        trimCharacterExtension["trimCharacterExtension(character)"]
        trimCharacterForceSymbol["trimCharacterForceSymbol(character)"]
        addForceSymbolToCharacter["addForceSymbolToCharacter(name)"]
        parseLocationInformation["parseLocationInformation(scene_heading)"]
    end
    
    subgraph "Character and Dialogue Analysis"
        getCharactersWhoSpokeBeforeLast["getCharactersWhoSpokeBeforeLast(parsed, pos)"]
        findCharacterThatSpokeBeforeTheLast["findCharacterThatSpokeBeforeTheLast(doc, pos, props)"]
        calculateDialogueDuration["calculateDialogueDuration(dialogue)"]
        isMonologue["isMonologue(seconds)"]
    end
    
    subgraph "Scene Operations"
        overwriteSceneNumbers["overwriteSceneNumbers()"]
        updateSceneNumbers["updateSceneNumbers()"]
        clearSceneNumbers["clearSceneNumbers(text)"]
        writeSceneNumbers["writeSceneNumbers(text)"]
        shiftScenes["shiftScenes(editor, parsed, direction)"]
    end
    
    subgraph "Time Formatting"
        secondsToString["secondsToString(seconds)"]
        secondsToMinutesString["secondsToMinutesString(seconds)"]
        padZero["padZero(i)"]
    end
    
    subgraph "File System Operations"
        fileToBase64["fileToBase64(fspath)"]
        openFile["openFile(path)"]
        revealFile["revealFile(path)"]
    end
    
    subgraph "Color and Visual Utilities"
        wordToColor["wordToColor(word, s, v)"]
        nPearsonHash["nPearsonHash(message, n)"]
        HSVToRGB["HSVToRGB(h, s, v)"]
        rgbToHex["rgbToHex(rgb)"]
    end
    
    subgraph "VS Code Integration"
        getPackageInfo["getPackageInfo()"]
        assetsPath["assetsPath()"]
        resolveAsUri["resolveAsUri(panel, ...paths)"]
        getAssetsUri["getAssetsUri(iconName)"]
    end
    
    subgraph "Data Utilities"
        mapToObject["mapToObject(map)"]
        median["median(values)"]
        last["last(array)"]
    end
```

**Sources:** [src/utils.ts:1-470]()

## Integration with Extension Subsystems

The utility functions in `utils.ts` are imported and used by virtually every component of the extension. The following diagram shows the primary consumers of each utility category.

### Utility Consumer Relationships

```mermaid
graph LR
    subgraph "Utility Categories"
        DocUtils["Document/Editor Utilities<br/>getActiveFountainDocument<br/>getEditor"]
        TextUtils["Text Processing<br/>slugify<br/>trimCharacterExtension<br/>parseLocationInformation"]
        DialogueUtils["Dialogue Analysis<br/>calculateDialogueDuration<br/>getCharactersWhoSpokeBeforeLast"]
        SceneUtils["Scene Operations<br/>overwriteSceneNumbers<br/>shiftScenes"]
        TimeUtils["Time Formatting<br/>secondsToString<br/>secondsToMinutesString"]
        FileUtils["File Operations<br/>fileToBase64<br/>openFile"]
        ColorUtils["Color Utilities<br/>wordToColor<br/>rgbToHex"]
        VSCodeUtils["VS Code Integration<br/>resolveAsUri<br/>getPackageInfo"]
        DataUtils["Data Utilities<br/>median<br/>mapToObject"]
    end
    
    subgraph "Primary Consumers"
        ExtensionTS["extension.ts"]
        Parser["afterwriting-parser.ts"]
        PDFMaker["pdf/pdfmaker.ts"]
        Statistics["statistics.ts"]
        Providers["Tree Providers"]
        Autocomplete["Autocomplete Providers"]
        Preview["Preview Panels"]
        StatsWebview["Statistics Webview"]
    end
    
    DocUtils --> ExtensionTS
    DocUtils --> Preview
    DocUtils --> Providers
    
    TextUtils --> Parser
    TextUtils --> Autocomplete
    TextUtils --> Statistics
    
    DialogueUtils --> Statistics
    DialogueUtils --> Autocomplete
    DialogueUtils --> StatsWebview
    
    SceneUtils --> ExtensionTS
    SceneUtils --> Parser
    
    TimeUtils --> Statistics
    TimeUtils --> StatsWebview
    TimeUtils --> PDFMaker
    
    FileUtils --> PDFMaker
    FileUtils --> ExtensionTS
    
    ColorUtils --> StatsWebview
    ColorUtils --> Providers
    
    VSCodeUtils --> Preview
    VSCodeUtils --> StatsWebview
    VSCodeUtils --> ExtensionTS
    
    DataUtils --> Statistics
    DataUtils --> StatsWebview
```

**Sources:** [src/utils.ts:1-10](), [src/extension.ts]()

## Character Name Processing Pipeline

Character names in Fountain scripts require special processing to handle extensions (parentheticals) and force symbols (@ prefix for mixed-case names). The utilities provide a complete pipeline for normalizing and formatting character names.

### Character Name Processing Flow

```mermaid
flowchart TD
    RawInput["Raw Character Text<br/>Example: '@McCONNOR (on the radio)'"]
    
    TrimForce["trimCharacterForceSymbol()<br/>Removes @ prefix"]
    TrimForce_Output["'McCONNOR (on the radio)'"]
    
    TrimExt["trimCharacterExtension()<br/>Removes parenthetical"]
    TrimExt_Output["'McCONNOR'"]
    
    CleanName["Clean Character Name<br/>'McCONNOR'"]
    
    NeedForce{"Contains<br/>lowercase?"}
    
    AddForce["addForceSymbolToCharacter()<br/>Adds @ prefix"]
    
    FinalOutput["Output: '@McCONNOR'"]
    
    RawInput --> TrimForce
    TrimForce --> TrimForce_Output
    TrimForce_Output --> TrimExt
    TrimExt --> TrimExt_Output
    TrimExt_Output --> CleanName
    
    CleanName --> NeedForce
    NeedForce -->|Yes| AddForce
    NeedForce -->|No| FinalOutput
    AddForce --> FinalOutput
```

**Sources:** [src/utils.ts:59-88]()

### Character Name Functions

| Function | Purpose | Input Example | Output Example |
|----------|---------|---------------|----------------|
| `trimCharacterForceSymbol` | Removes `@` prefix from character names | `"@McCONNOR"` | `"McCONNOR"` |
| `trimCharacterExtension` | Removes parenthetical extensions | `"JOE (on radio)"` | `"JOE"` |
| `addForceSymbolToCharacter` | Adds `@` prefix if name contains lowercase | `"McCONNOR"` | `"@McCONNOR"` |

**Sources:** [src/utils.ts:59-88]()

## Dialogue Duration Calculation

The extension calculates approximate dialogue reading times based on linguistic research. The `calculateDialogueDuration()` function implements a duration model based on syllable counting and punctuation analysis.

### Duration Calculation Algorithm

```mermaid
flowchart LR
    Input["Dialogue Text"]
    
    Sanitize["Remove Non-Word Characters<br/>Count remaining chars"]
    
    SyllableEst["Estimate Syllables<br/>chars/3 × 0.1945548s"]
    
    Punctuation["Analyze Punctuation<br/>.?!: = +0.75s<br/>, = +0.3s"]
    
    Sum["Sum Durations"]
    
    Output["Total Duration (seconds)"]
    
    Input --> Sanitize
    Sanitize --> SyllableEst
    Input --> Punctuation
    SyllableEst --> Sum
    Punctuation --> Sum
    Sum --> Output
```

**Duration Model Details:**
- **Syllable rate:** 5.14 syllables/second (based on research paper analysis of 14 movies)
- **Per syllable:** 0.1945548 seconds
- **Approximation:** character count ÷ 3 estimates syllable count
- **Punctuation pauses:**
  - Sentence-ending (`.?!:`) + space: +0.75 seconds
  - Mid-sentence comma (`, `) + space: +0.3 seconds

**Sources:** [src/utils.ts:150-175]()

### Monologue Detection

The `isMonologue()` function identifies extended speeches:

```typescript
// Defined threshold
isMonologue(seconds: number): boolean {
  return seconds > 30;  // 30+ seconds = monologue
}
```

**Sources:** [src/utils.ts:172-175]()

## Scene Location Parsing

The `parseLocationInformation()` function extracts structured location data from Fountain scene headings, parsing interior/exterior designation, location name, and time of day.

### Location Information Structure

```mermaid
flowchart TD
    SceneHeading["Scene Heading<br/>'INT. COFFEE SHOP - DAY #42#'"]
    
    Regex["regex.scene_heading<br/>Capture Groups:<br/>1: INT/EXT<br/>2: Location and Time<br/>3: Scene Number"]
    
    SplitTime["Split on dash<br/>Location - Time"]
    
    Extract["Extract Components"]
    
    Output["Location Object:<br/>{<br/>  name: 'COFFEE SHOP',<br/>  interior: true,<br/>  exterior: false,<br/>  time_of_day: 'DAY'<br/>}"]
    
    SceneHeading --> Regex
    Regex --> SplitTime
    SplitTime --> Extract
    Extract --> Output
```

**Interior/Exterior Detection:**
- `interior`: true if group 1 contains `"I"`
- `exterior`: true if group 1 contains `"EX"` or `"E."`

**Time of Day Extraction:**
- Split location text on dash characters (`-–—−`)
- If split successful: second part is time of day
- Otherwise: time of day is empty string

**Sources:** [src/utils.ts:63-75]()

## Time Formatting Functions

Time formatting utilities convert duration in seconds to human-readable strings for display in the UI and statistics panels.

### Time Formatting Options

| Function | Format | Example Input | Example Output | Use Case |
|----------|--------|---------------|----------------|----------|
| `secondsToString` | HH:MM:SS | 7325 | `"02:02:05"` | Full timestamp display |
| `secondsToMinutesString` | MM:SS or HH:MM:SS | 125 | `"02:05"` | Duration < 1 hour |
| `secondsToMinutesString` | MM:SS or HH:MM:SS | 7325 | `"02:02:05"` | Duration ≥ 1 hour |

**Implementation Details:**
- Both functions use JavaScript `Date` object for time manipulation
- `padZero()` helper ensures two-digit formatting (e.g., `"05"` not `"5"`)
- `secondsToMinutesString()` returns `undefined` for durations < 1 second
- Time ≥ 1 hour: displays hours, otherwise displays as extended minutes

**Sources:** [src/utils.ts:177-203]()

## Color Generation System

The extension generates consistent colors for characters and other elements using a deterministic hashing algorithm. This ensures the same entity always receives the same color across sessions.

### Word-to-Color Pipeline

```mermaid
flowchart LR
    Word["Input Word<br/>e.g., 'JOHN'"]
    
    Hash["nPearsonHash()<br/>5-bit hash<br/>(0-31 range)"]
    
    Normalize["Normalize to 0-1<br/>h = hash / 32"]
    
    HSV["HSV Values<br/>h: from hash<br/>s: 0.5 (default)<br/>v: 1.0 (default)"]
    
    Convert["HSVToRGB()<br/>Convert to RGB"]
    
    RGB["RGB Array<br/>[r, g, b]<br/>0-255 each"]
    
    Hex["rgbToHex()<br/>Optional conversion"]
    
    HexOutput["Hex String<br/>'#RRGGBB'"]
    
    Word --> Hash
    Hash --> Normalize
    Normalize --> HSV
    HSV --> Convert
    Convert --> RGB
    RGB --> Hex
    Hex --> HexOutput
```

**Key Characteristics:**
- **Deterministic:** Same word always produces same color
- **Spread:** 5-bit hash creates 32 distinct hues evenly distributed
- **Saturation/Value:** Fixed at 0.5/1.0 for highlighter-like colors
- **Use cases:** Character color coding in statistics charts and UI providers

**Sources:** [src/utils.ts:399-461]()

### Color Function Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `wordToColor(word, s?, v?)` | String, optional HSV params | `[r, g, b]` | Generate consistent RGB color from text |
| `nPearsonHash(message, n?)` | String, bit depth (default 8) | Number | Hash string to n-bit integer |
| `HSVToRGB(h, s, v)` | HSV values (0-1) | `[r, g, b]` | Convert HSV color space to RGB |
| `rgbToHex(rgb)` | `[r, g, b]` array | String | Convert RGB to hex string `"#RRGGBB"` |

**Sources:** [src/utils.ts:399-461]()

## File System Operations

File system utilities handle platform-specific operations for opening files and converting file contents.

### Cross-Platform File Operations

```mermaid
flowchart TD
    OpenFile["openFile(path)"]
    RevealFile["revealFile(path)"]
    
    DetectPlatform{"Detect<br/>process.platform"}
    
    Darwin["macOS<br/>cmd: 'open'"]
    Win32["Windows<br/>cmd: ''"]
    Linux["Linux<br/>cmd: 'xdg-open'"]
    
    DarwinReveal["macOS<br/>'open -R path'"]
    Win32Reveal["Windows<br/>'explorer.exe /select,path'"]
    LinuxReveal["Linux<br/>'open dir'"]
    
    ExecOpen["child_process.exec<br/>Open file in default app"]
    ExecReveal["child_process.exec<br/>Show file in explorer"]
    
    OpenFile --> DetectPlatform
    RevealFile --> DetectPlatform
    
    DetectPlatform -->|darwin| Darwin
    DetectPlatform -->|win32| Win32
    DetectPlatform -->|other| Linux
    
    DetectPlatform -->|darwin| DarwinReveal
    DetectPlatform -->|win32| Win32Reveal
    DetectPlatform -->|other| LinuxReveal
    
    Darwin --> ExecOpen
    Win32 --> ExecOpen
    Linux --> ExecOpen
    
    DarwinReveal --> ExecReveal
    Win32Reveal --> ExecReveal
    LinuxReveal --> ExecReveal
```

**File Utility Functions:**

| Function | Purpose | Platform Behavior |
|----------|---------|-------------------|
| `openFile(path)` | Opens file in default application | macOS: `open`, Windows: direct exec, Linux: `xdg-open` |
| `revealFile(path)` | Shows file in file explorer | macOS: `open -R`, Windows: `explorer.exe /select`, Linux: opens parent directory |
| `fileToBase64(fspath)` | Converts file to base64 string | Uses `fs.readFileSync()`, platform-independent |

**Sources:** [src/utils.ts:344-377]()

## VS Code Integration Utilities

These utilities facilitate integration with VS Code's extension API, webview system, and package management.

### VS Code Utility Functions

```mermaid
graph TB
    subgraph "Extension Information"
        getPackageInfo["getPackageInfo()"]
        PackageJSON["Extension Package JSON<br/>name, version, aiKey"]
        getPackageInfo --> PackageJSON
    end
    
    subgraph "Asset Path Resolution"
        assetsPath["assetsPath()"]
        DirName["__dirname<br/>Current module directory"]
        assetsPath --> DirName
        
        getAssetsUri["getAssetsUri(iconName)"]
        AssetFile["vscode.Uri for SVG asset"]
        getAssetsUri --> AssetFile
    end
    
    subgraph "Webview URI Conversion"
        resolveAsUri["resolveAsUri(panel, ...paths)"]
        JoinPath["path.join(extensionPath, ...paths)"]
        WebviewUri["panel.webview.asWebviewUri()"]
        resolveAsUri --> JoinPath
        JoinPath --> WebviewUri
    end
    
    ExtensionAPI["vscode.extensions.getExtension()"]
    ExtensionAPI --> getPackageInfo
```

**Function Details:**

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `getPackageInfo()` | `IPackageInfo` or `null` | Retrieves extension metadata (name, version, AI key) |
| `assetsPath()` | `string` | Returns path to assets directory |
| `getAssetsUri(iconName)` | `vscode.Uri` | Generates URI for SVG asset file |
| `resolveAsUri(panel, ...paths)` | `string` | Converts file path to webview-compatible URI string |

**Sources:** [src/utils.ts:379-445]()

## Data Manipulation Utilities

General-purpose data manipulation functions used across the extension.

### Data Utility Reference

| Function | Input | Output | Description |
|----------|-------|--------|-------------|
| `last(array)` | `any[]` | `any` | Returns last element of array |
| `median(values)` | `number[]` | `number` | Calculates median value, returns 0 for empty arrays |
| `mapToObject(map)` | `Map` | `Object` | Converts ES6 Map to plain JavaScript object |

**Median Implementation:**
- Sorts array numerically
- For odd-length arrays: returns middle element
- For even-length arrays: returns average of two middle elements
- Empty array handling: returns 0

**Sources:** [src/utils.ts:344-470]()

## Import and Export Patterns

The `utils.ts` module is designed for widespread use across the extension. It imports minimal dependencies and exports all functions individually.

### Module Dependencies

```mermaid
graph TD
    Utils["utils.ts"]
    
    VSCode["vscode API"]
    Parser["afterwriting-parser"]
    Previews["providers/Preview"]
    SceneNumbering["scenenumbering"]
    Path["path (Node.js)"]
    FS["fs (Node.js)"]
    Telemetry["telemetry"]
    Extension["extension<br/>(FountainStructureProperties type)"]
    
    Utils --> VSCode
    Utils --> Parser
    Utils --> Previews
    Utils --> SceneNumbering
    Utils --> Path
    Utils --> FS
    Utils --> Telemetry
    Utils --> Extension
```

**Sources:** [src/utils.ts:1-8]()

### Usage Pattern

Utilities are imported as named exports throughout the codebase:

```typescript
import * as utils from "./utils";

// Document utilities
const uri = utils.getActiveFountainDocument();
const editor = utils.getEditor(uri);

// Text processing
const cleanName = utils.trimCharacterExtension("JOHN (V.O.)");

// Time formatting
const duration = utils.secondsToString(125);

// Color generation
const rgb = utils.wordToColor("JOHN");
const hex = utils.rgbToHex(rgb);
```

This centralized utility module pattern ensures consistent behavior across all extension components and simplifies maintenance of commonly-used functions.

**Sources:** [src/utils.ts:1-470]()

---

