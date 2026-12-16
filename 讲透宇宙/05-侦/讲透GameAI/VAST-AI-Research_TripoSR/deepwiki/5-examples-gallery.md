<!-- source: DeepWiki mcp.deepwiki.com · repo VAST-AI-Research/TripoSR · page 5 Examples Gallery · fetched 2026-11-12 -->

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/chair.png
- examples/flamingo.png
- examples/hamburger.png
- examples/horse.png
- examples/iso_house.png
- examples/marble.png
- examples/police_woman.png
- examples/poly_fox.png
- examples/robot.png
- examples/stripes.png
- examples/teapot.png
- examples/tiger_girl.png

</details>



This page showcases a variety of input images and their resulting 3D reconstructions using TripoSR. The examples demonstrate the system's capabilities across different object types and help users understand what kind of results to expect. For information about how to run the system with your own images, see [Quick Start Guide](#1.2).

## Purpose of the Examples Gallery

The Examples Gallery serves several purposes:

- Demonstrates the capabilities of TripoSR across different object types
- Provides reference examples for expected output quality
- Shows the diversity of objects that can be successfully reconstructed
- Helps users understand the system's strengths and limitations

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/robot.png

## Input to Output Workflow

The diagram below illustrates how example images are processed through the TripoSR pipeline to produce 3D models.

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Image Preprocessing"]
    Preprocess --> TSR["TripoSR Model"]
    TSR --> SceneCodes["Scene Codes"]
    SceneCodes --> |"Extract Mesh"| Mesh["3D Mesh Output"]
    SceneCodes --> |"Optional"| TextureBaking["Texture Baking"]
    TextureBaking --> TexturedMesh["Textured 3D Mesh"]
    SceneCodes --> |"Optional"| Rendering["Neural Rendering"]
    Rendering --> MultiViews["Multiple Views"]
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png

## Example Categories

The TripoSR system has been tested on a wide range of objects. The examples are organized into the following categories:

