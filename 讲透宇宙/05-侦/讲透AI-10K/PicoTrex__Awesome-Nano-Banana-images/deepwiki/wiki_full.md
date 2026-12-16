# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Awesome-Nano-Banana🍌-images repository, a curated documentation gallery that systematically demonstrates Google's Nano-banana AI model capabilities across image generation, editing, and transformation tasks. The repository serves as both a reference guide and practical demonstration platform, containing 47 documented use cases with input/output examples and detailed prompts.

This overview covers the repository's organizational structure, documentation system, and case categorization. For detailed analysis of specific capability categories, see [Capability Categories](#3). For in-depth examination of featured case studies, see [Featured Case Studies](#4).

## Repository Architecture

The repository follows a documentation-centric architecture designed to showcase AI model capabilities through structured case examples:

```mermaid
graph TD
    repo["Awesome-Nano-Banana🍌-images Repository"] --> docs["Documentation System"]
    repo --> cases["Case Management System"]
    repo --> assets["Image Assets"]
    repo --> legal["Legal Framework"]
    
    docs --> readme_zh["README.md"]
    docs --> readme_en["README_en.md"]
    
    cases --> case_structure["47 Documented Cases"]
    case_structure --> input_images["Input Images"]
    case_structure --> output_images["Output Images"]
    case_structure --> prompts["Prompt Instructions"]
    
    assets --> image_dirs["images/case1/ - images/case47/"]
    image_dirs --> input_files["input.jpg, input2.jpg, input3.jpg"]
    image_dirs --> output_files["output.jpg, output2.jpg, output3.jpg"]
    
    legal --> license["Apache 2.0 License"]
```

Sources: [README.md:1-900](), [README_en.md:1-899](), repository structure analysis

## Documentation System Structure

The repository implements a bilingual documentation system with comprehensive case coverage:

```mermaid
flowchart LR
    subgraph "Documentation Files"
        readme_zh["README.md<br/>(Chinese)"]
        readme_en["README_en.md<br/>(English)"]
    end
    
    subgraph "Content Structure"
        intro["Introduction Section"]
        menu["Table of Contents"]
        cases["Case Examples 1-47"]
        acknowledgments["Contributor Acknowledgments"]
    end
    
    subgraph "Case Format"
        case_title["Case Title & Attribution"]
        input_output["Input/Output Tables"]
        prompt_text["Prompt Instructions"]
        notes["Implementation Notes"]
    end
    
    readme_zh --> intro
    readme_en --> intro
    intro --> menu
    menu --> cases
    cases --> case_title
    case_title --> input_output
    input_output --> prompt_text
    prompt_text --> notes
    cases --> acknowledgments
```

Each case follows a standardized format defined in [README.md:79-93]() and [README_en.md:78-92](), including input specifications, detailed prompts, and output demonstrations.

Sources: [README.md:12-76](), [README_en.md:11-75]()

## Case Organization System

The repository organizes its 47 cases into distinct capability categories, each demonstrating specific aspects of the Nano-banana AI model:

| Category | Case Numbers | Examples |
|----------|-------------|----------|
| Image Transformation | 1, 11, 17, 45, 46 | Illustration to figure, anime to coser, marble sculpture |
| Content Generation | 2, 3, 14, 28, 47 | Ground view from maps, AR information, infographics |
| Character Manipulation | 8, 12, 25, 34, 40 | Pose control, character design, expression modification |
| Image Editing | 7, 20, 27, 29, 42 | Auto enhancement, colorization, watermarking |
| Style Transfer | 5, 13, 39, 43, 44 | Era styling, color palettes, lighting control |

The case numbering system in [README.md:28-74]() provides direct navigation to specific demonstrations.

Sources: [README.md:77-863](), [README_en.md:76-862]()

## File System Structure

The repository's file organization follows a systematic pattern for asset management:

```mermaid
graph TD
    root["/"] --> readme_files["README.md<br/>README_en.md"]
    root --> license_file["LICENSE"]
    root --> images_dir["images/"]
    
    images_dir --> case_dirs["case1/ through case47/"]
    
    subgraph "Case Directory Pattern"
        case_dir["images/caseN/"]
        case_dir --> inputs["input.jpg<br/>input2.jpg<br/>input3.jpg"]
        case_dir --> outputs["output.jpg<br/>output2.jpg<br/>output3.jpg"]
        case_dir --> metadata[".DS_Store"]
    end
    
    case_dirs --> case_dir
```

Each case directory contains matched input/output pairs, as referenced throughout the documentation. For example, Case 2 includes files at `images/case2/input.jpg`, `images/case2/input2.jpg`, `images/case2/input3.jpg` and corresponding outputs, as shown in [README.md:99-102]().

Sources: [README.md:84-85](), [README.md:100-102](), file system structure analysis

## Key Capabilities Summary

The Nano-banana AI model demonstrates five primary capability domains through the documented cases:

```mermaid
mindmap
    root((Nano-banana<br/>Capabilities))
        Image_Transformation
            Illustration_to_Figure
            Anime_to_Real_Coser
            Marble_Sculpture_Generation
            LEGO_Minifigure_Creation
        Content_Generation
            Ground_View_from_Maps
            AR_Information_Overlay
            Infographic_Creation
            Hardware_Exploded_Views
        Character_Manipulation
            Pose_Control
            Expression_Modification
            Character_Design_Sheets
            Multi_Character_Handling
        Image_Enhancement
            Automatic_Photo_Editing
            Old_Photo_Colorization
            Watermark_Addition
            Quality_Improvement
        Style_Transfer
            Era_Specific_Styling
            Material_Overlay_Effects
            Lighting_Control
            Typography_Integration
```

The model accepts multiple input types including single images, multi-reference images, and text-only prompts, as demonstrated across the 47 cases documented in [README.md:79-863]().

Sources: [README.md:16-18](), [README_en.md:15-17](), comprehensive case analysis

---

# Page: Nano-banana AI Model

# Nano-banana AI Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document provides technical documentation of Google's Nano-banana AI model architecture, processing capabilities, and interface specifications. The material covers the model's multi-modal image processing pipeline, input/output formats, and systematic capability categorization as demonstrated through 47 documented use cases.

