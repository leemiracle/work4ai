<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 6 Evaluation System · fetched 2026-11-16 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/evals/runner.py](backend/evals/runner.py)
- [backend/routes/evals.py](backend/routes/evals.py)
- [frontend/src/components/evals/AllEvalsPage.tsx](frontend/src/components/evals/AllEvalsPage.tsx)
- [frontend/src/components/evals/BestOfNEvalsPage.tsx](frontend/src/components/evals/BestOfNEvalsPage.tsx)
- [frontend/src/components/evals/EvalNavigation.tsx](frontend/src/components/evals/EvalNavigation.tsx)
- [frontend/src/components/evals/InputFileSelector.tsx](frontend/src/components/evals/InputFileSelector.tsx)
- [frontend/src/components/evals/PairwiseEvalsPage.tsx](frontend/src/components/evals/PairwiseEvalsPage.tsx)
- [frontend/src/components/evals/RunEvalsPage.tsx](frontend/src/components/evals/RunEvalsPage.tsx)
- [frontend/src/main.tsx](frontend/src/main.tsx)

</details>



The Evaluation System provides a framework for assessing and comparing the performance of different AI models in generating code from screenshots. It allows users to run evaluations on a set of test images using various AI models and technology stacks, and then compare the results to determine which model produces the best code for specific UI implementations.

