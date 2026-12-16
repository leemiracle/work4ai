<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glTF · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- specification/2.0/figures/gltfOverview-2.0.0d-small.png
- specification/2.0/figures/gltfOverview-2.0.0d.png
- specification/README.md

</details>



This document introduces the glTF (GL Transmission Format) specification repository and its ecosystem. It provides a high-level understanding of what glTF is as a 3D asset transmission format, the structure of the Khronos glTF Registry repository, and how the specification, extensions, and tooling ecosystem work together.

For detailed information about specific subsystems:
- Getting started with glTF assets and tools: see [Getting Started](#1.1)
- Repository directory organization: see [Repository Structure](#1.3)
- Core glTF data structures: see [Core Specification](#2)
- Extension mechanism: see [Extension System](#3)
- Developer tools and integration: see [Implementation Guide](#4)

## What is glTF?

glTF (GL Transmission Format) is a royalty-free specification for efficient transmission and loading of 3D scenes and models. It is designed to minimize both the size of 3D assets and the runtime processing needed to unpack and use those assets. glTF defines an extensible, common publishing format that streamlines authoring workflows and enables interoperable use of content across the industry.

The format is sometimes described as "the JPEG of 3D" because it provides a standardized, optimized format for delivering 3D content on the web and in applications.

**Key characteristics:**

| Aspect | Description |
|--------|-------------|
| **Format Type** | JSON-based descriptor + binary data (buffers, images) |
| **Primary Use Case** | Runtime delivery and rendering of 3D assets |
| **Core Features** | Scene graph, PBR materials, animations, skinning, morph targets |
| **Extensibility** | Modular extension system with KHR, EXT, and vendor prefixes |
| **Current Version** | glTF 2.0 (glTF 1.0 is legacy) |

Sources: [README.md:1-14]()

## Repository Purpose and Structure

The `KhronosGroup/glTF` repository serves as the official Khronos glTF Registry. It contains the authoritative specification documents, extension definitions, JSON schemas for validation, and related documentation.

```mermaid
graph TB
    subgraph "Repository Root"
        ROOT["KhronosGroup/glTF"]
    end
    
    subgraph "Core Documentation"
        README["README.md<br/>Ecosystem overview<br/>Tools list<br/>Community links"]
        SPEC_DIR["specification/<br/>Base specifications"]
    end
    
    subgraph "Specifications"
        SPEC_10["specification/1.0/<br/>Legacy glTF 1.0"]
        SPEC_20["specification/2.0/<br/>Current glTF 2.0<br/>Specification.adoc"]
        SCHEMAS["specification/2.0/schema/<br/>*.schema.json files"]
    end
    
    subgraph "Extensions"
        EXT_DIR["extensions/<br/>Extension registry"]
        EXT_README["extensions/README.md<br/>Extension list"]
        PREFIXES["extensions/Prefixes.md<br/>Vendor prefix registry"]
        KHR_EXTS["extensions/2.0/Khronos/<br/>KHR_* extensions"]
        VENDOR_EXTS["extensions/2.0/Vendor/<br/>Vendor extensions"]
    end
    
    ROOT --> README
    ROOT --> SPEC_DIR
    ROOT --> EXT_DIR
    
    SPEC_DIR --> SPEC_10
    SPEC_DIR --> SPEC_20
    SPEC_20 --> SCHEMAS
    
    EXT_DIR --> EXT_README
    EXT_DIR --> PREFIXES
    EXT_DIR --> KHR_EXTS
    EXT_DIR --> VENDOR_EXTS
```

**Directory Structure: Specifications vs. Extensions**

The repository maintains a clear separation between base specifications and extensions:

- `specification/` - Contains versioned base specifications (1.0 and 2.0), including the human-readable specification documents and machine-readable JSON schemas
- `extensions/` - Contains all registered extensions, organized by version and vendor prefix
- Root-level documentation provides ecosystem overview, tool listings, and community resources

Sources: [README.md:16-21](), [specification/README.md:6-15]()

## Specification System Architecture

The glTF 2.0 specification is authored using AsciiDoc markup and built into HTML and PDF formats. JSON schemas serve as the single source of truth for the data structure definitions.

```mermaid
graph LR
    subgraph "Source Files"
        ADOC["Specification.adoc<br/>Human-readable spec"]
        SCHEMAS_SRC["schema/*.schema.json<br/>Machine-readable structure"]
    end
    
    subgraph "Build Tools"
        WETZEL["wetzel<br/>Schema documentation generator"]
        ASCIIDOC["asciidoctor<br/>Document compiler"]
    end
    
    subgraph "Generated Content"
        PROPREF["PropertiesReference.adoc<br/>Generated from schemas"]
        JSONREF["JsonSchemaReference.adoc<br/>Embedded schema docs"]
    end
    
    subgraph "Output Formats"
        HTML["Specification.html"]
        PDF["Specification.pdf"]
    end
    
    SCHEMAS_SRC --> WETZEL
    WETZEL --> PROPREF
    WETZEL --> JSONREF
    
    ADOC --> ASCIIDOC
    PROPREF --> ASCIIDOC
    JSONREF --> ASCIIDOC
    
    ASCIIDOC --> HTML
    ASCIIDOC --> PDF
```

**Schema-Driven Documentation**

The specification build process uses a schema-first approach:

1. JSON schemas in `specification/2.0/schema/` define all glTF object structures
2. The `wetzel` tool processes these schemas to generate property reference documentation
3. Hand-written `Specification.adoc` combines narrative explanation with generated references
4. `asciidoctor` compiles everything into final HTML and PDF outputs

This ensures that the machine-readable schemas and human-readable documentation remain synchronized.

Sources: [README.md:18-20](), [specification/README.md:9-12]()

## glTF Asset Structure

A glTF asset consists of a JSON descriptor that references binary data and images. Understanding this high-level structure is essential for working with the specification.

```mermaid
graph TB
    subgraph "glTF Asset"
        JSON["*.gltf<br/>JSON descriptor<br/>{asset, scenes, nodes, meshes,<br/>materials, accessors, buffers...}"]
        BIN["*.bin<br/>Binary geometry data<br/>Animation keyframes"]
        IMAGES["*.png, *.jpg<br/>Texture images"]
    end
    
    subgraph "Alternative: GLB Container"
        GLB["*.glb<br/>Binary container<br/>JSON + BIN chunk + Images"]
    end
    
    subgraph "Core Objects Referenced in JSON"
        SCENE["scene: Integer<br/>Default scene index"]
        SCENES["scenes: Array<br/>Scene definitions"]
        NODES["nodes: Array<br/>Transform hierarchy"]
        MESHES["meshes: Array<br/>Geometry primitives"]
        MATERIALS["materials: Array<br/>PBR material properties"]
        ACCESSORS["accessors: Array<br/>Typed data views"]
        BUFFERS["buffers: Array<br/>Raw binary data URIs"]
    end
    
    JSON --> BIN
    JSON --> IMAGES
    
    JSON -.references.-> SCENE
    JSON -.references.-> SCENES
    JSON -.references.-> NODES
    JSON -.references.-> MESHES
    JSON -.references.-> MATERIALS
    JSON -.references.-> ACCESSORS
    JSON -.references.-> BUFFERS
    
    BUFFERS -.uri points to.-> BIN
```

**Index-Based Reference Pattern**

glTF uses an index-based reference system throughout its JSON structure. Instead of nested objects or string identifiers, objects reference each other by integer indices into top-level arrays. For example:

- A `scene` object contains a `nodes` array of integer indices referencing the `nodes` array
- A `node` can reference a `mesh` by index
- A `mesh.primitive` references `material` and `accessor` indices
- An `accessor` references a `bufferView` index, which references a `buffer` index

Sources: [README.md:29-45]()

## Extension System Overview

glTF's extensibility mechanism allows the format to evolve while maintaining backward compatibility. Extensions add capabilities beyond the core specification without modifying the base format.

```mermaid
graph TB
    subgraph "Extension Integration Points"
        ROOT["glTF Root Object"]
        USED["extensionsUsed: [string]<br/>List of all extensions in asset"]
        REQUIRED["extensionsRequired: [string]<br/>Extensions mandatory for correct rendering"]
        
        ROOT --> USED
        ROOT --> REQUIRED
    end
    
    subgraph "Per-Object Extension Data"
        OBJ["Any glTF Object<br/>(material, node, texture, etc.)"]
        EXT_PROP["extensions: {<br/>  'KHR_materials_transmission': {...},<br/>  'KHR_materials_volume': {...}<br/>}"]
        
        OBJ --> EXT_PROP
    end
    
    subgraph "Extension Prefix Tiers"
        KHR["KHR_*<br/>Khronos ratified<br/>Official standard"]
        EXT["EXT_*<br/>Multi-vendor<br/>Cross-platform"]
        VENDOR["VENDOR_*<br/>Single vendor<br/>Experimental/proprietary"]
    end
    
    subgraph "Extension Categories"
        MAT["Material Extensions<br/>KHR_materials_transmission<br/>KHR_materials_volume<br/>KHR_materials_ior"]
        FEAT["Feature Extensions<br/>KHR_lights_punctual<br/>KHR_draco_mesh_compression<br/>EXT_mesh_gpu_instancing"]
        META["Metadata Extensions<br/>KHR_xmp_json_ld<br/>GRIFFEL_bim_data"]
    end
    
    USED -.declares.-> KHR
    USED -.declares.-> EXT
    USED -.declares.-> VENDOR
    
    REQUIRED -.subset of.-> USED
    
    KHR -.includes.-> MAT
    KHR -.includes.-> FEAT
    VENDOR -.includes.-> META
```

**Extension Discovery and Requirements**

- `extensionsUsed` array at the root level declares all extensions present in the asset
- `extensionsRequired` array (subset of `extensionsUsed`) indicates extensions that MUST be supported for correct rendering
- Each extendable object has an `extensions` property containing a dictionary of extension-specific data
- Extensions are namespaced using registered vendor prefixes (70+ registered vendors)

For detailed extension development process, see [Extension Development](#3.1). For specific extension categories, see [Material Extensions](#3.2), [Texture and Compression Extensions](#3.3), and [Lighting and Rendering Extensions](#3.5).

Sources: [README.md:21](), [specification/README.md:14-15]()

## Tools and Ecosystem

The glTF ecosystem extends far beyond the specification itself, encompassing content creation tools, validators, viewers, and runtime loaders.

```mermaid
graph LR
    subgraph "Content Creation"
        DCC["DCC Tools<br/>Blender glTF-Blender-IO<br/>Maya2glTF<br/>3DS Max exporter"]
    end
    
    subgraph "Validation"
        VALIDATOR["glTF Validator<br/>github.khronos.org/glTF-Validator<br/>Drag-and-drop web tool"]
        GENERATOR["glTF-Asset-Generator<br/>Comprehensive test assets"]
    end
    
    subgraph "Preview"
        SAMPLE_VIEWER["Sample Viewer<br/>github.khronos.org/glTF-Sample-Viewer<br/>WebGL PBR reference"]
        VSCODE["VSCode Extension<br/>cesium.gltf-vscode<br/>Preview + validate"]
    end
    
    subgraph "Runtime Loading"
        WEB["Web Loaders<br/>Three.js GLTFLoader<br/>Babylon.js<br/>model-viewer"]
        GAME["Game Engines<br/>Unity<br/>Unreal Engine<br/>Godot"]
    end
    
    subgraph "Sample Assets"
        SAMPLES["glTF-Sample-Models<br/>Reference implementations<br/>Test cases"]
    end
    
    DCC --> VALIDATOR
    VALIDATOR --> SAMPLE_VIEWER
    VALIDATOR --> VSCODE
    
    SAMPLES --> VALIDATOR
    GENERATOR --> VALIDATOR
    
    VALIDATOR --> WEB
    VALIDATOR --> GAME
```

**Tool Categories**

| Category | Purpose | Examples |
|----------|---------|----------|
| **Exporters** | Create glTF from DCC tools | Blender, Maya, 3DS Max |
| **Validators** | Verify specification compliance | glTF Validator (web tool) |
| **Test Assets** | Provide reference implementations | glTF-Sample-Models, Asset-Generator |
| **Viewers** | Preview and inspect assets | Sample Viewer, Sketchfab, VSCode extension |
| **Loaders** | Runtime integration | Three.js, Babylon.js, Unity, Unreal |

The glTF Project Explorer (github.khronos.org/glTF-Project-Explorer) provides a comprehensive, searchable catalog of tools.

For detailed tool usage and integration patterns, see [Tools Ecosystem](#4.1).

Sources: [README.md:48-71](), [README.md:110-117]()

## Specification Versioning

The repository maintains multiple specification versions, with glTF 2.0 being the current standard and glTF 1.0 maintained for legacy compatibility.

| Version | Status | Key Features | Location |
|---------|--------|--------------|----------|
| **glTF 1.0** | Legacy | Initial specification | `specification/1.0/` |
| **glTF 2.0** | Current | PBR materials, improved extensibility, AsciiDoc format | `specification/2.0/` |

**Major Version Differences:**

- glTF 2.0 introduced physically-based rendering (PBR) materials as the core material model
- glTF 2.0 redesigned the extension mechanism for better forward compatibility
- glTF 2.0 specification source changed from Markdown to AsciiDoc (September 2021)

All new development targets glTF 2.0. Extensions are versioned separately and explicitly specify which specification version they target (typically `specification/2.0/extensions/`).

Sources: [README.md:18](), [specification/README.md:10-12]()

## Community and Support

The glTF project is community-driven with multiple channels for support, discussion, and contribution:

| Channel | Purpose | Link Reference |
|---------|---------|----------------|
| **Discord** | Real-time chat, `#gltf` channel | Referenced in README.md:10 |
| **Forums** | Technical discussions, art workflows | community.khronos.org/c/gltf-general |
| **Slack** | Khronos Group workspace | khr.io/slack |
| **GitHub Issues** | Specification feedback, bug reports | github.com/KhronosGroup/glTF/issues |
| **Stack Overflow** | Q&A, tagged `gltf` | stackoverflow.com/questions/tagged/gltf |

**Contributing**

The specification development follows an open process:
- Specification feedback submitted via GitHub issues
- Extension proposals follow the template in `extensions/Template.md`
- Vendor prefix registration tracked in `extensions/Prefixes.md`
- Community contributions span tools, documentation, and extensions

For community channels and contribution guidelines, see [Community Resources](#1.2).

Sources: [README.md:10-24](), [README.md:265-266]()

## Data Access Pattern

A fundamental concept in glTF is the three-tier data access hierarchy used for geometry, animation, and other binary data.

```mermaid
graph TB
    subgraph "Typed Access Layer"
        ACCESSOR["accessor<br/>{<br/>  bufferView: 0,<br/>  componentType: 5126,<br/>  type: 'VEC3',<br/>  count: 1024<br/>}"]
    end
    
    subgraph "Byte Range Layer"
        BUFFERVIEW["bufferView<br/>{<br/>  buffer: 0,<br/>  byteOffset: 0,<br/>  byteLength: 12288,<br/>  byteStride: 12<br/>}"]
    end
    
    subgraph "Storage Layer"
        BUFFER["buffer<br/>{<br/>  uri: 'data.bin',<br/>  byteLength: 12288<br/>}"]
        BIN_FILE["data.bin<br/>Raw binary bytes"]
    end
    
    ACCESSOR --> BUFFERVIEW
    BUFFERVIEW --> BUFFER
    BUFFER --> BIN_FILE
```

**Hierarchy Explanation:**

1. **Buffer** - References raw binary data via URI (external file, data URI, or GLB chunk)
2. **BufferView** - Defines a byte range within a buffer, with optional stride for interleaved data
3. **Accessor** - Provides typed interpretation: component type (float, unsigned int, etc.), data type (scalar, VEC2, VEC3, MAT4), and element count

This separation enables:
- Data reuse (multiple accessors can reference the same bufferView)
- Interleaved vertex attributes (stride-based access)
- Efficient memory mapping without parsing type information

For detailed coverage of this pattern, see [Binary Data and Accessors](#2.2).

Sources: [README.md:29-45]()

## Next Steps

This overview introduced the glTF format, repository structure, and ecosystem at a high level. For detailed information:

- **New to glTF?** Start with [Getting Started](#1.1) for practical first steps
- **Implementing a loader?** See [Core Specification](#2) for data structure details
- **Creating extensions?** See [Extension System](#3) for the extension mechanism
- **Integrating tools?** See [Implementation Guide](#4) for validation and compatibility

The repository documentation is structured to support both specification authors and implementers, with machine-readable schemas enabling automated validation and tool generation.

Sources: [README.md:1-266](), [specification/README.md:1-24]()

---

