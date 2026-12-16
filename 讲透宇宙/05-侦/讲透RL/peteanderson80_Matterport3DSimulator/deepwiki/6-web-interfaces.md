<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 6 Web Interfaces · fetched 2026-11-13 -->

# Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.gitignore](web/.gitignore)
- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)

</details>



The Matterport3D Simulator includes a suite of web-based visualization tools and interfaces that enable viewing navigation trajectories and collecting human annotations. This document provides an overview of these web interfaces, their technical implementation, and usage instructions. For information about the Python integration with the simulator, see [Python Integration](#3).

## Architecture Overview

The web interfaces consist of two main components:
1. **Trajectory Visualization** - For viewing and saving first-person trajectories
2. **Amazon Mechanical Turk (AMT) Interfaces** - For collecting and evaluating navigation instructions

```mermaid
graph TD
    subgraph "Web Interface Components"
        WebApp["Web Applications"]
        ThreeJS["three.js Rendering"]
        TweenJS["tween.js Animation"]
        GulpBuild["Gulp Build System"]
        
        WebApp --> TrajVis["Trajectory Visualization"]
        WebApp --> AMTInt["AMT Interfaces"]
        
        TrajVis --> ThreeJS
        AMTInt --> ThreeJS
        TrajVis --> TweenJS
        AMTInt --> TweenJS
    end
    
    subgraph "Data Sources"
        MP3D["Matterport3D Data"]
        ConnData["Connectivity Graphs"]
        R2RData["R2R Task Data"]
    end
    
    subgraph "Output"
        Vid["Video Export"]
        NavInstr["Navigation Instructions"]
        HumanTraj["Human Trajectories"]
    end
    
    MP3D --> ThreeJS
    ConnData --> WebApp
    R2RData --> TrajVis
    R2RData --> AMTInt
    
    TrajVis --> Vid
    AMTInt --> NavInstr
    AMTInt --> HumanTraj
    
    GulpBuild --> WebApp
```

Sources: [web/README.md:1-8](), [web/package.json:4-5]()

## Technical Implementation

The web interfaces are implemented using:

- **JavaScript** as the primary programming language
- **three.js** - A JavaScript library that abstracts WebGL for 3D rendering
- **tween.js** - A library for smooth animations and transitions
- **Gulp** - A task runner for Node.js used for development workflow and deployment

### Build System

The project uses Gulp to:
1. Spin up a local development server
2. Optimize and minify JavaScript for deployment
3. Process CSS and other assets

```mermaid
flowchart LR
    subgraph "Development Process"
        DevFiles["Source Files\n(JS, HTML, CSS)"]
        GulpTasks["Gulp Tasks"]
        BrowserSync["Browser Sync\nLocal Server"]
        MinifiedOutput["Optimized Output\n(main.min.js)"]
    end
    
    subgraph "Deployment"
        AMTDeployment["AMT HIT Deployment"]
    end
    
    DevFiles --> GulpTasks
    GulpTasks -- "gulp" --> BrowserSync
    GulpTasks -- "gulp build" --> MinifiedOutput
    MinifiedOutput --> AMTDeployment
```

Sources: [web/README.md:7-9](), [web/package.json:15-22]()

## Setup and Configuration

### Prerequisites

- Node.js ≥ 6.0.0
- Matterport data (installed as described in the main README)

### Installation Steps

1. Install Node.js dependencies:
```
npm install
```

2. Set up symlinks to data sources (from the app directory):
```
cd app
ln -s ../../tasks/R2R/data/ R2Rdata
ln -s ../../connectivity connectivity
ln -s ../../data data
```

3. Download the R2R trajectory data:
```
./tasks/R2R/data/download.sh
```

4. Start the development server:
```
gulp
```

Sources: [web/README.md:9-31](), [web/.gitignore:1-5]()

## Trajectory Visualization

The trajectory visualization interface (`trajectory.html`) allows users to view first-person trajectories and download them as videos.

### Key Features

- Loading trajectory files in the leaderboard submission format
- Playback of trajectory visualizations
- Video export (.webm format)
- Configurable camera parameters (width, height, field of view)
- Navigation between different trajectories in the loaded file

```mermaid
sequenceDiagram
    participant User
    participant UI as "Trajectory UI"
    participant Renderer as "three.js Renderer"
    participant FileSystem as "File System"
    
    User->>UI: Select trajectory file
    UI->>FileSystem: Load JSON data
    FileSystem-->>UI: Return trajectory data
    
    User->>UI: Set index and camera params
    User->>UI: Click "Play"
    
    UI->>Renderer: Initialize scene
    UI->>Renderer: Set up camera parameters
    
    loop For each step in trajectory
        UI->>Renderer: Update viewpoint position
        UI->>Renderer: Update camera orientation
        Renderer-->>UI: Render frame
        UI-->>User: Display frame
    end
    
    opt Download Video
        User->>UI: Click "Download video"
        UI->>Renderer: Record frames
        UI->>FileSystem: Create .webm file
        FileSystem-->>User: Download video
    end
```

Sources: [web/README.md:33-41]()

## Amazon Mechanical Turk Interfaces

The AMT interfaces were developed to collect navigation instructions and evaluate human navigation performance.

### Instruction Collection Interface

The `collect-hit.html` interface is used for collecting navigation instructions:

- Shows workers a predefined navigation trajectory
- Workers can only move along the trajectory (flythrough or step-by-step)
- Workers annotate the trajectory with natural language navigation instructions
- Data is loaded from the file `sample_room_paths.json`
- Instructions are collected in a textarea with ID `tag1`

### Navigation Evaluation Interface

The `eval-hit.html` interface is used for benchmarking human performance:

- Positions workers in an environment with a navigation instruction
- Workers can navigate freely in the environment
- Workers submit when they believe they've reached the goal location
- Navigation instructions are loaded from `R2R_test.json`
- Navigation trajectories are recorded as comma-separated tuples of (viewpointID, heading_degrees, elevation_degrees)

```mermaid
graph TD
    subgraph "AMT Data Collection"
        CollectHIT["collect-hit.html"]
        PathData["sample_room_paths.json"]
        Instructions["Navigation Instructions\n(tag1 textarea)"]
        
        PathData --> CollectHIT
        CollectHIT --> Instructions
    end
    
    subgraph "AMT Evaluation"
        EvalHIT["eval-hit.html"]
        TestData["R2R_test.json"]
        Trajectories["Human Trajectories\n(traj hidden input)"]
        
        TestData --> EvalHIT
        EvalHIT --> Trajectories
    end
    
    subgraph "Matterport Data"
        Skyboxes["Skybox Images"]
        ConnGraphs["Connectivity Graphs"]
    end
    
    Skyboxes --> CollectHIT
    Skyboxes --> EvalHIT
    ConnGraphs --> CollectHIT
    ConnGraphs --> EvalHIT
```

Sources: [web/README.md:43-54]()

## Integration with AMT

To integrate these interfaces with Amazon Mechanical Turk for actual data collection:

1. Generate optimized JavaScript with `gulp build`, which creates `main.min.js` in the `dist` directory
2. Host the following files on a public web server:
   - Minified JavaScript files
   - Downsized Matterport skybox images (recommended at 50% or smaller)
   - Connectivity graphs
   - Task-specific data files (`sample_room_paths.json` or `R2R_test.json`)
3. Modify the HTML templates:
   - Update HIT instructions
   - Replace local URLs with publicly hosted asset URLs
   - Replace URL parameters with AMT parameters (e.g., `var ix = ${ix}` instead of `var ix = location.search.split('ix=')[1];`)
4. Create AMT HITs using the modified templates

### Data Collection Flow

```mermaid
flowchart TB
    subgraph "Development"
        DevFiles["HTML/JS Source Files"]
        GulpBuild["gulp build"]
        MinifiedJS["main.min.js (dist/)"]
    end
    
    subgraph "Deployment"
        WebHost["Public Web Server"]
        Assets["Skyboxes, Connectivity\nData Files"]
        ModifiedTemplates["Modified HTML\nTemplates"]
    end
    
    subgraph "AMT Platform"
        AMTBatch["AMT HIT Batch"]
        Workers["AMT Workers"]
        Results["Collected Data\n(Instructions or Trajectories)"]
    end
    
    DevFiles --> GulpBuild
    GulpBuild --> MinifiedJS
    MinifiedJS --> WebHost
    Assets --> WebHost
    WebHost --> ModifiedTemplates
    ModifiedTemplates --> AMTBatch
    AMTBatch --> Workers
    Workers --> Results
```

Sources: [web/README.md:55-67]()

## Technical Details

The web interfaces require specific data folder structure and symlinks to work properly. The interface code expects to find:

- `R2Rdata` directory containing R2R task data
- `connectivity` directory containing JSON connectivity graphs
- `data` directory containing Matterport skybox images

All of these are set up as symlinks during the installation process.

| Interface | Primary Purpose | Input Data | Output Data |
|-----------|----------------|------------|-------------|
| trajectory.html | Trajectory visualization | Trajectory JSON files | .webm videos |
| collect-hit.html | Instruction collection | sample_room_paths.json | Natural language instructions |
| eval-hit.html | Human evaluation | R2R_test.json | Human navigation trajectories |

Sources: [web/README.md:14-19](), [web/.gitignore:3-5]()

---

