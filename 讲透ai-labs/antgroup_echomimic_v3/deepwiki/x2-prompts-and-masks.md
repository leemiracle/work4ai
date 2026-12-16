<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · extra page Prompts and Masks · fetched 2026-11-19 -->

# Prompts and Masks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy](datasets/echomimicv3_demos/masks/demo_ch_man_01.npy)
- [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy](datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy)
- [datasets/echomimicv3_demos/masks/here put face masks](datasets/echomimicv3_demos/masks/here put face masks)
- [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt](datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt)
- [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt](datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt)

</details>



This document covers the text prompts and face mask data used as control inputs for EchoMimicV3 animation generation. Text prompts provide detailed descriptions of desired gestures, expressions, and movements, while face masks define spatial regions for face-specific processing. These inputs work together with audio samples (see [4.2.1](#4.2.1)) and reference images (see [4.2.2](#4.2.2)) to control the animation generation process.

## Text Prompt Structure

Text prompts in EchoMimicV3 follow a structured format that describes multiple aspects of the desired animation in detail. The prompts are organized into specific categories that correspond to different aspects of human movement and appearance.

### Prompt Categories

The demonstration prompts contain the following structured sections:

| Category | Description | Purpose |
|----------|-------------|---------|
| **Gesture, Body, Face Expressions and Movements** | Primary section containing movement descriptions | Controls animation dynamics |
| **Hands and Fingers Movements** | Detailed hand gesture descriptions | Fine-grained hand animation control |
| **Body Positions and Posture** | Torso and overall body positioning | Body pose and stability |
| **Body Coverage in Frame** | Visibility and framing information | Camera composition guidance |
| **Face Expressions Change** | Facial expression descriptions | Facial animation control |
| **Eyes Movement** | Eye gaze and movement patterns | Eye animation specificity |
| **Head Movement** | Head positioning and motion | Head pose control |
| **Jewelry/Accessories** | Descriptive details of worn items | Visual consistency |
| **Background** | Scene and environment description | Context setting |
| **Clothing** | Apparel and styling details | Visual appearance |
| **Overall Description** | Summary and context | High-level animation intent |

### Example Prompt Analysis

The demo prompts demonstrate comprehensive movement descriptions. For instance, `demo_ch_man_01.txt` describes:

- **Hand gestures**: "Hands are open with palms facing up, fingers slightly spread apart"
- **Progressive movement**: "Hands move closer together, fingers interlocking briefly before spreading out again"
- **Contextual behavior**: "Individual appears to be speaking or explaining something"
- **Environmental context**: "Modern, tech-oriented setting with shelves holding various items"

**Prompt Input Flow Diagram**
```mermaid
flowchart TD
    PromptFile["demo_ch_man_01.txt<br/>demo_ch_woman_04.txt"]
    TextContent["Text Content"]
    Categories["Structured Categories"]
    
    subgraph "Prompt Categories"
        Gestures["Hands and Fingers Movements"]
        Body["Body Positions and Posture"]
        Face["Face Expressions Change"]
        Eyes["Eyes Movement"]
        Head["Head Movement"]
        Context["Background/Clothing/Overall"]
    end
    
    subgraph "Text Processing Pipeline"
        Tokenizer["T5 Tokenizer"]
        TextEncoder["WanT5EncoderModel"]
        TextEmbeddings["Text Embeddings"]
    end
    
    subgraph "Animation Control"
        Pipeline["WanFunInpaintAudioPipeline"]
        Generation["Animation Generation"]
    end
    
    PromptFile --> TextContent
    TextContent --> Categories
    Categories --> Gestures
    Categories --> Body
    Categories --> Face
    Categories --> Eyes
    Categories --> Head
    Categories --> Context
    
    Categories --> Tokenizer
    Tokenizer --> TextEncoder
    TextEncoder --> TextEmbeddings
    TextEmbeddings --> Pipeline
    Pipeline --> Generation
```

Sources: [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1-1](), [datasets/echomimicv3_demos/prompts/demo_ch_woman_04.txt:1-1]()

## Face Mask Data Format

Face masks are stored as NumPy arrays containing coordinate information for face region processing. These masks define spatial boundaries and reference points for face-specific animation control.

### Mask Data Structure

The demonstration mask files use the following format:

| Property | Value | Description |
|----------|-------|-------------|
| **File Format** | `.npy` | NumPy binary format |
| **Data Type** | `<i8` | 64-bit signed integer |
| **Array Shape** | `(6,)` | Six-element coordinate array |
| **Fortran Order** | `False` | C-style memory layout |

### Coordinate System

Each mask file contains a 6-element array representing face region coordinates. The coordinate values observed in the demo files:

**demo_ch_man_01.npy coordinates:**
- Values: [69, 229, 79, 0, 229, 0] (approximate, from binary data)

**demo_ch_woman_04.npy coordinates:** 
- Values: [119, 180, 44, 180, 180, 0] (approximate, from binary data)

These coordinates likely represent bounding box parameters (x, y, width, height) or landmark points for face region identification.

**Mask Data Processing Flow**
```mermaid
flowchart TD
    MaskFiles["demo_ch_man_01.npy<br/>demo_ch_woman_04.npy"]
    NumpyLoader["np.load()"]
    CoordinateArray["6-element int64 array"]
    
    subgraph "Coordinate Interpretation"
        BoundingBox["Face Bounding Box"]
        LandmarkPoints["Face Landmark Points"]
        RegionMask["Spatial Region Mask"]
    end
    
    subgraph "Pipeline Integration"
        MaskProcessor["Face Mask Processor"]
        WanTransformer3D["WanTransformer3D"]
        SpatialAttention["Spatial Attention Mechanism"]
    end
    
    subgraph "Animation Control"
        FaceRegion["Face Region Targeting"]
        ExpressionControl["Expression Control"]
        LipSync["Lip Synchronization"]
    end
    
    MaskFiles --> NumpyLoader
    NumpyLoader --> CoordinateArray
    CoordinateArray --> BoundingBox
    CoordinateArray --> LandmarkPoints
    CoordinateArray --> RegionMask
    
    BoundingBox --> MaskProcessor
    LandmarkPoints --> MaskProcessor
    RegionMask --> MaskProcessor
    
    MaskProcessor --> WanTransformer3D
    WanTransformer3D --> SpatialAttention
    SpatialAttention --> FaceRegion
    SpatialAttention --> ExpressionControl
    SpatialAttention --> LipSync
```

Sources: [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2](), [datasets/echomimicv3_demos/masks/demo_ch_woman_04.npy:1-2]()

## Integration with Animation Pipeline

Text prompts and face masks work together as control inputs to the `WanFunInpaintAudioPipeline`. The prompts provide semantic guidance while masks provide spatial constraints for face-specific processing.

### Multi-Modal Control Flow

**Combined Input Processing Architecture**
```mermaid
flowchart TD
    subgraph "Input Sources"
        TextPrompt["Text Prompt Files<br/>(.txt)"]
        FaceMasks["Face Mask Arrays<br/>(.npy)"]
        AudioInput["Audio Samples<br/>(.wav)"]
        RefImages["Reference Images<br/>(.jpg/.png)"]
    end
    
    subgraph "Feature Extraction"
        T5Encoder["WanT5EncoderModel<br/>Text → Embeddings"]
        MaskLoader["np.load()<br/>Coordinates → Array"]
        Wav2Vec["Wav2Vec2Model<br/>Audio → Features"]
        CLIPEncoder["CLIPModel<br/>Image → Features"]
    end
    
    subgraph "Attention Mechanisms"
        TextAttention["Text-guided Attention"]
        SpatialAttention["Mask-guided Spatial Attention"]
        AudioAttention["Audio-visual Attention"]
        CrossModalAttention["Cross-modal Fusion"]
    end
    
    subgraph "Generation Control"
        WanTransformer["WanTransformer3D<br/>Audio-Mask Model"]
        VAEDecoder["AutoencoderKLWan<br/>Latent → Video"]
        OutputVideo["Generated Animation"]
    end
    
    TextPrompt --> T5Encoder
    FaceMasks --> MaskLoader
    AudioInput --> Wav2Vec
    RefImages --> CLIPEncoder
    
    T5Encoder --> TextAttention
    MaskLoader --> SpatialAttention
    Wav2Vec --> AudioAttention
    CLIPEncoder --> CrossModalAttention
    
    TextAttention --> WanTransformer
    SpatialAttention --> WanTransformer
    AudioAttention --> WanTransformer
    CrossModalAttention --> WanTransformer
    
    WanTransformer --> VAEDecoder
    VAEDecoder --> OutputVideo
```

Sources: [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1-1](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2]()

### Control Parameter Relationships

The combination of prompts and masks enables fine-grained control over different aspects of animation generation:

| Control Type | Prompt Contribution | Mask Contribution | Combined Effect |
|--------------|-------------------|-------------------|-----------------|
| **Facial Expressions** | Semantic expression description | Face region boundaries | Targeted facial animation |
| **Lip Synchronization** | Speech context and mouth movements | Mouth region coordinates | Audio-visual lip sync |
| **Eye Movements** | Gaze direction and patterns | Eye region coordinates | Precise eye animation |
| **Head Positioning** | Head movement descriptions | Head boundary definition | Controlled head motion |
| **Gesture Consistency** | Hand and body gesture details | Face stability reference | Coordinated full-body animation |

The mask data provides spatial constraints that ensure face-specific processing occurs in the correct regions, while text prompts provide the semantic guidance for what should happen in those regions.

## Demo Dataset Structure

The demonstration dataset provides paired examples showing how prompts and masks work together for different subjects and scenarios.

**Demo Dataset Organization**
```mermaid
flowchart TD
    DemoRoot["datasets/echomimicv3_demos/"]
    
    subgraph "Prompts Directory"
        PromptsDir["prompts/"]
        ManPrompt["demo_ch_man_01.txt"]
        WomanPrompt["demo_ch_woman_04.txt"]
    end
    
    subgraph "Masks Directory"
        MasksDir["masks/"]
        ManMask["demo_ch_man_01.npy"]
        WomanMask["demo_ch_woman_04.npy"]
        MaskPlaceholder["here put face masks"]
    end
    
    subgraph "Paired Examples"
        Example1["Chinese Male Demo<br/>Gesturing + Tech Context"]
        Example2["Chinese Female Demo<br/>Professional + Studio Setting"]
    end
    
    DemoRoot --> PromptsDir
    DemoRoot --> MasksDir
    
    PromptsDir --> ManPrompt
    PromptsDir --> WomanPrompt
    
    MasksDir --> ManMask
    MasksDir --> WomanMask
    MasksDir --> MaskPlaceholder
    
    ManPrompt -.->|"Paired with"| ManMask
    WomanPrompt -.->|"Paired with"| WomanMask
    
    ManPrompt --> Example1
    ManMask --> Example1
    WomanPrompt --> Example2
    WomanMask --> Example2
```

Sources: [datasets/echomimicv3_demos/prompts/demo_ch_man_01.txt:1-1](), [datasets/echomimicv3_demos/masks/demo_ch_man_01.npy:1-2](), [datasets/echomimicv3_demos/masks/here put face masks:1-2]()

The paired structure ensures that each text prompt has a corresponding face mask, enabling consistent control over both semantic content and spatial processing for each demonstration scenario.

---