For information about how the LLM services are integrated in the backend, see [LLM Integration](#4.1).

## System Architecture

The Evaluation System consists of several core components that work together to run evaluations, generate code, and facilitate comparison of results across different models. The system is organized into three main subsystems:

1. **Execution System**: Run batch evaluations across multiple models and inputs
2. **Storage System**: Organize evaluation inputs and outputs in the filesystem
3. **Comparison System**: View and compare results through specialized UI pages

### Evaluation System Overview Diagram

```mermaid
graph TB
    subgraph "Frontend Pages"
        AllEvalsPage["AllEvalsPage<br/>Dashboard Hub"]
        RunEvalsPage["RunEvalsPage<br/>Execute Evaluations"]
        PairwiseEvalsPage["PairwiseEvalsPage<br/>Compare 2 Models"]
        BestOfNEvalsPage["BestOfNEvalsPage<br/>Compare N Models"]
        InputFileSelector["InputFileSelector<br/>File Selection"]
    end
    
    subgraph "Backend Routes"
        RunEvalsAPI["/run_evals<br/>POST endpoint"]
        ModelsAPI["/models<br/>GET models/stacks"]
        InputFilesAPI["/eval_input_files<br/>GET input files"]
        PairwiseAPI["/pairwise-evals<br/>GET comparison data"]
        BestOfNAPI["/best-of-n-evals<br/>GET comparison data"]
        OutputFoldersAPI["/output_folders<br/>GET result folders"]
    end
    
    subgraph "Core Logic"
        RunImageEvals["run_image_evals()<br/>Async task executor"]
        GenerateCodeForImage["generate_code_for_image()<br/>LLM call wrapper"]
        ImageToDataUrl["image_to_data_url()<br/>Convert images"]
    end
    
    subgraph "Storage"
        InputsDir["evals_data/inputs/<br/>Test images"]
        OutputsDir["evals_data/outputs/<br/>Generated HTML"]
        ResultsDir["evals_data/results/<br/>Organized by date/model"]
    end
    
    AllEvalsPage -->|"Navigate to"| RunEvalsPage
    AllEvalsPage -->|"Navigate to"| PairwiseEvalsPage
    AllEvalsPage -->|"Navigate to"| BestOfNEvalsPage
    
    RunEvalsPage --> ModelsAPI
    RunEvalsPage --> InputFilesAPI
    RunEvalsPage --> RunEvalsAPI
    RunEvalsPage --> InputFileSelector
    
    PairwiseEvalsPage --> OutputFoldersAPI
    PairwiseEvalsPage --> PairwiseAPI
    
    BestOfNEvalsPage --> OutputFoldersAPI
    BestOfNEvalsPage --> BestOfNAPI
    
    RunEvalsAPI --> RunImageEvals
    RunImageEvals --> GenerateCodeForImage
    RunImageEvals --> ImageToDataUrl
    
    InputFilesAPI --> InputsDir
    RunImageEvals --> InputsDir
    RunImageEvals --> OutputsDir
    
    PairwiseAPI --> InputsDir
    PairwiseAPI --> ResultsDir
    BestOfNAPI --> InputsDir
    BestOfNAPI --> ResultsDir
    OutputFoldersAPI --> ResultsDir
```

Sources: [frontend/src/components/evals/AllEvalsPage.tsx](), [frontend/src/components/evals/RunEvalsPage.tsx](), [frontend/src/components/evals/BestOfNEvalsPage.tsx](), [frontend/src/components/evals/PairwiseEvalsPage.tsx](), [backend/routes/evals.py](), [backend/evals/runner.py]()

## Frontend Components

The frontend provides a comprehensive UI for the Evaluation System through multiple specialized pages, each serving a distinct purpose in the evaluation workflow.

### AllEvalsPage - Dashboard Hub

The `AllEvalsPage` serves as the central navigation hub for all evaluation functionality. It provides links to:

- **Run Evals**: Generate evaluations for multiple models
- **Pairwise Comparison**: Compare outputs from two different models
- **Best of N**: Compare multiple model outputs side by side
- **Single Model Eval**: Score outputs from a single model

Sources: [frontend/src/components/evals/AllEvalsPage.tsx:1-66]()

### RunEvalsPage - Execution Interface

The `RunEvalsPage` component provides the interface for executing batch evaluations. Key features include:

| Feature | Implementation |
|---------|---------------|
| Model Selection | Multi-select list with checkboxes, supports select all/clear |
| Stack Selection | Dropdown menu populated from backend |
| Input File Selection | `InputFileSelector` component with collapsible file list |
| Configuration Summary | Header displaying selected models, stack, and file count |
| Path Display | Expandable section showing input/output directory paths |
| Execution Status | Real-time status via document title updates |

**State Management:**

```mermaid
stateDiagram-v2
    [*] --> Loading: Page Load
    Loading --> Ready: Models/Stacks Fetched
    Ready --> Running: User Clicks "Run Evals"
    Running --> Complete: All Tasks Finished
    Running --> Error: Task Failure
    Complete --> Ready: User Can Run Again
    Error --> Ready: User Can Retry
```

The component fetches available models and stacks via `GET /models`, displays them in a user-friendly interface, and sends evaluation requests via `POST /run_evals` with the payload: `{models: string[], stack: Stack, files: string[]}`.

Sources: [frontend/src/components/evals/RunEvalsPage.tsx:1-260]()

### InputFileSelector - File Selection Component

The `InputFileSelector` is a reusable component that provides file selection functionality:

- Fetches available input files via `GET /eval_input_files`
- Displays files in a collapsible list with checkboxes
- Defaults to selecting all files on load
- Provides "Select All" and "Clear All" shortcuts
- Calls parent callback with selected file paths on change

Sources: [frontend/src/components/evals/InputFileSelector.tsx:1-150]()

### BestOfNEvalsPage - Multi-Model Comparison

The `BestOfNEvalsPage` provides sophisticated comparison functionality for N models simultaneously. Key features:

**Configuration Phase:**

- Dynamic folder input fields (add/remove models dynamically)
- Dropdown selectors populated from `GET /output_folders`
- Folder list sorted by modification time (most recent first)
- Validation to ensure all folders are selected before loading

**Comparison Phase:**

```mermaid
graph LR
    subgraph "Display Layout"
        RefImage["Reference Image<br/>Fixed Left Panel<br/>380px width"]
        TabbedOutput["Tabbed Model Display<br/>Current model only<br/>Synchronized scrolling"]
    end
    
    subgraph "Navigation Controls"
        CompNav["Comparison Navigation<br/>↑↓ Previous/Next"]
        ModelNav["Model Navigation<br/>←→ Switch tabs"]
        VoteButtons["Vote Buttons<br/>1-9 keyboard shortcuts"]
        Filter["Winner Filter<br/>All/Model wins/Ties"]
    end
    
    subgraph "Statistics"
        Progress["Progress Bar<br/>Completion %"]
        Results["Results Table<br/>Wins & percentages"]
        CSV["CSV Export<br/>Copy to clipboard"]
    end
    
    RefImage --> CompNav
    TabbedOutput --> ModelNav
    TabbedOutput --> VoteButtons
    VoteButtons --> Results
    Results --> CSV
```

**Voting System:**

The page implements a comprehensive voting mechanism with keyboard shortcuts:

| Key | Action |
|-----|--------|
| `1`-`9` | Vote for model N |
| `Shift+1`-`Shift+9` | Switch to model N tab |
| `T` | Vote for tie |
| `↑` | Previous comparison |
| `↓` | Next comparison |
| `←` | Previous model tab |
| `→` | Next model tab |
| `Tab` | Cycle through model tabs |

**Statistics Calculation:**

The page tracks outcomes for each comparison and calculates:
- Win count and percentage for each model
- Tie count and percentage
- Progress bar showing completion percentage
- Real-time updates as votes are cast

**Synchronized Scrolling:**

The implementation synchronizes scroll positions across all model iframes using `iframeRefs` and scroll event listeners. When one iframe scrolls, all others follow, enabling easy comparison of corresponding sections.

Sources: [frontend/src/components/evals/BestOfNEvalsPage.tsx:1-933]()

### PairwiseEvalsPage - Two-Model Comparison

The `PairwiseEvalsPage` provides side-by-side comparison of two models:

- Split-screen layout with left/right panels
- Reference image displayed above comparisons
- Vote buttons for "Left Wins", "Right Wins", "Tie"
- Full-screen modal view for detailed inspection
- Real-time statistics showing win percentages

The page loads comparison data via `GET /pairwise-evals?folder1=X&folder2=Y` and displays each comparison with voting controls.

Sources: [frontend/src/components/evals/PairwiseEvalsPage.tsx:1-227]()

### EvalNavigation - Shared Navigation

The `EvalNavigation` component provides consistent navigation across all evaluation pages:

- Links to: Evals Home, Run, Pairwise, Best of N, Single
- "Back to app" link to return to main application
- Shared header styling for consistent UX

Sources: [frontend/src/components/evals/EvalNavigation.tsx:1-55]()

## Backend Components

### API Endpoints

The Evaluation System provides several API endpoints for running evaluations and comparing results:

| Endpoint | Method | Purpose | Request/Response |
|----------|--------|---------|-----------------|
| `/run_evals` | POST | Execute evaluations on selected models | **Request:** `RunEvalsRequest {models: List[str], stack: Stack, files: List[str]}` <br> **Response:** `List[str]` (output filenames) |
| `/models` | GET | Get available models and stacks | **Response:** `{"models": List[str], "stacks": List[str]}` |
| `/eval_input_files` | GET | List all input files for evaluation | **Response:** `List[InputFile {name: str, path: str}]` |
| `/evals` | GET | View results from a single model | **Query:** `folder: str` <br> **Response:** `List[Eval {input: str, outputs: List[str]}]` |
| `/pairwise-evals` | GET | Compare two models side-by-side | **Query:** `folder1: str, folder2: str` <br> **Response:** `PairwiseEvalResponse {evals: List[Eval], folder1_name: str, folder2_name: str}` |
| `/best-of-n-evals` | GET | Compare N models simultaneously | **Query:** `folder1: str, folder2: str, folder3: str, ...` <br> **Response:** `BestOfNEvalsResponse {evals: List[Eval], folder_names: List[str]}` |
| `/output_folders` | GET | List all result folders sorted by date | **Response:** `List[OutputFolder {name: str, path: str, modified_time: float}]` |

**Data Models:**

```mermaid
classDiagram
    class Eval {
        +string input
        +List~string~ outputs
    }
    
    class InputFile {
        +string name
        +string path
    }
    
    class OutputFolder {
        +string name
        +string path
        +float modified_time
    }
    
    class RunEvalsRequest {
        +List~string~ models
        +Stack stack
        +List~string~ files
    }
    
    class PairwiseEvalResponse {
        +List~Eval~ evals
        +string folder1_name
        +string folder2_name
    }
    
    class BestOfNEvalsResponse {
        +List~Eval~ evals
        +List~string~ folder_names
    }
```

Sources: [backend/routes/evals.py:19-326]()

### Evaluation Runner

The core of the evaluation system is the `run_image_evals()` function in [backend/evals/runner.py](), which orchestrates parallel code generation across multiple images and models.

**Execution Flow:**

```mermaid
sequenceDiagram
    participant Client as "RunEvalsPage"
    participant API as "POST /run_evals"
    participant Runner as "run_image_evals()"
    participant TaskPool as "asyncio.as_completed()"
    participant GenCode as "generate_code_and_time()"
    participant Core as "generate_code_for_image()"
    participant LLM as "LLM Provider"
    participant FS as "File System"
    
    Client->>API: {models: [...], stack, files: [...]}
    
    loop For each model
        API->>Runner: run_image_evals(model, stack, files)
        
        Runner->>FS: Create output subfolder<br/>{date}_{model}_{stack}
        
        loop For each input file
            Runner->>Runner: Convert to data URL
            loop N times (variants)
                Runner->>TaskPool: Add generate_code_and_time() task
            end
        end
        
        Runner->>TaskPool: asyncio.as_completed(tasks)
        
        loop As tasks complete
            TaskPool->>GenCode: await task
            GenCode->>Core: generate_code_for_image()
            Core->>LLM: Stream code generation
            LLM-->>Core: Generated code
            Core-->>GenCode: code, duration
            GenCode->>FS: Write {filename}_{variant}.html
            GenCode->>Runner: Success/Error status
        end
        
        Runner->>FS: Write generation_times.txt
        Runner->>FS: Write failed_tasks.txt (if any)
        Runner-->>API: List of output files
    end
    
    API-->>Client: All output files
```

**Key Implementation Details:**

1. **Parallel Execution:** The function creates a list of coroutines using `generate_code_and_time()` for each image/variant combination, then processes them concurrently via `asyncio.as_completed()`.

2. **Task Structure:** Each task is represented by `generate_code_and_time()` which wraps `generate_code_for_image()` with timing instrumentation and error handling. It returns: `(filename, attempt_idx, content, duration, error)`.

3. **Output Organization:** Results are written to `{date}_{model}_{stack}/` with filenames like `{input_base}_{variant}.html`.

4. **Error Handling:** Failed tasks are logged to `failed_tasks.txt` with details about which input/attempt failed and why.

5. **Timing Data:** Successful generations are logged to `generation_times.txt` with per-file timing information.

Sources: [backend/evals/runner.py:13-188]()

### Code Generation

The code generation for evaluations uses `generate_code_for_image()` in [backend/evals/core.py](), which is a simplified version of the main application's generation pipeline:

```mermaid
graph LR
    subgraph "generate_code_for_image()"
        Input["image_url<br/>stack<br/>model"]
        CreatePrompt["create_prompt()<br/>Assemble system prompt"]
        AssembleParams["Assemble params dict:<br/>- prompt<br/>- image_url<br/>- stack"]
        StreamResponse["stream_*_response()<br/>OpenAI/Claude/Gemini"]
        CollectChunks["Collect streamed chunks<br/>into full_code"]
        Output["Return full_code"]
    end
    
    Input --> CreatePrompt
    CreatePrompt --> AssembleParams
    AssembleParams --> StreamResponse
    StreamResponse --> CollectChunks
    CollectChunks --> Output
```

Unlike the WebSocket-based streaming in the main application, this implementation collects all streamed chunks into a single string before returning. This batch processing approach is simpler and more suitable for evaluation scenarios where real-time updates are not required.

Sources: [backend/evals/core.py:13-66]()

### Code Generation

The code generation process for evaluations uses the same underlying mechanisms as the main application, but in a batch processing mode:

1. Each image is converted to a data URL
2. A prompt is created based on the image and selected stack
3. The appropriate AI model (OpenAI, Claude, or Gemini) is called to generate code
4. The generated code is saved to an output file

The code generator is a lightweight version of the main application's code generation system, with the streaming functionality removed for batch processing.

Sources: [backend/evals/core.py:13-66]()

## Evaluation File Structure

The Evaluation System uses a specific directory structure for organizing inputs and outputs. The base directory is configured via `EVALS_DIR` in [backend/evals/config.py]().

```
backend/evals_data/
├── inputs/                                    # Test screenshots (PNG only)
│   ├── screenshot1.png
│   ├── screenshot2.png
│   └── ...
│
├── outputs/                                   # Raw generation output (temporary)
│   ├── {date}_{model}_{stack}/               # Date_Model_Stack format
│   │   ├── {filename}_0.html                 # Format: inputname_variant.html
│   │   ├── {filename}_1.html
│   │   ├── generation_times.txt              # Timing data per file
│   │   ├── failed_tasks.txt                  # Error log (if any failures)
│   │   └── ...
│   └── ...
│
└── results/                                   # Organized results for comparison
    ├── {date}_{model}_{stack}/               # Same naming convention
    │   ├── {filename}_0.html
    │   ├── {filename}_1.html
    │   └── ...
    └── ...
```

**Directory Usage:**

| Directory | Purpose | Used By |
|-----------|---------|---------|
| `inputs/` | Stores test screenshots for evaluation | `run_image_evals()`, `/eval_input_files` endpoint |
| `outputs/` | Temporary storage for generated HTML during execution | `run_image_evals()` writes here |
| `results/` | Organized results for comparison tools | `/pairwise-evals`, `/best-of-n-evals`, `/output_folders` endpoints |

**File Naming Convention:**

Output files follow the pattern: `{input_base_name}_{variant_index}.html`

For example, if the input is `dashboard.png` and 2 variants are generated:
- `dashboard_0.html` (first variant)
- `dashboard_1.html` (second variant)

Output folders follow the pattern: `{date}_{model}_{stack}`

For example: `Dec_15_2024_gpt_4o_html_tailwind`

Sources: [backend/evals/runner.py:47-77](), [backend/evals/config.py](), [backend/routes/evals.py:32-43,307-326]()

## Comparison Tools

The Evaluation System provides two specialized comparison interfaces for evaluating model performance: Pairwise and Best-of-N. Both systems use the same underlying data structure (`Eval` objects) but provide different UI/UX optimized for their use cases.

### Pairwise Evaluation

The pairwise evaluation system (`/pairwise-evals` endpoint and `PairwiseEvalsPage`) enables side-by-side comparison of two models.

**Backend Processing:**

```mermaid
graph TD
    API["GET /pairwise-evals?folder1=X&folder2=Y"]
    
    API --> ReadFiles1["Read HTML files from folder1"]
    API --> ReadFiles2["Read HTML files from folder2"]
    
    ReadFiles1 --> ExtractBase1["Extract base names<br/>(remove _N.html suffix)"]
    ReadFiles2 --> ExtractBase2["Extract base names<br/>(remove _N.html suffix)"]
    
    ExtractBase1 --> FindCommon["Find common base names<br/>present in both folders"]
    ExtractBase2 --> FindCommon
    
    FindCommon --> Loop["For each common name"]
    
    Loop --> LoadInput["Load input image<br/>from evals_data/inputs"]
    Loop --> LoadOutput1["Load HTML from folder1"]
    Loop --> LoadOutput2["Load HTML from folder2"]
    
    LoadInput --> CreateEval["Create Eval object:<br/>{input: data_url,<br/>outputs: [html1, html2]}"]
    LoadOutput1 --> CreateEval
    LoadOutput2 --> CreateEval
    
    CreateEval --> Response["Return PairwiseEvalResponse:<br/>{evals, folder1_name, folder2_name}"]
```

**Frontend Display:**

The `PairwiseEvalsPage` displays comparisons with:
- Reference image centered above
- Two iframes side-by-side showing generated HTML
- Vote buttons: "Left Wins", "Tie", "Right Wins"
- Full-screen modal for detailed inspection
- Real-time statistics: win counts and percentages

Sources: [backend/routes/evals.py:104-173](), [frontend/src/components/evals/PairwiseEvalsPage.tsx:1-227]()

### Best-of-N Evaluation

The Best-of-N evaluation system extends comparison to N models simultaneously, providing a more comprehensive evaluation interface.

**Backend Processing:**

```mermaid
graph TD
    API["GET /best-of-n-evals?folder1=X&folder2=Y&folder3=Z..."]
    
    API --> ParseFolders["Parse query params:<br/>Extract all folderN paths"]
    ParseFolders --> ValidateFolders["Validate all folders exist"]
    
    ValidateFolders --> ReadAllFiles["Read HTML files<br/>from all folders"]
    
    ReadAllFiles --> ExtractFirstSet["Get base names<br/>from first folder"]
    
    ExtractFirstSet --> CheckIntersection["Check if each base name<br/>exists in ALL folders"]
    
    CheckIntersection --> CommonNames["Set of common<br/>base names"]
    
    CommonNames --> Loop["For each common name"]
    
    Loop --> LoadInput["Load input image<br/>from evals_data/inputs"]
    Loop --> LoadOutputs["Load HTML content<br/>from each folder"]
    
    LoadInput --> CreateEval["Create Eval object:<br/>{input: data_url,<br/>outputs: [html1, html2, ...htmlN]}"]
    LoadOutputs --> CreateEval
    
    CreateEval --> Response["Return BestOfNEvalsResponse:<br/>{evals, folder_names}"]
```

**Frontend Features:**

The `BestOfNEvalsPage` provides an advanced comparison interface with:

1. **Dynamic Configuration:** Add/remove model folders dynamically
2. **Tabbed Interface:** Display one model at a time with tab navigation
3. **Inline Voting:** Vote buttons integrated into each model tab
4. **Keyboard Navigation:** Comprehensive keyboard shortcuts (see Frontend Components section)
5. **Synchronized Scrolling:** All model outputs scroll together
6. **Winner Filtering:** Filter comparisons by winner (Model X wins, ties, or all)
7. **Real-time Statistics:** Progress bar, win counts, percentages
8. **CSV Export:** Copy results as tab-separated values

**Statistics Calculation:**

The page tracks an `outcomes` array where each index corresponds to a comparison and contains:
- Model index (0 to N-1) indicating winner
- `"tie"` string for tied comparisons
- `null` for unvoted comparisons

Statistics are calculated via `calculateStats()`:

```mermaid
graph LR
    Outcomes["outcomes array"] --> Filter["Filter non-null"]
    Filter --> TotalVotes["totalVotes count"]
    
    Outcomes --> CountWins["For each model:<br/>Count outcomes === modelIndex"]
    CountWins --> Wins["wins per model"]
    
    Wins --> Percentage["Calculate:<br/>(wins / totalVotes) * 100"]
    
    Outcomes --> CountTies["Count outcomes === 'tie'"]
    CountTies --> TieCount["tie count"]
    TieCount --> TiePercentage["(ties / totalVotes) * 100"]
```

Sources: [backend/routes/evals.py:219-295](), [frontend/src/components/evals/BestOfNEvalsPage.tsx:25-933]()

### File Matching Algorithm

Both comparison systems use a common file matching algorithm to associate outputs across folders:

1. **Extract Base Names:** Remove the `_N.html` suffix from filenames to get base names (e.g., `dashboard_0.html` → `dashboard`)
2. **Find Common Set:** Identify base names that exist in all specified folders
3. **Match Input:** For each common base name, locate the corresponding `.png` file in `inputs/`
4. **Load Outputs:** Read HTML content from each folder for that base name
5. **Create Eval Object:** Package input image data URL and output HTML into an `Eval` object

This algorithm ensures that comparisons only include test cases where all models successfully generated output.

Sources: [backend/routes/evals.py:120-165,252-293]()

## Usage Guide

### Running Evaluations

**Step-by-step workflow:**

1. **Prepare Test Data:**
   - Place test screenshots (PNG format) in `backend/evals_data/inputs/`
   - Ensure filenames are descriptive (e.g., `dashboard.png`, `login_form.png`)

2. **Navigate to Run Evals:**
   - Open the application and navigate to `/evals`
   - Click on "Run Evals" from the dashboard

3. **Configure Evaluation:**
   - Select one or more AI models from the model list (supports multi-select)
   - Choose a technology stack from the dropdown (e.g., `html_tailwind`, `react_tailwind`)
   - Select input files using the `InputFileSelector` (defaults to all files)
   - Review the configuration summary showing models, stack, and file count

4. **Execute:**
   - Click "Run Evals" to start batch processing
   - Monitor progress via the document title (updates to "Running Evals..." then "✓ Evals Complete")
   - Evaluations run in parallel for efficiency

5. **Results:**
   - Generated HTML files are saved to `backend/evals_data/outputs/{date}_{model}_{stack}/`
   - Each input generates files named `{input_base}_{variant}.html`
   - Timing data is recorded in `generation_times.txt`
   - Any failures are logged in `failed_tasks.txt`

Sources: [frontend/src/components/evals/RunEvalsPage.tsx:38-72](), [backend/evals/runner.py:41-188]()

### Comparing Results

**Pairwise Comparison Workflow:**

1. Navigate to `/evals/pairwise`
2. Select two output folders from the dropdown (sorted by date, most recent first)
3. Click "Start Comparison"
4. For each comparison:
   - View reference image at top
   - Compare left and right outputs side-by-side
   - Click "Left Wins", "Tie", or "Right Wins"
   - Use "Full Screen" button for detailed inspection
5. Review statistics at the top showing win percentages

**Best-of-N Comparison Workflow:**

1. Navigate to `/evals/best-of-n`
2. Add folder inputs for each model you want to compare (minimum 2)
3. Select folders from dropdown menus
4. Click "Start Comparison"
5. For each comparison:
   - Reference image fixed on left
   - Current model output on right (tabbed interface)
   - Switch models using tabs or arrow keys
   - Vote using number keys or vote buttons
   - Use `T` key for ties
6. Filter comparisons by winner using dropdown
7. Review real-time statistics and export to CSV

**Keyboard Shortcuts (Best-of-N):**

| Shortcut | Action |
|----------|--------|
| `↑` / `↓` | Navigate between comparisons |
| `←` / `→` | Switch between model tabs |
| `1` - `9` | Vote for model N (where N is the model index) |
| `Shift+1` - `Shift+9` | Switch to model N tab |
| `T` | Vote for tie |
| `Tab` | Cycle through model tabs |

Sources: [frontend/src/components/evals/PairwiseEvalsPage.tsx:50-88](), [frontend/src/components/evals/BestOfNEvalsPage.tsx:182-239]()

### Best Practices

1. **Test Image Selection:** Choose diverse screenshots representing different UI patterns and complexity levels
2. **Model Selection:** Run evaluations on multiple models to compare capabilities
3. **Stack Consistency:** Use the same stack for all models when comparing to ensure fair comparison
4. **File Organization:** Regularly move completed evaluation results from `outputs/` to `results/` for better organization
5. **CSV Export:** Use the CSV export feature in Best-of-N comparisons to track results over time

Sources: [frontend/src/components/evals/BestOfNEvalsPage.tsx:320-345]()

## Implementation Details

The Evaluation System is implemented using:

- **Frontend**: React components for the user interface
- **Backend**: FastAPI routes for API endpoints
- **Core Logic**: Python modules for running evaluations and generating code
- **File System**: Directory structure for organizing inputs and outputs

The system is designed to be extensible, allowing for the addition of new models and stacks as needed, and provides a robust framework for evaluating the performance of different AI models in code generation tasks.

Sources: [backend/routes/evals.py](), [backend/evals/runner.py](), [frontend/src/components/evals/RunEvalsPage.tsx]()

---

