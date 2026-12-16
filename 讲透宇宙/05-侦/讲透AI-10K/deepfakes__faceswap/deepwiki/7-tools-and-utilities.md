<!-- source: DeepWiki mcp.deepwiki.com · repo deepfakes/faceswap · page 7 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/es/LC_MESSAGES/tools.mask.cli.mo](locales/es/LC_MESSAGES/tools.mask.cli.mo)
- [locales/es/LC_MESSAGES/tools.mask.cli.po](locales/es/LC_MESSAGES/tools.mask.cli.po)
- [locales/kr/LC_MESSAGES/tools.mask.cli.mo](locales/kr/LC_MESSAGES/tools.mask.cli.mo)
- [locales/kr/LC_MESSAGES/tools.mask.cli.po](locales/kr/LC_MESSAGES/tools.mask.cli.po)
- [locales/ru/LC_MESSAGES/tools.mask.cli.mo](locales/ru/LC_MESSAGES/tools.mask.cli.mo)
- [locales/ru/LC_MESSAGES/tools.mask.cli.po](locales/ru/LC_MESSAGES/tools.mask.cli.po)
- [locales/tools.mask.cli.pot](locales/tools.mask.cli.pot)
- [tools/alignments/alignments.py](tools/alignments/alignments.py)
- [tools/alignments/jobs.py](tools/alignments/jobs.py)
- [tools/alignments/jobs_faces.py](tools/alignments/jobs_faces.py)
- [tools/alignments/jobs_frames.py](tools/alignments/jobs_frames.py)
- [tools/alignments/media.py](tools/alignments/media.py)
- [tools/manual/detected_faces.py](tools/manual/detected_faces.py)
- [tools/manual/faceviewer/frame.py](tools/manual/faceviewer/frame.py)
- [tools/manual/faceviewer/viewport.py](tools/manual/faceviewer/viewport.py)
- [tools/manual/frameviewer/control.py](tools/manual/frameviewer/control.py)
- [tools/manual/manual.py](tools/manual/manual.py)
- [tools/mask/cli.py](tools/mask/cli.py)
- [tools/mask/mask.py](tools/mask/mask.py)
- [tools/mask/mask_generate.py](tools/mask/mask_generate.py)
- [tools/mask/mask_import.py](tools/mask/mask_import.py)
- [tools/mask/mask_output.py](tools/mask/mask_output.py)
- [tools/model/model.py](tools/model/model.py)
- [tools/preview/preview.py](tools/preview/preview.py)
- [tools/sort/sort_methods.py](tools/sort/sort_methods.py)
- [tools/sort/sort_methods_aligned.py](tools/sort/sort_methods_aligned.py)

</details>



