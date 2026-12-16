<!-- source: DeepWiki mcp.deepwiki.com · repo PicoTrex/Awesome-Nano-Banana-images · page 6 Usage Guide and Interface Reference · fetched 2026-11-19 -->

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

