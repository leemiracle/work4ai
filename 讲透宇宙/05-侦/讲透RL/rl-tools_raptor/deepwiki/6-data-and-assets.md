<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · page 6 Data and Assets · fetched 2026-12-07 -->

# Data and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/foundation-policy-v1-data.tar.gz.part_aa](data/foundation-policy-v1-data.tar.gz.part_aa)
- [data/foundation-policy-v1-data.tar.gz.part_ab](data/foundation-policy-v1-data.tar.gz.part_ab)
- [data/foundation-policy-v1-data.tar.gz.part_ac](data/foundation-policy-v1-data.tar.gz.part_ac)
- [data/foundation-policy-v1-data.tar.gz.part_ad](data/foundation-policy-v1-data.tar.gz.part_ad)
- [data/raptor-policy-checkpoint.tar.gz](data/raptor-policy-checkpoint.tar.gz)
- [media/make-gif.sh](media/make-gif.sh)
- [media/raptor.rl.tools.gif](media/raptor.rl.tools.gif)

</details>



This page documents the data files, trained model checkpoints, and media assets stored in the Raptor repository. These artifacts support the training pipeline, deployment workflows, and documentation/demonstration purposes.

For information about how these assets are used in the training process, see [Training Pipeline](#4). For deployment using these checkpoints, see [Python API](#3.1) and [C++ Embedded Deployment](#3.2).

## Overview

The Raptor repository contains three primary categories of assets:

1. **Training Data** - Multi-part archives containing 1000 teacher policy checkpoints from the pre-training phase
2. **Policy Checkpoints** - Compressed archives containing the final trained Raptor policy weights and network architecture
3. **Media Assets** - Demonstration videos, GIFs, logos, and thumbnails for documentation

All data assets are stored in the `data/` directory, while media files reside in `media/`.

## Repository Data Organization

```mermaid
graph TB
    subgraph "Repository Root"
        DataDir["data/"]
        MediaDir["media/"]
    end
    
    subgraph "Training Data [data/]"
        PartAA["foundation-policy-v1-data.tar.gz.part_aa<br/>~82 MB split part"]
        PartAB["foundation-policy-v1-data.tar.gz.part_ab<br/>~82 MB split part"]
        PartAC["foundation-policy-v1-data.tar.gz.part_ac<br/>~82 MB split part"]
        Combined["Combined: foundation-policy-v1-data.tar.gz<br/>1000 teacher checkpoints"]
        
        PartAA -.->|"cat parts"| Combined
        PartAB -.->|"cat parts"| Combined
        PartAC -.->|"cat parts"| Combined
    end
    
    subgraph "Policy Checkpoints [data/]"
        PolicyCkpt["raptor-policy-checkpoint.tar.gz<br/>~2.3 MB<br/>Final trained policy"]
    end
    
    subgraph "Media Assets [media/]"
        Logo["logo.svg<br/>Raptor logo graphic"]
        DemoGIF["raptor.rl.tools.gif<br/>Demo animation"]
        DemoMP4["raptor.rl.tools.mp4<br/>Demo video"]
        Thumbnails["thumbnail.*<br/>Preview images"]
        MakeScript["make-gif.sh<br/>GIF generation script"]
    end
    
    subgraph "Build Artifacts"
        PreTraining["Pre-Training Phase<br/>1000 policies"]
        PostTraining["Post-Training Phase<br/>Distillation"]
        FinalPolicy["Deployed Raptor Policy"]
    end
    
    Combined -->|"provides teachers"| PostTraining
    PreTraining -->|"generates"| Combined
    PostTraining -->|"produces"| PolicyCkpt
    PolicyCkpt -->|"loads into"| FinalPolicy
    
    DemoGIF -.->|"documentation"| FinalPolicy
    DemoMP4 -.->|"documentation"| FinalPolicy
```

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/foundation-policy-v1-data.tar.gz.part_ac](), [data/raptor-policy-checkpoint.tar.gz](), [media/make-gif.sh]()

## Training Data Archives

### Foundation Policy v1 Data

The training data is distributed as a multi-part compressed archive located in `data/`:

| File | Purpose | Size (approx) |
|------|---------|---------------|
| `foundation-policy-v1-data.tar.gz.part_aa` | Split archive part 1 | ~82 MB |
| `foundation-policy-v1-data.tar.gz.part_ab` | Split archive part 2 | ~82 MB |
| `foundation-policy-v1-data.tar.gz.part_ac` | Split archive part 3 | ~82 MB |

