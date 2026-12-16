# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [res/og_diagram.png](res/og_diagram.png)

</details>



OmniGlue is a generalizable feature matching system that leverages foundation model guidance to address limitations in conventional feature matchers, which often struggle to generalize to novel image domains. This document provides a high-level introduction to the OmniGlue system, its architecture, and its key components.

For installation instructions, see [Installation Guide](#2). For API details, see [API Reference](#3).

## What is OmniGlue?

OmniGlue is a feature matching system that combines:

1. Traditional keypoint detection (SuperPoint)
2. Rich feature extraction from a vision foundation model (DINOv2)
3. A novel keypoint position-guided attention mechanism

The system is designed to generalize well across various image domains, including scene-level, object-centric, and aerial images, with significant performance improvements on unseen domains compared to existing methods.

```mermaid
graph TD
    subgraph "OmniGlue Pipeline"
        KD["Keypoint Detection (SuperPoint)"]
        FE["Feature Extraction (DINOv2)"]
        KPA["Keypoint Position-Guided Attention"]
        FM["Feature Matching"]
    end
    
    KD --> FE
    FE --> KPA
    KPA --> FM
```

Sources: [README.md:34-52]()

## System Architecture

OmniGlue follows a modular architecture with three main components working together to perform robust feature matching:

```mermaid
graph TD
    User(["User"]) --> |"Input Images"| OG["OmniGlue Class"]
    OG --> |"Keypoint Detection"| SP["SuperPoint"]
    OG --> |"Feature Extraction"| DINO["DINOv2"]
    OG --> |"Feature Matching"| OGM["OmniGlue Matcher"]
    
    SP --> |"Keypoints"| OGM
    DINO --> |"Rich Features"| OGM
    
    OGM --> |"Match Results"| OUT["Matched Keypoints + Confidence Scores"]
    OUT --> User
```

The system takes two images as input and processes them through:

1. **SuperPoint**: Detects keypoints in both images
2. **DINOv2**: Extracts rich, generalizable features 
3. **OmniGlue Matcher**: Finds correspondences between keypoints using position-guided attention

The output consists of matched keypoint pairs along with confidence scores for each match.

Sources: [README.md:100-118]()

## Data Flow

The following sequence diagram illustrates the step-by-step process of feature matching in OmniGlue:

```mermaid
sequenceDiagram
    participant User
    participant OG as "OmniGlue Class"
    participant SP as "SuperPoint"
    participant DINO as "DINOv2"
    participant OGM as "OmniGlue Matcher"
    
    User->>OG: FindMatches(image0, image1)
    OG->>SP: Detect keypoints
    SP-->>OG: keypoints0, keypoints1
    OG->>DINO: Extract features
    DINO-->>OG: features0, features1
    OG->>OGM: Match features
    OGM-->>OG: matches, confidences
    OG-->>User: match_kp0s, match_kp1s, match_confidences
```

Sources: [README.md:100-118]()

## Key Components

### SuperPoint

SuperPoint is responsible for keypoint detection in the input images. It identifies distinctive points that can potentially be matched between images.

### DINOv2

DINOv2 is a vision foundation model that extracts rich, generalizable features from the images. OmniGlue specifically uses the ViT-B/14 model of DINOv2.

### Keypoint Position-Guided Attention

This novel mechanism disentangles spatial and appearance information, leading to enhanced matching descriptors and improved generalization across different image domains.

### OmniGlue Matcher

The OmniGlue matcher combines the outputs from SuperPoint and DINOv2 to establish correspondences between keypoints in the two images.

Sources: [README.md:37-54]()

## Usage Example

OmniGlue provides a simple interface through the `OmniGlue` class and its `FindMatches` method:

```mermaid
graph TD
    init["Initialize OmniGlue with model paths"] --> load["Load input images"]
    load --> find["Call FindMatches method"]
    find --> process["Process matched keypoints"]
```

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `OmniGlue.__init__` | Initialize the system with model paths | Model paths for SuperPoint, DINOv2, and OmniGlue | OmniGlue instance |
| `OmniGlue.FindMatches` | Find matching keypoints between two images | Two images as numpy arrays | Matched keypoints and confidence scores |

Sources: [README.md:96-118]()

## Applications and Performance

OmniGlue is designed for various computer vision tasks requiring feature matching across different domains:

- Image registration
- Structure from motion
- Object tracking
- Visual localization

According to the paper, OmniGlue shows significant improvements over existing methods:
- 18.8% relative gain on unseen domains compared to reference models
- 10.1% relative improvement over LightGlue method

Sources: [README.md:39-54]()

## Innovation Summary

The key innovations of OmniGlue are:

1. **Foundation Model Integration**: Leveraging DINOv2's rich feature extraction capabilities to enhance generalization
2. **Keypoint Position-Guided Attention**: A novel mechanism to disentangle spatial and appearance information
3. **Cross-Domain Generalization**: Design focused on performance across varied and unseen image domains

Sources: [README.md:45-54]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [res/og_diagram.png](res/og_diagram.png)

</details>



This document provides a technical overview of the OmniGlue system architecture, detailing how different components interact to perform generalizable feature matching between images.

For detailed information about individual components, see [Key Components](#1.2). For information about the technology stack, see [Technology Stack](#1.3).

## Core Architecture Overview

OmniGlue is a feature matching system that integrates three specialized models into a processing pipeline:

```mermaid
graph TD
    User([User]) --> |"Input Images"| OGClass["OmniGlue Class"]
    OGClass --> |"Keypoint Detection"| SPModel["SuperPoint Model"]
    OGClass --> |"Feature Extraction"| DinoModel["DINOv2 Model"]
    OGClass --> |"Feature Matching"| OGModel["OmniGlue Matcher"]
    
    SPModel --> |"Keypoints"| OGModel
    DinoModel --> |"Rich Features"| OGModel
    
    OGModel --> |"Match Results"| Output["Matched Keypoints + Confidence Scores"]
    Output --> User
```

Sources: [README.md:101-118]()

## Code Organization

The OmniGlue system is organized as a Python package with the following structure:

```mermaid
graph TD
    Root["omniglue/"] --> Src["src/"]
    Root --> Models["models/"]
    Root --> Demo["demo.py"]
    Root --> README["README.md"]
    
    Src --> Package["omniglue/"]
    
    Package --> Init["__init__.py (Exports OmniGlue class)"]
    Package --> Extract["omniglue_extract.py (Core implementation)"]
    Package --> Utils["utils.py (Visualization tools)"]
    
    Models --> SP["sp_v6/ (SuperPoint model)"]
    Models --> Dino["dinov2_vitb14_pretrain.pth"]
    Models --> OG["og_export/ (OmniGlue model)"]
```

Sources: [README.md:57-94]()

## API Interface

The primary interface to OmniGlue is through the `OmniGlue` class and its `FindMatches` method:

```mermaid
classDiagram
    class OmniGlue {
        -og_export: str
        -sp_export: str
        -dino_export: str
        -_sp_model
        -_dino_model
        -_og_model
        +__init__(og_export, sp_export, dino_export)
        +FindMatches(image0, image1) tuple
    }
    
    note for OmniGlue "FindMatches returns:
    - match_kp0s: (N, 2) array of keypoints in image0
    - match_kp1s: (N, 2) array of keypoints in image1
    - match_confidences: N-dim array of confidence scores"
```

Sources: [README.md:101-118]()

## Processing Pipeline and Data Flow

The following sequence diagram illustrates how data flows through the OmniGlue system:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant OG as "OmniGlue"
    participant SP as "SuperPoint"
    participant DINO as "DINOv2"
    participant OGM as "OmniGlue Matcher"
    
    App->>OG: FindMatches(image0, image1)
    OG->>SP: Detect keypoints
    SP-->>OG: keypoints0, keypoints1
    OG->>DINO: Extract features
    DINO-->>OG: features0, features1
    OG->>OGM: Match(keypoints0, keypoints1, features0, features1)
    OGM-->>OG: matches, confidences
    OG-->>App: match_kp0s, match_kp1s, match_confidences
```

Sources: [README.md:101-118]()

## Key System Components

The OmniGlue system consists of three main components, each with a specific role:

| Component | Implementation | Purpose | Input | Output |
|-----------|---------------|---------|-------|--------|
| SuperPoint | Pre-trained model in `sp_v6/` | Detects repeatable keypoints in images | Image(s) | Keypoints (x,y coordinates) |
| DINOv2 | Pre-trained model `dinov2_vitb14_pretrain.pth` | Extracts rich feature representations | Image(s) | Feature descriptors |
| OmniGlue Matcher | Custom model in `og_export/` | Matches features between images | Keypoints and features from both images | Matched keypoints and confidence scores |

Sources: [README.md:34-54](), [README.md:57-94]()

## Novel Architectural Elements

### Keypoint Position-Guided Attention

A key innovation in OmniGlue is the keypoint position-guided attention mechanism:

```mermaid
graph TD
    KP["Keypoint Positions"] --> PosEnc["Positional Encoding"]
    FeatDesc["Feature Descriptors"] --> AppEnc["Appearance Encoding"]
    
    PosEnc --> Attn["Attention Mechanism"]
    AppEnc --> Attn
    
    Attn --> DisentRep["Disentangled Representation"]
    DisentRep --> FeatMatch["Feature Matching"]
```

This mechanism disentangles spatial and appearance information, enhancing the quality of feature matching, especially for novel domains.

Sources: [README.md:38-54]()

### Foundation Model Integration

OmniGlue leverages DINOv2 as a foundation model to extract rich feature representations:

```mermaid
graph TD
    Input["Input Images"] --> DINO["DINOv2 Model"]
    DINO --> Features["Rich Feature Representations"]
    Features --> OG["OmniGlue Matcher"]
    OG --> Output["Matched Features"]
```

The use of a foundation model enhances generalization to novel domains not seen during training.

Sources: [README.md:34-54]()

## Implementation Workflow

The complete feature matching workflow in OmniGlue can be visualized as:

```mermaid
graph LR
    Image0["Image 0"] --> SPProc["SuperPoint Processing"]
    Image1["Image 1"] --> SPProc
    
    SPProc --> KP0["Keypoints 0"]
    SPProc --> KP1["Keypoints 1"]
    
    Image0 --> DinoProc["DINOv2 Processing"]
    Image1 --> DinoProc
    
    DinoProc --> Feat0["Features 0"]
    DinoProc --> Feat1["Features 1"]
    
    KP0 --> OGProc["OmniGlue Processing"]
    KP1 --> OGProc
    Feat0 --> OGProc
    Feat1 --> OGProc
    
    OGProc --> MatchKP0["Matched Keypoints 0"]
    OGProc --> MatchKP1["Matched Keypoints 1"]
    OGProc --> Conf["Confidence Scores"]
```

Sources: [README.md:101-118]()

## Model Loading and Initialization

During initialization, OmniGlue loads three pre-trained models:

```mermaid
graph TD
    Init["__init__(og_export, sp_export, dino_export)"] --> LoadSP["Load SuperPoint Model"]
    Init --> LoadDINO["Load DINOv2 Model"]
    Init --> LoadOG["Load OmniGlue Matcher"]
    
    LoadSP --> SP["SuperPoint Model Ready"]
    LoadDINO --> DINO["DINOv2 Model Ready"]
    LoadOG --> OG["OmniGlue Matcher Ready"]
```

Sources: [README.md:101-118]()

## Integration Example

The following diagram illustrates how to integrate OmniGlue into an application:

```mermaid
graph TD
    Start["Start"] --> ImportOG["Import omniglue"]
    ImportOG --> LoadImg["Load Images"]
    LoadImg --> InstOG["Instantiate OmniGlue(og_export, sp_export, dino_export)"]
    InstOG --> CallFM["Call FindMatches(image0, image1)"]
    CallFM --> ProcRes["Process Results"]
    ProcRes --> Viz["Visualize or Use Results"]
```

Sources: [README.md:96-118](), [README.md:120-133]()

## Resource Considerations

The OmniGlue system requires loading three separate models, which has implications for memory usage:

| Model | Type | Memory Usage | Computation Intensity |
|-------|------|--------------|------------------------|
| SuperPoint | TensorFlow | Medium | Medium |
| DINOv2 | PyTorch | High | High |
| OmniGlue Matcher | TensorFlow | Medium | Medium-High |

The most computationally intensive operations are feature extraction with DINOv2 and the attention mechanism in the OmniGlue matcher.

Sources: [README.md:57-94](), [README.md:34-54]()

This architecture enables OmniGlue to achieve superior generalization to novel domains, with reported performance improvements of:
- 18.8% relative gains on unseen domains compared to reference models
- 10.1% relative improvement over the LightGlue method

Sources: [README.md:38-54]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/omniglue/__init__.py](src/omniglue/__init__.py)

</details>



This page provides a detailed explanation of the three main components that form the foundation of OmniGlue: SuperPoint for keypoint detection, DINOv2 for feature extraction, and the OmniGlue matcher for establishing correspondences between images. For information about the overall system architecture, see [System Architecture](#1.1).

## Component Overview

OmniGlue combines three key technologies to achieve generalizable feature matching. Each component serves a specific purpose in the pipeline:

```mermaid
flowchart LR
    subgraph "OmniGlue System"
        SP["SuperPoint (SP)"] -->|"keypoints"| OG["OmniGlue Matcher"]
        DINO["DINOv2"] -->|"rich features"| OG
        OG -->|"matched keypoints + confidences"| Output
    end
    Input -->|"images"| SP
    Input -->|"images"| DINO
    
    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class SP,DINO,OG,Input,Output plain;
```

Sources: [README.md:34-36](), [README.md:44-49]()

## 1. SuperPoint: Keypoint Detection

SuperPoint serves as the keypoint detection component in OmniGlue. It identifies salient points in the input images that are likely to be distinctive and repeatable across different views.

### Key Characteristics

- **Purpose**: Detects keypoints (interest points) in images
- **Implementation**: Uses a pre-trained model located at `./models/sp_v6`
- **Output**: Provides keypoint coordinates for each input image

SuperPoint is integrated into the OmniGlue class and is called during the feature matching process to identify potential correspondences between images.

```mermaid
flowchart TD
    subgraph "SuperPoint"
        Input["Input Image"] --> SPModel["SuperPoint Model"]
        SPModel --> KP["Keypoints (x,y coordinates)"]
        SPModel --> DESC["Local Descriptors"]
    end

    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Input,SPModel,KP,DESC plain;
```

Sources: [README.md:73-80](), [README.md:92]()

## 2. DINOv2: Feature Extraction

DINOv2 is a vision foundation model that OmniGlue leverages to extract rich image features. These features provide the semantic context necessary for robust matching across varied image domains.

### Key Characteristics

- **Purpose**: Extracts rich, generalizable features from images
- **Model**: ViT-B/14 architecture without register
- **Implementation**: Pre-trained model located at `./models/dinov2_vitb14_pretrain.pth`
- **Contribution**: Provides foundation model guidance to enhance generalization capabilities

DINOv2's rich feature representations are critical for OmniGlue's ability to generalize to novel image domains not seen during training.

```mermaid
flowchart TD
    subgraph "DINOv2 Feature Extraction"
        Input["Input Image"] --> DINO["DINOv2 ViT-B/14 Model"]
        DINO --> Features["Rich Feature Embeddings"]
    end

    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Input,DINO,Features plain;
```

Sources: [README.md:82-83](), [README.md:93]()

## 3. OmniGlue Matcher

The OmniGlue matcher is the core innovation of the system, combining the keypoints from SuperPoint with the rich features from DINOv2.

### Key Characteristics

- **Purpose**: Establishes reliable correspondences between keypoints in different images
- **Implementation**: Neural network model located at `./models/og_export`
- **Innovation**: Employs keypoint position-guided attention mechanism to disentangle spatial and appearance information

### Keypoint Position-Guided Attention Mechanism

This novel mechanism enhances matching by explicitly considering both the spatial locations of keypoints and their visual appearance features:

```mermaid
flowchart TD
    subgraph "OmniGlue Matcher"
        KP["Keypoints (SuperPoint)"] --> KPGA["Keypoint Position-Guided Attention"]
        FE["Features (DINOv2)"] --> KPGA
        KPGA --> Disentangle["Disentangle Spatial and Appearance Information"]
        Disentangle --> Match["Match Features"]
        Match --> Output["Matched Keypoints + Confidence Scores"]
    end

    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class KP,FE,KPGA,Disentangle,Match,Output plain;
```

Sources: [README.md:47-49](), [README.md:94]()

## Integration in OmniGlue Class

The `OmniGlue` class serves as the integration point for all three components, providing a simple interface for feature matching.

### Class Structure and Usage

```mermaid
classDiagram
    class OmniGlue {
        +__init__(og_export, sp_export, dino_export)
        +FindMatches(image0, image1) : match_kp0s, match_kp1s, match_confidences
    }
    
    OmniGlue --> "1" SuperPoint : uses
    OmniGlue --> "1" DINOv2 : uses
    OmniGlue --> "1" OmniGlueMatcher : uses
```

### Data Flow During Matching Process

The following sequence diagram illustrates how the components interact during the matching process:

```mermaid
sequenceDiagram
    participant User
    participant OG as "OmniGlue class"
    participant SP as "SuperPoint"
    participant DINO as "DINOv2"
    participant OGM as "OmniGlue Matcher"
    
    User->>OG: FindMatches(image0, image1)
    OG->>SP: Detect keypoints
    SP-->>OG: keypoints0, keypoints1
    OG->>DINO: Extract features
    DINO-->>OG: features0, features1
    OG->>OGM: Match features
    OGM-->>OG: matches, confidences
    OG-->>User: match_kp0s, match_kp1s, match_confidences
```

Sources: [README.md:100-118]()

## Component Dependencies and Specifications

The following table summarizes the key components and their specifications:

| Component | Purpose | Model Location | Input | Output |
|-----------|---------|----------------|-------|--------|
| SuperPoint | Keypoint detection | `./models/sp_v6` | Images | Keypoint coordinates |
| DINOv2 | Feature extraction | `./models/dinov2_vitb14_pretrain.pth` | Images | Rich feature embeddings |
| OmniGlue Matcher | Feature matching | `./models/og_export` | Keypoints + Features | Matched keypoints with confidence scores |

Sources: [README.md:70-94]()

## Summary

OmniGlue's three key components work together to create a generalizable feature matching system:

1. **SuperPoint** provides reliable keypoint detection
2. **DINOv2** contributes rich, generalizable features from a foundation model
3. **OmniGlue Matcher** with its novel position-guided attention mechanism effectively combines these inputs to establish robust correspondences

This architecture enables OmniGlue to generalize to novel image domains not seen during training, making it more practical for real-world applications compared to conventional matchers that may struggle with domain shifts.

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of the technologies and dependencies used in the OmniGlue feature matching system. For information about the overall architecture, see [System Architecture](#1.1), and for detailed component descriptions, see [Key Components](#1.2).

## Core Dependencies

OmniGlue relies on the following core Python libraries and frameworks:

| Dependency | Purpose |
|------------|---------|
| Python (>=3.8) | Base programming language |
| PyTorch | Primary deep learning framework |
| TensorFlow | Secondary deep learning framework |
| NumPy | Numerical operations and array handling |
| OpenCV | Image processing and computer vision |
| Pillow | Image loading and manipulation |
| Matplotlib | Visualization and result plotting |
| gdown | Downloading model weights |

Sources: [requirements.txt:1-7](), [pyproject.toml:7]()

## Technology Architecture

### Technology to Component Mapping

```mermaid
graph TD
    subgraph "Core_System_Components"
        OG["OmniGlue Class"]
        SP["SuperPoint"]
        DINO["DINOv2"]
        OGM["OmniGlue Matcher"]
    end
    
    subgraph "Machine_Learning_Frameworks"
        PT["PyTorch"]
        TF["TensorFlow"]
    end
    
    subgraph "Data_Processing"
        NP["NumPy"]
        CV["OpenCV"]
        PIL["Pillow"]
    end
    
    subgraph "Visualization"
        MPL["Matplotlib"]
    end
    
    OG --> SP
    OG --> DINO
    OG --> OGM
    
    SP --> PT
    DINO --> PT
    OGM --> PT
    
    OG --> NP
    OG --> CV
    OG --> PIL
    
    OG --> MPL
    
    NP --> PT
    NP --> TF
```

Sources: [requirements.txt:1-7]()

## Machine Learning Frameworks

OmniGlue primarily uses PyTorch for deep learning operations, with TensorFlow as a secondary framework. These frameworks power the three main AI components:

1. **SuperPoint** - A PyTorch-based keypoint detector
2. **DINOv2** - A vision foundation model implemented in PyTorch
3. **OmniGlue Matcher** - A custom matching network

### Deep Learning Components and Frameworks

```mermaid
graph LR
    subgraph "Deep_Learning_Models"
        SP["SuperPoint (Keypoint Detection)"]
        DINO["DINOv2 (Feature Extraction)"]
        OGM["OmniGlue Matcher (Feature Matching)"]
    end
    
    subgraph "ML_Frameworks"
        PT["PyTorch"]
        TF["TensorFlow"]
    end
    
    SP --> PT
    DINO --> PT
    OGM --> PT
    OGM -.-> TF
```

Sources: [requirements.txt:5-6](), [pyproject.toml:30]()

## Image Processing Stack

OmniGlue processes images using a combination of OpenCV and Pillow. These libraries handle:

- Image loading and preprocessing
- Image format conversions
- Basic image transformations
- Keypoint visualization

NumPy provides the numerical backbone for efficient array operations on image data.

### Image Processing Workflow

```mermaid
graph TD
    subgraph "Image_Processing_Flow"
        IL["Image Loading"]
        PP["Preprocessing"]
        KPD["Keypoint Detection"]
        FE["Feature Extraction"]
        VIZ["Visualization"]
    end
    
    subgraph "Libraries"
        CV["OpenCV"]
        PIL["Pillow"]
        NP["NumPy"]
        MPL["Matplotlib"]
    end
    
    IL --> PP
    PP --> KPD
    KPD --> FE
    FE --> VIZ
    
    IL --> PIL
    PP --> CV
    PP --> NP
    KPD --> CV
    FE --> NP
    VIZ --> MPL
    VIZ --> CV
```

Sources: [requirements.txt:2-4]()

## Development Tools

The OmniGlue codebase includes several development tools to maintain code quality and facilitate testing:

| Tool | Purpose |
|------|---------|
| pytest | Unit testing |
| pytest-xdist | Parallel test execution |
| pylint | Code linting |
| pyink | Code formatting |

Sources: [pyproject.toml:35-40]()

## Project Structure

OmniGlue's code is organized into two main directories:

1. `src/` - Contains the main OmniGlue package
2. `third_party/` - Contains third-party dependencies, including DINOv2

### Code Organization

```mermaid
graph TD
    subgraph "Project_Structure"
        SRC["src/"]
        TP["third_party/"]
        REQ["requirements.txt"]
        DEMO["demo.py"]
    end
    
    subgraph "src/"
        OG["omniglue/"]
    end
    
    subgraph "third_party/"
        DINOV2["dinov2/"]
    end
    
    SRC --> OG
    TP --> DINOV2
```

Sources: [pyproject.toml:29-30]()

## Technology Integration

The following diagram illustrates how the different technologies are integrated in the OmniGlue system workflow:

### OmniGlue Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant PIL as "Pillow"
    participant CV as "OpenCV"
    participant SP as "SuperPoint (PyTorch)"
    participant DINO as "DINOv2 (PyTorch)"
    participant OGM as "OmniGlue Matcher"
    participant MPL as "Matplotlib"
    
    User->>PIL: Load images
    PIL->>CV: Convert format
    CV->>SP: Preprocess images
    SP->>OGM: Detect keypoints
    CV->>DINO: Preprocess images
    DINO->>OGM: Extract features
    OGM->>User: Return matches
    User->>MPL: Visualize results
```

Sources: [requirements.txt:1-7]()

## Compatibility and Requirements

OmniGlue requires Python 3.8 or newer and is compatible with the latest versions of its dependencies. The system is designed to work on most modern operating systems (Windows, macOS, Linux) with appropriate Python environments.

Sources: [pyproject.toml:7]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This guide provides step-by-step instructions for installing OmniGlue, a generalizable feature matching system with foundation model guidance. For a comprehensive overview of the system architecture and components, see [System Architecture](#1.1).

## Prerequisites

Before installing OmniGlue, ensure that your system meets the following requirements:

| Requirement | Minimum Version | Recommended Version |
|-------------|-----------------|---------------------|
| Python      | 3.8             | 3.9 or higher       |
| conda       | 4.9.0           | Latest              |
| Git         | 2.20.0          | Latest              |
| Disk Space  | 5 GB            | 10 GB               |

Sources: [requirements.txt](), [pyproject.toml:4-9]()

## Installation Components

### Component Architecture

```mermaid
graph TD
    User["User"] --> |"1. Clone"| Repo["OmniGlue Repository"]
    Repo --> |"2. pip install -e ."| Package["omniglue Package"]
    User --> |"3a. Download"| SP["SuperPoint Model"]
    User --> |"3b. Download"| DINO["DINOv2 Model"]
    User --> |"3c. Download"| OG["OmniGlue Matcher Model"]
    
    Package --> |"Requires"| Dependencies["Python Dependencies"]
    Dependencies --> TF["TensorFlow"]
    Dependencies --> PT["PyTorch"]
    Dependencies --> CV["OpenCV"]
    Dependencies --> MPL["Matplotlib"]
    Dependencies --> NP["NumPy"]
    Dependencies --> PIL["Pillow"]
    
    SP --> |"Stored in"| ModelsDir["./models/ Directory"]
    DINO --> |"Stored in"| ModelsDir
    OG --> |"Stored in"| ModelsDir
    
    Package --> |"Uses"| SP
    Package --> |"Uses"| DINO
    Package --> |"Uses"| OG
```

Sources: [README.md:57-68](), [requirements.txt:1-7]()

### Software Dependencies

```mermaid
graph TD
    OmniGlue["OmniGlue Class"] --> SP["SuperPoint"]
    OmniGlue --> DINO["DINOv2"]
    OmniGlue --> OGM["OmniGlue Matcher"]
    
    SP --> SPW["sp_v6 weights"]
    DINO --> DINOW["dinov2_vitb14_pretrain.pth"]
    OGM --> OGW["og_export weights"]
    
    OmniGlue --> FindMatches["FindMatches() method"]
    
    OmniGlue --> TF["TensorFlow"]
    OmniGlue --> PT["PyTorch"]
    OmniGlue --> CV["OpenCV"]
    OmniGlue --> NP["NumPy"]
```

Sources: [README.md:100-118]()

## Step 1: Environment Setup

OmniGlue recommends using a conda environment for installation. This isolates the package dependencies from your system Python environment.

```bash
conda create -n omniglue pip
conda activate omniglue
```

Sources: [README.md:62-64]()

## Step 2: Repository Installation

Clone the OmniGlue repository and install it in development mode:

```bash
git clone https://github.com/google-research/omniglue.git
cd omniglue
pip install -e .
```

This will install OmniGlue and its dependencies specified in the `requirements.txt` file:

| Dependency     | Purpose                       |
|----------------|-------------------------------|
| matplotlib     | Visualization of matches      |
| numpy          | Numerical operations          |
| opencv-python  | Image processing              |
| Pillow         | Image loading and manipulation|
| tensorflow     | Model inference               |
| torch          | Model inference               |
| gdown          | Download utilities            |

Sources: [README.md:65-67](), [requirements.txt:1-7]()

## Step 3: Model Weights Download

OmniGlue requires three model weights to function properly. Create a `models` directory and download the weights:

```bash
mkdir models
cd models
```

### 3.1 SuperPoint Model

SuperPoint is used for keypoint detection:

```bash
git clone https://github.com/rpautrat/SuperPoint.git
mv SuperPoint/pretrained_models/sp_v6.tgz . && rm -rf SuperPoint
tar zxvf sp_v6.tgz && rm sp_v6.tgz
```

### 3.2 DINOv2 Model

DINOv2 (ViT-B/14) is used for feature extraction:

```bash
wget https://dl.fbaipublicfiles.com/dinov2/dinov2_vitb14/dinov2_vitb14_pretrain.pth
```

### 3.3 OmniGlue Matcher Model

Download the OmniGlue matcher weights:

```bash
wget https://storage.googleapis.com/omniglue/og_export.zip
unzip og_export.zip && rm og_export.zip
```

Sources: [README.md:70-88](), [README.md:90-94]()

## File Structure After Installation

After successfully completing the installation, your directory structure should look like this:

```mermaid
graph TD
    Root["omniglue/"] --> SRC["src/"]
    Root --> ModelsDir["models/"]
    Root --> Demo["demo.py"]
    Root --> Res["res/"]
    Root --> OtherFiles["Other Repository Files"]
    
    ModelsDir --> SP["sp_v6/"]
    ModelsDir --> DINO["dinov2_vitb14_pretrain.pth"]
    ModelsDir --> OG["og_export/"]
    
    SP --> SPFiles["SuperPoint Model Files"]
    OG --> OGFiles["OmniGlue Model Files"]
    
    Res --> DemoImages["Demo Images (demo1.jpg, demo2.jpg)"]
```

Sources: [README.md:74-88]()

## Verification

You can verify your installation by running the demo script:

```bash
conda activate omniglue
python demo.py ./res/demo1.jpg ./res/demo2.jpg
```

The verification process works as follows:

```mermaid
sequenceDiagram
    participant User
    participant Demo as "demo.py"
    participant OG as "OmniGlue Class"
    participant Models as "Model Weights"
    
    User->>Demo: Run demo.py with image paths
    Demo->>OG: Initialize OmniGlue(og_export, sp_export, dino_export)
    OG->>Models: Load model weights
    Models-->>OG: Return loaded models
    Demo->>OG: Call FindMatches(image0, image1)
    OG-->>Demo: Return matches and confidences
    Demo->>User: Display matching visualization (demo_output.png)
```

This should produce an output image `demo_output.png` showing matched features between the two input images.

Sources: [README.md:120-133]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| `ModuleNotFoundError` | Package not installed properly | Ensure you've activated the conda environment and run `pip install -e .` |
| Model loading failure | Missing model weights | Verify all model files are downloaded correctly to `./models/` |
| CUDA errors | Incompatible PyTorch/CUDA versions | Check CUDA compatibility with your installed PyTorch version |
| Memory errors | Insufficient GPU/system memory | Try processing smaller images or using CPU mode |

### Custom Model Paths

If you have installed the models in a different location than the default `./models/`, you need to specify the paths when initializing the `OmniGlue` class:

```python
og = omniglue.OmniGlue(
  og_export='path/to/og_export',
  sp_export='path/to/sp_v6',
  dino_export='path/to/dinov2_vitb14_pretrain.pth',
)
```

Sources: [README.md:107-111]()

## Alternative Downloads

If the automated download commands don't work, you can manually download the models from these links:

1. SuperPoint weights: From [github.com/rpautrat/SuperPoint](https://github.com/rpautrat/SuperPoint)
2. DINOv2 weights: https://dl.fbaipublicfiles.com/dinov2/dinov2_vitb14/dinov2_vitb14_pretrain.pth
3. OmniGlue weights: https://storage.googleapis.com/omniglue/og_export.zip

Sources: [README.md:90-94]()

## Next Steps

After successful installation, refer to the [API Reference](#3) to learn how to use OmniGlue in your applications, or check out the [Demo Walkthrough](#4) for a detailed explanation of the demo script.

Sources: [README.md:96-118]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [src/omniglue/__init__.py](src/omniglue/__init__.py)

</details>



This page provides a comprehensive reference for the OmniGlue API, outlining the core classes, methods, and parameters used for performing feature matching between images. The API is designed to be simple yet powerful, allowing users to leverage OmniGlue's generalizable feature matching capabilities with minimal code.

For installation instructions, please see [Installation Guide](#2). For practical examples and usage tutorials, refer to [Demo Walkthrough](#4).

## OmniGlue Class Architecture

OmniGlue exposes a simple, high-level API through its main `OmniGlue` class, which orchestrates the feature detection, extraction, and matching process.

```mermaid
classDiagram
    class OmniGlue {
        -og_model: "TensorFlow Model"
        -sp_model: "SuperPoint Model"
        -dino_model: "DINOv2 Model"
        +__init__(og_export, sp_export, dino_export)
        +FindMatches(image0, image1): "tuple"
    }
```

Sources: [src/omniglue/__init__.py:15-17](), [README.md:107-111]()

## Constructor

The `OmniGlue` class constructor initializes the system with paths to the required model weights.

| Parameter | Type | Description |
|-----------|------|-------------|
| `og_export` | `str` | Path to the OmniGlue model weights directory |
| `sp_export` | `str` | Path to the SuperPoint model weights directory |
| `dino_export` | `str` | Path to the DINOv2 model weights file |

**Example:**
```python
og = omniglue.OmniGlue(
  og_export='./models/og_export',
  sp_export='./models/sp_v6',
  dino_export='./models/dinov2_vitb14_pretrain.pth',
)
```

Sources: [README.md:107-111]()

## Methods

### FindMatches

The primary method for performing feature matching between two input images.

| Parameter | Type | Description |
|-----------|------|-------------|
| `image0` | `numpy.ndarray` | First input image as a numpy array |
| `image1` | `numpy.ndarray` | Second input image as a numpy array |

**Returns:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `match_kp0s` | `numpy.ndarray` | (N, 2) array of (x,y) coordinates in image0 |
| `match_kp1s` | `numpy.ndarray` | (N, 2) array of (x,y) coordinates in image1 |
| `match_confidences` | `numpy.ndarray` | N-dim array of confidence scores for each match |

**Example:**
```python
match_kp0s, match_kp1s, match_confidences = og.FindMatches(image0, image1)
```

Sources: [README.md:113-117]()

## Processing Pipeline

The following sequence diagram illustrates the internal processing pipeline when using the OmniGlue API:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant OmniGlue as "OmniGlue"
    participant SuperPoint as "SuperPoint (sp_model)"
    participant DINOv2 as "DINOv2 (dino_model)"
    participant OGMatcher as "OmniGlue Matcher (og_model)"
    
    Client->>OmniGlue: __init__(og_export, sp_export, dino_export)
    OmniGlue->>SuperPoint: "Load model from sp_export"
    OmniGlue->>DINOv2: "Load model from dino_export"
    OmniGlue->>OGMatcher: "Load model from og_export"
    
    Client->>OmniGlue: FindMatches(image0, image1)
    OmniGlue->>SuperPoint: "Detect keypoints"
    SuperPoint-->>OmniGlue: "keypoints0, keypoints1"
    OmniGlue->>DINOv2: "Extract foundation model features"
    DINOv2-->>OmniGlue: "features0, features1"
    OmniGlue->>OGMatcher: "Match with keypoint position-guided attention"
    OGMatcher-->>OmniGlue: "matches, confidences"
    OmniGlue-->>Client: "match_kp0s, match_kp1s, match_confidences"
```

Sources: [README.md:107-117]()

## Data Flow Architecture

This diagram illustrates how data flows through the OmniGlue system during the feature matching process:

```mermaid
graph TD
    subgraph "Input Images"
        image0["image0: numpy.ndarray"]
        image1["image1: numpy.ndarray"]
    end
    
    subgraph "OmniGlue.FindMatches"
        superpoint["SuperPoint: Keypoint Detection"]
        dinov2["DINOv2: Feature Extraction"]
        kpga["Keypoint Position-Guided Attention"]
        matcher["OmniGlue Matcher: Feature Matching"]
    end
    
    subgraph "Output Matches"
        match_kp0s["match_kp0s: numpy.ndarray[N,2]"]
        match_kp1s["match_kp1s: numpy.ndarray[N,2]"]
        match_confidences["match_confidences: numpy.ndarray[N]"]
    end
    
    image0 --> superpoint
    image1 --> superpoint
    superpoint --> dinov2
    dinov2 --> kpga
    kpga --> matcher
    matcher --> match_kp0s
    matcher --> match_kp1s
    matcher --> match_confidences
```

Sources: [README.md:113-117]()

## Required Model Files

OmniGlue requires three pre-trained models to function properly:

| Model | Path | Description |
|-------|------|-------------|
| SuperPoint | `./models/sp_v6` | Keypoint detector model |
| DINOv2 | `./models/dinov2_vitb14_pretrain.pth` | Foundation model for feature extraction (ViT-B/14 backbone) |
| OmniGlue | `./models/og_export` | Feature matching model |

```mermaid
graph TD
    OmniGlueClass["OmniGlue Class"] --> sp_model["sp_model (SuperPoint)"]
    OmniGlueClass --> dino_model["dino_model (DINOv2)"]
    OmniGlueClass --> og_model["og_model (OmniGlue Matcher)"]
    
    sp_model --> sp_path["models/sp_v6/*"]
    dino_model --> dino_path["models/dinov2_vitb14_pretrain.pth"]
    og_model --> og_path["models/og_export/*"]
```

Sources: [README.md:70-88]()

## Complete Example

The following example demonstrates a complete workflow using the OmniGlue API, from initialization to processing results:

```python
import omniglue
import numpy as np
from PIL import Image

# Load images
image0 = np.array(Image.open('path/to/image1.jpg'))
image1 = np.array(Image.open('path/to/image2.jpg'))

# Initialize OmniGlue
og = omniglue.OmniGlue(
  og_export='./models/og_export',
  sp_export='./models/sp_v6',
  dino_export='./models/dinov2_vitb14_pretrain.pth',
)

# Find matches
match_kp0s, match_kp1s, match_confidences = og.FindMatches(image0, image1)

# Process the results
print(f"Found {len(match_confidences)} matches.")
print(f"Average confidence: {np.mean(match_confidences)}")

# Filter matches by confidence threshold
high_confidence_mask = match_confidences > 0.8
high_conf_kp0s = match_kp0s[high_confidence_mask]
high_conf_kp1s = match_kp1s[high_confidence_mask]
print(f"Found {len(high_conf_kp0s)} high-confidence matches.")
```

Sources: [README.md:107-117]()

For visualization examples and a walkthrough of the demo application, please refer to the [Demo Walkthrough](#4).

---

# Page: Demo Walkthrough

# Demo Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.py](demo.py)

</details>



This page provides a comprehensive guide to running and understanding the OmniGlue demo script. The demo showcases OmniGlue's feature matching capabilities through a practical example that takes two images as input and produces a visualization of the matched keypoints between them. For details on the API implementation, see [API Reference](#3).

## 1. Demo Overview

The demo script (`demo.py`) demonstrates the core functionality of OmniGlue by:
1. Loading two input images
2. Initializing the OmniGlue model and its dependencies
3. Finding matches between the images
4. Filtering matches based on confidence scores
5. Visualizing and saving the results

```mermaid
flowchart LR
    subgraph "Input"
        img1["Input Image 1"]
        img2["Input Image 2"]
    end
    
    subgraph "OmniGlue Processing"
        load["Load OmniGlue Model"]
        find["FindMatches()"]
        filter["Filter by Confidence"]
    end
    
    subgraph "Output"
        viz["Visualization"]
        save["Save to demo_output.png"]
    end
    
    img1 --> load
    img2 --> load
    load --> find
    find --> filter
    filter --> viz
    viz --> save
```

Sources: [demo.py:18-95](), [README.md:120-133]()

## 2. Running the Demo

The demo can be run from the command line by providing paths to two images:

```bash
python demo.py ./res/demo1.jpg ./res/demo2.jpg
```

The script will process the images and save the visualization to `./demo_output.png`.

### 2.1 Command-Line Arguments

The demo script expects exactly two arguments:
- `<img1_fp>`: Filepath to the first image
- `<img2_fp>`: Filepath to the second image

```mermaid
sequenceDiagram
    participant User
    participant Demo as "demo.py"
    participant OG as "OmniGlue"
    
    User->>Demo: Execute with image paths
    Demo->>Demo: Validate arguments
    Demo->>Demo: Load images
    Demo->>OG: Initialize models
    Demo->>OG: Call FindMatches()
    OG-->>Demo: Return matches & confidences
    Demo->>Demo: Filter by confidence
    Demo->>Demo: Visualize matches
    Demo-->>User: Save visualization
```

Sources: [demo.py:28-36](), [README.md:126-129]()

## 3. Detailed Execution Flow

### 3.1 Loading Images

The demo first loads the input images using PIL and converts them to RGB format:

```python
image0 = np.array(Image.open(argv[1]).convert("RGB"))
image1 = np.array(Image.open(argv[2]).convert("RGB"))
```

Sources: [demo.py:38-41]()

### 3.2 Initializing OmniGlue

The script initializes the OmniGlue model with paths to the required model weights:

```python
og = omniglue.OmniGlue(
    og_export="./models/og_export",
    sp_export="./models/sp_v6",
    dino_export="./models/dinov2_vitb14_pretrain.pth",
)
```

This loads:
- OmniGlue matcher model
- SuperPoint for keypoint detection
- DINOv2 for feature extraction

Sources: [demo.py:44-51]()

### 3.3 Finding Matches

The core function call `FindMatches()` processes the input images and returns:
- `match_kp0`: (N, 2) array of (x,y) coordinates in image0
- `match_kp1`: (N, 2) array of (x,y) coordinates in image1
- `match_confidences`: N-dim array of confidence scores for each match

```python
match_kp0, match_kp1, match_confidences = og.FindMatches(image0, image1)
```

Sources: [demo.py:54-59]()

### 3.4 Filtering Matches by Confidence

Not all matches are of equal quality. The demo filters matches based on a confidence threshold:

```python
match_threshold = 0.02  # Choose any value [0.0, 1.0)
keep_idx = []
for i in range(match_kp0.shape[0]):
    if match_confidences[i] > match_threshold:
        keep_idx.append(i)
```

The default threshold is set to 0.02, but this can be adjusted based on your needs.

Sources: [demo.py:62-72]()

### 3.5 Visualizing Results

Finally, the demo visualizes the filtered matches using a utility function and saves the output:

```python
viz = utils.visualize_matches(
    image0,
    image1,
    match_kp0,
    match_kp1,
    np.eye(num_filtered_matches),
    show_keypoints=True,
    highlight_unmatched=True,
    title=f"{num_filtered_matches} matches",
    line_width=2,
)
plt.imsave("./demo_output.png", viz)
```

Sources: [demo.py:75-91]()

## 4. Understanding the Output

### 4.1 Visualization Interpretation

The output visualization (`demo_output.png`) shows:

1. The two input images side by side
2. Keypoints detected in each image
3. Lines connecting matched keypoints across images
4. A title showing the number of matches found

```mermaid
graph TB
    subgraph "demo_output.png"
        image0["Left Image<br>(Source)"]
        image1["Right Image<br>(Target)"]
        
        subgraph "Key Elements"
            kp0["Keypoints in<br>Source Image"]
            kp1["Keypoints in<br>Target Image"]
            lines["Connection Lines<br>Between Matches"]
            title["Title: Number of Matches"]
        end
    end
    
    kp0 --> image0
    kp1 --> image1
    lines --> image0
    lines --> image1
    title --> image0
```

Sources: [demo.py:75-91](), [README.md:132-133]()

### 4.2 Sample Output

The README includes an example of the expected output:

![demo_output.png](res/demo_output.png)

In this visualization:
- Each colored dot represents a keypoint
- Lines connect corresponding keypoints across images
- The visual pattern of lines provides insight into the geometric relationship between the images

Sources: [README.md:132-133]()

## 5. Demo Customization

### 5.1 Using Custom Images

To use your own images, simply replace the image paths in the command:

```bash
python demo.py /path/to/your/image1.jpg /path/to/your/image2.jpg
```

The images should be:
- Readable by PIL
- Preferably in RGB format
- Of reasonable size (very large images will increase processing time)

Sources: [demo.py:28-36](), [README.md:123-124]()

### 5.2 Adjusting Confidence Threshold

You can modify the confidence threshold by editing line 63 in `demo.py`:

```python
match_threshold = 0.02  # Choose any value [0.0, 1.0)
```

- Higher threshold: Fewer but more reliable matches
- Lower threshold: More matches but potentially lower quality

Sources: [demo.py:63]()

### 5.3 Visualization Parameters

The visualization can be customized by modifying parameters in the `visualize_matches` function call:

```python
viz = utils.visualize_matches(
    image0,
    image1,
    match_kp0,
    match_kp1,
    np.eye(num_filtered_matches),
    show_keypoints=True,       # Show or hide keypoints
    highlight_unmatched=True,  # Highlight keypoints without matches
    title=f"{num_filtered_matches} matches",  # Custom title
    line_width=2,              # Width of connection lines
)
```

Sources: [demo.py:76-86]()

## 6. Relationship to Overall System

The demo script showcases the core functionality of OmniGlue in a simplified workflow. Here's how it relates to the larger system:

```mermaid
graph TD
    subgraph "Demo Script Flow"
        demo["demo.py"]
        --> load_og["Initialize OmniGlue"]
        --> find["FindMatches()"]
        --> viz["Visualize"]
    end
    
    subgraph "OmniGlue Internal Components"
        og["OmniGlue Class"]
        --> sp["SuperPoint<br>Keypoint Detection"]
        --> dino["DINOv2<br>Feature Extraction"]
        --> ogm["OmniGlue Matcher"]
        --> results["Match Results"]
    end
    
    find ==> og
    og ==> results
    results ==> viz
```

The demo provides a straightforward interface to the sophisticated feature matching pipeline that combines SuperPoint for keypoint detection, DINOv2 for rich feature extraction, and the OmniGlue matcher for finding robust correspondences between images.

Sources: [demo.py:44-56](), [README.md:34-56]()

## 7. Troubleshooting

Common issues and solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ValueError: Incorrect command line usage` | Wrong number of arguments | Provide exactly two image paths |
| `ValueError: Image filepath doesn't exist` | Invalid image path | Check that the file exists and path is correct |
| Missing model files | Models not downloaded | Follow the installation instructions in [Installation Guide](#2) |
| No or few matches found | Images too different | Try images with more visual overlap |
| Slow performance | Large images | Resize images before processing |

Sources: [demo.py:28-36]()

---

# Page: Understanding Demo Output

# Understanding Demo Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [res/demo1.jpg](res/demo1.jpg)
- [res/demo2.jpg](res/demo2.jpg)
- [res/demo_output.png](res/demo_output.png)

</details>



This page explains how to interpret the visualization produced by the OmniGlue demo script. The focus is on understanding the visual representation of feature matches between two images, not on how to run the demo (for that, see [Demo Walkthrough](#4)). By the end of this guide, you should be able to interpret the demo output visualization and assess the quality of the matches found by OmniGlue.

## Visualization Data Flow

Before diving into the output interpretation, it's helpful to understand how the data flows from input images to the final visualization:

```mermaid
flowchart TD
    A["Input Images"] --> B["Keypoint Detection (SuperPoint)"]
    B --> C["Feature Extraction (DINOv2)"]
    C --> D["Feature Matching (OmniGlue Matcher)"]
    D --> E["Confidence Scoring"]
    E --> F["Visualization Rendering"]
    F --> G["Demo Output Image"]
```

Sources: 
- System architecture from the repository overview

## Components of the Demo Output

The demo output visualization (res/demo_output.png) shows the two input images with detected keypoints and the matches found between them:

```mermaid
graph LR
    subgraph "Source Image"
        SK["Source Keypoints"] 
    end
    
    subgraph "Target Image"
        TK["Target Keypoints"]
    end
    
    SK --> |"Match Lines"| TK
    
    subgraph "Legend"
        HC["High Confidence Match"]
        MC["Medium Confidence Match"] 
        LC["Low Confidence Match"]
    end
```

Sources:
- res/demo_output.png

### 1. Input Images

The visualization displays the two input images side by side:
- The source image (typically on the left)
- The target image (typically on the right)

These are the images loaded by the demo script, usually from the `res/` directory (such as demo1.jpg and demo2.jpg).

Sources:
- Repository structure shows demo images in res/ directory

### 2. Detected Keypoints

Small dots on both images represent keypoints detected by SuperPoint. These are distinctive points in the image that:
- Have strong visual features
- Are likely to be recognizable across different viewpoints
- Serve as candidates for matching

The number of keypoints can vary based on the image content and detection parameters. In OmniGlue, the keypoint detection is handled by the SuperPoint module.

Sources:
- Repository architecture showing SuperPoint as the keypoint detector

### 3. Matched Features

Lines connecting keypoints between the two images represent matches found by OmniGlue. Each line connects a keypoint in the source image to its corresponding keypoint in the target image. These matches indicate points that the system believes represent the same real-world point or feature seen from different viewpoints.

The OmniGlue matcher leverages both SuperPoint keypoints and DINOv2 features to establish these correspondences.

Sources:
- System architecture showing the OmniGlue matcher component

### 4. Confidence Visualization

Each match has an associated confidence score that indicates how certain the system is about the correctness of the match. In the demo output, this is typically represented through:
- Line thickness: Thicker lines for higher confidence matches
- Line opacity: More opaque lines for higher confidence matches

The confidence scores are directly provided by the OmniGlue matcher along with the matches themselves.

Sources:
- FindMatches method returning confidence scores along with matches

## Interpreting the Results

When analyzing the demo output, consider the following aspects to assess the quality of the feature matching:

### 1. Match Density and Distribution

**Good signs:**
- Matches are well-distributed across overlapping regions of the images
- Number of matches is proportional to the amount of overlap between images

**Concerning signs:**
- Matches clustered in only a small region despite larger overlap
- Very few matches overall, especially in textured areas

### 2. Geometric Consistency

**Good signs:**
- Matches follow a consistent geometric pattern
- Lines are roughly parallel or follow a clear perspective transformation

**Concerning signs:**
- Random, scattered match directions
- Matches that violate geometric constraints (e.g., crossing match lines)

### 3. Confidence Analysis

**Good signs:**
- Many high-confidence matches (represented by more prominent lines)
- High-confidence matches distributed across the images

**Concerning signs:**
- Mostly low-confidence matches
- High-confidence matches clustered in only a few areas

## Match Quality Assessment

OmniGlue's foundation model guidance helps it generalize across different domains. When evaluating the output, pay attention to:

### Feature Type Distribution

Table: Types of features that typically match well

| Feature Type | Typical Quality | OmniGlue Advantage |
|--------------|----------------|---------------------|
| Corners | Very good | Enhanced with DINOv2 semantic understanding |
| Edges | Moderate | Better than traditional methods |
| Textured regions | Good | Strong performance across domains |
| Repeated patterns | Challenging | Improved with foundation model guidance |
| Low-texture areas | Poor | Limited improvement possible |

### Scene-Specific Considerations

```mermaid
graph TD
    A["Match Quality Factors"] --> B["Scene Type"]
    A --> C["Viewpoint Change"]
    A --> D["Illumination Difference"]
    A --> E["Domain Gap"]
    
    B --> B1["Structural: High quality"]
    B --> B2["Natural: Good quality"]
    B --> B3["Low-texture: Lower quality"]
    
    C --> C1["Small: Excellent matches"]
    C --> C2["Medium: Good matches"]
    C --> C3["Large: Fewer reliable matches"]
    
    D --> D1["Consistent: High quality"]
    D --> D2["Different: DINOv2 helps maintain quality"]
    
    E --> E1["Small: Very good performance"]
    E --> E2["Large: OmniGlue outperforms traditional methods"]
```

Sources:
- System architecture and OmniGlue's design for generalizability

## Common Patterns and Use Cases

### Successful Matching Scenarios

1. **Viewpoint Changes**: OmniGlue is designed to handle changes in viewpoint between images. Successful matches will maintain their geometric relationship despite perspective changes.

2. **Scale Differences**: When images are taken from different distances, matches should still connect corresponding points, though the distribution might be affected by the scale change.

3. **Illumination Variations**: The system should be robust to moderate changes in lighting conditions, maintaining correct matches despite lighting differences.

### Challenging Scenarios

1. **Repetitive Patterns**: Images with repeated textures or patterns can lead to ambiguous matches. Look for inconsistencies in the geometric arrangement of matches.

2. **Textureless Regions**: Areas with minimal texture often have few or no keypoints, resulting in sparse matching in those regions.

3. **Extreme Viewpoint Changes**: Very large differences in viewpoint can reduce matching performance, resulting in fewer correct matches.

## Advanced Interpretation

For more advanced analysis of the matches, consider:

1. **Inlier Ratio**: The proportion of correct matches out of all proposed matches. While not explicitly visualized, this can be inferred by examining the geometric consistency of the matches.

2. **Feature Coverage**: How well the matches cover the overlapping regions of the images. Good coverage indicates robust feature extraction and matching.

3. **Transformation Consistency**: Whether the matches could define a consistent geometric transformation between the images (e.g., homography, fundamental matrix).

## Conclusion

The demo output visualization provides a powerful way to assess OmniGlue's performance on your specific image pairs. By understanding how to interpret the visualization components and patterns, you can evaluate the system's effectiveness for your use case and identify potential challenges or limitations.

For more information on running the demo with different parameters or your own images, refer to the [Demo Walkthrough](#4) section.

Sources:
- System architecture from repository overview
- OmniGlue matcher's functionality as described in the repository structure

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides information for developers who want to contribute to the OmniGlue project. It covers the repository structure, development setup, contribution workflow, and guidelines for making effective contributions. For information about using OmniGlue in your own applications, see [API Reference](#3).

## Repository Structure

OmniGlue is organized as a Python package with a clear separation of code, models, and resources. Understanding this structure is essential for effective contributions.

```mermaid
graph TD
    Root["omniglue/"] --> SRC["src/"]
    Root --> RES["res/"]
    Root --> Models["models/"]
    Root --> Scripts["*.py scripts"]
    Root --> Docs["Documentation files"]
    
    SRC --> OMNI["omniglue/"]
    
    OMNI --> INIT["__init__.py<br/>(Exports OmniGlue class)"]
    OMNI --> EXTRACT["omniglue_extract.py<br/>(Core implementation)"]
    OMNI --> UTILS["utils.py<br/>(Visualization tools)"]
    
    Models --> SP_MODEL["SuperPoint Model<br/>(sp_v6)"]
    Models --> DINO_MODEL["DINOv2 Model<br/>(dinov2_vitb14_pretrain.pth)"]
    Models --> OG_MODEL["OmniGlue Model<br/>(og_export)"]
    
    RES --> DEMO_OUT["Example outputs"]
    RES --> DEMO_IMGS["Demo images"]
    
    Docs --> README["README.md"]
    Docs --> LICENSE["LICENSE"]
    Docs --> CONTRIB["CONTRIBUTING.md"]
    Docs --> CHANGE["CHANGELOG.md"]
```

Sources: [CONTRIBUTING.md](), [CHANGELOG.md]()

### Key Directories and Files

| Directory/File | Purpose |
|----------------|---------|
| `src/omniglue/` | Core implementation of the OmniGlue system |
| `models/` | Pre-trained model weights for SuperPoint, DINOv2, and OmniGlue |
| `res/` | Resource files including demo images and example outputs |
| `*.py` scripts | Demo scripts and utilities (e.g., `demo.py`) |
| `CONTRIBUTING.md` | Guidelines for contributing to the project |
| `CHANGELOG.md` | Version history and release notes |
| `LICENSE` | Apache 2.0 license information |

Sources: [CONTRIBUTING.md](), [CHANGELOG.md](), [LICENSE]()

## Development Setup

Before contributing to OmniGlue, you'll need to set up your development environment.

```mermaid
flowchart LR
    A["Fork repository"] --> B["Clone repository"]
    B --> C["Install dependencies"]
    C --> D["Download model weights"]
    D --> E["Set up pre-commit hooks"]
    E --> F["Ready to develop"]
```

### Recommended Development Environment

1. **Fork and clone the repository**:
   ```
   git clone https://github.com/your-username/omniglue.git
   cd omniglue
   ```

2. **Create a virtual environment**:
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies in development mode**:
   ```
   pip install -e ".[dev]"
   ```

4. **Download required model weights** (if not automatically downloaded):
   - SuperPoint model
   - DINOv2 model
   - OmniGlue model

5. **Set up pre-commit hooks** (if applicable) to ensure code quality checks run before each commit.

## Contribution Workflow

The OmniGlue project follows a standard GitHub workflow for contributions.

```mermaid
sequenceDiagram
    participant Developer
    participant Fork as Your Fork
    participant Origin as Main Repository
    
    Developer->>Fork: Clone repository
    Developer->>Fork: Create feature branch
    Note over Developer: Implement changes
    Developer->>Fork: Commit changes
    Developer->>Fork: Push branch
    Fork->>Origin: Create Pull Request
    Origin->>Origin: Code Review
    Note over Origin: Request changes (if needed)
    Developer->>Fork: Address feedback
    Fork->>Origin: Update PR
    Origin->>Origin: Approve and merge
```

### Step-by-Step Contribution Process

1. **Create a new branch** for your contribution:
   ```
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**, following the coding standards and practices used in the project.

3. **Test your changes** to ensure they work as expected and don't break existing functionality.

4. **Commit your changes** with clear, descriptive commit messages:
   ```
   git commit -m "Add feature: brief description of what you did"
   ```

5. **Push your branch** to your fork:
   ```
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request** against the main repository through GitHub's interface.

7. **Address review feedback** if requested by maintainers.

Sources: [CONTRIBUTING.md:3-24]()

## Contribution Guidelines

OmniGlue follows Google's open-source contribution standards with specific requirements.

### Contributor License Agreement

All contributions to OmniGlue must be accompanied by a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

To sign a CLA:
1. Visit https://cla.developers.google.com/
2. Sign with your Google account
3. You generally only need to submit a CLA once for all Google projects

### Code Reviews

All submissions, including those from project members, require review through GitHub pull requests. The review process ensures code quality and consistency.

### Coding Standards

When contributing to OmniGlue, please follow these practices:

1. **Code Style**: Follow PEP 8 style guidelines for Python code
2. **Documentation**: Include docstrings for all functions, classes, and modules
3. **Testing**: Add appropriate tests for new functionality
4. **Backward Compatibility**: Ensure changes don't break existing functionality

### Community Guidelines

The project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize respect, constructive feedback, and inclusive communication.

Sources: [CONTRIBUTING.md:6-29]()

## Version Control and Release Process

OmniGlue follows semantic versioning and uses a structured approach to managing releases.

```mermaid
graph LR
    A["Development<br/>(Unreleased)"] --> B["Version Bump<br/>(CHANGELOG.md)"]
    B --> C["Create Release Tag<br/>(GitHub)"]
    C --> D["Create Release Notes<br/>(from CHANGELOG)"]
    D --> E["Publish Release"]
    E --> A
```

### CHANGELOG Management

The project uses a structured CHANGELOG format following the [Keep a Changelog](https://keepachangelog.com/) standard:

1. **Unreleased changes** are documented under the `[Unreleased]` section
2. **When releasing a new version**:
   - Create a new section with version number and date: `[x.y.z] - YYYY-MM-DD`
   - Move changes from `[Unreleased]` to the new version section
   - Update version comparison links at the bottom of the file

### Release Process

To release a new version (e.g., from 1.0.0 to 2.0.0):

1. Update `CHANGELOG.md`:
   - Create a new `# [2.0.0] - YYYY-MM-DD` header
   - Add current `[Unreleased]` notes to this section
   - Define the new link URL: `[2.0.0]: https://github.com/google-research/omniglue/compare/v1.0.0...v2.0.0`
   - Update the `[Unreleased]` URL: change from `v1.0.0...HEAD` to `v2.0.0...HEAD`

2. Create and push a git tag for the release
3. GitHub Actions will automate the release process (if configured)

Sources: [CHANGELOG.md:1-31]()

## Code Organization and Architecture

Understanding the code organization is crucial for effective contributions. The following diagram shows the relations between the key components of OmniGlue.

```mermaid
graph TD
    OmniGlue["OmniGlue Class<br/>(__init__.py)"] --> SuperPoint["SuperPoint<br/>(Keypoint Detection)"]
    OmniGlue --> DINOv2["DINOv2<br/>(Feature Extraction)"]
    OmniGlue --> OmniGlueMatcher["OmniGlue Matcher<br/>(Feature Matching)"]
    
    SuperPoint --> KeypointResults["Keypoints"]
    DINOv2 --> FeatureResults["Rich Features"]
    
    KeypointResults --> OmniGlueMatcher
    FeatureResults --> OmniGlueMatcher
    
    OmniGlueMatcher --> MatchResults["Match Results"]
```

### Key Implementation Files

| File | Purpose | Key Components |
|------|---------|----------------|
| `__init__.py` | Exports main class | `OmniGlue` class |
| `omniglue_extract.py` | Core implementation | Feature extraction, matching logic |
| `utils.py` | Utility functions | Visualization, helper functions |

## Licensing

OmniGlue is licensed under the Apache License 2.0, which allows for broad use while maintaining certain protections for contributors.

### Key License Provisions:

- You can freely use, modify, and distribute the code
- You must include the original license and copyright notice
- Contributors grant patent rights to users
- Modified files must carry notices stating that you changed them
- You may add your own copyright statement to modifications

When contributing to OmniGlue, your contributions will be licensed under the same Apache License 2.0 unless explicitly stated otherwise.

Sources: [LICENSE:1-202]()

## Troubleshooting Common Development Issues

When contributing to OmniGlue, you might encounter certain issues. Here are some common problems and their solutions:

| Issue | Solution |
|-------|----------|
| Model weights not loading | Ensure paths are correctly set in configuration files |
| Import errors | Check your Python path includes the repository root |
| Test failures | Run tests with verbose output to identify specific failures |
| Merge conflicts | Pull latest changes from main before creating your PR |

## Further Resources

- For API usage information, see [API Reference](#3)
- For a walkthrough of the demo script, see [Demo Walkthrough](#4)
- For performance characteristics, see [Performance and Capabilities](#6)

---

# Page: Performance and Capabilities

# Performance and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [res/demo_output.png](res/demo_output.png)

</details>



## Purpose
This page documents the performance characteristics and capabilities of OmniGlue, a generalizable feature matching system that uses foundation model guidance to achieve superior matching performance across novel image domains. For information about the system's architecture, see [System Architecture](#1.1), and for API usage details, see [API Reference](#3).

## Performance Highlights

### Cross-Domain Generalization
OmniGlue's most significant advantage is its strong generalization to image domains not seen during training:

- **18.8% relative improvement** on unseen domains compared to directly comparable reference models
- **10.1% relative improvement** over the recent LightGlue method

### Comprehensive Evaluation
OmniGlue has been evaluated on a suite of 6 diverse datasets spanning:
- Scene-level images
- Object-centric images
- Aerial images

This extensive testing demonstrates OmniGlue's ability to perform consistently across varied visual contexts without requiring domain-specific training.

Sources: [README.md:39-54]()

## Technical Architecture Driving Performance

### Domain Generalization Architecture
The following diagram illustrates how OmniGlue achieves its generalization capabilities:

```mermaid
graph TD
    OmniGlueClass["omniglue.OmniGlue class"]
    
    subgraph TrainingDomain["Training Domain"]
        SceneImages["Scene-level Images (MegaDepth dataset)"]
    end
    
    subgraph TestDomains["Test Domains (Novel/Unseen)"]
        ObjectImages["Object-centric Images"]
        AerialImages["Aerial Images"]
        OtherDomains["Other Novel Domains"]
    end
    
    OmniGlueClass -->|"Trained on"| SceneImages
    OmniGlueClass -->|"Generalizes to"| ObjectImages
    OmniGlueClass -->|"Generalizes to"| AerialImages
    OmniGlueClass -->|"Generalizes to"| OtherDomains
    
    subgraph CodeComponents["Enabling Components in Code"]
        SuperPoint["SuperPoint (models/sp_v6)"]
        DINOv2["DINOv2 (models/dinov2_vitb14_pretrain.pth)"]
        OGMatcher["OmniGlue Matcher (models/og_export)"]
    end
    
    SuperPoint --> OmniGlueClass
    DINOv2 --> OmniGlueClass
    OGMatcher --> OmniGlueClass
```

OmniGlue leverages three key pre-trained models:

1. **SuperPoint** (`models/sp_v6`): Provides reliable keypoint detection
2. **DINOv2** (`models/dinov2_vitb14_pretrain.pth`): A vision foundation model that supplies rich feature representations with broad knowledge
3. **OmniGlue Matcher** (`models/og_export`): Specialized matcher that integrates foundation model features

Sources: [README.md:70-94]()

### Feature Matching Process Flow
This diagram shows the data flow during the OmniGlue matching process:

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant OG as "omniglue.OmniGlue"
    participant SP as "SuperPoint (sp_v6)"
    participant DINO as "DINOv2 (dinov2_vitb14_pretrain.pth)"
    participant OGM as "OmniGlue Matcher (og_export)"
    
    User->>OG: FindMatches(image0, image1)
    OG->>SP: Detect keypoints
    SP-->>OG: keypoints0, keypoints1
    OG->>DINO: Extract rich features
    DINO-->>OG: features0, features1
    OG->>OGM: Match with foundation model guidance
    OGM-->>OG: matches, confidences
    OG-->>User: match_kp0s, match_kp1s, match_confidences
    
    Note over OG,OGM: 18.8% better on unseen domains vs. reference models
    Note over OG,OGM: 10.1% better than LightGlue
```

When the `FindMatches` method of the `omniglue.OmniGlue` class is called:

1. SuperPoint detects keypoints in both input images
2. DINOv2 extracts rich feature representations
3. OmniGlue Matcher establishes correspondences using foundation model guidance
4. The matching results are returned as coordinates and confidence scores

Sources: [README.md:96-118]()

## Key Technical Innovations

### Performance-Enhancing Components

```mermaid
flowchart TD
    subgraph OmniGluePipeline["OmniGlue Pipeline (omniglue.OmniGlue.FindMatches)"]
        KeypointDetection["Keypoint Detection (SuperPoint)"]
        FeatureExtraction["Foundation Model Feature Extraction (DINOv2)"]
        KeypointAttention["Keypoint Position-Guided Attention"]
        FeatureMatching["Feature Matching (OmniGlue Matcher)"]
    end
    
    KeypointDetection --> FeatureExtraction
    FeatureExtraction --> KeypointAttention
    KeypointAttention --> FeatureMatching
    
    subgraph PerformanceAdvantages["Performance Advantages"]
        DomainGeneralization["Domain Generalization (+18.8% on novel domains)"]
        FeatureDisentanglement["Feature Disentanglement (spatial vs. appearance)"]
        CrossDomainMatching["Cross-Domain Matching (6 diverse datasets)"]
    end
    
    FeatureExtraction --> DomainGeneralization
    KeypointAttention --> FeatureDisentanglement
    FeatureMatching --> CrossDomainMatching
```

Two key technical innovations drive OmniGlue's performance advantages:

### 1. Foundation Model Guidance
OmniGlue leverages DINOv2, a state-of-the-art vision foundation model, providing:

- Rich semantic understanding transferred from broad pre-training data
- More expressive visual feature representations
- Enhanced ability to handle appearance variations across domains

### 2. Keypoint Position-Guided Attention
This novel attention mechanism:

- Disentangles spatial information from appearance information
- Creates enhanced matching descriptors
- Improves matching robustness across visual domains

Sources: [README.md:47-54]()

## Performance Metrics Summary
The performance improvements of OmniGlue are significant:

| Metric | OmniGlue Improvement |
|--------|---------------------|
| Relative gain on unseen domains vs. reference models | +18.8% |
| Relative gain vs. LightGlue | +10.1% |
| Number of diverse test datasets | 6 |

Sources: [README.md:50-54]()

## Optimal Use Cases
OmniGlue's performance characteristics make it particularly well-suited for:

- Cross-domain feature matching without domain-specific fine-tuning
- Applications requiring robust performance on novel image types
- Scenarios with significant appearance variations between images
- Computer vision tasks requiring reliable keypoint matching between diverse images

## Technical Requirements
To achieve the documented performance, OmniGlue requires three specific model components:
- SuperPoint for keypoint detection (`models/sp_v6`)
- DINOv2 for feature extraction (`models/dinov2_vitb14_pretrain.pth`)
- OmniGlue matching model (`models/og_export`)

Sources: [README.md:70-94]()