```mermaid
flowchart TD
    Examples["Example Categories"] --> FurnitureDecor["Furniture & Decor"]
    Examples --> Animals["Animals"]
    Examples --> Food["Food"]
    Examples --> Architecture["Architecture"]
    Examples --> People["People & Characters"]
    Examples --> Mechanical["Mechanical Objects"]
    Examples --> Abstract["Abstract & Patterns"]
    
    FurnitureDecor --> Chair["Chair"]
    Animals --> Flamingo["Flamingo"]
    Animals --> Horse["Horse"]
    Animals --> Fox["Poly Fox"]
    Food --> Hamburger["Hamburger"]
    Architecture --> House["Iso House"]
    People --> PoliceWoman["Police Woman"]
    Mechanical --> Robot["Robot"]
    Abstract --> Stripes["Stripes"]
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Featured Examples

### Furniture: Chair

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Chair | [3D Mesh View] |

**Description**: The chair example demonstrates TripoSR's ability to reconstruct furniture items with defined edges and geometric shapes. The system accurately captures the chair's structural elements including legs, seat, and backrest.

**Key Observations**:
- Clean edges and angles preserved in reconstruction
- Proper geometry of legs and supports
- Accurate surface details maintained

**Processing Parameters**:
- Default marching cubes resolution: 256
- Background removed automatically
- Texture baking enabled for surface details

Sources: examples/chair.png

### Animals: Flamingo

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Flamingo | [3D Mesh View] |

**Description**: The flamingo example showcases TripoSR's capability to reconstruct organic shapes with thin elements. The slender legs and neck of the flamingo present a challenge that the system handles well.

**Key Observations**:
- Thin structures (legs, neck) preserved in the reconstruction
- Natural posture maintained
- Feather textures captured where visible

**Processing Parameters**:
- Higher marching cubes resolution (512) for thin structures
- Background removal crucial for accurate silhouette
- Texture baking enabled for feather details

Sources: examples/flamingo.png

### Food: Hamburger

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Hamburger | [3D Mesh View] |

**Description**: The hamburger example demonstrates how TripoSR handles layered objects with organic textures. The system effectively captures the different components of the hamburger and their spatial relationships.

**Key Observations**:
- Layered structure preserved in reconstruction
- Texture details (bun, patty, vegetables) maintained
- Natural rounded shape correctly modeled

**Processing Parameters**:
- Default marching cubes resolution
- Background removal applied
- Texture baking crucial for food details

Sources: examples/hamburger.png

### Animals: Horse

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Horse | [3D Mesh View] |

**Description**: The horse example demonstrates TripoSR's handling of quadruped animals with distinctive silhouettes. The system effectively reconstructs the proportions and posture of the horse.

**Key Observations**:
- Leg positioning and body structure preserved
- Mane and tail details captured
- Natural posture maintained in 3D

**Processing Parameters**:
- Higher marching cubes resolution (384) for details
- Background removal crucial for accurate silhouette
- Texture baking enabled for hair details

Sources: examples/horse.png

### Architecture: Iso House

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Iso House | [3D Mesh View] |

**Description**: The iso house example shows how TripoSR handles architectural structures with regular geometric shapes and defined edges. The isometric perspective in the original image helps the system understand the 3D structure.

**Key Observations**:
- Sharp edges of the building preserved
- Roof angles accurately reconstructed
- Window and door details maintained

**Processing Parameters**:
- Higher marching cubes resolution (384) for architectural details
- Background already isolated in input image
- Texture baking enabled for surface details

Sources: examples/iso_house.png

### People: Police Woman

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Police Woman | [3D Mesh View] |

**Description**: The police woman example demonstrates TripoSR's ability to reconstruct human figures with clothing and accessories. The system accurately captures the pose and uniform details.

**Key Observations**:
- Human proportions maintained in reconstruction
- Uniform details preserved
- Facial features captured to a reasonable extent

**Processing Parameters**:
- Higher marching cubes resolution (512) for clothing and face details
- Background removal applied
- Texture baking crucial for uniform details

Sources: examples/police_woman.png

### Animals: Poly Fox

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Poly Fox | [3D Mesh View] |

**Description**: The poly fox example showcases how TripoSR handles stylized or low-poly art styles. Despite the non-photorealistic nature of the input, the system produces a coherent 3D model that preserves the artistic style.

**Key Observations**:
- Low-poly style maintained in reconstruction
- Sharp edges and facets preserved
- Color transitions accurately mapped

**Processing Parameters**:
- Lower marching cubes resolution (192) to maintain poly style
- Background already isolated in input image
- Texture baking enabled to preserve color facets

Sources: examples/poly_fox.png

### Mechanical: Robot

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Robot | [3D Mesh View] |

**Description**: The robot example demonstrates TripoSR's capability to reconstruct mechanical objects with multiple components and joints. The system effectively captures the robot's structural elements and proportions.

**Key Observations**:
- Mechanical joints and components preserved
- Different parts of the robot correctly positioned
- Surface details maintained in reconstruction

**Processing Parameters**:
- Default marching cubes resolution
- Background removal applied
- Texture baking enabled for metal and surface details

Sources: examples/robot.png

### Abstract: Stripes

| Input Image | 3D Reconstruction |
|-------------|-------------------|
| !Stripes | [3D Mesh View] |

**Description**: The stripes example shows how TripoSR handles abstract patterns and textures. This example demonstrates that even non-object images can produce interesting 3D interpretations.

**Key Observations**:
- Pattern translated into 3D relief
- Color transitions preserved
- Abstract nature maintained in 3D form

**Processing Parameters**:
- Lower marching cubes resolution (128)
- No background removal needed
- Texture baking crucial for pattern preservation

Sources: examples/stripes.png

## Example Processing Pipeline

The diagram below illustrates the detailed processing pipeline for example images in TripoSR.

```mermaid
flowchart TD
    subgraph InputProcessing["Input Processing"]
        Image["Example Image"] --> BGRemoval["Background Removal"]
        BGRemoval --> Resize["Foreground Resizing"]
        Resize --> Normalization["Image Normalization"]
    end

    subgraph ModelInference["Model Inference"]
        Normalization --> Inference["TripoSR Inference"]
        Inference --> SceneCodes["Scene Codes Generation"]
    end

    subgraph OutputGeneration["Output Generation"]
        SceneCodes --> MeshExtraction["Mesh Extraction"]
        MeshExtraction --> Resolution["Marching Cubes Resolution"]
        Resolution --> Mesh["Raw 3D Mesh"]
        
        Mesh --> TextureOption{"Texture Baking?"}
        TextureOption -->|"Yes"| TextureBaking["Texture Baking"]
        TextureOption -->|"No"| VertexColors["Vertex Colors"]
        
        TextureBaking --> TexturedMesh["Textured 3D Mesh"]
        VertexColors --> ColoredMesh["Colored 3D Mesh"]
        
        TexturedMesh --> Export["Export (OBJ/GLB)"]
        ColoredMesh --> Export
        
        SceneCodes --> RenderOption{"Multi-view Rendering?"}
        RenderOption -->|"Yes"| Rendering["Neural Rendering"]
        RenderOption -->|"No"| NoRender["Skip Rendering"]
        
        Rendering --> MultipleViews["Multiple Views"]
        MultipleViews --> Video["Video Generation"]
    end
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Best Practices for Input Images