**Archive Contents:**
- **1000 teacher policy checkpoints** from parallel pre-training
- Each checkpoint corresponds to a specialist policy trained on a specific dynamics parameter configuration
- JSON configuration files specifying the dynamics parameters for each teacher
- Network weights in a format compatible with the rl-tools framework

### Accessing Training Data

To reconstruct the complete archive:

```bash
# Concatenate split parts
cat data/foundation-policy-v1-data.tar.gz.part_* > foundation-policy-v1-data.tar.gz

# Extract archive
tar -xzf foundation-policy-v1-data.tar.gz
```

The split archive format is used to accommodate Git hosting platforms with file size limits. Each part is under 100 MB, ensuring compatibility with standard repository hosting.

### Data Format

```mermaid
graph LR
    subgraph "Archive Structure"
        Archive["foundation-policy-v1-data.tar.gz"]
        
        Archive --> Teacher001["teacher_000/<br/>checkpoint files<br/>config.json"]
        Archive --> Teacher002["teacher_001/<br/>checkpoint files<br/>config.json"]
        Archive --> TeacherDots["..."]
        Archive --> Teacher1000["teacher_999/<br/>checkpoint files<br/>config.json"]
    end
    
    subgraph "Per-Teacher Contents"
        ConfigJSON["config.json<br/>Dynamics parameters<br/>Training hyperparameters"]
        Checkpoint["checkpoint files<br/>Neural network weights<br/>GRU layer parameters<br/>Dense layer parameters"]
    end
    
    Teacher001 --> ConfigJSON
    Teacher001 --> Checkpoint
    
    subgraph "Usage in Training"
        PostTrainPipeline["Post-Training Pipeline<br/>Knowledge Distillation"]
        StudentPolicy["Student Policy<br/>Final Raptor Policy"]
    end
    
    ConfigJSON -->|"parameter configs"| PostTrainPipeline
    Checkpoint -->|"teacher weights"| PostTrainPipeline
    PostTrainPipeline -->|"distills to"| StudentPolicy
```

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa:1-100](), [data/foundation-policy-v1-data.tar.gz.part_ac:1-100]()

### Checkpoint File Structure

Each teacher checkpoint directory contains:

- **Neural network weights** - Serialized parameter arrays for GRU and dense layers
- **Configuration metadata** - JSON describing:
  - Dynamics parameters (mass, inertia, drag coefficients, etc.)
  - Training hyperparameters
  - Network architecture specifications
  - Observation/action space configurations

The checkpoint format is compatible with the rl-tools serialization system. See [rl-tools Framework Integration](#5.2) for details on the serialization format.

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa]()

## Policy Checkpoints

### Raptor Policy Checkpoint Archive

The final trained Raptor foundation policy is stored in:

**File:** `data/raptor-policy-checkpoint.tar.gz`  
**Size:** ~2.3 MB (compressed)  
**Contents:** Complete trained neural network with all layers and parameters

```mermaid
graph TB
    subgraph "raptor-policy-checkpoint.tar.gz"
        Archive["Compressed Archive<br/>~2.3 MB"]
    end
    
    subgraph "Extracted Contents"
        NetworkWeights["Neural Network Weights"]
        GRUParams["GRU Layer Parameters<br/>Recurrent weights<br/>Hidden state matrices"]
        DenseParams["Dense Layer Parameters<br/>Feedforward weights<br/>Bias vectors"]
        Metadata["Architecture Metadata<br/>Layer dimensions<br/>Activation functions"]
    end
    
    Archive -->|"tar -xzf"| NetworkWeights
    NetworkWeights --> GRUParams
    NetworkWeights --> DenseParams
    NetworkWeights --> Metadata
    
    subgraph "Deployment Paths"
        PythonLoader["Python API<br/>Raptor class<br/>evaluate_step"]
        CppBlob["C++ Policy Blob<br/>blob/policy.h<br/>Embedded inference"]
    end
    
    NetworkWeights -->|"loads into"| PythonLoader
    NetworkWeights -->|"exported to"| CppBlob
    
    subgraph "Target Platforms"
        CustomSim["Custom Python Simulators"]
        L2FSim["l2f Simulator"]
        FlightControllers["Flight Controllers<br/>PX4, Betaflight, etc."]
    end
    
    PythonLoader --> CustomSim
    PythonLoader --> L2FSim
    CppBlob --> FlightControllers
```