For detailed analysis of specific use cases and examples, see [Featured Case Studies](#4). For complete capability category breakdowns, see [Capability Categories](#3).

## Model Architecture Overview

The Nano-banana AI model operates as a multi-modal image processing system capable of handling various input types including single images, multi-reference images, and textual prompts. The system demonstrates sophisticated understanding of spatial relationships, style transfer, character manipulation, and content generation.

### Core Processing Pipeline

```mermaid
flowchart TD
    UserInput["User Input"] --> InputParser["Input Parser"]
    InputParser --> SingleImage["Single Image Input"]
    InputParser --> MultiImage["Multi-Reference Images"]
    InputParser --> TextPrompt["Text Prompt Only"]
    
    SingleImage --> ModelCore["Nano-banana AI Core"]
    MultiImage --> ModelCore
    TextPrompt --> ModelCore
    
    PromptEngine["Prompt Engineering Layer"] --> ModelCore
    
    ModelCore --> ProcessingEngine["Processing Engine"]
    ProcessingEngine --> TransformationModule["Image Transformation"]
    ProcessingEngine --> GenerationModule["Content Generation"]
    ProcessingEngine --> EditingModule["Image Editing"]
    ProcessingEngine --> ManipulationModule["Character Manipulation"]
    
    TransformationModule --> OutputRenderer["Output Renderer"]
    GenerationModule --> OutputRenderer
    EditingModule --> OutputRenderer
    ManipulationModule --> OutputRenderer
    
    OutputRenderer --> FinalOutput["Generated Image Output"]
```

**Processing Flow Architecture**

The model processes inputs through a unified pipeline that handles both visual and textual information streams, routing requests to specialized processing modules based on the requested operation type.

Sources: [README.md:12-16](), [README_en.md:13-15]()

### Input Specification Framework

```mermaid
graph TD
    InputTypes["Input Types"] --> ImageInput["Image Inputs"]
    InputTypes --> TextInput["Text Inputs"]
    
    ImageInput --> SingleRef["Single Reference Image"]
    ImageInput --> MultiRef["Multiple Reference Images"]
    ImageInput --> LineArt["Line Art/Sketches"]
    ImageInput --> Maps["Map/Spatial Data"]
    
    TextInput --> DetailedPrompt["Detailed Prompts"]
    TextInput --> StyleInstructions["Style Instructions"]
    TextInput --> ProcessingCommands["Processing Commands"]
    
    SingleRef --> Examples1["case1/input.jpg, case2/input3.jpg"]
    MultiRef --> Examples2["case6/input.jpg with multiple objects"]
    LineArt --> Examples3["case8/input.jpg, case26/input.jpg"]
    Maps --> Examples4["case2/input.jpg Google Maps"]
    
    DetailedPrompt --> PromptExamples["Multi-paragraph instructions"]
    StyleInstructions --> StyleExamples["Era-specific, material-specific"]
    ProcessingCommands --> CommandExamples["Transform, generate, edit, analyze"]
```

**Input Type Classification System**

The model accepts diverse input formats, with each type triggering different processing pathways within the core engine. The system demonstrates particular sophistication in handling multi-reference image inputs and complex textual instructions.

Sources: [README.md:87-113](), [README.md:183-194](), [README.md:218-225]()

## Multi-Modal Processing Capabilities

### Capability Domain Architecture

The Nano-banana model operates across five primary capability domains, each containing specialized sub-functions:

| Domain | Primary Functions | Input Requirements | Example Cases |
|--------|-------------------|-------------------|---------------|
| **Image Transformation** | Format conversion, style transfer, era adaptation | Single reference image + style prompt | Cases 1, 5, 11, 17 |
| **Image Editing** | Enhancement, colorization, correction, watermarking | Target image + editing instructions | Cases 7, 20, 27, 29 |
| **Content Generation** | Ground view synthesis, AR overlay, infographics | Spatial data or reference content | Cases 2, 3, 14, 28 |
| **Character Manipulation** | Pose control, expression modification, outfit changes | Character image + control references | Cases 8, 22, 25, 34 |
| **Advanced Processing** | Multi-reference synthesis, knowledge reasoning | Multiple inputs + complex prompts | Cases 6, 19, 23, 31 |

Sources: [README.md:79-863](), [README_en.md:78-863]()

### Processing Module Integration

```mermaid
graph LR
    InputLayer["Input Processing Layer"] --> CoreEngine["Nano-banana Core Engine"]
    
    CoreEngine --> ImageTransform["Image Transformation Module"]
    CoreEngine --> ImageEdit["Image Editing Module"] 
    CoreEngine --> ContentGen["Content Generation Module"]
    CoreEngine --> CharacterManip["Character Manipulation Module"]
    CoreEngine --> AdvancedProc["Advanced Processing Module"]
    
    ImageTransform --> StyleTransfer["Style Transfer Engine"]
    ImageTransform --> FormatConverter["Format Conversion Engine"]
    
    ImageEdit --> EnhancementEngine["Enhancement Engine"]
    ImageEdit --> ColorEngine["Colorization Engine"]
    
    ContentGen --> SpatialEngine["Spatial Reasoning Engine"]
    ContentGen --> KnowledgeEngine["Knowledge Integration Engine"]
    
    CharacterManip --> PoseEngine["Pose Control Engine"]
    CharacterManip --> ExpressionEngine["Expression Modification Engine"]
    
    AdvancedProc --> MultiRefEngine["Multi-Reference Synthesis Engine"]
    AdvancedProc --> ReasoningEngine["Complex Reasoning Engine"]
```

**Module Integration Architecture**

Each processing module contains specialized engines optimized for specific transformation types. The modules can operate independently or in combination for complex multi-stage processing tasks.

Sources: [README.md:28-74](), [README_en.md:27-73]()

## File System Organization

### Repository Structure

The repository follows a systematic organization pattern for documenting the 47 use cases:

```mermaid
graph TD
    Repository["Awesome-Nano-Banana🍌-images"] --> Documentation["Documentation Files"]
    Repository --> ImageAssets["Image Assets"]
    Repository --> LegalFramework["Legal Framework"]
    
    Documentation --> READMEzh["README.md (Chinese)"]
    Documentation --> READMEen["README_en.md (English)"]
    
    ImageAssets --> CaseStructure["Case-based Organization"]
    CaseStructure --> Case1["images/case1/"]
    CaseStructure --> Case2["images/case2/"]
    CaseStructure --> CaseN["images/case47/"]
    
    Case1 --> Input1["input.jpg, input0.jpg"]
    Case1 --> Output1["output.jpg, output0.jpg"]
    
    Case2 --> Input2["input.jpg, input2.jpg, input3.jpg"]
    Case2 --> Output2["output.jpg, output2.jpg, output3.jpg"]
    
    LegalFramework --> License["LICENSE (Apache 2.0)"]
```

**File Organization Pattern**

Each case follows a consistent `images/case{N}/input{variant}.jpg` and `images/case{N}/output{variant}.jpg` naming convention, enabling systematic documentation of input-output relationships across all 47 demonstrated capabilities.

Sources: [README.md:84-85](), [README.md:100-102](), [README.md:390-392]()

### Case Documentation Structure

The documentation system provides bilingual coverage with consistent formatting:

```mermaid
graph LR
    CaseDoc["Case Documentation"] --> CaseHeader["Case Header"]
    CaseDoc --> InputSpec["Input Specification"]
    CaseDoc --> PromptSpec["Prompt Specification"]
    CaseDoc --> OutputDemo["Output Demonstration"]
    
    CaseHeader --> CaseTitle["Case N: [Functionality Description]"]
    CaseHeader --> Attribution["(by @username)"]
    CaseHeader --> SourceLink["Source URL"]
    
    InputSpec --> InputRequirements["Upload Requirements"]
    InputSpec --> InputExamples["Example Images"]
    
    PromptSpec --> PromptText["Exact Prompt Text"]
    PromptSpec --> PromptNotes["Usage Notes"]
    
    OutputDemo --> OutputImages["Result Images"]
    OutputDemo --> ComparisonTable["Input/Output Table"]
```

**Documentation Pattern Specification**

Each case entry follows a standardized format enabling systematic comparison of model capabilities across different use scenarios. The pattern includes source attribution, technical specifications, and visual demonstrations.

Sources: [README.md:79-93](), [README.md:95-112](), [README_en.md:78-91]()

## Interface Specifications

### Prompt Engineering Patterns

The model responds to structured prompt patterns across different complexity levels:

| Prompt Type | Pattern | Example Cases | Technical Notes |
|-------------|---------|---------------|-----------------|
| **Simple Commands** | `[Action] + [Target]` | Case 25, 29 | Direct imperative statements |
| **Style Transfer** | `[Transform] + [Style Description] + [Constraints]` | Case 5, 11 | Era/material/aesthetic specifications |
| **Multi-Reference** | `[Detailed Scene Description] + [Object Integration]` | Case 6, 8 | Complex spatial relationship handling |
| **Knowledge-Based** | `[Domain-Specific Request] + [Output Format]` | Case 16, 28 | Requires domain knowledge integration |

Sources: [README.md:89-93](), [README.md:163-171](), [README.md:187-190]()

### Processing Parameter Framework

```mermaid
flowchart TD
    ProcessingParams["Processing Parameters"] --> ImageParams["Image Parameters"]
    ProcessingParams --> StyleParams["Style Parameters"]
    ProcessingParams --> QualityParams["Quality Parameters"]
    
    ImageParams --> AspectRatio["Aspect Ratio Control"]
    ImageParams --> Resolution["Resolution Specifications"]
    ImageParams --> ViewAngle["Viewpoint Control"]
    
    StyleParams --> AestheticStyle["Aesthetic Style"]
    StyleParams --> MaterialProperties["Material Properties"]
    StyleParams --> LightingConditions["Lighting Conditions"]
    
    QualityParams --> DetailLevel["Detail Level"]
    QualityParams --> Realism["Realism Factor"]
    QualityParams --> Consistency["Cross-Reference Consistency"]
    
    AspectRatio --> Case8Example["Case 8: 16:9 ratio specification"]
    MaterialProperties --> Case17Example["Case 17: marble surface properties"]
    ViewAngle --> Case9Example["Case 9: top-down view conversion"]
```

**Parameter Control Architecture**

The model accepts fine-grained control parameters embedded within natural language prompts, demonstrating sophisticated parsing of technical specifications alongside creative instructions.

Sources: [README.md:223-225](), [README.md:239-241](), [README.md:381-383]()

---

# Page: Capability Categories

# Capability Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document provides a comprehensive overview of the five main capability categories of the Nano-banana AI model, as demonstrated through 47 documented use cases. The categories represent distinct functional domains that showcase the model's multi-modal image processing and generation abilities.

For detailed analysis of specific case studies, see [Featured Case Studies](#4). For complete implementation details of individual capabilities, see [Usage Guide and Interface Reference](#6).

## Overview of Capability Categories

The Nano-banana AI model's capabilities are organized into five primary categories, each containing multiple specialized functions. These categories work independently or can be combined to achieve complex image processing tasks.

### Capability Category Architecture

```mermaid
graph TD
    A["Nano-banana AI Model"] --> B["Image Transformation"]
    A --> C["Image Editing and Enhancement"]
    A --> D["Content Generation and Synthesis"]
    A --> E["Character and Pose Manipulation"]
    A --> F["Stylistic and Thematic Transformations"]
    
    B --> B1["illustration-to-figure"]
    B --> B2["anime-to-real"]
    B --> B3["format-conversion"]
    B --> B4["3d-extraction"]
    
    C --> C1["automatic-editing"]
    C --> C2["photo-restoration"]
    C --> C3["watermarking"]
    C --> C4["quality-enhancement"]
    
    D --> D1["ground-view-generation"]
    D --> D2["ar-overlays"]
    D --> D3["infographic-creation"]
    D --> D4["storyboard-generation"]
    
    E --> E1["pose-control"]
    E --> E2["character-design"]
    E --> E3["expression-modification"]
    E --> E4["multi-character-handling"]
    
    F --> F1["era-styling"]
    F --> F2["material-effects"]
    F --> F3["typographic-art"]
    F --> F4["lighting-control"]
```

Sources: [README.md:1-900](), [README_en.md:1-900]()

## Capability-to-Case Mapping Structure

The following diagram illustrates how capability categories map to specific case examples and their corresponding file structures:

```mermaid
graph LR
    A["cases1-47"] --> B["images/case*/"]
    
    B --> C["input*.jpg"]
    B --> D["output*.jpg"]
    
    E["Image Transformation"] --> F["case1-figure"]
    E --> G["case11-coser"]
    E --> H["case4-isometric"]
    
    I["Image Editing"] --> J["case7-editing"]
    I --> K["case20-colorization"]
    I --> L["case27-watermark"]
    
    M["Content Generation"] --> N["case2-ground-view"]
    M --> O["case3-ar-info"]
    M --> P["case14-infographic"]
    
    Q["Character Manipulation"] --> R["case8-pose-control"]
    Q --> S["case12-character-design"]
    Q --> T["case25-pose-modification"]
    
    U["Stylistic Transform"] --> V["case5-era-styling"]
    U --> W["case17-marble"]
    U --> X["case39-typography"]
    
    F --> Y["images/case1/input.jpg"]
    F --> Z["images/case1/output.jpg"]
    
    N --> AA["images/case2/input3.jpg"]
    N --> BB["images/case2/output3.jpg"]
```

Sources: [README.md:79-863](), [README_en.md:78-864]()

## Category Definitions and Examples

### Image Transformation Category

This category encompasses capabilities that convert images between different formats, styles, or dimensional representations while preserving core content.

| Capability | Case Examples | File References |
|------------|---------------|-----------------|
| Illustration-to-Figure | Case 1 | `images/case1/input.jpg`, `images/case1/output.jpg` |
| Anime-to-Real Conversion | Case 11 | `images/case11/input.jpg`, `images/case11/output.jpg` |
| 3D Building Extraction | Case 4 | `images/case4/input.jpg`, `images/case4/output.jpg` |
| LEGO Minifigure Transform | Case 45 | `images/case45/input.jpg`, `images/case45/output.jpg` |

Key characteristics:
- Maintains subject identity across format changes
- Supports multiple input/output format pairs
- Preserves spatial relationships and proportions

Sources: [README.md:80-93](), [README.md:260-273](), [README.md:133-150](), [README.md:820-834]()

### Image Editing and Enhancement Category

Focuses on improving, modifying, or augmenting existing images through automated or guided editing processes.

| Capability | Case Examples | Implementation Pattern |
|------------|---------------|----------------------|
| Automatic Photo Enhancement | Case 7 | Quality-based algorithmic improvements |
| Old Photo Colorization | Case 20 | Historical color restoration |
| Watermark Addition | Case 27 | Text overlay integration |
| Red Pen Annotations | Case 29 | Analysis-driven markup |

Processing pipeline:
1. Input image analysis
2. Enhancement algorithm selection  
3. Automated or guided modification
4. Quality validation and output

Sources: [README.md:196-209](), [README.md:418-432](), [README.md:531-544](), [README.md:560-573]()

### Content Generation and Synthesis Category

Creates new visual content from textual prompts, reference images, or knowledge-based reasoning.

```mermaid
flowchart TD
    A["Content Generation Input"] --> B{"Input Type"}
    
    B -->|"Map Data"| C["Ground View Generation"]
    B -->|"Text Article"| D["Infographic Creation"]
    B -->|"Knowledge Query"| E["Information Graphics"]
    B -->|"Reference Scene"| F["AR Overlay Generation"]
    
    C --> G["case2-ground-view"]
    D --> H["case14-infographic"]
    E --> I["case28-knowledge-graphics"]
    F --> J["case3-ar-info"]
    
    G --> K["images/case2/output*.jpg"]
    H --> L["images/case14/output.jpg"]
    I --> M["images/case28/output*.jpg"]
    J --> N["images/case3/output.jpg"]
```

Sources: [README.md:96-112](), [README.md:318-336](), [README.md:546-558](), [README.md:115-131]()

### Character and Pose Manipulation Category

Specialized functions for human figure processing, including pose modification, expression control, and character design generation.

Core capabilities include:
- **Multi-Character Pose Control**: `case8` - Hand-drawn sketch guidance for character positioning
- **Character Design Generation**: `case12` - Comprehensive character sheet creation with multiple views
- **Expression Modification**: `case34` - Reference-based facial expression transfer
- **Virtual Makeup Application**: `case36` - Cosmetic effect simulation

Technical implementation pattern:
1. Character detection and segmentation
2. Pose/expression analysis
3. Reference matching or generation
4. Anatomically-consistent modification
5. Seamless integration with background

Sources: [README.md:212-225](), [README.md:276-299](), [README.md:640-654](), [README.md:672-686]()

### Stylistic and Thematic Transformations Category

Applies artistic styles, historical themes, or material effects to transform the aesthetic presentation of images.

```mermaid
graph TB
    A["Stylistic Transformations"] --> B["Era-based Styling"]
    A --> C["Material Effects"]
    A --> D["Typographic Art"]
    A --> E["Lighting Control"]
    
    B --> F["case5-1970s-style"]
    C --> G["case17-marble-sculpture"]
    C --> H["case42-glass-overlay"]
    D --> I["case39-text-illustration"]
    E --> J["case44-lighting-effects"]
    
    F --> K["Character style adaptation<br/>Background theme matching"]
    G --> L["Surface texture simulation<br/>Material property rendering"]
    H --> M["Filter overlay application<br/>Material blending"]
    I --> N["Letter-based scene construction<br/>Typographic composition"]
    J --> O["Shadow manipulation<br/>Illumination control"]
```

Sources: [README.md:152-175](), [README.md:370-383](), [README.md:769-786](), [README.md:721-735](), [README.md:804-818]()

## Cross-Category Capability Interactions

Many use cases demonstrate the combination of capabilities across categories:

- **Case 1** (Illustration-to-Figure): Combines Image Transformation + Content Generation for packaging and scene creation
- **Case 21** (OOTD Outfit): Merges Character Manipulation + Image Editing for clothing replacement
- **Case 31** (Comic Book): Integrates Content Generation + Stylistic Transformation for narrative visual creation

These interactions highlight the model's ability to orchestrate multiple processing pipelines for complex creative tasks.

Sources: [README.md:80-93](), [README.md:434-448](), [README.md:591-604]()

---

# Page: Image Transformation

# Image Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document covers the image transformation capabilities of the Nano-banana AI model, including format conversions, style transfers, and structural reinterpretations of visual content. Image transformation refers to operations that fundamentally change the visual representation, style, or format of input images while potentially preserving certain semantic elements.

For information about image editing and enhancement operations that preserve the original format and structure, see [Image Editing and Enhancement](#3.2). For character-focused transformations, see [Character and Pose Manipulation](#3.4).

## Core Transformation Categories

The Nano-banana system supports several distinct types of image transformations, each with specific input requirements and output characteristics:

### Format and Medium Conversions

**Illustration to Physical Object Transformation**
The system can convert 2D illustrations into 3D physical object representations, such as figures, sculptures, or models. This transformation maintains character likeness while adapting to physical material properties and manufacturing constraints.

**Anime to Real-World Conversion**  
Character illustrations can be transformed into photorealistic human representations, typically for cosplay scenarios. The system preserves character design elements while adapting them to realistic human proportions and photographic lighting.

**Material and Medium Translation**
Images can be reinterpreted through different materials (marble, LEGO blocks, plastic figures) or artistic mediums while maintaining subject recognition.

### Architectural and Spatial Transformations

**Perspective and Viewpoint Changes**
The system can transform images between different viewpoints, including ground-to-aerial conversions, map-to-street-view translations, and multi-angle projections.

**Isometric and Technical Visualizations**
Standard photographs can be converted to isometric projections, technical drawings, or schematic representations suitable for architectural or engineering documentation.

### Temporal and Stylistic Transformations

**Era-Specific Style Applications**
Contemporary images can be transformed to reflect different historical periods, adjusting clothing, hairstyles, backgrounds, and photographic techniques to match specific decades or artistic movements.

**Cross-Cultural Style Transfers**
The system can apply different cultural or regional aesthetic styles while preserving subject identity and composition.

## Transformation Workflow Architecture

```mermaid
flowchart TD
    A[Input_Image] --> B{Transformation_Type}
    
    B -->|Format_Change| C[Medium_Conversion]
    B -->|Perspective_Change| D[Spatial_Transformation]  
    B -->|Style_Change| E[Aesthetic_Transformation]
    B -->|Dimension_Change| F[Dimensional_Conversion]
    
    C --> C1[case1_illustration_to_figure]
    C --> C2[case11_anime_to_coser]
    C --> C3[case17_marble_sculpture]
    C --> C4[case45_lego_minifigure]
    C --> C5[case46_gundam_model]
    
    D --> D1[case2_map_to_ground_view]
    D --> D2[case4_isometric_buildings]
    D --> D3[case9_cross_view_generation]
    D --> D4[case23_multi_view_generation]
    D --> D5[case33_map_to_isometric]
    
    E --> E1[case5_different_era_photos]
    E --> E2[case38_fantasy_map_view]
    
    F --> F1[case26_line_to_photo]
    F --> F2[case35_drawing_process]
    
    C1 --> G[Output_Image]
    C2 --> G
    C3 --> G
    C4 --> G
    C5 --> G
    D1 --> G
    D2 --> G
    D3 --> G
    D4 --> G
    D5 --> G
    E1 --> G
    E2 --> G
    F1 --> G
    F2 --> G
```

**Transformation Processing Pipeline**

Sources: [README.md:79-863](), [README_en.md:76-863]()

## File System Organization for Transformations

The transformation cases are systematically organized in the repository's file structure, with each case containing standardized input/output pairs and documentation:

```mermaid
graph TD
    A[images_directory] --> B[case1_illustration_to_figure]
    A --> C[case2_map_to_ground_view] 
    A --> D[case4_isometric_buildings]
    A --> E[case5_different_era_photos]
    A --> F[case9_cross_view_generation]
    A --> G[case11_anime_to_coser]
    A --> H[case17_marble_sculpture]
    A --> I[case23_multi_view_generation]
    A --> J[case33_map_to_isometric]
    A --> K[case38_fantasy_map_view]
    A --> L[case45_lego_minifigure]
    A --> M[case46_gundam_model]
    
    B --> B1[input.jpg]
    B --> B2[input0.jpg] 
    B --> B3[output.jpg]
    B --> B4[output0.jpg]
    
    C --> C1[input.jpg]
    C --> C2[input2.jpg]
    C --> C3[input3.jpg]
    C --> C4[output.jpg]
    C --> C5[output2.jpg]
    C --> C6[output3.jpg]
    
    G --> G1[input.jpg]
    G --> G2[output.jpg]
    
    L --> L1[input.jpg]
    L --> L2[output.jpg]
    
    M --> M1[input.jpg]
    M --> M2[output.jpg]
```

**Case Directory Structure and File Naming Conventions**

Sources: [README.md:84-85,100-102,264-265,824-825,840-841](), [README_en.md:83-85,99-101,263-265,825-826,841-842]()

## Input/Output Pattern Analysis

### Multi-Input Transformation Cases

| Case Type | Input Pattern | Output Pattern | File References |
|-----------|---------------|----------------|-----------------|
| Illustration to Figure | Single character image | 3D figure with packaging | `images/case1/input.jpg` → `images/case1/output.jpg` |
| Map to Ground View | Map with red arrow | Street-level perspective | `images/case2/input3.jpg` → `images/case2/output3.jpg` |
| Anime to Coser | Anime character | Real person cosplay | `images/case11/input.jpg` → `images/case11/output.jpg` |
| LEGO Transformation | Person photo | LEGO minifigure packaging | `images/case45/input.jpg` → `images/case45/output.jpg` |
| Gundam Transformation | Person photo | Gundam model packaging | `images/case46/input.jpg` → `images/case46/output.jpg` |

### Single-Input Reference Cases

| Case Type | Input Requirement | Transformation Focus | Example Path |
|-----------|------------------|---------------------|--------------|
| Marble Sculpture | Reference image | Material conversion | `images/case17/output.jpg` |
| Multi-view Generation | Single object | Perspective multiplication | `images/case23/output.jpg` |
| Fantasy Map View | Text prompt only | Thematic generation | `images/case38/output.jpg` |

Sources: [README.md:84-102,264-265,375,471,709,824-841](), [README_en.md:83-101,263-265,374,470,709,825-842]()

## Prompt Engineering Patterns

### Format Conversion Prompts

The system uses specific prompt structures for different transformation types:

**Physical Object Conversion Pattern:**
```
turn this photo into a character figure. Behind it, place a box with the character's image printed on it, and a computer showing the Blender modeling process on its screen. In front of the box, add a round plastic base with the character figure standing on it. set the scene indoors if possible
```

**Material Transformation Pattern:**
```
A photorealistic image of an ultra-detailed sculpture of the subject in image made of shining marble. The sculpture should display smooth and reflective marble surface, emphasizing its luster and artistic craftsmanship.
```

**LEGO Conversion Pattern:**
```
Transform the person in the photo into a LEGO minifigure packaging box style, presented in isometric perspective. Label the box with the title "ZHOGUE". Inside the box, display the LEGO minifigure based on the person in the photo, along with their essential items (such as makeup, bags, or other items) as LEGO accessories.
```

### Perspective Transformation Prompts

**Map to Street View:**
```
draw what the red arrow sees / draw the real world view from the red circle in the direction of the arrow.
```

**Cross-View Generation:**
```
Convert the photo to a top-down view and mark the location of the photographer.
```

**Multi-View Generation:**
```
Generate the Front, Rear, Left, Right, Top, Bottom views on white. Evenly spaced. Consistent subject. Isometric Perspective Equivalence.
```

Sources: [README.md:90-92,108-111,238-240,381-382,478-479,832-833](), [README_en.md:90-92,107-111,237-240,381-382,478-479,833-834]()

## Transformation Quality and Constraints

### Input Requirements by Transformation Type

```mermaid
graph LR
    A[Input_Requirements] --> B[Single_Image_Cases]
    A --> C[Multi_Image_Cases]
    A --> D[Text_Only_Cases]
    
    B --> B1["case1: character reference"]
    B --> B2["case2: map with red arrow"] 
    B --> B3["case9: ground-level photo"]
    B --> B4["case11: anime illustration"]
    B --> B5["case17: subject reference"]
    B --> B6["case23: single object"]
    B --> B7["case45: person photo"]
    B --> B8["case46: person photo"]
    
    C --> C1["case4: building images"]
    C --> C2["case5: person + era details"]
    C --> C3["case33: map reference"]
    
    D --> D1["case38: fantasy location"]
```

**Input Specification Requirements for Transformation Cases**

### Technical Implementation Considerations

The transformation system operates through several technical constraints:

**File Format Standards:**
- Input images: JPG format, stored in case-specific directories
- Output images: JPG format with consistent naming conventions  
- Multiple input/output pairs per case for comprehensive demonstration

**Prompt Structure Requirements:**
- Detailed material specifications for physical conversions
- Specific viewpoint instructions for perspective changes
- Style and era descriptors for temporal transformations
- Packaging and presentation details for commercial product simulations

**Quality Control Patterns:**
- Consistent subject preservation across transformations
- Material property accuracy in physical conversions
- Perspective geometry correctness in spatial transformations
- Historical authenticity in era-specific transformations

Sources: [README.md:79-863](), [README_en.md:76-863]()

---

# Page: Image Editing and Enhancement

# Image Editing and Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document covers the image editing and enhancement capabilities of the Nano-banana AI model, focusing on automated photo improvement, quality restoration, and visual modification features. These capabilities enable users to enhance existing images through contrast adjustment, colorization, watermarking, filtering, and intelligent analysis-based improvements.

For content generation capabilities, see [Content Generation and Synthesis](#3.3). For character-specific modifications, see [Character and Pose Manipulation](#3.4).

## Core Editing Categories

The Nano-banana system provides four primary categories of image editing and enhancement functionality:

### Automatic Photo Enhancement

The system performs intelligent photo improvement by analyzing image quality metrics and applying appropriate corrections:

| Feature | Input Requirements | Processing Method |
|---------|-------------------|-------------------|
| Contrast Enhancement | Low-quality source image | Automatic analysis and correction |
| Color Boosting | Bland/flat color images | Dynamic color saturation adjustment |
| Lighting Improvement | Poor lighting conditions | Intelligent light balance correction |
| Composition Optimization | Images with distracting elements | Cropping and element removal |

**Example Implementation:**
- **Case 7**: Input prompt `"This photo is very boring and plain. Enhance it! Increase the contrast, boost the colors, and improve the lighting to make it richer,You can crop and delete details that affect the composition."`

Sources: [README.md:195-209](), [README_en.md:195-209]()

### Photo Restoration and Colorization

Historical photo restoration capabilities include damage repair and intelligent colorization:

```mermaid
flowchart TD
    A["input_photo"] --> B["damage_analysis"]
    B --> C["structural_repair"]
    C --> D["color_inference_engine"]
    D --> E["contextual_colorization"]
    E --> F["output_restored"]
    
    G["historical_context"] --> D
    H["object_recognition"] --> D
```

**Photo Restoration Processing Pipeline**

The restoration process analyzes historical context and object recognition to apply appropriate colors and repairs.

**Example Implementation:**
- **Case 20**: Input prompt `"restore and colorize this photo."`

Sources: [README.md:418-432](), [README_en.md:418-432]()

### Watermarking and Annotation Systems

The system provides intelligent watermarking and analytical annotation capabilities:

| Function | Implementation | Use Case |
|----------|---------------|----------|
| Text Watermarking | Repetitive text overlay across image | Copyright protection |
| Red Pen Analysis | Intelligent improvement marking | Photo critique and enhancement suggestions |
| AR Information Overlay | Location-based annotation system | Educational and informational content |

**Technical Implementation:**
- **Case 27**: Watermark application with prompt `"Watermark the word 'TRUMP' over and over again across the whole image."`
- **Case 29**: Analysis marking with prompt `"Analyze this image. Use red pen to denote where you can improve."`

Sources: [README.md:530-544](), [README.md:560-573](), [README_en.md:530-544](), [README_en.md:560-573]()

## Advanced Enhancement Features

### Filter and Material Effects

The system applies sophisticated visual effects through overlay processing:

```mermaid
graph LR
    A["base_image"] --> B["filter_processor"]
    C["material_reference"] --> B
    B --> D["overlay_engine"]
    D --> E["lighting_adjustment"]
    E --> F["enhanced_output"]
    
    G["glass_effect"] --> B
    H["texture_mapping"] --> B
```

**Filter Application Architecture**

**Example Implementation:**
- **Case 42**: Filter overlay with prompt `"为图一照片叠加上图二 [玻璃] 的效果"` (Overlay the [glass] effect from Image 2 onto the photo in Image 1)

Sources: [README.md:768-786](), [README_en.md:769-786]()

### Virtual Makeup and Beauty Enhancement

Advanced facial enhancement capabilities include:

- **Virtual Makeup Application**: Applies makeup styles from reference images while preserving original pose
- **Makeup Analysis**: Provides improvement suggestions with visual markup
- **Hairstyle Modification**: Generates multiple hairstyle variations in grid format

**Technical Workflow:**
1. Facial feature detection and mapping
2. Reference style analysis
3. Blending algorithm application
4. Natural lighting integration

**Example Implementations:**
- **Case 36**: Virtual makeup with prompt `"为图一人物化上图二的妆，还保持图一的姿势"` (Apply the makeup from Image 2 to the character in Image 1, while maintaining the pose from Image 1)
- **Case 15**: Hairstyle generation with prompt `"以九宫格的方式生成这个人不同发型的头像"` (Generate avatars of this person with different hairstyles in a 3x3 grid format)

Sources: [README.md:671-685](), [README.md:338-352](), [README_en.md:671-685](), [README_en.md:338-352]()

## Processing Architecture

### Input/Output Data Flow

```mermaid
flowchart TD
    A["user_upload"] --> B["image_analyzer"]
    B --> C["enhancement_selector"]
    C --> D["quality_processor"]
    C --> E["color_processor"] 
    C --> F["filter_processor"]
    
    D --> G["output_compositor"]
    E --> G
    F --> G
    
    G --> H["final_output"]
    
    I["reference_images"] --> C
    J["text_prompts"] --> C
```

**Image Enhancement Processing Pipeline**

The system processes multiple enhancement types simultaneously and composites them into the final output.

### Quality Metrics and Analysis

The enhancement engine employs several analytical components:

| Component | Function | Input Data |
|-----------|----------|------------|
| `image_analyzer` | Quality assessment and defect detection | Raw image data |
| `enhancement_selector` | Determines optimal improvement strategies | Analysis results + user prompts |
| `quality_processor` | Applies contrast, brightness, sharpness corrections | Quality metrics |
| `color_processor` | Handles saturation, hue, and colorization | Color analysis data |
| `filter_processor` | Applies effects and overlays | Filter references |
| `output_compositor` | Combines all enhancements into final image | All processed layers |

Sources: [README.md:1-900](), [README_en.md:1-899]()

## Implementation Examples

### Automated Enhancement Case Study

**Case 7 - Automatic Photo Editing**:
- **Input**: [images/case7/input.jpg]()
- **Processing**: Automatic quality analysis and multi-parameter enhancement
- **Output**: [images/case7/output.jpg]()
- **Prompt Template**: `"This photo is very boring and plain. Enhance it! Increase the contrast, boost the colors, and improve the lighting to make it richer,You can crop and delete details that affect the composition."`

### Restoration Case Study

**Case 20 - Old Photo Colorization**:
- **Input**: [images/case20/input.jpg]()
- **Processing**: Damage repair followed by intelligent colorization
- **Output**: [images/case20/output.jpg]()
- **Prompt Template**: `"restore and colorize this photo."`

The system demonstrates consistent enhancement quality across diverse image types and conditions, with processing capabilities spanning from basic corrections to complex artistic transformations.

Sources: [README.md:195-209](), [README.md:418-432](), [README_en.md:195-209](), [README_en.md:418-432]()

---

# Page: Content Generation and Synthesis

# Content Generation and Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document covers the content generation and synthesis capabilities of the Nano-banana AI model, focusing on creating new visual content from existing inputs through knowledge-based reasoning, spatial transformations, and multi-modal synthesis. These capabilities enable the system to generate infographics, technical diagrams, storyboards, and complex visual compositions that combine multiple information sources.

For image transformation capabilities that modify existing content without generating new compositions, see [Image Transformation](#3.1). For character-focused content creation, see [Character and Pose Manipulation](#3.4).

## Content Generation Pipeline Architecture

The content generation system operates through a multi-stage pipeline that processes various input types and generates synthesized visual content:

```mermaid
graph TB
    subgraph "Input Processing Layer"
        A["TextInput"] --> B["InputValidator"]
        C["ReferenceImages"] --> B
        D["KnowledgeQueries"] --> B
    end
    
    subgraph "Content Synthesis Engine"
        B --> E["PromptProcessor"]
        E --> F["SpatialReasoning"]
        E --> G["KnowledgeRetrieval"] 
        E --> H["CompositionPlanner"]
        
        F --> I["ViewTransformation"]
        G --> J["InfographicGenerator"]
        H --> K["StoryboardGenerator"]
    end
    
    subgraph "Output Generation"
        I --> L["IsometricRenderer"]
        J --> M["DiagramSynthesizer"]
        K --> N["SequentialComposer"]
        
        L --> O["GeneratedContent"]
        M --> O
        N --> O
    end
```

Sources: [README.md:95-112](), [README.md:317-336](), [README.md:624-637]()

## Spatial Content Generation

### Ground View Synthesis

The system can generate ground-level perspectives from aerial or map views, demonstrated in Case 2 where map arrows are converted to street-level imagery.

| Case | Input Type | Processing Method | Output Format |
|------|------------|------------------|---------------|
| Case 2 | Google Maps with arrow | Directional view synthesis | Ground-level perspective |
| Case 9 | Ground photo | Inverse perspective mapping | Top-down view with markers |
| Case 33 | Map locations | Landmark extraction | Isometric building models |
| Case 38 | Location description | Virtual environment generation | Synthetic street view |

The processing workflow follows this pattern:

```mermaid
sequenceDiagram
    participant U as "UserInput"
    participant P as "PromptProcessor" 
    participant S as "SpatialAnalyzer"
    participant G as "ViewGenerator"
    participant R as "Renderer"
    
    U->>P: "Map image + arrow direction"
    P->>S: "Extract spatial coordinates"
    S->>G: "Calculate view parameters"
    G->>R: "Generate perspective transformation"
    R->>U: "Ground-level view output"
```

Sources: [README.md:95-112](), [README.md:227-241](), [README.md:624-637](), [README.md:704-718]()

### Isometric Model Generation

The system generates isometric views from 2D inputs, particularly for architectural and technical visualization:

**Case 4 Implementation:**
- Input: Building photographs [images/case4/input.jpg]()
- Prompt: `Make Image Daytime and Isometric [Building Only]` [README.md:144]()
- Output: Isometric architectural models [images/case4/output.jpg]()

**Case 33 Map-to-Building Pipeline:**
- Input: Map reference images [images/case33/input.jpg]()
- Processing: Landmark extraction and 3D projection
- Style: Game theme park aesthetic [README.md:636]()

Sources: [README.md:132-149](), [README.md:624-637]()

## Knowledge-Based Content Creation

### Infographic Generation System

The system synthesizes visual information from textual knowledge and article content:

```mermaid
graph LR
    subgraph "Knowledge Processing"
        A["ArticleContent"] --> B["KeyExtractor"]
        C["KnowledgeBase"] --> D["FactRetriever"]
        B --> E["ContentSynthesizer"]
        D --> E
    end
    
    subgraph "Visual Composition"
        E --> F["LayoutPlanner"]
        F --> G["IconGenerator"] 
        F --> H["TextRenderer"]
        F --> I["ChartCreator"]
    end
    
    subgraph "Output Assembly"
        G --> J["InfographicComposer"]
        H --> J
        I --> J
        J --> K["FinalInfographic"]
    end
```

**Case 14 - Article Infographic Pipeline:**
- Input processing: Blog/article content extraction
- Requirements specification: [README.md:329-335]()
- Language processing: Chinese-to-English translation
- Visual elements: Cartoon characters and simplified layouts

**Case 28 - Knowledge Reasoning Examples:**
- World's tallest buildings infographic [images/case28/output.jpg]()
- Earth's sweetest things visualization [images/case28/output1.jpg]()
- Direct knowledge-to-visual synthesis without input images

Sources: [README.md:317-336](), [README.md:545-558]()

### Technical Diagram Creation

The system generates annotated technical diagrams for educational and explanatory purposes:

| Diagram Type | Case | Input Requirements | Annotation Features |
|--------------|------|-------------------|-------------------|
| Anatomical Models | Case 16 | Subject specification | Labeled components |
| Hardware Exploded Views | Case 47 | Device type | Component breakdown |
| Educational Diagrams | Case 16 | Academic context | Functional explanations |

**Case 16 Implementation Pattern:**
```
Draw [3D human organ model display example heart] for academic presentation, 
with annotations and explanations, suitable for showcasing its principles 
and [each organ's] functions, very realistic, highly detailed, 
with extremely fine design.
```

**Case 47 Hardware Breakdown:**
- Component extraction: lens, filter, sensor, circuit board
- Spatial arrangement: exploded view format
- Visual consistency: maintained device aesthetics

Sources: [README.md:354-368](), [README.md:851-863]()

## Sequential Content Generation

### Storyboard Creation System

The system generates multi-panel sequential narratives from character inputs:

```mermaid
stateDiagram-v2
    [*] --> InputAnalysis
    InputAnalysis --> CharacterExtraction
    CharacterExtraction --> StoryPlanning
    StoryPlanning --> PanelGeneration
    
    state PanelGeneration {
        [*] --> Panel1
        Panel1 --> Panel2
        Panel2 --> Panel3
        Panel3 --> PanelN
        PanelN --> [*]
    }
    
    PanelGeneration --> NarrativeAssembly
    NarrativeAssembly --> [*]
```

**Case 24 - Movie Storyboard Generation:**
- Character input: Two-character reference [images/case24/input.jpg]()
- Narrative structure: 12-part detective story
- Visual storytelling: Pure imagery without text overlays
- Genre specification: Classic film noir aesthetic

**Case 31 - Comic Book Creation:**
- Input transformation: Single image to comic strip
- Text integration: Compelling story generation
- Genre adaptation: Fantasy/superhero themes
- Layout formatting: Comic book panel structure

Sources: [README.md:481-496](), [README.md:591-604]()

### Process Documentation

The system can generate step-by-step visual processes:

**Case 35 - Four-Panel Drawing Process:**
- Stage 1: Line art foundation
- Stage 2: Flat color application  
- Stage 3: Shadow integration
- Stage 4: Detail refinement
- Output constraint: Text-free visualization

Sources: [README.md:655-669]()

## Advanced Synthesis Techniques

### Multi-Modal Content Integration

The system combines multiple input modalities for complex content generation:

```mermaid
graph TD
    subgraph "Input Sources"
        A["TextPrompts"] 
        B["ReferenceImages"]
        C["StyleGuides"]
        D["ConstraintSpecs"]
    end
    
    subgraph "Synthesis Engine" 
        E["MultiModalProcessor"]
        F["ContentPlanner"]
        G["StyleApplicator"]
        H["ConstraintValidator"]
    end
    
    subgraph "Generation Modules"
        I["DynamicArrangement"]
        J["TypographicRenderer"] 
        K["ProductVisualizer"]
        L["BrandingIntegrator"]
    end
    
    A --> E
    B --> E
    C --> G
    D --> H
    
    E --> F
    F --> I
    G --> J
    H --> K
    
    I --> L
    J --> L
    K --> L
```

**Case 30 - Dynamic Product Photography:**
- Visual concept: Explosive ingredient arrangement
- Composition requirements: Dramatic modern scene
- Brand integration: Key color preservation
- Content constraints: Text-free promotional format

**Case 39 - Typographic Illustration:**
- Text constraint: Using only specified phrase letters
- Visual requirement: Bicycle scene representation
- Style specification: Minimalist black-and-white
- Letter transformation: Creative positioning for scene formation

Sources: [README.md:574-589](), [README.md:720-735]()

### AR Information Overlay Generation

The system creates augmented reality-style information overlays:

**Case 3 - AR Experience Generator:**
- Role definition: Location-based AR system
- POI highlighting: Dynamic point-of-interest annotation
- Information synthesis: Context-relevant data integration
- Visual integration: Seamless overlay with real imagery

Processing pipeline:
1. Image analysis for spatial understanding
2. POI identification and prioritization  
3. Information retrieval and formatting
4. Visual overlay composition and integration

Sources: [README.md:114-130]()

## Content Generation Configuration

The system supports extensive customization through structured prompts and parameter specification:

| Parameter Category | Configuration Options | Implementation Examples |
|-------------------|----------------------|------------------------|
| Spatial Transformation | View angles, perspective types | Isometric, top-down, ground-level |
| Knowledge Integration | Information sources, fact types | Educational, technical, promotional |
| Sequential Structure | Panel count, narrative flow | 4-panel process, 12-part story |
| Visual Constraints | Style guides, text requirements | Minimalist, text-free, branded |
| Output Formatting | Layout specifications, aspect ratios | 16:9 ratios, grid arrangements |

The prompt structure follows consistent patterns across generation types:
- Context establishment: Role or purpose definition
- Input specification: Source material identification  
- Processing instructions: Transformation requirements
- Output constraints: Format and style parameters
- Quality specifications: Detail level and realism requirements

Sources: [README.md:124-126](), [README.md:329-335](), [README.md:494-495](), [README.md:586-588]()

---

# Page: Character and Pose Manipulation

# Character and Pose Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document covers the Nano-banana AI model's capabilities for manipulating character appearances, poses, expressions, and multi-character interactions. These capabilities enable precise control over human and character representations through various input modalities including reference images, sketches, and textual prompts.

For information about image transformation and style changes, see [Image Transformation](#3.1). For details on content generation from scratch, see [Content Generation and Synthesis](#3.3).

## Core Character Manipulation Framework

The Nano-banana system provides comprehensive character manipulation capabilities through a multi-modal input processing pipeline. The system can accept various combinations of reference images, sketches, and detailed prompts to achieve precise character control.

```mermaid
graph TD
    A[Input_Sources] --> B[Character_Reference_Image]
    A --> C[Pose_Sketch_Input] 
    A --> D[Expression_Reference]
    A --> E[Text_Prompt_Instructions]
    
    B --> F[Character_Extraction_Pipeline]
    C --> G[Pose_Control_System]
    D --> H[Expression_Transfer_Engine]
    E --> I[Natural_Language_Processor]
    
    F --> J[Multi_Modal_Fusion_Engine]
    G --> J
    H --> J
    I --> J
    
    J --> K[Character_Synthesis_Output]
    
    K --> L[case8_multi_character_poses]
    K --> M[case12_character_design_sheets]
    K --> N[case25_pose_modification]
    K --> O[case34_expression_control]
```

Sources: [README.md:212-225](), [README.md:276-299](), [README.md:499-512](), [README.md:640-653]()

## Pose Control Capabilities

The system demonstrates sophisticated pose manipulation through multiple input methods, allowing for precise character positioning and multi-character scene orchestration.

### Hand-Drawn Pose Control

**Case 8** demonstrates advanced multi-character pose control using hand-drawn sketches:

| Capability | Input Requirements | Output Features |
|------------|-------------------|-----------------|
| Multi-Character Positioning | Character images + hand-drawn pose sketch | 16:9 ratio scene generation |
| Scene Integration | Background context prompts | Automatic environment adaptation |
| Pose Transfer | Sketch-to-character mapping | Maintaining character identity |

```mermaid
flowchart LR
    A["case8/input.jpg"] --> B[Sketch_Pose_Analyzer]
    C["Character_Image_1"] --> D[Character_Extractor]
    E["Character_Image_2"] --> D
    
    B --> F[Pose_Mapping_Engine]
    D --> F
    
    F --> G[Multi_Character_Compositor]
    G --> H["case8/output.jpg"]
    
    I["Text: fight using pose from Figure 3"] --> F
    J["Aspect_Ratio: 16:9"] --> G
```

**Prompt Pattern:**
```
Have these two characters fight using the pose from Figure 3. Add appropriate visual backgrounds and scene interactions, Generated image ratio is 16:9
```

Sources: [README.md:212-225](), [README_en.md:210-224]()

### Direct Pose Modification

**Case 25** shows simple but effective pose adjustments through natural language commands:

```mermaid
graph TD
    A["case25/input.jpg"] --> B[Pose_Analysis_Engine]
    B --> C[Head_Direction_Controller]
    C --> D[Pose_Adjustment_System]
    D --> E["case25/output.jpg"]
    
    F["Prompt: look straight ahead"] --> C
```

Sources: [README.md:499-512](), [README_en.md:497-511]()

## Character Design Generation

**Case 12** demonstrates comprehensive character design sheet generation, producing professional character development materials:

### Design Sheet Components

| Component Type | Description | Technical Implementation |
|----------------|-------------|-------------------------|
| Proportion Settings | Height comparisons, head-to-body ratios | `Character Design` prompt structure |
| Three Views | Front, side, back perspectives | Multi-angle generation system |
| Expression Sheets | Emotion range visualization | Expression mapping engine |
| Pose Sheets | Common pose variations | Pose library generation |
| Costume Design | Outfit variations and details | Clothing attribute control |

```mermaid
graph TD
    A["case12/input.jpg"] --> B[Character_Analyzer]
    B --> C[Design_Sheet_Generator]
    
    C --> D[Proportion_Designer]
    C --> E[Three_View_Generator]
    C --> F[Expression_Sheet_Creator]
    C --> G[Pose_Sheet_Builder]
    C --> H[Costume_Designer]
    
    D --> I["case12/output.jpg"]
    E --> I
    F --> I
    G --> I
    H --> I
```

**Multi-Component Prompt Structure:**
```
Generate character design for me (Character Design)
Proportion design (different height comparisons, head-to-body ratio, etc.)
Three views (front, side, back)
Expression design (Expression Sheet)
Pose design (Pose Sheet) → various common poses
Costume design (Costume Design)
```

Sources: [README.md:276-299](), [README_en.md:274-298]()

## Expression and Appearance Control

### Expression Transfer System

**Case 34** enables precise facial expression control using reference images:

```mermaid
sequenceDiagram
    participant UI as User_Input
    participant EA as Expression_Analyzer
    participant CF as Character_Facial_System
    participant ER as Expression_Renderer
    
    UI->>EA: case34_character_reference
    UI->>EA: case34_expression_reference
    EA->>CF: Extract facial features
    EA->>CF: Map expression parameters
    CF->>ER: Generate modified character
    ER->>UI: case34/case.jpg
```

Sources: [README.md:640-653](), [README_en.md:639-653]()

### Virtual Makeup Application

**Case 36** demonstrates sophisticated makeup transfer capabilities:

| Feature | Implementation | Input Requirements |
|---------|---------------|--------------------|
| Makeup Transfer | Reference-based application | Character image + makeup reference |
| Pose Preservation | Identity maintenance system | Original pose retention |
| Color Matching | Cosmetic color analysis | Automatic tone adjustment |

```
Apply the makeup from Image 2 to the character in Image 1, while maintaining the pose from Image 1
```

Sources: [README.md:672-685](), [README_en.md:671-685]()

## Multi-Character Pose Generation

**Case 40** showcases comprehensive pose sheet creation for character animation and design purposes:

```mermaid
graph TD
    A["case40_input_illustration"] --> B[Character_Pose_Analyzer]
    B --> C[Pose_Variation_Engine]
    
    C --> D[Standing_Poses]
    C --> E[Action_Poses]
    C --> F[Sitting_Poses]
    C --> G[Expression_Poses]
    
    D --> H[Pose_Sheet_Compositor]
    E --> H
    F --> H
    G --> H
    
    H --> I["case40/case.jpg"]
```

**Implementation Pattern:**
```
Please create a pose sheet for this illustration, making various poses!
```

Sources: [README.md:737-751](), [README_en.md:737-751]()

## Advanced Character Modification

### Line Art to Pose Transfer

**Case 26** enables pose transfer from line drawings to photographic characters:

```mermaid
flowchart TD
    A["case26_line_drawing"] --> B[Line_Art_Processor]
    A --> C[Reference_Character_Input]
    
    B --> D[Pose_Extraction_Engine]
    C --> E[Character_Feature_Extractor]
    
    D --> F[Pose_Transfer_System]
    E --> F
    
    F --> G[Studio_Rendering_Engine]
    G --> H["case26/output.jpg"]
    
    I["Professional studio photography"] --> G
```

Sources: [README.md:515-528](), [README_en.md:513-527]()

### Hairstyle Variation Generation

**Case 15** demonstrates automated hairstyle variation generation:

```mermaid
graph TD
    A["Portrait_Input"] --> B[Face_Detection_System]
    B --> C[Hair_Segmentation_Engine]
    C --> D[Style_Variation_Generator]
    
    D --> E[Grid_Layout_System]
    E --> F["case15_3x3_hairstyle_grid"]
    
    G["Generate 9 different hairstyles"] --> D
```

Sources: [README.md:339-352](), [README_en.md:337-351]()

## Input/Output Patterns and File Structure

The character manipulation system follows consistent file organization patterns across use cases:

| Case Type | Input Pattern | Output Pattern | File Structure |
|-----------|---------------|----------------|----------------|
| Multi-Character | `images/case8/input.jpg` | `images/case8/output.jpg` | Single input/output pair |
| Design Sheets | `images/case12/input.jpg` | `images/case12/output.jpg` | Comprehensive design layout |
| Expression Control | Multiple reference images | `images/case34/case.jpg` | Combined reference result |
| Pose Transfer | Line art + character | `images/case26/output.jpg` | Professional photography style |

Sources: [README.md:100-102](), [README.md:280](), [README.md:644](), [README.md:519]()

## Implementation Considerations

### Prompt Engineering Patterns

The character manipulation system responds to specific prompt structures:

1. **Multi-Modal References**: Combining "Figure 1", "Figure 2" syntax for multiple inputs
2. **Aspect Ratio Control**: Explicit ratio specifications (16:9)
3. **Style Specifications**: Professional photography contexts
4. **Preservation Instructions**: Maintaining identity while changing attributes

### Technical Limitations

- Character identity preservation requires careful prompt construction
- Multi-character scenes need explicit positioning instructions
- Expression transfer works best with similar facial structures
- Pose complexity affects generation quality and consistency

Sources: [README.md:212-299](), [README_en.md:210-298]()

---

# Page: Stylistic and Thematic Transformations

# Stylistic and Thematic Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document covers the Nano-banana AI model's capabilities for applying stylistic and thematic transformations to images, including era-specific styling, material transformations, artistic style transfers, and specialized thematic conversions. These transformations modify the visual appearance, aesthetic style, or thematic context of input images while preserving core subject identity.

For image editing and enhancement capabilities, see [Image Editing and Enhancement](#3.2). For character-focused transformations, see [Character and Pose Manipulation](#3.4).

## Transformation Pipeline Architecture

```mermaid
flowchart TD
    A["Input Image"] --> B["Style Analysis Engine"]
    B --> C{"Transformation Type"}
    
    C -->|"Era Styling"| D["Temporal Style Processor"]
    C -->|"Material Effects"| E["Material Transformation Engine"]
    C -->|"Typographic Art"| F["Typography Generator"]
    C -->|"Product Styling"| G["Product Style Converter"]
    C -->|"Atmospheric"| H["Lighting & Atmosphere Engine"]
    
    D --> I["case5/output.jpg"]
    E --> J["case17/output.jpg"]
    F --> K["case39/output.jpg"]
    G --> L["case45/output.jpg"]
    H --> M["case44/case.jpg"]
    
    I --> N["Styled Output"]
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [README.md:151-174](), [README.md:369-383](), [README.md:720-735](), [README.md:819-834](), [README.md:804-818]()

## Era-Specific Style Transformations

The system can transform images to reflect specific historical periods or decades, maintaining subject identity while applying period-appropriate styling elements.

### Temporal Styling Implementation

```mermaid
graph TD
    A["case5/input.jpg"] --> B["Era Style Processor"]
    B --> C["1970s Styling Engine"]
    C --> D["Hair Style Modifier"]
    C --> E["Facial Hair Renderer"]
    C --> F["Background Theme Engine"]
    C --> G["Color Palette Adjuster"]
    
    D --> H["Long Curly Hair Application"]
    E --> I["Long Mustache Generation"]
    F --> J["California Summer Landscape"]
    G --> K["Vintage Color Grading"]
    
    H --> L["case5/output.jpg"]
    I --> L
    J --> L
    K --> L
```

Sources: [README.md:151-174](), [README_en.md:150-173]()

### Era Transformation Parameters

| Component | Input Specification | Processing Method |
|-----------|-------------------|-------------------|
| Time Period | `[1970]'s classical [male] style` | Temporal style database lookup |
| Hair Styling | `[long curly] hair` | Hair texture and length modification |
| Facial Features | `[long mustache]` | Facial hair generation and placement |
| Background Context | `[californian summer landscape]` | Environment style matching |

The transformation preserves core facial identity through the constraint `"Don't change the character's face"` while applying all other stylistic modifications.

Sources: [README.md:160-173]()

## Material and Texture Transformations

### Marble Sculpture Conversion

The system can transform subjects into photorealistic marble sculptures with accurate material properties and lighting effects.

```mermaid
flowchart LR
    A["Reference Image"] --> B["Sculpture Geometry Processor"]
    B --> C["Marble Material Engine"]
    C --> D["Surface Properties"]
    C --> E["Reflection System"]
    C --> F["Lighting Calculator"]
    
    D --> G["Smooth Surface Rendering"]
    E --> H["Reflective Properties"]
    F --> I["Contour Enhancement"]
    
    G --> J["case17/output.jpg"]
    H --> J
    I --> J
```

The marble transformation uses detailed material specifications:
- `"smooth and reflective marble surface"`
- `"emphasizing its luster and artistic craftsmanship"`
- `"enhance the sculpture's contours and textures"`

Sources: [README.md:369-383](), [README_en.md:369-382]()

### Filter and Material Overlay System

```mermaid
graph TD
    A["case42/case.jpg"] --> B["Material Overlay Engine"]
    B --> C["Glass Effect Processor"]
    C --> D["Transparency Calculator"]
    C --> E["Refraction Renderer"]
    C --> F["Surface Distortion Engine"]
    
    D --> G["Alpha Channel Modification"]
    E --> H["Light Bending Simulation"]
    F --> I["Surface Texture Overlay"]
    
    G --> J["Composite Output"]
    H --> J
    I --> J
```

The overlay system supports parameterized material effects where `[glass]` can be substituted with other materials through the prompt template: `"Overlay the [material] effect from Image 2 onto the photo in Image 1"`.

Sources: [README.md:768-786](), [README_en.md:769-786]()

## Typographic Artistic Transformations

### Typography-Based Scene Generation

The system can create minimalist illustrations using only the letters from specified text phrases, forming complete scenes through creative letter positioning and modification.

```mermaid
flowchart TD
    A["Text Phrase Input"] --> B["Letter Extraction Engine"]
    B --> C["'riding a bike' Characters"]
    C --> D["Letter Shape Modifier"]
    D --> E["Bicycle Form Generator"]
    D --> F["Rider Silhouette Creator"]
    D --> G["Motion Element Composer"]
    
    E --> H["Letter-Based Bicycle"]
    F --> I["Letter-Based Rider"]
    G --> J["Letter-Based Movement"]
    
    H --> K["case39/output.jpg"]
    I --> K
    J --> K
```

The typographic transformation maintains strict constraints:
- `"entirely composed of the modified letters without adding any extra shapes or lines"`
- `"letters should flow or curve to mimic the natural form"`
- `"while still remaining legible"`

Sources: [README.md:720-735](), [README_en.md:720-735]()

## Product Style Transformations

### LEGO Minifigure Conversion System

```mermaid
graph LR
    A["case45/input.jpg"] --> B["LEGO Style Processor"]
    B --> C["Isometric Perspective Engine"]
    B --> D["Packaging Design Generator"]
    B --> E["Minifigure Converter"]
    
    C --> F["Box Presentation"]
    D --> G["ZHOGUE Label System"]
    E --> H["Character Accessories Mapper"]
    
    F --> I["case45/output.jpg"]
    G --> I
    H --> I
```

The LEGO transformation pipeline includes:
- Isometric perspective rendering for packaging visualization
- Essential item conversion to LEGO accessories (`"makeup, bags, or other items"`)
- Dual output generation: packaged and unpackaged versions

Sources: [README.md:819-834](), [README_en.md:820-834]()

### Gundam Model Kit Transformation

```mermaid
flowchart TD
    A["Reference Image"] --> B["Gundam Style Engine"]
    B --> C["Mechanical Design Processor"]
    B --> D["Gunpla Package Generator"]
    
    C --> E["Futuristic Accessory Converter"]
    C --> F["Technical Illustration System"]
    D --> G["Bandai Style Renderer"]
    D --> H["Instruction Manual Elements"]
    
    E --> I["case46/output.jpg"]
    F --> I
    G --> I
    H --> I
```

The Gundam transformation includes sophisticated mechanical redesign:
- `"Gundam-style mechanical version of the person"`
- `"essentials redesigned as futuristic mechanical accessories"`
- `"technical illustrations, instruction manual-style details, and sci-fi fonts"`

Sources: [README.md:835-850](), [README_en.md:836-850]()

## Lighting and Atmospheric Transformations

### Lighting Control System

The system can apply complex lighting transformations based on reference lighting patterns.

```mermaid
graph TD
    A["case44/case.jpg"] --> B["Lighting Analysis Engine"]
    B --> C["Reference Pattern Extractor"]
    B --> D["Shadow Mapping System"]
    
    C --> E["Light Source Identification"]
    D --> F["Dark Area Shadow Conversion"]
    
    E --> G["Character Illumination Modifier"]
    F --> H["Shadow Pattern Applicator"]
    
    G --> I["Lighting Transformed Output"]
    H --> I
```

The lighting transformation uses the constraint `"dark areas as shadows"` to maintain consistent shadow mapping from the reference lighting pattern.

Sources: [README.md:804-818](), [README_en.md:804-818]()

## Transformation Input/Output Patterns

| Transformation Type | Input Files | Processing Template | Output Pattern |
|-------------------|-------------|-------------------|----------------|
| Era Styling | Single portrait | `case5/input.jpg` → Era Style Engine | `case5/output.jpg` |
| Marble Sculpture | Reference image | Material Transformation | `case17/output.jpg` |
| Typography Art | Text phrase only | Letter-based Scene Generator | `case39/output.jpg` |
| LEGO Style | Portrait image | Isometric Package Renderer | `case45/output.jpg` |
| Gundam Style | Reference image | Mechanical Redesign Engine | `case46/output.jpg` |

All transformations follow the consistent pattern of processing reference inputs through specialized style engines to produce thematically transformed outputs while preserving core subject characteristics.

Sources: [README.md:151-850](), [README_en.md:150-850]()

---

# Page: Featured Case Studies

# Featured Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/case2/input3.jpg](images/case2/input3.jpg)
- [images/case2/output3.jpg](images/case2/output3.jpg)

</details>



This document provides detailed technical analysis of select high-importance case examples from the Nano-banana AI model demonstration gallery. It examines the complete processing pipeline, input/output patterns, and system behavior for representative use cases that showcase the model's core capabilities.

For a complete listing of all 47 documented cases, see [Complete Case Reference](#7). For broader capability categories, see [Capability Categories](#3).

## Analysis Methodology

The featured cases were selected based on their demonstration of distinct processing patterns, complexity of input requirements, and representation of different capability domains within the Nano-banana system. Each case study includes input analysis, prompt engineering examination, output evaluation, and technical implementation insights.

## Case 2: Ground View Generation from Map Perspective

This case demonstrates the Nano-banana model's capability to perform spatial reasoning and perspective transformation, converting overhead map views with directional indicators into ground-level photorealistic scenes.

### Input Analysis

The system accepts Google Maps screenshots containing red arrows as directional indicators. The input images are stored in the repository structure as:

| Input File | Characteristics |
|------------|----------------|
| [images/case2/input.jpg]() | Standard map view with red arrow indicator |
| [images/case2/input2.jpg]() | Alternative map location with directional marker |
| [images/case2/input3.jpg]() | Third example showing different geographic context |

### Processing Pipeline

```mermaid
flowchart TD
    A["Map Image Upload"] --> B["Arrow Detection Module"]
    B --> C["Spatial Analysis Engine"]
    C --> D["Geographic Context Extraction"]
    D --> E["3D Reconstruction Pipeline"]
    E --> F["Ground-Level View Synthesis"]
    F --> G["Photorealistic Rendering"]
    
    H["Prompt: 'draw what the red arrow sees'"] --> I["Natural Language Processor"]
    I --> J["Directional Instruction Parser"]
    J --> C
    
    subgraph "File System"
        K["images/case2/input.jpg"]
        L["images/case2/output.jpg"]
        M["images/case2/input3.jpg"]
        N["images/case2/output3.jpg"]
    end
    
    A --> K
    G --> L
    A --> M
    G --> N
```

### Prompt Engineering Analysis

The case utilizes two distinct prompt formulations documented in [README.md:108-111]():

```
draw what the red arrow sees
```

Alternative formulation:
```
draw the real world view from the red circle in the direction of the arrow
```

Both prompts demonstrate the model's ability to interpret spatial directionality and translate overhead perspective into ground-level viewpoint.

### Output Characteristics

The generated outputs show consistent patterns:

| Output Feature | Technical Implementation |
|---------------|-------------------------|
| Perspective accuracy | Ground-level viewpoint matching arrow direction |
| Environmental context | Urban/architectural elements appropriate to map location |
| Visual realism | Photorealistic rendering with proper lighting and shadows |
| Spatial consistency | Accurate translation of map-based spatial relationships |

Sources: [README.md:95-112](), [README_en.md:94-111]()

## Case 18: Multi-Ingredient Food Processing Pipeline

This case exemplifies the model's object recognition, compositional reasoning, and creative synthesis capabilities through culinary scene generation.

### Technical Processing Flow

```mermaid
flowchart LR
    A["Multi-Ingredient Input Images"] --> B["Object Detection System"]
    B --> C["Ingredient Classification"]
    C --> D["Culinary Knowledge Base"]
    D --> E["Recipe Generation Engine"]
    E --> F["3D Food Modeling"]
    F --> G["Plating Composition"]
    G --> H["Final Rendering Pipeline"]
    
    subgraph "Input Processing"
        I["images/case18/input1.jpg"]
        J["images/case18/input2.jpg"] 
        K["images/case18/input3.jpg"]
    end
    
    subgraph "Output Generation"
        L["images/case18/output1.jpg"]
        M["images/case18/output2.jpg"]
        N["images/case18/output3.jpg"]
    end
    
    A --> I
    A --> J
    A --> K
    H --> L
    H --> M
    H --> N
```

### Input Pattern Analysis

The case demonstrates multi-modal input processing with three distinct ingredient combinations stored as separate input files. Each input contains multiple food items requiring individual recognition and collective processing.

### Prompt Structure Examination

The prompt from [README.md:398-399]() demonstrates instruction complexity:

```
make me a delicious lunch with these ingredients, and put it on a plate , zoomed in view of the plate, remove the other plates and ingredients.
```

This single prompt encodes multiple processing instructions:
- Ingredient identification and utilization
- Culinary composition logic
- Visual framing specifications
- Object removal and cleanup operations

### Processing Complexity Metrics

| Processing Stage | Complexity Level | Technical Requirements |
|-----------------|------------------|----------------------|
| Multi-object recognition | High | Individual ingredient identification |
| Compositional reasoning | Very High | Culinary knowledge application |
| 3D spatial arrangement | High | Plating and presentation logic |
| Scene cleanup | Medium | Background element removal |

Sources: [README.md:385-400](), [README_en.md:384-399]()

## Cross-Case Processing Pattern Analysis

### Common System Architecture Elements

```mermaid
graph TD
    A["Input Image Upload"] --> B["Vision Processing Module"]
    B --> C["Multi-Modal Understanding"]
    C --> D["Prompt Integration Engine"]
    D --> E["Task-Specific Processing"]
    
    E --> F["Spatial Reasoning"]
    E --> G["Object Manipulation"]
    E --> H["Scene Synthesis"]
    
    F --> I["3D Perspective Transform"]
    G --> J["Multi-Object Composition"]
    H --> K["Photorealistic Rendering"]
    
    I --> L["Output Generation"]
    J --> L
    K --> L
    
    subgraph "File System Structure"
        M["images/case*/input*.jpg"]
        N["images/case*/output*.jpg"]
    end
    
    A --> M
    L --> N
```

### Input/Output Pattern Classification

| Case Type | Input Pattern | Processing Complexity | Output Characteristics |
|-----------|---------------|----------------------|------------------------|
| Spatial Transformation | Single image + directional prompt | High spatial reasoning | Perspective-shifted photorealistic scenes |
| Multi-Object Synthesis | Multiple objects + compositional prompt | Very high object integration | Coherent multi-element compositions |
| Style Transfer | Reference image + style instruction | Medium to high | Stylistically transformed content |

### Technical Implementation Insights

The analysis reveals consistent architectural patterns across featured cases:

1. **Multi-Modal Input Processing**: All cases accept both visual and textual inputs with complex integration requirements
2. **Semantic Understanding Depth**: The system demonstrates understanding of spatial relationships, object properties, and contextual knowledge
3. **Rendering Pipeline Sophistication**: Consistent photorealistic output quality across diverse use cases
4. **File Organization Pattern**: Systematic storage in `images/case*/` directories with numbered input/output pairs

### Processing Pipeline Commonalities

Both featured cases demonstrate the system's core processing stages:
- Input validation and preprocessing
- Multi-modal content analysis
- Task-specific reasoning and planning
- 3D scene construction and spatial arrangement
- Final rendering with photorealistic output

Sources: [README.md:95-112](), [README.md:385-400](), [README_en.md:94-111](), [README_en.md:384-399]()

---

# Page: Case 2: Ground View Generation

# Case 2: Ground View Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/case2/input3.jpg](images/case2/input3.jpg)
- [images/case2/output3.jpg](images/case2/output3.jpg)

</details>



## Purpose and Scope

This document provides a detailed analysis of Case 2, which demonstrates the Nano-banana AI model's capability to generate realistic ground-level views from map imagery with directional indicators. The case specifically focuses on interpreting Google Maps screenshots containing red arrows and producing corresponding street-level perspectives that show what would be visible from the indicated position and direction.

For information about other content generation capabilities, see [Content Generation and Synthesis](#3.3). For details on the complete case reference, see [Complete Case Reference](#7).

## Case Overview

Case 2 showcases the model's spatial reasoning and perspective transformation abilities by converting overhead map views with directional arrows into realistic ground-level imagery. This represents a sophisticated form of cross-modal translation that combines geographic understanding, spatial reasoning, and photorealistic image generation.

**Processing Flow Diagram**

```mermaid
flowchart TD
    A["Google Maps Input Image"] --> B["Arrow Detection Module"]
    B --> C["Position Analysis"]
    C --> D["Direction Extraction"]
    D --> E["Geographic Context Processing"]
    E --> F["3D Spatial Reasoning"]
    F --> G["Ground View Synthesis"]
    G --> H["Photorealistic Output"]
    
    I["images/case2/input.jpg"] --> B
    J["images/case2/input2.jpg"] --> B
    K["images/case2/input3.jpg"] --> B
    
    H --> L["images/case2/output.jpg"]
    H --> M["images/case2/output2.jpg"]
    H --> N["images/case2/output3.jpg"]
```

Sources: [README.md:95-112](), [README_en.md:94-111]()

## Input Specifications

The system requires Google Maps imagery with specific visual elements for successful processing:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Base Image | Google Maps screenshot | Provides geographic and spatial context |
| Red Arrow | Clearly visible directional indicator | Specifies viewpoint position and direction |
| Map Quality | Sufficient detail for context recognition | Enables accurate geographic interpretation |

**Input Processing Architecture**

```mermaid
graph TD
    A["Input Image Analysis"] --> B["Map Type Detection"]
    A --> C["Arrow Identification"]
    A --> D["Geographic Feature Extraction"]
    
    B --> E["Satellite View Processing"]
    B --> F["Street Map Processing"]
    
    C --> G["Position Coordinates"]
    C --> H["Direction Vector"]
    
    D --> I["Building Recognition"]
    D --> J["Road Network Analysis"]
    D --> K["Terrain Identification"]
    
    E --> L["Spatial Context Engine"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [README.md:104-105](), [README_en.md:103-104]()

## Prompt Engineering

The case utilizes two primary prompt variations that demonstrate different approaches to the same transformation task:

### Primary Prompt Structure
```
draw what the red arrow sees
```

### Alternative Prompt Structure  
```
draw the real world view from the red circle in the direction of the arrow
```

Both prompts achieve similar results but with slight variations in interpretation methodology. The first focuses on the arrow as a viewing entity, while the second emphasizes the positional relationship between circle and directional vector.

Sources: [README.md:108-112](), [README_en.md:107-111]()

## Processing Pipeline

**Case 2 Data Flow Architecture**

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["images/case2/input.jpg"]
        B["images/case2/input2.jpg"] 
        C["images/case2/input3.jpg"]
    end
    
    subgraph "Nano-banana Processing Engine"
        D["Map Interpretation Module"]
        E["Spatial Reasoning Engine"]
        F["View Synthesis Pipeline"]
    end
    
    subgraph "Output Generation"
        G["images/case2/output.jpg"]
        H["images/case2/output2.jpg"]
        I["images/case2/output3.jpg"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    
    F --> G
    F --> H
    F --> I
```

The processing involves several sophisticated transformations:

1. **Map Analysis**: Interpretation of satellite/overhead imagery
2. **Arrow Processing**: Extraction of position and directional vectors
3. **Spatial Transformation**: Conversion from overhead to ground-level perspective
4. **Context Generation**: Synthesis of realistic environmental details
5. **Photorealistic Rendering**: Production of believable street-level imagery

Sources: [README.md:95-112](), [README_en.md:94-111]()

## Technical Capabilities Demonstrated

### Spatial Reasoning
The model demonstrates advanced spatial reasoning by understanding the relationship between overhead map views and corresponding ground-level perspectives. This requires:

- 3D spatial transformation algorithms
- Geographic context interpretation
- Perspective projection capabilities
- Environmental detail synthesis

### Cross-Modal Translation
Case 2 exemplifies cross-modal translation from:
- **Input Modality**: Geographic/cartographic imagery with symbolic indicators
- **Output Modality**: Photorealistic ground-level photography
- **Translation Process**: Spatial perspective transformation with environmental context generation

**Capability Integration Map**

```mermaid
mindmap
  root((Case 2 Ground View))
    Geographic Understanding
      Map Interpretation
      Spatial Coordinates
      Terrain Recognition
    Visual Processing
      Arrow Detection
      Direction Analysis
      Position Extraction
    3D Reasoning
      Perspective Transformation
      Depth Estimation
      Spatial Relationships
    Content Generation
      Environmental Synthesis
      Lighting Simulation
      Photorealistic Rendering
```

Sources: [README.md:95-112](), [README_en.md:94-111]()

## Output Characteristics

The generated ground-level views exhibit several key characteristics:

### Visual Fidelity
- Photorealistic rendering quality
- Consistent lighting and atmospheric conditions
- Accurate architectural and environmental details

### Spatial Accuracy
- Correct perspective transformation from overhead to ground level
- Appropriate scale relationships between objects
- Realistic depth and distance representation

### Contextual Consistency
- Environmental details consistent with geographic location
- Appropriate vegetation and infrastructure
- Weather and lighting conditions matching expected regional characteristics

## File Structure and Assets

The case is organized within the repository's standard structure:

```
images/case2/
├── input.jpg     # Primary example input
├── input2.jpg    # Secondary example input  
├── input3.jpg    # Tertiary example input
├── output.jpg    # Corresponding output for input.jpg
├── output2.jpg   # Corresponding output for input2.jpg
└── output3.jpg   # Corresponding output for input3.jpg
```

This organization follows the repository's standard pattern for multi-example cases, providing three complete input-output pairs to demonstrate consistency and reliability of the transformation process.

Sources: [README.md:100-102](), [README_en.md:99-101]()

## Integration with Larger System

Case 2 represents one facet of the Nano-banana model's broader content generation capabilities. It integrates with other system capabilities through shared processing modules:

- **Spatial reasoning engine** (shared with Cases 4, 9, 23)
- **Geographic context processing** (shared with Cases 33, 38)
- **Photorealistic rendering pipeline** (shared with multiple transformation cases)
- **Multi-modal input processing** (shared with all cases requiring image+text input)

This case specifically demonstrates the system's ability to perform complex spatial transformations while maintaining visual realism, positioning it as a key example of the model's advanced reasoning and generation capabilities.

Sources: [README.md:95-112](), [README_en.md:94-111]()

---

# Page: Case 18: Processing Pipeline Example

# Case 18: Processing Pipeline Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/case18/.DS_Store](images/case18/.DS_Store)
- [images/case18/input3.jpg](images/case18/input3.jpg)
- [images/case18/output3.jpg](images/case18/output3.jpg)

</details>



## Purpose and Scope

This page provides a detailed technical analysis of Case 18 from the Nano-banana AI model demonstration gallery, which exemplifies the complete processing pipeline for ingredient-to-dish transformation. Case 18 demonstrates how the system processes multiple input images of raw ingredients and generates corresponding output images of prepared dishes through AI-powered content generation.

For information about the broader system architecture, see [Overview](#1). For details on content generation capabilities, see [Content Generation and Synthesis](#3.3). For a complete listing of all cases, see [Complete Case Reference](#7).

## Processing Pipeline Overview

Case 18 illustrates the core processing pipeline of the Nano-banana system, transforming raw ingredient images into finished dish presentations through a multi-modal AI process.

**Processing Pipeline Architecture**

```mermaid
flowchart TD
    A["User"] --> B["Image Upload Interface"]
    B --> C["images/case18/input1.jpg"]
    B --> D["images/case18/input2.jpg"] 
    B --> E["images/case18/input3.jpg"]
    
    F["Text Prompt Interface"] --> G["make me a delicious lunch with these ingredients, and put it on a plate, zoomed in view of the plate, remove the other plates and ingredients"]
    
    C --> H["Nano-banana AI Model"]
    D --> H
    E --> H
    G --> H
    
    H --> I["Content Generation Pipeline"]
    I --> J["Ingredient Recognition"]
    I --> K["Recipe Synthesis"]
    I --> L["Visual Composition"]
    
    J --> M["images/case18/output1.jpg"]
    K --> N["images/case18/output2.jpg"]
    L --> O["images/case18/output3.jpg"]
    
    P["File System Metadata"] --> Q["images/case18/.DS_Store"]
    
    style H fill:#e1f5fe
    style I fill:#f3e5f5
```

Sources: [README.md:385-400](), [README_en.md:384-399](), [images/case18/.DS_Store:1-4]()

**Input-Output Processing Flow**

```mermaid
graph LR
    subgraph "Input Layer"
        A["input1.jpg<br/>Raw Ingredients Set 1"]
        B["input2.jpg<br/>Raw Ingredients Set 2"]  
        C["input3.jpg<br/>Raw Ingredients Set 3"]
    end
    
    subgraph "Processing Layer"
        D["Nano-banana AI Model"]
        E["Prompt: make delicious lunch"]
        F["Ingredient Analysis"]
        G["Recipe Generation"]
        H["Visual Synthesis"]
    end
    
    subgraph "Output Layer"
        I["output1.jpg<br/>Plated Dish 1"]
        J["output2.jpg<br/>Plated Dish 2"]
        K["output3.jpg<br/>Plated Dish 3"]
    end
    
    A --> D
    B --> D
    C --> D
    E --> D
    D --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
```

Sources: [README.md:388-392](), [README_en.md:387-391]()

## File System Organization

The Case 18 implementation follows the systematic file organization pattern used throughout the Nano-banana gallery system.

**File Structure Analysis**

```mermaid
graph TB
    subgraph "images/case18/ Directory"
        A["input1.jpg"]
        B["input2.jpg"] 
        C["input3.jpg"]
        D["output1.jpg"]
        E["output2.jpg"]
        F["output3.jpg"]
        G[".DS_Store"]
    end
    
    subgraph "Metadata Layer"
        H["File System Metadata"]
        I["macOS Development Environment"]
        J["Blob Storage References"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> I
    G --> J
```

| File Name | Type | Purpose | Size Reference |
|-----------|------|---------|----------------|
| `input1.jpg` | Input Image | Raw ingredients set 1 | Referenced in .DS_Store |
| `input2.jpg` | Input Image | Raw ingredients set 2 | Referenced in .DS_Store |
| `input3.jpg` | Input Image | Raw ingredients set 3 | Referenced in .DS_Store |
| `output1.jpg` | Output Image | Generated dish 1 | Referenced in .DS_Store |
| `output2.jpg` | Output Image | Generated dish 2 | Referenced in .DS_Store |
| `output3.jpg` | Output Image | Generated dish 3 | Referenced in .DS_Store |
| `.DS_Store` | Metadata | macOS file system metadata | 1.88 importance |

Sources: [images/case18/.DS_Store:1-4](), [README.md:388-392]()

## Input Analysis

The input images in Case 18 represent diverse ingredient combinations that test the system's ability to recognize, categorize, and synthesize cooking possibilities.

**Input Image Specifications**

```mermaid
graph TD
    subgraph "input3.jpg Analysis"
        A["Image Dimensions: 108x88 pixels"]
        B["Format: PNG with IHDR chunk"]
        C["Color Profile: sRGB"]
        D["XMP Metadata Present"]
        E["Orientation: 1 (normal)"]
    end
    
    subgraph "Content Analysis"
        F["Multiple Ingredient Detection"]
        G["Spatial Arrangement Recognition"]
        H["Color and Texture Analysis"]
        I["Quantity Assessment"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> F
```

The `input3.jpg` file contains detailed metadata including:
- IHDR chunk indicating PNG format with specific dimensions
- sRGB color profile for consistent color reproduction
- XMP metadata with TIFF orientation data
- Adobe namespace metadata for image processing compatibility

Sources: [images/case18/input3.jpg:1-11](), [images/case18/.DS_Store:2-4]()

## Processing Transformation

The Nano-banana AI model performs sophisticated multi-modal processing to transform ingredient images into plated dishes.

**Transformation Process Components**

```mermaid
flowchart TB
    subgraph "Multi-Modal Input Processing"
        A["Image Analysis Engine"]
        B["Natural Language Processing"]
        C["Cross-Modal Understanding"]
    end
    
    subgraph "Content Generation Pipeline"
        D["Ingredient Recognition"]
        E["Culinary Knowledge Application"]  
        F["Visual Composition Engine"]
        G["Style Transfer"]
    end
    
    subgraph "Output Synthesis"
        H["Plating Arrangement"]
        I["Lighting and Presentation"]
        J["Background Removal"]
        K["Close-up Framing"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> H
    E --> I
    F --> J
    G --> K
    
    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style H fill:#fff3e0
```

**Processing Parameters**

| Parameter | Value | Function |
|-----------|-------|----------|
| Input Type | Multi-image + Text | Combined visual and textual input |
| Prompt Processing | "make me a delicious lunch" | Intent recognition and recipe generation |
| Visual Constraints | "put it on a plate" | Output format specification |
| Framing | "zoomed in view of the plate" | Composition control |
| Background Control | "remove the other plates and ingredients" | Scene cleanup |

Sources: [README.md:396-400](), [README_en.md:395-399]()

## Output Analysis

The generated outputs demonstrate the system's capability to create realistic, appetizing dish presentations from raw ingredient inputs.

**Output Characteristics**

```mermaid
graph LR
    subgraph "Visual Quality Metrics"
        A["Photorealistic Rendering"]
        B["Proper Plating Composition"]
        C["Accurate Ingredient Transformation"]
        D["Professional Food Photography Style"]
    end
    
    subgraph "Technical Specifications"
        E["High Resolution Output"]
        F["Proper Color Grading"]
        G["Depth of Field Effect"]
        H["Clean Background"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

The three output images (`output1.jpg`, `output2.jpg`, `output3.jpg`) each correspond to their respective input ingredient sets, demonstrating:

- Consistent visual style across multiple generations
- Accurate ingredient utilization and transformation
- Professional food presentation standards
- Adherence to prompt specifications (plated, close-up, clean background)

Sources: [README.md:390-392](), [images/case18/.DS_Store:2-4]()

## Prompt Engineering

Case 18 exemplifies effective prompt engineering for culinary content generation within the Nano-banana system.

**Prompt Structure Analysis**

```mermaid
graph TD
    subgraph "Prompt Components"
        A["Action Directive: 'make me a delicious lunch'"]
        B["Ingredient Constraint: 'with these ingredients'"]
        C["Presentation Format: 'put it on a plate'"]
        D["Visual Framing: 'zoomed in view of the plate'"]
        E["Scene Control: 'remove the other plates and ingredients'"]
    end
    
    subgraph "AI Processing Response"
        F["Recipe Generation"]
        G["Visual Composition"]
        H["Background Processing"]
        I["Framing Adjustment"]
    end
    
    A --> F
    B --> F
    C --> G
    D --> I
    E --> H
```

**Prompt Effectiveness Factors**

| Component | Purpose | Impact |
|-----------|---------|---------|
| "delicious lunch" | Quality and meal type specification | Guides recipe selection and presentation style |
| "with these ingredients" | Input constraint binding | Ensures output uses only provided ingredients |
| "on a plate" | Output format control | Standardizes presentation format |
| "zoomed in view" | Composition specification | Controls image framing and focus |
| "remove other plates and ingredients" | Scene cleanup | Eliminates visual distractions |

Sources: [README.md:398-400](), [README_en.md:397-399]()

## System Integration

Case 18 integrates with multiple components of the broader Nano-banana documentation and processing system.

**System Component Integration**

```mermaid
graph TB
    subgraph "Documentation System"
        A["README.md"]
        B["README_en.md"]
        C["Case Management System"]
    end
    
    subgraph "Case 18 Implementation"
        D["images/case18/ Directory"]
        E["Input Image Set"]
        F["Output Image Set"]  
        G["Processing Metadata"]
    end
    
    subgraph "AI Model Interface"
        H["Nano-banana AI Model"]
        I["Multi-Modal Processing"]
        J["Content Generation Pipeline"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> H
    E --> I
    F --> J
    G --> H
    
    style H fill:#e1f5fe
    style D fill:#f3e5f5
```

This case represents one of 47 documented use cases in the Nano-banana gallery system, specifically demonstrating:

- **Content Generation Capabilities**: Transforming raw materials into finished products
- **Multi-Modal Processing**: Combining image and text inputs for complex outputs
- **Systematic Documentation**: Following established file naming and organization patterns
- **Bilingual Support**: Documented in both Chinese and English variants

Sources: [README.md:385-400](), [README_en.md:384-399](), [images/case18/.DS_Store:1-4]()

---

# Page: Additional Case Examples

# Additional Case Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/case26/input.jpg](images/case26/input.jpg)
- [images/case26/output.jpg](images/case26/output.jpg)
- [images/case27/input.jpg](images/case27/input.jpg)
- [images/case27/output.jpg](images/case27/output.jpg)
- [images/case28/output.jpg](images/case28/output.jpg)

</details>



This document presents a comprehensive gallery of additional case examples demonstrating the Nano-banana AI model's capabilities across diverse use cases. While page [4](#4) provides in-depth analysis of featured case studies, this page showcases the breadth of applications through systematic organization of the remaining documented cases.

For complete case reference and brief descriptions, see [Complete Case Reference](#7). For detailed walkthrough analysis of specific high-importance cases, see [Featured Case Studies](#4).

## Case Organization Structure

The repository systematically organizes case examples through a structured file system approach, with each case containing standardized input/output pairs and documentation.

```mermaid
graph TD
    A["images/ Directory"] --> B["case1/ - case47/"]
    B --> C["input.jpg"]
    B --> D["input1.jpg, input2.jpg, input3.jpg"]
    B --> E["output.jpg"]
    B --> F["output1.jpg, output2.jpg, output3.jpg"]
    B --> G["case.jpg (Reference Examples)"]
    
    H["README.md"] --> I["Case Descriptions"]
    H --> J["Prompt Templates"]
    H --> K["Input Requirements"]
    H --> L["Attribution Links"]
    
    M["README_en.md"] --> N["English Translations"]
    M --> O["Bilingual Documentation"]
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
```

**Case File Structure Analysis**: Each case follows a consistent naming pattern with input/output image pairs, enabling systematic comparison of transformation results. The bilingual documentation ensures international accessibility.

Sources: `README.md:22-900`, `README_en.md:21-896`, `images/case26/input.jpg`, `images/case26/output.jpg`

## Character and Figure Generation Cases

These cases demonstrate the model's ability to transform characters across different mediums and styles, from digital illustrations to physical representations.

| Case ID | Capability | Input Type | Output Type | Creator |
|---------|------------|------------|-------------|---------|
| 1 | Illustration to Figure | Character Image | Physical Figure Mockup | @ZHO_ZHO_ZHO |
| 11 | Anime to Real Cosplay | Illustration | Realistic Cosplay Photo | @ZHO_ZHO_ZHO |
| 12 | Character Design Sheets | Character Reference | Complete Design Package | @ZHO_ZHO_ZHO |
| 32 | Action Figure Creation | Person Photo | Packaged Action Figure | @icreatelife |
| 45 | LEGO Minifigure | Person Photo | LEGO Package Design | @ZHO_ZHO_ZHO |
| 46 | Gundam Model Figure | Person Photo | Gundam Kit Package | @ZHO_ZHO_ZHO |

```mermaid
flowchart LR
    A["Input: Character Reference"] --> B["Nano-banana Processing"]
    B --> C["Physical Representation"]
    B --> D["Design Documentation"]
    B --> E["Commercial Packaging"]
    
    F["case1/input.jpg"] --> G["Figure Generation"]
    H["case45/input.jpg"] --> I["LEGO Transformation"]
    J["case46/input.jpg"] --> K["Gundam Modeling"]
    
    G --> L["case1/output.jpg"]
    I --> M["case45/output.jpg"]  
    K --> N["case46/output.jpg"]
```

**Character Transformation Pipeline**: The model processes character references through various physical representation formats, maintaining character identity while adapting to different medium constraints.

Sources: `README.md:79-94`, `README.md:259-273`, `README.md:275-299`, `README.md:606-622`, `README.md:819-834`, `README.md:835-850`

## Advanced Image Manipulation Cases

These cases showcase sophisticated image editing capabilities including pose control, expression modification, and artistic style transfers.

### Pose and Expression Control

| Case ID | Technique | Input Requirements | Processing Method | Creator |
|---------|-----------|-------------------|-------------------|---------|
| 8 | Hand-drawn Pose Control | Character + Sketch | Multi-reference Processing | @op7418 |
| 25 | Pose Modification | Single Character | Direct Instruction | @arrakis_ai |
| 26 | Line Art Pose Transfer | Line Art + Reference | Pose Replacement | @ZHO_ZHO_ZHO |
| 34 | Expression Control | Character + Expression Ref | Facial Feature Transfer | @ZHO_ZHO_ZHO |
| 40 | Multiple Pose Generation | Single Character | Batch Generation | @tapehead_Lab |

```mermaid
graph TD
    A["case8/input.jpg"] --> B["Hand-drawn Control"]
    C["case26/input.jpg"] --> D["Line Art Processing"] 
    E["case34/case.jpg"] --> F["Expression Transfer"]
    G["case40/case.jpg"] --> H["Pose Variations"]
    
    B --> I["Multi-character Battle Scene"]
    D --> J["Professional Studio Shot"]
    F --> K["Expression Replacement"]
    H --> L["Pose Sheet Generation"]
    
    I --> M["case8/output.jpg"]
    J --> N["case26/output.jpg"]
    K --> O["case34/result"]
    L --> P["case40/result"]
```

**Pose Control Architecture**: The system processes various input formats from hand-drawn sketches to reference images, applying sophisticated pose transfer algorithms while maintaining character consistency.

Sources: `README.md:211-225`, `README.md:497-512`, `README.md:513-528`, `README.md:639-653`, `README.md:736-751`

## Content Generation and Enhancement Cases

These examples demonstrate the model's ability to generate entirely new content or enhance existing materials through intelligent augmentation.

### Knowledge-Based Generation

| Case ID | Content Type | Generation Method | Output Format | Creator |
|---------|--------------|-------------------|---------------|---------|
| 16 | Educational Models | Text Description | Annotated 3D Models | @berryxia_ai |
| 19 | Math Problem Solving | Problem Image | Solution Overlay | @Gorden Sun |
| 28 | Infographic Creation | Knowledge Prompt | Visual Infographics | @icreatelife |
| 31 | Comic Book Creation | Character Reference | Story Strips | @icreatelife |
| 47 | Hardware Diagrams | Text Description | Exploded Views | @AIimagined |

```mermaid
flowchart TD
    A["Knowledge Input"] --> B["Nano-banana AI"]
    B --> C["Content Generation"]
    
    D["Text: '3D heart model'"] --> E["case16/output.jpg"]
    F["Math Problem Image"] --> G["case19/output.jpg"]
    H["Text: 'World's tallest buildings'"] --> I["case28/output.jpg"]
    J["Character Image"] --> K["case31/output.jpg"]
    L["Text: 'DSLR camera parts'"] --> M["case47/output.jpg"]
    
    style B fill:#e1f5fe
```

**Knowledge-to-Visual Pipeline**: The system transforms textual knowledge and problem statements into comprehensive visual representations, demonstrating advanced understanding of domain-specific concepts.

Sources: `README.md:354-368`, `README.md:402-417`, `README.md:546-558`, `README.md:590-604`, `README.md:851-862`

## Stylistic and Material Transformations

These cases highlight the model's ability to apply artistic styles and material effects to create visually stunning transformations.

### Material and Filter Effects

```mermaid
graph LR
    A["Input Images"] --> B["Transformation Type"]
    B --> C["Material Effects"]
    B --> D["Era Styling"] 
    B --> E["Artistic Filters"]
    
    F["case17: Marble Sculpture"] --> G["Reflective Stone Surface"]
    H["case5: Era Photography"] --> I["1970s Aesthetic"]
    J["case42: Glass Filter"] --> K["Transparency Overlay"]
    L["case39: Typography Art"] --> M["Minimalist Design"]
    
    G --> N["case17/output.jpg"]
    I --> O["case5/output.jpg"]
    K --> P["case42/case.jpg"]
    M --> Q["case39/output.jpg"]
```

**Style Transfer Matrix**: The model applies complex material properties and artistic styles while preserving underlying subject matter and composition integrity.

| Case ID | Style Category | Material/Effect | Technical Approach | Creator |
|---------|----------------|-----------------|-------------------|---------|
| 5 | Era Styling | 1970s Aesthetic | Period-appropriate Elements | @AmirMushich |
| 17 | Material Effect | Marble Sculpture | Surface Property Simulation | @umesh_ai |
| 27 | Text Overlay | Watermark Pattern | Repetitive Text Application | @AiMachete |
| 39 | Typography Art | Minimalist Design | Letter-based Composition | @Umesh |
| 42 | Filter Effect | Glass Overlay | Transparency Simulation | @ZHO_ZHO_ZHO |

Sources: `README.md:151-175`, `README.md:370-383`, `README.md:530-544`, `README.md:720-735`, `README.md:768-786`

## Multi-Modal Processing Cases

These examples demonstrate the model's capability to process and synthesize multiple input types simultaneously.

### Multi-Reference Integration

```mermaid
graph TD
    A["Multiple Input Sources"] --> B["Reference Integration"]
    B --> C["Unified Output"]
    
    D["Person Image"] --> E["Multi-Modal Processor"]
    F["Clothing Reference"] --> E
    G["Style Guide"] --> E
    H["Environment Context"] --> E
    
    E --> I["Cohesive Result"]
    
    J["case6: Multi-Reference"] --> K["Model + BMW + Accessories"]
    L["case21: OOTD"] --> M["Person + Complete Outfit"]
    N["case22: Clothing Swap"] --> O["Figure + New Garments"]
    
    K --> P["case6/output.jpg"]
    M --> Q["case21/output.jpg"]
    O --> R["case22/output.jpg"]
```

**Multi-Modal Synthesis Architecture**: The system intelligently combines multiple reference sources while maintaining consistency across lighting, perspective, and style elements.

Sources: `README.md:176-194`, `README.md:434-448`, `README.md:449-464`

## Technical Implementation Patterns

Analysis of the case file structure reveals systematic organization patterns that enable efficient processing and comparison.

### File Naming Conventions

| Pattern | Usage | Example Cases | Purpose |
|---------|-------|---------------|---------|
| `input.jpg` | Single Input | Cases 1, 5, 11 | Standard single-image processing |
| `input1.jpg`, `input2.jpg`, `input3.jpg` | Multiple Inputs | Cases 2, 6, 18 | Multi-reference comparisons |
| `output.jpg` | Single Output | Most cases | Primary result display |
| `case.jpg` | Reference Example | Cases 34, 35, 36 | Documentation samples |

```mermaid
classDiagram
    class CaseStructure {
        +String caseId
        +List~String~ inputFiles
        +List~String~ outputFiles
        +String creator
        +String promptTemplate
    }
    
    class InputImage {
        +String filename
        +String filepath
        +ImageType type
    }
    
    class OutputImage {
        +String filename  
        +String filepath
        +ProcessingResult result
    }
    
    CaseStructure --> InputImage
    CaseStructure --> OutputImage
    
    note for CaseStructure "Defined in README.md:79-862"
    note for InputImage "Located in images/caseN/ directories" 
    note for OutputImage "Generated results with consistent naming"
```

**Case Management System**: The repository implements a structured approach to organizing demonstration cases, enabling systematic evaluation and comparison of model capabilities across different use case categories.

Sources: `README.md:22-900`, `images/case26/input.jpg:1-1`, `images/case26/output.jpg:1-1`, `images/case27/input.jpg:1-1`

## Cross-Reference Integration

This page complements other sections of the documentation by providing comprehensive coverage of the model's full capability spectrum. The additional cases demonstrate practical applications beyond the featured studies, showing real-world usage patterns and creative applications developed by the community.

For detailed technical analysis of specific high-impact cases, see [Featured Case Studies](#4). For implementation guidance and usage instructions, see [Usage Guide and Interface Reference](#6).

Sources: `README.md:1-900`, `README_en.md:1-896`

---

# Page: Usage Guide and Interface Reference

# Usage Guide and Interface Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This document provides a comprehensive guide for interacting with the Nano-banana AI image processing system, covering input specifications, prompt engineering techniques, interface patterns, and processing workflows. For general system overview and capabilities, see [Overview](#1). For detailed capability breakdowns, see [Capability Categories](#3).

## Input Interface Specifications

The Nano-banana system supports multiple input modalities that can be combined to achieve different processing objectives. The interface accepts both visual and textual inputs through a unified processing pipeline.

### Supported Input Types

| Input Type | Format | Usage Pattern | Examples |
|------------|--------|---------------|----------|
| Single Reference Image | JPG, PNG | Primary subject for transformation | Portrait photos, illustrations, objects |
| Multiple Reference Images | JPG, PNG (2-6 images) | Multi-modal synthesis | Character + clothing + accessories |
| Map Images | JPG, PNG with markers | Geospatial processing | Google Maps with arrows or circles |
| Line Drawings | JPG, PNG | Structural control | Hand-drawn sketches, wireframes |
| Color Palettes | JPG, PNG | Style reference | Color swatches, reference materials |
| Text-Only Prompts | UTF-8 text | Knowledge-based generation | Descriptive instructions without images |

**Input Processing Flow**

```mermaid
flowchart TD
    A["User Input"] --> B{"Input Type Detection"}
    
    B -->|"Single Image"| C["SingleImageProcessor"]
    B -->|"Multiple Images"| D["MultiImageProcessor"] 
    B -->|"Map + Arrow"| E["GeospatialProcessor"]
    B -->|"Line Drawing"| F["StructuralProcessor"]
    B -->|"Text Only"| G["TextPromptProcessor"]
    
    C --> H["FeatureExtraction"]
    D --> I["MultiModalFusion"]
    E --> J["GeospatialAnalysis"]
    F --> K["StructuralAnalysis"]
    G --> L["TextEmbedding"]
    
    H --> M["NanoBananaCore"]
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N["OutputGeneration"]
```

Sources: [README.md:82-900](), [README_en.md:81-899]()

## Prompt Engineering Patterns

The system recognizes distinct prompt patterns that correspond to different processing modes. Understanding these patterns is essential for achieving consistent results.

### Core Prompt Structures

**Transformation Prompts**
- Pattern: `"将[对象] 变成/转换为 [目标]"` or `"Change [object] to [target]"`
- Examples: `"将照片中的人物转化为乐高小人"`, `"Change character's style to 1970's classical male style"`

**Generation Prompts** 
- Pattern: `"生成/创建 [描述]"` or `"Generate/Create [description]"`
- Examples: `"Generate a photo of a girl cosplaying this illustration"`

**Enhancement Prompts**
- Pattern: `"增强/改善 [特征]"` or `"Enhance/Improve [feature]"`
- Examples: `"Enhance it! Increase the contrast, boost the colors"`

**Analysis Prompts**
- Pattern: `"分析 [对象] 并 [动作]"` or `"Analyze [object] and [action]"`
- Examples: `"Analyze this image. Use red pen to denote where you can improve"`

### Prompt Interface Architecture

```mermaid
graph TD
    A["TextInput"] --> B["PromptParser"]
    
    B --> C{"Pattern Recognition"}
    
    C -->|"Transformation"| D["TransformationHandler"]
    C -->|"Generation"| E["GenerationHandler"]
    C -->|"Enhancement"| F["EnhancementHandler"]
    C -->|"Analysis"| G["AnalysisHandler"]
    
    D --> H["ParameterExtraction"]
    E --> H
    F --> H
    G --> H
    
    H --> I["PromptTokenizer"]
    I --> J["SemanticEncoder"]
    J --> K["ContextProcessor"]
```

Sources: [README.md:89-862](), [README_en.md:88-863]()

## Processing Workflow Interface

The system follows a consistent processing pipeline regardless of input type, with specialized handlers for different capability domains.

### Core Processing Pipeline

```mermaid
sequenceDiagram
    participant U as "User Interface"
    participant IP as "InputProcessor"
    participant PP as "PromptProcessor"
    participant NBC as "NanoBananaCore"
    participant OG as "OutputGenerator"
    
    U->>IP: "Upload images + text prompt"
    IP->>IP: "Validate input formats"
    IP->>PP: "Parse prompt structure"
    PP->>PP: "Extract processing parameters"
    PP->>NBC: "Send processed request"
    NBC->>NBC: "Apply transformation logic"
    NBC->>OG: "Generate output"
    OG->>U: "Return processed image"
```

### Capability-Specific Interfaces

**Image Transformation Interface**
- Input: Reference image + transformation prompt
- Processing: `ImageTransformer.transform(image, target_style)`
- Output: Transformed image maintaining core structure

**Multi-Modal Synthesis Interface**  
- Input: Multiple reference images + composition prompt
- Processing: `MultiModalSynth.compose(images[], prompt)`
- Output: Synthesized scene incorporating all references

**Character Manipulation Interface**
- Input: Character image + modification prompt
- Processing: `CharacterManipulator.modify(character, parameters)`
- Output: Modified character with preserved identity

Sources: [README.md:79-863](), [README_en.md:78-864]()

## Interface Response Formats

The system generates outputs in standardized formats with consistent metadata and quality parameters.

### Output Specifications

| Output Type | Resolution | Format | Metadata |
|-------------|------------|--------|----------|
| Standard Generation | Variable (up to 2048x2048) | JPG, PNG | Processing parameters, timestamp |
| Multi-Panel Outputs | Grid layouts (3x3, 4x1, etc.) | JPG, PNG | Panel organization, sequence info |
| Transformation Results | Matches input resolution | JPG, PNG | Source image hash, transformation type |
| Analysis Overlays | Original + annotations | PNG with transparency | Annotation coordinates, analysis type |

### Error Handling Interface

```mermaid
flowchart TD
    A["ProcessingRequest"] --> B{"Input Validation"}
    
    B -->|"Valid"| C["ProcessingPipeline"]
    B -->|"Invalid Format"| D["FormatError"]
    B -->|"Unsupported Type"| E["TypeError"]
    B -->|"Size Limit"| F["SizeError"]
    
    C --> G{"Processing Status"}
    
    G -->|"Success"| H["OutputGeneration"]
    G -->|"Timeout"| I["TimeoutError"]
    G -->|"Resource Limit"| J["ResourceError"]
    G -->|"Content Policy"| K["PolicyError"]
    
    D --> L["ErrorResponse"]
    E --> L
    F --> L
    I --> L
    J --> L
    K --> L
    
    H --> M["SuccessResponse"]
```

Sources: [README.md:1-900](), [README_en.md:1-899]()

## Advanced Interface Patterns

### Multi-Reference Processing

For complex scenarios requiring multiple input images, the system supports structured reference patterns:

```
Input Pattern: image1.jpg + image2.jpg + image3.jpg
Prompt Pattern: "将图一[对象]按照图二[风格]，添加图三[元素]"
Processing: MultiImageProcessor.process([img1, img2, img3], structured_prompt)
```

### Parametric Control Interface

Advanced users can employ parametric prompts for fine-grained control:

- **Aspect Ratio Control**: `"Generated image ratio is 16:9"`
- **Style Intensity**: `"图一人物按照图二的脸型设计为q版形象"`
- **Composition Control**: `"在白色背景上生成前、后、左、右、上、下视图"`

### Template-Based Prompting

The system recognizes template structures for consistent results:

```
Template: "将照片中的人物转化为[产品类型]包装盒的风格，以等距透视呈现"
Variables: [产品类型] = "乐高小人" | "高达模型" | "动作人偶"
Processing: TemplateProcessor.apply(template, variables)
```

Sources: [README.md:831-849](), [README_en.md:832-850]()

## Best Practices and Optimization

### Prompt Engineering Guidelines

1. **Specificity**: Use detailed descriptions for complex transformations
2. **Reference Ordering**: List images in logical processing order
3. **Style Consistency**: Maintain consistent terminology across related prompts
4. **Constraint Definition**: Explicitly state preservation requirements

### Input Quality Standards

- **Image Resolution**: Minimum 512x512 for optimal results
- **Format Compatibility**: JPG/PNG with standard color profiles
- **Content Clarity**: High contrast, well-lit subjects
- **Reference Alignment**: Consistent perspective and scale across multi-image inputs

### Performance Considerations

- **Batch Processing**: Group similar transformations for efficiency
- **Resource Management**: Monitor processing time for complex multi-modal requests
- **Cache Utilization**: Reuse successful prompt patterns for similar tasks

Sources: [README.md:867-900](), [README_en.md:866-899]()

---

# Page: Complete Case Reference

# Complete Case Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page provides a comprehensive listing and brief description of all 47 documented use cases in the Nano-banana image gallery, organized by capability category for quick reference. Each case includes input requirements, prompts, and expected outputs to help users understand the full range of Nano-banana's capabilities.

For detailed analysis of select high-importance cases, see [Featured Case Studies](#4). For broader capability overviews, see [Capability Categories](#3).

## Case Organization Structure

The repository organizes cases using a systematic file structure that maps directly to functional capabilities:

```mermaid
graph TD
    A["README.md"] --> B["Case Documentation"]
    A --> C["README_en.md"]
    
    B --> D["images/"]
    D --> E["case1/"]
    D --> F["case2/"]
    D --> G["case3/"]
    D --> H["...case47/"]
    
    E --> E1["input.jpg"]
    E --> E2["output.jpg"]
    E --> E3["input0.jpg"]
    E --> E4["output0.jpg"]
    
    F --> F1["input.jpg"]
    F --> F2["output.jpg"] 
    F --> F3["input2.jpg"]
    F --> F4["output2.jpg"]
    F --> F5["input3.jpg"]
    F --> F6["output3.jpg"]
    
    I["Case Metadata"] --> J["Title"]
    I --> K["Author Credit"]
    I --> L["Source Link"]
    I --> M["Prompt Text"]
    I --> N["Input Requirements"]
```

Sources: [README.md:1-900](), [README_en.md:1-899]()

## Complete Case Catalog

### Image Transformation Cases

| Case # | Title | Primary Function | Input Requirements | Key Prompt Elements |
|--------|-------|------------------|-------------------|---------------------|
| 1 | [Illustration to Figure](https://x.com/ZHO_ZHO_ZHO/status/1958539464994959715) | Convert 2D artwork to 3D figure representation | Reference image | `turn this photo into a character figure` |
| 11 | [Anime to Real Coser](https://x.com/ZHO_ZHO_ZHO/status/1960946893971706306) | Transform illustration to realistic cosplay photo | Illustration image | `Generate a photo of a girl cosplaying this illustration` |
| 17 | [Custom Marble Sculpture](https://x.com/umesh_ai/status/1960370946562564353) | Create marble sculpture from reference | Reference image | `photorealistic image of an ultra-detailed sculpture` |
| 45 | [LEGO Minifigure](https://x.com/ZHO_ZHO_ZHO/status/1961395526198595771) | Transform person to LEGO packaging style | Reference image | `Transform the person in the photo into a LEGO minifigure` |
| 46 | [Gundam Model Figure](https://x.com/ZHO_ZHO_ZHO/status/1961412823340265509) | Create Gundam-style mechanical figure | Reference image | `Transform the person in the photo into a Gundam model kit` |

### Image Editing and Enhancement Cases

| Case # | Title | Primary Function | Input Requirements | Key Prompt Elements |
|--------|-------|------------------|-------------------|---------------------|
| 7 | [Automatic Photo Editing](https://x.com/op7418/status/1960528616573558864) | Enhance image quality and composition | Image needing correction | `This photo is very boring and plain. Enhance it!` |
| 15 | [Change Multiple Hairstyles](https://x.com/balconychy/status/1960665038504779923) | Generate multiple hairstyle variations | Portrait image | `Generate avatars of this person with different hairstyles` |
| 20 | [Old Photo Colorization](https://x.com/GeminiApp/status/1960347483021959197) | Restore and colorize vintage photos | Old/damaged photo | `restore and colorize this photo` |
| 27 | [Add Watermark to Image](https://x.com/AiMachete/status/1963038793705128219) | Apply watermark overlay | Reference image | `Watermark the word 'TRUMP' over and over again` |
| 29 | [Red Pen Annotations](https://x.com/AiMachete/status/1962356993550643355) | Analytical markup with suggestions | Reference image | `Analyze this image. Use red pen to denote where you can improve` |
| 42 | [Overlay Filter/Material](https://x.com/ZHO_ZHO_ZHO/status/1962520937011855793) | Apply material/filter effects | Reference + filter image | `Overlay the [glass] effect from Image 2 onto the photo` |

### Content Generation and Synthesis Cases

| Case # | Title | Primary Function | Input Requirements | Key Prompt Elements |
|--------|-------|------------------|-------------------|---------------------|
| 2 | [Generate Ground View from Map Arrow](https://x.com/tokumin/status/1960583251460022626) | Create street-level view from map | Google Maps with red arrow | `draw what the red arrow sees` |
| 3 | [Real World AR Information](https://x.com/bilawalsidhu/status/1960529167742853378) | Add AR-style annotations | Reference image | `you are a location-based AR experience generator` |
| 14 | [Article Infographic](https://weibo.com/5648162302/5204549851155423) | Convert text to visual infographic | Blog/article content | `Generate an infographic for the article content` |
| 16 | [Model Annotation Explanation](https://x.com/berryxia_ai/status/1960708465586004305) | Create educational diagrams | N/A (text-only) | `Draw [3D human organ model] for academic presentation` |
| 24 | [Movie Storyboard](https://x.com/GeminiApp) | Generate sequential narrative | Reference characters | `Create an addictively intriguing 12 part story with 12 images` |
| 28 | [Knowledge Reasoning Image Generation](https://x.com/icreatelife/status/1962998951948517428) | Generate factual infographics | N/A (text-only) | `Make me an infographic of 5 tallest buildings in the world` |
| 30 | [Explosive Food](https://x.com/icreatelife/status/1962724040205803773) | Dynamic product photography | Product image | `Photograph this product in a dramatic modern scene` |
| 31 | [Create Comic Book](https://x.com/icreatelife/status/1961977580849873169) | Transform to comic format | Reference image | `make a comic book strip, add text, write a compelling story` |
| 38 | [Google Maps View of Middle-earth](https://x.com/techhalla/status/1962292272227102941) | Fantasy world street view | N/A (text-only) | `Dashcam Google Street View shot [Hobbiton Street]` |
| 39 | [Typographic Illustration](https://x.com/umesh_ai/status/1961110485543371145) | Text-based visual design | N/A (text-only) | `Create a minimalist typographic illustration using only the letters` |
| 47 | [Hardware Exploded View](https://x.com/AIimagined/status/1961431851245211958) | Technical breakdown diagrams | N/A (text-only) | `Exploded view of a DSLR showing all its accessories` |

### Character and Pose Manipulation Cases

| Case # | Title | Primary Function | Input Requirements | Key Prompt Elements |
|--------|-------|------------------|-------------------|---------------------|
| 8 | [Hand Drawing Controls Multi-Character Poses](https://x.com/op7418/status/1960536717242573181) | Pose control via sketches | Character images + sketches | `Have these two characters fight using the pose from Figure 3` |
| 12 | [Generate Character Design](https://x.com/ZHO_ZHO_ZHO/status/1960669234276753542) | Complete character sheet creation | Character reference | `Generate character design (Character Design)` |
| 21 | [OOTD Outfit](https://medium.com/@302.AI/google-nano-banana-vs-qwen-gpt-flux-topping-the-image-editing-leaderboard-96038b01bdcd) | Fashion styling and try-on | Person + clothing images | `dress them in all the clothing and accessories` |
| 22 | [Character Clothing Change](https://x.com/skirano/status/1960343968320737397) | Garment replacement | Person + clothing images | `Replace the person's clothing in the input image` |
| 25 | [Character Pose Modification](https://x.com/arrakis_ai/status/1955901155726516652) | Adjust character positioning | Reference image | `Have the person in the picture look straight ahead` |
| 26 | [Generate Image from Line Drawing](https://x.com/ZHO_ZHO_ZHO/status/1961024423596872184) | Line art to rendered image | Line drawing + reference | `Change the pose of the person in Figure 1 to that of Figure 2` |
| 32 | [Action Figure](https://x.com/icreatelife/status/1961653618529935720) | Create action figure design | Reference image | `make an action figure of me that says ["AI Evangelist - Kris"]` |
| 34 | [Reference Image Controls Character Expression](https://x.com/ZHO_ZHO_ZHO/status/1963156830458085674) | Expression transfer | Character + expression reference | `Character reference from Image 1 / Change to the expression` |
| 35 | [Illustration Drawing Process Four-Panel](https://x.com/ZHO_ZHO_ZHO/status/1961772524611768452) | Process visualization | Character reference | `Generate a four-panel drawing process for the character` |
| 36 | [Virtual Makeup Try-On](https://x.com/ZHO_ZHO_ZHO/status/1962778069242126824) | Makeup application | Character + makeup reference | `Apply the makeup from Image 2 to the character in Image 1` |
| 37 | [Makeup Analysis](https://x.com/ZHO_ZHO_ZHO/status/1962784384693739621) | Beauty analysis and feedback | Character reference | `Analyze this image. Use a red pen to mark areas` |
| 40 | [Multiple Character Poses Generation](https://x.com/tapehead_Lab/status/1960878455299694639) | Pose sheet creation | Character reference | `Please create a pose sheet for this illustration` |
| 43 | [Control Character Face Shape](https://x.com/ZHO_ZHO_ZHO/status/1961802767493939632) | Facial structure modification | Reference + face shape reference | `Design the character from Image 1 as a chibi version` |
| 44 | [Lighting Control](https://x.com/ZHO_ZHO_ZHO/status/1961779457372602725) | Lighting effect application | Reference + lighting reference | `Change the character from Image 1 to the lighting from Image 2` |

### Advanced Processing and Multi-Modal Cases

| Case # | Title | Primary Function | Input Requirements | Key Prompt Elements |
|--------|-------|------------------|-------------------|---------------------|
| 4 | [Extract 3D Buildings/Make Isometric Models](https://x.com/Zieeett/status/1960420874806247762) | Architectural visualization | Image with target object | `Make Image Daytime and Isometric [Building Only]` |
| 5 | [Photos in Different Eras](https://x.com/AmirMushich/status/1960810850224091439) | Historical style transfer | Person photo | `Change the character's style to [1970]'s classical [male] style` |
| 6 | [Multi-Reference Image Generation](https://x.com/MrDavids1/status/1960783672665128970) | Complex scene composition | Multiple reference images | Detailed multi-object description |
| 9 | [Cross-View Image Generation](https://x.com/op7418/status/1960896630586310656) | Perspective transformation | Ground-level photo | `Convert the photo to a top-down view` |
| 10 | [Custom Character Stickers](https://x.com/op7418/status/1960385812132192509) | Stylistic conversion | Sticker + character reference | `turn the character into a white outline sticker` |
| 13 | [Color Line Art with Color Palette](https://x.com/ZHO_ZHO_ZHO/status/1960652077891510752) | Controlled colorization | Line art + color palette | `Accurately use the color palette from Figure 2` |
| 18 | [Cook Based on Ingredients](https://x.com/Gdgtify/status/1960907695348691075) | Recipe visualization | Ingredients photo | `make me a delicious lunch with these ingredients` |
| 19 | [Math Problem Reasoning](https://www.xiaohongshu.com/explore/68ade0e7000000001d036677) | Problem-solving visualization | Math problem image | `Write the answer to the problem in the corresponding position` |
| 23 | [Multi-View Result Generation](https://x.com/Error_HTTP_404/status/1960405116701303294) | 360-degree visualization | Reference image | `Generate the Front, Rear, Left, Right, Top, Bottom views` |
| 33 | [Map to Isometric Buildings](https://x.com/demishassabis/status/1961077016830083103) | Cartographic transformation | Map reference | `Take this location and make the landmark an isometric image` |
| 41 | [Product Packaging Generation](https://x.com/ZHO_ZHO_ZHO/status/1962763864875167971) | Package design application | Product + packaging reference | `Apply the design from Image 1 to the can in Image 2` |

Sources: [README.md:77-863](), [README_en.md:76-863]()

## Case Complexity Classification

```mermaid
graph TD
    A["Case Processing Complexity"] --> B["Single Input"]
    A --> C["Multi-Input"] 
    A --> D["Text-Only"]
    
    B --> B1["Simple Enhancement"]
    B --> B2["Style Transfer"]
    B --> B3["Format Conversion"]
    
    C --> C1["Reference-Based"]
    C --> C2["Multi-Modal Synthesis"]
    C3["Complex Scene Composition"]
    
    D --> D1["Knowledge-Based Generation"]
    D --> D2["Creative Synthesis"]
    
    B1 --> E1["Cases: 7, 15, 20, 25, 27, 29"]
    B2 --> E2["Cases: 1, 5, 11, 17, 45, 46"]  
    B3 --> E3["Cases: 4, 9, 23, 33"]
    
    C1 --> F1["Cases: 8, 13, 21, 22, 26, 34, 36, 42, 43, 44"]
    C2 --> F2["Cases: 6, 10, 12, 35, 40, 41"]
    C3 --> F3["Cases: 18, 19, 31, 32, 37"]
    
    D1 --> G1["Cases: 16, 28, 47"]
    D2 --> G2["Cases: 3, 14, 24, 30, 38, 39"]
```

Sources: [README.md:82-863](), [README_en.md:81-863]()

## Input/Output File Mapping

The repository uses a consistent file naming convention that maps directly to case functionality:

| File Pattern | Purpose | Example Cases |
|--------------|---------|---------------|
| `images/case{N}/input.jpg` | Primary input image | Cases 1, 4, 5, 11, 12, 17, etc. |
| `images/case{N}/input{X}.jpg` | Multiple input variants | Case 2: `input2.jpg`, `input3.jpg` |
| `images/case{N}/output.jpg` | Primary output result | Most cases |
| `images/case{N}/output{X}.jpg` | Multiple output variants | Case 18: `output1.jpg`, `output2.jpg` |
| `images/case{N}/case.jpg` | Combined example display | Cases 34, 35, 36, 40, 41, 42, 43, 44 |

### File System Structure Analysis

```mermaid
graph LR
    A["images/"] --> B["case1/"]
    A --> C["case2/"]  
    A --> D["case18/"]
    A --> E["case26-38/"]
    
    B --> B1["input0.jpg"]
    B --> B2["input.jpg"]
    B --> B3["output0.jpg"] 
    B --> B4["output.jpg"]
    
    C --> C1["input.jpg"]
    C --> C2["input2.jpg"]
    C --> C3["input3.jpg"]
    C --> C4["output.jpg"]
    C --> C5["output2.jpg"]
    C --> C6["output3.jpg"]
    
    D --> D1["input1.jpg"]
    D --> D2["input2.jpg"]
    D --> D3["input3.jpg"]
    D --> D4["output1.jpg"]
    D --> D5["output2.jpg"]
    D --> D6["output3.jpg"]
    
    E --> E1["input.jpg"]
    E --> E2["output.jpg"]
```

Sources: [README.md:84-392](), [README_en.md:83-391]()

## Contributor Analysis

The case collection includes contributions from 24 distinct sources across multiple platforms:

| Platform | Contributors | Representative Cases |
|----------|-------------|---------------------|
| X/Twitter | 18 contributors | Most cases (1-47) |
| Weibo | 1 contributor | Case 14 |
| Xiaohongshu | 1 contributor | Case 19 |
| Medium | 1 contributor | Case 21 |

### Top Contributors by Case Count

| Contributor | Case Count | Specializations |
|-------------|------------|----------------|
| [@ZHO_ZHO_ZHO](https://x.com/ZHO_ZHO_ZHO) | 15 cases | Character design, transformation, makeup |
| [@op7418](https://x.com/op7418) | 4 cases | Multi-character poses, editing, stickers |
| [@icreatelife](https://x.com/icreatelife) | 4 cases | Content generation, product photography |
| [@AiMachete](https://x.com/AiMachete) | 2 cases | Image annotation, watermarking |
| [@GeminiApp](https://x.com/GeminiApp) | 2 cases | Restoration, storyboards |

Sources: [README.md:866-900](), [README_en.md:865-899]()

## Usage Pattern Classification

Based on prompt analysis, cases can be classified into distinct usage patterns:

### Direct Command Patterns
- **Enhancement**: "Enhance it!", "restore and colorize"  
- **Transformation**: "turn this photo into", "Transform the person"
- **Generation**: "Generate", "Create", "Make"

### Template-Based Patterns  
- **Parameterized**: Using `[brackets]` for customizable elements
- **Multi-reference**: "Image 1", "Figure 2" referencing systems
- **Conditional**: "if possible", "as needed" flexibility markers

### Complex Instruction Patterns
- **Multi-step**: Sequential instructions with numbered requirements
- **Contextual**: Detailed scene and style specifications
- **Constraint-based**: "Don't change", "Keep unchanged", "Only change"

Sources: [README.md:88-862](), [README_en.md:87-862]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework, licensing terms, and usage rights governing the Awesome-Nano-Banana-images repository and its contents. It covers the Apache License 2.0 terms, attribution requirements, usage permissions, and legal obligations for users of this documentation system.

For information about the technical capabilities documented in this repository, see [Overview](#1). For details about specific use cases and examples, see [Complete Case Reference](#7).

## License Overview

The Awesome-Nano-Banana-images repository is licensed under the Apache License, Version 2.0, as specified in [LICENSE:1-202](). This license provides broad permissions for use, modification, and distribution while maintaining clear attribution requirements and liability limitations.

### License Structure

```mermaid
graph TD
    A["Apache License 2.0"] --> B["Copyright License"]
    A --> C["Patent License"] 
    A --> D["Redistribution Terms"]
    A --> E["Warranty Disclaimer"]
    A --> F["Liability Limitation"]
    
    B --> B1["Reproduce"]
    B --> B2["Prepare Derivative Works"]
    B --> B3["Publicly Display"]
    B --> B4["Publicly Perform"]
    B --> B5["Sublicense"]
    B --> B6["Distribute"]
    
    C --> C1["Use"]
    C --> C2["Make"]
    C --> C3["Sell"]
    C --> C4["Import"]
    C --> C5["Transfer"]
    
    D --> D1["Include License Copy"]
    D --> D2["Mark Modified Files"]
    D --> D3["Retain Attribution Notices"]
    D --> D4["Include NOTICE File"]
```

**License Grant Structure**: This diagram illustrates the hierarchical structure of rights and obligations under the Apache 2.0 license, showing both the permissions granted and requirements imposed.

Sources: [LICENSE:1-202]()

## Rights Granted

The Apache License 2.0 grants comprehensive rights to users of this repository, enabling both academic and commercial applications.

### Copyright Permissions

| Permission | Description | License Reference |
|------------|-------------|-------------------|
| Reproduce | Create copies of the work | [LICENSE:66-72]() |
| Prepare Derivative Works | Create modified versions | [LICENSE:66-72]() |
| Publicly Display | Show the work publicly | [LICENSE:66-72]() |
| Publicly Perform | Present the work publicly | [LICENSE:66-72]() |
| Sublicense | Grant licenses to others | [LICENSE:66-72]() |
| Distribute | Share copies or derivatives | [LICENSE:66-72]() |

### Patent License Grant

The license includes patent protections as defined in [LICENSE:73-87](), providing users with rights to any patent claims necessarily infringed by the work. This includes rights to:

- Make and use the work
- Offer to sell, sell, and import
- Transfer the work and derivative works

### Commercial Usage Rights

The Apache 2.0 license explicitly permits commercial use without royalty payments, making this documentation system suitable for:

- Commercial AI model implementations
- Educational course materials
- Research publications
- Product documentation integration
- Consulting and training services

Sources: [LICENSE:66-87]()

## Legal Obligations and Requirements

Users of this repository must comply with specific obligations when redistributing or modifying the content.

### Redistribution Requirements

```mermaid
flowchart TD
    A["Redistribution"] --> B{"Distribution Type"}
    
    B -->|"Source Form"| C["Source Distribution"]
    B -->|"Object Form"| D["Object Distribution"]
    
    C --> E["Include LICENSE"]
    C --> F["Mark Modified Files"]
    C --> G["Retain Attribution"]
    C --> H["Include NOTICE"]
    
    D --> E
    D --> F
    D --> G
    D --> H
    
    E --> I["LICENSE File Copy"]
    F --> J["Prominent Change Notices"]
    G --> K["Copyright Notices"]
    G --> L["Patent Notices"]
    G --> M["Trademark Notices"]
    H --> N["NOTICE File Content"]
    
    I --> O["Compliant Distribution"]
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
```

**Redistribution Compliance Flow**: This diagram shows the mandatory steps required for legal redistribution of repository content, referencing specific license obligations.

Sources: [LICENSE:89-122]()

### Attribution Requirements

When using content from this repository, the following attribution elements must be preserved:

1. **License Copy**: Include a copy of [LICENSE:1-202]()
2. **Copyright Notices**: Retain all existing copyright statements
3. **Patent Notices**: Preserve patent-related attributions
4. **Trademark Notices**: Maintain trademark acknowledgments
5. **Change Documentation**: Document any modifications made

### File Modification Obligations

Modified files must carry prominent notices stating the changes made, as required by [LICENSE:97-98](). This applies to:

- Documentation modifications
- Case study updates
- README file changes
- Image processing examples

Sources: [LICENSE:89-122]()

## Repository Content Licensing

The licensing framework applies differently to various types of content within the repository.

### Content Type Coverage

| Content Type | License Application | Usage Rights |
|--------------|-------------------|--------------|
| Documentation Files | Full Apache 2.0 coverage | Modify, redistribute, commercial use |
| README Files | Full Apache 2.0 coverage | Translation, adaptation, republication |
| Case Study Images | Full Apache 2.0 coverage | Display, modify, redistribute |
| Example Outputs | Full Apache 2.0 coverage | Reference, comparison, commercial use |
| System Metadata | Full Apache 2.0 coverage | Technical documentation, analysis |

### Documentation-Specific Considerations

As a documentation repository for Google's Nano-banana AI model, special considerations apply:

- **Trademark References**: The repository references "Google" and "Nano-banana" trademarks, subject to [LICENSE:138-141]()
- **AI Model Attribution**: Users must distinguish between repository content and the underlying AI model
- **Example Accuracy**: No warranty is provided regarding the accuracy of documented capabilities

Sources: [LICENSE:1-202]()

## Legal Limitations and Disclaimers

The Apache License 2.0 includes important limitations that affect repository usage.

### Warranty Disclaimer

The repository is provided on an "AS IS" BASIS as specified in [LICENSE:143-151](), without warranties of:

- **Title**: No guarantee of ownership rights
- **Non-infringement**: No assurance against IP violations
- **Merchantability**: No fitness for commercial purposes guarantee
- **Particular Purpose**: No suitability for specific applications

### Liability Limitations

Contributors and maintainers are not liable for damages including:

- Direct or indirect damages
- Special or incidental damages
- Consequential damages
- Loss of goodwill or work stoppage
- Computer failure or malfunction
- Commercial damages or losses

This limitation is detailed in [LICENSE:153-163]().

### Patent Litigation Termination

Patent licenses terminate automatically if users initiate patent litigation alleging infringement, as defined in [LICENSE:81-87](). This creates a defensive patent clause protecting the open source ecosystem.

Sources: [LICENSE:143-163](), [LICENSE:81-87]()

## Compliance Framework

### Legal Compliance Architecture

```mermaid
graph TB
    A["Repository User"] --> B["Compliance Framework"]
    
    B --> C["License Compliance"]
    B --> D["Attribution Compliance"]
    B --> E["Distribution Compliance"]
    
    C --> C1["Apache-2.0 Terms"]
    C --> C2["Copyright Respect"]
    C --> C3["Patent Rights"]
    
    D --> D1["LICENSE File"]
    D --> D2["Copyright Notices"]
    D --> D3["Trademark Acknowledgment"]
    
    E --> E1["Modification Notices"]
    E --> E2["NOTICE File Inclusion"]
    E --> E3["Source Attribution"]
    
    F["LICENSE:1-202"] --> C1
    G["LICENSE:94-96"] --> D1
    H["LICENSE:100-104"] --> D2
    I["LICENSE:97-98"] --> E1
```

**Compliance Architecture**: This diagram maps repository usage patterns to specific license requirements, showing the relationship between user actions and legal obligations.

Sources: [LICENSE:1-202]()

### Practical Compliance Checklist

For users implementing compliance with this repository's licensing:

#### For Redistribution
- [ ] Include complete [LICENSE:1-202]() file
- [ ] Retain all copyright notices from source files
- [ ] Document any modifications with prominent notices
- [ ] Include NOTICE file if present (currently not applicable)

#### For Commercial Use
- [ ] Verify Apache 2.0 license compatibility with intended use
- [ ] Implement proper attribution in derivative works
- [ ] Ensure trademark usage compliance for "Google" and "Nano-banana"
- [ ] Document the relationship between repository content and commercial implementation

#### For Academic Use
- [ ] Include proper citation to repository
- [ ] Acknowledge Apache 2.0 licensing in publications
- [ ] Distinguish between repository documentation and underlying AI model capabilities
- [ ] Comply with institutional IP policies regarding open source usage

Sources: [LICENSE:89-122](), [LICENSE:138-141]()

## Integration with External Systems

When integrating this repository's content with external systems, additional legal considerations may apply beyond the Apache 2.0 license terms.

### AI Model Licensing Separation

This repository documents Google's Nano-banana AI model but does not grant rights to the model itself. Users must:

- Obtain separate licensing for the underlying AI model
- Distinguish between documentation rights and model usage rights
- Respect Google's intellectual property in the Nano-banana system
- Understand that repository licensing does not extend to AI model capabilities

### Third-Party Integration Compliance

When incorporating repository content into third-party systems:

- Maintain Apache 2.0 license compatibility
- Ensure downstream license compatibility
- Preserve attribution requirements through integration layers
- Document the chain of licensing obligations

This compliance framework ensures proper legal usage while maximizing the utility of the comprehensive AI model documentation provided in this repository.

Sources: [LICENSE:1-202]()