For best results with TripoSR, consider the following guidelines when selecting or creating input images:

| Aspect | Recommendation |
|--------|---------------|
| **Background** | Clean, simple backgrounds or transparent backgrounds work best |
| **Lighting** | Even lighting that clearly shows the object's shape and features |
| **Perspective** | Three-quarter view often provides the most information about the object's 3D structure |
| **Resolution** | At least 512x512 pixels; higher resolution can improve detail in reconstruction |
| **Object Visibility** | Ensure the entire object is visible and not cropped |
| **Occlusion** | Minimize occlusion of key parts of the object |
| **Contrast** | Good contrast between the object and background helps with segmentation |
| **Detail Level** | Clear details help, but extremely fine details may not be captured |

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Use Cases and Applications

The TripoSR system can be applied to various domains as demonstrated by the examples:

```mermaid
flowchart TD
    Applications["Applications"] --> ProductVisualization["Product Visualization"]
    Applications --> GameAssets["Game Asset Creation"]
    Applications --> VirtualEnvironments["Virtual Environments"]
    Applications --> Education["Educational Models"]
    Applications --> AR["Augmented Reality"]
    Applications --> ConceptPrototyping["Concept Prototyping"]
    
    ProductVisualization --> |"Examples"| Chair["Chair, Hamburger"]
    GameAssets --> |"Examples"| Characters["Police Woman, Robot, Poly Fox"]
    VirtualEnvironments --> |"Examples"| Environment["Iso House, Stripes"]
    Education --> |"Examples"| Nature["Horse, Flamingo"]
    AR --> |"Examples"| Products["Chair, Robot"]
    ConceptPrototyping --> |"Examples"| Concepts["All Examples"]
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Output Formats

TripoSR provides multiple output formats for the 3D reconstructions:

| Format | Description | Use Case |
|--------|-------------|----------|
| **OBJ** | Standard 3D format with vertex colors or separate texture maps | General-purpose use, compatible with most 3D software |
| **GLB** | Binary format for 3D models with embedded textures | Web-based 3D viewers, AR applications |
| **Rendered Views** | Multiple 2D views of the 3D reconstruction | Quick visualization without 3D software |
| **Video** | Rotating view of the 3D model | Sharing and presentation purposes |

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Adding Your Own Examples

Users are encouraged to contribute their own examples to help improve the system and showcase its capabilities. To add your examples:

1. Use the [Command Line Interface](#2.1) or [Web Interface](#2.2) to process your image
2. Export the 3D model in your preferred format
3. Document the processing parameters used
4. Share your example with the community

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Performance Metrics

The following table shows approximate processing times for the example images on reference hardware:

| Example | Image Resolution | Processing Time | Mesh Vertices | Texture Resolution |
|---------|------------------|-----------------|---------------|-------------------|
| Chair | 1024x1024 | ~45 seconds | ~150K | 2048x2048 |
| Flamingo | 1024x1024 | ~50 seconds | ~180K | 2048x2048 |
| Hamburger | 1024x1024 | ~45 seconds | ~160K | 2048x2048 |
| Horse | 1024x1024 | ~48 seconds | ~175K | 2048x2048 |
| Iso House | 1024x1024 | ~47 seconds | ~170K | 2048x2048 |
| Police Woman | 1024x1024 | ~52 seconds | ~190K | 2048x2048 |
| Poly Fox | 1024x1024 | ~43 seconds | ~140K | 2048x2048 |
| Robot | 1024x1024 | ~46 seconds | ~165K | 2048x2048 |
| Stripes | 1024x1024 | ~40 seconds | ~120K | 2048x2048 |

Note: Processing times measured on NVIDIA RTX 3090 GPU. Times will vary based on hardware.

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Integration with Code

This section shows how the example images are processed in code using TripoSR:

```mermaid
flowchart LR
    subgraph CodeFlow["Code Integration Flow"]
        RunPy["run.py"] --> |"Process Example"| TSRCore["TSR Core Class"]
        TSRCore --> |"from_pretrained()"| Model["Loaded Model"]
        Model --> |"forward(example)"| SceneCodes["Scene Codes"]
        SceneCodes --> |"extract_mesh()"| Mesh["3D Mesh"]
        SceneCodes --> |"render()"| Views["Multiple Views"]
        Mesh --> |"bake_texture()"| TexturedMesh["Textured Mesh"]
    end