This page documents the various utility tools included in the Faceswap project. These tools extend the core functionality and help with specific tasks like mask generation, alignment editing, and previewing face swaps before conversion. For information about the main Extract-Train-Convert pipeline, see [Core Workflows](#3).

## Overview of Tools

Faceswap includes several specialized utility tools accessible through the command line interface with `python faceswap.py <tool_name>`:

```mermaid
graph TD
    subgraph "Main Tools"
        MaskTool["Mask Tool\nGenerate/manipulate masks"]
        ManualTool["Manual Tool\nEdit alignments visually"]
        AlignmentsTool["Alignments Tool\nManipulate alignments files"]
        PreviewTool["Preview Tool\nPreview face swaps"]
        SortTool["Sort Tool\nSort extracted faces"]
    end
    
    subgraph "Core Components"
        Extract["Extract Process"]
        Train["Train Process"]
        Convert["Convert Process"]
        Alignments["Alignments File"]
        ExtractedFaces["Extracted Faces"]
        Model["Trained Model"]
    end
    
    Extract -->|"Generates"| Alignments
    Extract -->|"Generates"| ExtractedFaces
    Train -->|"Uses"| ExtractedFaces
    Train -->|"Produces"| Model
    Convert -->|"Uses"| Model
    Convert -->|"Uses"| Alignments
    
    MaskTool -->|"Updates"| Alignments
    ManualTool -->|"Updates"| Alignments
    AlignmentsTool -->|"Manipulates"| Alignments
    AlignmentsTool -->|"Can extract"| ExtractedFaces
    PreviewTool -->|"Uses"| Model
    PreviewTool -->|"Uses"| Alignments
    SortTool -->|"Organizes"| ExtractedFaces
```

Sources:
- [tools/mask/mask.py]()
- [tools/manual/manual.py]()
- [tools/alignments/alignments.py]()
- [tools/preview/preview.py]()
- [tools/sort/sort_methods.py]()

## Mask Tool

The Mask Tool allows you to generate, import, export, or preview masks for existing alignments. Masks define the areas of the face that should be swapped during conversion.

### Processing Modes

| Mode | Description |
|------|-------------|
| all | Update the mask for all faces in the alignments file |
| missing | Create masks only where they don't already exist |
| output | Export mask previews for review/editing without updating alignments |
| import | Import externally edited masks into the alignments file |

### Tool Structure and Workflow

```mermaid
graph TD
    subgraph "Mask Tool Components"
        MaskMain["Mask\nMain entry point"]
        MaskProcess["_Mask\nMain processor"]
        MaskGen["MaskGenerator\nGenerate masks"]
        MaskImport["Import\nImport external masks"]
        MaskOutput["Output\nOutput mask previews"]
        Loader["Loader\nLoad frames/faces"]
    end
    
    subgraph "External Components"
        Alignments["Alignments File"]
        MaskPlugin["Mask Plugin\n(bisenet-fp, components, etc.)"]
        InputSource["Input Source\n(frames or faces)"]
        OutputFolder["Output Folder\n(for previews)"]
    end
    
    CLI["Command Line Arguments"] --> MaskMain
    MaskMain --> MaskProcess
    
    InputSource --> Loader
    Loader --> MaskProcess
    
    MaskProcess --> MaskGen
    MaskProcess --> MaskImport
    MaskProcess --> MaskOutput
    
    MaskGen --> MaskPlugin
    MaskPlugin --> MaskGen
    
    MaskGen -->|"Update"| Alignments
    MaskImport -->|"Update"| Alignments
    MaskOutput -->|"Read"| Alignments
    
    MaskOutput -->|"Save to"| OutputFolder
```

Sources:
- [tools/mask/mask.py]()
- [tools/mask/mask_generate.py]()
- [tools/mask/mask_import.py]()
- [tools/mask/mask_output.py]()

### Supported Mask Types

- **bisenet-fp**: Neural network-based mask with refined control over masked areas
- **components**: Creates mask based on landmark positions using a convex hull
- **extended**: Similar to components but extends mask onto the forehead
- **vgg-clear**: Smart segmentation for frontal faces clear of obstructions
- **vgg-obstructed**: Smart segmentation trained to handle facial obstructions
- **unet-dfl**: Community-trained mask for frontal face segmentation
- **custom**: Simple mask for manual editing (fills area with 1s or 0s)

### Basic Usage

```bash
# Generate masks for all faces in alignments
python faceswap.py mask -i /path/to/frames -a /path/to/alignments.fsa -p all -M extended

# Output mask previews without updating alignments
python faceswap.py mask -i /path/to/frames -a /path/to/alignments.fsa -p output -o /path/to/output

# Import custom masks
python faceswap.py mask -i /path/to/frames -a /path/to/alignments.fsa -p import -m /path/to/masks -M custom
```

Sources:
- [tools/mask/cli.py]()
- [tools/mask/mask.py:25-136]()

## Manual Tool

The Manual Tool provides a graphical interface for visually editing alignments. It's useful for correcting misaligned faces, adjusting landmarks, or adding/removing faces.

### Tool Structure

```mermaid
graph TD
    subgraph "Manual Tool Structure"
        Manual["Manual\nMain GUI entry point"]
        DetectedFaces["DetectedFaces\nManage face data"]
        Aligner["Aligner\nExtraction pipeline"]
        FramesLoader["FrameLoader\nLoad images"]
    end
    
    subgraph "Interface Components"
        DisplayFrame["DisplayFrame\nFrame viewer"]
        FacesFrame["FacesFrame\nFaces viewer"]
        Navigation["Navigation\nFrame controls"]
        Viewport["Viewport\nFace display"]
        Editor["Editors\nAlignment tools"]
    end
    
    Manual --> DetectedFaces
    Manual --> Aligner
    Manual --> FramesLoader
    Manual --> DisplayFrame
    Manual --> FacesFrame
    
    DisplayFrame --> Navigation
    DisplayFrame --> Editor
    FacesFrame --> Viewport
    
    DetectedFaces <--> Alignments["Alignments File"]
    FramesLoader <--> InputSource["Input Frames/Video"]
    
    Editor -->|"Modify"| DetectedFaces
    Navigation -->|"Navigate"| FramesLoader
```

Sources:
- [tools/manual/manual.py:52-116]()
- [tools/manual/detected_faces.py:31-194]()
- [tools/manual/faceviewer/frame.py:35-145]()
- [tools/manual/frameviewer/control.py]()

### Interface Layout

The interface is divided into two main sections:
1. **Frame Viewer (top)**: Displays the current frame with detected faces outlined
2. **Face Viewer (bottom)**: Displays the extracted faces for the current frame

### Key Features

- **Face Manipulation**: Move, rotate, resize face boxes
- **Landmark Editing**: Adjust individual landmarks for better alignment
- **Navigation**: Browse through frames with filtering options
- **Mask Visualization**: View and toggle mask overlays
- **Extraction**: Extract faces with current alignments

### Navigation and Shortcuts

| Key | Function |
|-----|----------|
| Z/X | Previous/next frame |
| Space | Play/pause video |
| Home/End | Go to first/last frame |
| F | Cycle through filter modes |
| F1-F5 | Select editing tool (View, Box, Move, Landmarks, Mask) |
| Delete | Remove selected face |
| Ctrl+S | Save alignments |

Sources:
- [tools/manual/manual.py:230-283]()
- [tools/manual/faceviewer/viewport.py]()

## Alignments Tool

The Alignments Tool is a command-line utility for manipulating alignments files, offering various "jobs" to process alignments data.

### Tool Structure

```mermaid
graph TD
    subgraph "Alignments Tool Structure"
        AlignmentsCLI["Alignments\nCommand dispatcher"]
        AlignmentsWork["_Alignments\nJob processor"]
        AlignmentData["AlignmentData\nAlignments handler"]
    end
    
    subgraph "Jobs"
        Check["Check\nVerification jobs"]
        Extract["Extract\nFace extraction"]
        Export["Export\nExport alignments"]
        Sort["Sort\nSort faces"]
        Spatial["Spatial\nApply filtering"]
        FromFaces["FromFaces\nCreate alignments"]
        RemoveFaces["RemoveFaces\nRemove faces"]
        Draw["Draw\nAnnotate frames"]
    end
    
    subgraph "Media Handlers"
        Faces["Faces\nFace file handler"]
        Frames["Frames\nFrame file handler"]
    end
    
    CLI["Command Line Arguments"] --> AlignmentsCLI
    AlignmentsCLI --> AlignmentsWork
    AlignmentsWork --> AlignmentData
    
    AlignmentsWork --> Check
    AlignmentsWork --> Extract
    AlignmentsWork --> Export
    AlignmentsWork --> Sort
    AlignmentsWork --> Spatial
    AlignmentsWork --> FromFaces
    AlignmentsWork --> RemoveFaces
    AlignmentsWork --> Draw
    
    Check --> AlignmentData
    Export --> AlignmentData
    Sort --> AlignmentData
    Spatial --> AlignmentData
    
    FromFaces --> Faces
    RemoveFaces --> Faces
    Extract --> Frames
    Draw --> Frames
```

Sources:
- [tools/alignments/alignments.py:21-269]()
- [tools/alignments/jobs.py]()
- [tools/alignments/jobs_faces.py]()
- [tools/alignments/jobs_frames.py]()
- [tools/alignments/media.py]()

### Available Jobs

| Job | Description |
|-----|-------------|
| check | Perform integrity checks on alignments |
| extract | Extract faces using alignments data |
| export | Export alignments to JSON format |
| from-faces | Create alignments from extracted faces |
| remove-faces | Remove specific faces from alignments |
| sort | Sort face indices by position |
| spatial | Apply spatial-temporal filtering to landmarks |
| draw | Draw alignment annotations on frames |

### Check Options

The `check` job can perform various verification tasks:

| Check | Description |
|-------|-------------|
| no-faces | Find frames with no faces |
| multi-faces | Find frames with multiple faces |
| missing-alignments | Find frames missing from alignments |
| missing-frames | Find alignments missing corresponding frames |

### Basic Usage

```bash
# Check for frames with no faces
python faceswap.py alignments -j check -o console -fr /path/to/frames -a /path/to/alignments.fsa --job-no-faces

# Extract faces using alignments
python faceswap.py alignments -j extract -fr /path/to/frames -a /path/to/alignments.fsa -fc /path/to/output

# Create alignments from faces
python faceswap.py alignments -j from-faces -fc /path/to/faces
```

Sources:
- [tools/alignments/alignments.py:242-306]()
- [tools/alignments/jobs.py:32-141]()

## Preview Tool

The Preview Tool provides a GUI for previewing face swaps and adjusting conversion settings before performing a full conversion.

### Tool Structure

```mermaid
graph TD
    subgraph "Preview Tool Components"
        Preview["Preview\nMain GUI window"]
        Dispatcher["Dispatcher\nEvent handler"]
        Samples["Samples\nSample manager"]
        Patch["Patch\nPatch processor"]
        ConfigTools["ConfigTools\nConfiguration manager"]
    end
    
    subgraph "GUI Elements"
        ImagesCanvas["ImagesCanvas\nPreview display"]
        FacesDisplay["FacesDisplay\nFace storage"]
        OptionsBook["OptionsBook\nSettings panels"]
        ActionFrame["ActionFrame\nAction controls"]
    end
    
    subgraph "Processing Components"
        Predict["Predict\nModel predictor"]
        Converter["Converter\nFace converter"]
    end
    
    Preview --> Dispatcher
    Preview --> Samples
    Preview --> Patch
    Preview --> ConfigTools
    Preview --> ImagesCanvas
    Preview --> OptionsBook
    Preview --> ActionFrame
    
    ImagesCanvas --> FacesDisplay
    
    Samples --> Predict
    Predict --> Samples
    Patch --> Converter
    Converter --> Patch
    
    Dispatcher -->|"Trigger events"| Patch
    ConfigTools -->|"Update settings"| Converter
    OptionsBook -->|"Update"| ConfigTools
```

Sources:
- [tools/preview/preview.py:44-169]()
- [tools/preview/preview.py:172-254]()
- [tools/preview/preview.py:256-338]()
- [tools/preview/preview.py:466-526]()

### Key Features

- Loads sample frames from input and displays face swaps
- Real-time updating as settings are changed
- Supports all conversion settings (mask, color, scaling, etc.)
- Saves configuration for use in the full Convert process

### Workflow

1. The tool randomly selects sample frames from the input
2. Samples are processed through the model to generate swapped faces
3. The swapped faces are displayed with current conversion settings applied
4. Users adjust settings and see real-time updates
5. When satisfied, settings can be saved to `config/convert.ini`

### Configuration Categories

| Category | Settings |
|----------|----------|
| Mask | Mask type, blur amount, threshold |
| Color Adjustment | Histogram match, blend method, blend amount |
| Scaling | Face scale, output size |
| Face Processing | Centering, interpolation method, sharpening |

Sources:
- [tools/preview/preview.py:106-152]()
- [tools/preview/preview.py:466-550]()

## Sort Tool

The Sort Tool organizes extracted faces based on various criteria, helping identify outliers or group similar faces together.

### Sorting Methods

| Method | Description |
|--------|-------------|
| blur | Sort by blur amount (least to most blurry) |
| distance | Sort by distance from center of alignment |
| face | Sort by face similarity using VGG Face |
| face-yaw | Sort by face rotation (left to right profile) |
| face-pitch | Sort by face tilt (up to down) |
| hist | Sort by color histogram similarity |
| size | Sort by face size |

### Basic Workflow

1. Loads extracted faces from the specified folder
2. Calculates the sorting metric for each face
3. Organizes faces based on the chosen sorting method
4. Outputs faces in sorted order or sorts in place

Sources:
- [tools/sort/sort_methods.py]()
- [tools/sort/sort_methods_aligned.py]()

## Summary

The Tools and Utilities in Faceswap extend the core functionality with specialized tools that help streamline the face swapping process:

- **Mask Tool**: Generate and manage masks for alignments
- **Manual Tool**: Visually edit alignments with precision
- **Alignments Tool**: Perform various operations on alignments files
- **Preview Tool**: Preview and fine-tune conversion settings
- **Sort Tool**: Organize extracted faces by various criteria

These tools can be accessed through the main Faceswap command-line interface and provide powerful capabilities for improving your face swapping results.

---