**Sources:** [data/raptor-policy-checkpoint.tar.gz:1-100]()

### Loading Checkpoints in Python

The checkpoint is automatically loaded by the Python API when using the `Raptor` class:

```python
# Checkpoint loaded automatically from installed package
from foundation_policy import Raptor

policy = Raptor()
# Network weights from raptor-policy-checkpoint.tar.gz are loaded
```

The Python package installation includes the checkpoint data, making it immediately available without manual extraction. See [Python API](#3.1) for complete usage details.

### Checkpoint Format Specification

The checkpoint follows the rl-tools serialization format:

| Component | Description | Data Type |
|-----------|-------------|-----------|
| **Layer configurations** | Dimensions, activation functions | Metadata |
| **GRU weights** | Recurrent weight matrices | Float32 arrays |
| **GRU biases** | Bias vectors for GRU gates | Float32 arrays |
| **Dense weights** | Feedforward layer weights | Float32 arrays |
| **Dense biases** | Feedforward bias vectors | Float32 arrays |
| **Normalization params** | Input/output scaling factors | Float32 scalars |

The checkpoint is platform-independent and can be loaded on any system supporting the rl-tools framework.

**Sources:** [data/raptor-policy-checkpoint.tar.gz:1-50]()

### Exporting to C++ Blob

For embedded deployment, the checkpoint can be exported to a C++ header file:

```bash
# Export process (handled by build system)
# Creates blob/policy.h with embedded weights
```

The exported C++ blob contains the same network weights as compile-time constants, enabling zero-overhead deployment on microcontrollers. See [C++ Embedded Deployment](#3.2) for details on this process.

**Sources:** [data/raptor-policy-checkpoint.tar.gz]()

## Media and Documentation Assets

### Media Directory Contents

The `media/` directory contains visual assets for documentation, demonstrations, and branding:

| File | Type | Purpose |
|------|------|---------|
| `logo.svg` | Vector graphic | Raptor project logo |
| `raptor.rl.tools.gif` | Animated GIF | Demo animation for README |
| `raptor.rl.tools.mp4` | Video | Source video for GIF |
| `thumbnail.*` | Images | Preview images for documentation |
| `make-gif.sh` | Shell script | GIF generation utility |

**Sources:** [media/make-gif.sh:1-8]()

### GIF Generation Process

The demo GIF is created using the `make-gif.sh` script:

```mermaid
graph LR
    subgraph "Input"
        SourceVideo["Source Video<br/>web app.mov<br/>Full resolution"]
    end
    
    subgraph "Processing Steps"
        PaletteGen["Generate Palette<br/>ffmpeg palettegen<br/>48 colors max"]
        ScaleResize["Scale to 350px width<br/>Lanczos filter"]
        ApplyPalette["Apply Palette<br/>No dithering<br/>50 fps"]
    end
    
    subgraph "Output"
        OutputGIF["raptor.rl.tools.gif<br/>Optimized animation<br/>350px wide"]
    end
    
    SourceVideo --> PaletteGen
    PaletteGen --> ScaleResize
    ScaleResize --> ApplyPalette
    ApplyPalette --> OutputGIF
```

**Sources:** [media/make-gif.sh:1-8]()

### make-gif.sh Script

The GIF generation script uses `ffmpeg` with optimized parameters:

```bash
# Step 1: Generate color palette (48 colors)
ffmpeg -y -i '/Volumes/DataPuddle3/web app.mov' \
  -vf "scale=350:-1:flags=lanczos,format=rgb24,palettegen=max_colors=48" \
  -frames:v 1 palette16.png

# Step 2: Apply palette to create GIF
ffmpeg -i '/Volumes/DataPuddle3/web app.mov' -i palette16.png \
  -lavfi "fps=50,scale=350:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=none" \
  -loop 0 raptor.rl.tools.gif
```

**Key parameters:**
- **Scale:** 350px width (maintains aspect ratio)
- **Frame rate:** 50 fps for smooth animation
- **Colors:** 48-color palette for file size optimization
- **Filter:** Lanczos resampling for quality
- **Dithering:** Disabled (`dither=none`) for cleaner appearance

**Sources:** [media/make-gif.sh:1-8]()

### Media Asset Usage

The media files serve the following purposes:

**Documentation:**
- `logo.svg` - Appears in README header and documentation pages
- `raptor.rl.tools.gif` - Demonstrates the policy in action within the README
- `thumbnail.*` - Used in GitHub social previews and documentation listings

**Demonstrations:**
- `raptor.rl.tools.mp4` - Source video showing the l2f simulator with live policy execution
- `raptor.rl.tools.gif` - Optimized animation version for web viewing

These assets are committed to the repository to ensure documentation renders correctly on GitHub and in locally built documentation.

**Sources:** [media/raptor.rl.tools.gif:1-10](), [media/make-gif.sh:1-8]()

## Data Lifecycle and Dependencies

```mermaid
graph TB
    subgraph "Training Phase"
        ParamSampling["Dynamics Parameter Sampling<br/>1000 configurations"]
        ParallelTrain["Parallel Pre-Training<br/>Train 1000 specialists"]
        SaveTeachers["Save Teacher Checkpoints<br/>foundation-policy-v1-data"]
        
        ParamSampling --> ParallelTrain
        ParallelTrain --> SaveTeachers
    end
    
    subgraph "Stored Data Assets"
        TeacherArchive["data/foundation-policy-v1-data.tar.gz.part_*<br/>Split into 3 parts<br/>~246 MB total"]
        FinalCheckpoint["data/raptor-policy-checkpoint.tar.gz<br/>~2.3 MB<br/>Final policy"]
    end
    
    SaveTeachers --> TeacherArchive
    
    subgraph "Post-Training Phase"
        LoadTeachers["Load Teacher Policies"]
        Distillation["Knowledge Distillation<br/>Train student policy"]
        SaveFinal["Save Final Policy"]
        
        TeacherArchive --> LoadTeachers
        LoadTeachers --> Distillation
        Distillation --> SaveFinal
        SaveFinal --> FinalCheckpoint
    end
    
    subgraph "Distribution"
        PythonPkg["Python Package<br/>pip install foundation-policy"]
        CppExport["C++ Blob Export<br/>blob/policy.h"]
        
        FinalCheckpoint --> PythonPkg
        FinalCheckpoint --> CppExport
    end
    
    subgraph "Documentation Assets"
        MediaFiles["media/<br/>Logos, GIFs, Videos"]
        DemoScript["media/make-gif.sh"]
        
        DemoScript -.->|"generates"| MediaFiles
    end
    
    subgraph "Deployment"
        PythonSim["Python Simulators<br/>Custom + l2f"]
        EmbeddedHW["Embedded Hardware<br/>Flight controllers"]
        
        PythonPkg --> PythonSim
        CppExport --> EmbeddedHW
    end
    
    MediaFiles -.->|"documents"| PythonSim
    MediaFiles -.->|"documents"| EmbeddedHW
```

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/raptor-policy-checkpoint.tar.gz](), [media/make-gif.sh]()

## Data Management Best Practices

### Git LFS and Archive Splitting

The repository uses split archives to work around Git hosting limitations:

- **Split size:** Each part < 100 MB for GitHub compatibility
- **Concatenation:** Parts must be combined before extraction
- **Integrity:** All parts required for complete archive reconstruction

### Storage Requirements

| Component | Compressed | Extracted (est.) |
|-----------|-----------|------------------|
| Training data archive | ~246 MB | ~2-3 GB |
| Policy checkpoint | ~2.3 MB | ~10 MB |
| Media assets | ~5 MB | ~5 MB |
| **Total** | **~253 MB** | **~2-3 GB** |

The repository itself (excluding data) is approximately 50-100 MB, with the bulk of storage dedicated to training artifacts.

### Data Accessibility

**Training data** is optional for most users:
- Not required for using the pre-trained policy
- Only needed for reproducing the training pipeline
- Can be downloaded separately if training from scratch

**Policy checkpoints** are essential:
- Included in Python package installation
- Automatically available when importing `foundation_policy`
- C++ export available through build scripts

**Media assets** are committed to repository:
- Small file sizes suitable for Git
- Essential for documentation rendering
- Regenerated using `make-gif.sh` when needed

**Sources:** [data/foundation-policy-v1-data.tar.gz.part_aa](), [data/raptor-policy-checkpoint.tar.gz](), [media/make-gif.sh]()

---