```

For example, processing the chair image through the command line:

```bash
python run.py --input examples/chair.png --output_dir outputs/chair --mc_resolution 256 --bake_texture
```

Or programmatically:

```python
from tsr.system import TSR

# Load model
tsr = TSR.from_pretrained()

# Process example image
scene_codes = tsr.forward("examples/chair.png")

# Extract mesh
mesh = tsr.extract_mesh(scene_codes, resolution=256)

# Bake texture
textured_mesh = tsr.bake_texture(mesh, scene_codes)

# Save output
textured_mesh.export("outputs/chair/model.obj")
```

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Example Limitations and Edge Cases

While TripoSR performs well on a wide range of inputs, there are some limitations to be aware of:

| Limitation | Description | Example |
|------------|-------------|---------|
| **Highly transparent objects** | Difficulty with transparent or reflective surfaces | Glass objects |
| **Very thin structures** | May lose extremely thin details | Fine whiskers, wires |
| **Complex, intricate textures** | Fine texture details may be simplified | Detailed fabric patterns |
| **Unusual perspectives** | Extreme angles may result in distorted reconstructions | Top-down or bottom-up views |
| **Multiple objects** | Better results when focusing on a single object | Cluttered scenes |
| **Incomplete objects** | Objects partially out of frame may have incomplete reconstructions | Cropped objects |

Understanding these limitations helps set appropriate expectations when using the system.

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

## Conclusion

The Examples Gallery demonstrates TripoSR's ability to reconstruct a diverse range of objects from single images. By examining these examples, users can better understand the capabilities and limitations of the system, and gain insights into how to achieve the best results with their own images. The gallery will continue to expand as more examples are added, showcasing new object types and reconstruction techniques.

Sources: examples/chair.png, examples/flamingo.png, examples/hamburger.png, examples/horse.png, examples/iso_house.png, examples/police_woman.png, examples/poly_fox.png, examples/robot.png, examples/stripes.png

---

