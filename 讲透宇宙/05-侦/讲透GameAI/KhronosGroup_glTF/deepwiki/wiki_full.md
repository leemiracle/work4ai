# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- specification/2.0/figures/gltfOverview-2.0.0d-small.png
- specification/2.0/figures/gltfOverview-2.0.0d.png

</details>



This page provides essential information for beginners working with glTF (GL Transmission Format). Here you'll find guidance on file formats, validation tools, viewers, and resources to help you start using glTF effectively. For comprehensive details about the glTF specification itself, see [Core Specification](#2).

## What is glTF?

glTF (GL Transmission Format) is a royalty-free specification for the efficient transmission and loading of 3D content by applications. It serves as a "JPEG for 3D," providing an interoperable format that minimizes both the size of 3D assets and the runtime processing needed to unpack and use them.

```mermaid
flowchart LR
    subgraph "Key glTF Features"
        Asset["3D Asset"] --> Format["Standardized Format"]
        Format --> Benefits["Benefits"]
        Benefits --> Efficient["Efficient Loading"]
        Benefits --> Minimal["Minimal Size"]
        Benefits --> Runtime["Runtime Ready"]
        Benefits --> PBR["PBR Materials"]
        Benefits --> Cross["Cross-Platform"]
    end
```

Sources: [README.md:14-14]()

## glTF File Formats

glTF content can be delivered in two formats:

```mermaid
flowchart TD
    subgraph "glTF File Formats"
        A["glTF Asset"] --> B["JSON (.gltf)"]
        A --> C["Binary (.glb)"]
        
        B --> D["JSON Document\n(scene description)"]
        B --> E["External Binary Files\n(.bin for geometry)"]
        B --> F["External Image Files\n(textures)"]
        
        C --> G["Single Binary File\ncontaining JSON + data"]
    end
```

| Format | File Extension | Description | Use Case |
|--------|---------------|-------------|----------|
| glTF | `.gltf` + `.bin` + images | Multi-file format with external resources | Flexibility, editing, web environments where separate assets can be cached independently |
| GLB | `.glb` | Single binary file containing JSON, geometry, and textures | Simplified delivery, single-file distribution, embedded applications |

Sources: [README.md:14-14](), [README.md:30-30]()

## Validating glTF Assets

Before using a glTF asset, it's important to verify its correctness:

```mermaid
flowchart LR
    A["glTF Asset"] --> B["Validation"]
    B --> C["glTF Validator"]
    B --> D["VSCode Extension"]
    C --> E["Valid"]
    C --> F["Errors to Fix"]
```

| Validation Tool | Description | Link |
|-----------------|-------------|------|
| Online Validator | Drag-and-drop validator for verifying correctness | [glTF-Validator](http://github.khronos.org/glTF-Validator/) |
| VSCode Extension | Visual Studio Code extension for validation and preview | [glTF VSCode Extension](https://marketplace.visualstudio.com/items?itemName=cesium.gltf-vscode) |

Sources: [README.md:53-53](), [README.md:70-70]()

## Viewing glTF Models

Several tools are available for previewing glTF models:

```mermaid
flowchart TD
    subgraph "Preview Tools"
        A["glTF Asset"] --> B["Online Viewers"]
        A --> C["Desktop Tools"]
        
        B --> D["Khronos glTF Sample Viewer"]
        B --> E["Sketchfab"]
        B --> F["PlayCanvas Viewer"]
        B --> G["BabylonJS Sandbox"]
        B --> H["Drag-and-drop viewer"]
        
        C --> I["VSCode Extension"]
    end
```

| Viewer | Type | Features |
|--------|------|----------|
| [Khronos glTF Sample Viewer](http://github.khronos.org/glTF-Sample-Viewer/) | Online | WebGL PBR shaders, material showcase |
| [Sketchfab](https://sketchfab.com/) | Online | Model hosting, viewing, annotation |
| [PlayCanvas Viewer](https://playcanvas.com/viewer) | Online | Game engine preview |
| [BabylonJS Sandbox](https://www.babylonjs.com/sandbox/) | Online | Babylon.js engine preview |
| [Drag-and-drop viewer](https://gltf-viewer.donmccurdy.com/) | Online | Simple viewing |
| [VSCode Extension](https://marketplace.visualstudio.com/items?itemName=cesium.gltf-vscode) | Desktop | Preview in editor, validation, GLB conversion |

Sources: [README.md:55-55](), [README.md:66-70]()

## Creating glTF Content

glTF assets can be created using various digital content creation tools:

```mermaid
flowchart TD
    subgraph "Content Creation"
        A["Creation Methods"] --> B["Direct Creation"]
        A --> C["Export from DCC Tools"]
        A --> D["Conversion from Other Formats"]
        
        B --> E["Blender\n(Native Support)"]
        
        C --> F["3DS Max"]
        C --> G["Maya"]
        C --> H["Other DCC Tools"]
        
        D --> I["FBX → glTF"]
        D --> J["OBJ → glTF"]
    end
```

| Tool | Type | Notes |
|------|------|-------|
| Blender | 3D Modeling | Native glTF 2.0 importer/exporter |
| 3DS Max | 3D Modeling | Export via dedicated plugin |
| Maya | 3D Modeling | Export via Maya2glTF |
| Other Formats | Conversion | Various converters available |

For a complete list of tools, see the [Community Resources](#1.2) page.

Sources: [README.md:59-62](), [README.md:112-112]()

## Sample Models

To explore glTF capabilities, use sample models:

```mermaid
flowchart LR
    subgraph "Sample Models"
        A["Sample Resources"] --> B["Khronos Sample Models"]
        A --> C["glTF-Asset-Generator"]
        A --> D["Sketchfab Models"]
        
        B --> E["Simple Examples"]
        B --> F["Feature Showcase"]
        
        C --> G["Validation Testing"]
        
        D --> H["Creative Commons Models"]
    end
```

| Resource | Description | 
|----------|-------------|
| [Sample models](https://github.com/KhronosGroup/glTF-Sample-Models) | Official test models for engines and tools |
| [glTF-Asset-Generator](https://github.com/bghgary/glTF-Asset-Generator) | Generated assets for importer validation |
| [Sketchfab models](https://sketchfab.com/models?features=downloadable) | 100,000+ Creative Commons licensed models |

Sources: [README.md:50-52]()

## File Structure Overview

Understanding the glTF file structure is essential for working with the format:

```mermaid
graph TD
    subgraph "glTF Structure"
        JSON["JSON Document"] --> Scenes["scenes"]
        JSON --> Nodes["nodes"]
        JSON --> Meshes["meshes"]
        JSON --> Materials["materials"]
        JSON --> Textures["textures"]
        JSON --> Images["images"]
        JSON --> Accessors["accessors"]
        JSON --> BufferViews["bufferViews"]
        JSON --> Buffers["buffers"]
        JSON --> Extensions["extensions"]
        
        Nodes -->|"hierarchy"| Nodes
        Scenes -->|"references"| Nodes
        Nodes -->|"references"| Meshes
        Materials -->|"reference"| Textures
        Textures -->|"reference"| Images
        Meshes -->|"reference"| Accessors
        Accessors -->|"reference"| BufferViews
        BufferViews -->|"reference"| Buffers
    end
```

For more detailed information on the JSON structure, see [JSON Structure](#2.1).

Sources: [README.md:30-31]()

## Using glTF in Applications

The workflow for integrating glTF assets in applications:

```mermaid
flowchart LR
    subgraph "Application Integration"
        A["glTF Asset"] --> B["Loading"]
        B --> C["Rendering"]
        
        B --> D["JavaScript/Web"]
        B --> E["C++/Native"]
        B --> F["Game Engines"]
        B --> G["Other Languages"]
        
        D --> H["three.js"]
        D --> I["Babylon.js"]
        
        F --> J["Unity"]
        F --> K["Unreal"]
        
        E --> L["Native Engines"]
    end
```

| Platform | Popular Libraries |
|----------|-------------------|
| Web | three.js, Babylon.js, PlayCanvas |
| Native | C++, C#, Rust libraries |
| Game Engines | Unity, Unreal, Godot |

For a comprehensive list of libraries and engines supporting glTF, see the [Implementation Guide](#4).

Sources: [README.md:112-112]()

## Learning Resources

Additional resources to help you learn glTF:

| Resource | Description |
|----------|-------------|
| [glTF Tutorial Series](https://github.com/KhronosGroup/glTF-Tutorials/blob/master/gltfTutorial/README.md) | Step-by-step tutorials |
| [Physically-Based Rendering: From Theory to glTF](https://github.com/moneimne/glTF-Tutorials/tree/master/PBR) | PBR tutorial |
| [glTF Project Explorer](http://github.khronos.org/glTF-Project-Explorer/) | Directory of tools and libraries |
| [glTF Discord](https://khr.io/khrdiscord) | Community chat |
| [glTF Forum](https://community.khronos.org/c/gltf-general) | Discussion forum |

Sources: [README.md:10-12](), [README.md:54-54](), [README.md:112-112](), [README.md:138-138]()

## Next Steps

After getting familiar with the basics, explore:

1. [Core Specification](#2) - Detailed information about glTF structure and features
2. [Extension System](#3) - How to use and develop extensions to glTF
3. [Implementation Guide](#4) - Guidance for developers implementing glTF loaders and viewers

Sources: [README.md:14-14](), [README.md:20-22]()

---

# Page: Community Resources

# Community Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- specification/2.0/figures/gltfOverview-2.0.0d-small.png
- specification/2.0/figures/gltfOverview-2.0.0d.png

</details>



This document catalogs the communication channels, support forums, and community platforms available for glTF users and developers. It covers where to ask questions, report issues, discover tools, and engage with the glTF ecosystem.

For information about getting started with glTF tools and sample models, see [Getting Started](#1.1). For repository organization and contribution guidelines, see [Repository Structure](#1.3).

---

## Overview

The glTF community provides multiple channels for different types of engagement. Real-time discussion happens on Discord and Slack, while asynchronous technical questions are best suited for forums and Stack Overflow. Bug reports and specification feedback use GitHub Issues, and tool discovery is centralized through the glTF Project Explorer.

**Sources:** [README.md:10-23]()

---

## Primary Communication Channels

### Discord Server

The official glTF Discord server provides real-time community discussion and quick questions. Access via the badge link at the top of the repository.

**Badge URL:** `https://img.shields.io/badge/discuss-on%20discord-blue.svg`  
**Invite Link:** `https://khr.io/khrdiscord`

The Discord server uses a `#gltf` channel for focused technical discussions.

### Khronos Forums

The Khronos Community Forums host structured discussions for technical questions, artwork showcase, and workflow guidance. This is the recommended platform for questions requiring detailed responses or reference for future users.

**Forum URL:** `https://community.khronos.org/c/gltf-general`  
**Badge URL:** `https://img.shields.io/badge/discuss-in%20forums-blue.svg`

Usage guidance from the repository: "For technical or art workflow questions, or to showcase your work, join the glTF forum."

### Khronos Slack

The Khronos Group Slack workspace provides another real-time communication option with a dedicated `#gltf` channel for quick questions.

**Slack Signup:** `https://www.khr.io/slack`  
**Badge URL:** `https://img.shields.io/badge/chat-on%20slack-blue.svg`

**Sources:** [README.md:10-12](), [README.md:23]()

---

## Communication Channel Decision Matrix

```mermaid
graph TD
    QUESTION["User has a question<br/>or needs support"]
    
    QUESTION --> TYPE{Question Type}
    
    TYPE -->|"Quick clarification<br/>Real-time needed"| REALTIME["Real-time Channels"]
    TYPE -->|"Technical problem<br/>Needs documentation"| ASYNC["Asynchronous Channels"]
    TYPE -->|"Bug report<br/>Spec feedback"| GITHUB["GitHub Issues"]
    TYPE -->|"Find tools<br/>Discover resources"| EXPLORER["Project Explorer"]
    
    REALTIME --> DISCORD["Discord: khr.io/khrdiscord<br/>Channel: #gltf"]
    REALTIME --> SLACK["Slack: khr.io/slack<br/>Channel: #gltf"]
    
    ASYNC --> FORUMS["Khronos Forums<br/>community.khronos.org/c/gltf-general<br/>Use for: technical questions,<br/>art workflows, showcase work"]
    ASYNC --> SO["Stack Overflow<br/>stackoverflow.com/questions/tagged/gltf<br/>Use for: programming questions"]
    
    GITHUB --> ISSUES["github.com/KhronosGroup/glTF/issues<br/>Spec feedback, bug reports"]
    
    EXPLORER --> PROJECT_EXPLORER["github.khronos.org/glTF-Project-Explorer<br/>Discover tools and libraries"]
```

**Sources:** [README.md:10-12](), [README.md:23](), [README.md:112](), [README.md:125]()

---

## GitHub Issues for Specification Feedback

The primary repository uses GitHub Issues for specification feedback, bug reports, and feature requests. This is the official channel for substantive technical discussions about the glTF specification itself.

**Issue Tracker:** `https://github.com/KhronosGroup/glTF/issues`

As stated in the repository: "Please provide spec feedback by submitting issues."

### Issue Guidelines

Issues are appropriate for:
- Specification clarifications or ambiguities
- Schema validation problems
- Extension proposals (see [Extension Development](#3.1))
- Bug reports in specification documents
- Feature requests for future versions

Issues are **not** appropriate for:
- General usage questions (use Forums or Stack Overflow)
- Tool-specific problems (report to respective tool repositories)
- Quick clarifications (use Discord or Slack)

**Sources:** [README.md:23]()

---

## Stack Overflow

Stack Overflow hosts a growing collection of glTF-related programming questions tagged with `gltf`. This platform is ideal for implementation-specific questions with code samples.

**Tag URL:** `http://stackoverflow.com/questions/tagged/gltf`

Stack Overflow questions typically cover:
- Loader implementation issues
- Runtime parsing and validation
- Integration with rendering engines
- Format conversion problems
- Performance optimization

**Sources:** [README.md:123-125]()

---

## Resource Discovery

### glTF Project Explorer

The glTF Project Explorer provides a centralized, searchable catalog of tools, applications, and libraries for working with glTF.

**Explorer URL:** `http://github.khronos.org/glTF-Project-Explorer/`

The Project Explorer categorizes resources into:
- **Converters, Importers, and Exporters** - Tools for creating glTF from other formats
- **Optimizers** - Tools for reducing file size and improving performance
- **Validators** - Specification compliance checkers
- **Viewers and Debugging** - Preview and inspection tools
- **Loaders and Engines** - Runtime integration libraries
- **Applications** - End-user software supporting glTF

The repository README provides anchor links to each category for backward compatibility with older documentation.

### glTF Generator Registry

The glTF Generator Registry maintains structured metadata about tools that create glTF assets.

**Registry Repository:** `https://github.com/KhronosGroup/glTF-Generator-Registry/`

The registry includes:
- Documentation links
- Bug tracker URLs
- Supported extensions
- Platform compatibility
- Maintenance status

**Sources:** [README.md:110-117](), [README.md:84-109]()

---

## Community Resource Ecosystem

```mermaid
graph TB
    subgraph "Discovery"
        PROJECT_EXPLORER["glTF Project Explorer<br/>github.khronos.org/glTF-Project-Explorer"]
        GEN_REGISTRY["glTF Generator Registry<br/>github.com/KhronosGroup/glTF-Generator-Registry"]
    end
    
    subgraph "Real-time Support"
        DISCORD_CH["Discord #gltf channel<br/>khr.io/khrdiscord"]
        SLACK_CH["Slack #gltf channel<br/>khr.io/slack"]
    end
    
    subgraph "Asynchronous Support"
        FORUMS_GLTF["Khronos Forums gltf-general<br/>community.khronos.org/c/gltf-general"]
        SO_TAG["Stack Overflow gltf tag<br/>stackoverflow.com/questions/tagged/gltf"]
    end
    
    subgraph "Official Feedback"
        GH_ISSUES["GitHub Issues<br/>github.com/KhronosGroup/glTF/issues"]
    end
    
    subgraph "Badge System (README.md)"
        DISCORD_BADGE["Discord badge<br/>img.shields.io badge"]
        FORUM_BADGE["Forum badge<br/>img.shields.io badge"]
        SLACK_BADGE["Slack badge<br/>img.shields.io badge"]
    end
    
    USER["User / Developer"]
    
    USER -->|"Find tools"| PROJECT_EXPLORER
    USER -->|"Find exporters"| GEN_REGISTRY
    
    USER -->|"Quick question"| DISCORD_CH
    USER -->|"Quick question"| SLACK_CH
    
    USER -->|"Technical question"| FORUMS_GLTF
    USER -->|"Code question"| SO_TAG
    
    USER -->|"Spec feedback"| GH_ISSUES
    USER -->|"Bug report"| GH_ISSUES
    
    DISCORD_BADGE -.links to.-> DISCORD_CH
    FORUM_BADGE -.links to.-> FORUMS_GLTF
    SLACK_BADGE -.links to.-> SLACK_CH
```

**Sources:** [README.md:10-12](), [README.md:23](), [README.md:110-125]()

---

## Educational Resources and Presentations

The community maintains extensive educational content accessible through the main README. This includes tutorials, presentations from industry conferences, and blog posts from implementers.

### Tutorial Resources

- **glTF Tutorials**: Comprehensive tutorial series located at `https://github.com/KhronosGroup/glTF-Tutorials/blob/master/gltfTutorial/README.md`
- **PBR Theory Tutorial**: Physical rendering fundamentals at `https://github.com/moneimne/glTF-Tutorials/tree/master/PBR`
- **Video Series**: "The glTF Model Authoring Pipeline" on YouTube covering Blender workflows

### Conference Presentations

The repository maintains an extensive archive of presentations organized by conference and year:
- SIGGRAPH presentations (2015-2019)
- GDC (Game Developers Conference) sessions
- Web3D conference talks
- Industry-specific workshops

Access via the "Presentations and Articles" section which includes both introductory materials and deep technical dives.

**Sources:** [README.md:127-261]()

---

## Community Contribution

The repository emphasizes community contribution to the glTF ecosystem. As stated in the closing remarks:

> "We believe the true usefulness of glTF goes beyond the spec itself; it is an ecosystem of tools, documentation, and extensions contributed by the community. You are encouraged to get involved!"

Ways to contribute:
1. **Extension Development** - Propose new extensions via GitHub Issues (see [Extension Development](#3.1))
2. **Tool Development** - Create exporters, validators, or loaders and register them in the Project Explorer
3. **Documentation** - Contribute tutorials, articles, or improvements to specification documents
4. **Community Support** - Help answer questions on Forums, Stack Overflow, and Discord
5. **Feedback** - Report bugs, suggest improvements, and participate in specification discussions

The repository links to a meta-issue for community involvement: `https://github.com/KhronosGroup/glTF/issues/456`

**Sources:** [README.md:263-266]()

---

## Badge Integration in README

The repository README uses three Shields.io badges at the top of the document to prominently display community channels:

| Badge | URL Template | Target |
|-------|--------------|--------|
| Discord | `https://img.shields.io/badge/discuss-on%20discord-blue.svg` | `https://khr.io/khrdiscord` |
| Forums | `https://img.shields.io/badge/discuss-in%20forums-blue.svg` | `https://community.khronos.org/c/gltf-general` |
| Slack | `https://img.shields.io/badge/chat-on%20slack-blue.svg` | `https://www.khr.io/slack` |

These badges are implemented as Markdown image links that redirect to the respective platforms.

**Sources:** [README.md:10-12]()

---

## Related Formats and Communities

The glTF community intersects with other 3D format communities that build on or integrate with glTF:

### 3D Tiles
An open standard for streaming massive 3D content, built on glTF.
- **Repository:** `https://github.com/CesiumGS/3d-tiles`
- Uses glTF as the payload format for individual tiles

### VRM
A 3D avatar format for VR applications, based on glTF with additional constraints and extensions.
- **Website:** `https://vrm.dev/`
- Extends glTF specifically for humanoid avatars

These communities maintain their own discussion channels but frequently collaborate with the core glTF community.

**Sources:** [README.md:118-121]()

---

## Summary Table: Channel Selection Guide

| Need | Recommended Channel | URL | Response Time |
|------|-------------------|-----|---------------|
| Quick clarification | Discord `#gltf` | khr.io/khrdiscord | Minutes to hours |
| Quick clarification | Slack `#gltf` | khr.io/slack | Minutes to hours |
| Technical workflow question | Khronos Forums | community.khronos.org/c/gltf-general | Hours to days |
| Showcase work | Khronos Forums | community.khronos.org/c/gltf-general | N/A |
| Programming question | Stack Overflow | stackoverflow.com/questions/tagged/gltf | Hours to days |
| Specification feedback | GitHub Issues | github.com/KhronosGroup/glTF/issues | Days to weeks |
| Bug report | GitHub Issues | github.com/KhronosGroup/glTF/issues | Days to weeks |
| Find tools | Project Explorer | github.khronos.org/glTF-Project-Explorer | Immediate |
| Find exporters | Generator Registry | github.com/KhronosGroup/glTF-Generator-Registry | Immediate |

**Sources:** [README.md:10-12](), [README.md:23](), [README.md:110-125]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/README.md

</details>



## Purpose and Scope

This document describes the organization of the Khronos glTF Registry repository, including the directory layout, versioning approach, specification build process, and schema system. For information about the actual glTF format specification content, see [Core Specification](#2). For extension development and integration, see [Extension System](#3).

---

## Repository Organization

The repository follows a clear separation between core specifications and extensions, with distinct directories for versioned specifications and a centralized extension registry.

### Top-Level Directory Structure

```mermaid
graph TD
    Root["Repository Root"]
    Root --> Spec["specification/"]
    Root --> Ext["extensions/"]
    
    Spec --> V1["1.0/"]
    Spec --> V2["2.0/"]
    Spec --> ReadmeSp["README.md"]
    
    V1 --> V1Spec["Specification.adoc"]
    V1 --> V1Schema["schema/*.json"]
    
    V2 --> V2Spec["Specification.adoc"]
    V2 --> V2Schema["schema/*.json"]
    V2 --> V2Make["Makefile"]
    V2 --> V2Fig["figures/"]
    
    Ext --> KHR["KHR_*/"]
    Ext --> EXT["EXT_*/"]
    Ext --> Vendor["vendor_*/"]
    Ext --> ReadmeExt["README.md"]
```

**Sources:** [specification/README.md:1-24]()

### Specification Directory

The `specification/` directory contains versioned subdirectories for each major glTF version:

| Directory | Description | Status |
|-----------|-------------|--------|
| `1.0/` | glTF 1.0 specification files | Legacy |
| `2.0/` | glTF 2.0 specification files | Current |
| `README.md` | Registry overview and navigation | Active |

**Sources:** [specification/README.md:9-15]()

### Extension Directory

The `extensions/` directory contains subdirectories for each extension, organized by prefix:

- **KHR_*** - Khronos ratified extensions (official standards)
- **EXT_*** - Multi-vendor extensions (cross-platform)
- **vendor_*** - Vendor-specific extensions (70+ registered vendors)

Each extension directory contains its own specification document, JSON schema, and example files.

**Sources:** [specification/README.md:14-15]()

---

## Specification Build Process

The glTF 2.0 specification uses a sophisticated build pipeline that generates documentation from AsciiDoc source and JSON schemas.

### Build Pipeline Architecture

```mermaid
graph LR
    subgraph "Source Files"
        ADOC["Specification.adoc<br/>Main AsciiDoc source"]
        SCHEMA["schema/*.json<br/>JSON Schema files"]
    end
    
    subgraph "Build Tools"
        WETZEL["wetzel<br/>Schema processor<br/>npx wetzel@0.2.2"]
        ASCIIDOC["asciidoctor<br/>Document generator"]
    end
    
    subgraph "Generated Files"
        PROPREF["PropertiesReference.adoc<br/>Schema documentation"]
        EMBEDSCH["JsonSchemaReference.adoc<br/>Embedded schemas"]
    end
    
    subgraph "Output"
        HTML["Specification.html"]
        PDF["Specification.pdf"]
    end
    
    SCHEMA --> WETZEL
    WETZEL --> PROPREF
    WETZEL --> EMBEDSCH
    
    ADOC --> ASCIIDOC
    PROPREF --> ASCIIDOC
    EMBEDSCH --> ASCIIDOC
    
    ASCIIDOC --> HTML
    ASCIIDOC --> PDF
```

**Sources:** [specification/2.0/Makefile:1-79]()

### Makefile Targets

The build process is controlled by `specification/2.0/Makefile`:

| Target | Description | Dependencies |
|--------|-------------|--------------|
| `all` | Build both HTML and PDF outputs | `Specification.html`, `Specification.pdf` |
| `$(PROPREF)` | Generate properties reference from schemas | `schema/*.json` via wetzel |
| `$(SPEC).html` | Generate HTML specification | `.adoc` files + generated references |
| `$(SPEC).pdf` | Generate PDF specification | `.adoc` files + generated references |
| `clean` | Remove generated files | - |

**Sources:** [specification/2.0/Makefile:5-78]()

### Wetzel Schema Processing

The `wetzel` tool processes JSON schemas to generate AsciiDoc documentation:

```bash
npx wetzel@0.2.2 \
    -n \                          # Number sections
    -a=cqo \                      # Alphabetize properties
    -m=a \                        # Metadata mode
    -p "schema" \                 # Schema path for links
    -e "JsonSchemaReference.adoc" # Embedded schema output
    -i '["gltfchildofrootproperty.schema.json", 
         "gltfid.schema.json", 
         "gltfproperty.schema.json"]' \  # Ignore base schemas
    -c "icon:check[]" \           # Check icon for required
    -k "**MUST**" \               # Keyword highlighting
    schema/glTF.schema.json > PropertiesReference.adoc
```

**Sources:** [specification/2.0/Makefile:18-31]()

### Version Information

Build metadata is injected during document generation:

```makefile
PATCHVERSION = 1
SPECREVISION = 2.0.$(PATCHVERSION)
SPECDATE = $(shell echo `date -u "+%Y-%m-%d %TZ"`)
SPECREMARK = from git branch: $(shell echo `git symbolic-ref --short HEAD`) \
             commit: $(shell echo `git log -1 --format="%H"`)
```

**Sources:** [specification/2.0/Makefile:43-61]()

---

## Specification Source Structure

### Main Specification Document

The `Specification.adoc` file is the root AsciiDoc document that defines the glTF format:

```mermaid
graph TD
    Main["Specification.adoc<br/>Root document"]
    
    Main --> Meta["Metadata<br/>Title, version, authors"]
    Main --> Foreword["Foreword<br/>Copyright, legal notices"]
    Main --> Intro["Introduction<br/>Conventions, terminology"]
    Main --> Concepts["Concepts<br/>Core format concepts"]
    Main --> Props["PropertiesReference.adoc<br/>Generated from schemas"]
    Main --> JsonRef["JsonSchemaReference.adoc<br/>Embedded schema docs"]
    
    Props -.->|"Generated by wetzel"| Schema["schema/*.json"]
    JsonRef -.->|"Generated by wetzel"| Schema
```

**Sources:** [specification/2.0/Specification.adoc:1-97]()

### Document Structure Components

| Section | Content | Lines |
|---------|---------|-------|
| Header | AsciiDoc attributes, metadata | 1-43 |
| Foreword | Copyright, licensing, trademarks | 47-97 |
| Introduction | Document conventions, terminology | 99-233 |
| Normative References | External specifications cited | 235-383 |
| Motivation | Design goals (informative) | 384-412 |
| glTF Basics | Format overview, versioning | 414-586 |
| Concepts | Core specification content | 588+ |

**Sources:** [specification/2.0/Specification.adoc:1-850]()

---

## Schema System Organization

The JSON schemas define the formal structure of glTF files and provide machine-readable validation rules.

### Schema Hierarchy

```mermaid
graph TD
    Root["glTF.schema.json<br/>Root schema<br/>Entry point"]
    
    Root --> Asset["asset.schema.json<br/>Version metadata"]
    Root --> Scene["scene.schema.json<br/>Scene definitions"]
    Root --> Node["node.schema.json<br/>Transform hierarchy"]
    Root --> Mesh["mesh.schema.json<br/>Geometry data"]
    Root --> Material["material.schema.json<br/>PBR materials"]
    Root --> Buffer["buffer.schema.json<br/>Binary data"]
    Root --> BufferView["bufferView.schema.json<br/>Buffer ranges"]
    Root --> Accessor["accessor.schema.json<br/>Typed data views"]
    Root --> Texture["texture.schema.json<br/>Texture references"]
    Root --> Image["image.schema.json<br/>Image resources"]
    Root --> Sampler["sampler.schema.json<br/>Sampling parameters"]
    Root --> Animation["animation.schema.json<br/>Animation data"]
    Root --> Skin["skin.schema.json<br/>Skeletal deformation"]
    Root --> Camera["camera.schema.json<br/>Camera projection"]
    
    subgraph "Base Schemas"
        Base1["glTFProperty.schema.json<br/>Common properties:<br/>extensions, extras"]
        Base2["glTFChildOfRootProperty.schema.json<br/>Inherits glTFProperty<br/>Adds: name"]
        Base3["glTFid.schema.json<br/>Integer identifier type"]
    end
    
    Node -.->|"inherits"| Base2
    Mesh -.->|"inherits"| Base2
    Material -.->|"inherits"| Base2
    Buffer -.->|"inherits"| Base2
```

**Sources:** [specification/2.0/Makefile:27]()

### Base Schema Properties

The schema system uses inheritance to provide common properties:

| Schema | Purpose | Key Properties |
|--------|---------|----------------|
| `glTFProperty.schema.json` | Base for all objects | `extensions`, `extras` |
| `glTFChildOfRootProperty.schema.json` | Base for top-level arrays | Inherits `glTFProperty`, adds `name` |
| `glTFid.schema.json` | Type for array indices | Non-negative integer |

These base schemas are excluded from the generated properties reference (they are too generic), as specified in the Makefile ignore list.

**Sources:** [specification/2.0/Makefile:27]()

---

## File Organization by Type

### AsciiDoc Source Files

| File | Purpose |
|------|---------|
| `Specification.adoc` | Main specification document |
| `PropertiesReference.adoc` | Generated properties documentation (from schemas) |
| `JsonSchemaReference.adoc` | Generated embedded schema documentation |

**Sources:** [specification/2.0/Makefile:20-25]()

### JSON Schema Files

All schema files are located in `specification/2.0/schema/`:

- Root schema: `glTF.schema.json`
- Object schemas: `node.schema.json`, `mesh.schema.json`, `material.schema.json`, etc.
- Base schemas: `glTFProperty.schema.json`, `glTFChildOfRootProperty.schema.json`, `glTFid.schema.json`

### Assets and Resources

| Directory/File | Purpose |
|----------------|---------|
| `figures/` | Diagrams and illustrations (PNG, SVG) |
| `khronos.css` | Stylesheet for HTML output |
| `docinfo.html` | Additional HTML head content |

**Sources:** [specification/2.0/docinfo.html:1-132](), [specification/2.0/khronos.css:1-50]()

---

## Build Dependencies

### Required Tools

The specification build process requires:

1. **Node.js and npx** - For running wetzel
   - `wetzel@0.2.2` - Locked version for consistent output
   
2. **Asciidoctor toolchain**
   - `asciidoctor` - Core AsciiDoc processor
   - `asciidoctor-pdf` - PDF generation
   - `asciidoctor-mathematical` - Mathematical notation rendering

3. **Git** - For version metadata injection

**Sources:** [specification/2.0/Makefile:10-38]()

### Docker Build Environment

The recommended build environment is the official Khronos Docker image:

```bash
docker pull khronosgroup/docker-images:asciidoctor-spec
```

This image contains all required dependencies pre-configured for consistent specification builds.

**Sources:** [specification/2.0/Makefile:37]()

---

## Specification Versioning

### Version Format

The specification uses semantic versioning with three components:

- **Major version** (2) - Defined in source
- **Minor version** (0) - Defined in source  
- **Patch version** (1) - Defined in Makefile

Example: `2.0.1`

**Sources:** [specification/2.0/Makefile:43-44]()

### Version Metadata

Version information is embedded in the specification through AsciiDoc attributes:

```asciidoc
:revnumber: 2.0.1
:revdate: 2023-10-15 14:23:45Z
:revremark: from git branch: main commit: abc123...
```

This metadata appears in the document header and is extracted from:
- `PATCHVERSION` variable
- Current date/time (ISO 8601 format)
- Git branch and commit information

**Sources:** [specification/2.0/Makefile:47-61]()

---

## Extension Integration

While extensions have their own directory structure, they integrate with the specification through:

1. **Schema extension points** - All schemas inherit from `glTFProperty.schema.json`, which defines the `extensions` property
2. **Documentation references** - Extensions are linked from the main specification
3. **Registry organization** - Central `extensions/` directory parallel to `specification/`

For detailed information about extension development and structure, see [Extension System](#3) and [Extension Development](#3.1).

**Sources:** [specification/README.md:14-15]()

---

# Page: Core Specification

# Core Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/README.md
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json

</details>



The glTF Core Specification defines the fundamental structure, data format, and semantics of glTF 2.0 assets. This page provides a technical overview of the core components and their relationships without covering extensions (for extension information, see [Extension System](#3)).

## Overview of the glTF Format

glTF (GL Transmission Format) is an API-neutral runtime asset delivery format designed for efficient transmission and loading of 3D content. The format consists of a JSON document describing the asset structure and references to binary data and image resources.

### Format Structure

A glTF asset consists of:

1. A JSON document (`.gltf`) containing the scene graph, materials, animations, and metadata
2. Binary files (`.bin`) containing geometry, animation keyframes, and other buffer-based data
3. Image files (`.png`, `.jpg`) for textures

Binary and image resources may be stored as separate files, embedded in the JSON using Data URIs, or packaged in a GLB container.

**glTF Asset Components**
```mermaid
graph TB
    subgraph "Separate Files"
        JSON[".gltf JSON file"]
        BIN[".bin binary files"]
        IMG["image files (.png/.jpg)"]
    end
    
    subgraph "GLB Container"
        GLB_JSON["JSON chunk"]
        GLB_BIN["BIN chunk"]
    end
    
    JSON -.references.-> BIN
    JSON -.references.-> IMG
    GLB_JSON -.embedded with.-> GLB_BIN
```

Sources: [specification/2.0/Specification.adoc:415-423](), [specification/2.0/README.md:10-15]()

### Coordinate System and Units

glTF uses a right-handed coordinate system where +Y is up, +Z is forward, and -X is right. All linear distances are in meters and angles are in radians. Positive rotation is counterclockwise.

| Axis | Direction |
|------|-----------|
| +X   | Left      |
| +Y   | Up        |
| +Z   | Forward   |

RGB color primaries use ITU-R BT.709 chromaticity coordinates.

Sources: [specification/2.0/Specification.adoc:657-677]()

### JSON Structure and References

The glTF JSON document is structured as a set of top-level arrays containing objects. Objects reference each other by indices into these arrays rather than by pointers or names.

**Index-Based Reference Pattern**
```mermaid
graph LR
    subgraph "glTF Root"
        buffers["buffers[]"]
        bufferViews["bufferViews[]"]
    end
    
    buffers -->|index 0| buffer0["buffer 0"]
    bufferViews -->|index 0| bufferView0["bufferView 0"]
    
    bufferView0 -->|"buffer: 0"| buffer0
```

For example, a `bufferView` references a `buffer` using the buffer's index: `"buffer": 0`.

Sources: [specification/2.0/Specification.adoc:624-654]()

## Data Model Architecture

The glTF format organizes data in a hierarchical, reference-based system. The root glTF object contains arrays of components, and these components reference each other by array indices.

**glTF Root Object Structure**
```mermaid
graph TB
    subgraph "glTF Root Object"
        asset["asset (required)"]
        scene["scene"]
        scenes["scenes[]"]
        nodes["nodes[]"]
        meshes["meshes[]"]
        materials["materials[]"]
        textures["textures[]"]
        images["images[]"]
        samplers["samplers[]"]
        accessors["accessors[]"]
        bufferViews["bufferViews[]"]
        buffers["buffers[]"]
        animations["animations[]"]
        skins["skins[]"]
        cameras["cameras[]"]
        extensionsUsed["extensionsUsed[]"]
        extensionsRequired["extensionsRequired[]"]
    end
```

Sources: [specification/2.0/schema/glTF.schema.json:1-156]()

**Component Reference Hierarchy**
```mermaid
graph TD
    scenes["scenes[]"] -->|nodes| nodes["nodes[]"]
    nodes -->|children| nodes
    nodes -->|mesh| meshes["meshes[]"]
    nodes -->|camera| cameras["cameras[]"]
    nodes -->|skin| skins["skins[]"]
    
    meshes -->|primitives| primitives["primitive objects"]
    primitives -->|attributes| accessors["accessors[]"]
    primitives -->|indices| accessors
    primitives -->|material| materials["materials[]"]
    
    materials -->|pbrMetallicRoughness| pbr["PBR properties"]
    materials -->|normalTexture| textures["textures[]"]
    materials -->|occlusionTexture| textures
    materials -->|emissiveTexture| textures
    
    textures -->|source| images["images[]"]
    textures -->|sampler| samplers["samplers[]"]
    
    animations["animations[]"] -->|channels| channels["channel objects"]
    channels -->|target.node| nodes
    animations -->|samplers| animSamplers["animation sampler objects"]
    animSamplers -->|input/output| accessors
    
    skins -->|joints| nodes
    skins -->|inverseBindMatrices| accessors
    
    accessors -->|bufferView| bufferViews["bufferViews[]"]
    bufferViews -->|buffer| buffers["buffers[]"]
```

Sources: [specification/2.0/Specification.adoc:591-597](), [specification/2.0/schema/glTF.schema.json:1-156]()

### Asset Metadata

Every glTF asset **MUST** include an `asset` object. The `asset` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `version` | string | Yes | glTF version ("2.0") |
| `minVersion` | string | No | Minimum glTF version required |
| `generator` | string | No | Tool that generated the file |
| `copyright` | string | No | Copyright information |

Example:
```json
{
    "asset": {
        "version": "2.0",
        "generator": "collada2gltf",
        "copyright": "2021 Khronos Group"
    }
}
```

Clients **MUST** check the `version` property. If `minVersion` is specified, clients **MUST** ensure they support that version or higher.

Sources: [specification/2.0/Specification.adoc:600-620]()

## Scene Graph Hierarchy

### Scenes

A glTF asset **MAY** contain zero or more `scene` objects in the `scenes` array. The optional root-level `scene` property specifies the default scene to display at load time.

Each `scene` object contains:
- `nodes`: Array of indices to root nodes
- `name`: Optional display name

All nodes listed in `scene.nodes` **MUST** be root nodes (not listed in any `node.children` array).

Sources: [specification/2.0/Specification.adoc:680-713](), [specification/2.0/schema/scene.schema.json:1-22]()

### Node Hierarchy

Nodes form the scene graph. The node hierarchy **MUST** be a set of disjoint strict trees (no cycles, each node has zero or one parent).

**Node Hierarchy Structure**
```mermaid
graph TB
    scene["scene"]
    scene -->|"nodes: [0, 3]"| node0["node 0 (root)"]
    scene -->|"nodes: [0, 3]"| node3["node 3 (root)"]
    
    node0 -->|"children: [1, 2]"| node1["node 1"]
    node0 -->|"children: [1, 2]"| node2["node 2"]
    node3 -->|"children: [4]"| node4["node 4"]
```

Sources: [specification/2.0/Specification.adoc:716-754](), [specification/2.0/schema/node.schema.json:13-21]()

### Node Properties

Each `node` object may contain:

| Property | Type | Description |
|----------|------|-------------|
| `children` | integer[] | Indices of child nodes |
| `mesh` | integer | Index of mesh to instantiate |
| `camera` | integer | Index of camera |
| `skin` | integer | Index of skin (requires `mesh`) |
| `matrix` | number[16] | 4×4 transformation matrix (column-major) |
| `translation` | number[3] | Translation vector [x, y, z] |
| `rotation` | number[4] | Rotation quaternion [x, y, z, w] |
| `scale` | number[3] | Scale vector [x, y, z] |
| `weights` | number[] | Morph target weights (requires `mesh`) |
| `name` | string | Optional display name |

Sources: [specification/2.0/schema/node.schema.json:1-97]()

### Transformations

A node defines its local space transformation using **either**:
- A `matrix` property (4×4 column-major transformation matrix), **OR**
- TRS properties: `translation`, `rotation`, and `scale`

When TRS properties are used, they **MUST** be postmultiplied in `T * R * S` order:
1. Scale is applied to vertices first
2. Then rotation
3. Then translation

The `matrix` property **MUST NOT** be present when a node is animated. When `matrix` is defined, it **MUST** be decomposable to TRS (no skew or shear).

The global transformation of a node is the product of its parent's global transformation and its own local transformation. Root nodes have global transformation equal to their local transformation.

**Default Values**
- `translation`: [0.0, 0.0, 0.0]
- `rotation`: [0.0, 0.0, 0.0, 1.0] (identity quaternion)
- `scale`: [1.0, 1.0, 1.0]
- `matrix`: 4×4 identity matrix

Sources: [specification/2.0/Specification.adoc:756-845](), [specification/2.0/schema/node.schema.json:27-95]()

## Binary Data Storage

glTF uses a three-tier data access pattern: **buffers** store raw binary data, **bufferViews** define subranges of buffers, and **accessors** provide typed views into bufferViews.

**Three-Tier Data Access Pattern**
```mermaid
graph TB
    subgraph "Data Sources"
        uri[".bin file URI"]
        datauri["Data URI"]
        glb["GLB BIN chunk"]
    end
    
    subgraph "buffers[]"
        buffer0["buffer 0<br/>byteLength: 102400<br/>uri: 'data.bin'"]
    end
    
    subgraph "bufferViews[]"
        bv0["bufferView 0<br/>buffer: 0<br/>byteOffset: 0<br/>byteLength: 25600<br/>target: 34962"]
        bv1["bufferView 1<br/>buffer: 0<br/>byteOffset: 25600<br/>byteLength: 6400<br/>target: 34963"]
    end
    
    subgraph "accessors[]"
        acc0["accessor 0<br/>bufferView: 0<br/>byteOffset: 0<br/>componentType: 5126<br/>count: 2399<br/>type: 'VEC3'"]
        acc1["accessor 1<br/>bufferView: 1<br/>componentType: 5123<br/>count: 3200<br/>type: 'SCALAR'"]
    end
    
    subgraph "Consumers"
        positions["primitive.attributes.POSITION"]
        indices["primitive.indices"]
    end
    
    uri -.-> buffer0
    datauri -.-> buffer0
    glb -.-> buffer0
    
    buffer0 --> bv0
    buffer0 --> bv1
    
    bv0 --> acc0
    bv1 --> acc1
    
    acc0 --> positions
    acc1 --> indices
```

All buffer data **MUST** use little-endian byte order.

Sources: [specification/2.0/Specification.adoc:848-883]()

### Buffers

A `buffer` points to binary data stored externally or embedded in the JSON. The `buffer` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `uri` | string | No | URI to binary data (or Data URI) |
| `byteLength` | integer | Yes | Length of buffer in bytes |

The `uri` property may be:
- A relative path to a `.bin` file
- An HTTP(S) URL
- A Data URI with base64-encoded data
- Omitted (buffer data is in GLB BIN chunk)

The size limit for buffers is 2^53 bytes (JSON number limit). GLB binary chunks are limited to 2^32-1 bytes.

Sources: [specification/2.0/Specification.adoc:856-883]()

### BufferViews

A `bufferView` defines a contiguous segment within a buffer. The `bufferView` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `buffer` | integer | Yes | Index of buffer |
| `byteOffset` | integer | No | Offset into buffer (default: 0) |
| `byteLength` | integer | Yes | Length of view in bytes |
| `byteStride` | integer | No | Stride for interleaved data (4-252, multiple of 4) |
| `target` | integer | No | GPU buffer type hint: 34962 (ARRAY_BUFFER) or 34963 (ELEMENT_ARRAY_BUFFER) |

When two or more accessors use the same bufferView, `byteStride` **MUST** be defined.

Sources: [specification/2.0/schema/bufferView.schema.json:1-57]()

### Accessors

An `accessor` defines typed access to data in a bufferView. The `accessor` object defines:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `bufferView` | integer | No | Index of bufferView (if undefined, initialized with zeros) |
| `byteOffset` | integer | No | Offset into bufferView (default: 0, must be multiple of component size) |
| `componentType` | integer | Yes | Data type: 5120 (BYTE), 5121 (UNSIGNED_BYTE), 5122 (SHORT), 5123 (UNSIGNED_SHORT), 5125 (UNSIGNED_INT), 5126 (FLOAT) |
| `normalized` | boolean | No | Whether integer data should be normalized |
| `count` | integer | Yes | Number of elements (not bytes) |
| `type` | string | Yes | Element type: "SCALAR", "VEC2", "VEC3", "VEC4", "MAT2", "MAT3", "MAT4" |
| `max` | number[] | No | Maximum value per component |
| `min` | number[] | No | Minimum value per component |
| `sparse` | object | No | Sparse storage of deviating values |

**Component Type Constants**
- 5120 = BYTE (signed 8-bit integer)
- 5121 = UNSIGNED_BYTE (unsigned 8-bit integer)
- 5122 = SHORT (signed 16-bit integer)
- 5123 = UNSIGNED_SHORT (unsigned 16-bit integer)
- 5125 = UNSIGNED_INT (unsigned 32-bit integer)
- 5126 = FLOAT (32-bit floating-point)

UNSIGNED_INT **MUST NOT** be used except for `mesh.primitive.indices`.

Sources: [specification/2.0/schema/accessor.schema.json:1-136]()

## Core Components

### Meshes and Primitives

Meshes are collections of primitives, each defining geometry to be rendered. Each primitive includes:
- `attributes`: Vertex attributes (positions, normals, texcoords)
- `indices` (optional): Element indices for indexed geometry
- `material`: Reference to a material
- `mode`: Topology type (e.g., TRIANGLES, LINES)
- `targets` (optional): Morph targets

```mermaid
flowchart TD
    MESH["mesh"]
    PRIM1["primitive 1"]
    PRIM2["primitive 2"]
    
    MESH --> PRIM1
    MESH --> PRIM2
    
    subgraph "Primitive"
        ATTR["attributes"]
        POS["POSITION (accessor)"]
        NORM["NORMAL (accessor)"]
        TEX["TEXCOORD_0 (accessor)"]
        IND["indices (accessor)"]
        MAT["material"]
        MODE["mode (TRIANGLES, etc.)"]
    end
    
    ATTR --> POS
    ATTR --> NORM
    ATTR --> TEX
```

Sources: [specification/2.0/schema/mesh.schema.json:1-31](), [specification/2.0/schema/mesh.primitive.schema.json:1-89]()

### Materials

Materials define the appearance of meshes, primarily using a Physically Based Rendering (PBR) model with:
- `pbrMetallicRoughness`: Defines base color, metallic and roughness properties
- `normalTexture`: For normal mapping
- `occlusionTexture`: For ambient occlusion
- `emissiveTexture` and `emissiveFactor`: For emissive surfaces
- `alphaMode` and `alphaCutoff`: For transparency

Sources: [specification/2.0/Specification.adoc:656-677]()

### Animations

Animations contain keyframe data to animate nodes. Each animation includes:
- `channels`: Links animation data to target properties on nodes
- `samplers`: Defines interpolation curves

```mermaid
flowchart LR
    subgraph "Animation"
        ANIM["animation"]
        CHANNEL["channel"]
        SAMPLER["sampler"]
        TARGET["target"]
        
        ANIM --> CHANNEL
        CHANNEL --> SAMPLER
        CHANNEL --> TARGET
        
        TARGET --> NODE["node"]
        TARGET --> PATH["path (translation/rotation/scale/weights)"]
        
        SAMPLER --> INPUT["input (time accessor)"]
        SAMPLER --> OUTPUT["output (keyframe data accessor)"]
        SAMPLER --> INTERP["interpolation"]
    end
```

Sources: [specification/2.0/schema/animation.schema.json:1-30](), [specification/2.0/schema/animation.sampler.schema.json:1-44](), [specification/2.0/schema/animation.channel.target.schema.json:1-37]()

### Textures, Samplers, and Images

Textures combine image data with sampling parameters:
- `texture`: References an image and a sampler
- `sampler`: Defines filtering and wrapping modes
- `image`: Stores or references the actual image data

Sources: [specification/2.0/schema/texture.schema.json:1-22](), [specification/2.0/schema/sampler.schema.json:1-122]()

### Cameras

Cameras define the projection for viewing a scene:
- `perspective`: For perspective projection
- `orthographic`: For orthographic projection
- `type`: Specifies the camera type

Sources: [specification/2.0/schema/camera.schema.json:1-40]()

### Skins

Skins define joints and matrices for skeletal animation:
- `joints`: Indices of nodes used as joints
- `inverseBindMatrices`: Accessor containing inverse bind matrices
- `skeleton` (optional): Root node of the skeleton

Sources: [specification/2.0/schema/skin.schema.json:1-34]()

## Binary Data Encoding

glTF specifies precise rules for binary data encoding:
- All buffer data uses little-endian byte order
- Vertex attributes have specific alignment requirements
- Matrix data is stored in column-major order

## Versioning and Compatibility

The glTF 2.0 specification uses semantic versioning:
- Minor version updates (2.x) must be backward and forward compatible
- Major version updates may introduce breaking changes

## File Extensions and Media Types

- JSON glTF files use `.gltf` extension and `model/gltf+json` media type
- GLB files use `.glb` extension and `model/gltf-binary` media type
- Buffer files typically use `.bin` extension and `application/octet-stream` media type

Sources: [specification/2.0/Specification.adoc:428-460]()

## Relationship to Extensions

The core specification defines baseline functionality for glTF assets. Additional features can be added through extensions:
- Extensions declare their usage in `extensionsUsed` array
- Required extensions are listed in `extensionsRequired` array
- For detailed information on extensions, see [Extension System](#3)

Sources: [specification/2.0/README.md:17-19](), [specification/2.0/schema/glTF.schema.json:9-26]()

---

# Page: JSON Structure

# JSON Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/README.md
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json

</details>



This document describes the fundamental JSON structure of glTF assets, focusing on the scene graph hierarchy, node transformations, coordinate systems, and the index-based reference pattern that forms the foundation of the glTF format.

## Overview

A glTF asset is represented by a JSON document (`.gltf` file) or embedded within a binary GLB container. The JSON defines a hierarchical scene graph where nodes can reference meshes, cameras, and other resources. All references between objects use zero-based integer indices into top-level arrays.

The core glTF JSON structure consists of:
- **Scenes**: Collections of root nodes that define what to render
- **Nodes**: Hierarchical objects with transforms that organize the scene
- **Index-based references**: All objects reference each other by array indices
- **Coordinate system**: Right-handed, +Y up, +Z forward, meters and radians

Sources: [specification/2.0/Specification.adoc:415-425](), [specification/2.0/Specification.adoc:656-678]()

## Top-Level glTF Object

The root glTF JSON object contains top-level arrays for various resource types. The structure follows a consistent pattern where resources are stored in arrays and referenced by zero-based indices.

### glTF Root Object Schema

```mermaid
graph TD
    glTF["glTF root object"]
    asset["asset (required)<br/>version metadata"]
    scene["scene (optional)<br/>integer index"]
    
    scenes["scenes[]<br/>array of scene objects"]
    nodes["nodes[]<br/>array of node objects"]
    cameras["cameras[]<br/>camera definitions"]
    meshes["meshes[]<br/>mesh definitions"]
    materials["materials[]<br/>material definitions"]
    textures["textures[]<br/>texture definitions"]
    images["images[]<br/>image sources"]
    samplers["samplers[]<br/>sampling parameters"]
    skins["skins[]<br/>skinning data"]
    animations["animations[]<br/>animation data"]
    accessors["accessors[]<br/>typed data views"]
    bufferViews["bufferViews[]<br/>buffer segments"]
    buffers["buffers[]<br/>binary data"]
    
    extensionsUsed["extensionsUsed[]<br/>extension names"]
    extensionsRequired["extensionsRequired[]<br/>required extensions"]
    
    glTF --> asset
    glTF --> scene
    glTF --> scenes
    glTF --> nodes
    glTF --> cameras
    glTF --> meshes
    glTF --> materials
    glTF --> textures
    glTF --> images
    glTF --> samplers
    glTF --> skins
    glTF --> animations
    glTF --> accessors
    glTF --> bufferViews
    glTF --> buffers
    glTF --> extensionsUsed
    glTF --> extensionsRequired
    
    scene -.references by index.-> scenes
```

The only required property is `asset`. All arrays are optional, though a useful glTF asset typically includes at least `scenes`, `nodes`, and `buffers`.

Sources: [specification/2.0/schema/glTF.schema.json:1-156](), [specification/2.0/Specification.adoc:594-598]()

### Core Properties Summary

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `asset` | object | Yes | Version and generator metadata |
| `scene` | integer | No | Default scene index |
| `scenes` | array | No | Scene definitions |
| `nodes` | array | No | Node hierarchy definitions |
| `extensionsUsed` | array | No | Extension names used |
| `extensionsRequired` | array | No | Required extension names |

Other top-level arrays (`cameras`, `meshes`, `materials`, `textures`, `images`, `samplers`, `skins`, `animations`, `accessors`, `bufferViews`, `buffers`) store resources referenced by the scene graph. See related sections for details on these resource types.

Sources: [specification/2.0/schema/glTF.schema.json:8-155]()

## Index-Based Reference Pattern

glTF uses a consistent index-based reference mechanism throughout the format. All top-level arrays are referenced by zero-based integer indices rather than names or pointers.

### Reference Pattern

```mermaid
graph LR
    subgraph "Index-Based References"
        scene0["scene: 0<br/>(integer property)"]
        scenesArray["scenes: [...]<br/>(array)"]
        sceneObj["scenes[0]<br/>(object)"]
        nodesArray["nodes: [...]<br/>(array)"]
        nodeObj0["nodes[0]"]
        nodeObj1["nodes[1]"]
        
        scene0 -.refers to index 0.-> scenesArray
        scenesArray --> sceneObj
        sceneObj --> nodesArray
        nodesArray --> nodeObj0
        nodesArray --> nodeObj1
    end
```

Example demonstrating index references:

```json
{
    "buffers": [
        {
            "byteLength": 1024,
            "uri": "path-to.bin"
        }
    ],
    "bufferViews": [
        {
            "buffer": 0,
            "byteLength": 512,
            "byteOffset": 0
        }
    ]
}
```

In this example, `"buffer": 0` in the bufferView refers to the first (and only) buffer in the `buffers` array.

**Requirements:**
- Indices **MUST** be non-negative integers
- Indices **MUST** reference existing array elements
- Forward references are allowed (an object can reference another object defined later in the file)

Sources: [specification/2.0/Specification.adoc:624-655]()

## Coordinate System and Units

glTF uses a **right-handed coordinate system** with specific conventions:

| Aspect | Convention |
|--------|------------|
| Coordinate system | Right-handed |
| Up axis | +Y |
| Forward axis | +Z |
| Right axis | -X |
| Linear distance units | Meters |
| Angular units | Radians |
| Rotation direction | Counterclockwise (positive) |
| Color primaries | ITU-R BT.709 |

### Coordinate System Visualization

The front of a glTF asset faces +Z.

```
     +Y (up)
      |
      |
      |
      +----> +Z (forward)
     /
    /
  +X (left, or -X is right)
```

**Implementation Notes:**
- All linear distances are in meters
- All angles are in radians
- Positive rotation is counterclockwise when viewed from the positive end of the rotation axis
- Color primaries follow ITU-R BT.709 chromaticity coordinates

Sources: [specification/2.0/Specification.adoc:657-678]()

## Asset Metadata

The `asset` object is the only **required** top-level property in a glTF file. It contains metadata about the glTF version and optional generation information.

### asset Object Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `version` | string | Yes | glTF version (e.g., "2.0") |
| `minVersion` | string | No | Minimum glTF version required |
| `generator` | string | No | Tool that generated the asset |
| `copyright` | string | No | Copyright information |

Example:

```json
{
    "asset": {
        "version": "2.0",
        "generator": "collada2gltf@f356b99aef8868f74877c7ca545f2cd206b9d3b7",
        "copyright": "2017 (c) Khronos Group"
    }
}
```

**Version Compatibility:**
- Client implementations **MUST** check the `version` property
- If `minVersion` is specified, clients **MUST** support that version
- For GLB files, the version in the GLB header refers only to the container format, not the JSON payload

Sources: [specification/2.0/Specification.adoc:600-621]()

## Scenes

A glTF asset **MAY** contain zero or more scenes. Each scene defines a collection of root nodes to render. The optional top-level `scene` property specifies which scene should be displayed at load time.

### scene Object Schema

The scene object in the `scenes` array has the following structure:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `nodes` | integer[] | No | Indices of root nodes |
| `name` | string | No | Application-specific name |
| `extensions` | object | No | Extension-specific data |
| `extras` | any | No | Application-specific data |

### Scene Graph Structure

```mermaid
graph TD
    glTFRoot["glTF root object"]
    sceneProp["scene: 0"]
    scenesArray["scenes: []"]
    scene0["scenes[0]<br/>{nodes: [0, 1]}"]
    scene1["scenes[1]<br/>{nodes: [2]}"]
    
    nodesArray["nodes: []"]
    node0["nodes[0]<br/>Root Node A"]
    node1["nodes[1]<br/>Root Node B"]
    node2["nodes[2]<br/>Root Node C"]
    
    glTFRoot --> sceneProp
    glTFRoot --> scenesArray
    sceneProp -.default scene.-> scene0
    scenesArray --> scene0
    scenesArray --> scene1
    
    scene0 -.references.-> node0
    scene0 -.references.-> node1
    scene1 -.references.-> node2
    
    nodesArray --> node0
    nodesArray --> node1
    nodesArray --> node2
```

**Example:**

```json
{
    "scenes": [
        {
            "name": "Main Scene",
            "nodes": [0, 1]
        }
    ],
    "scene": 0,
    "nodes": [
        { "name": "Camera" },
        { "name": "Light" }
    ]
}
```

**Requirements:**
- All nodes listed in `scene.nodes` array **MUST** be root nodes (not listed in any `node.children` array)
- The same root node **MAY** appear in multiple scenes
- When `scene` is undefined, client implementations **MAY** delay rendering until a scene is requested
- Assets without any scenes **SHOULD** be treated as libraries of individual resources

Sources: [specification/2.0/Specification.adoc:680-714](), [specification/2.0/schema/scene.schema.json:1-22]()

## Nodes and Hierarchy

Nodes are the fundamental objects in the glTF scene graph. They form a parent-child hierarchy and can reference meshes, cameras, skins, and other resources.

### node Object Schema

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `camera` | integer | No | Camera index |
| `children` | integer[] | No | Child node indices |
| `skin` | integer | No | Skin index |
| `matrix` | number[16] | No | 4×4 column-major transform matrix |
| `mesh` | integer | No | Mesh index |
| `rotation` | number[4] | No | Quaternion rotation [x, y, z, w] |
| `scale` | number[3] | No | Non-uniform scale [x, y, z] |
| `translation` | number[3] | No | Translation [x, y, z] |
| `weights` | number[] | No | Morph target weights |
| `name` | string | No | Application-specific name |

### Node Hierarchy Example

```mermaid
graph TD
    node0["nodes[0]<br/>Car<br/>children: [1,2,3,4]"]
    node1["nodes[1]<br/>wheel_1"]
    node2["nodes[2]<br/>wheel_2"]
    node3["nodes[3]<br/>wheel_3"]
    node4["nodes[4]<br/>wheel_4"]
    
    node0 --> node1
    node0 --> node2
    node0 --> node3
    node0 --> node4
```

**JSON Example:**

```json
{
    "nodes": [
        {
            "name": "Car",
            "children": [1, 2, 3, 4],
            "translation": [0, 0, 0]
        },
        { "name": "wheel_1" },
        { "name": "wheel_2" },
        { "name": "wheel_3" },
        { "name": "wheel_4" }
    ]
}
```

**Hierarchy Requirements:**
- The node hierarchy **MUST** be a set of disjoint strict trees
- The hierarchy **MUST NOT** contain cycles
- Each node **MUST** have zero or one parent node
- A node is a _root node_ when it has no parent

Sources: [specification/2.0/Specification.adoc:716-754](), [specification/2.0/schema/node.schema.json:1-97]()

## Node Transformations

Nodes define local space transformations using either a `matrix` property **or** TRS (Translation-Rotation-Scale) properties. These two approaches are mutually exclusive.

### Transformation Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `matrix` | number[16] | Identity | Column-major 4×4 transformation matrix |
| `translation` | number[3] | `[0, 0, 0]` | Translation along x, y, z axes |
| `rotation` | number[4] | `[0, 0, 0, 1]` | Unit quaternion (x, y, z, w) |
| `scale` | number[3] | `[1, 1, 1]` | Non-uniform scale along x, y, z |

### TRS Composition Order

When using TRS properties, they **MUST** be composed in the order: **T × R × S**

```mermaid
graph LR
    vertices["Vertices"]
    scaled["Scaled Vertices"]
    rotated["Rotated Vertices"]
    translated["Final Position"]
    
    vertices -->|"1. Scale (S)"| scaled
    scaled -->|"2. Rotate (R)"| rotated
    rotated -->|"3. Translate (T)"| translated
```

### Matrix vs TRS

**Matrix format:**

```json
{
    "nodes": [
        {
            "name": "MatrixNode",
            "matrix": [
                1, 0, 0, 0,
                0, 1, 0, 0,
                0, 0, 1, 0,
                0, 0, 0, 1
            ]
        }
    ]
}
```

The matrix is in **column-major** order (same as OpenGL).

**TRS format:**

```json
{
    "nodes": [
        {
            "name": "TRSNode",
            "translation": [-17.7082, -11.4156, 2.0922],
            "rotation": [0, 0, 0, 1],
            "scale": [1, 1, 1]
        }
    ]
}
```

**Constraints:**
- When `matrix` is defined, it **MUST** be decomposable to TRS (no skew or shear)
- When a node is targeted for animation, only TRS properties **MAY** be present; `matrix` **MUST NOT** be present
- The `matrix` and TRS properties **MUST NOT** be defined together (enforced by schema)

### Global Transformation

A node's global transformation is computed by multiplying its local transformation with its parent's global transformation:

```
globalTransform(node) = globalTransform(parent) × localTransform(node)
```

For root nodes (no parent), the global transformation equals the local transformation.

Sources: [specification/2.0/Specification.adoc:756-846](), [specification/2.0/schema/node.schema.json:27-96]()

## Names and Optional Metadata

Most glTF objects support an optional `name` property for application-specific identification. Names are primarily for display or debugging purposes and are **not** guaranteed to be unique.

**Example:**

```json
{
    "nodes": [
        { "name": "Camera_Node" },
        { "name": "Light_Node" }
    ],
    "scenes": [
        { "name": "Default Scene" }
    ]
}
```

glTF uses **camel case** for property names (e.g., `byteLength`, `bufferView`).

Additionally, all glTF objects can have optional `extensions` and `extras` properties:
- `extensions`: Contains extension-specific data (see [Extension System](#3))
- `extras`: Application-specific data of any type (commonly JSON objects)

Sources: [specification/2.0/Specification.adoc:652-655](), [specification/2.0/schema/extras.schema.json:1-7]()

## Complete Example

Here's a minimal but complete glTF JSON example:

```json
{
    "asset": {
        "version": "2.0"
    },
    "scenes": [
        {
            "nodes": [0]
        }
    ],
    "nodes": [
        {
            "mesh": 0
        }
    ],
    "meshes": [
        {
            "primitives": [
                {
                    "attributes": {
                        "POSITION": 0
                    }
                }
            ]
        }
    ],
    "buffers": [
        {
            "uri": "data:application/octet-stream;base64,AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA==",
            "byteLength": 24
        }
    ],
    "bufferViews": [
        {
            "buffer": 0,
            "byteLength": 24
        }
    ],
    "accessors": [
        {
            "bufferView": 0,
            "componentType": 5126,
            "count": 2,
            "type": "VEC3"
        }
    ]
}
```

This example defines a simple scene with one node that references a mesh. The mesh has a single primitive with a POSITION attribute, which references an accessor. The accessor points to a buffer view, which in turn points to a buffer containing the actual binary data (in this case, embedded as a Data URI).

---

# Page: Binary Data and Accessors

# Binary Data and Accessors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/README.md
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json

</details>



This document explains how binary data is stored, referenced, and accessed in glTF. It covers the core mechanisms for storing and interpreting binary data such as vertex positions, normals, animation keyframes, and other numeric data used in 3D assets. For information about material properties, see [Material System](#2.3), and for animation data organization, see [Animation System](#2.4).

## Overview of Binary Data Architecture

glTF uses a three-tier data access pattern to separate raw binary data from its interpretation. This design allows efficient GPU buffer uploads while enabling data sharing across different asset components.

### Three-Tier Data Access Pattern

```mermaid
flowchart TB
    subgraph Sources["Storage Options"]
        ExternalFile["External .bin file\n(via buffer.uri)"]
        GLBBinary["GLB BIN chunk\n(buffer.uri undefined)"]
        DataURI["Data URI\n(base64 embedded)"]
    end
    
    subgraph Tier1["Tier 1: buffers array"]
        Buffer["buffer object\n- byteLength\n- uri (optional)"]
    end
    
    subgraph Tier2["Tier 2: bufferViews array"]
        BufferView["bufferView object\n- buffer (index)\n- byteOffset\n- byteLength\n- byteStride (optional)\n- target (optional)"]
    end
    
    subgraph Tier3["Tier 3: accessors array"]
        Accessor["accessor object\n- bufferView (index)\n- byteOffset\n- componentType\n- count\n- type\n- normalized (optional)\n- min/max (optional)"]
    end
    
    subgraph Consumers["Data Consumers"]
        MeshPrimitive["mesh.primitive\n- attributes\n- indices"]
        AnimSampler["animation.sampler\n- input\n- output"]
        SkinObj["skin\n- inverseBindMatrices"]
        SparseAcc["accessor.sparse\n- indices\n- values"]
    end
    
    ExternalFile --> Buffer
    GLBBinary --> Buffer
    DataURI --> Buffer
    Buffer --> BufferView
    BufferView --> Accessor
    Accessor --> MeshPrimitive
    Accessor --> AnimSampler
    Accessor --> SkinObj
    Accessor --> SparseAcc
```

Sources: [specification/2.0/Specification.adoc:848-926](), [specification/2.0/schema/buffer.schema.json](), [specification/2.0/schema/bufferView.schema.json](), [specification/2.0/schema/accessor.schema.json]()

## Buffers

The `buffer` object represents a linear array of bytes stored externally, embedded, or in a GLB container. Buffers have no inherent structure or type information.

### Buffer Object Structure

Buffers are defined in the top-level `buffers` array. Each `buffer` object contains:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `byteLength` | integer | Yes | Length of buffer in bytes |
| `uri` | string | No | URI to buffer data; omitted for GLB BIN chunk |
| `name` | string | No | Optional name |
| `extensions` | object | No | Extension-specific data |
| `extras` | any | No | Application-specific data |

Example:
```json
{
    "buffers": [
        {
            "byteLength": 102040,
            "uri": "duck.bin"
        }
    ]
}
```

### Storage Options

#### External Files

The `uri` property references an external binary file using a relative path:
```json
{
    "byteLength": 1024,
    "uri": "path-to-data.bin"
}
```

Files **SHOULD** use `.bin`, `.glbin`, or `.glbuf` extensions with `application/octet-stream` or `application/gltf-buffer` media type.

#### Data URI Embedding

Binary data **MAY** be embedded using base64-encoded Data URIs:
```json
{
    "byteLength": 12,
    "uri": "data:application/octet-stream;base64,AAAAAAAAAAAAAAAAAAAA"
}
```

The `mediatype` field **MUST** be `application/octet-stream` or `application/gltf-buffer`. Base64 encoding increases payload size by 33%.

#### GLB Binary Chunk

When a glTF asset is stored in GLB format, the first buffer's `uri` property is omitted. The buffer references the GLB file's BIN chunk directly. GLB BIN chunks are limited to 2^32-1 bytes.

### Buffer Data Requirements

- All buffer data **MUST** use little endian byte order
- The byte length of the referenced resource **MUST** be greater than or equal to `buffer.byteLength`
- Buffers **SHOULD NOT** exceed 2^53 bytes (JSON number precision limit)
- All geometry attributes, indices, sparse accessor data, animation data, and inverse bind matrices **MUST** use little endian byte order

Sources: [specification/2.0/Specification.adoc:848-885](), [specification/2.0/schema/buffer.schema.json](), [specification/2.0/README.md:438-460]()

## Buffer Views

The `bufferView` object defines a contiguous segment of a buffer, specifying byte offset, length, and optional stride. Multiple buffer views can reference the same buffer.

### Buffer View Object Structure

Buffer views are defined in the top-level `bufferViews` array. Each `bufferView` object contains:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `buffer` | integer | Yes | Index of the buffer in `buffers` array |
| `byteOffset` | integer | No | Offset into buffer in bytes (default: 0) |
| `byteLength` | integer | Yes | Length of bufferView in bytes (minimum: 1) |
| `byteStride` | integer | No | Stride in bytes between vertex attributes |
| `target` | integer | No | GPU buffer type hint: 34962 or 34963 |
| `name` | string | No | Optional name |
| `extensions` | object | No | Extension-specific data |
| `extras` | any | No | Application-specific data |

Example:
```json
{
    "bufferViews": [
        {
            "buffer": 0,
            "byteOffset": 0,
            "byteLength": 25272,
            "target": 34963
        },
        {
            "buffer": 0,
            "byteOffset": 25272,
            "byteLength": 76768,
            "byteStride": 12,
            "target": 34962
        }
    ]
}
```

### Target Property

The optional `target` property provides a hint for the intended GPU buffer binding:

| Value | WebGL Constant | Usage |
|-------|---------------|-------|
| 34962 | `ARRAY_BUFFER` | Vertex attributes |
| 34963 | `ELEMENT_ARRAY_BUFFER` | Vertex indices |

### Byte Stride for Interleaved Data

The `byteStride` property enables interleaved vertex attributes. When defined:
- **MUST** be a multiple of 4
- **MUST** be between 4 and 252 (inclusive)
- **MUST** be defined when two or more accessors use the same buffer view

When `byteStride` is undefined, data is tightly packed.

#### Interleaved vs. Non-Interleaved Storage

```mermaid
flowchart TB
    subgraph NonInterleaved["Non-Interleaved (byteStride undefined)"]
        direction LR
        NI_POS["POSITION data\nVertex 0,1,2..."]
        NI_NORM["NORMAL data\nVertex 0,1,2..."]
        NI_TEX["TEXCOORD data\nVertex 0,1,2..."]
    end
    
    subgraph Interleaved["Interleaved (byteStride defined)"]
        direction LR
        I_V0["Vertex 0:\nPOS+NORM+TEX"]
        I_V1["Vertex 1:\nPOS+NORM+TEX"]
        I_V2["Vertex 2:\nPOS+NORM+TEX"]
        I_V0 --> I_V1 --> I_V2
    end
```

Sources: [specification/2.0/schema/bufferView.schema.json](), [specification/2.0/Specification.adoc:887-904]()

## Accessors

The `accessor` object provides typed access to binary data in a buffer view. It specifies component type, element type, count, and optional bounds.

### Accessor Object Structure

Accessors are defined in the top-level `accessors` array. Each `accessor` object contains:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `bufferView` | integer | No | Index of bufferView; undefined for zero-initialized data |
| `byteOffset` | integer | No | Offset into bufferView in bytes (default: 0) |
| `componentType` | integer | Yes | Data type of components |
| `normalized` | boolean | No | Whether integers normalize to [0,1] or [-1,1] |
| `count` | integer | Yes | Number of elements (minimum: 1) |
| `type` | string | Yes | Element type (SCALAR, VEC2, VEC3, VEC4, MAT2, MAT3, MAT4) |
| `max` | number[] | No | Maximum value of each component |
| `min` | number[] | No | Minimum value of each component |
| `sparse` | object | No | Sparse storage specification |
| `name` | string | No | Optional name |
| `extensions` | object | No | Extension-specific data |
| `extras` | any | No | Application-specific data |

Example:
```json
{
    "accessors": [
        {
            "bufferView": 0,
            "byteOffset": 0,
            "componentType": 5126,
            "count": 2399,
            "type": "VEC3",
            "max": [0.961799, 1.6397, 0.539252],
            "min": [-0.692985, 0.0992937, -0.613282]
        }
    ]
}
```

### Component Types

The `componentType` property specifies the data type of each component:

| Value | WebGL Type | Typed Array | Size | Description |
|-------|-----------|-------------|------|-------------|
| 5120 | BYTE | `Int8Array` | 1 byte | Signed 8-bit integer |
| 5121 | UNSIGNED_BYTE | `Uint8Array` | 1 byte | Unsigned 8-bit integer |
| 5122 | SHORT | `Int16Array` | 2 bytes | Signed 16-bit integer |
| 5123 | UNSIGNED_SHORT | `Uint16Array` | 2 bytes | Unsigned 16-bit integer |
| 5125 | UNSIGNED_INT | `Uint32Array` | 4 bytes | Unsigned 32-bit integer |
| 5126 | FLOAT | `Float32Array` | 4 bytes | 32-bit floating point |

**Restrictions:**
- `UNSIGNED_INT` **MUST NOT** be used except for accessors referenced by `mesh.primitive.indices`
- `normalized` **MUST NOT** be `true` for `FLOAT` or `UNSIGNED_INT` component types

### Element Types

The `type` property specifies whether the accessor's elements are scalars, vectors, or matrices:

| Type | Components | Size | Description |
|------|-----------|------|-------------|
| `"SCALAR"` | 1 | 1 × componentSize | Single value |
| `"VEC2"` | 2 | 2 × componentSize | 2D vector |
| `"VEC3"` | 3 | 3 × componentSize | 3D vector |
| `"VEC4"` | 4 | 4 × componentSize | 4D vector or quaternion |
| `"MAT2"` | 4 | 4 × componentSize | 2×2 matrix |
| `"MAT3"` | 9 | 9 × componentSize | 3×3 matrix |
| `"MAT4"` | 16 | 16 × componentSize | 4×4 matrix |

Matrices are stored in column-major order.

### Normalized Property

When `normalized` is `true`, integer component types map to normalized ranges:
- Unsigned types (UNSIGNED_BYTE, UNSIGNED_SHORT): [0, 1]
- Signed types (BYTE, SHORT): [-1, 1]

This property is commonly used for color values and normalized vectors to reduce memory usage.

### Min and Max Properties

The `min` and `max` arrays define bounding values for each component. Array length equals the number of components based on `type`:
- `SCALAR`: 1 element
- `VEC2`: 2 elements
- `VEC3`: 3 elements
- `VEC4`: 4 elements
- `MAT2`: 4 elements
- `MAT3`: 9 elements
- `MAT4`: 16 elements

Values **MUST** correspond to the actual data in the buffer (including sparse substitution), treating them as the same data type as `componentType`. The `normalized` property has no effect on `min`/`max` values.

### Zero-Initialized Accessors

When `bufferView` is undefined, the accessor **MUST** be initialized with zeros. The `sparse` property or extensions **MAY** override these zeros with actual values.

### Byte Offset Requirements

The `accessor.byteOffset` property specifies the offset relative to the start of the buffer view:
- **MUST** be a multiple of the component type's byte size
- **MUST NOT** be defined when `bufferView` is undefined

Sources: [specification/2.0/schema/accessor.schema.json](), [specification/2.0/Specification.adoc:906-962]()

## Data Alignment and Layout

### Alignment Requirements

Binary data alignment ensures efficient GPU access:

| Context | Property | Alignment Requirement |
|---------|----------|----------------------|
| Buffer view offset | `bufferView.byteOffset` | Multiple of 4 (when target is 34962) |
| Buffer view offset | `bufferView.byteOffset` | Multiple of component type size (when target is 34963) |
| Buffer view stride | `bufferView.byteStride` | Multiple of 4, range: [4, 252] |
| Accessor offset | `accessor.byteOffset` | Multiple of component type size |

### Matrix Storage

Matrices use column-major storage order. For a 3×3 matrix:

```
Column 0: m00, m10, m20
Column 1: m01, m11, m21
Column 2: m02, m12, m22
```

### Matrix Padding

When storing matrices with small component types, padding may be added to maintain alignment:

#### MAT3 with 1-byte components (BYTE, UNSIGNED_BYTE)

Each 3-element column is padded to 4 bytes:

```
Bytes: [m00][m10][m20][pad][m01][m11][m21][pad][m02][m12][m22][pad]
       |-- Column 0 --|    |-- Column 1 --|    |-- Column 2 --|
```

Visual representation (byte offsets):

| Offset | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 0A | 0B |
|--------|----|----|----|----|----|----|----|----|----|----|----|----|
| Data | m00 | m10 | m20 | - | m01 | m11 | m21 | - | m02 | m12 | m22 | - |

#### MAT3 with 2-byte components (SHORT, UNSIGNED_SHORT)

Each 6-byte column (3 × 2 bytes) is padded to 8 bytes:

```
Bytes: [m00][m00][m10][m10][m20][m20][pad][pad]
       [m01][m01][m11][m11][m21][m21][pad][pad]
       [m02][m02][m12][m12][m22][m22][pad][pad]
```

Visual representation (byte offsets):

| Offset | 00-01 | 02-03 | 04-05 | 06-07 | 08-09 | 0A-0B | 0C-0D | 0E-0F |
|--------|-------|-------|-------|-------|-------|-------|-------|-------|
| Data | m00 | m10 | m20 | - | m01 | m11 | m21 | - |

#### MAT2 with 1-byte components

Each 2-element column is padded to 4 bytes:

| Offset | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 |
|--------|----|----|----|----|----|----|----|----|
| Data | m00 | m10 | - | - | m01 | m11 | - | - |

Sources: [specification/2.0/Specification.adoc:964-1002](), [specification/2.0/figures/padding-mat3-1byte.svg](), [specification/2.0/figures/padding-mat3-2byte.svg](), [specification/2.0/figures/padding-mat2-1byte.svg]()

## Interleaved Vertex Data

The `byteStride` property in buffer views enables interleaved vertex attribute storage. This pattern groups all attributes for a single vertex together in memory.

### Interleaved Layout Example

Consider a mesh with positions (VEC3, FLOAT), normals (VEC3, FLOAT), and texture coordinates (VEC2, FLOAT):

```mermaid
flowchart TB
    subgraph Calculation["Stride Calculation"]
        PosSize["POSITION: 3 × 4 bytes = 12"]
        NormSize["NORMAL: 3 × 4 bytes = 12"]
        TexSize["TEXCOORD_0: 2 × 4 bytes = 8"]
        Stride["Total byteStride = 32 bytes"]
        PosSize --> Stride
        NormSize --> Stride
        TexSize --> Stride
    end
    
    subgraph Memory["Memory Layout (32-byte stride)"]
        direction LR
        V0["Vertex 0\n[POS|NORM|TEX]"]
        V1["Vertex 1\n[POS|NORM|TEX]"]
        V2["Vertex 2\n[POS|NORM|TEX]"]
        Vn["Vertex n\n[POS|NORM|TEX]"]
        V0 --> V1 --> V2 --> Vn
    end
```

Buffer view and accessor configuration:

```json
{
    "bufferViews": [
        {
            "buffer": 0,
            "byteOffset": 0,
            "byteLength": 19200,
            "byteStride": 32,
            "target": 34962
        }
    ],
    "accessors": [
        {
            "bufferView": 0,
            "byteOffset": 0,
            "componentType": 5126,
            "count": 600,
            "type": "VEC3"
        },
        {
            "bufferView": 0,
            "byteOffset": 12,
            "componentType": 5126,
            "count": 600,
            "type": "VEC3"
        },
        {
            "bufferView": 0,
            "byteOffset": 24,
            "componentType": 5126,
            "count": 600,
            "type": "VEC2"
        }
    ]
}
```

All three accessors reference the same buffer view but with different `byteOffset` values. The `byteStride` of 32 tells the GPU to skip 32 bytes between consecutive elements.

Sources: [specification/2.0/schema/bufferView.schema.json:24-32](), [specification/2.0/Specification.adoc:1004-1048]()

## Sparse Accessors

Sparse accessors efficiently store data where most values are zeros or defaults. Only non-default values and their indices are stored explicitly.

### Sparse Property Structure

The `accessor.sparse` object contains:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `count` | integer | Yes | Number of deviating values (minimum: 1) |
| `indices` | object | Yes | Buffer view with indices of deviating values |
| `values` | object | Yes | Buffer view with the deviating values |

The `sparse.indices` object:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `bufferView` | integer | Yes | Buffer view index for indices |
| `byteOffset` | integer | No | Offset into buffer view (default: 0) |
| `componentType` | integer | Yes | Data type: 5121, 5123, or 5125 |

The `sparse.values` object:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `bufferView` | integer | Yes | Buffer view index for values |
| `byteOffset` | integer | No | Offset into buffer view (default: 0) |

### Sparse Accessor Semantics

```mermaid
flowchart LR
    subgraph BaseData["Base Accessor Data"]
        Base["accessor.bufferView\n(or zeros if undefined)"]
    end
    
    subgraph SparseData["Sparse Override"]
        Indices["sparse.indices\n[i0, i1, i2...]"]
        Values["sparse.values\n[v0, v1, v2...]"]
    end
    
    subgraph Result["Final Data"]
        Final["base[i0] = v0\nbase[i1] = v1\nbase[i2] = v2\n..."]
    end
    
    Base --> Final
    Indices --> Final
    Values --> Final
```

### Example: Sparse Morph Target

A mesh with 10,000 vertices where only 50 vertices change in a morph target:

```json
{
    "accessors": [
        {
            "componentType": 5126,
            "count": 10000,
            "type": "VEC3",
            "sparse": {
                "count": 50,
                "indices": {
                    "bufferView": 0,
                    "componentType": 5123
                },
                "values": {
                    "bufferView": 1
                }
            }
        }
    ]
}
```

Storage savings:
- Full storage: 10,000 vertices × 12 bytes = 120,000 bytes
- Sparse storage: 50 indices × 2 bytes + 50 values × 12 bytes = 700 bytes

### Sparse Accessor Rules

- Indices **MUST** strictly increase
- The referenced buffer views **MUST NOT** have `target` or `byteStride` properties defined
- When the base `bufferView` is undefined, the accessor is zero-initialized before applying sparse values
- The `min` and `max` properties **MUST** reflect values after sparse substitution

Sources: [specification/2.0/schema/accessor.sparse.schema.json](), [specification/2.0/schema/accessor.sparse.indices.schema.json](), [specification/2.0/schema/accessor.sparse.values.schema.json](), [specification/2.0/Specification.adoc:1050-1083]()

## Accessor Usage Patterns

Accessors are referenced by various glTF components. Each component type expects specific accessor configurations.

### Accessor Consumers

```mermaid
flowchart TB
    subgraph Geometry["Mesh Geometry"]
        PrimAttrs["mesh.primitive.attributes"]
        PrimIndices["mesh.primitive.indices"]
        MorphTargets["mesh.primitive.targets"]
    end
    
    subgraph Animation["Animation Data"]
        AnimInput["animation.sampler.input"]
        AnimOutput["animation.sampler.output"]
    end
    
    subgraph Skinning["Skinning Data"]
        InvBindMat["skin.inverseBindMatrices"]
        JointIndices["attributes.JOINTS_n"]
        JointWeights["attributes.WEIGHTS_n"]
    end
    
    subgraph AccessorArray["accessors array"]
        Accessor["accessor object"]
    end
    
    PrimAttrs --> Accessor
    PrimIndices --> Accessor
    MorphTargets --> Accessor
    AnimInput --> Accessor
    AnimOutput --> Accessor
    InvBindMat --> Accessor
    JointIndices --> Accessor
    JointWeights --> Accessor
```

### Common Accessor Configurations

| Usage | Property | type | componentType | normalized | Notes |
|-------|----------|------|---------------|-----------|-------|
| `attributes.POSITION` | Vertex position | `VEC3` | `FLOAT` (5126) | No | Required attribute |
| `attributes.NORMAL` | Vertex normal | `VEC3` | `FLOAT` (5126) | No | Unit vectors |
| `attributes.TANGENT` | Vertex tangent | `VEC4` | `FLOAT` (5126) | No | XYZ = tangent, W = handedness |
| `attributes.TEXCOORD_n` | Texture coords | `VEC2` | `FLOAT` (5126) or `UNSIGNED_BYTE` (5121), `UNSIGNED_SHORT` (5123) | Optional | UV coordinates |
| `attributes.COLOR_n` | Vertex color | `VEC3` or `VEC4` | `FLOAT` (5126) or `UNSIGNED_BYTE` (5121), `UNSIGNED_SHORT` (5123) | Optional | RGB or RGBA |
| `attributes.JOINTS_n` | Joint indices | `VEC4` | `UNSIGNED_BYTE` (5121) or `UNSIGNED_SHORT` (5123) | No | Skinning joints |
| `attributes.WEIGHTS_n` | Joint weights | `VEC4` | `FLOAT` (5126) or `UNSIGNED_BYTE` (5121), `UNSIGNED_SHORT` (5123) | Optional | Skinning weights |
| `indices` | Triangle indices | `SCALAR` | `UNSIGNED_BYTE` (5121), `UNSIGNED_SHORT` (5123), or `UNSIGNED_INT` (5125) | No | UNSIGNED_INT only for indices |
| `targets[n].POSITION` | Morph position delta | `VEC3` | `FLOAT` (5126) | No | Position displacement |
| `targets[n].NORMAL` | Morph normal delta | `VEC3` | `FLOAT` (5126) | No | Normal displacement |
| `targets[n].TANGENT` | Morph tangent delta | `VEC3` | `FLOAT` (5126) | No | Tangent displacement (XYZ only) |
| `animation.sampler.input` | Keyframe timestamps | `SCALAR` | `FLOAT` (5126) | No | Strictly increasing |
| `animation.sampler.output` | Keyframe values | Varies | `FLOAT` (5126) | No | translation: VEC3, rotation: VEC4, scale: VEC3, weights: SCALAR |
| `skin.inverseBindMatrices` | Inverse bind matrices | `MAT4` | `FLOAT` (5126) | No | One per joint |

Sources: [specification/2.0/Specification.adoc:1085-1398](), [specification/2.0/schema/mesh.primitive.schema.json](), [specification/2.0/schema/animation.sampler.schema.json](), [specification/2.0/schema/skin.schema.json]()

## Example Workflow

1. **Creation**: An application creates binary data for a model (vertices, normals, etc.)
2. **Storage**: Data is stored in one or more buffers
3. **Segmentation**: Buffer views define specific ranges of the buffer for different data
4. **Interpretation**: Accessors define how to interpret each buffer view
5. **Reference**: glTF components (meshes, animations, etc.) reference the accessors
6. **Consumption**: Applications read the accessors and interpret the data correctly

## Key Advantages

- **Efficiency**: Binary storage is more compact than JSON
- **Flexibility**: The three-tier design allows for data sharing and reuse
- **GPU-Friendly**: Buffer views can be uploaded directly to GPU with minimal processing
- **Extensibility**: The design supports various extensions for compression and optimization

Sources: [specification/2.0/Specification.adoc:387-392](), [specification/2.0/Specification.adoc:848-883]()

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/README.md
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/asset.schema.json
- specification/2.0/schema/buffer.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/image.schema.json
- specification/2.0/schema/material.normalTextureInfo.schema.json
- specification/2.0/schema/material.occlusionTextureInfo.schema.json
- specification/2.0/schema/material.pbrMetallicRoughness.schema.json
- specification/2.0/schema/material.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json
- specification/2.0/schema/textureInfo.schema.json

</details>



## Purpose and Scope

The material system defines the visual appearance of rendered geometry in glTF 2.0. This document covers the core material model based on Physically-Based Rendering (PBR) metallic-roughness workflow, texture types, alpha rendering modes, and texture coordinate mapping. For advanced material features such as transmission, volume, clearcoat, and other physical properties, see [Material Extensions](#3.2). For texture compression and format extensions, see [Texture and Compression Extensions](#3.3). For information about how materials are applied to geometry, see [Meshes and Geometry](#2.5).

## Material Object Structure

The `Material` object is defined in the glTF root `materials` array and referenced by mesh primitives through an integer index. Each material inherits from `glTFChildOfRootProperty` and contains a set of parameter values that define visual appearance.

```mermaid
graph TB
    subgraph "glTF Root"
        materials["materials[]<br/>Array of Material objects"]
    end
    
    subgraph "Material Object"
        material["Material<br/>material.schema.json"]
        pbr["pbrMetallicRoughness<br/>PBR parameters"]
        normalTex["normalTexture<br/>Tangent-space normals"]
        occlusionTex["occlusionTexture<br/>Ambient occlusion"]
        emissiveTex["emissiveTexture<br/>Emissive lighting"]
        emissiveFactor["emissiveFactor<br/>RGB multipliers [0-1]"]
        alphaMode["alphaMode<br/>OPAQUE/MASK/BLEND"]
        alphaCutoff["alphaCutoff<br/>Threshold for MASK mode"]
        doubleSided["doubleSided<br/>Back-face culling flag"]
    end
    
    subgraph "Reference by Primitive"
        primitive["mesh.primitive.material<br/>Integer index"]
    end
    
    materials --> material
    material --> pbr
    material --> normalTex
    material --> occlusionTex
    material --> emissiveTex
    material --> emissiveFactor
    material --> alphaMode
    material --> alphaCutoff
    material --> doubleSided
    
    primitive --> materials
```

**Sources:** [specification/2.0/schema/material.schema.json:1-84](), [specification/2.0/schema/glTF.schema.json:84-92](), [specification/2.0/schema/mesh.primitive.schema.json:23-26]()

### Core Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `pbrMetallicRoughness` | object | See below | Metallic-roughness material parameters |
| `normalTexture` | object | undefined | Tangent-space normal map |
| `occlusionTexture` | object | undefined | Ambient occlusion texture |
| `emissiveTexture` | object | undefined | Emissive color texture |
| `emissiveFactor` | number[3] | `[0.0, 0.0, 0.0]` | RGB emissive multipliers |
| `alphaMode` | string | `"OPAQUE"` | Alpha interpretation mode |
| `alphaCutoff` | number | `0.5` | Cutoff threshold for MASK mode |
| `doubleSided` | boolean | `false` | Disable back-face culling |

**Sources:** [specification/2.0/schema/material.schema.json:8-82]()

## PBR Metallic-Roughness Model

The `pbrMetallicRoughness` property defines the core PBR material model using the metallic-roughness workflow. This workflow describes materials using two primary parameters: metalness (whether the surface behaves like a metal or dielectric) and roughness (surface microsurface variation).

```mermaid
graph LR
    subgraph "pbrMetallicRoughness Object"
        baseColorFactor["baseColorFactor<br/>RGBA [0-1]<br/>Default: [1, 1, 1, 1]"]
        baseColorTexture["baseColorTexture<br/>textureInfo<br/>sRGB RGB, linear A"]
        metallicFactor["metallicFactor<br/>[0-1]<br/>Default: 1.0"]
        roughnessFactor["roughnessFactor<br/>[0-1]<br/>Default: 1.0"]
        metallicRoughnessTexture["metallicRoughnessTexture<br/>textureInfo<br/>B=metallic, G=roughness<br/>Linear transfer"]
    end
    
    baseColorTexture -.multiplied by.-> baseColorFactor
    metallicRoughnessTexture -.multiplied by.-> metallicFactor
    metallicRoughnessTexture -.multiplied by.-> roughnessFactor
```

**Sources:** [specification/2.0/schema/material.pbrMetallicRoughness.schema.json:1-51]()

### Base Color

The base color represents the reflected diffuse color for dielectrics and the specular color for metals. It is computed as:

```
baseColor = baseColorFactor * texture(baseColorTexture)
```

- **baseColorTexture**: First three components (RGB) are encoded with sRGB transfer function. Fourth component (A), if present, represents linear alpha coverage. Texels are not premultiplied.
- **baseColorFactor**: Linear RGB multipliers plus alpha. Default `[1.0, 1.0, 1.0, 1.0]`.

**Sources:** [specification/2.0/schema/material.pbrMetallicRoughness.schema.json:9-26]()

### Metallic-Roughness Values

These parameters control the material's reflectance properties:

```
metallic = metallicFactor * texture(metallicRoughnessTexture).B
roughness = roughnessFactor * texture(metallicRoughnessTexture).G
```

- **metallicRoughnessTexture**: Metalness sampled from B channel, roughness from G channel. Linear transfer function. R and A channels are ignored.
- **metallicFactor**: Linear multiplier for metalness. Range `[0.0, 1.0]`, default `1.0`.
- **roughnessFactor**: Linear multiplier for roughness. Range `[0.0, 1.0]`, default `1.0`.

**Sources:** [specification/2.0/schema/material.pbrMetallicRoughness.schema.json:27-47]()

## Texture System

The material system uses several specialized texture types, each serving a specific role in the PBR lighting model. All textures reference a `Texture` object which combines an `Image` and a `Sampler`.

### Texture Reference Chain

```mermaid
graph TB
    subgraph "Material Property"
        texInfo["textureInfo<br/>or normalTextureInfo<br/>or occlusionTextureInfo"]
        index["index<br/>Integer to textures[]"]
        texCoord["texCoord<br/>TEXCOORD_N attribute<br/>Default: 0"]
        scale_strength["scale or strength<br/>Property-specific"]
    end
    
    subgraph "Texture Object"
        texture["Texture<br/>texture.schema.json"]
        sampler["sampler<br/>Index to samplers[]"]
        source["source<br/>Index to images[]"]
    end
    
    subgraph "Sampler Object"
        samplerObj["Sampler<br/>sampler.schema.json"]
        magFilter["magFilter<br/>NEAREST/LINEAR"]
        minFilter["minFilter<br/>+ mipmap modes"]
        wrapS["wrapS<br/>Wrap mode U"]
        wrapT["wrapT<br/>Wrap mode V"]
    end
    
    subgraph "Image Object"
        image["Image<br/>image.schema.json"]
        uri["uri<br/>External file or data URI"]
        bufferView["bufferView<br/>Embedded in buffer"]
        mimeType["mimeType<br/>image/jpeg or image/png"]
    end
    
    texInfo --> index
    texInfo --> texCoord
    texInfo --> scale_strength
    index --> texture
    texture --> sampler
    texture --> source
    sampler --> samplerObj
    samplerObj --> magFilter
    samplerObj --> minFilter
    samplerObj --> wrapS
    samplerObj --> wrapT
    source --> image
    image --> uri
    image --> bufferView
    image --> mimeType
```

**Sources:** [specification/2.0/schema/textureInfo.schema.json:1-24](), [specification/2.0/schema/texture.schema.json:1-23](), [specification/2.0/schema/sampler.schema.json:1-123](), [specification/2.0/schema/image.schema.json:1-46]()

### Normal Texture

The `normalTexture` property references a tangent-space normal map that perturbs the geometric normal.

**Structure:**
- Extends `textureInfo` with additional `scale` property
- RGB components encode XYZ normal vector in tangent space using linear transfer function
- Convention: +X is right, +Y is up, +Z points toward viewer
- Alpha channel (if present) is ignored

**Normal Scaling:**
```
scaledNormal = normalize(
    (sampledValue * 2.0 - 1.0) * vec3(scale, scale, 1.0)
)
```

- **scale**: Scalar parameter applied to X and Y directions. Default `1.0`.

**Sources:** [specification/2.0/schema/material.schema.json:16-20](), [specification/2.0/schema/material.normalTextureInfo.schema.json:1-19]()

### Occlusion Texture

The `occlusionTexture` approximates the effect of ambient occlusion by darkening areas that receive less indirect lighting.

**Structure:**
- Extends `textureInfo` with additional `strength` property
- Occlusion values sampled from R channel only
- Linear sampling, higher values = full indirect lighting, lower values = no indirect lighting
- G, B, A channels are ignored

**Occlusion Application:**
```
finalOcclusion = 1.0 + strength * (sampledValue - 1.0)
```

- **strength**: Controls occlusion amount. Range `[0.0, 1.0]`, default `1.0`. Value `0.0` means no occlusion, `1.0` means full occlusion.

**Sources:** [specification/2.0/schema/material.schema.json:21-25](), [specification/2.0/schema/material.occlusionTextureInfo.schema.json:1-21]()

### Emissive Texture

The `emissiveTexture` controls the color and intensity of light emitted by the material (self-illumination).

**Structure:**
- Uses base `textureInfo` structure
- RGB components encoded with sRGB transfer function
- Alpha channel (if present) is ignored
- When undefined, sampled as `[1.0, 1.0, 1.0]` in RGB

**Emissive Calculation:**
```
emissive = emissiveFactor * texture(emissiveTexture)
```

- **emissiveFactor**: RGB multipliers. Range `[0.0, 1.0]` per component, default `[0.0, 0.0, 0.0]`.
- Note: For HDR emission values above 1.0, use `KHR_materials_emissive_strength` extension (see [Material Extensions](#3.2))

**Sources:** [specification/2.0/schema/material.schema.json:26-43]()

### Texture Coordinate Mapping

The `texCoord` property in `textureInfo` specifies which vertex attribute provides UV coordinates for texture sampling.

**Mapping Process:**
1. `texCoord` is an integer (default `0`)
2. This constructs the attribute name: `TEXCOORD_<texCoord>` (e.g., `TEXCOORD_0`, `TEXCOORD_1`)
3. Mesh primitive must have this attribute in `mesh.primitive.attributes` for the material to be applicable

**Sources:** [specification/2.0/schema/textureInfo.schema.json:13-19]()

## Alpha Rendering

The material system provides three modes for interpreting the alpha value of the base color, specified by the `alphaMode` property.

### Alpha Modes

```mermaid
graph TB
    baseColor["Base Color Alpha Value"]
    
    alphaMode{"alphaMode"}
    
    opaque["OPAQUE<br/>Alpha ignored<br/>Fully opaque output"]
    mask["MASK<br/>Binary transparency<br/>alpha >= alphaCutoff: opaque<br/>alpha < alphaCutoff: discard"]
    blend["BLEND<br/>Composite with background<br/>Porter-Duff over operator"]
    
    baseColor --> alphaMode
    alphaMode -->|"Default"| opaque
    alphaMode --> mask
    alphaMode --> blend
```

**Sources:** [specification/2.0/schema/material.schema.json:44-65]()

#### OPAQUE Mode

The alpha value is completely ignored. The rendered output is fully opaque.

- **Default mode** when `alphaMode` is undefined
- Best performance as no alpha blending is required
- Use for solid, non-transparent materials

#### MASK Mode

Binary alpha testing: fragments are either fully opaque or fully transparent based on comparison with `alphaCutoff`.

```
if (alpha >= alphaCutoff) {
    render_opaque();
} else {
    discard_fragment();
}
```

- **alphaCutoff**: Threshold value. Range `[0.0, ∞)`, default `0.5`.
- Setting `alphaCutoff > 1.0` renders entire material as fully transparent
- Implementations may use techniques like "Alpha-to-Coverage" for edge appearance
- Dependency: `alphaCutoff` property requires `alphaMode` to be defined

**Sources:** [specification/2.0/schema/material.schema.json:54-56](), [specification/2.0/schema/material.schema.json:66-72](), [specification/2.0/schema/material.schema.json:80-82]()

#### BLEND Mode

Smooth alpha blending using Porter-Duff over operator. The alpha value composites the source (material) with destination (background).

```
result = source * alpha + destination * (1 - alpha)
```

- Requires depth sorting or order-independent transparency techniques
- Performance impact due to blending operations
- Use for glass, transparent fabrics, particles, etc.

**Sources:** [specification/2.0/schema/material.schema.json:58-60]()

## Double-Sided Rendering

The `doubleSided` property controls back-face culling and lighting behavior.

| Value | Culling | Lighting | Normal Direction |
|-------|---------|----------|------------------|
| `false` (default) | Back-face culling enabled | Single-sided | Front-facing |
| `true` | Back-face culling disabled | Double-sided | Back-face normals reversed before lighting |

When `doubleSided` is `true`, the back-face must have its normals reversed before the lighting equation is evaluated, ensuring correct shading on both sides of the surface.

**Sources:** [specification/2.0/schema/material.schema.json:73-78]()

## Material to Primitive Binding

Materials are applied to geometry through mesh primitives. Each primitive can reference one material, or use a default material if undefined.

```mermaid
graph TB
    subgraph "glTF Root Arrays"
        materials["materials[]"]
        meshes["meshes[]"]
        nodes["nodes[]"]
    end
    
    subgraph "Mesh Structure"
        mesh["Mesh object"]
        primitives["primitives[]"]
        primitive1["Primitive 0"]
        primitive2["Primitive 1"]
    end
    
    subgraph "Primitive Structure"
        attributes["attributes<br/>POSITION, NORMAL<br/>TEXCOORD_0, TEXCOORD_1..."]
        indices["indices<br/>Optional"]
        material_ref["material<br/>Index to materials[]"]
        mode["mode<br/>TRIANGLES, etc."]
    end
    
    subgraph "Material Requirements"
        texcoord_check["Primitive must have<br/>TEXCOORD_N attribute<br/>for each texture.texCoord"]
    end
    
    nodes --> meshes
    meshes --> mesh
    mesh --> primitives
    primitives --> primitive1
    primitives --> primitive2
    
    primitive1 --> attributes
    primitive1 --> indices
    primitive1 --> material_ref
    primitive1 --> mode
    
    material_ref --> materials
    attributes --> texcoord_check
```

**Sources:** [specification/2.0/schema/mesh.primitive.schema.json:23-26](), [specification/2.0/schema/mesh.schema.json:9-16]()

### Default Material

When `mesh.primitive.material` is undefined, a default material is used with the following properties:

```json
{
    "pbrMetallicRoughness": {
        "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
        "metallicFactor": 1.0,
        "roughnessFactor": 1.0
    },
    "emissiveFactor": [0.0, 0.0, 0.0],
    "alphaMode": "OPAQUE",
    "doubleSided": false
}
```

This results in a fully opaque, white metallic material with maximum roughness and no emission.

**Sources:** [specification/2.0/schema/material.pbrMetallicRoughness.schema.json:9-42](), [specification/2.0/schema/material.schema.json:31-78]()

### Texture Coordinate Validation

For a material to be applicable to a primitive:
- If material uses `baseColorTexture` with `texCoord: 0`, primitive must have `TEXCOORD_0` attribute
- If material uses `normalTexture` with `texCoord: 1`, primitive must have `TEXCOORD_1` attribute
- This applies to all texture properties in the material

Missing required texture coordinates results in undefined behavior.

**Sources:** [specification/2.0/schema/textureInfo.schema.json:13-19]()

## Material Property Inheritance

All material-related objects inherit from base schema types that provide common properties:

```mermaid
graph TB
    glTFProperty["glTFProperty<br/>Base for all objects"]
    glTFChildOfRoot["glTFChildOfRootProperty<br/>Adds name property"]
    
    material["Material<br/>material.schema.json"]
    pbr["pbrMetallicRoughness<br/>material.pbrMetallicRoughness"]
    normalTexInfo["material.normalTextureInfo"]
    occlusionTexInfo["material.occlusionTextureInfo"]
    texInfo["textureInfo"]
    
    texture["Texture<br/>texture.schema.json"]
    sampler["Sampler<br/>sampler.schema.json"]
    image["Image<br/>image.schema.json"]
    
    extensions_extras["All objects have:<br/>extensions: object<br/>extras: any"]
    
    glTFProperty --> glTFChildOfRoot
    glTFProperty --> pbr
    glTFProperty --> texInfo
    glTFProperty --> normalTexInfo
    glTFProperty --> occlusionTexInfo
    
    glTFChildOfRoot --> material
    glTFChildOfRoot --> texture
    glTFChildOfRoot --> sampler
    glTFChildOfRoot --> image
    
    glTFProperty --> extensions_extras
```

**Key Properties:**
- **extensions**: Object containing extension-specific data. Each material can be enhanced by material extensions (see [Material Extensions](#3.2))
- **extras**: Application-specific data (any JSON type)
- **name**: Optional human-readable identifier (present on child-of-root properties)

**Sources:** [specification/2.0/schema/material.schema.json:7](), [specification/2.0/schema/material.pbrMetallicRoughness.schema.json:7](), [specification/2.0/schema/textureInfo.schema.json:7]()

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/README.md
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json

</details>



## Purpose and Scope

This document describes the glTF animation system, which defines how keyframe-based animations are structured and applied to scene objects. The animation system uses a sampler-channel-target architecture where samplers contain keyframe data accessed through the buffer/bufferView/accessor hierarchy, and channels bind samplers to specific node properties.

For information about the data access pattern (buffers, bufferViews, accessors) used to store animation keyframe data, see [Binary Data and Accessors](#2.2). For information about node transforms that animations modify, see [JSON Structure](#2.1). For information about mesh morph target weights that animations can control, see [Meshes and Geometry](#2.5).

## Architecture Overview

The glTF animation system consists of three primary components: **Animation** objects that group related animation data, **Samplers** that define keyframe timing and interpolation, and **Channels** that bind samplers to specific node properties.

```mermaid
graph TD
    Animation["Animation<br/>(animation.schema.json)"]
    Samplers["samplers[]<br/>Animation Samplers"]
    Channels["channels[]<br/>Animation Channels"]
    
    Sampler["Animation Sampler<br/>(animation.sampler.schema.json)"]
    InputAccessor["input<br/>Accessor for timestamps"]
    OutputAccessor["output<br/>Accessor for values"]
    Interpolation["interpolation<br/>LINEAR/STEP/CUBICSPLINE"]
    
    Channel["Animation Channel<br/>(animation.channel.schema.json)"]
    ChannelSampler["sampler<br/>Index to sampler"]
    Target["target<br/>(animation.channel.target.schema.json)"]
    
    TargetNode["node<br/>Index to node"]
    TargetPath["path<br/>translation/rotation/scale/weights"]
    
    Animation --> Samplers
    Animation --> Channels
    
    Samplers --> Sampler
    Sampler --> InputAccessor
    Sampler --> OutputAccessor
    Sampler --> Interpolation
    
    Channels --> Channel
    Channel --> ChannelSampler
    Channel --> Target
    
    Target --> TargetNode
    Target --> TargetPath
    
    InputAccessor --> AccessorData["Accessor<br/>(accessor.schema.json)"]
    OutputAccessor --> AccessorData
    TargetNode --> NodeData["Node<br/>(node.schema.json)"]
```

**Sources:** [specification/2.0/schema/animation.schema.json:1-30](), [specification/2.0/schema/animation.sampler.schema.json:1-44](), [specification/2.0/schema/animation.channel.schema.json:1-22](), [specification/2.0/schema/animation.channel.target.schema.json:1-37]()

## Animation Object Structure

An `animation` object in the glTF root `animations` array contains two required properties: `channels` and `samplers`. Multiple animations can exist in a single glTF asset, and different channels within the same animation **MUST NOT** target the same node property combination.

```mermaid
graph LR
    glTF["glTF Root<br/>(glTF.schema.json)"]
    AnimationsArray["animations[]"]
    Animation["Animation"]
    
    ChannelsArray["channels[]<br/>(required)"]
    SamplersArray["samplers[]<br/>(required)"]
    Name["name<br/>(optional)"]
    
    glTF --> AnimationsArray
    AnimationsArray --> Animation
    Animation --> ChannelsArray
    Animation --> SamplersArray
    Animation --> Name
```

**Table: Animation Object Properties**

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `channels` | array | Yes | Array of animation channels binding samplers to targets |
| `samplers` | array | Yes | Array of animation samplers defining keyframe data |
| `name` | string | No | Application-specific name for the animation |
| `extensions` | object | No | Extension-specific data |
| `extras` | any | No | Application-specific data |

**Sources:** [specification/2.0/schema/animation.schema.json:1-30](), [specification/2.0/schema/glTF.schema.json:36-42]()

## Animation Samplers

Animation samplers combine keyframe timestamps (input) with keyframe values (output) and define how to interpolate between keyframes. Each sampler references two accessors and specifies an interpolation mode.

### Input: Keyframe Timestamps

The `input` property is an index to an accessor containing keyframe timestamps. This accessor **MUST** have:
- Type: `SCALAR`
- Component type: Floating-point (`FLOAT`, component type 5126)
- Values: Time in seconds with `time[0] >= 0.0` and strictly increasing values (`time[n + 1] > time[n]`)

### Output: Keyframe Values

The `output` property is an index to an accessor containing keyframe output values. The accessor type and component type depend on the animated property and interpolation mode:
- For `translation` and `scale` paths: `VEC3` type
- For `rotation` path: `VEC4` type (quaternion as x, y, z, w)
- For `weights` path: `SCALAR` type with count equal to the number of morph targets

### Interpolation Modes

The `interpolation` property defines how values are computed between keyframes. Three modes are supported:

```mermaid
graph TD
    InterpolationMode["interpolation property"]
    
    Linear["LINEAR<br/>(default)"]
    LinearDesc["Linear interpolation<br/>For rotation: spherical linear interpolation (slerp)<br/>Output count = Input count"]
    
    Step["STEP"]
    StepDesc["Step function<br/>Hold first keyframe value until next keyframe<br/>Output count = Input count"]
    
    Cubic["CUBICSPLINE"]
    CubicDesc["Cubic spline interpolation<br/>Each output has in-tangent, vertex, out-tangent<br/>Output count = 3 × Input count<br/>Requires at least 2 keyframes"]
    
    InterpolationMode --> Linear
    InterpolationMode --> Step
    InterpolationMode --> Cubic
    
    Linear --> LinearDesc
    Step --> StepDesc
    Cubic --> CubicDesc
```

**Table: Interpolation Mode Requirements**

| Mode | Output Elements | Minimum Keyframes | Special Requirements |
|------|----------------|-------------------|----------------------|
| `LINEAR` | Same as input count | 1 | Use slerp for quaternions |
| `STEP` | Same as input count | 1 | Hold value until next keyframe |
| `CUBICSPLINE` | 3 × input count | 2 | Output stores [in-tangent, value, out-tangent] triplets |

**Sources:** [specification/2.0/schema/animation.sampler.schema.json:9-39]()

## Channels and Targets

Animation channels bind samplers to specific properties of specific nodes. Each channel contains a reference to a sampler (by index within the same animation) and a target descriptor.

### Channel Structure

```mermaid
graph LR
    Channel["Animation Channel"]
    SamplerRef["sampler<br/>Index to animation's samplers array"]
    TargetObj["target<br/>Animation Channel Target"]
    
    Channel --> SamplerRef
    Channel --> TargetObj
```

**Sources:** [specification/2.0/schema/animation.channel.schema.json:1-22]()

### Target Properties

The `target` object specifies which node property to animate:

```mermaid
graph TD
    Target["Animation Channel Target"]
    
    NodeIndex["node<br/>Index to nodes array<br/>(optional - extensions may define target)"]
    Path["path<br/>Property name to animate"]
    
    PathTranslation["translation<br/>Node's translation vector (VEC3)"]
    PathRotation["rotation<br/>Node's rotation quaternion (VEC4)<br/>x, y, z, w order"]
    PathScale["scale<br/>Node's scale vector (VEC3)"]
    PathWeights["weights<br/>Morph target weights (SCALAR array)"]
    
    Target --> NodeIndex
    Target --> Path
    
    Path --> PathTranslation
    Path --> PathRotation
    Path --> PathScale
    Path --> PathWeights
```

**Table: Target Path Values**

| Path Value | Animated Property | Expected Output Type | Notes |
|------------|-------------------|---------------------|-------|
| `translation` | Node's `translation` | `VEC3` | X, Y, Z translation in meters |
| `rotation` | Node's `rotation` | `VEC4` | Quaternion as (x, y, z, w) where w is scalar |
| `scale` | Node's `scale` | `VEC3` | X, Y, Z scale factors |
| `weights` | Node's morph target `weights` | `SCALAR` array | Count must match number of morph targets |

**Sources:** [specification/2.0/schema/animation.channel.target.schema.json:1-37](), [specification/2.0/schema/node.schema.json:42-81]()

## Animation Data Flow

The following diagram illustrates how animation data flows from binary buffers through the animation system to modify node properties:

```mermaid
graph TD
    Buffer["Buffer<br/>(binary data storage)"]
    BufferView["BufferView<br/>(byte range)"]
    
    InputAccessor["Input Accessor<br/>(timestamps)<br/>SCALAR, FLOAT<br/>time[n] < time[n+1]"]
    OutputAccessor["Output Accessor<br/>(values)<br/>Type depends on path"]
    
    Sampler["Animation Sampler<br/>interpolation mode"]
    
    Channel["Animation Channel"]
    Target["Channel Target<br/>node + path"]
    
    Node["Node<br/>(node.schema.json)"]
    Translation["translation property"]
    Rotation["rotation property"]
    Scale["scale property"]
    Weights["weights property"]
    
    Buffer --> BufferView
    BufferView --> InputAccessor
    BufferView --> OutputAccessor
    
    InputAccessor --> Sampler
    OutputAccessor --> Sampler
    
    Sampler --> Channel
    Channel --> Target
    
    Target --> Node
    Node --> Translation
    Node --> Rotation
    Node --> Scale
    Node --> Weights
```

**Sources:** [specification/2.0/schema/animation.sampler.schema.json:9-39](), [specification/2.0/schema/animation.channel.target.schema.json:13-31](), [specification/2.0/schema/accessor.schema.json:1-136]()

## Integration with Data Access Pattern

Animation keyframe data uses the three-tier data access pattern described in [Binary Data and Accessors](#2.2):

1. **Buffer**: Contains raw binary keyframe data (timestamps and values)
2. **BufferView**: Defines byte ranges within the buffer for timestamp and value data
3. **Accessor**: Provides typed access with metadata (count, type, componentType)

### Accessor Requirements for Animation Data

**Input Accessor (Timestamps):**
- `type`: Must be `"SCALAR"`
- `componentType`: Must be `5126` (FLOAT)
- `count`: Number of keyframes
- Values: Must satisfy `time[0] >= 0.0` and `time[n + 1] > time[n]`

**Output Accessor (Values):**
- `type`: Depends on target path (VEC3, VEC4, or SCALAR)
- `componentType`: Typically FLOAT (5126), but can use normalized integers
- `count`: Equals input count for LINEAR/STEP, or 3 × input count for CUBICSPLINE
- For CUBICSPLINE: Data stored as [in-tangent, vertex, out-tangent] triplets

**Sources:** [specification/2.0/schema/animation.sampler.schema.json:9-12](), [specification/2.0/schema/accessor.schema.json:62-103]()

## Animation Constraints and Requirements

### Transform Animation Constraints

When a node is targeted for animation (referenced by an `animation.channel.target`):
- Only TRS properties (`translation`, `rotation`, `scale`) **MAY** be present on the node
- The `matrix` property **MUST NOT** be present
- This ensures animations can be applied without decomposing matrices

**Sources:** [specification/2.0/schema/node.schema.json:1-97](), [specification/2.0/Specification.adoc:768]()

### Channel Uniqueness Constraint

Different channels within the same animation **MUST NOT** have the same targets. This means:
- Each (node, path) combination can only be animated by one channel per animation
- Different animations can animate the same (node, path) combination
- The same node can have multiple channels targeting different paths (e.g., one for translation, one for rotation)

**Sources:** [specification/2.0/schema/animation.schema.json:11]()

### Rotation Interpolation

For the `rotation` path with `LINEAR` interpolation:
- Spherical linear interpolation (slerp) **SHOULD** be used to interpolate quaternions
- This ensures smooth rotation transitions without gimbal lock or unnatural motion

**Sources:** [specification/2.0/schema/animation.sampler.schema.json:21]()

## Animation System Example Structure

The following JSON structure illustrates a complete animation that translates a node:

```json
{
  "animations": [
    {
      "name": "SimpleTranslation",
      "channels": [
        {
          "sampler": 0,
          "target": {
            "node": 0,
            "path": "translation"
          }
        }
      ],
      "samplers": [
        {
          "input": 5,
          "output": 6,
          "interpolation": "LINEAR"
        }
      ]
    }
  ],
  "accessors": [
    {
      "bufferView": 0,
      "componentType": 5126,
      "count": 4,
      "type": "SCALAR"
    },
    {
      "bufferView": 1,
      "componentType": 5126,
      "count": 4,
      "type": "VEC3"
    }
  ]
}
```

In this example:
- The animation has one channel targeting node 0's translation property
- The channel uses sampler 0
- Sampler 0 references accessor 5 for timestamps (4 keyframes) and accessor 6 for VEC3 translation values
- LINEAR interpolation is used between keyframes

**Sources:** [specification/2.0/schema/animation.schema.json:1-30](), [specification/2.0/schema/animation.channel.schema.json:1-22](), [specification/2.0/schema/animation.sampler.schema.json:1-44]()

---

# Page: Meshes and Geometry

# Meshes and Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- specification/2.0/Makefile
- specification/2.0/README.md
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css
- specification/2.0/schema/accessor.schema.json
- specification/2.0/schema/accessor.sparse.indices.schema.json
- specification/2.0/schema/accessor.sparse.schema.json
- specification/2.0/schema/accessor.sparse.values.schema.json
- specification/2.0/schema/animation.channel.schema.json
- specification/2.0/schema/animation.channel.target.schema.json
- specification/2.0/schema/animation.sampler.schema.json
- specification/2.0/schema/animation.schema.json
- specification/2.0/schema/bufferView.schema.json
- specification/2.0/schema/camera.schema.json
- specification/2.0/schema/extras.schema.json
- specification/2.0/schema/glTF.schema.json
- specification/2.0/schema/mesh.primitive.schema.json
- specification/2.0/schema/mesh.schema.json
- specification/2.0/schema/node.schema.json
- specification/2.0/schema/sampler.schema.json
- specification/2.0/schema/scene.schema.json
- specification/2.0/schema/skin.schema.json
- specification/2.0/schema/texture.schema.json

</details>



## Purpose and Scope

This page documents the glTF mesh and geometry system, covering how 3D geometry is structured and stored in glTF assets. Topics include mesh and primitive structure, vertex attribute definitions, indexed versus non-indexed geometry, primitive topology modes, morph targets for vertex animation, and skeletal skinning. For information about how binary geometry data is accessed through buffers and accessors, see [Binary Data and Accessors](#2.2). For material properties applied to geometry, see [Material System](#2.3).

## Mesh Structure

A **mesh** in glTF is a collection of **primitives**, where each primitive represents geometry to be rendered. Meshes are defined in the top-level `meshes` array and referenced by nodes in the scene graph.

The `mesh` object contains:
- **`primitives`** (required): Array of primitive objects, each defining renderable geometry
- **`weights`**: Optional array of weights for morph targets, applying to all primitives in the mesh
- **`name`**: Optional identifier for application use
- **`extensions`**, **`extras`**: Standard glTF extension properties

```mermaid
graph TB
    Node["Node<br/>(scene graph)"] --> Mesh["Mesh<br/>primitives array<br/>weights (morph)"]
    Mesh --> Prim1["Primitive 0<br/>Geometry + Material"]
    Mesh --> Prim2["Primitive 1<br/>Geometry + Material"]
    Mesh --> PrimN["Primitive N<br/>Geometry + Material"]
    
    Prim1 --> Attrib1["attributes<br/>POSITION, NORMAL, etc."]
    Prim1 --> Indices1["indices<br/>(optional)"]
    Prim1 --> Material1["material<br/>(optional)"]
    Prim1 --> Mode1["mode<br/>(topology)"]
    Prim1 --> Targets1["targets<br/>(morph targets)"]
```

Sources: [specification/2.0/schema/mesh.schema.json:1-30](), [specification/2.0/schema/node.schema.json:38-40]()

## Mesh Primitives

A **mesh primitive** is the atomic rendering unit in glTF. Each primitive binds geometry data (vertex attributes and optional indices) with a material and defines how vertices are assembled into renderable topology.

### Primitive Properties

The `mesh.primitive` object structure:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `attributes` | object | Yes | Dictionary mapping attribute semantics to accessor indices |
| `indices` | integer | No | Accessor index for vertex indices |
| `material` | integer | No | Material index to apply when rendering |
| `mode` | integer | No | Topology type (default: 4 = TRIANGLES) |
| `targets` | array | No | Array of morph target attribute dictionaries |

```mermaid
graph LR
    Primitive["mesh.primitive"] --> Attributes["attributes<br/>{POSITION: 0, NORMAL: 1}"]
    Primitive --> Indices["indices<br/>accessor index"]
    Primitive --> Material["material<br/>material index"]
    Primitive --> Mode["mode<br/>topology constant"]
    Primitive --> Targets["targets array<br/>morph deltas"]
    
    Attributes --> Accessor0["Accessor 0<br/>(POSITION data)"]
    Attributes --> Accessor1["Accessor 1<br/>(NORMAL data)"]
    Indices --> Accessor2["Accessor 2<br/>(index data)"]
    
    Accessor0 --> BufferView
    Accessor1 --> BufferView
    Accessor2 --> BufferView
    BufferView["BufferView<br/>(byte range)"] --> Buffer["Buffer<br/>(binary data)"]
```

Sources: [specification/2.0/schema/mesh.primitive.schema.json:1-89]()

## Vertex Attributes

Vertex attributes define per-vertex data for mesh primitives. Attributes are specified as a dictionary in `primitive.attributes`, where keys are semantic names and values are accessor indices pointing to the attribute data.

### Standard Attribute Semantics

| Semantic | Accessor Type | Component Type | Description |
|----------|--------------|----------------|-------------|
| `POSITION` | `VEC3` | `FLOAT` | Vertex positions in object space |
| `NORMAL` | `VEC3` | `FLOAT` | Vertex normals (unit vectors) |
| `TANGENT` | `VEC4` | `FLOAT` | Vertex tangents (xyz = tangent, w = handedness) |
| `TEXCOORD_0`, `TEXCOORD_1`, ... | `VEC2` | `FLOAT`, `UNSIGNED_BYTE`, `UNSIGNED_SHORT` | Texture coordinates (UV) |
| `COLOR_0` | `VEC3`, `VEC4` | `FLOAT`, `UNSIGNED_BYTE`, `UNSIGNED_SHORT` | Vertex colors |
| `JOINTS_0`, `JOINTS_1`, ... | `VEC4` | `UNSIGNED_BYTE`, `UNSIGNED_SHORT` | Joint indices for skinning |
| `WEIGHTS_0`, `WEIGHTS_1`, ... | `VEC4` | `FLOAT`, `UNSIGNED_BYTE`, `UNSIGNED_SHORT` | Joint weights for skinning |

### Attribute Requirements

- **`POSITION`** is typically present for all geometry primitives (required for rendering visible meshes)
- **`NORMAL`** is required for proper lighting calculations in PBR materials
- **`TANGENT`** is needed when normal maps are used
- **`TEXCOORD_N`** attributes are required when textures reference them
- **`JOINTS_N`** and **`WEIGHTS_N`** must be present when a mesh is skinned (referenced by a node with a skin)
- Multiple sets of texture coordinates or joint influences use numbered suffixes (`TEXCOORD_0`, `TEXCOORD_1`, etc.)

```mermaid
graph TB
    Primitive["mesh.primitive"] --> AttrDict["attributes object"]
    
    AttrDict --> POS["POSITION: 5"]
    AttrDict --> NORM["NORMAL: 6"]
    AttrDict --> TAN["TANGENT: 7"]
    AttrDict --> TEX0["TEXCOORD_0: 8"]
    AttrDict --> TEX1["TEXCOORD_1: 9"]
    AttrDict --> COL["COLOR_0: 10"]
    AttrDict --> JNT0["JOINTS_0: 11"]
    AttrDict --> WGT0["WEIGHTS_0: 12"]
    
    POS --> Acc5["Accessor 5<br/>type: VEC3<br/>componentType: FLOAT<br/>count: N"]
    NORM --> Acc6["Accessor 6<br/>type: VEC3<br/>componentType: FLOAT<br/>count: N"]
    JNT0 --> Acc11["Accessor 11<br/>type: VEC4<br/>componentType: UNSIGNED_BYTE<br/>count: N"]
```

Sources: [specification/2.0/schema/mesh.primitive.schema.json:9-16](), [specification/2.0/Specification.adoc:174-227]()

## Indexed vs Non-Indexed Geometry

Mesh primitives support both indexed and non-indexed geometry rendering.

### Indexed Geometry

When `primitive.indices` is defined, it references an accessor containing vertex indices. This allows vertices to be reused, reducing memory footprint. The indices accessor must have:
- **`type`**: `SCALAR`
- **`componentType`**: `UNSIGNED_BYTE` (5121), `UNSIGNED_SHORT` (5123), or `UNSIGNED_INT` (5125)

The indices define how vertices are assembled according to the primitive's topology mode. For example, with `mode = TRIANGLES`, every three indices define one triangle.

### Non-Indexed Geometry

When `primitive.indices` is undefined, vertices are processed in linear order from the attribute accessors. This approach is simpler but typically uses more memory since vertices cannot be shared between faces.

```mermaid
graph TB
    subgraph "Indexed Geometry"
        PrimIdx["primitive<br/>indices: 10"] --> IdxAcc["Accessor 10<br/>indices<br/>[0,1,2, 0,2,3]"]
        PrimIdx --> PosIdx["POSITION accessor<br/>4 unique vertices"]
        IdxAcc --> TriIdx["Triangles: [0,1,2] and [0,2,3]<br/>2 triangles, 4 vertices"]
    end
    
    subgraph "Non-Indexed Geometry"
        PrimNon["primitive<br/>indices: undefined"] --> PosNon["POSITION accessor<br/>6 vertices (duplicates)"]
        PosNon --> TriNon["Triangles: [0,1,2] and [3,4,5]<br/>2 triangles, 6 vertices"]
    end
```

Sources: [specification/2.0/schema/mesh.primitive.schema.json:17-21](), [specification/2.0/Specification.adoc:174-200]()

## Primitive Modes (Topology)

The `mode` property defines the primitive topology type, controlling how vertices are assembled for rendering. The value is an integer constant corresponding to WebGL/OpenGL topology enums.

### Topology Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `POINTS` | 0 | Each vertex is a separate point |
| `LINES` | 1 | Every two vertices define a line segment |
| `LINE_LOOP` | 2 | Connected line segments forming a closed loop |
| `LINE_STRIP` | 3 | Connected line segments |
| `TRIANGLES` | 4 | Every three vertices define a triangle (default) |
| `TRIANGLE_STRIP` | 5 | Connected triangles sharing edges |
| `TRIANGLE_FAN` | 6 | Triangles sharing a central vertex |

The default value when `mode` is not specified is **4 (`TRIANGLES`)**, as this is the most common topology for 3D meshes.

```mermaid
graph LR
    Primitive["mesh.primitive<br/>mode property"] --> Points["0: POINTS<br/>Individual points"]
    Primitive --> Lines["1: LINES<br/>Line segments"]
    Primitive --> LineLoop["2: LINE_LOOP<br/>Closed line path"]
    Primitive --> LineStrip["3: LINE_STRIP<br/>Connected lines"]
    Primitive --> Triangles["4: TRIANGLES (default)<br/>Discrete triangles"]
    Primitive --> TriStrip["5: TRIANGLE_STRIP<br/>Strip of triangles"]
    Primitive --> TriFan["6: TRIANGLE_FAN<br/>Fan of triangles"]
```

Sources: [specification/2.0/schema/mesh.primitive.schema.json:27-69]()

## Morph Targets

Morph targets (also called blend shapes) enable vertex animation by defining alternative positions for vertices. Each morph target specifies displacement values for vertex attributes, which are interpolated with weights to produce the final vertex positions.

### Morph Target Structure

The `primitive.targets` array contains morph target objects. Each target is a dictionary mapping attribute semantics to accessor indices containing displacement values:

- **Supported attributes**: `POSITION`, `NORMAL`, `TANGENT`
- Displacements are added to base attribute values
- Weights are specified in `mesh.weights` (mesh-level defaults) or `node.weights` (per-instance overrides)

The number of weights must match the number of targets in the primitive.

### Morph Target Calculation

For a vertex attribute, the final value is:
```
finalValue = baseValue + (weight[0] * target[0].delta) + (weight[1] * target[1].delta) + ...
```

```mermaid
graph TB
    Mesh["mesh<br/>weights: [0.5, 0.3]"] --> Prim["primitive"]
    Node["node<br/>weights: [0.8, 0.2]<br/>(overrides mesh.weights)"] --> Mesh
    
    Prim --> BasePos["attributes<br/>POSITION: accessor 5"]
    Prim --> Targets["targets array"]
    
    Targets --> Target0["Target 0<br/>{POSITION: 10, NORMAL: 11}"]
    Targets --> Target1["Target 1<br/>{POSITION: 12, NORMAL: 13}"]
    
    Target0 --> Delta0["Accessor 10<br/>Position displacements"]
    Target1 --> Delta1["Accessor 12<br/>Position displacements"]
    
    BasePos --> FinalCalc["Final Position =<br/>base + w0*delta0 + w1*delta1"]
    Delta0 --> FinalCalc
    Delta1 --> FinalCalc
    Node --> FinalCalc
```

Sources: [specification/2.0/schema/mesh.primitive.schema.json:71-82](), [specification/2.0/schema/mesh.schema.json:17-23](), [specification/2.0/schema/node.schema.json:74-81]()

## Skinning

Skinning (skeletal animation) deforms mesh geometry based on a hierarchy of joints (bones). The skin object defines the joint structure and how vertices are influenced by joints.

### Skin Object

The `skin` object contains:

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `joints` | integer[] | Yes | Array of node indices used as joints |
| `inverseBindMatrices` | integer | No | Accessor containing 4×4 inverse bind matrices (one per joint) |
| `skeleton` | integer | No | Node index of skeleton root (common ancestor of joints) |

When a node references both a mesh and a skin, all primitives in that mesh **must** contain `JOINTS_N` and `WEIGHTS_N` attributes.

### Skinning Attributes

- **`JOINTS_N`**: Integer indices into the `skin.joints` array (4 influences per vertex set)
- **`WEIGHTS_N`**: Floating-point weights for each joint (must sum to 1.0 when normalized)
- Multiple sets (`JOINTS_0`/`WEIGHTS_0`, `JOINTS_1`/`WEIGHTS_1`, etc.) support more than 4 influences per vertex

### Linear Blend Skinning Algorithm

For each vertex, the skinned position is computed as:
```
skinnedPosition = Σ(weight[i] * jointMatrix[joint[i]] * inverseBindMatrix[joint[i]] * position)
```

Where:
- `jointMatrix[i]` = global transform of joint node i
- `inverseBindMatrix[i]` = transforms from mesh space to joint's local space
- `weight[i]` and `joint[i]` are per-vertex attributes

```mermaid
graph TB
    Node["node<br/>mesh: 0<br/>skin: 0"] --> Mesh["mesh 0"]
    Node --> Skin["skin 0"]
    
    Mesh --> Prim["primitive<br/>attributes"]
    Prim --> Joints["JOINTS_0: accessor 5<br/>[0,1,2,3] per vertex"]
    Prim --> Weights["WEIGHTS_0: accessor 6<br/>[w0,w1,w2,w3] per vertex"]
    
    Skin --> JointsArray["joints: [10, 11, 12, 13]<br/>(node indices)"]
    Skin --> InvBind["inverseBindMatrices: accessor 7<br/>4×4 matrices"]
    Skin --> Skeleton["skeleton: 10<br/>(root joint node)"]
    
    JointsArray --> Joint0["Node 10<br/>Joint/Bone 0<br/>global transform"]
    JointsArray --> Joint1["Node 11<br/>Joint/Bone 1<br/>global transform"]
    JointsArray --> Joint2["Node 12<br/>Joint/Bone 2<br/>global transform"]
    JointsArray --> Joint3["Node 13<br/>Joint/Bone 3<br/>global transform"]
    
    Joint0 --> Calc["Vertex Skinning:<br/>Σ weight[i] × jointTransform[i] × invBind[i] × vertex"]
    Joint1 --> Calc
    Joint2 --> Calc
    Joint3 --> Calc
    InvBind --> Calc
    Weights --> Calc
    Joints --> Calc
```

Sources: [specification/2.0/schema/skin.schema.json:1-34](), [specification/2.0/schema/node.schema.json:22-26](), [specification/2.0/Specification.adoc:177-178](), [specification/2.0/Specification.adoc:213-214]()

### Skinning Requirements

- When a node has a `skin` property, it **must** also have a `mesh` property
- All primitives in the skinned mesh **must** contain `JOINTS_0` and `WEIGHTS_0` attributes
- All joints in `skin.joints` **must** be nodes within the same scene
- The `skeleton` node (if specified) must be the closest common ancestor of all joints or a parent thereof
- Inverse bind matrices accessor must have `count` ≥ number of joints
- When `inverseBindMatrices` is undefined, 4×4 identity matrices are assumed

```mermaid
graph TB
    Scene["Scene"] --> Root["Root Node"]
    Root --> Skeleton["Skeleton Node<br/>(skin.skeleton)"]
    
    Skeleton --> Joint0["Joint 0 Node<br/>skin.joints[0]"]
    Skeleton --> Joint1["Joint 1 Node<br/>skin.joints[1]"]
    Joint1 --> Joint2["Joint 2 Node<br/>skin.joints[2]"]
    Joint1 --> Joint3["Joint 3 Node<br/>skin.joints[3]"]
    
    Root --> MeshNode["Mesh Node<br/>mesh: X<br/>skin: Y"]
    
    MeshNode -.references.-> SkinDef["Skin Definition<br/>joints: [J0, J1, J2, J3]<br/>inverseBindMatrices: acc<br/>skeleton: Skeleton Node"]
    
    SkinDef -.joints reference.-> Joint0
    SkinDef -.joints reference.-> Joint1
    SkinDef -.joints reference.-> Joint2
    SkinDef -.joints reference.-> Joint3
```

Sources: [specification/2.0/schema/skin.schema.json:9-27](), [specification/2.0/schema/node.schema.json:22-26,86-88]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Archived/KHR_materials_pbrSpecularGlossiness/README.md
- extensions/2.0/Archived/KHR_techniques_webgl/README.md
- extensions/2.0/Khronos/KHR_materials_anisotropy/README.md
- extensions/2.0/Khronos/KHR_materials_clearcoat/README.md
- extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md
- extensions/2.0/Khronos/KHR_materials_ior/README.md
- extensions/2.0/Khronos/KHR_materials_iridescence/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/figures/cushion.png
- extensions/2.0/Khronos/KHR_materials_specular/README.md
- extensions/2.0/Khronos/KHR_materials_transmission/README.md
- extensions/2.0/Khronos/KHR_materials_unlit/README.md
- extensions/2.0/Khronos/KHR_materials_volume/README.md
- extensions/2.0/Vendor/ADOBE_materials_clearcoat_specular/README.md
- extensions/2.0/Vendor/ADOBE_materials_thin_transparency/README.md
- extensions/2.0/Vendor/GRIFFEL_bim_data/README.md
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/GRIFFEL_bim_data.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/glTF.GRIFFEL_bim_data.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/node.GRIFFEL_bim_data.schema.json
- extensions/Prefixes.md
- extensions/README.md
- extensions/Template.md

</details>



## Purpose and Scope

The glTF extension system provides a standardized mechanism for enhancing the core glTF 2.0 specification with additional capabilities while maintaining backward compatibility. Extensions can introduce new properties, data formats, parameter semantics, and rendering techniques without modifying the base specification.

This document covers the extension architecture, prefix system, integration patterns, and development lifecycle. For specific material extension implementations, see [Material Extensions](#3.2). For texture and compression extensions, see [Texture and Compression Extensions](#3.3). For extension development guidance, see [Extension Development](#3.1).

Sources: [extensions/README.md:1-208]()

---

## Extension Architecture

### Core Integration Mechanism

Every glTF object that inherits from `glTFProperty` includes an optional `extensions` property, allowing extensions to attach custom data to any part of a glTF asset. This design enables extensions to modify geometry, materials, animations, textures, and the asset root itself.

```mermaid
graph TB
    glTFProperty["glTFProperty<br/>(base schema)"]
    extensions["extensions object<br/>(extension-specific data)"]
    extras["extras object<br/>(application-specific)"]
    
    glTFProperty --> extensions
    glTFProperty --> extras
    
    Material["Material"]
    Node["Node"]
    Texture["Texture"]
    Mesh["Mesh"]
    Root["glTF Root"]
    
    Material -.inherits.-> glTFProperty
    Node -.inherits.-> glTFProperty
    Texture -.inherits.-> glTFProperty
    Mesh -.inherits.-> glTFProperty
    Root -.inherits.-> glTFProperty
    
    KHR_mat_trans["KHR_materials_transmission"]
    KHR_lights["KHR_lights_punctual"]
    VENDOR_ext["VENDOR_custom_data"]
    
    extensions --> KHR_mat_trans
    extensions --> KHR_lights
    extensions --> VENDOR_ext
```

Extensions cannot remove or redefine existing glTF properties—they can only add new capabilities through the `extensions` property.

Sources: [extensions/README.md:134-139]()

### Discovery Arrays

The glTF root object contains two arrays for extension discovery:

| Array | Purpose | Required |
|-------|---------|----------|
| `extensionsUsed` | Lists all extensions present in the asset | When any extension is used |
| `extensionsRequired` | Lists extensions that must be supported to load the asset | When critical functionality depends on extension |

```json
{
  "extensionsUsed": [
    "KHR_draco_mesh_compression",
    "KHR_materials_transmission"
  ],
  "extensionsRequired": [
    "KHR_draco_mesh_compression"
  ]
}
```

Sources: [extensions/README.md:160-173]()

---

## Prefix System and Namespacing

### Three-Tier Prefix Hierarchy

```mermaid
graph TB
    subgraph Prefix_System["Prefix Namespace System"]
        KHR["KHR_*<br/>Khronos Ratified<br/>IP framework coverage"]
        EXT["EXT_*<br/>Multi-vendor<br/>2+ implementations"]
        VENDOR["VENDOR_*<br/>Single vendor<br/>70+ registered"]
    end
    
    subgraph Registration["Registration Process"]
        Request["GitHub Issue<br/>Prefix request"]
        Prefixes_md["Prefixes.md<br/>Registry file"]
        
        Request --> Prefixes_md
    end
    
    subgraph Examples["Example Prefixes"]
        ADOBE["ADOBE_*"]
        GOOGLE["GOOGLE_*"]
        MSFT["MSFT_*"]
        GRIFFEL["GRIFFEL_*"]
        CESIUM["CESIUM_*"]
    end
    
    VENDOR --> Examples
    Prefixes_md -.maintains.-> VENDOR
    
    style KHR fill:#f9f9f9
    style EXT fill:#f9f9f9
    style VENDOR fill:#f9f9f9
```

### Prefix Types

**KHR Prefix** (`KHR_*`): Reserved for Khronos Group ratified or intended-to-be-ratified extensions. These extensions are covered by the Khronos IP framework and undergo formal ratification by the Khronos Board of Promoters.

**EXT Prefix** (`EXT_*`): Used for multi-vendor extensions implemented by multiple parties. Most EXT extensions are not covered by Khronos IP framework, with exceptions for ratified extensions like `EXT_meshopt_compression`.

**Vendor Prefixes**: Single-vendor extensions use registered prefixes (e.g., `ADOBE_`, `GOOGLE_`, `MSFT_`). Over 70 vendor prefixes are registered in [extensions/Prefixes.md]().

Sources: [extensions/Prefixes.md:8-13](), [extensions/README.md:10-36](), [extensions/README.md:80-90]()

### Prefix Registration

To register a vendor prefix:

1. Submit a GitHub issue to `https://github.com/KhronosGroup/glTF/issues/new`
2. Include:
   - Requested prefix name (uppercase)
   - Vendor/organization name
   - Contact URL and/or email
3. Maintainers assign the `extension` label
4. Upon approval, prefix is added to `Prefixes.md`

Sources: [extensions/Prefixes.md:13](), [extensions/README.md:116-121]()

---

## Extension Integration Pattern

### Object-Level Extension Attachment

Extensions attach to glTF objects through the `extensions` property. The property name within `extensions` matches the extension identifier:

```json
{
  "materials": [{
    "name": "glass_material",
    "pbrMetallicRoughness": {
      "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
      "roughness": 0.0
    },
    "extensions": {
      "KHR_materials_transmission": {
        "transmissionFactor": 0.9
      },
      "KHR_materials_volume": {
        "thicknessFactor": 0.5,
        "attenuationDistance": 0.01,
        "attenuationColor": [0.9, 0.9, 0.9]
      }
    }
  }]
}
```

### Root-Level Extension Data

Extensions can define asset-wide data at the root level:

```json
{
  "extensionsUsed": ["KHR_lights_punctual"],
  "extensions": {
    "KHR_lights_punctual": {
      "lights": [
        {
          "type": "directional",
          "color": [1.0, 1.0, 1.0],
          "intensity": 1.0
        }
      ]
    }
  },
  "nodes": [
    {
      "extensions": {
        "KHR_lights_punctual": {
          "light": 0
        }
      }
    }
  ]
}
```

Sources: [extensions/README.md:141-157]()

---

## Extension Categories

```mermaid
graph LR
    subgraph Material_Extensions["Material Extensions"]
        IOR["KHR_materials_ior"]
        TRANS["KHR_materials_transmission"]
        VOL["KHR_materials_volume"]
        SPEC["KHR_materials_specular"]
        ANISO["KHR_materials_anisotropy"]
        IRID["KHR_materials_iridescence"]
        SHEEN["KHR_materials_sheen"]
        CLEAR["KHR_materials_clearcoat"]
        UNLIT["KHR_materials_unlit"]
        EMIS["KHR_materials_emissive_strength"]
    end
    
    subgraph Texture_Compression["Texture & Compression"]
        DRACO["KHR_draco_mesh_compression"]
        BASISU["KHR_texture_basisu"]
        TEX_TRANS["KHR_texture_transform"]
        MESHOPT["EXT_meshopt_compression"]
        WEBP["EXT_texture_webp"]
    end
    
    subgraph Metadata["Metadata Extensions"]
        XMP["KHR_xmp_json_ld"]
        BIM["GRIFFEL_bim_data"]
    end
    
    subgraph Rendering_Features["Rendering & Features"]
        LIGHTS["KHR_lights_punctual"]
        VARIANTS["KHR_materials_variants"]
        INSTANCING["EXT_mesh_gpu_instancing"]
    end
```

### Ratified Khronos Extensions

| Extension | Category | Purpose |
|-----------|----------|---------|
| `KHR_materials_transmission` | Material | Thin-surface optical transparency |
| `KHR_materials_volume` | Material | Volumetric refraction and absorption |
| `KHR_materials_ior` | Material | Index of refraction control |
| `KHR_materials_specular` | Material | Dielectric F0 reflectance control |
| `KHR_materials_clearcoat` | Material | Clear coating layer |
| `KHR_materials_sheen` | Material | Fabric/velvet appearance |
| `KHR_draco_mesh_compression` | Compression | Geometry compression |
| `KHR_texture_basisu` | Texture | Basis Universal texture format |
| `KHR_lights_punctual` | Lighting | Point, spot, directional lights |
| `KHR_xmp_json_ld` | Metadata | XMP metadata with JSON-LD |

Sources: [extensions/README.md:10-33]()

### Multi-Vendor Extensions

| Extension | Purpose |
|-----------|---------|
| `EXT_meshopt_compression` | Buffer compression via meshoptimizer |
| `EXT_texture_webp` | WebP image format support |
| `EXT_mesh_gpu_instancing` | GPU instancing for repeated geometry |

Sources: [extensions/README.md:31-33](), [extensions/README.md:84-86]()

### Vendor Extensions

Vendor extensions address specialized use cases:
- `ADOBE_materials_clearcoat_specular`: Clearcoat IOR and F0 control
- `GRIFFEL_bim_data`: Building Information Model metadata
- `MSFT_lod`: Level-of-detail selection
- `NV_materials_mdl`: NVIDIA Material Definition Language

Sources: [extensions/README.md:88-115]()

---

## Material Extension Dependencies

Material extensions form a complex dependency graph where certain extensions modify or require others:

```mermaid
graph TB
    BASE["pbrMetallicRoughness<br/>(core material)"]
    
    subgraph Foundation["Foundation Extensions"]
        IOR["KHR_materials_ior<br/>Modifies F0 calculation"]
        UNLIT["KHR_materials_unlit<br/>Disables PBR"]
        EMIS_STR["KHR_materials_emissive_strength<br/>Amplifies emission"]
    end
    
    subgraph Transmission_Path["Transmission & Volume"]
        TRANS["KHR_materials_transmission<br/>Surface transparency"]
        VOL["KHR_materials_volume<br/>Volumetric effects"]
    end
    
    subgraph Specular_Mods["Specular Modifications"]
        SPEC["KHR_materials_specular<br/>F0 color control"]
        ANISO["KHR_materials_anisotropy<br/>Directional roughness"]
        IRID["KHR_materials_iridescence<br/>Thin-film interference"]
    end
    
    subgraph Layers["Layered Effects"]
        SHEEN["KHR_materials_sheen<br/>Fabric layer"]
        CLEAR["KHR_materials_clearcoat<br/>Top coating"]
    end
    
    BASE --> IOR
    BASE --> UNLIT
    BASE --> TRANS
    BASE --> SPEC
    BASE --> SHEEN
    
    IOR -.modifies.-> SPEC
    IOR -.affects.-> TRANS
    IOR -.controls.-> VOL
    IOR -.affects.-> IRID
    
    TRANS -.required_by.-> VOL
    SPEC -.modifies.-> TRANS
    
    SHEEN --> CLEAR
    
    UNLIT -.excludes.-> SPEC
    UNLIT -.excludes.-> TRANS
    UNLIT -.excludes.-> CLEAR
```

### Foundation Extensions

**`KHR_materials_ior`**: Sets the index of refraction, replacing the default 1.5. Affects F0 calculation for specular reflection and refraction angles for transmission. Range: ≥1.0 (special case: 0 for specular-glossiness compatibility).

**`KHR_materials_unlit`**: Disables all PBR calculations. Material displays only `baseColor` without lighting. Mutually exclusive with most other material extensions.

**`KHR_materials_emissive_strength`**: Multiplier for emissive values beyond the [0,1] range. Enables HDR emission effects.

Sources: [extensions/2.0/Khronos/KHR_materials_ior/README.md:48-96](), [extensions/2.0/Khronos/KHR_materials_unlit/README.md:29-60](), [extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md:42-55]()

### Transmission and Volume

**`KHR_materials_transmission`**: Enables light transmission through surfaces using a microfacet BTDF. The `transmissionFactor` and `transmissionTexture` control what percentage of non-reflected light is transmitted vs. diffusely scattered.

**`KHR_materials_volume`**: Requires `KHR_materials_transmission`. Adds volumetric properties:
- `thicknessFactor` / `thicknessTexture`: Volume thickness in mesh coordinate space
- `attenuationDistance` / `attenuationColor`: Beer's law absorption parameters

Sources: [extensions/2.0/Khronos/KHR_materials_transmission/README.md:54-89](), [extensions/2.0/Khronos/KHR_materials_volume/README.md:39-41](), [extensions/2.0/Khronos/KHR_materials_volume/README.md:106-115]()

### Specular Modifications

**`KHR_materials_specular`**: Controls F0 reflectance via `specularFactor` and `specularColorFactor`. Interacts with IOR:
```
dielectric_f0 = ((ior - 1)/(ior + 1))^2 * specularColor * specular
```

**`KHR_materials_anisotropy`**: Directional roughness for brushed metal effects. Requires tangent space (`NORMAL` and `TANGENT` attributes).

**`KHR_materials_iridescence`**: Wavelength-dependent Fresnel from thin-film interference. Uses `iridescenceIor`, `iridescenceThicknessMinimum/Maximum`.

Sources: [extensions/2.0/Khronos/KHR_materials_specular/README.md:52-77](), [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:37-69](), [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:38-55]()

### Layered Effects

Material extensions layer from bottom to top: **base → sheen → clearcoat**

**`KHR_materials_sheen`**: Velvet-like micro-fiber scattering layer. Uses albedo-scaling technique to conserve energy:
```
sheen_material = sheenColor * sheen_brdf + material * sheen_albedo_scaling
```

**`KHR_materials_clearcoat`**: Top coating layer with independent roughness and normal map. Uses `fresnel_coat` function for layering:
```
coated_material = fresnel_coat(
  normal = clearcoatNormal,
  ior = 1.5,
  weight = clearcoat,
  base = material,
  layer = clearcoat_brdf)
```

Sources: [extensions/2.0/Khronos/KHR_materials_sheen/README.md:60-78](), [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:58-105]()

---

## Extension Development Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Proposal
    Proposal --> PrefixRegistration: Request vendor prefix
    PrefixRegistration --> InitialDraft: Register in Prefixes.md
    InitialDraft --> ReviewDraft: Schema + README complete
    ReviewDraft --> ReleaseCandidate: Multiple implementations<br/>+ validator support
    ReleaseCandidate --> Ratified: Khronos vote (KHR/EXT)
    ReleaseCandidate --> Stable: Production use (Vendor)
    Ratified --> [*]
    Stable --> [*]
    
    note right of Proposal
        Template.md structure:
        - Contributors
        - Status
        - Dependencies
        - Overview
        - Schema Updates
        - Known Implementations
    end note
    
    note right of InitialDraft
        Requirements:
        - JSON schema inheriting
          from glTFProperty
        - Specification README
        - Add to extensions/README.md
    end note
    
    note right of ReviewDraft
        Criteria:
        - Well-formed spec
        - JSON schema complete
        - Test assets created
        - 1+ third-party impl.
    end note
```

### Extension Template Structure

New extensions follow [extensions/Template.md]():

| Section | Required | Description |
|---------|----------|-------------|
| Title | Yes | Extension name (PREFIX_feature_name) |
| Contributors | Yes | Authors with affiliations and contacts |
| Status | Yes | Draft / Review Draft / Release Candidate / Ratified / Stable |
| Dependencies | Yes | glTF version and required extensions |
| Overview | Yes | Use cases and high-level functionality |
| glTF Schema Updates | Yes | Property definitions and integration |
| JSON Schema | Yes | Links to schema files |
| Known Implementations | Optional | Tools supporting the extension |
| Resources | Optional | References and examples |

Sources: [extensions/Template.md:1-39](), [extensions/README.md:66-74]()

### Schema Requirements

Extensions adding properties to glTF objects must:

1. **Inherit from base schemas**:
   - Root-level extensions: inherit from `glTFChildOfRootProperty.schema.json`
   - Other extensions: inherit from `glTFProperty.schema.json`

2. **Allow additional properties**: Follow glTF 2.0 convention for extensibility

3. **State geometry requirements**: If extension prevents proper geometry loading without support, must be declared in `extensionsRequired`

Example schema structure:
```json
{
  "$schema": "http://json-schema.org/draft-04/schema",
  "title": "KHR_materials_transmission",
  "type": "object",
  "allOf": [ { "$ref": "glTFProperty.schema.json" } ],
  "properties": {
    "transmissionFactor": {
      "type": "number",
      "minimum": 0.0,
      "maximum": 1.0,
      "default": 0.0
    },
    "transmissionTexture": {
      "$ref": "textureInfo.schema.json"
    }
  }
}
```

Sources: [extensions/README.md:176-182]()

### Naming Conventions

1. **Prefix format**: `PREFIX_scope_feature` (uppercase prefix, lowercase snake_case)
2. **Scope**: Existing glTF concept (mesh, texture, material)—use singular form
3. **Feature**: Functionality being added

Examples:
- `KHR_materials_transmission` (correct)
- `KHR_material_transmission` (incorrect: should be singular)
- `KHR_MaterialTransmission` (incorrect: should be snake_case)

Sources: [extensions/README.md:184-191]()

---

## Extension Discovery and Requirements

### When to Use `extensionsRequired`

Extensions **must** be listed in `extensionsRequired` if a typical loader would fail without support:

| Extension Type | Required? | Rationale |
|----------------|-----------|-----------|
| Mesh compression (Draco, meshopt) | Yes | No fallback geometry available |
| Texture formats (KTX2, WebP) without fallback | Yes | No alternative texture provided |
| Material extensions | No | Core material provides fallback rendering |
| Metadata extensions | No | Non-critical to visual output |

```json
{
  "extensionsUsed": [
    "KHR_draco_mesh_compression",
    "KHR_materials_transmission",
    "KHR_xmp_json_ld"
  ],
  "extensionsRequired": [
    "KHR_draco_mesh_compression"
  ]
}
```

In this example:
- `KHR_draco_mesh_compression`: Required (geometry data is compressed)
- `KHR_materials_transmission`: Optional (core PBR material serves as fallback)
- `KHR_xmp_json_ld`: Optional (metadata is non-critical)

Sources: [extensions/README.md:160-173]()

### Fallback Behavior

**Material Extensions**: Core glTF PBR provides automatic fallback. For best compatibility:
- Set `metallicFactor` to 0.0
- Set `roughnessFactor` > 0.5
- Omit `metallicRoughnessTexture`, `occlusionTexture`, `normalTexture` when not needed

**Texture Extensions**: Provide fallback textures in core formats (PNG, JPEG):
```json
{
  "textures": [{
    "source": 0,
    "extensions": {
      "KHR_texture_basisu": {
        "source": 1
      }
    }
  }],
  "images": [
    { "uri": "texture_fallback.png" },
    { "uri": "texture.ktx2" }
  ]
}
```

Sources: [extensions/README.md:158-159]()

### Extensions vs. Extras

The `extras` property provides an alternative to extensions for application-specific data:

| Feature | `extensions` | `extras` |
|---------|--------------|----------|
| Purpose | Standardized enhancements | Application-specific data |
| Namespace | Prefixed, registered | No prefix requirement |
| Schema | Must provide JSON schema | No schema requirement |
| Discovery | Listed in `extensionsUsed` | No discovery mechanism |
| Use case | Widely-adopted features | Niche/internal tooling |

```json
{
  "asset": {
    "version": "2.0",
    "extras": {
      "guid": "9abb92a3-39cf-4986-a758-c43d4bb4ab58",
      "internal_revision": 42
    }
  }
}
```

Sources: [extensions/README.md:192-207]()

---

## Summary

The glTF extension system provides:

1. **Flexible integration**: Extensions attach to any glTF object via the `extensions` property
2. **Namespace management**: Three-tier prefix system (KHR, EXT, Vendor) with registration process
3. **Backward compatibility**: `extensionsUsed`/`extensionsRequired` enable graceful degradation
4. **Rich material model**: Material extensions build on core PBR with complex dependencies
5. **Standardized development**: Template-driven process with clear lifecycle stages

Extensions enable glTF to evolve without breaking existing implementations, supporting use cases from real-time rendering to photorealistic path tracing.

Sources: [extensions/README.md:130-208]()

---

# Page: Extension Development

# Extension Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Archived/KHR_materials_pbrSpecularGlossiness/README.md
- extensions/2.0/Archived/KHR_techniques_webgl/README.md
- extensions/2.0/Khronos/KHR_materials_anisotropy/README.md
- extensions/2.0/Khronos/KHR_materials_clearcoat/README.md
- extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md
- extensions/2.0/Khronos/KHR_materials_ior/README.md
- extensions/2.0/Khronos/KHR_materials_iridescence/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/figures/cushion.png
- extensions/2.0/Khronos/KHR_materials_specular/README.md
- extensions/2.0/Khronos/KHR_materials_transmission/README.md
- extensions/2.0/Khronos/KHR_materials_unlit/README.md
- extensions/2.0/Khronos/KHR_materials_volume/README.md
- extensions/2.0/Vendor/ADOBE_materials_clearcoat_specular/README.md
- extensions/2.0/Vendor/ADOBE_materials_thin_transparency/README.md
- extensions/2.0/Vendor/GRIFFEL_bim_data/README.md
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/GRIFFEL_bim_data.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/glTF.GRIFFEL_bim_data.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/node.GRIFFEL_bim_data.schema.json
- extensions/Prefixes.md
- extensions/README.md
- extensions/Template.md

</details>



This document provides comprehensive guidelines and processes for creating new glTF extensions. It covers the extension development lifecycle, naming conventions, structure requirements, and best practices. For information about the general extension system and using existing extensions in your implementation, see [Extension System](#3).

## Types of Extensions

Extensions in glTF are categorized based on their scope, adoption, and intellectual property status:

```mermaid
flowchart TD
    subgraph "Extension Types"
        KHR["Khronos Extensions (KHR_*)"]
        EXT["Multi-Vendor Extensions (EXT_*)"]
        VENDOR["Vendor Extensions (VENDOR_*)"]
    end
    
    KHR --> KHR_STATUS["Ratified by Khronos Group\nCovered by Khronos IP Framework"]
    EXT --> EXT_STATUS["Implemented by multiple vendors\nNot covered by Khronos IP Framework*"]
    VENDOR --> VENDOR_STATUS["Specific to one vendor\nNot covered by Khronos IP Framework"]
    
    KHR_STATUS -.-> NOTE["*Some EXT extensions have been\nratified and are covered by\nthe Khronos IP Framework"]
```

Sources: [extensions/README.md:34-36](), [extensions/README.md:80-90]()

### Khronos Extensions (KHR_*)

These extensions are ratified by the Khronos Group and covered by the Khronos IP framework. Examples include `KHR_materials_volume` and `KHR_texture_transform`. Khronos extensions represent features that may eventually be incorporated into the core specification.

### Multi-Vendor Extensions (EXT_*)

These extensions are implemented by more than one vendor but not necessarily ratified by Khronos. Examples include `EXT_mesh_gpu_instancing` and `EXT_meshopt_compression`. A few EXT extensions have later been ratified and are covered by the Khronos IP framework.

### Vendor Extensions

These extensions are specific to a single vendor and use that vendor's registered prefix. They allow for experimental features or vendor-specific functionality. Examples include `MSFT_texture_dds` and `ADOBE_materials_thin_transparency`.

Sources: [extensions/README.md:8-34](), [extensions/README.md:80-115]()

## Extension Development Process

The process for developing a Khronos extension typically follows these stages:

```mermaid
flowchart LR
    subgraph "Development Stages"
        P["Proposal"] --> ID["Initial Draft"] 
        ID --> RD["Review Draft"] 
        RD --> RC["Release Candidate"] 
        RC --> R["Ratified"]
    end
    
    subgraph "Deliverables"
        P1["Proposal document\nFocus on motivation"] 
        ID1["Early draft specification\nDirectional feedback"] 
        RD1["Well-formed specification\nJSON schema\nTest assets\nThird-party implementation"] 
        RC1["Stable specification\nSample viewer support\nValidator support\nPublic review period"]
        R1["Final ratified specification\nadded to main glTF spec"]
    end
    
    P --- P1
    ID --- ID1
    RD --- RD1
    RC --- RC1
    R --- R1
```

Sources: [extensions/README.md:66-74]()

1. **Proposal**: Start with a proposal document focusing on motivation and requirements rather than detailed specifications.

2. **Initial Draft**: Develop an early draft specification that outlines the basic functionality.

3. **Review Draft**: Create a well-formed draft with JSON schema and initial test assets. At least one third-party implementation should be available.

4. **Release Candidate**: Prepare a stable specification integrated with the Khronos Sample Viewer and Asset Validator.

5. **Ratification**: After a final review period, the extension is submitted for ratification by the Khronos board.

For vendor and multi-vendor extensions, the process is typically less formal, but following similar steps is recommended for quality and adoption.

Sources: [extensions/README.md:42-77]()

## Extension Prefixes and Naming

### Extension Prefixes

Extensions use prefixes to indicate their origin and status:

- `KHR` - Ratified or intended-to-be-ratified by Khronos Group
- `EXT` - Extensions proposed by multiple vendors
- Vendor-specific prefixes - Reserved for individual companies

To request a vendor prefix, submit a GitHub issue to the glTF repository with:
- The requested prefix
- The company/project name
- Contact information (URL or email)

The current list of registered prefixes is maintained in the Prefixes.md file.

Sources: [extensions/Prefixes.md:8-13](), [extensions/README.md:116-121]()

### Naming Conventions

Extension names should follow these conventions:

1. Begin with an UPPERCASE prefix followed by an underscore (e.g., `KHR_`, `EXT_`, `VENDOR_`)
2. Use lowercase snake-case for the remainder of the name (e.g., `materials_unlit`)
3. Structure as `<PREFIX>_<scope>_<feature>`, where:
   - `<scope>` is an existing glTF concept (e.g., materials, mesh, texture)
   - `<feature>` describes the functionality being added
4. Use singular for scope names (e.g., mesh, texture) except where it would be inconsistent with existing extensions

Examples of well-formed extension names:
- `KHR_materials_clearcoat`
- `EXT_mesh_gpu_instancing`
- `MSFT_texture_dds`

Sources: [extensions/README.md:183-191]()

## Extension Structure and Content

When creating a new extension, use the extension template as a starting point. An extension specification typically includes:

```mermaid
graph TD
    E["Extension Structure"] --> M["Metadata"]
    M --> N["Name"]
    M --> C["Contributors"]
    M --> S["Status"]
    M --> D["Dependencies"]
    M --> E2["Exclusions"]
    
    E --> CO["Content"]
    CO --> O["Overview"]
    CO --> GSU["glTF Schema Updates"]
    CO --> JS["JSON Schema"]
    CO --> KI["Known Implementations"]
    CO --> R["Resources"]
```

Sources: [extensions/Template.md:1-38]()

### Required Components

1. **Name**: The extension's unique identifier following the naming conventions
2. **Contributors**: List of individuals who contributed to the extension
3. **Status**: Current status (Draft, Complete, Ratified, etc.)
4. **Dependencies**: Any dependencies on other extensions or specific glTF versions
5. **Overview**: A clear explanation of what the extension does and why it's needed
6. **glTF Schema Updates**: Details on how the extension modifies the glTF schema
7. **JSON Schema**: Formal schema definitions for the extension

### Optional Components

1. **Exclusions**: Specifications of which extensions cannot be used with this one
2. **Implementation Notes**: Guidance for implementing the extension
3. **Known Implementations**: List of existing implementations
4. **Resources**: Additional documentation, references, or examples

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:45-47](), [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:30-34]()

## Extension Mechanics

Extensions extend the base glTF model by adding new properties to existing objects through the `extensions` property.

```mermaid
flowchart TD
    subgraph "Extension Integration"
        G["glTF Root"] --> EU["extensionsUsed: ['KHR_extension_name']"]
        G --> ER["extensionsRequired: ['KHR_extension_name']"]
        
        G --> O["Objects (materials, meshes, etc.)"]
        O --> EP["extensions: {'KHR_extension_name': {...}}"]
        
        subgraph "Example Extension Usage"
            MAT["material"] --> MEXT["extensions"]
            MEXT --> KHR_MAT["KHR_materials_volume: {
                thicknessFactor: 1.0,
                attenuationDistance: 0.006
            }"]
        end
    end
```

Sources: [extensions/README.md:134-158]()

### extensionsUsed and extensionsRequired

All extensions used in a model must be listed in the top-level `extensionsUsed` array. Extensions that are required for proper loading should also be listed in `extensionsRequired`:

```json
{
  "extensionsUsed": [
    "KHR_materials_volume", "EXT_mesh_gpu_instancing"
  ],
  "extensionsRequired": [
    "KHR_materials_volume"
  ]
}
```

This allows engines to quickly determine if they support all necessary extensions without inspecting each object.

An extension is considered required if a typical glTF loader would fail to load the asset without support for that extension. For example, mesh compression extensions must be listed as required unless an uncompressed fallback mesh is provided.

Sources: [extensions/README.md:160-173]()

### Extension Properties

Extensions can add new properties to any glTF object through its `extensions` object:

```json
{
  "materials": [{
    "name": "volumetric_material",
    "extensions": {
      "KHR_materials_volume": {
        "thicknessFactor": 1.0,
        "attenuationDistance": 0.006,
        "attenuationColor": [ 0.5, 0.5, 0.5 ]
      }
    }
  }]
}
```

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:92-104]()

If the extension adds a new top-level array (by extending the root glTF object), its elements should inherit all properties of `glTFChildOfRootProperty.schema.json`. Other objects introduced by the extension should inherit all properties of `glTFProperty.schema.json`. By glTF 2.0 conventions, schemas should allow additional properties.

Sources: [extensions/README.md:177-181]()

## Schema Definition

One of the most important parts of creating an extension is defining its JSON schema. This formally describes the structure and constraints of the extension's properties.

### Schema Files

Each extension should include at least one schema file, named according to the extension's scope:

- `material.<extension name>.schema.json` for material extensions
- `node.<extension name>.schema.json` for node extensions
- etc.

The schema file defines the properties, types, and constraints for the extension.

### Example Schema Structure

Here's a simplified example of a schema structure for a material extension:

```json
{
  "$schema": "http://json-schema.org/draft-04/schema",
  "title": "KHR_extension_name schema",
  "type": "object",
  "description": "Extension description",
  "properties": {
    "propertyName": {
      "type": "number",
      "description": "Property description",
      "minimum": 0.0,
      "maximum": 1.0,
      "default": 0.0
    },
    "textureProperty": {
      "allOf": [ { "$ref": "glTF.schema.json#/definitions/textureInfo" } ],
      "description": "Texture property description"
    }
  },
  "additionalProperties": false
}
```

Sources: [extensions/2.0/Khronos/KHR_materials_volume/schema/material.KHR_materials_volume.schema.json]()

## Best Practices

### Extension Development

1. **Focus on a single feature**: Keep extensions focused on a specific functionality rather than bundling multiple features.

2. **Provide fallbacks**: When possible, design extensions with fallback behavior for clients that don't support them.

3. **Test across implementations**: Validate extensions across multiple engines to ensure consistent behavior.

4. **Carefully consider required vs. optional**: Only mark extensions as required if a typical glTF loader would fail without them (e.g., mesh compression extensions).

5. **Document clearly**: Provide thorough documentation with examples to help implementers.

### Extension Object Design

1. **Follow schema patterns**: Follow the existing glTF schema patterns for consistency.

2. **Use clear property names**: Choose clear, descriptive property names.

3. **Use appropriate data types**: Follow glTF conventions for property types.

4. **Minimize dependencies**: Avoid unnecessary dependencies on other extensions.

5. **Consider performance**: Design extensions with performance in mind, especially for resource-constrained platforms.

6. **Define exclusions**: Clearly state which extensions cannot be used with your extension, if applicable.

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:45-47](), [extensions/2.0/Khronos/KHR_materials_specular/README.md:46-50]()

## Extension Registration and Publication

Once your extension is ready:

1. Use the extension template to create your extension documentation
2. Create the necessary schema files
3. Submit a pull request to the glTF repository to add your extension
4. For KHR extensions, follow the Khronos Group's formal ratification process
5. For vendor extensions, ensure you have a registered vendor prefix

Sources: [extensions/README.md:177-181](), [extensions/Template.md:1-38]()

## Real-World Extension Examples

Examining existing extensions can provide valuable insights. Here are some well-designed extensions that can serve as models:

### Material Extensions

Material extensions are the most common type, adding new material properties or models:

- **KHR_materials_volume**: Adds volumetric rendering capabilities
- **KHR_materials_clearcoat**: Adds a clear coating layer to materials
- **KHR_materials_transmission**: Adds transparent material support
- **KHR_materials_ior**: Allows specifying the index of refraction

### Texture Extensions

Texture extensions add support for new texture formats or transformations:

- **KHR_texture_transform**: Adds texture transformation capabilities
- **KHR_texture_basisu**: Adds support for Basis Universal textures
- **EXT_texture_webp**: Adds support for WebP textures

### Geometry and Rendering Extensions

These extensions modify geometry or rendering techniques:

- **EXT_mesh_gpu_instancing**: Enables efficient GPU instancing
- **KHR_mesh_quantization**: Enables more efficient mesh encoding
- **KHR_lights_punctual**: Adds support for light sources

Each of these extensions is focused, well-documented, and follows the extension design principles outlined above.

Sources: [extensions/README.md:12-33]()

---

# Page: Material Extensions

# Material Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Archived/KHR_materials_pbrSpecularGlossiness/README.md
- extensions/2.0/Archived/KHR_techniques_webgl/README.md
- extensions/2.0/Khronos/KHR_materials_anisotropy/README.md
- extensions/2.0/Khronos/KHR_materials_clearcoat/README.md
- extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md
- extensions/2.0/Khronos/KHR_materials_ior/README.md
- extensions/2.0/Khronos/KHR_materials_iridescence/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/figures/cushion.png
- extensions/2.0/Khronos/KHR_materials_specular/README.md
- extensions/2.0/Khronos/KHR_materials_transmission/README.md
- extensions/2.0/Khronos/KHR_materials_unlit/README.md
- extensions/2.0/Khronos/KHR_materials_volume/README.md
- extensions/2.0/Vendor/ADOBE_materials_clearcoat_specular/README.md
- extensions/2.0/Vendor/ADOBE_materials_thin_transparency/README.md
- extensions/README.md

</details>



## Purpose and Scope

This document describes the material PBR extensions in glTF 2.0 that enhance the core metallic-roughness material model. These extensions enable physically-based rendering effects including volumetric refraction, advanced specular control, layered surface effects, and specialized shading models. The extensions are designed to work independently or in combination, with well-defined interaction rules.

For information about texture and compression extensions, see [Texture and Compression Extensions](#3.3). For lighting and rendering extensions, see [Lighting and Rendering Extensions](#3.5). For the extension development process, see [Extension Development](#3.1).

---

## Extension Categories

Material extensions fall into four functional categories:

| Category | Extensions | Purpose |
|----------|-----------|---------|
| **Foundation** | `KHR_materials_ior`, `KHR_materials_unlit`, `KHR_materials_emissive_strength` | Modify core material properties and enable special shading modes |
| **Transmission** | `KHR_materials_transmission`, `KHR_materials_volume` | Enable light transmission through surfaces with optional volumetric effects |
| **Specular Modifications** | `KHR_materials_specular`, `KHR_materials_anisotropy`, `KHR_materials_iridescence` | Fine-tune reflection behavior and appearance |
| **Layered Effects** | `KHR_materials_sheen`, `KHR_materials_clearcoat` | Add surface layers with independent shading properties |

Sources: [extensions/README.md:12-33](), [extensions/2.0/Khronos/KHR_materials_ior/README.md:1-189]()

---

## Material Extension Dependency Graph

```mermaid
graph TB
    BASE["Base Material<br/>pbrMetallicRoughness<br/>baseColor, metallic, roughness"]
    
    subgraph Foundation
        IOR["KHR_materials_ior<br/>ior property<br/>Modifies F0 calculation"]
        UNLIT["KHR_materials_unlit<br/>Disables all lighting<br/>Mutually exclusive"]
        EMISSIVE["KHR_materials_emissive_strength<br/>emissiveStrength<br/>Amplifies emission"]
    end
    
    subgraph Transmission
        TRANS["KHR_materials_transmission<br/>transmissionFactor/Texture<br/>Thin-surface transparency"]
        VOLUME["KHR_materials_volume<br/>thicknessFactor/Texture<br/>attenuationColor/Distance<br/>Volumetric refraction"]
    end
    
    subgraph Specular
        SPEC["KHR_materials_specular<br/>specularFactor/Color<br/>F0 control"]
        ANISO["KHR_materials_anisotropy<br/>anisotropyStrength/Rotation<br/>Directional roughness"]
        IRID["KHR_materials_iridescence<br/>iridescenceFactor/IOR/Thickness<br/>Thin-film interference"]
    end
    
    subgraph Layered
        SHEEN["KHR_materials_sheen<br/>sheenColor/Roughness<br/>Fabric layer"]
        CLEAR["KHR_materials_clearcoat<br/>clearcoatFactor/Roughness<br/>Top coating layer"]
    end
    
    BASE --> IOR
    BASE --> UNLIT
    BASE --> EMISSIVE
    BASE --> TRANS
    BASE --> SPEC
    BASE --> ANISO
    BASE --> IRID
    BASE --> SHEEN
    BASE --> CLEAR
    
    IOR -.affects F0.-> SPEC
    IOR -.affects refraction.-> TRANS
    IOR -.controls refraction.-> VOLUME
    IOR -.affects.-> IRID
    
    SPEC -.modifies Fresnel.-> TRANS
    SPEC -.modifies Fresnel.-> VOLUME
    
    TRANS -.required by.-> VOLUME
    
    SHEEN -.layered under.-> CLEAR
    
    UNLIT -.excludes.-> SPEC
    UNLIT -.excludes.-> TRANS
    UNLIT -.excludes.-> CLEAR
    
    CLEAR -.attenuates.-> EMISSIVE
```

Sources: [extensions/README.md:15-26](), [extensions/2.0/Khronos/KHR_materials_ior/README.md:126-132](), [extensions/2.0/Khronos/KHR_materials_volume/README.md:39-42]()

---

## Foundation Extensions

### KHR_materials_ior

The `KHR_materials_ior` extension modifies the index of refraction used in Fresnel calculations. The core glTF 2.0 specification uses a fixed IOR of 1.5, suitable for common plastics and glass but not for materials like water (1.33), sapphire (1.76), or diamond (2.42).

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_ior": {
        "ior": 1.33
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `ior` | `number` | `1.5` | Index of refraction, range [1.0, ∞) |

**Implementation:** The IOR modifies the dielectric F0 calculation in [extensions/2.0/Khronos/KHR_materials_ior/README.md:120-122]():

```
dielectric_f0 = ((ior - 1)/(ior + 1))^2
```

**Special Case - Specular-Glossiness Compatibility Mode:** Setting `ior` to `0.0` enables a special backward-compatibility mode where the Fresnel term evaluates to 1.0 regardless of view angle, effectively treating IOR as positive infinity. This mode cannot be toggled dynamically and is designed for converting legacy `KHR_materials_pbrSpecularGlossiness` materials. [extensions/2.0/Khronos/KHR_materials_ior/README.md:99-112]()

**Interactions:**
- Affects `KHR_materials_specular` F0 calculation
- Controls refraction angle in `KHR_materials_volume`
- Influences transmission Fresnel in `KHR_materials_transmission`
- Modifies iridescence effects in `KHR_materials_iridescence`

Sources: [extensions/2.0/Khronos/KHR_materials_ior/README.md:1-189](), [extensions/README.md:19]()

---

### KHR_materials_unlit

The `KHR_materials_unlit` extension disables all lighting calculations, rendering the material with constant shading based only on `baseColor` values, alpha, and vertex colors.

**JSON Structure:**
```json
{
  "materials": [{
    "pbrMetallicRoughness": {
      "baseColorFactor": [0.5, 0.8, 0.0, 1.0]
    },
    "extensions": {
      "KHR_materials_unlit": {}
    }
  }]
}
```

**Shading Model:** [extensions/2.0/Khronos/KHR_materials_unlit/README.md:88-92]()

```
color = <baseColorTerm>
```

Where `<baseColorTerm>` is the product of `baseColorFactor`, `baseColorTexture`, and vertex color.

**Use Cases:**
- Mobile devices with limited resources
- Photogrammetry where lighting is pre-baked
- Stylized materials (anime, hand-drawn looks)

**Exclusions:** This extension is mutually exclusive with:
- `KHR_materials_pbrSpecularGlossiness`
- All PBR material extensions (specular, transmission, clearcoat, etc.)

**Fallback Behavior:** When marked as optional in `extensionsUsed`, clients without support will render using the core metallic-roughness material, applying lighting. Best fallback is achieved with `metallicFactor=0`, `roughnessFactor>0.5`, and omitting other textures. [extensions/2.0/Khronos/KHR_materials_unlit/README.md:143-148]()

Sources: [extensions/2.0/Khronos/KHR_materials_unlit/README.md:1-210](), [extensions/README.md:24]()

---

### KHR_materials_emissive_strength

The `KHR_materials_emissive_strength` extension allows emissive values to exceed the core specification's [0.0, 1.0] range, enabling high-dynamic-range (HDR) emission effects.

**JSON Structure:**
```json
{
  "materials": [{
    "emissiveFactor": [1.0, 1.0, 1.0],
    "emissiveTexture": {"index": 3},
    "extensions": {
      "KHR_materials_emissive_strength": {
        "emissiveStrength": 5.0
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `emissiveStrength` | `number` | `1.0` | Multiplier for emissive values |

**Implementation:** [extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md:110-113]()

```
color += emissiveFactor.rgb * sRGB_to_Linear(emissiveTexture.rgb) * emissiveStrength
```

**Physical Units:** The extension provides a unitless multiplier; physical units remain as defined in the core specification's emissive texture section. [extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md:56-61]()

**Interaction:** `KHR_materials_clearcoat` attenuates emission according to its Fresnel term, darkening emissive values based on the clearcoat layer. [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:148-153]()

Sources: [extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md:1-169](), [extensions/README.md:18]()

---

## Transmission and Volume Extensions

### KHR_materials_transmission

The `KHR_materials_transmission` extension enables thin-surface optical transparency, allowing light to pass through the material surface with proper reflection and refraction behavior. This differs from alpha-as-coverage, which treats alpha as whether the surface exists.

#### Transmission vs. Alpha Coverage

```mermaid
graph LR
    subgraph "Alpha Coverage"
        AC_LIGHT["Incident Light"]
        AC_SURFACE["Partial Surface<br/>alpha = 0.5"]
        AC_RESULT["50% reflection<br/>50% holes<br/>No transmission"]
        
        AC_LIGHT --> AC_SURFACE
        AC_SURFACE --> AC_RESULT
    end
    
    subgraph "Optical Transmission"
        OT_LIGHT["Incident Light"]
        OT_SURFACE["Full Surface<br/>transmission = 0.5"]
        OT_REFLECT["Specular Reflection<br/>Based on Fresnel"]
        OT_TRANS["50% Transmission<br/>with refraction"]
        
        OT_LIGHT --> OT_SURFACE
        OT_SURFACE --> OT_REFLECT
        OT_SURFACE --> OT_TRANS
    end
```

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_transmission": {
        "transmissionFactor": 0.8,
        "transmissionTexture": {"index": 0}
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `transmissionFactor` | `number` | `0.0` | Base percentage of light transmitted |
| `transmissionTexture` | `textureInfo` | - | R channel defines transmission, linear space |

**Calculation:** [extensions/2.0/Khronos/KHR_materials_transmission/README.md:99-108]()

```
transmission = transmissionFactor * transmissionTexture.r
```

**BRDF Modification:** The extension modifies the core dielectric BRDF: [extensions/2.0/Khronos/KHR_materials_transmission/README.md:146-165]()

```
dielectric_brdf =
  fresnel_mix(
    ior = 1.5,
    base = mix(
      diffuse_brdf(baseColor),
      specular_btdf(α = roughness^2) * baseColor,
      transmission),
    layer = specular_brdf(α = roughness^2))
```

The `specular_btdf` is a bidirectional transmission distribution function based on the Trowbridge-Reitz microfacet model, sampled along the view vector. [extensions/2.0/Khronos/KHR_materials_transmission/README.md:166]()

**Tinting:** The `baseColor` tints both reflected diffuse and transmitted light, representing absorption at the infinitely-thin surface. [extensions/2.0/Khronos/KHR_materials_transmission/README.md:116]()

**Roughness Effects:** Surface roughness causes microfacet refraction, blurring transmitted light without macroscopic refraction (since the surface is infinitely thin). [extensions/2.0/Khronos/KHR_materials_transmission/README.md:122-127]()

**Blend Mode:** The material's `alphaMode` should typically be `"OPAQUE"` even for transmissive materials, as alpha-as-coverage and optical transmission are independent effects. [extensions/2.0/Khronos/KHR_materials_transmission/README.md:129-135]()

**Transparent Metals:** Metallic materials with `metallicFactor=1.0` absorb all transmitted light, making `transmissionFactor` irrelevant. [extensions/2.0/Khronos/KHR_materials_transmission/README.md:138-140]()

Sources: [extensions/2.0/Khronos/KHR_materials_transmission/README.md:1-306](), [extensions/README.md:23]()

---

### KHR_materials_volume

The `KHR_materials_volume` extension extends `KHR_materials_transmission` to enable volumetric effects including refraction with a defined thickness, Beer's law absorption, and proper index-of-refraction-based bending of light rays.

**Dependency:** This extension **requires** `KHR_materials_transmission` to be present, as it needs light to enter the volume. [extensions/2.0/Khronos/KHR_materials_volume/README.md:41]()

**Thin vs. Volumetric Materials:**

```mermaid
graph LR
    subgraph "Thin Material (transmission only)"
        THIN_RAY["Light Ray"]
        THIN_SURFACE["Surface"]
        THIN_EXIT["Exit<br/>No refraction angle<br/>Constant absorption"]
        
        THIN_RAY --> THIN_SURFACE
        THIN_SURFACE --> THIN_EXIT
    end
    
    subgraph "Volumetric Material (transmission + volume)"
        VOL_RAY["Light Ray"]
        VOL_ENTER["Entry Surface<br/>Refraction based on IOR"]
        VOL_TRAVEL["Travel through volume<br/>Distance-based attenuation"]
        VOL_EXIT["Exit Surface<br/>Refraction on exit"]
        
        VOL_RAY --> VOL_ENTER
        VOL_ENTER --> VOL_TRAVEL
        VOL_TRAVEL --> VOL_EXIT
    end
```

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_transmission": {
        "transmissionFactor": 1.0
      },
      "KHR_materials_volume": {
        "thicknessFactor": 1.0,
        "thicknessTexture": {"index": 0},
        "attenuationDistance": 0.006,
        "attenuationColor": [0.5, 0.5, 0.5]
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `thicknessFactor` | `number` | `0.0` | Volume thickness in mesh coordinate space, [0, ∞) |
| `thicknessTexture` | `textureInfo` | - | G channel, multiplied by factor, [0, 1] |
| `attenuationDistance` | `number` | `+Infinity` | Mean free path in world space, (0, ∞) |
| `attenuationColor` | `number[3]` | `[1,1,1]` | Color at attenuation distance |

**Thickness Representation:** Thickness is absolute value, defined as `thicknessFactor * thicknessTexture.g`. The factor can be set to the bounding box diagonal, with the texture scaling per-pixel. Ray-tracers should ignore the texture and use actual ray-traced distance. [extensions/2.0/Khronos/KHR_materials_volume/README.md:119-126]()

**Refraction:** Light rays refract at volume boundaries according to Snell's law, using IOR from `KHR_materials_ior` (default 1.5). [extensions/2.0/Khronos/KHR_materials_volume/README.md:128-130]()

```
η_t * sin(θ_t) = η_i * sin(θ_i)
```

**Attenuation Model:** Based on Beer's law with user-friendly parameterization: [extensions/2.0/Khronos/KHR_materials_volume/README.md:148-168]()

```
σ_t = -log(attenuationColor) / attenuationDistance
T(x) = attenuationColor^(x / attenuationDistance)
```

Where `σ_t` is the attenuation coefficient and `T(x)` is transmittance after traveling distance `x`.

**Base Color vs. Absorption:** Base color affects light at the volume boundary (surface tinting), while absorption occurs during travel through the volume (distance-dependent). [extensions/2.0/Khronos/KHR_materials_volume/README.md:170-177]()

**Refractive Microfacet BTDF:** [extensions/2.0/Khronos/KHR_materials_volume/README.md:183-199]()

The modified half vector accounts for refraction:
```
H_TR = -normalize(η_i * V + η_o * L)
```

The BTDF includes the modified normalization:
```
MicrofacetBTDF = |H_TR·L| |H_TR·V| / (|N·L| |N·V|) * (η_o^2 * G_T * D_TR) / (η_i(H_TR·V) + η_o(H_TR·L))^2
```

**Interaction with KHR_materials_specular:** When combined, specular color/factor modify F0 and F90, but F90 is not scaled by specular in total internal reflection cases to avoid dark artifacts. [extensions/2.0/Khronos/KHR_materials_volume/README.md:222-224]()

**Exclusions:**
- Cannot be used with `KHR_materials_pbrSpecularGlossiness`
- Cannot be used with `KHR_materials_unlit`

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:1-287](), [extensions/README.md:26]()

---

## Transmission Extension Layering

```mermaid
graph TB
    LIGHT["Incident Light"]
    
    subgraph "Thin Transmission Only"
        T_FRESNEL["Fresnel Reflection<br/>Based on IOR"]
        T_BTDF["Transmission BTDF<br/>Microfacet refraction<br/>Roughness blur"]
        T_TINT["Base Color Tinting<br/>Constant absorption"]
    end
    
    subgraph "Volumetric Transmission"
        V_FRESNEL["Entry Fresnel<br/>Based on IOR"]
        V_REFRACT["Refraction<br/>Snell's law at entry"]
        V_ATTEN["Volumetric Attenuation<br/>Beer's law: T(x) = c^(x/d)"]
        V_REFRACT_EXIT["Refraction<br/>Snell's law at exit"]
        V_EXIT_FRESNEL["Exit Fresnel<br/>Total internal reflection"]
    end
    
    LIGHT --> T_FRESNEL
    LIGHT --> V_FRESNEL
    
    T_FRESNEL -.reflects.-> T_BTDF
    T_BTDF --> T_TINT
    
    V_FRESNEL -.reflects.-> V_REFRACT
    V_REFRACT --> V_ATTEN
    V_ATTEN --> V_REFRACT_EXIT
    V_REFRACT_EXIT --> V_EXIT_FRESNEL
```

Sources: [extensions/2.0/Khronos/KHR_materials_transmission/README.md:141-176](), [extensions/2.0/Khronos/KHR_materials_volume/README.md:74-85]()

---

## Specular Modification Extensions

### KHR_materials_specular

The `KHR_materials_specular` extension provides independent control over specular reflection strength and F0 color in the dielectric BRDF, enabling effects from legacy specular-glossiness workflows while maintaining energy conservation.

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_specular": {
        "specularFactor": 1.0,
        "specularTexture": {"index": 0},
        "specularColorFactor": [1.0, 1.0, 1.0],
        "specularColorTexture": {"index": 1}
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `specularFactor` | `number` | `1.0` | Strength of specular reflection |
| `specularTexture` | `textureInfo` | - | Alpha channel, linear, multiplied by factor |
| `specularColorFactor` | `number[3]` | `[1,1,1]` | F0 color, linear RGB |
| `specularColorTexture` | `textureInfo` | - | RGB channels, sRGB, multiplied by factor |

**Calculations:** [extensions/2.0/Khronos/KHR_materials_specular/README.md:88-91]()

```
specularColor = specularColorFactor * sampleLinear(specularColorTexture).rgb
specular = specularFactor * sample(specularTexture).a
```

**BRDF Modification:** [extensions/2.0/Khronos/KHR_materials_specular/README.md:94-104]()

```
dielectric_brdf =
  fresnel_mix(
    f0_color = specularColor.rgb,
    ior = 1.5,
    weight = specular,
    base = diffuse_brdf(color = baseColor),
    layer = specular_brdf(α = roughness^2))
```

The `weight` parameter scales both layer and base:
- Layer: `weight * fresnel(ior, f0_color)`
- Base: `1 - weight * max_value(fresnel(ior, f0_color))`

**Energy Conservation:** Values above 1.0 are allowed for `specularColorFactor`, but the product of `specularColor`, F0 from IOR, and `specular` is clamped to 1.0 before applying to prevent energy gain. [extensions/2.0/Khronos/KHR_materials_specular/README.md:125-126]()

**Implementation:** [extensions/2.0/Khronos/KHR_materials_specular/README.md:144-157]()

```
dielectric_f0 = min(0.04 * specularColor, float3(1.0)) * specular
dielectric_f90 = specular
dielectric_fresnel = mix(dielectric_f0, dielectric_f90, fresnel_w)

dielectric_fresnel_max = max_value(dielectric_fresnel)
dielectric_brdf = dielectric_fresnel * specular_brdf + (1 - dielectric_fresnel_max) * diffuse_brdf
```

**Interaction with KHR_materials_ior:** When combined, the constant `0.04` is replaced by IOR-derived F0: [extensions/2.0/Khronos/KHR_materials_specular/README.md:163-168]()

```
dielectric_f0 = min(((ior - outside_ior) / (ior + outside_ior))^2 * specularColor, float3(1.0)) * specular
```

**Specular-Glossiness Conversion:** Legacy materials can be converted by setting `ior=0`, which makes the Fresnel term evaluate to 1.0, giving full control via `specularColor`. This is not compatible with volumetric materials. [extensions/2.0/Khronos/KHR_materials_specular/README.md:223-248]()

Sources: [extensions/2.0/Khronos/KHR_materials_specular/README.md:1-311](), [extensions/README.md:22]()

---

### KHR_materials_anisotropy

The `KHR_materials_anisotropy` extension introduces directional roughness, creating elongated specular highlights typical of brushed metals and similar materials.

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_anisotropy": {
        "anisotropyStrength": 0.6,
        "anisotropyRotation": 1.57,
        "anisotropyTexture": {"index": 0}
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `anisotropyStrength` | `number` | `0.0` | Anisotropy strength, [0, 1] |
| `anisotropyRotation` | `number` | `0.0` | Rotation in radians, counter-clockwise from tangent |
| `anisotropyTexture` | `textureInfo` | - | RG = direction [-1,1], B = strength [0,1] |

**Tangent Space Requirement:** Materials using anisotropy **must** have a defined tangent space (either `NORMAL` and `TANGENT` attributes or a normal texture on the base material). [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:74-79]()

**Texture Encoding:** [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:82-84]()
- Red channel `[0, 1]` → X component `[-1, 1]`
- Green channel `[0, 1]` → Y component `[-1, 1]`  
- Blue channel `[0, 1]` → strength multiplier

Default dequantized value is `(1.0, 0.5, 1.0)`, corresponding to `(1, 0)` direction (+X axis).

**Roughness Modification:** [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:88-100]()

```
materialAlphaRoughness = materialRoughness^2
directionAlphaRoughness = mix(materialAlphaRoughness, 1.0, strength^2)
```

The direction of increased roughness (tangent by default) uses `directionAlphaRoughness`; the perpendicular direction (bitangent) uses `materialAlphaRoughness`.

**Anisotropic Distribution Function:** [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:102-108]()

```
D(h) = 1 / (π * α_t * α_b * ((h·t)^2/α_t^2 + (h·b)^2/α_b^2 + (h·n)^2)^2)
```

Where `α_t` and `α_b` are the two directional roughness values.

**Implementation Example:** [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:122-182]()

```glsl
float anisotropy = u_AnisotropyStrength;
vec2 direction = u_AnisotropyRotation;

#if HAS_ANISOTROPY_MAP
vec3 anisotropyTex = texture(u_AnisotropyTextureSampler, uv).rgb;
direction = anisotropyTex.rg * 2.0 - vec2(1.0);
direction = mat2(u_AnisotropyRotation.x, u_AnisotropyRotation.y, 
                 -u_AnisotropyRotation.y, u_AnisotropyRotation.x) * normalize(direction);
anisotropy *= anisotropyTex.b;
#endif

vec3 anisotropicT = normalize(TBN * vec3(direction, 0.0));
vec3 anisotropicB = normalize(cross(normal_geometric, anisotropicT));

float at = mix(alphaRoughness, 1.0, anisotropy * anisotropy);
float ab = alphaRoughness;
```

Sources: [extensions/2.0/Khronos/KHR_materials_anisotropy/README.md:1-269](), [extensions/README.md:15]()

---

### KHR_materials_iridescence

The `KHR_materials_iridescence` extension simulates thin-film interference, creating wavelength-dependent reflection colors that vary with viewing angle, as seen on soap bubbles and insect wings.

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_iridescence": {
        "iridescenceFactor": 1.0,
        "iridescenceTexture": {"index": 0},
        "iridescenceIor": 1.3,
        "iridescenceThicknessMinimum": 100.0,
        "iridescenceThicknessMaximum": 400.0,
        "iridescenceThicknessTexture": {"index": 1}
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `iridescenceFactor` | `number` | `0.0` | Iridescence intensity |
| `iridescenceTexture` | `textureInfo` | - | R channel, intensity, linear |
| `iridescenceIor` | `number` | `1.3` | IOR of thin-film layer |
| `iridescenceThicknessMinimum` | `number` | `100.0` | Min thickness in nanometers |
| `iridescenceThicknessMaximum` | `number` | `400.0` | Max thickness in nanometers |
| `iridescenceThicknessTexture` | `textureInfo` | - | G channel, [0,1] maps to min/max |

**Calculations:** [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:72-84]()

```
iridescence = iridescenceFactor * iridescenceTexture.r
thickness = mix(iridescenceThicknessMinimum, iridescenceThicknessMaximum, iridescenceThicknessTexture.g)
```

**Thin-Film Physics:** Optical path difference causes constructive/destructive interference: [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:92-93]()

When the optical path difference equals λ/2, the 180° phase shift cancels reflected light. Visible wavelength range is 380-750 nm, so thickness near 200-400 nm produces strong effects.

**BRDF Modification - Metal:** [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:124-133]()

```
metal_brdf =
  iridescent_conductor_layer(
    iridescence_strength = iridescence,
    iridescence_thickness = iridescenceThickness,
    iridescence_ior = iridescenceIor,
    outside_ior = 1.0,
    base_f0 = baseColor,
    specular_brdf = specular_brdf(α = roughness^2))
```

**BRDF Modification - Dielectric:** [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:138-151]()

```
dielectric_brdf =
  iridescent_dielectric_layer(
    iridescence_strength = iridescence,
    iridescence_thickness = iridescenceThickness,
    iridescence_ior = iridescenceIor,
    outside_ior = 1.0,
    base_ior = 1.5,
    base = diffuse_brdf(color = baseColor),
    specular_brdf = specular_brdf(α = roughness^2))
```

**Implementation - Iridescence Fresnel:** [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:268-352]()

The calculation involves:
1. Material interfaces with IOR conversions
2. Phase shift based on optical path difference (OPD)
3. Analytic spectral integration in Fourier space

Key equations:
```
OPD = 2.0 * iridescenceIor * iridescenceThickness * cosTheta2
```

Energy conservation via RGB mixing: [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:218-225]()

```
rgb_alpha_max = max(rgb_alpha.r, rgb_alpha.g, rgb_alpha.b)
return (1 - rgb_alpha_max) * base + rgb_alpha * specular_brdf
```

**Interaction with KHR_materials_specular:** When combined, `specularColor` and `specular` weight are incorporated into the iridescence Fresnel calculation. [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:228-248]()

**Clearcoat Interaction:** The additional interface between clearcoat and thin-film layer is ignored for simplicity and artistic control. [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:177-178]()

Sources: [extensions/2.0/Khronos/KHR_materials_iridescence/README.md:1-402](), [extensions/README.md:20]()

---

## Layered Surface Extensions

### KHR_materials_sheen

The `KHR_materials_sheen` extension adds a fabric/velvet-like sheen layer on top of the base material, simulating back-scattering from cylindrical micro-fibers oriented in the normal direction.

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_sheen": {
        "sheenColorFactor": [0.9, 0.9, 0.9],
        "sheenColorTexture": {"index": 0},
        "sheenRoughnessFactor": 0.5,
        "sheenRoughnessTexture": {"index": 1}
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `sheenColorFactor` | `number[3]` | `[0,0,0]` | Sheen color, linear RGB |
| `sheenColorTexture` | `textureInfo` | - | RGB channels, sRGB |
| `sheenRoughnessFactor` | `number` | `0.0` | Sheen layer roughness |
| `sheenRoughnessTexture` | `textureInfo` | - | Alpha channel, linear |

**Calculations:** [extensions/2.0/Khronos/KHR_materials_sheen/README.md:74-78]()

```
sheenColor = sheenColorFactor * sampleLinear(sheenColorTexture).rgb
sheenRoughness = sheenRoughnessFactor * sample(sheenRoughnessTexture).a
```

If `sheenColorFactor` is zero, the sheen layer is disabled. [extensions/2.0/Khronos/KHR_materials_sheen/README.md:71]()

**Distribution Function - "Charlie" Sheen:** [extensions/2.0/Khronos/KHR_materials_sheen/README.md:103-111]()

```glsl
alpha_g = sheenRoughness * sheenRoughness
inv_r = 1 / alpha_g
cos2h = NdotH * NdotH
sin2h = 1 - cos2h
sheen_distribution = (2 + inv_r) * pow(sin2h, inv_r * 0.5) / (2 * PI)
```

**Visibility Function - "Charlie" Sheen:** [extensions/2.0/Khronos/KHR_materials_sheen/README.md:116-135]()

```glsl
float lambda_sheen(float cos_theta, float alpha_g) {
    return abs(cos_theta) < 0.5 
        ? exp(l(cos_theta, alpha_g)) 
        : exp(2.0 * l(0.5, alpha_g) - l(1.0 - cos_theta, alpha_g));
}

sheen_visibility = 1.0 / ((1.0 + lambda_sheen(NdotV, alpha_g) + lambda_sheen(NdotL, alpha_g)) * (4.0 * NdotV * NdotL))
```

**Simplified Visibility (Ashikhmin):** [extensions/2.0/Khronos/KHR_materials_sheen/README.md:138-141]()

```glsl
sheen_visibility = 1 / (4 * (NdotL + NdotV - NdotL * NdotV))
```

Note: This simpler form is not energy conserving with the albedo-scaling technique.

**Albedo-Scaling Technique:** [extensions/2.0/Khronos/KHR_materials_sheen/README.md:146-171]()

```glsl
sheen_albedo_scaling = min(1.0 - max3(sheenColor) * E(VdotN), 1.0 - max3(sheenColor) * E(LdotN))
sheen_material = sheenColor * sheen_brdf + material * sheen_albedo_scaling
```

The lookup table `E(x)` depends on the visibility function used. For simplified performance:

```glsl
sheen_albedo_scaling = 1.0 - max3(sheenColor) * E(VdotN)
```

This can scale both direct and indirect lighting. [extensions/2.0/Khronos/KHR_materials_sheen/README.md:159-170]()

**Layering Order:** Sheen is layered below clearcoat when both are present. [extensions/2.0/Khronos/KHR_materials_sheen/README.md:71]()

Sources: [extensions/2.0/Khronos/KHR_materials_sheen/README.md:1-247](), [extensions/README.md:21]()

---

### KHR_materials_clearcoat

The `KHR_materials_clearcoat` extension adds a clear protective coating layer on top of the base material, simulating varnish, lacquer, or protective finishes.

**JSON Structure:**
```json
{
  "materials": [{
    "extensions": {
      "KHR_materials_clearcoat": {
        "clearcoatFactor": 1.0,
        "clearcoatTexture": {"index": 0},
        "clearcoatRoughnessFactor": 0.1,
        "clearcoatRoughnessTexture": {"index": 1},
        "clearcoatNormalTexture": {
          "index": 2,
          "scale": 1.0
        }
      }
    }
  }]
}
```

**Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `clearcoatFactor` | `number` | `0.0` | Clearcoat layer intensity |
| `clearcoatTexture` | `textureInfo` | - | R channel, linear |
| `clearcoatRoughnessFactor` | `number` | `0.0` | Clearcoat roughness |
| `clearcoatRoughnessTexture` | `textureInfo` | - | G channel, linear |
| `clearcoatNormalTexture` | `normalTextureInfo` | - | Normal map for clearcoat layer |

**Calculations:** [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:73-76]()

```
clearcoat = clearcoatFactor * clearcoatTexture.r
clearcoatRoughness = clearcoatRoughnessFactor * clearcoatRoughnessTexture.g
```

If `clearcoatFactor` is zero, the clearcoat layer is disabled. [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:69]()

**Tangent Space Requirement:** Materials with `clearcoatNormalTexture` **must** have a defined tangent space (`NORMAL` and `TANGENT` attributes or a base normal texture). The clearcoat and base normal textures **should** use the same texture coordinates. [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:80-84]()

**Layering Function:** [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:86-105]()

```
# Base material
material = mix(dielectric_brdf, metal_brdf, metallic)

# Clearcoat BRDF
clearcoat_brdf = specular_brdf(
  normal = clearcoatNormal,
  α = clearcoatRoughness^2)

# Layering with fresnel_coat
coated_material =
  fresnel_coat(
    normal = clearcoatNormal,
    ior = 1.5,
    weight = clearcoat,
    base = material,
    layer = clearcoat_brdf)
```

**Fresnel Coat Function:** [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:124-129]()

```
function fresnel_coat(normal, ior, weight, base, layer) {
  f0 = ((1-ior)/(1+ior))^2
  fr = f0 + (1 - f0)*(1 - abs(dot(V, normal)))^5
  return mix(base, layer, weight * fr)
}
```

**Implementation:** [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:134-145]()

```
clearcoat_fresnel = 0.04 + (1 - 0.04) * (1 - abs(VdotNc))^5
clearcoat_alpha = clearcoatRoughness^2
clearcoat_brdf = D(clearcoat_alpha) * G(clearcoat_alpha) / (4 * abs(VdotNc) * abs(LdotNc))

coated_material = mix(material, clearcoat_brdf, clearcoat * clearcoat_fresnel)
```

**Emission Attenuation:** [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:149-153]()

```
coated_emission = emission * (1 - clearcoat * clearcoat_fresnel)
```

**Simplifications:** The implementation uses microfacet Fresnel with `NdotV` instead of `VdotH`, ignoring microsurface orientation since clearcoat roughness is typically low. The coating is assumed infinitely thin with no refraction, scattering, or diffraction between layers. [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:156-164]()

Sources: [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:1-238](), [extensions/README.md:16]()

---

## Material Extension Interaction Matrix

```mermaid
graph TB
    subgraph "Base Material"
        BASE["pbrMetallicRoughness<br/>baseColor, metallic, roughness"]
    end
    
    subgraph "Foundation Layer"
        IOR["ior"]
        EMISSIVE["emissiveStrength"]
    end
    
    subgraph "Base Modifications"
        SPEC["specular<br/>specularColor"]
        ANISO["anisotropyStrength<br/>anisotropyRotation"]
        IRID["iridescenceFactor<br/>iridescenceIor"]
        TRANS["transmissionFactor"]
    end
    
    subgraph "Volume Layer"
        VOL["thicknessFactor<br/>attenuationColor"]
    end
    
    subgraph "Surface Layers"
        SHEEN["sheenColor<br/>sheenRoughness"]
        CLEAR["clearcoatFactor<br/>clearcoatRoughness"]
    end
    
    BASE --> IOR
    IOR --> SPEC
    IOR --> TRANS
    IOR --> VOL
    IOR --> IRID
    
    SPEC --> TRANS
    SPEC --> VOL
    
    TRANS --> VOL
    
    BASE --> ANISO
    BASE --> IRID
    BASE --> SHEEN
    
    SHEEN --> CLEAR
    
    CLEAR --> EMISSIVE
    
    SPEC -.combines with.-> IRID
```

**Key Interactions:**

| Extension A | Extension B | Interaction | Location |
|-------------|-------------|-------------|----------|
| `KHR_materials_ior` | `KHR_materials_specular` | IOR modifies F0 in specular calculation | [KHR_materials_specular/README.md:163-168]() |
| `KHR_materials_ior` | `KHR_materials_transmission` | IOR affects Fresnel strength | [KHR_materials_ior/README.md:129]() |
| `KHR_materials_ior` | `KHR_materials_volume` | IOR controls refraction angle | [KHR_materials_volume/README.md:128-130]() |
| `KHR_materials_transmission` | `KHR_materials_volume` | Volume requires transmission | [KHR_materials_volume/README.md:41]() |
| `KHR_materials_specular` | `KHR_materials_transmission` | Specular modifies transmission Fresnel | [KHR_materials_specular/README.md:170]() |
| `KHR_materials_specular` | `KHR_materials_volume` | Specular modifies F0/F90 (except TIR) | [KHR_materials_volume/README.md:222-224]() |
| `KHR_materials_sheen` | `KHR_materials_clearcoat` | Sheen layered below clearcoat | [KHR_materials_sheen/README.md:71]() |
| `KHR_materials_clearcoat` | `KHR_materials_emissive_strength` | Clearcoat attenuates emission | [KHR_materials_clearcoat/README.md:149-153]() |
| `KHR_materials_specular` | `KHR_materials_iridescence` | Combined into iridescence Fresnel | [KHR_materials_iridescence/README.md:228-248]() |

Sources: [extensions/2.0/Khronos/KHR_materials_ior/README.md:126-132](), [extensions/2.0/Khronos/KHR_materials_specular/README.md:159-190]()

---

## Material Extension Stack Ordering

The final material is computed by applying extensions in a specific layering order from bottom to top:

```mermaid
graph BT
    BASE["Base Material<br/>metallic-roughness BRDF"]
    
    TRANS_VOL["Transmission + Volume<br/>If present: replaces diffuse with BTDF<br/>Adds volumetric attenuation"]
    
    SPEC["Specular Modifications<br/>specular: scales F0/F90<br/>anisotropy: directional roughness<br/>iridescence: wavelength-dependent Fresnel"]
    
    SHEEN_LAYER["Sheen Layer<br/>Fabric back-scattering<br/>Albedo-scaling on base"]
    
    CLEAR_LAYER["Clearcoat Layer<br/>Top coating BRDF<br/>fresnel_coat() function"]
    
    EMISSIVE["Emissive<br/>emissive * emissiveStrength<br/>Attenuated by clearcoat"]
    
    FINAL["Final Material Color"]
    
    BASE --> TRANS_VOL
    TRANS_VOL --> SPEC
    SPEC --> SHEEN_LAYER
    SHEEN_LAYER --> CLEAR_LAYER
    CLEAR_LAYER --> EMISSIVE
    EMISSIVE --> FINAL
```

**Layering Implementation:**

1. **Base Modifications:** IOR, specular, anisotropy, and iridescence modify the base BRDF parameters [extensions/2.0/Khronos/KHR_materials_ior/README.md:85-95]()

2. **Transmission/Volume:** If present, replaces diffuse term with transmission BTDF [extensions/2.0/Khronos/KHR_materials_transmission/README.md:146-165]()

3. **Sheen:** Layered on top using albedo-scaling technique [extensions/2.0/Khronos/KHR_materials_sheen/README.md:146-154]()

4. **Clearcoat:** Topmost layer using `fresnel_coat()` [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:86-105]()

5. **Emission:** Added after all surface terms, attenuated by clearcoat [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:149-153]()

Sources: [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:86-105](), [extensions/2.0/Khronos/KHR_materials_sheen/README.md:71-72]()

---

## Common Usage Patterns

### Glass Material

```json
{
  "materials": [{
    "pbrMetallicRoughness": {
      "baseColorFactor": [1.0, 1.0, 1.0, 1.0],
      "metallicFactor": 0.0,
      "roughnessFactor": 0.0
    },
    "extensions": {
      "KHR_materials_transmission": {
        "transmissionFactor": 1.0
      },
      "KHR_materials_volume": {
        "thicknessFactor": 0.01,
        "attenuationDistance": 0.5,
        "attenuationColor": [1.0, 1.0, 1.0]
      },
      "KHR_materials_ior": {
        "ior": 1.5
      }
    }
  }]
}
```

### Car Paint with Clearcoat

```json
{
  "materials": [{
    "pbrMetallicRoughness": {
      "baseColorFactor": [0.8, 0.1, 0.1, 1.0],
      "metallicFactor": 1.0,
      "roughnessFactor": 0.3
    },
    "extensions": {
      "KHR_materials_clearcoat": {
        "clearcoatFactor": 1.0,
        "clearcoatRoughnessFactor": 0.03
      }
    }
  }]
}
```

### Velvet Fabric

```json
{
  "materials": [{
    "pbrMetallicRoughness": {
      "baseColorFactor": [0.4, 0.0, 0.4, 1.0],
      "metallicFactor": 0.0,
      "roughnessFactor": 0.8
    },
    "extensions": {
      "KHR_materials_sheen": {
        "sheenColorFactor": [0.5, 0.5, 0.5],
        "sheenRoughnessFactor": 0.2
      }
    }
  }]
}
```

### Brushed Metal

```json
{
  "materials": [{
    "pbrMetallicRoughness": {
      "baseColorFactor": [0.9, 0.9, 0.9, 1.0],
      "metallicFactor": 1.0,
      "roughnessFactor": 0.4
    },
    "extensions": {
      "KHR_materials_anisotropy": {
        "anisotropyStrength": 1.0,
        "anisotropyRotation": 0.0
      }
    }
  }]
}
```

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:92-104](), [extensions/2.0/Khronos/KHR_materials_clearcoat/README.md:44-56]()

---

## Implementation Considerations

### Extension Declaration

Material extensions must be declared in the top-level `extensionsUsed` array. Extensions that fundamentally change geometry interpretation (compression) should be in `extensionsRequired`, but material extensions are typically optional as the core material provides fallback rendering. [extensions/README.md:160-174]()

```json
{
  "extensionsUsed": [
    "KHR_materials_transmission",
    "KHR_materials_volume",
    "KHR_materials_ior"
  ]
}
```

### Exclusion Rules

Several extensions are mutually exclusive:

- `KHR_materials_unlit` excludes all PBR extensions
- `KHR_materials_pbrSpecularGlossiness` (archived) excludes most modern extensions
- `KHR_materials_volume` requires `KHR_materials_transmission`

Each extension specification lists its exclusions. [extensions/2.0/Khronos/KHR_materials_unlit/README.md:32-34]()

### Performance Considerations

Material extensions have varying computational costs:

- **Lightweight:** `KHR_materials_ior`, `KHR_materials_unlit`, `KHR_materials_emissive_strength`
- **Moderate:** `KHR_materials_specular`, `KHR_materials_transmission`, `KHR_materials_clearcoat`
- **Complex:** `KHR_materials_anisotropy`, `KHR_materials_iridescence`, `KHR_materials_volume`

Implementations may provide simplified approximations for complex extensions on resource-constrained devices. [extensions/2.0/Khronos/KHR_materials_sheen/README.md:113-114]()

### Validation

The glTF Validator checks extension usage and property conformance. Material extensions are validated against their JSON schemas. [extensions/2.0/Khronos/KHR_materials_ior/schema/material.KHR_materials_ior.schema.json]()

Sources: [extensions/README.md:158-174](), [extensions/2.0/Khronos/KHR_materials_transmission/README.md:232-240]()

---

# Page: Texture and Compression Extensions

# Texture and Compression Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md
- extensions/2.0/Khronos/KHR_lights_punctual/README.md
- extensions/2.0/Khronos/KHR_materials_variants/README.md
- extensions/2.0/Khronos/KHR_materials_variants/schema/glTF.KHR_materials_variants.schema.json
- extensions/2.0/Khronos/KHR_materials_variants/schema/mesh.primitive.KHR_materials_variants.schema.json
- extensions/2.0/Khronos/KHR_texture_basisu/README.md
- extensions/2.0/Khronos/KHR_texture_basisu/schema/texture.KHR_texture_basisu.schema.json
- extensions/2.0/Khronos/KHR_texture_transform/README.md
- extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md
- extensions/2.0/Vendor/EXT_mesh_gpu_instancing/schema/glTF.EXT_mesh_gpu_instancing.schema.json
- extensions/2.0/Vendor/EXT_meshopt_compression/README.md
- extensions/2.0/Vendor/EXT_meshopt_compression/schema/buffer.EXT_meshopt_compression.schema.json
- extensions/2.0/Vendor/EXT_meshopt_compression/schema/bufferView.EXT_meshopt_compression.schema.json
- extensions/2.0/Vendor/EXT_texture_webp/README.md
- extensions/2.0/Vendor/EXT_texture_webp/schema/glTF.EXT_texture_webp.schema.json

</details>



## Purpose and Scope

This page documents glTF extensions that optimize asset transmission and GPU efficiency through texture format alternatives, UV manipulation, and data compression. These extensions reduce file sizes, minimize GPU memory footprint, and improve loading performance without affecting the visual appearance defined by materials.

For material-specific extensions that control rendering appearance (PBR properties, transmission, layering), see [Material Extensions](#3.2). For scene lighting and rendering features, see [Lighting and Rendering Extensions](#3.5).

## Extension Categories

The texture and compression extensions fall into three functional categories:

| Category | Extensions | Purpose |
|----------|-----------|---------|
| **Texture Formats** | `KHR_texture_basisu`, `EXT_texture_webp` | Alternative image formats optimized for transmission and GPU usage |
| **Texture Manipulation** | `KHR_texture_transform` | UV coordinate transformation for texture atlasing and mapping control |
| **Data Compression** | `KHR_draco_mesh_compression`, `EXT_meshopt_compression` | Geometry and buffer compression for reduced transmission size |

These extensions operate independently and can be combined. Texture format extensions provide fallback mechanisms to ensure compatibility with clients that don't support specific formats.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/README.md:1-30](), [extensions/2.0/Vendor/EXT_texture_webp/README.md:1-23](), [extensions/2.0/Khronos/KHR_texture_transform/README.md:1-25](), [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:1-30](), [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:1-27]()

## Extension Integration Architecture

```mermaid
graph TB
    subgraph "glTF Root Objects"
        GLTF_ROOT["glTF Root"]
        EXTENSIONS_USED["extensionsUsed array"]
        EXTENSIONS_REQ["extensionsRequired array"]
        TEXTURES["textures array"]
        IMAGES["images array"]
        MESHES["meshes array"]
        BUFFERVIEWS["bufferViews array"]
        BUFFERS["buffers array"]
    end
    
    subgraph "Texture Format Extensions"
        TEX_BASISU["texture.extensions.KHR_texture_basisu<br/>source: image index"]
        TEX_WEBP["texture.extensions.EXT_texture_webp<br/>source: image index"]
        IMAGE_KTX2["image.uri: *.ktx2<br/>mimeType: image/ktx2"]
        IMAGE_WEBP["image.uri: *.webp<br/>mimeType: image/webp"]
    end
    
    subgraph "Texture Manipulation Extension"
        TEX_TRANSFORM["textureInfo.extensions.KHR_texture_transform<br/>offset, rotation, scale, texCoord"]
    end
    
    subgraph "Geometry Compression Extension"
        DRACO["primitive.extensions.KHR_draco_mesh_compression<br/>bufferView, attributes"]
        DRACO_BV["bufferView: compressed data"]
    end
    
    subgraph "Buffer Compression Extension"
        MESHOPT["bufferView.extensions.EXT_meshopt_compression<br/>buffer, byteOffset, byteLength<br/>byteStride, count, mode, filter"]
        MESHOPT_BUF["buffer: compressed data"]
    end
    
    GLTF_ROOT --> EXTENSIONS_USED
    GLTF_ROOT --> EXTENSIONS_REQ
    GLTF_ROOT --> TEXTURES
    GLTF_ROOT --> IMAGES
    GLTF_ROOT --> MESHES
    GLTF_ROOT --> BUFFERVIEWS
    GLTF_ROOT --> BUFFERS
    
    TEXTURES --> TEX_BASISU
    TEXTURES --> TEX_WEBP
    TEXTURES --> TEX_TRANSFORM
    
    TEX_BASISU --> IMAGE_KTX2
    TEX_WEBP --> IMAGE_WEBP
    IMAGE_KTX2 --> IMAGES
    IMAGE_WEBP --> IMAGES
    
    MESHES --> DRACO
    DRACO --> DRACO_BV
    DRACO_BV --> BUFFERVIEWS
    
    BUFFERVIEWS --> MESHOPT
    MESHOPT --> MESHOPT_BUF
    MESHOPT_BUF --> BUFFERS
    
    style TEX_BASISU fill:#f9f9f9
    style TEX_WEBP fill:#f9f9f9
    style TEX_TRANSFORM fill:#f9f9f9
    style DRACO fill:#f9f9f9
    style MESHOPT fill:#f9f9f9
```

**Extension Integration Points in glTF Structure**

This diagram shows how texture and compression extensions integrate into the glTF object hierarchy. Texture format extensions (`KHR_texture_basisu`, `EXT_texture_webp`) extend the `texture` object to reference alternative image formats. The texture manipulation extension (`KHR_texture_transform`) extends any `textureInfo` structure. Geometry compression (`KHR_draco_mesh_compression`) extends `primitive` objects, while buffer compression (`EXT_meshopt_compression`) extends `bufferView` objects.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/README.md:36-69](), [extensions/2.0/Vendor/EXT_texture_webp/README.md:24-74](), [extensions/2.0/Khronos/KHR_texture_transform/README.md:49-68](), [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:32-104](), [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:28-50]()

## Texture Format Extensions

### KHR_texture_basisu

The `KHR_texture_basisu` extension enables the use of KTX v2 images with Basis Universal supercompression, providing efficient GPU texture formats that transcode at runtime to platform-specific block-compressed formats.

#### Basis Universal Format Support

Basis Universal supports two universal texture formats:

| Format | Compression | Use Case | Quality |
|--------|-------------|----------|---------|
| **ETC1S + BasisLZ** | `supercompressionScheme: 1` | Color textures (base color, emissive) | Lower file size, moderate quality |
| **UASTC** | `supercompressionScheme: 0` or `2` (Zstandard) | Non-color data (normal, roughness-metallic) | Higher quality, larger file size |

**ETC1S** uses a lower-quality encoding optimized for compression ratio, suitable for color textures where visual fidelity is less critical. **UASTC** provides higher quality encoding, recommended for non-color textures to avoid artifacts when transcoded to lower-quality GPU formats.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/README.md:140-208]()

#### Texture Type Requirements

The extension defines specific channel configurations for different texture types:

```mermaid
graph LR
    subgraph "Texture Types"
        RGB["RGB Textures<br/>baseColor opaque<br/>normal, emissive<br/>metallic-roughness"]
        RGBA["RGBA Textures<br/>baseColor with alpha"]
        RED["Red Textures<br/>occlusionTexture"]
        RG["Red-Green Textures<br/>Custom attributes"]
    end
    
    subgraph "ETC1S Channels colorModel: KHR_DF_MODEL_ETC1S"
        ETC1S_RGB["KHR_DF_CHANNEL_ETC1S_RGB"]
        ETC1S_RGBA["KHR_DF_CHANNEL_ETC1S_RGB<br/>+ KHR_DF_CHANNEL_ETC1S_AAA"]
        ETC1S_R["KHR_DF_CHANNEL_ETC1S_RRR"]
        ETC1S_RG["KHR_DF_CHANNEL_ETC1S_RRR<br/>+ KHR_DF_CHANNEL_ETC1S_GGG"]
    end
    
    subgraph "UASTC Channels colorModel: KHR_DF_MODEL_UASTC"
        UASTC_RGB["KHR_DF_CHANNEL_UASTC_RGB"]
        UASTC_RGBA["KHR_DF_CHANNEL_UASTC_RGBA"]
        UASTC_R["KHR_DF_CHANNEL_UASTC_RRR"]
        UASTC_RG["KHR_DF_CHANNEL_UASTC_RG"]
    end
    
    RGB --> ETC1S_RGB
    RGB --> UASTC_RGB
    RGBA --> ETC1S_RGBA
    RGBA --> UASTC_RGBA
    RED --> ETC1S_R
    RED --> UASTC_R
    RG --> ETC1S_RG
    RG --> UASTC_RG
```

**Basis Universal Texture Type Encoding**

This diagram maps glTF texture usage patterns to the required Basis Universal DFD (Data Format Descriptor) channel configurations. The encoding differs between ETC1S and UASTC formats, with specific channel identifiers required for each texture type.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/README.md:142-178]()

#### Integration Pattern

The extension adds a `KHR_texture_basisu` object to the `texture.extensions` property:

**With Fallback Image:**
```json
{
    "textures": [{
        "source": 0,
        "extensions": {
            "KHR_texture_basisu": {
                "source": 1
            }
        }
    }],
    "images": [
        { "uri": "image.png" },
        { "uri": "image.ktx2" }
    ]
}
```

**Without Fallback (Required Extension):**
```json
{
    "extensionsRequired": ["KHR_texture_basisu"],
    "textures": [{
        "extensions": {
            "KHR_texture_basisu": {
                "source": 0
            }
        }
    }],
    "images": [
        { "uri": "image.ktx2" }
    ]
}
```

When a fallback is provided, clients that don't support the extension use the PNG/JPEG image referenced by `texture.source`. Clients that support the extension use the KTX2 image instead. The `texture.source` property is omitted when `extensionsRequired` includes `KHR_texture_basisu`.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/README.md:36-134]()

#### JSON Schema Reference

The extension schema defines the texture extension structure:

[extensions/2.0/Khronos/KHR_texture_basisu/schema/texture.KHR_texture_basisu.schema.json:1-16]()

The schema requires a `source` property that references an `image` index. In GLB format, the image must use `mimeType: "image/ktx2"`.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/schema/texture.KHR_texture_basisu.schema.json:1-16]()

### EXT_texture_webp

The `EXT_texture_webp` extension allows glTF assets to use WebP as an image format alternative to PNG and JPEG. WebP typically provides 26% smaller file sizes compared to PNG and 25-34% smaller than JPEG with comparable quality.

#### Integration Pattern

The extension follows the same pattern as `KHR_texture_basisu`, extending the `texture` object:

```json
{
    "textures": [{
        "source": 0,
        "extensions": {
            "EXT_texture_webp": {
                "source": 1
            }
        }
    }],
    "images": [
        { "uri": "image.png" },
        { "uri": "image.webp" }
    ]
}
```

For buffer-stored images, the WebP image uses `mimeType: "image/webp"`:

```json
{
    "images": [
        { "mimeType": "image/png", "bufferView": 1 },
        { "mimeType": "image/webp", "bufferView": 2 }
    ]
}
```

The extension should NOT be in `extensionsRequired` when a fallback image is provided, allowing clients without WebP support to render the asset using the fallback format.

Sources: [extensions/2.0/Vendor/EXT_texture_webp/README.md:24-102]()

#### WebP Format Restrictions

WebP images using extended file format (RFC 9649, Section 2.7) should not contain:
- `ICCP` chunks (color profile information)
- `ANIM` chunks (animation data)
- `EXIF` chunks (metadata)

These chunks are unnecessary for runtime rendering and increase file size.

Sources: [extensions/2.0/Vendor/EXT_texture_webp/README.md:80-87]()

#### JSON Schema Reference

[extensions/2.0/Vendor/EXT_texture_webp/schema/glTF.EXT_texture_webp.schema.json:1-15]()

The schema structure is identical to `KHR_texture_basisu`, with a single `source` property referencing the WebP image index.

Sources: [extensions/2.0/Vendor/EXT_texture_webp/schema/glTF.EXT_texture_webp.schema.json:1-15]()

## Texture Manipulation Extensions

### KHR_texture_transform

The `KHR_texture_transform` extension enables UV coordinate transformation to support texture atlasing, tiling, and other texture mapping optimizations. This reduces GPU texture memory by allowing multiple objects to share a single texture atlas.

#### Transformation Properties

```mermaid
graph TB
    subgraph "Transform Pipeline"
        UV_INPUT["Input UV Coordinates<br/>From vertex attributes"]
        TRANSLATION["Translation Matrix<br/>Offset.x, Offset.y"]
        ROTATION["Rotation Matrix<br/>Angle in radians"]
        SCALE["Scale Matrix<br/>Scale.x, Scale.y"]
        UV_OUTPUT["Transformed UV<br/>matrix * vec3(UV.xy, 1)"]
    end
    
    UV_INPUT --> TRANSLATION
    TRANSLATION --> ROTATION
    ROTATION --> SCALE
    SCALE --> UV_OUTPUT
    
    subgraph "Extension Properties"
        OFFSET["offset: array[2]<br/>Default: [0.0, 0.0]"]
        ROT["rotation: number<br/>Default: 0.0"]
        SCALE_PROP["scale: array[2]<br/>Default: [1.0, 1.0]"]
        TEXCOORD["texCoord: integer<br/>Optional override"]
    end
    
    OFFSET -.defines.-> TRANSLATION
    ROT -.defines.-> ROTATION
    SCALE_PROP -.defines.-> SCALE
    TEXCOORD -.specifies.-> UV_INPUT
```

**UV Transformation Pipeline**

This diagram shows the transformation order applied to UV coordinates. The transformation matrix is computed as `Translation * Rotation * Scale`, then applied to the input UV coordinates. The optional `texCoord` property overrides the parent `textureInfo.texCoord` value when the extension is supported.

Sources: [extensions/2.0/Khronos/KHR_texture_transform/README.md:24-60]()

#### GLSL Implementation

The transformation can be implemented in GLSL as follows:

```glsl
varying in vec2 Uv;
uniform vec2 Offset, Scale;
uniform float Rotation;

mat3 translation = mat3(1,0,0, 0,1,0, Offset.x, Offset.y, 1);
mat3 rotation = mat3(
    cos(Rotation), sin(Rotation), 0,
   -sin(Rotation), cos(Rotation), 0,
                0,             0, 1
);
mat3 scale = mat3(Scale.x,0,0, 0,Scale.y,0, 0,0,1);

mat3 matrix = translation * rotation * scale;
vec2 uvTransformed = ( matrix * vec3(Uv.xy, 1) ).xy;
```

This is equivalent to Unity's `Material#SetTextureOffset`/`Material#SetTextureScale` and Three.js's `Texture#offset`/`Texture#repeat` properties.

Sources: [extensions/2.0/Khronos/KHR_texture_transform/README.md:27-47]()

#### Integration Pattern

The extension extends any `textureInfo` structure (e.g., `material.pbrMetallicRoughness.baseColorTexture`):

**Texture Atlas Example (Lower Left Quadrant):**
```json
{
    "materials": [{
        "emissiveTexture": {
            "index": 0,
            "extensions": {
                "KHR_texture_transform": {
                    "offset": [0, 1],
                    "rotation": 1.57079632679,
                    "scale": [0.5, 0.5]
                }
            }
        }
    }]
}
```

**UV Coordinate Inversion (Bottom-Left Origin):**
```json
{
    "materials": [{
        "emissiveTexture": {
            "index": 0,
            "extensions": {
                "KHR_texture_transform": {
                    "offset": [0, 1],
                    "scale": [1, -1]
                }
            }
        }
    }]
}
```

The extension properties are unbounded, but produce valid results only when the texture sampler's wrap mode is `REPEAT` or when the final UV transformation result is within [0, 1].

Sources: [extensions/2.0/Khronos/KHR_texture_transform/README.md:70-107]()

#### Fallback Strategy

For maximum compatibility, exporters should generate both pre-transform and post-transform UV coordinate sets:
- Use the post-transform UV set in the `textureInfo.texCoord` field (for clients without extension support)
- Use the pre-transform UV set with the extension

This allows rendering on clients that don't support the extension, at the cost of increased file size. If fallback UV sets are too burdensome, either add the extension to `extensionsRequired` or use the same `texCoord` value for both.

Sources: [extensions/2.0/Khronos/KHR_texture_transform/README.md:59-62]()

#### JSON Schema Reference

[extensions/2.0/Khronos/KHR_texture_transform/schema/textureInfo.KHR_texture_transform.schema.json:1-68]()

The schema defines `offset`, `rotation`, `scale`, and `texCoord` properties, all optional with specified defaults.

Sources: [extensions/2.0/Khronos/KHR_texture_transform/README.md:66-68]()

## Geometry Compression Extensions

### KHR_draco_mesh_compression

The `KHR_draco_mesh_compression` extension uses the Draco geometry compression library to compress mesh vertex and index data. Draco provides substantial size reduction through quantization and entropy coding.

#### Compression Scope

```mermaid
graph TB
    subgraph "Uncompressed Primitive"
        PRIM_ATTR["primitive.attributes<br/>POSITION: accessor 11<br/>NORMAL: accessor 12<br/>TEXCOORD_0: accessor 13<br/>WEIGHTS_0: accessor 14<br/>JOINTS_0: accessor 15"]
        PRIM_IND["primitive.indices<br/>accessor 10"]
        PRIM_MODE["primitive.mode: 4<br/>TRIANGLES"]
    end
    
    subgraph "Draco Extension"
        DRACO_EXT["primitive.extensions.KHR_draco_mesh_compression"]
        DRACO_BV["bufferView: 5<br/>Compressed data buffer"]
        DRACO_ATTR["attributes<br/>POSITION: 0<br/>NORMAL: 1<br/>TEXCOORD_0: 2<br/>WEIGHTS_0: 3<br/>JOINTS_0: 4"]
    end
    
    subgraph "Compressed BufferView"
        BV["bufferView 5<br/>buffer: 10<br/>byteOffset: 1024<br/>byteLength: 10000"]
        DRACO_DATA["Compressed Draco Mesh<br/>Bitstream version 2.2"]
    end
    
    PRIM_ATTR -.fallback.-> DRACO_EXT
    PRIM_IND -.fallback.-> DRACO_EXT
    PRIM_MODE --> DRACO_EXT
    
    DRACO_EXT --> DRACO_BV
    DRACO_EXT --> DRACO_ATTR
    DRACO_BV --> BV
    BV --> DRACO_DATA
```

**Draco Compression Integration**

This diagram shows how Draco compression is applied to a primitive. The uncompressed primitive attributes and indices serve as fallback data. The Draco extension references a `bufferView` containing compressed data and maps each attribute to a Draco attribute ID. The primitive's `accessor` properties must match the decompressed data dimensions.

Sources: [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:32-104]()

#### Compression Requirements

The extension has specific restrictions on geometry topology:

| Property | Requirement | Notes |
|----------|-------------|-------|
| `primitive.mode` | `TRIANGLES` (4) or `TRIANGLE_STRIP` (5) | Other topology types not supported |
| `attributes` | Subset of primitive attributes | Extension attributes must be present in primitive |
| `accessor` properties | Match decompressed data | Type, componentType, count must match decoded mesh |
| Vertex order | May differ from uncompressed | Draco reorders vertices; accessors use decompressed order |

Sources: [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:114-142]()

#### Integration Pattern

**With Fallback Data:**
```json
{
    "extensionsUsed": ["KHR_draco_mesh_compression"],
    "meshes": [{
        "primitives": [{
            "attributes": {
                "POSITION": 11,
                "NORMAL": 12,
                "TEXCOORD_0": 13
            },
            "indices": 10,
            "mode": 4,
            "extensions": {
                "KHR_draco_mesh_compression": {
                    "bufferView": 5,
                    "attributes": {
                        "POSITION": 0,
                        "NORMAL": 1,
                        "TEXCOORD_0": 2
                    }
                }
            }
        }]
    }]
}
```

**Without Fallback (Required Extension):**
```json
{
    "extensionsRequired": ["KHR_draco_mesh_compression"],
    "meshes": [{
        "primitives": [{
            "attributes": {
                "POSITION": 11,
                "NORMAL": 12,
                "TEXCOORD_0": 13
            },
            "indices": 10,
            "extensions": {
                "KHR_draco_mesh_compression": {
                    "bufferView": 5,
                    "attributes": {
                        "POSITION": 0,
                        "NORMAL": 1,
                        "TEXCOORD_0": 2
                    }
                }
            }
        }]
    }]
}
```

When `extensionsRequired` includes `KHR_draco_mesh_compression`, the primitive must contain ONLY the compressed data. Loaders that support the extension must ignore the `bufferView` and `byteOffset` properties of the referenced accessors and use the decompressed Draco geometry instead.

Sources: [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:61-134]()

#### Conformance Requirements

Loaders encountering this extension must follow these rules:

1. If `KHR_draco_mesh_compression` is in `extensionsRequired` and the loader doesn't support Draco, **fail loading**
2. If not supported and not in `extensionsRequired`, **ignore the extension** and use fallback data
3. If supported but not processing, **ignore the extension** and use fallback data
4. If supported and processing:
   - Decode the `bufferView` data using a Draco decoder
   - Fill accessors with decompressed data or render directly
   - Process additional attributes not in Draco extension as usual

Sources: [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:123-134]()

#### Implementation Note

To prevent redundant data transmission, exporters should write compressed Draco data into a separate buffer from uncompressed fallback data. Shared data (materials, textures) should use a third buffer. This allows loaders to optimize requests for only necessary buffers.

Draco may change vertex order and count. Exporters should create uncompressed `attributes` and `indices` using data decompressed from the Draco buffer, rather than original source data, to ensure accessor properties are correct for both compressed and uncompressed representations.

Sources: [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:136-142]()

### EXT_meshopt_compression

The `EXT_meshopt_compression` extension provides a generic buffer compression mechanism tailored for glTF binary data types. Unlike Draco, which operates on mesh primitives, meshopt operates on `bufferView` objects, making it suitable for vertex data, index data, animation data, and instance transforms.

#### Compression Modes

```mermaid
graph TB
    subgraph "Compression Modes"
        MODE0["Mode 0: ATTRIBUTES<br/>Exploits similarity between<br/>consecutive elements<br/>Byte-wise delta encoding"]
        MODE1["Mode 1: TRIANGLES<br/>Exploits topological redundancy<br/>Edge FIFO + vertex FIFO<br/>Triangle list only"]
        MODE2["Mode 2: INDICES<br/>Exploits consecutive similarity<br/>Dual baseline tracking<br/>All topology types"]
    end
    
    subgraph "Compression Filters Mode 0 Only"
        FILTER0["NONE: No filter"]
        FILTER1["OCTAHEDRAL: Unit vectors<br/>4-byte or 8-byte<br/>Variable precision"]
        FILTER2["QUATERNION: Rotations<br/>8-byte quaternions<br/>Max-component encoding"]
        FILTER3["EXPONENTIAL: Floats<br/>4-byte values<br/>Variable mantissa"]
    end
    
    subgraph "Use Cases"
        VERTEX["Vertex Attributes<br/>POSITION, NORMAL, TEXCOORD<br/>Morph target deltas"]
        INDICES_TRI["Triangle Indices<br/>mode: TRIANGLES"]
        INDICES_OTHER["Other Indices<br/>TRIANGLE_STRIP, LINES<br/>Sparse accessor indices"]
        ANIM["Animation Data<br/>Input times<br/>Output keyframes"]
        INSTANCE["Instance Transforms<br/>EXT_mesh_gpu_instancing"]
    end
    
    MODE0 --> FILTER0
    MODE0 --> FILTER1
    MODE0 --> FILTER2
    MODE0 --> FILTER3
    
    FILTER0 --> VERTEX
    FILTER1 --> VERTEX
    FILTER2 --> ANIM
    FILTER3 --> ANIM
    MODE0 --> ANIM
    MODE0 --> INSTANCE
    
    MODE1 --> INDICES_TRI
    MODE2 --> INDICES_OTHER
```

**Meshopt Compression Modes and Filters**

This diagram shows the three compression modes and their applicable filters. Mode 0 (ATTRIBUTES) is the most versatile, supporting filters for specialized data types. Mode 1 (TRIANGLES) provides optimal compression for triangle list indices. Mode 2 (INDICES) handles non-triangle topology.

Sources: [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:88-108]()

#### Integration Pattern

The extension extends `bufferView` objects:

```json
{
    "bufferViews": [{
        "buffer": 1,
        "byteOffset": 0,
        "byteLength": 2368,
        "byteStride": 16,
        "target": 34962,
        "extensions": {
            "EXT_meshopt_compression": {
                "buffer": 0,
                "byteOffset": 1024,
                "byteLength": 347,
                "byteStride": 16,
                "mode": "ATTRIBUTES",
                "count": 148
            }
        }
    }]
}
```

The uncompressed buffer is specified by the parent `bufferView.buffer` (fallback for clients without extension support). The compressed data is specified by the extension's `buffer` property. The extension requires `byteStride` and `count` because this information isn't always available on the parent `bufferView` (e.g., for index data).

Sources: [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:28-52]()

#### Mode and Filter Constraints

The extension JSON must satisfy these constraints:

| Constraint | Requirement |
|------------|-------------|
| Parent `byteStride` match | When parent `bufferView.byteStride` is defined, it must equal extension `byteStride` |
| Parent `byteLength` | Must equal `byteStride * count` |
| Mode ATTRIBUTES | `byteStride` divisible by 4, `byteStride <= 256` |
| Mode TRIANGLES | `count` divisible by 3, `byteStride` = 2 or 4, `filter` must be NONE |
| Mode INDICES | `byteStride` = 2 or 4, `filter` must be NONE |
| Filter OCTAHEDRAL | `byteStride` = 4 or 8 |
| Filter QUATERNION | `byteStride` = 8 |
| Filter EXPONENTIAL | `byteStride` divisible by 4 |

Sources: [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:72-82]()

#### Fallback Buffer Pattern

When all `bufferView` objects reference compressed data, the fallback buffer can be a placeholder without a URI:

```json
{
    "buffers": [{
        "byteLength": 1432878
    }]
}
```

The `byteLength` must be sufficient to contain all uncompressed buffer views. This buffer can be tagged as a fallback:

```json
{
    "buffers": [{
        "byteLength": 1432878,
        "extensions": {
            "EXT_meshopt_compression": {
                "fallback": true
            }
        }
    }]
}
```

When a buffer is marked as fallback:
- All references must come from `bufferView` objects with `EXT_meshopt_compression` extension
- No references from `EXT_meshopt_compression` extension JSON to this buffer
- If the buffer has no URI and doesn't refer to GLB binary chunk, `EXT_meshopt_compression` must be in `extensionsRequired`

Sources: [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:116-148]()

#### JSON Schema Reference

**BufferView Extension:**
[extensions/2.0/Vendor/EXT_meshopt_compression/schema/bufferView.EXT_meshopt_compression.schema.json:1-52]()

**Buffer Extension (Fallback Marker):**
[extensions/2.0/Vendor/EXT_meshopt_compression/schema/buffer.EXT_meshopt_compression.schema.json:1-17]()

The bufferView schema defines `buffer`, `byteOffset`, `byteLength`, `byteStride`, `count`, `mode`, and `filter` properties. The buffer schema defines a single `fallback` boolean property.

Sources: [extensions/2.0/Vendor/EXT_meshopt_compression/schema/bufferView.EXT_meshopt_compression.schema.json:1-52](), [extensions/2.0/Vendor/EXT_meshopt_compression/schema/buffer.EXT_meshopt_compression.schema.json:1-17]()

## Compression Strategy Comparison

```mermaid
graph TB
    subgraph "Data Types"
        VERTEX_DATA["Vertex Attributes<br/>POSITION, NORMAL<br/>TEXCOORD, TANGENT"]
        INDEX_TRI["Triangle Indices"]
        INDEX_OTHER["Non-Triangle Indices<br/>TRIANGLE_STRIP, LINES"]
        MORPH["Morph Targets"]
        ANIM_DATA["Animation Keyframes"]
        INSTANCE_DATA["Instance Transforms"]
    end
    
    subgraph "Draco Strategy"
        DRACO_PRIM["Primitive Level<br/>High compression ratio<br/>Reorders vertices<br/>Triangle topology only"]
    end
    
    subgraph "Meshopt Strategy"
        MESHOPT_BV["BufferView Level<br/>Preserves order<br/>Fast decode ~1GB/sec<br/>All topology types"]
        MESHOPT_FILTERS["Specialized Filters<br/>Octahedral normals<br/>Quaternion rotations<br/>Exponential floats"]
    end
    
    VERTEX_DATA --> DRACO_PRIM
    INDEX_TRI --> DRACO_PRIM
    
    VERTEX_DATA --> MESHOPT_BV
    INDEX_TRI --> MESHOPT_BV
    INDEX_OTHER --> MESHOPT_BV
    MORPH --> MESHOPT_BV
    ANIM_DATA --> MESHOPT_BV
    INSTANCE_DATA --> MESHOPT_BV
    
    MESHOPT_BV --> MESHOPT_FILTERS
```

**Compression Extension Strategy Selection**

This diagram compares Draco and meshopt compression strategies. Draco operates at the primitive level with higher compression ratios but is limited to triangle meshes and may reorder vertices. Meshopt operates at the bufferView level with broader applicability (all topology types, animation data, instance data), preserves data order, and provides very fast decompression. Meshopt filters enable compression of specialized data types like unit vectors and quaternions.

Sources: [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:26-142](), [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:16-184]()

## Extension Combinations

These extensions can be combined to optimize different aspects of asset delivery:

**Texture Optimization Stack:**
```json
{
    "extensionsUsed": [
        "KHR_texture_basisu",
        "KHR_texture_transform"
    ],
    "textures": [{
        "extensions": {
            "KHR_texture_basisu": { "source": 1 },
            "KHR_texture_transform": {
                "offset": [0.25, 0.25],
                "scale": [0.5, 0.5]
            }
        }
    }]
}
```

This combines Basis Universal compression with texture atlas mapping for optimal texture memory usage.

**Geometry Optimization Stack:**
```json
{
    "extensionsUsed": [
        "KHR_draco_mesh_compression",
        "EXT_meshopt_compression"
    ],
    "meshes": [{
        "primitives": [{
            "extensions": {
                "KHR_draco_mesh_compression": {
                    "bufferView": 0,
                    "attributes": { "POSITION": 0 }
                }
            }
        }]
    }],
    "bufferViews": [{
        "buffer": 0,
        "extensions": {
            "EXT_meshopt_compression": {
                "buffer": 1,
                "mode": "ATTRIBUTES",
                "count": 1000
            }
        }
    }]
}
```

This stacks Draco compression (primitive level) with meshopt compression (bufferView level) for maximum transmission efficiency, though typically only one geometry compression method is used per asset.

Sources: [extensions/2.0/Khronos/KHR_texture_basisu/README.md:36-69](), [extensions/2.0/Khronos/KHR_texture_transform/README.md:70-89](), [extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md:61-104](), [extensions/2.0/Vendor/EXT_meshopt_compression/README.md:28-52]()

---

# Page: Metadata Extensions

# Metadata Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Khronos/KHR_xmp_json_ld/README.md
- extensions/2.0/Khronos/KHR_xmp_json_ld/schema/KHR_xmp_json_ld.schema.json
- extensions/2.0/Khronos/KHR_xmp_json_ld/schema/glTF.KHR_xmp_json_ld.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/README.md
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/GRIFFEL_bim_data.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/glTF.GRIFFEL_bim_data.schema.json
- extensions/2.0/Vendor/GRIFFEL_bim_data/schema/node.GRIFFEL_bim_data.schema.json
- extensions/Prefixes.md
- extensions/Template.md

</details>



## Purpose and Scope

This document describes glTF extensions that add metadata capabilities to glTF assets. Metadata transmits information about assets (attribution, licensing, creation date) and domain-specific data without affecting asset appearance or rendering behavior. Two primary metadata extensions are covered:

- `KHR_xmp_json_ld`: Embeds XMP (Extensible Metadata Platform) metadata using JSON-LD serialization for attribution, licensing, and general descriptive information
- `GRIFFEL_bim_data`: Stores Building Information Modeling (BIM) data and other domain-specific properties associated with scene nodes

For information about material properties and rendering behavior, see [Material Extensions](#3.2). For extension development guidelines, see [Extension Development](#3.1).

---

## Metadata Extension Architecture

Metadata extensions operate independently from rendering pipeline extensions, adding descriptive or domain-specific information to glTF objects without normative effect on visual output.

### Metadata Extension Types

```mermaid
graph TB
    subgraph "glTF Root"
        ROOT["glTF Root Object"]
        EXT_USED["extensionsUsed"]
        EXT_ROOT["extensions"]
    end
    
    subgraph "KHR_xmp_json_ld"
        XMP_ROOT["KHR_xmp_json_ld<br/>in root extensions"]
        XMP_PACKETS["packets array<br/>JSON-LD metadata"]
        XMP_OBJ["KHR_xmp_json_ld<br/>in object extensions"]
        XMP_REF["packet: index"]
        
        XMP_ROOT --> XMP_PACKETS
        XMP_OBJ --> XMP_REF
        XMP_REF -.references.-> XMP_PACKETS
    end
    
    subgraph "GRIFFEL_bim_data"
        BIM_ROOT["GRIFFEL_bim_data<br/>in root extensions"]
        BIM_DATA["propertyNames<br/>propertyValues<br/>properties<br/>types"]
        BIM_NODE["GRIFFEL_bim_data<br/>in node extensions"]
        BIM_REF["properties: indices<br/>type: index<br/>bufferView: index"]
        
        BIM_ROOT --> BIM_DATA
        BIM_NODE --> BIM_REF
        BIM_REF -.references.-> BIM_DATA
    end
    
    subgraph "Applicable Objects"
        ASSET["asset"]
        SCENE["scene"]
        NODE["node"]
        MESH["mesh"]
        MATERIAL["material"]
        IMAGE["image"]
        ANIMATION["animation"]
    end
    
    ROOT --> EXT_ROOT
    EXT_ROOT --> XMP_ROOT
    EXT_ROOT --> BIM_ROOT
    
    ASSET -.can reference.-> XMP_OBJ
    SCENE -.can reference.-> XMP_OBJ
    NODE -.can reference.-> XMP_OBJ
    NODE -.can reference.-> BIM_NODE
    MESH -.can reference.-> XMP_OBJ
    MATERIAL -.can reference.-> XMP_OBJ
    IMAGE -.can reference.-> XMP_OBJ
    ANIMATION -.can reference.-> XMP_OBJ
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:82-158](), [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:18-24]()

| Extension | Prefix | Applicable Objects | Storage Model | Primary Use Case |
|-----------|--------|-------------------|---------------|------------------|
| `KHR_xmp_json_ld` | KHR (Ratified) | `asset`, `scene`, `node`, `mesh`, `material`, `image`, `animation` | Indirection via packet index | General attribution, licensing, Dublin Core metadata |
| `GRIFFEL_bim_data` | GRIFFEL (Vendor) | `node` | Embedded or external binary file | BIM properties, domain-specific key-value pairs |

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:38-46](), [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:1-24](), [extensions/Prefixes.md:49]()

---

## KHR_xmp_json_ld Extension

The `KHR_xmp_json_ld` extension embeds XMP (Extensible Metadata Platform) metadata conforming to ISO 16684-1 using JSON-LD serialization as specified in ISO 16684-3. XMP is an ISO standard (since 2012) for embedding structured metadata in documents.

### XMP Data Model

```mermaid
graph LR
    subgraph "Root Level Definition"
        ROOT_EXT["extensions.KHR_xmp_json_ld"]
        PACKETS["packets array"]
        PKT["packet object"]
        CONTEXT["@context<br/>namespace mappings"]
        ID["@id<br/>AboutURI"]
        PROPS["XMP properties<br/>prefix:property"]
        
        ROOT_EXT --> PACKETS
        PACKETS --> PKT
        PKT --> CONTEXT
        PKT --> ID
        PKT --> PROPS
    end
    
    subgraph "Object Level Reference"
        OBJ_EXT["object.extensions.KHR_xmp_json_ld"]
        PKT_INDEX["packet: integer"]
        
        OBJ_EXT --> PKT_INDEX
        PKT_INDEX -.index into.-> PACKETS
    end
    
    subgraph "XMP Namespaces"
        DC["dc:<br/>Dublin Core"]
        XMP["xmp:<br/>Basic Descriptive"]
        XMPMM["xmpMM:<br/>Media Management"]
        XMPRIGHTS["xmpRights:<br/>Legal Rights"]
        RDF["rdf:<br/>RDF syntax"]
        
        CONTEXT -.defines.-> DC
        CONTEXT -.defines.-> XMP
        CONTEXT -.defines.-> XMPMM
        CONTEXT -.defines.-> XMPRIGHTS
        CONTEXT -.defines.-> RDF
    end
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:79-159](), [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:660-671]()

### XMP Core Property Types

XMP defines three classes of data types: simple values, structures (JSON objects), and arrays (JSON arrays). The extension specifies precise JSON type mappings for XMP core properties:

| XMP Property Type | JSON Type | Format Notes |
|-------------------|-----------|--------------|
| Boolean | `Boolean` | Native JSON boolean |
| Integer | `Number` | Native JSON number |
| Real | `Number` | Native JSON number |
| Text | `String` | UTF-8 string |
| Date | `String` | ISO 8601 format with timezone |
| Agent Name | `String` | Name or email |
| GUID | `String` | UUID format |
| URI, URL | `String` | Full URI/URL |
| Rational | `String` | "numerator/denominator" |
| MIMEType | `String` | IANA media type |
| Language Alternative | `Object` | `rdf:Alt` with `@language` and `@value` |
| Choice | varies | Value from controlled vocabulary |
| ResourceRef | `Object` | Contains `xmpMM` reference properties |

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:50-78]()

### Defining XMP Metadata Packets

XMP metadata is defined at the glTF root level in an array of packets. Each packet is a self-contained JSON-LD document with a `@context` defining namespace prefixes.

```mermaid
graph TB
    subgraph "Packet Structure"
        PKT["packet object"]
        CTX["@context object"]
        ID_FIELD["@id: empty string"]
        DC_PROPS["Dublin Core properties"]
        XMP_PROPS["XMP properties"]
        CUSTOM["Custom namespace properties"]
        
        PKT --> CTX
        PKT --> ID_FIELD
        PKT --> DC_PROPS
        PKT --> XMP_PROPS
        PKT --> CUSTOM
    end
    
    subgraph "@context Namespace Mappings"
        DC_NS["dc: http://purl.org/dc/elements/1.1/"]
        RDF_NS["rdf: http://www.w3.org/1999/02/22-rdf-syntax-ns#"]
        XMP_NS["xmp: http://ns.adobe.com/xap/1.0/"]
        XMPMM_NS["xmpMM: http://ns.adobe.com/xap/1.0/mm/"]
        
        CTX --> DC_NS
        CTX --> RDF_NS
        CTX --> XMP_NS
        CTX --> XMPMM_NS
    end
    
    subgraph "Dublin Core Example Properties"
        DC_TITLE["dc:title<br/>Language Alternative"]
        DC_CREATOR["dc:creator<br/>Ordered list with @list"]
        DC_CONTRIB["dc:contributor<br/>Unordered set with @set"]
        DC_RIGHTS["dc:rights<br/>Language Alternative"]
        DC_DATE["dc:date<br/>ISO 8601 date"]
        
        DC_PROPS --> DC_TITLE
        DC_PROPS --> DC_CREATOR
        DC_PROPS --> DC_CONTRIB
        DC_PROPS --> DC_RIGHTS
        DC_PROPS --> DC_DATE
    end
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:82-159](), [extensions/2.0/Khronos/KHR_xmp_json_ld/schema/glTF.KHR_xmp_json_ld.schema.json:1-34]()

Example packet definition in glTF root `extensions`:

```json
"extensions": {
  "KHR_xmp_json_ld": {
    "packets": [
      {
        "@context": {
          "dc": "http://purl.org/dc/elements/1.1/",
          "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
        },
        "@id": "",
        "dc:title": {
          "@type": "rdf:Alt",
          "rdf:_1": {
            "@language": "en-us",
            "@value": "MyModel"
          }
        },
        "dc:creator": {
          "@list": ["CreatorName", "CreatorEmail@email.com"]
        }
      }
    ]
  }
}
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:88-159]()

### Instantiating XMP Metadata

Objects reference metadata packets by index via the `packet` property:

```mermaid
graph LR
    MESH["mesh object"]
    MESH_EXT["extensions.KHR_xmp_json_ld"]
    PKT_REF["packet: 0"]
    ROOT_PKTS["root extensions.KHR_xmp_json_ld.packets"]
    PKT_0["packets[0]"]
    
    MESH --> MESH_EXT
    MESH_EXT --> PKT_REF
    PKT_REF -.references.-> ROOT_PKTS
    ROOT_PKTS --> PKT_0
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:161-191](), [extensions/2.0/Khronos/KHR_xmp_json_ld/schema/KHR_xmp_json_ld.schema.json:1-20]()

Example mesh with metadata reference:

```json
{
  "meshes": [
    {
      "extensions": {
        "KHR_xmp_json_ld": {
          "packet": 0
        }
      },
      "primitives": [...]
    }
  ]
}
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:166-191]()

#### Metadata Precedence

When multiple objects reference metadata, precedence follows this hierarchy:

1. Metadata on specific objects (`scene`, `node`, `mesh`, `material`, `image`, `animation`) overrides
2. Metadata on `asset` object (applies to entire glTF)
3. Metadata embedded in referenced resources (e.g., PNG/JPEG embedded XMP) may be ignored by clients

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:194-199]()

### JSON-LD Restrictions

To maintain compatibility with both JSON and JSON-LD parsers, the extension enforces strict restrictions beyond standard JSON-LD:

| Restriction | Rationale |
|-------------|-----------|
| Expanded term definitions forbidden | Simplifies parsing |
| Compact IRIs required (`prefix:suffix`) | ISO 16684-3 compliance |
| `@base` and `@vocab` always ignored | Enforces compact IRIs |
| Namespace prefixes: `A-Z`, `a-z`, `0-9`, `_` only | Compatibility |
| Aliases and multiple prefixes per namespace forbidden | Prevents ambiguity |
| Value objects forbidden except for Language Alternatives | Reduces complexity |
| Arrays must use `@list` (ordered) or `@set` (unordered) parent | Distinguishes order semantics |
| Local contexts forbidden except for language specification | Simplifies processing |
| Language alternatives must use `rdf:Alt` type | ISO 16684-3 compliance |
| Non-string types (`Boolean`, `Integer`, `Real`) use native JSON types | Direct representation |

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:200-214]()

### Lists and Sets

XMP distinguishes ordered lists from unordered sets. JSON arrays are always ordered (RFC-7159), so the extension requires explicit `@list` or `@set` wrappers:

```mermaid
graph TB
    subgraph "Ordered List - @list"
        LIST_PROP["dc:creator"]
        LIST_WRAP["@list object"]
        LIST_ARRAY["array: ordered"]
        
        LIST_PROP --> LIST_WRAP
        LIST_WRAP --> LIST_ARRAY
    end
    
    subgraph "Unordered Set - @set"
        SET_PROP["dc:contributor"]
        SET_WRAP["@set object"]
        SET_ARRAY["array: unordered"]
        
        SET_PROP --> SET_WRAP
        SET_WRAP --> SET_ARRAY
    end
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:221-294]()

Example with ordered list:
```json
"dc:creator": {
  "@list": ["FirstCreator", "SecondCreator"]
}
```

Example with unordered set:
```json
"dc:contributor": {
  "@set": ["Contributor1", "Contributor2", "Contributor3"]
}
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:230-294]()

### Language Alternatives

Language alternatives enable internationalization using `rdf:Alt` type with indexed `rdf:_N` properties containing `@language` and `@value`:

```mermaid
graph TB
    TITLE["dc:title property"]
    TYPE["@type: rdf:Alt"]
    ALT1["rdf:_1 object"]
    LANG1["@language: en-us"]
    VAL1["@value: My Model"]
    ALT2["rdf:_2 object"]
    LANG2["@language: it-it"]
    VAL2["@value: Mio Modello"]
    
    TITLE --> TYPE
    TITLE --> ALT1
    TITLE --> ALT2
    ALT1 --> LANG1
    ALT1 --> VAL1
    ALT2 --> LANG2
    ALT2 --> VAL2
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:296-373]()

Example with multiple languages:
```json
"dc:title": {
  "@type": "rdf:Alt",
  "rdf:_1": {
    "@language": "en-us",
    "@value": "My Model"
  },
  "rdf:_2": {
    "@language": "it-it",
    "@value": "Mio Modello"
  }
}
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:337-373]()

### Transferring and Merging Metadata

When copying glTF objects between files, associated metadata packets must be copied to the destination's `packets` array. Namespace normalization is required when merging:

```mermaid
graph LR
    subgraph "Source File 1"
        SRC1["mesh with packet 0"]
        PKT1["packets[0] with dc namespace"]
    end
    
    subgraph "Source File 2"
        SRC2["mesh with packet 0"]
        PKT2["packets[0] with dc11 namespace"]
    end
    
    subgraph "Destination File"
        DST1["mesh with packet 0"]
        DST2["mesh with packet 1"]
        DPKT1["packets[0] normalized to dc"]
        DPKT2["packets[1] normalized to dc"]
    end
    
    SRC1 --> DST1
    PKT1 --> DPKT1
    SRC2 --> DST2
    PKT2 -.normalize namespace.-> DPKT2
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:375-502]()

For composite documents derived from multiple sources, use `xmpMM` namespace (ISO 16684-1§8.6) with `Pantry` and `Ingredients` to track provenance:

```json
{
  "xmpMM:Pantry": [
    {
      "xmpMM:DocumentID": "62bc2623-968e-4b09-8174-02dc53d6b856",
      "xmpMM:InstanceID": "1a33a91f-7351-471e-9b6c-24bca3213d2a",
      "dc:title": {...}
    }
  ],
  "xmpMM:Ingredients": [
    {
      "xmpMM:DocumentID": "62bc2623-968e-4b09-8174-02dc53d6b856",
      "xmpMM:InstanceID": "1a33a91f-7351-471e-9b6c-24bca3213d2a"
    }
  ]
}
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:504-649]()

### Recommended XMP Namespaces

| Prefix | Namespace URI | Usage |
|--------|---------------|-------|
| `dc` | `http://purl.org/dc/elements/1.1/` | Dublin Core (title, creator, rights, etc.) |
| `xmp` | `http://ns.adobe.com/xap/1.0/` | Basic descriptive information |
| `xmpMM` | `http://ns.adobe.com/xap/1.0/mm/` | Media management, DAM systems |
| `stRef` | `http://ns.adobe.com/xap/1.0/sType/ResourceRef#` | References for `xmpMM:DerivedFrom`, `Ingredients` |
| `stEvt` | `http://ns.adobe.com/xap/1.0/sType/ResourceEvent#` | History events for `xmpMM:History` |
| `xmpRights` | `http://ns.adobe.com/xap/1.0/rights/` | Legal restrictions |
| `rdf` | `http://www.w3.org/1999/02/22-rdf-syntax-ns#` | RDF syntax (Language Alternatives) |

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:658-671]()

---

## GRIFFEL_bim_data Extension

The `GRIFFEL_bim_data` vendor extension stores domain-specific metadata as key-value pairs attached to glTF nodes. Originally developed for Building Information Modeling (BIM) in architecture, engineering, and construction (AEC) workflows, it is suitable for any domain requiring large amounts of structured metadata beyond the standard `extras` property.

### Data Model

```mermaid
graph TB
    subgraph "Root Level Collections"
        ROOT_EXT["extensions.GRIFFEL_bim_data"]
        PROP_NAMES["propertyNames array<br/>unique name strings"]
        PROP_VALUES["propertyValues array<br/>unique value strings"]
        PROPERTIES["properties array<br/>name-value pairs"]
        TYPES["types array<br/>property sets"]
        
        ROOT_EXT --> PROP_NAMES
        ROOT_EXT --> PROP_VALUES
        ROOT_EXT --> PROPERTIES
        ROOT_EXT --> TYPES
    end
    
    subgraph "Property Definition"
        PROP["property object"]
        PROP_NAME_IDX["name: index into propertyNames"]
        PROP_VAL_IDX["value: index into propertyValues"]
        
        PROP --> PROP_NAME_IDX
        PROP --> PROP_VAL_IDX
        PROP_NAME_IDX -.index.-> PROP_NAMES
        PROP_VAL_IDX -.index.-> PROP_VALUES
    end
    
    subgraph "Type Definition"
        TYPE["type object"]
        TYPE_NAME["name: optional string"]
        TYPE_PROPS["properties: array of indices"]
        
        TYPE --> TYPE_NAME
        TYPE --> TYPE_PROPS
        TYPE_PROPS -.indices.-> PROPERTIES
    end
    
    subgraph "Node Reference"
        NODE_EXT["node.extensions.GRIFFEL_bim_data"]
        NODE_PROPS["properties: indices<br/>instance properties"]
        NODE_TYPE["type: index<br/>common properties"]
        BUFFER_VIEW["bufferView: index<br/>external data"]
        
        NODE_EXT --> NODE_PROPS
        NODE_EXT --> NODE_TYPE
        NODE_EXT --> BUFFER_VIEW
        
        NODE_PROPS -.override.-> TYPE_PROPS
        NODE_TYPE -.index.-> TYPES
        BUFFER_VIEW -.loads from.-> EXT_FILE["external .meta file<br/>MessagePack format"]
    end
    
    PROPERTIES --> PROP
```

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:54-70](), [extensions/2.0/Vendor/GRIFFEL_bim_data/schema/glTF.GRIFFEL_bim_data.schema.json:1-79]()

The extension uses an indirection pattern to minimize storage by storing unique property names and values only once:

1. **propertyNames**: Array of unique property name strings
2. **propertyValues**: Array of unique property value strings
3. **properties**: Array of property objects, each with `name` and `value` indices pointing to the above arrays
4. **types**: Optional array of property sets that are common across multiple nodes

Nodes reference properties and types by index. Instance properties on nodes override type properties with the same key.

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:54-70]()

### Example Data Structure

Consider two timber doors: both 900mm wide, one 2.1m high, one 2.4m high, both timber material.

```mermaid
graph TB
    subgraph "Shared Type"
        TYPE0["types[0]"]
        TYPE_PROPS["properties: [1, 2]"]
        PROP1["properties[1]<br/>Width-900mm"]
        PROP2["properties[2]<br/>Material-Timber"]
        
        TYPE0 --> TYPE_PROPS
        TYPE_PROPS --> PROP1
        TYPE_PROPS --> PROP2
    end
    
    subgraph "Door 1 Instance"
        NODE1["node: Door 1"]
        NODE1_EXT["extensions.GRIFFEL_bim_data"]
        NODE1_PROPS["properties: [0]"]
        NODE1_TYPE["type: 0"]
        PROP0["properties[0]<br/>Height-2.1m"]
        
        NODE1 --> NODE1_EXT
        NODE1_EXT --> NODE1_PROPS
        NODE1_EXT --> NODE1_TYPE
        NODE1_PROPS --> PROP0
        NODE1_TYPE --> TYPE0
    end
    
    subgraph "Door 2 Instance"
        NODE2["node: Door 2"]
        NODE2_EXT["extensions.GRIFFEL_bim_data"]
        NODE2_PROPS["properties: [3]"]
        NODE2_TYPE["type: 0"]
        PROP3["properties[3]<br/>Height-2.4m"]
        
        NODE2 --> NODE2_EXT
        NODE2_EXT --> NODE2_PROPS
        NODE2_EXT --> NODE2_TYPE
        NODE2_PROPS --> PROP3
        NODE2_TYPE --> TYPE0
    end
```

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:60-70]()

### Storage Options

The extension supports two storage modes:

#### Embedded Storage

Properties stored directly in glTF JSON at root level. Nodes reference properties via `properties` and `type` fields:

```json
{
  "nodes": [
    {
      "name": "Door 1",
      "extensions": {
        "GRIFFEL_bim_data": {
          "properties": [0],
          "type": 0
        }
      }
    }
  ],
  "extensions": {
    "GRIFFEL_bim_data": {
      "propertyNames": ["Height", "Width", "Material"],
      "propertyValues": ["2.1 m", "900 mm", "Timber"],
      "properties": [
        {"name": 0, "value": 0},
        {"name": 1, "value": 1},
        {"name": 2, "value": 2}
      ],
      "types": [
        {"properties": [1, 2]}
      ]
    }
  }
}
```

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:76-143]()

#### External Binary Storage

For large datasets, properties can be stored in a separate `.meta` file referenced via `bufferView`. The file is serialized using MessagePack format and includes a `nodeProperties` field mapping node indices to their properties:

```mermaid
graph LR
    NODE["node with bufferView: 99"]
    BUFVIEW["bufferViews[99]"]
    BUFFER["buffers[1]<br/>uri: projectName.meta"]
    META_FILE["projectName.meta<br/>MessagePack serialized"]
    NODE_PROPS["nodeProperties array<br/>maps node index to properties"]
    
    NODE --> BUFVIEW
    BUFVIEW --> BUFFER
    BUFFER --> META_FILE
    META_FILE --> NODE_PROPS
```

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:145-208](), [extensions/2.0/Vendor/GRIFFEL_bim_data/schema/GRIFFEL_bim_data.schema.json:1-113]()

External file structure (MessagePack serialized):
```json
{
  "nodeProperties": [
    {
      "node": 0,
      "properties": [0],
      "type": 0
    }
  ],
  "propertyNames": [...],
  "propertyValues": [...],
  "properties": [...],
  "types": [...]
}
```

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:188-207]()

MessagePack serialization is mandatory for external files to achieve optimal file size and deserialization performance.

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:149]()

### Schema Definitions

The extension provides three schema files:

| Schema File | Purpose |
|-------------|---------|
| `glTF.GRIFFEL_bim_data.schema.json` | Root-level extension structure (embedded mode) |
| `node.GRIFFEL_bim_data.schema.json` | Node-level extension (references to data) |
| `GRIFFEL_bim_data.schema.json` | Standalone format with `nodeProperties` (external file mode) |

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:213-225](), [extensions/2.0/Vendor/GRIFFEL_bim_data/schema/glTF.GRIFFEL_bim_data.schema.json:1-79](), [extensions/2.0/Vendor/GRIFFEL_bim_data/schema/node.GRIFFEL_bim_data.schema.json:1-34](), [extensions/2.0/Vendor/GRIFFEL_bim_data/schema/GRIFFEL_bim_data.schema.json:1-113]()

### Implementation Behavior

When processing nodes with `GRIFFEL_bim_data`:

- If extension specifies `properties` or `type`: read from glTF JSON
- If extension specifies `bufferView`: load from external `.meta` file via buffer reference
- Nodes can have both embedded and external data
- Embedded values have higher priority than external values (external may be obsolete)
- Cross-references between embedded and external data are not allowed
- Instance properties override type properties with the same key

**Sources:** [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:210-211]()

---

## Integration Patterns

### Metadata Application Workflow

```mermaid
graph TB
    subgraph "Asset Creation"
        DCC["DCC Tool Export"]
        METADATA["Metadata Assignment"]
    end
    
    subgraph "glTF Structure"
        ROOT["glTF Root"]
        ASSET["asset object"]
        OBJECTS["scenes, nodes, meshes<br/>materials, images, animations"]
    end
    
    subgraph "XMP Metadata Path"
        XMP_PACKETS["KHR_xmp_json_ld.packets<br/>at root"]
        XMP_REF["packet index reference<br/>in object extensions"]
        
        XMP_PACKETS -.precedence.-> XMP_REF
        ASSET -.global metadata.-> XMP_REF
        OBJECTS -.specific metadata.-> XMP_REF
    end
    
    subgraph "BIM Data Path"
        BIM_ROOT["GRIFFEL_bim_data<br/>at root"]
        BIM_EXTERNAL["external .meta file<br/>MessagePack"]
        BIM_NODE["node extensions"]
        
        BIM_ROOT -.embedded option.-> BIM_NODE
        BIM_EXTERNAL -.external option.-> BIM_NODE
    end
    
    DCC --> METADATA
    METADATA --> ROOT
    ROOT --> ASSET
    ROOT --> OBJECTS
    
    ROOT --> XMP_PACKETS
    ROOT --> BIM_ROOT
    
    OBJECTS --> XMP_REF
    OBJECTS --> BIM_NODE
```

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:161-199](), [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:71-211]()

### Usage Guidelines

| Scenario | Recommended Extension | Rationale |
|----------|----------------------|-----------|
| Attribution, licensing, copyright | `KHR_xmp_json_ld` | Industry-standard XMP metadata |
| Asset creation date, creator | `KHR_xmp_json_ld` with Dublin Core | Standard `dc:creator`, `dc:date` properties |
| Multi-language descriptions | `KHR_xmp_json_ld` | Language Alternative support |
| Media management, version tracking | `KHR_xmp_json_ld` with `xmpMM` | Digital Asset Management integration |
| BIM properties (dimensions, materials) | `GRIFFEL_bim_data` | Optimized for large property sets |
| Domain-specific node properties | `GRIFFEL_bim_data` | Efficient indirection storage |
| Small amounts of custom data | glTF `extras` | Simpler than extension |

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:38-46](), [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:18-24]()

### Metadata Visibility Recommendations

For viewers displaying metadata to users:

1. Display metadata from `asset` object for global asset information
2. Optionally display metadata from selected objects (`mesh`, `material`, `node`)
3. Prioritize object-specific metadata over `asset` metadata (precedence rule)
4. Consider ignoring metadata embedded in referenced resources (e.g., PNG XMP)

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:651-657]()

### Extension Registration

Both metadata extensions follow the glTF extension prefix system:

- `KHR_xmp_json_ld`: Ratified Khronos extension (KHR prefix)
- `GRIFFEL_bim_data`: Vendor extension (GRIFFEL prefix registered in [extensions/Prefixes.md:49]())

Metadata extensions typically do not require `extensionsRequired` because they have no normative rendering effect. Clients may safely ignore them.

**Sources:** [extensions/Prefixes.md:1-17](), [extensions/Prefixes.md:49](), [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:27-31](), [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:10-12]()

---

## Comparison Table

| Feature | KHR_xmp_json_ld | GRIFFEL_bim_data |
|---------|-----------------|------------------|
| **Status** | Ratified | Draft (Vendor) |
| **Primary Use Case** | General attribution, licensing | BIM/domain-specific properties |
| **Data Model** | XMP namespaced properties | Key-value pairs with types |
| **Format** | JSON-LD (ISO 16684-3) | Custom JSON or MessagePack |
| **Applicable Objects** | `asset`, `scene`, `node`, `mesh`, `material`, `image`, `animation` | `node` only |
| **Storage** | Embedded in glTF JSON | Embedded or external binary |
| **Indirection** | Packet array with index references | Property/type arrays with index references |
| **Internationalization** | Language Alternatives via `rdf:Alt` | None (string values only) |
| **Complexity** | Higher (JSON-LD restrictions) | Lower (simple key-value) |
| **File Size Optimization** | Moderate (packet reuse) | High (deduplication + MessagePack) |
| **Standard Compliance** | ISO 16684-1, ISO 16684-3 | None |

**Sources:** [extensions/2.0/Khronos/KHR_xmp_json_ld/README.md:1-731](), [extensions/2.0/Vendor/GRIFFEL_bim_data/README.md:1-235]()

---

# Page: Lighting and Rendering Extensions

# Lighting and Rendering Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Khronos/KHR_draco_mesh_compression/README.md
- extensions/2.0/Khronos/KHR_lights_punctual/README.md
- extensions/2.0/Khronos/KHR_materials_variants/README.md
- extensions/2.0/Khronos/KHR_materials_variants/schema/glTF.KHR_materials_variants.schema.json
- extensions/2.0/Khronos/KHR_materials_variants/schema/mesh.primitive.KHR_materials_variants.schema.json
- extensions/2.0/Khronos/KHR_texture_basisu/README.md
- extensions/2.0/Khronos/KHR_texture_basisu/schema/texture.KHR_texture_basisu.schema.json
- extensions/2.0/Khronos/KHR_texture_transform/README.md
- extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md
- extensions/2.0/Vendor/EXT_mesh_gpu_instancing/schema/glTF.EXT_mesh_gpu_instancing.schema.json
- extensions/2.0/Vendor/EXT_meshopt_compression/README.md
- extensions/2.0/Vendor/EXT_meshopt_compression/schema/buffer.EXT_meshopt_compression.schema.json
- extensions/2.0/Vendor/EXT_meshopt_compression/schema/bufferView.EXT_meshopt_compression.schema.json
- extensions/2.0/Vendor/EXT_texture_webp/README.md
- extensions/2.0/Vendor/EXT_texture_webp/schema/glTF.EXT_texture_webp.schema.json

</details>



This page documents glTF extensions that enhance scene lighting, material presentation, and rendering performance. These extensions provide capabilities for defining light sources, switching material configurations at runtime, simplifying shading models, and optimizing draw calls through GPU instancing.

## Overview of Lighting and Rendering Extensions

The glTF 2.0 core specification provides a PBR material model but does not include built-in light definitions or runtime material switching mechanisms. The extensions covered in this document address these capabilities:

1. **Scene Lighting** - `KHR_lights_punctual` for point, spot, and directional lights
2. **Material Variants** - `KHR_materials_variants` for runtime material configurations
3. **Simplified Shading** - `KHR_materials_unlit` for non-PBR rendering
4. **Rendering Optimization** - `EXT_mesh_gpu_instancing` for efficient rendering of repeated meshes

Lighting and Rendering Extensions Architecture

```mermaid
graph TB
    subgraph "Core glTF"
        Scene["scene"]
        Node["node"]
        Mesh["mesh"]
        Material["material<br>(PBR metallic-roughness)"]
    end
    
    subgraph "Lighting Extensions"
        KHR_lights["KHR_lights_punctual"]
        LightTypes["Light Types:<br>- directional<br>- point<br>- spot"]
        KHR_lights --> LightTypes
    end
    
    subgraph "Material Extensions"
        KHR_variants["KHR_materials_variants"]
        VariantDef["Variant Definitions<br>+ Material Mappings"]
        KHR_variants --> VariantDef
        
        KHR_unlit["KHR_materials_unlit"]
        UnlitMode["Disables lighting<br>Uses baseColor only"]
        KHR_unlit --> UnlitMode
    end
    
    subgraph "Rendering Optimization"
        EXT_instancing["EXT_mesh_gpu_instancing"]
        InstAttribs["Instance Attributes:<br>- TRANSLATION<br>- ROTATION<br>- SCALE"]
        EXT_instancing --> InstAttribs
    end
    
    Node --> KHR_lights
    Mesh --> KHR_variants
    Material --> KHR_unlit
    Node --> EXT_instancing
    
    Scene --> Node
    Node --> Mesh
    Mesh --> Material
```

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:26-36](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:33-35](), [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:17-19]()

## Scene Lighting with KHR_lights_punctual

The `KHR_lights_punctual` extension defines a set of light sources that can be placed within a glTF scene. This extension is essential for creating realistic lighting in 3D environments, as the core glTF specification does not include built-in light definitions.

### Punctual Light Types

The extension defines three types of "punctual" lights, which are infinitely small points that emit light in well-defined directions and intensities:

| Light Type | Description | Key Properties |
|------------|-------------|----------------|
| Directional | Emits light in a specific direction from an infinitely far source | `color`, `intensity` |
| Point | Emits light in all directions from a specific position | `color`, `intensity`, `range` |
| Spot | Emits light in a cone in a specific direction | `color`, `intensity`, `range`, `innerConeAngle`, `outerConeAngle` |

```mermaid
graph TD
    subgraph "KHR_lights_punctual"
        Lights["lights[]"] --> D["Directional Light"]
        Lights --> P["Point Light"]
        Lights --> S["Spot Light"]
        
        D --> DProps["Properties:<br>- color<br>- intensity<br>- type: 'directional'"]
        P --> PProps["Properties:<br>- color<br>- intensity<br>- range<br>- type: 'point'"]
        S --> SProps["Properties:<br>- color<br>- intensity<br>- range<br>- type: 'spot'<br>- spot: {innerConeAngle, outerConeAngle}"]
    end
    
    subgraph "glTF Node"
        Node["node"] --> NodeExt["extensions.KHR_lights_punctual"]
        NodeExt --> LightRef["light: index"]
    end
    
    LightRef -.-> Lights
```

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:32-32](), [extensions/2.0/Khronos/KHR_lights_punctual/README.md:82-93](), [extensions/2.0/Khronos/KHR_lights_punctual/README.md:108-152]()

### Integration with Scene Hierarchy

Lights are attached to nodes in the glTF scene graph and inherit the node's transform. The light's position, direction, and orientation are determined by the node's world transform:

- For directional and spot lights, the default direction is along the negative Z-axis (0, 0, -1)
- Point and spot lights use the node's position as the light source location
- Node scale affects the light's transform but not properties like `range` or `intensity`

```mermaid
graph TD
    subgraph "Scene Graph"
        Scene["scene"] --> Node1["node (Root)"]
        Node1 --> Node2["node (with Light)"]
        Node2 --> NodeMesh["mesh"]
    end
    
    subgraph "Light Definition"
        TopLevel["glTF.extensions.KHR_lights_punctual"] --> LightsArray["lights[]"]
        LightsArray --> Light0["light[0]<br>- type: 'spot'<br>- color: [1,1,1]<br>- intensity: 1.0"]
    end
    
    subgraph "Node Reference"
        Node2 --> NodeExt["extensions.KHR_lights_punctual"]
        NodeExt --> LightRef["light: 0"]
    end
    
    LightRef -.-> Light0
```

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:62-78](), [extensions/2.0/Khronos/KHR_lights_punctual/README.md:40-59]()

### Light Properties and Behavior

All light types share common properties such as `color` and `intensity`, while specific light types have additional properties:

```mermaid
classDiagram
    class BaseLight {
        +string name
        +array[3] color
        +number intensity
        +string type
    }
    
    class DirectionalLight {
        +type = "directional"
        +illuminance in lux
    }
    
    class PointLight {
        +type = "point"
        +number range
        +intensity in candela
    }
    
    class SpotLight {
        +type = "spot"
        +number range
        +object spot
        +intensity in candela
    }
    
    class SpotProperties {
        +number innerConeAngle
        +number outerConeAngle
    }
    
    BaseLight <|-- DirectionalLight
    BaseLight <|-- PointLight
    BaseLight <|-- SpotLight
    SpotLight *-- SpotProperties : contains
```

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:85-93](), [extensions/2.0/Khronos/KHR_lights_punctual/README.md:108-128](), [extensions/2.0/Khronos/KHR_lights_punctual/README.md:150-152]()

Point and spot lights follow physically-based attenuation with distance according to the inverse square law. When the optional `range` property is specified, the light's intensity is considered zero beyond that distance, which enables important rendering optimizations.

The spot light's `innerConeAngle` and `outerConeAngle` define a smooth falloff area between full intensity and zero intensity.

## Material Variants with KHR_materials_variants

### KHR_materials_variants Extension

The `KHR_materials_variants` extension enables defining multiple material variants for a set of geometry nodes in a glTF document. This is particularly useful for digital commerce applications where users can switch between different colors or materials for a product.

```mermaid
graph TD
    subgraph "Root Extension"
        GlTF["glTF Root"] --> RootExt["extensions.KHR_materials_variants"]
        RootExt --> Variants["variants[]"]
        Variants --> Variant1["variant[0]:<br>name: 'Yellow Sneaker'"]
        Variants --> Variant2["variant[1]:<br>name: 'Red Sneaker'"]
        Variants --> VariantN["...more variants"]
    end
    
    subgraph "Primitive Mappings"
        Mesh["mesh"] --> Primitive["primitive"]
        Primitive --> PrimExt["extensions.KHR_materials_variants"]
        PrimExt --> Mappings["mappings[]"]
        
        Mappings --> Mapping1["mapping[0]:<br>material: 2<br>variants: [0, 3]"]
        Mappings --> Mapping2["mapping[1]:<br>material: 4<br>variants: [1]"]
        Mappings --> MappingN["...more mappings"]
    end
    
    Mapping1 -.-> Variant1
    Mapping2 -.-> Variant2
```

Sources: [extensions/2.0/Khronos/KHR_materials_variants/README.md:33-35](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:56-77](), [extensions/2.0/Khronos/KHR_materials_variants/schema/glTF.KHR_materials_variants.schema.json:7-32](), [extensions/2.0/Khronos/KHR_materials_variants/schema/mesh.primitive.KHR_materials_variants.schema.json:7-44]()

The extension works in two parts:

1. **Variants Definition** - At the root level, an array of variant objects with unique names
2. **Material Mappings** - At the primitive level, mappings between variants and specific materials

The material mapping system allows primitives to use different materials based on the active variant. Each mapping specifies a material index and an array of variant indices that should use that material. When a viewer activates a specific variant, all primitives with mappings for that variant will apply the associated material.

```mermaid
sequenceDiagram
    participant App as Application
    participant Renderer as Rendering Engine
    participant Model as glTF Model
    
    App->>Model: Load glTF with KHR_materials_variants
    Model-->>App: Model loaded with variant metadata
    
    App->>App: User selects "Red Sneaker" variant
    App->>Renderer: Set active variant to "Red Sneaker"
    
    Renderer->>Model: Find all primitives with mappings for variant
    Model-->>Renderer: Return material mappings
    
    loop For each primitive with mapping
        Renderer->>Renderer: Apply mapped material to primitive
    end
    
    Renderer->>App: Render with updated materials
```

Sources: [extensions/2.0/Khronos/KHR_materials_variants/README.md:40-54](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:91-150]()

## Simplified Rendering with KHR_materials_unlit

The `KHR_materials_unlit` extension defines an unlit shading model where materials are rendered without lighting calculations. This is useful for specific rendering scenarios such as:

- Pre-lit or baked lighting models
- Stylized non-photorealistic rendering
- UI elements and overlays
- Skyboxes and environment maps
- Particle effects

When `KHR_materials_unlit` is applied to a material, the renderer:

1. Disables all lighting calculations (ignoring all light sources)
2. Uses only the material's `baseColor` property (from `pbrMetallicRoughness`)
3. Ignores `metallic`, `roughness`, and physically-based shading properties
4. Applies `emissive` texture/factor if present
5. Respects `alphaMode` and `alphaCutoff` for transparency handling

KHR_materials_unlit Integration

```mermaid
graph LR
    subgraph "Material Definition"
        Material["material"] --> PBR["pbrMetallicRoughness"]
        PBR --> BaseColor["baseColorTexture<br>baseColorFactor"]
        PBR --> Metallic["metallicFactor<br>(ignored)"]
        PBR --> Roughness["roughnessFactor<br>(ignored)"]
        
        Material --> Emissive["emissiveTexture<br>emissiveFactor<br>(still applied)"]
        Material --> Alpha["alphaMode<br>alphaCutoff<br>(still applied)"]
        
        Material --> MatExt["extensions.KHR_materials_unlit"]
        MatExt --> Empty["{}<br>(empty object)"]
    end
    
    subgraph "Rendering Pipeline"
        Shader["Unlit Shader"] --> Output["finalColor =<br>baseColor + emissive"]
        Lights["Light Sources<br>(ignored)"] -.x.- Shader
    end
```

The extension is defined as an empty object in the material's `extensions` property, serving as a flag to enable unlit rendering. This extension is mutually exclusive with physically-based lighting extensions such as `KHR_materials_transmission`, `KHR_materials_clearcoat`, and others that modify the PBR shading model.

Sources: Based on Diagram 6 from the architectural overview

## GPU Instancing with EXT_mesh_gpu_instancing

The `EXT_mesh_gpu_instancing` extension enables efficient rendering of multiple copies of a mesh using GPU instancing, which significantly reduces draw call overhead and improves rendering performance for repeated geometry.

### Extension Structure

The extension is applied to nodes that contain a mesh, specifying instance attributes that define per-instance transformations and custom data. Each instance attribute references an accessor containing the per-instance data.

EXT_mesh_gpu_instancing Node Extension

```mermaid
graph TD
    subgraph "Node with Instancing"
        Node["node"] --> NodeMesh["mesh: meshIndex"]
        Node --> NodeTransform["transform<br>(TRS or matrix)"]
        Node --> NodeExt["extensions.EXT_mesh_gpu_instancing"]
        
        NodeExt --> Attributes["attributes"]
        Attributes --> Translation["TRANSLATION: accessorIndex"]
        Attributes --> Rotation["ROTATION: accessorIndex"]
        Attributes --> Scale["SCALE: accessorIndex"]
        Attributes --> CustomAttrib["_ID: accessorIndex<br>_COLOR: accessorIndex<br>(application-specific)"]
    end
    
    subgraph "Accessor Data"
        TransAccessor["accessor<br>(VEC3, FLOAT)"] --> TransData["Instance Positions"]
        RotAccessor["accessor<br>(VEC4, FLOAT/normalized)"] --> RotData["Instance Rotations<br>(quaternions)"]
        ScaleAccessor["accessor<br>(VEC3, FLOAT)"] --> ScaleData["Instance Scales"]
    end
    
    Translation -.-> TransAccessor
    Rotation -.-> RotAccessor
    Scale -.-> ScaleAccessor
```

Sources: [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:23-45](), [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/schema/glTF.EXT_mesh_gpu_instancing.schema.json:5-19]()

### Instance Attributes

Valid instance attributes and their accessor requirements:

| Attribute | Accessor Type | Component Type | Description |
|-----------|---------------|----------------|-------------|
| `TRANSLATION` | `VEC3` | `FLOAT` (5126) | XYZ translation vector |
| `ROTATION` | `VEC4` | `FLOAT` (5126), `BYTE` normalized (5120), `SHORT` normalized (5122) | XYZW rotation quaternion |
| `SCALE` | `VEC3` | `FLOAT` (5126) | XYZ scale vector |

All attribute accessors in a node must have the same `count`, which defines the number of instances to render. Custom attributes may be prefixed with underscore (e.g., `_ID`, `_COLOR`) for application-specific effects.

Sources: [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:48-56]()

### Transformation Order

The final world position of each instance vertex is computed by combining node and instance transformations:

```
InstanceXform = Translation * Rotation * Scale
NodeWorldXform = RootXform * ... * ParentLocalXform * NodeLocalXform
WorldPosition = NodeWorldXform * InstanceXform * VertexPosition
```

The instance transform is applied first to vertex positions, followed by the node's world transform. This ordering matches the standard glTF node transformation hierarchy.

Sources: [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:63-76]()

### Use Cases and Limitations

GPU instancing is optimized for rendering many copies of the same mesh with varying transformations. Typical use cases include:

- Trees, grass, and vegetation in large environments
- Road signs, street furniture, and architectural details
- Particle systems and special effects
- Repeated mechanical components

The extension does not support per-instance material variations or animation. For these advanced scenarios, custom instance attributes can be used to implement application-specific rendering logic.

When implementing GPU instancing, consider frustum culling strategies. Instances are drawn as a batch, so grouping instances spatially (using multiple nodes with the extension) allows efficient culling of instance groups that are outside the view frustum.

Sources: [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:88-95]()

## Integration Patterns and Best Practices

### Extension Fallbacks

Extensions in this category handle fallbacks differently based on their impact on rendering:

| Extension | Fallback Behavior | Recommendation |
|-----------|-------------------|----------------|
| `KHR_lights_punctual` | Scene renders without lights | List in `extensionsUsed` only; provide ambient lighting alternative |
| `KHR_materials_variants` | Uses default material from primitive | List in `extensionsUsed` only; first material serves as fallback |
| `KHR_materials_unlit` | Uses full PBR shading | List in `extensionsUsed` only for compatibility; or in `extensionsRequired` if unlit is essential |
| `EXT_mesh_gpu_instancing` | No defined behavior | List in `extensionsRequired`; extension should not be used without support |

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:36-36](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:76-76](), [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:60-60]()

### Performance Considerations

These extensions offer specific performance optimizations:

- **Lighting**: Use `range` property on point and spot lights to enable distance culling, potentially improving rendering performance significantly
- **Material Variants**: Designed for finite, premade variants rather than dynamic configuration; optimized for low-latency switching
- **Unlit Materials**: Reduces shader complexity by eliminating lighting calculations; useful for performance-critical UI and effects
- **GPU Instancing**: Dramatically reduces draw call overhead; group instances spatially across multiple nodes for effective frustum culling

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:99-102](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:44-50](), [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:88-95]()

### Rendering Pipeline Integration

Extension Processing in Rendering Pipeline

```mermaid
graph TD
    Load["Load glTF Document"] --> CheckExt["Check extensionsUsed/Required"]
    CheckExt --> Parse["Parse Extensions"]
    
    Parse --> ParseLights["Parse KHR_lights_punctual<br>from root and nodes"]
    Parse --> ParseVariants["Parse KHR_materials_variants<br>from root and primitives"]
    Parse --> ParseUnlit["Parse KHR_materials_unlit<br>from materials"]
    Parse --> ParseInstancing["Parse EXT_mesh_gpu_instancing<br>from nodes"]
    
    ParseLights --> LightSetup["Set up light sources<br>in scene"]
    ParseVariants --> VariantSetup["Store variant metadata<br>for runtime switching"]
    ParseUnlit --> ShaderSetup["Select unlit shader<br>for materials"]
    ParseInstancing --> InstancingSetup["Prepare instance buffers<br>and draw calls"]
    
    LightSetup & VariantSetup & ShaderSetup & InstancingSetup --> Render["Render Scene"]
    
    subgraph "Runtime Operations"
        Render --> VariantSwitch["User switches variant"]
        VariantSwitch --> UpdateMaterials["Update primitive materials<br>based on active variant"]
        UpdateMaterials --> Render
    end
```

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:40-78](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:68-77](), [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:23-45]()

### Common Implementation Patterns

**Light Management**: Lights are stored in a global extension at the root level and referenced by node indices. Each node can reference at most one light, and the light inherits the node's world transform.

**Material Variant Switching**: When a variant becomes active, the renderer must iterate through all primitives with variant mappings and update their materials. Non-mapped primitives retain their default materials.

**Unlit Material Rendering**: Materials with the unlit extension should use a simplified shader that outputs `baseColor + emissive` without any lighting calculations. The renderer must check for this extension before applying light contributions.

**Instanced Rendering**: When a node has the instancing extension, the renderer should not draw the mesh normally. Instead, it should issue an instanced draw call with the instance count from the accessor and use the instance attributes in the vertex shader.

Sources: [extensions/2.0/Khronos/KHR_lights_punctual/README.md:62-78](), [extensions/2.0/Khronos/KHR_materials_variants/README.md:68-77](), [extensions/2.0/Vendor/EXT_mesh_gpu_instancing/README.md:58-58]()

## Summary

The lighting and rendering extensions provide crucial capabilities for creating visually compelling and performance-optimized 3D assets with glTF. By leveraging these extensions, developers can:

1. Add realistic lighting to scenes with `KHR_lights_punctual`
2. Optimize texture delivery and memory usage with `KHR_texture_basisu`
3. Manipulate texture coordinates efficiently with `KHR_texture_transform`
4. Enable material variations for interactive experiences with `KHR_materials_variants`
5. Improve geometry transmission with `KHR_draco_mesh_compression`

These extensions work together to enhance the core glTF specification, making it a more powerful format for 3D content delivery across various platforms and use cases.

---

# Page: Implementation Guide

# Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- specification/2.0/Makefile
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/gltfOverview-2.0.0d-small.png
- specification/2.0/figures/gltfOverview-2.0.0d.png
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css

</details>



## Purpose and Scope

This page provides practical guidance for developers implementing glTF support in applications, tools, or runtime engines. It covers implementation patterns, best practices, and integration strategies for working with the glTF format.

For detailed specifications of core glTF structures, see [Core Specification](#2). For information about creating or using extensions, see [Extension System](#3). For detailed tool listings, see [Tools Ecosystem](#4.1). For validation strategies, see [Validation](#4.2). For compatibility and versioning details, see [Compatibility Considerations](#4.3).

---

## Implementation Overview

### glTF Asset Types

glTF assets can be delivered in two primary formats, each with distinct implementation considerations:

```mermaid
graph TB
    Asset["glTF Asset"]
    
    Asset --> JSON[".gltf Format<br/>JSON + External Resources"]
    Asset --> GLB[".glb Format<br/>Binary Container"]
    
    JSON --> JSONFile["JSON File (.gltf)<br/>model/gltf+json"]
    JSON --> BinFiles["Binary Files (.bin)<br/>application/octet-stream"]
    JSON --> ImageFiles["Image Files (.png, .jpg)<br/>image/png, image/jpeg"]
    
    GLB --> GLBHeader["GLB Header<br/>12 bytes"]
    GLB --> JSONChunk["JSON Chunk<br/>Embedded JSON"]
    GLB --> BINChunk["BIN Chunk<br/>Embedded Binary Data"]
    
    JSONFile -.references.-> BinFiles
    JSONFile -.references.-> ImageFiles
    JSONChunk -.references.-> BINChunk
```

**Sources:** [specification/2.0/Specification.adoc:418-423](), [specification/2.0/Specification.adoc:438-453]()

### Media Types and File Extensions

Implementations **MUST** recognize the following media types:

| Format | Extension | Media Type | Usage |
|--------|-----------|------------|-------|
| glTF JSON | `.gltf` | `model/gltf+json` | JSON descriptor file |
| glTF Binary | `.glb` | `model/gltf-binary` | Binary container format |
| Buffer | `.bin`, `.glbin`, `.glbuf` | `application/gltf-buffer` or `application/octet-stream` | Binary geometry/animation data |
| PNG Image | `.png` | `image/png` | Texture images |
| JPEG Image | `.jpeg`, `.jpg` | `image/jpeg` | Texture images (JFIF compatible) |

**Sources:** [specification/2.0/Specification.adoc:438-460]()

---

## Core Implementation Patterns

### Data Access Pipeline

The fundamental pattern for accessing geometry and animation data in glTF follows a three-tier architecture:

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Render["Rendering Engine"]
        Anim["Animation System"]
        Skin["Skinning System"]
    end
    
    subgraph glTF["glTF Data Model"]
        Accessor["Accessor<br/>Type: VEC3, SCALAR, etc.<br/>componentType: FLOAT, UNSIGNED_SHORT<br/>count: element count<br/>normalized: boolean"]
        BufferView["BufferView<br/>buffer: index<br/>byteOffset: start position<br/>byteLength: size<br/>byteStride: optional interleaving"]
        Buffer["Buffer<br/>uri: data location<br/>byteLength: total size"]
    end
    
    subgraph Storage["Storage Layer"]
        External["External .bin File"]
        DataURI["Data URI (base64)"]
        GLBChunk["GLB BIN Chunk"]
    end
    
    Render --> Accessor
    Anim --> Accessor
    Skin --> Accessor
    
    Accessor -->|"references by index"| BufferView
    BufferView -->|"references by index"| Buffer
    
    Buffer -->|"uri scheme"| External
    Buffer -->|"data: scheme"| DataURI
    Buffer -->|"GLB container"| GLBChunk
```

**Sources:** [specification/2.0/Specification.adoc:147-161](), [README.md:30]()

### Implementation Steps for Data Loading

**Step 1: Parse Asset Structure**

```mermaid
sequenceDiagram
    participant App as Application
    participant Parser as JSON Parser
    participant Validator as Schema Validator
    participant Asset as asset Object
    
    App->>Parser: Load .gltf or GLB JSON chunk
    Parser->>Validator: Validate against JSON schema
    Validator->>Asset: Check asset.version
    Asset-->>App: Return "2.0" or "2.x"
    
    Note over App,Asset: Version check is REQUIRED<br/>See specification/2.0/Specification.adoc:603-620
```

**Step 2: Resolve and Load Buffers**

Implementation must handle URI resolution according to specification rules:

```mermaid
graph TD
    URI["Buffer URI String"]
    
    URI --> CheckScheme{"Check URI Scheme"}
    
    CheckScheme -->|"data:"| DataURI["Parse Data URI<br/>RFC 2397"]
    CheckScheme -->|"No scheme<br/>(relative path)"| RelPath["Resolve Relative Path<br/>RFC 3986 Section 4.2"]
    CheckScheme -->|"Undefined<br/>(GLB)"| GLBBin["Read from GLB BIN chunk"]
    CheckScheme -->|"http://, file://<br/>(optional)"| OptionalScheme["Optional URI support<br/>Less portable"]
    
    DataURI --> Decode["Base64 Decode"]
    RelPath --> Load["Load from filesystem/network"]
    GLBBin --> Extract["Extract from container"]
    OptionalScheme --> Load
    
    Decode --> BufferData["Raw Buffer Data"]
    Load --> BufferData
    Extract --> BufferData
    
    BufferData --> Verify["Verify byteLength matches"]
```

**Sources:** [specification/2.0/Specification.adoc:538-586]()

**Step 3: Create BufferView Access**

```mermaid
graph LR
    BufferView["bufferView Object"]
    
    BufferView --> buffer["buffer: index<br/>Reference to buffer array"]
    BufferView --> byteOffset["byteOffset: integer<br/>Start position in buffer<br/>Default: 0"]
    BufferView --> byteLength["byteLength: integer<br/>Length in bytes<br/>REQUIRED"]
    BufferView --> byteStride["byteStride: integer<br/>For interleaved data<br/>4-252, multiple of 4<br/>OPTIONAL"]
    BufferView --> target["target: enum<br/>34962 ARRAY_BUFFER<br/>34963 ELEMENT_ARRAY_BUFFER<br/>OPTIONAL hint"]
```

**Sources:** [specification/2.0/Specification.adoc:159-161]()

**Step 4: Interpret Accessor Data**

The accessor defines how to interpret the raw bytes:

```mermaid
graph TB
    Accessor["accessor Object"]
    
    Accessor --> bufferView["bufferView: index<br/>Optional (sparse/unindexed)"]
    Accessor --> byteOffset["byteOffset: integer<br/>Offset within bufferView<br/>Default: 0<br/>Must be multiple of componentType size"]
    Accessor --> componentType["componentType: enum<br/>5120 BYTE<br/>5121 UNSIGNED_BYTE<br/>5122 SHORT<br/>5123 UNSIGNED_SHORT<br/>5125 UNSIGNED_INT<br/>5126 FLOAT"]
    Accessor --> type["type: string<br/>SCALAR, VEC2, VEC3, VEC4<br/>MAT2, MAT3, MAT4"]
    Accessor --> count["count: integer<br/>Number of elements"]
    Accessor --> normalized["normalized: boolean<br/>Integer to float normalization"]
    
    componentType --> Size["Component Size:<br/>BYTE/UNSIGNED_BYTE: 1<br/>SHORT/UNSIGNED_SHORT: 2<br/>UNSIGNED_INT: 4<br/>FLOAT: 4"]
    
    type --> Components["Components per Element:<br/>SCALAR: 1<br/>VEC2: 2, VEC3: 3, VEC4: 4<br/>MAT2: 4, MAT3: 9, MAT4: 16"]
    
    Size --> ElementSize["Element Size =<br/>componentSize × components"]
    Components --> ElementSize
    
    ElementSize --> TotalBytes["Total Bytes =<br/>elementSize × count"]
```

**Sources:** [specification/2.0/Specification.adoc:147-149]()

---

## JSON Encoding Considerations

Implementations must handle JSON encoding edge cases to ensure interoperability:

### Character Encoding

```mermaid
graph TB
    Input["glTF JSON Data"]
    
    Input --> UTF8Check{"UTF-8 Encoding?"}
    
    UTF8Check -->|"Yes, without BOM"| Preferred["PREFERRED<br/>RFC 8259 compliant"]
    UTF8Check -->|"Yes, with BOM"| BOM["SHOULD handle BOM<br/>per RFC 8259 Section 8.1"]
    UTF8Check -->|"Non-UTF-8"| Error["May cause interop issues"]
    
    Preferred --> ASCIICheck{"ASCII characters?"}
    ASCIICheck -->|"Yes"| NoEscape["Write without escaping<br/>buffer not \\u0062\\u0075\\u0066\\u0066\\u0065\\u0072"]
    ASCIICheck -->|"Non-ASCII"| MayEscape["MAY escape<br/>e.g., \\u043a\\u0443\\u0431"]
```

**Sources:** [specification/2.0/Specification.adoc:461-518]()

### Number Handling

Implementations must handle numeric edge cases:

| Type | Specification | Implementation Notes |
|------|---------------|----------------------|
| Integers | May be stored as `100`, `100.0`, or `1e2` | Parser must accept all forms; writer should use simplest |
| Integer properties | Must not contain non-zero fractional parts | `100.5` is invalid for integer properties |
| Non-integer numbers | Should preserve precision during round-trip | Use algorithms like Grisu2 for serialization |

**Sources:** [specification/2.0/Specification.adoc:519-536]()

### Duplicate Keys

When duplicate property keys exist in JSON objects, implementations **SHOULD** override lexically preceding values with later ones.

**Sources:** [specification/2.0/Specification.adoc:519]()

---

## Extension Handling

### Discovery and Loading Pattern

```mermaid
graph TB
    Start["Load glTF Asset"]
    
    Start --> CheckRoot{"extensionsUsed<br/>in root?"}
    
    CheckRoot -->|"Yes"| ParseUsed["Parse extensionsUsed array"]
    CheckRoot -->|"No"| NoExt["No extensions declared"]
    
    ParseUsed --> CheckRequired{"extensionsRequired<br/>exists?"}
    
    CheckRequired -->|"Yes"| ValidateRequired["For each required extension:<br/>Check implementation support"]
    CheckRequired -->|"No"| Optional["All extensions optional"]
    
    ValidateRequired --> SupportCheck{"All required<br/>extensions<br/>supported?"}
    
    SupportCheck -->|"No"| FailLoad["MUST NOT load asset<br/>Return error"]
    SupportCheck -->|"Yes"| ProcessExt["Process extension data"]
    
    Optional --> ProcessExt
    NoExt --> LoadCore["Load core glTF only"]
    
    ProcessExt --> ObjectExt["For each object:<br/>Check object.extensions"]
    
    ObjectExt --> ApplyExt["Apply extension data<br/>Gracefully ignore unknown extensions"]
```

**Sources:** [specification/2.0/Specification.adoc:603-620](), [README.md:21]()

### Extension Integration Points

Extensions can modify various glTF objects:

```mermaid
graph TB
    Root["glTF Root"]
    
    Root --> extUsed["extensionsUsed: array<br/>Discovery mechanism"]
    Root --> extReq["extensionsRequired: array<br/>Mandatory support"]
    
    Root --> Objects["glTF Objects"]
    
    Objects --> Material["material.extensions<br/>e.g., KHR_materials_pbrSpecularGlossiness"]
    Objects --> Texture["texture.extensions<br/>e.g., KHR_texture_transform"]
    Objects --> Node["node.extensions<br/>e.g., KHR_lights_punctual"]
    Objects --> Mesh["mesh.primitives[].extensions<br/>e.g., KHR_draco_mesh_compression"]
    Objects --> Image["image.extensions<br/>e.g., KHR_texture_basisu"]
    
    Material --> MaterialExt["Modify material properties<br/>Usually optional (fallback to base)"]
    Texture --> TextureExt["Modify texture sampling<br/>Optional (identity transform fallback)"]
    Node --> NodeExt["Add node capabilities<br/>May be required"]
    Mesh --> MeshExt["Modify geometry loading<br/>Usually required (no fallback)"]
    Image --> ImageExt["Alternative image format<br/>Optional (fallback to image.uri)"]
```

**Sources:** [specification/2.0/Specification.adoc:603-620]()

---

## Coordinate System and Transform Handling

### Coordinate System

glTF uses a right-handed coordinate system with specific conventions:

```mermaid
graph TB
    CS["glTF Coordinate System"]
    
    CS --> YUp["+Y is UP"]
    CS --> ZForward["+Z is FORWARD"]
    CS --> XRight["-X is RIGHT"]
    CS --> FrontFacing["Front of asset faces +Z"]
    
    CS --> Units["Linear distances: METERS<br/>Angles: RADIANS<br/>Rotation: Counter-clockwise positive"]
    
    CS --> Colors["Color primaries:<br/>ITU-R BT.709 chromaticity"]
    
    YUp --> Transform["When converting to/from other systems:<br/>Apply appropriate rotation matrix"]
```

**Sources:** [specification/2.0/Specification.adoc:657-678]()

### Node Transform Implementation

Nodes can specify transforms in two mutually exclusive ways:

```mermaid
graph LR
    Node["node Object"]
    
    Node --> TRSCheck{"Transform<br/>Type?"}
    
    TRSCheck -->|"TRS properties"| TRS["translation: vec3<br/>rotation: quat (XYZW)<br/>scale: vec3"]
    TRSCheck -->|"matrix property"| Matrix["matrix: mat4<br/>Column-major order<br/>MUST be decomposable to TRS"]
    
    TRS --> Compose["Compose Transform:<br/>T × R × S"]
    Matrix --> Decompose["Use directly<br/>or decompose to TRS"]
    
    Compose --> Final["Local Transform Matrix"]
    Decompose --> Final
    
    Final --> Hierarchy["Multiply with parent transform<br/>to get world transform"]
```

**Sources:** [specification/2.0/Specification.adoc:757-775]()

**Implementation Note:** When a node is targeted by animation, only TRS properties **MAY** be present; the `matrix` property **MUST NOT** be present.

**Sources:** [specification/2.0/Specification.adoc:760-775]()

---

## Material and Texture Implementation

### PBR Material Loading

```mermaid
graph TB
    Material["material Object"]
    
    Material --> PBR["pbrMetallicRoughness"]
    Material --> Normal["normalTexture"]
    Material --> Occlusion["occlusionTexture"]
    Material --> Emissive["emissiveTexture<br/>emissiveFactor"]
    Material --> Alpha["alphaMode: OPAQUE | MASK | BLEND<br/>alphaCutoff: 0.5 default"]
    Material --> DoubleSided["doubleSided: boolean<br/>default false"]
    
    PBR --> BaseColor["baseColorFactor: vec4<br/>baseColorTexture"]
    PBR --> Metallic["metallicFactor: scalar<br/>metallicRoughnessTexture"]
    PBR --> Roughness["roughnessFactor: scalar<br/>metallicRoughnessTexture"]
    
    BaseColor --> SRGBDecode["sRGB → Linear<br/>for baseColorTexture"]
    Normal --> LinearData["Linear data<br/>no color space conversion"]
    Metallic --> LinearData
    Roughness --> LinearData
    Occlusion --> LinearData
```

**Sources:** [README.md:30]()

### Texture Access Pattern

```mermaid
graph LR
    TexRef["Texture Reference<br/>(in material)"]
    
    TexRef --> TexObj["texture Object<br/>index property"]
    
    TexObj --> Source["source: image index"]
    TexObj --> Sampler["sampler: index<br/>(optional)"]
    
    Source --> Image["image Object<br/>uri or bufferView"]
    Sampler --> SamplerObj["sampler Object<br/>Filtering + Wrapping"]
    
    Image --> ImageData["Load PNG or JPEG<br/>Decode to raw pixels"]
    SamplerObj --> Filtering["magFilter: 9728 | 9729<br/>minFilter: 9728-9987"]
    SamplerObj --> Wrapping["wrapS: 33071 | 33648 | 10497<br/>wrapT: 33071 | 33648 | 10497"]
    
    ImageData --> Upload["Upload to GPU<br/>Apply sampler settings"]
    Filtering --> Upload
    Wrapping --> Upload
```

**Sources:** [specification/2.0/Specification.adoc:219-221]()

---

## Animation Implementation

### Animation Structure

```mermaid
graph TB
    Anim["animation Object"]
    
    Anim --> Channels["channels: array<br/>Binding samplers to targets"]
    Anim --> Samplers["samplers: array<br/>Keyframe data"]
    
    Channels --> Channel["channel Object"]
    Channel --> ChanSampler["sampler: index<br/>Reference to sampler array"]
    Channel --> Target["target Object<br/>node + path"]
    
    Target --> TargetNode["node: index<br/>Node to animate"]
    Target --> TargetPath["path: enum<br/>translation | rotation | scale | weights"]
    
    Samplers --> Sampler["sampler Object"]
    Sampler --> Input["input: accessor<br/>Keyframe timestamps"]
    Sampler --> Output["output: accessor<br/>Keyframe values"]
    Sampler --> Interpolation["interpolation: enum<br/>LINEAR | STEP | CUBICSPLINE<br/>default: LINEAR"]
```

**Sources:** [specification/2.0/Specification.adoc:150-152]()

### Animation Evaluation Loop

```mermaid
sequenceDiagram
    participant App as Application
    participant Time as Time Controller
    participant Anim as Animation System
    participant Sampler as Sampler
    participant Node as Node
    
    App->>Time: Get current time t
    Time-->>Anim: t in seconds
    
    loop For each active animation
        Anim->>Anim: For each channel
        Anim->>Sampler: Get input accessor (timestamps)
        Sampler-->>Anim: [t0, t1, ..., tn]
        
        Anim->>Anim: Find keyframe indices<br/>where ti ≤ t < ti+1
        
        Anim->>Sampler: Get output accessor (values)
        Sampler-->>Anim: [v0, v1, ..., vn]
        
        Anim->>Anim: Interpolate based on mode:<br/>LINEAR, STEP, or CUBICSPLINE
        
        Anim->>Node: Apply to node.translation,<br/>node.rotation, node.scale,<br/>or mesh.weights
        
        Node-->>Node: Update local transform
    end
    
    App->>Node: Compute world transforms<br/>(multiply with parent hierarchy)
```

**Sources:** [specification/2.0/Specification.adoc:150-152]()

---

## Mesh and Geometry Loading

### Primitive Loading Pattern

```mermaid
graph TB
    Mesh["mesh Object"]
    
    Mesh --> Prims["primitives: array"]
    
    Prims --> Prim["primitive Object"]
    
    Prim --> Attrs["attributes: object<br/>POSITION, NORMAL, TEXCOORD_0, etc."]
    Prim --> Indices["indices: accessor index<br/>Optional (indexed vs non-indexed)"]
    Prim --> Material["material: index<br/>Optional"]
    Prim --> Mode["mode: enum<br/>4=TRIANGLES (default)<br/>0-6 for other topologies"]
    Prim --> Targets["targets: array<br/>Morph target displacements"]
    
    Attrs --> Position["POSITION: accessor<br/>REQUIRED<br/>type: VEC3"]
    Attrs --> Normal["NORMAL: accessor<br/>type: VEC3<br/>normalized"]
    Attrs --> TexCoord["TEXCOORD_n: accessor<br/>type: VEC2<br/>n = 0, 1, 2..."]
    Attrs --> Joints["JOINTS_n: accessor<br/>type: VEC4<br/>componentType: UNSIGNED_BYTE/SHORT"]
    Attrs --> Weights["WEIGHTS_n: accessor<br/>type: VEC4<br/>componentType: FLOAT/NORMALIZED"]
    
    Indices --> IndexData["Load index buffer<br/>Enables indexed drawing"]
    Position --> VertexData["Load vertex attributes<br/>into vertex buffer"]
    Normal --> VertexData
    TexCoord --> VertexData
```

**Sources:** [specification/2.0/Specification.adoc:183-187]()

### Vertex Attribute Validation

Implementation must verify:

1. All accessors referenced by `attributes` must have the same `count`
2. `POSITION` accessor is **REQUIRED**
3. Accessor types match expected formats (VEC3 for POSITION, VEC2 for TEXCOORD, etc.)
4. `indices` accessor (if present) must have type SCALAR and componentType UNSIGNED_BYTE, UNSIGNED_SHORT, or UNSIGNED_INT

**Sources:** [specification/2.0/Specification.adoc:183-187]()

---

## Error Handling and Validation

### Loading Validation Checklist

```mermaid
graph TB
    Start["Begin Asset Load"]
    
    Start --> V1["Validate asset.version<br/>MUST be present<br/>MUST be 2.0 or 2.x"]
    
    V1 --> V2{"minVersion<br/>present?"}
    V2 -->|"Yes"| CheckMin["Verify major.minor ≥ minVersion"]
    V2 -->|"No"| V3["Verify major version = 2"]
    
    CheckMin --> V4{"extensionsRequired<br/>present?"}
    V3 --> V4
    
    V4 -->|"Yes"| CheckExt["Verify all required extensions supported"]
    V4 -->|"No"| V5["Parse asset structure"]
    
    CheckExt --> ExtOK{"All supported?"}
    ExtOK -->|"No"| Fail["MUST NOT load asset<br/>Return error"]
    ExtOK -->|"Yes"| V5
    
    V5 --> V6["Validate indices<br/>All references must be valid"]
    V6 --> V7["Validate data types<br/>Accessor types match usage"]
    V7 --> V8["Validate buffer sizes<br/>Accessors within buffer bounds"]
    V8 --> Success["Asset validated<br/>Proceed with loading"]
```

**Sources:** [specification/2.0/Specification.adoc:616-620](), [README.md:53]()

### Common Implementation Errors

| Error Type | Description | Detection | Prevention |
|------------|-------------|-----------|------------|
| Out-of-bounds access | Accessor extends beyond bufferView | Calculate `byteOffset + count * elementSize` | Validate before loading |
| Invalid index | Reference to non-existent array element | Check `index < array.length` | Validate all indices |
| Missing required property | REQUIRED property not present | Schema validation | Use official validator |
| Type mismatch | Accessor type doesn't match usage | Check accessor.type for attribute | Validate at load time |
| Extension not supported | Required extension not implemented | Check extensionsRequired | Graceful failure |
| Invalid matrix | Matrix not decomposable to TRS | Attempt decomposition | Validate or reject |
| URI resolution failure | Cannot load external resource | HTTP error, file not found | Implement fallbacks |

**Sources:** [README.md:53]()

---

## Build and Deployment Considerations

### Asset Generation Pipeline

```mermaid
graph LR
    DCC["DCC Tool<br/>Blender, Maya, 3DS Max"]
    
    DCC --> Exporter["glTF Exporter"]
    
    Exporter --> Validate["glTF Validator<br/>github.khronos.org/glTF-Validator/"]
    
    Validate --> Valid{"Valid?"}
    
    Valid -->|"No"| Report["Review validation report<br/>Fix issues"]
    Valid -->|"Yes"| Optimize["Optional: Optimize<br/>- Compress geometry (Draco)<br/>- Compress textures (Basis)<br/>- Merge buffers<br/>- Pack textures"]
    
    Report --> Exporter
    
    Optimize --> Package{"Packaging<br/>Strategy?"}
    
    Package -->|"Separate files"| SepFiles[".gltf + .bin + images<br/>Progressive loading"]
    Package -->|"Single file"| GLBPack[".glb container<br/>Single-file deployment"]
    Package -->|"Embedded"| Embedded["Data URIs<br/>No external dependencies<br/>+33% size overhead"]
    
    SepFiles --> Deploy["Deploy to web/CDN"]
    GLBPack --> Deploy
    Embedded --> Deploy
```

**Sources:** [README.md:50-71](), [specification/2.0/Specification.adoc:574-577]()

### Specification Build Process

The glTF specification itself is built using the following toolchain:

```mermaid
graph TB
    Schema["JSON Schema Files<br/>specification/2.0/schema/*.json"]
    
    Schema --> Wetzel["wetzel tool (npx wetzel@0.2.2)<br/>Generates property reference"]
    
    Wetzel --> PropRef["PropertiesReference.adoc<br/>Generated documentation"]
    Wetzel --> EmbedSchema["JsonSchemaReference.adoc<br/>Embedded schema docs"]
    
    SpecSource["Specification.adoc<br/>Hand-written spec content"]
    
    SpecSource --> Combine["Combine with generated docs"]
    PropRef --> Combine
    EmbedSchema --> Combine
    
    Combine --> AsciiDoctor["asciidoctor<br/>Document processor"]
    
    AsciiDoctor --> HTML["Specification.html"]
    AsciiDoctor --> PDF["Specification.pdf<br/>Uses asciidoctor-pdf<br/>+ asciidoctor-mathematical"]
```

**Sources:** [specification/2.0/Makefile:1-79]()

Key build commands from the Makefile:

- `make all` - Build both HTML and PDF
- `make Specification.html` - Build HTML only
- `make clean` - Remove generated files

**Sources:** [specification/2.0/Makefile:5-7](), [specification/2.0/Makefile:77-78]()

---

## Integration Patterns

### Web Application Integration

```mermaid
graph TB
    WebApp["Web Application"]
    
    WebApp --> Loader["glTF Loader Library<br/>Three.js, Babylon.js, etc."]
    
    Loader --> Fetch["Fetch API<br/>Load .gltf or .glb"]
    
    Fetch --> Parse["Parse JSON<br/>Validate structure"]
    
    Parse --> LoadBuffers["Load Buffers<br/>Parallel fetch of .bin files"]
    Parse --> LoadImages["Load Images<br/>Parallel fetch of textures"]
    
    LoadBuffers --> CreateBuffers["Create GPU Buffers<br/>WebGL/WebGPU"]
    LoadImages --> CreateTextures["Create GPU Textures<br/>Upload to GPU"]
    
    CreateBuffers --> BuildScene["Build Scene Graph<br/>Node hierarchy"]
    CreateTextures --> BuildScene
    
    BuildScene --> Render["Render Loop<br/>Apply animations<br/>Update transforms<br/>Draw calls"]
```

**Sources:** [README.md:55]()

### Game Engine Integration

```mermaid
graph TB
    Engine["Game Engine<br/>Unity, Unreal, Godot"]
    
    Engine --> Import["glTF Import Plugin"]
    
    Import --> Convert["Convert to Engine Format"]
    
    Convert --> Meshes["Mesh Assets<br/>Engine mesh format"]
    Convert --> Materials["Material Assets<br/>Shader graph/material"]
    Convert --> Textures["Texture Assets<br/>Engine texture format"]
    Convert --> Anims["Animation Clips<br/>Engine animation format"]
    Convert --> Prefab["Prefab/Blueprint<br/>Scene hierarchy"]
    
    Meshes --> EngineAssets["Engine Asset Database"]
    Materials --> EngineAssets
    Textures --> EngineAssets
    Anims --> EngineAssets
    Prefab --> EngineAssets
    
    EngineAssets --> Runtime["Runtime Scene<br/>Instantiate and use"]
```

**Sources:** [README.md:90-92]()

### Custom Loader Implementation

For custom implementations, follow this pattern:

```mermaid
graph TB
    Start["Custom Loader Implementation"]
    
    Start --> LoadJSON["1. Load and Parse JSON<br/>Handle .gltf or extract from .glb"]
    
    LoadJSON --> ValidateVer["2. Validate Version<br/>Check asset.version and minVersion"]
    
    ValidateVer --> CheckExt["3. Check Extensions<br/>Validate extensionsRequired"]
    
    CheckExt --> LoadBufs["4. Load All Buffers<br/>Resolve URIs, load data"]
    
    LoadBufs --> CreateViews["5. Create BufferViews<br/>Map byte ranges"]
    
    CreateViews --> CreateAcc["6. Create Accessors<br/>Typed array views"]
    
    CreateAcc --> BuildScene["7. Build Scene Graph<br/>Instantiate nodes"]
    
    BuildScene --> LoadMeshes["8. Load Meshes<br/>Create geometry buffers"]
    
    LoadMeshes --> LoadMats["9. Load Materials<br/>Create shader materials"]
    
    LoadMats --> LoadTex["10. Load Textures<br/>Decode and upload images"]
    
    LoadTex --> LoadAnims["11. Load Animations<br/>Create animation tracks"]
    
    LoadAnims --> Ready["12. Asset Ready<br/>Return scene"]
```

**Sources:** [README.md:50-62]()

---

## Performance Optimization Strategies

### Loading Performance

```mermaid
graph TB
    Opt["Optimization Strategies"]
    
    Opt --> Parallel["Parallel Loading<br/>Fetch buffers and images concurrently"]
    Opt --> Streaming["Progressive Loading<br/>Load and display incrementally"]
    Opt --> Caching["Cache Resources<br/>Store decoded data"]
    Opt --> LazyLoad["Lazy Loading<br/>Load non-visible content on demand"]
    
    Parallel --> Workers["Use Web Workers<br/>Offload parsing/decoding"]
    Streaming --> LOD["Load LODs first<br/>Progressive detail"]
    Caching --> IndexedDB["IndexedDB Storage<br/>Cache decoded buffers"]
    LazyLoad --> Viewport["Viewport Culling<br/>Load visible nodes first"]
```

### Runtime Performance

| Technique | Description | Implementation |
|-----------|-------------|----------------|
| Batch Rendering | Combine primitives with same material | Merge mesh primitives |
| GPU Instancing | Use `EXT_mesh_gpu_instancing` | Single draw call for duplicates |
| Texture Atlasing | Combine multiple textures | Adjust UVs accordingly |
| Geometry Compression | Use Draco compression | `KHR_draco_mesh_compression` |
| Texture Compression | Use Basis Universal | `KHR_texture_basisu` |
| Animation Optimization | Sample keyframes efficiently | Binary search on timestamps |

**Sources:** [README.md:203](), [README.md:209]()

---

## Testing and Validation

### Testing Resources

The glTF ecosystem provides comprehensive testing resources:

```mermaid
graph TB
    Testing["Testing Strategy"]
    
    Testing --> Validator["Official Validator<br/>github.khronos.org/glTF-Validator/"]
    Testing --> SampleModels["Sample Models<br/>github.com/KhronosGroup/glTF-Sample-Models"]
    Testing --> AssetGen["Asset Generator<br/>github.com/bghgary/glTF-Asset-Generator"]
    
    Validator --> DragDrop["Drag-and-drop validation<br/>Web interface"]
    Validator --> CLI["Command-line validation<br/>CI/CD integration"]
    
    SampleModels --> Basic["Basic models<br/>Simple geometry tests"]
    SampleModels --> Complex["Complex models<br/>Real-world assets"]
    SampleModels --> Extensions["Extension examples<br/>Test extension support"]
    
    AssetGen --> Comprehensive["Comprehensive test suite<br/>Edge cases and variations"]
    AssetGen --> Automated["Automated testing<br/>Regression detection"]
```

**Sources:** [README.md:50-52]()

### Validation Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Asset as glTF Asset
    participant Val as Validator
    participant Report as Report
    
    Dev->>Asset: Create/export asset
    Dev->>Val: Upload to validator
    Val->>Asset: Parse and analyze
    Val->>Val: Check specification compliance
    Val->>Val: Validate schema
    Val->>Val: Check data integrity
    Val->>Report: Generate report
    Report-->>Dev: Issues, warnings, info
    
    alt Has Errors
        Dev->>Asset: Fix errors
        Dev->>Val: Re-validate
    else Validation Passed
        Dev->>Dev: Deploy asset
    end
```

**Sources:** [README.md:53]()

---

## Summary

This implementation guide has covered:

1. **Asset Format Handling** - .gltf vs .glb format considerations
2. **Data Access Patterns** - Buffer → BufferView → Accessor hierarchy  
3. **JSON Processing** - Encoding, number handling, and edge cases
4. **Extension System** - Discovery, validation, and integration
5. **Core Systems** - Transforms, materials, textures, animation, meshes
6. **Validation** - Error detection and testing strategies
7. **Integration** - Web, game engine, and custom loader patterns
8. **Optimization** - Loading and runtime performance strategies

For detailed information on specific topics, refer to the subsections:
- [Tools Ecosystem](#4.1) - Complete tool listings
- [Validation](#4.2) - Detailed validation strategies  
- [Compatibility Considerations](#4.3) - Versioning and compatibility

**Sources:** [README.md:1-266](), [specification/2.0/Specification.adoc:1-100]()

---

# Page: Tools Ecosystem

# Tools Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- specification/2.0/figures/gltfOverview-2.0.0d-small.png
- specification/2.0/figures/gltfOverview-2.0.0d.png

</details>



## Purpose and Scope

This page surveys the comprehensive glTF tools ecosystem available to developers implementing glTF support in applications. It documents the categories of tools spanning the entire asset pipeline: content creation exporters, format converters, validation utilities, preview viewers, runtime loaders, and platform integrations. Each tool category serves a specific role in the workflow from 3D content authoring to final application deployment.

For information about the glTF Validator and Asset Generator specifically, see [Validation](#4.2). For cross-platform compatibility considerations when using these tools, see [Compatibility Considerations](#4.3).

## Tool Categories and Workflow

The glTF ecosystem organizes tools into distinct pipeline stages, each addressing specific development needs. The following diagram illustrates the complete workflow from content creation through final application deployment.

```mermaid
graph TB
    subgraph "Content Creation Stage"
        BLENDER["Blender<br/>glTF-Blender-IO"]
        MAX["3DS Max<br/>Babylon exporter"]
        MAYA["Maya<br/>Maya2glTF"]
        DIMENSION["Adobe Dimension<br/>Native glTF export"]
        CONVERTERS["Format Converters<br/>FBX, OBJ, COLLADA"]
    end
    
    subgraph "Validation Stage"
        VALIDATOR["glTF-Validator<br/>github.khronos.org/glTF-Validator"]
        ASSET_GEN["glTF-Asset-Generator<br/>Comprehensive test suite"]
        SAMPLE_MODELS["glTF-Sample-Models<br/>Reference assets"]
    end
    
    subgraph "Preview Stage"
        SAMPLE_VIEWER["glTF-Sample-Viewer<br/>WebGL PBR reference"]
        VSCODE["glTF VSCode Extension<br/>cesium.gltf-vscode"]
        SKETCHFAB["Sketchfab<br/>100,000+ models"]
        BABYLON_SANDBOX["BabylonJS Sandbox<br/>babylonjs.com/sandbox"]
        PLAYCANVAS["PlayCanvas Viewer<br/>playcanvas.com/viewer"]
        GLTF_VIEWER["Drag-and-drop viewer<br/>gltf-viewer.donmccurdy.com"]
    end
    
    subgraph "Runtime Integration Stage"
        THREEJS["Three.js<br/>Web rendering"]
        BABYLONJS["Babylon.js<br/>Web/WebVR engine"]
        AFRAME["A-Frame<br/>WebVR framework"]
        MODEL_VIEWER["model-viewer<br/>Web component"]
        UNITY["Unity<br/>Game engine"]
        UNREAL["Unreal Engine<br/>Game engine"]
        GODOT["Godot<br/>Open source engine"]
    end
    
    subgraph "Platform Services Stage"
        FACEBOOK["Facebook 3D Posts<br/>Social media"]
        MSFT_APPS["Microsoft Paint 3D<br/>View 3D, Office"]
        GOOGLE_AR["Google AR Search<br/>model-viewer"]
        ECOMMERCE["E-commerce platforms<br/>Product visualization"]
    end
    
    subgraph "Derived Formats Stage"
        TILES["3D Tiles<br/>Geospatial streaming"]
        VRM["VRM<br/>VR avatars"]
    end
    
    BLENDER --> GLTF_ASSET["glTF Asset<br/>.gltf + .bin or .glb"]
    MAX --> GLTF_ASSET
    MAYA --> GLTF_ASSET
    DIMENSION --> GLTF_ASSET
    CONVERTERS --> GLTF_ASSET
    
    GLTF_ASSET --> VALIDATOR
    ASSET_GEN --> VALIDATOR
    SAMPLE_MODELS --> VALIDATOR
    
    VALIDATOR --> VALIDATED["Validated Asset"]
    
    VALIDATED --> SAMPLE_VIEWER
    VALIDATED --> VSCODE
    VALIDATED --> SKETCHFAB
    VALIDATED --> BABYLON_SANDBOX
    VALIDATED --> PLAYCANVAS
    VALIDATED --> GLTF_VIEWER
    
    VALIDATED --> THREEJS
    VALIDATED --> BABYLONJS
    VALIDATED --> AFRAME
    VALIDATED --> MODEL_VIEWER
    VALIDATED --> UNITY
    VALIDATED --> UNREAL
    VALIDATED --> GODOT
    
    THREEJS --> APPS["Application"]
    BABYLONJS --> APPS
    AFRAME --> APPS
    MODEL_VIEWER --> APPS
    UNITY --> APPS
    UNREAL --> APPS
    GODOT --> APPS
    
    VALIDATED --> FACEBOOK
    VALIDATED --> MSFT_APPS
    VALIDATED --> GOOGLE_AR
    VALIDATED --> ECOMMERCE
    
    VALIDATED --> TILES
    VALIDATED --> VRM
```

**Tool Workflow Overview**

Sources: [README.md:50-71](), [README.md:112-122]()

## Content Creation Tools

### DCC Exporters

Digital Content Creation (DCC) tools represent the primary method for generating glTF assets from 3D authoring software. Each exporter implements the glTF specification to varying degrees and may support different extension sets.

| Tool | Repository/Documentation | Key Features |
|------|-------------------------|--------------|
| Blender | `glTF-Blender-IO` | Official Khronos exporter, comprehensive extension support |
| 3DS Max | Babylon.js documentation | Material export, animation support |
| Maya | `Maya2glTF` by WonderMediaProductions | Scene hierarchy, skinning |
| Adobe Dimension | Native support | Material export, no external plugin required |

The Blender exporter (`glTF-Blender-IO`) serves as the reference implementation for many extension features due to its active maintenance and comprehensive coverage of the glTF specification.

Sources: [README.md:59-62]()

### Format Converters

Format converters enable migration from legacy 3D formats to glTF. These tools bridge existing asset pipelines with glTF workflows.

Common conversion paths include:
- **FBX to glTF**: Autodesk FBX format conversion
- **OBJ to glTF**: Wavefront OBJ geometry conversion
- **COLLADA to glTF**: COLLADA (DAE) scene conversion

The conversion process typically involves:
1. Parsing the source format's scene graph and geometry data
2. Mapping materials to glTF PBR metallic-roughness model
3. Converting animations and skinning data to glTF accessor patterns
4. Generating appropriate buffer, bufferView, and accessor structures

Sources: [README.md:62](), [README.md:214-261]()

## Validation and Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Asset Generation"
        ASSET_GEN["glTF-Asset-Generator<br/>bghgary/glTF-Asset-Generator"]
        GEN_FEATURES["Feature Test Models<br/>Accessor patterns<br/>Material variations<br/>Animation types"]
        GEN_EDGE["Edge Case Models<br/>Validation boundary tests"]
        
        ASSET_GEN --> GEN_FEATURES
        ASSET_GEN --> GEN_EDGE
    end
    
    subgraph "Reference Models"
        SAMPLE_MODELS["glTF-Sample-Models<br/>KhronosGroup repository"]
        BASIC["Basic Models<br/>Box, Triangle, etc"]
        COMPLEX["Complex Models<br/>AnimatedMorphCube<br/>BrainStem, etc"]
        EXTENSION["Extension Models<br/>Material variants<br/>Draco compression"]
        
        SAMPLE_MODELS --> BASIC
        SAMPLE_MODELS --> COMPLEX
        SAMPLE_MODELS --> EXTENSION
    end
    
    subgraph "Validation Tools"
        VALIDATOR["glTF-Validator<br/>github.khronos.org/glTF-Validator"]
        SCHEMA_CHECK["JSON Schema Validation<br/>specification/2.0/schema/*.json"]
        SPEC_CHECK["Specification Compliance<br/>Buffer alignment<br/>Index bounds<br/>URI validation"]
        REPORT["Validation Report<br/>Errors, warnings, info"]
        
        VALIDATOR --> SCHEMA_CHECK
        VALIDATOR --> SPEC_CHECK
        VALIDATOR --> REPORT
    end
    
    GEN_FEATURES --> VALIDATOR
    GEN_EDGE --> VALIDATOR
    BASIC --> VALIDATOR
    COMPLEX --> VALIDATOR
    EXTENSION --> VALIDATOR
    
    USER_ASSET["User glTF Asset"] --> VALIDATOR
```

**Validation Toolchain Architecture**

### glTF Validator

The official glTF Validator provides drag-and-drop validation at `github.khronos.org/glTF-Validator`. It performs:

- **Schema validation**: Validates JSON structure against schemas in `specification/2.0/schema/`
- **Specification compliance**: Checks buffer alignment, accessor bounds, URI formats
- **Extension validation**: Validates extension-specific requirements
- **Report generation**: Produces detailed error, warning, and information messages

Sources: [README.md:53]()

### Asset Generator

The `glTF-Asset-Generator` by bghgary creates comprehensive test suites covering:

- **Accessor patterns**: All valid combinations of `componentType`, `type`, and `count`
- **Material variations**: PBR parameter ranges, texture configurations
- **Animation types**: Various interpolation modes and target paths
- **Edge cases**: Boundary conditions for robust importer validation

Sources: [README.md:51]()

### Sample Models

The `glTF-Sample-Models` repository provides reference implementations:

- **Basic primitives**: Simple geometry for quick integration tests
- **Complex assets**: Real-world models demonstrating advanced features
- **Extension demonstrations**: Models showcasing specific extension usage

Sources: [README.md:50-52]()

## Preview and Inspection Tools

Preview tools enable visual verification of glTF assets before runtime integration. Each tool offers different capabilities for inspecting geometry, materials, and animations.

### Khronos Sample Viewer

The official `glTF-Sample-Viewer` provides the reference WebGL PBR implementation at `github.khronos.org/glTF-Sample-Viewer/`. It serves as the authoritative visual reference for:

- PBR metallic-roughness rendering (see [Material System](#2.3))
- Material extension visualization (see [Material Extensions](#3.2))
- Animation playback
- Morph target visualization

The viewer's source code in the `glTF-Sample-Viewer` repository demonstrates correct implementation of material extensions including `KHR_materials_transmission`, `KHR_materials_volume`, and layered effects like `KHR_materials_clearcoat`.

Sources: [README.md:55]()

### VSCode Extension

The `cesium.gltf-vscode` extension integrates glTF workflows directly into Visual Studio Code:

| Feature | Description |
|---------|-------------|
| 3D Preview | Real-time model rendering in editor |
| Validation | Inline error reporting using glTF Validator |
| GLB Conversion | Convert between `.gltf` + `.bin` and `.glb` formats |
| JSON Schema | IntelliSense for glTF JSON editing |

Sources: [README.md:70]()

### Web-Based Viewers

Multiple web platforms provide instant glTF preview capabilities:

```mermaid
graph LR
    subgraph "Hosting Platforms"
        SKETCHFAB["Sketchfab<br/>sketchfab.com<br/>100,000+ downloadable models"]
    end
    
    subgraph "Sandbox Viewers"
        BABYLON["BabylonJS Sandbox<br/>babylonjs.com/sandbox"]
        PLAYCANVAS["PlayCanvas Viewer<br/>playcanvas.com/viewer"]
        GLTF_VIEWER["glTF Drag-and-drop<br/>gltf-viewer.donmccurdy.com"]
    end
    
    UPLOAD["Upload glTF"] --> SKETCHFAB
    UPLOAD --> BABYLON
    UPLOAD --> PLAYCANVAS
    UPLOAD --> GLTF_VIEWER
    
    SKETCHFAB --> PREVIEW["Browser Preview<br/>WebGL rendering"]
    BABYLON --> PREVIEW
    PLAYCANVAS --> PREVIEW
    GLTF_VIEWER --> PREVIEW
```

**Web Viewer Ecosystem**

**Sketchfab** hosts over 100,000 downloadable glTF models under Creative Commons licenses (verify individual model licenses). It provides:
- Cloud hosting and viewing
- glTF 2.0 export from various formats
- Material editing and preview

**BabylonJS Sandbox** (`babylonjs.com/sandbox`) offers:
- Drag-and-drop viewing
- Inspector tools for scene hierarchy
- WebVR support

**PlayCanvas Viewer** (`playcanvas.com/viewer`) provides:
- Instant cloud-based rendering
- No account required

**Don McCurdy's glTF Viewer** (`gltf-viewer.donmccurdy.com`) features:
- Simple drag-and-drop interface
- Local file processing (no upload)

Sources: [README.md:64-70]()

## Runtime Loaders and Engines

Runtime loaders integrate glTF assets into applications across web, mobile, and desktop platforms. This section documents the major integration paths.

### Web Engines

```mermaid
graph TB
    subgraph "Three.js Ecosystem"
        THREEJS["Three.js<br/>GLTFLoader class"]
        THREEJS_FEATURES["Supported Features<br/>Core glTF 2.0<br/>Draco compression<br/>KTX2/Basis textures<br/>Material extensions"]
    end
    
    subgraph "Babylon.js Ecosystem"
        BABYLONJS["Babylon.js<br/>SceneLoader.ImportMesh"]
        BABYLON_FEATURES["Supported Features<br/>Full glTF 2.0<br/>Extensions<br/>WebVR integration<br/>Physics engines"]
    end
    
    subgraph "WebVR Frameworks"
        AFRAME["A-Frame<br/>gltf-model component"]
        MODEL_VIEWER["model-viewer<br/>Web component by Google"]
    end
    
    GLTF_ASSET["glTF Asset"] --> THREEJS
    GLTF_ASSET --> BABYLONJS
    GLTF_ASSET --> AFRAME
    GLTF_ASSET --> MODEL_VIEWER
    
    THREEJS --> THREEJS_FEATURES
    BABYLONJS --> BABYLON_FEATURES
    
    THREEJS_FEATURES --> WEB_APP["Web Application"]
    BABYLON_FEATURES --> WEB_APP
    AFRAME --> WEBVR_APP["WebVR Application"]
    MODEL_VIEWER --> WEB_COMPONENT["Web Component<br/>Custom Element"]
```

**Web Engine Integration Architecture**

#### Three.js

Three.js provides `GLTFLoader` for loading glTF assets. Key capabilities:

- Core glTF 2.0 support including PBR materials
- Extension support: `KHR_draco_mesh_compression`, `KHR_texture_basisu`, `KHR_materials_*`
- Animation mixer integration
- Progressive loading for large assets

Usage pattern:
```
GLTFLoader.load(url) → scene graph integration
```

#### Babylon.js

Babylon.js uses `SceneLoader.ImportMesh` and `SceneLoader.Append` for glTF loading:

- Full glTF 2.0 specification compliance
- Comprehensive extension support
- WebVR and WebXR integration
- Physics engine compatibility (Cannon.js, Oimo.js, Ammo.js)

The Babylon.js sandbox (referenced above) uses this loader for previews.

#### A-Frame

A-Frame, a WebVR framework built on Three.js, provides the `gltf-model` component:

```html
<a-entity gltf-model="url: model.gltf"></a-entity>
```

This abstracts Three.js `GLTFLoader` into declarative HTML.

#### model-viewer

Google's `model-viewer` web component provides:

- Zero-configuration glTF rendering
- AR viewing on mobile (Scene Viewer on Android, AR Quick Look on iOS)
- Automatic environment lighting
- Responsive design

Usage:
```html
<model-viewer src="model.gltf" auto-rotate camera-controls></model-viewer>
```

Sources: [README.md:218-238]()

### Game Engines

Major game engines provide native glTF import capabilities:

| Engine | Integration Method | Key Features |
|--------|-------------------|--------------|
| Unity | glTF importer plugin | Material conversion to Unity Standard Shader, animation import |
| Unreal Engine | Built-in glTF import | Datasmith integration, material node generation |
| Godot | Native glTF support | Direct scene import, maintained by Juan Linietsky |

**Unity Integration**: Uses runtime or editor-time import to convert glTF scene graphs to Unity GameObjects. Materials map to Unity's Standard Shader or URP/HDRP when using Universal or High Definition Render Pipelines.

**Unreal Integration**: Datasmith uses glTF as an interchange format. Materials generate Unreal material nodes from glTF PBR parameters.

**Godot Integration**: Godot provides first-class glTF support as advocated by project lead Juan Linietsky. The engine can import glTF scenes directly into Godot's scene format.

Sources: [README.md:212](), [README.md:233]()

### Mobile SDKs

Platform-native rendering on mobile devices:

- **iOS SceneKit**: Apple's SceneKit framework supports glTF loading on iOS 12+
- **Android Filament**: Google's Filament physically-based renderer includes glTF loader
- **Android Scene Viewer**: System-level AR viewing triggered by `model-viewer` web component

Sources: [README.md:144](), [README.md:156]()

## Platform Services and Integrations

Major platform vendors have integrated glTF into their 3D content pipelines:

### Facebook/Meta

- **3D Posts**: Native glTF support for 3D content in Facebook posts
- **Spark AR**: AR effect creation platform using glTF assets
- **GLB tutorials**: Documentation for exporting from Modo, Substance Painter, Maya

Sources: [README.md:149](), [README.md:214]()

### Microsoft

Microsoft integrations span consumer and enterprise applications:

- **Paint 3D**: 3D creation tool with glTF export
- **View 3D**: Windows 10/11 system viewer for 3D files including glTF
- **Office 365**: 3D models in Word, PowerPoint, and Excel
- **Mixed Reality Home**: Windows Mixed Reality environment using glTF

Sources: [README.md:183](), [README.md:210](), [README.md:224](), [README.md:242]()

### Google

- **AR Search**: Product search results with AR preview using glTF
- **model-viewer**: Open-source web component for embedding 3D models
- **Draco**: Geometry compression library with `KHR_draco_mesh_compression` extension

Sources: [README.md:156](), [README.md:165]()

### E-Commerce

The 3D Commerce Working Group standardizes glTF usage for product visualization:

- **Material variants**: `KHR_materials_variants` extension for product color/finish options
- **Shopify integration**: Native 3D product support
- **Product visualization**: Standard format across e-commerce platforms

Sources: [README.md:142](), [README.md:157]()

## Derived Formats and Specialized Applications

Several formats extend or build upon glTF for domain-specific use cases:

### 3D Tiles

3D Tiles, maintained by CesiumGS, extends glTF for massive geospatial datasets:

```mermaid
graph TB
    subgraph "3D Tiles Format"
        TILESET["Tileset JSON<br/>Spatial hierarchy"]
        TILE["Tile Content<br/>glTF, B3DM, I3DM, PNTS"]
        GLTF_TILE["glTF Tile Content<br/>Standard glTF 2.0"]
    end
    
    subgraph "Features"
        LOD["Level of Detail<br/>Hierarchical streaming"]
        BATCH["Batch Tables<br/>Per-feature metadata"]
        STYLING["Declarative Styling<br/>Runtime visualization"]
    end
    
    TILESET --> TILE
    TILE --> GLTF_TILE
    
    TILESET --> LOD
    TILE --> BATCH
    TILE --> STYLING
    
    GEOSPATIAL["Geospatial Data<br/>Cities, terrain, BIM"] --> TILESET
    GLTF_TILE --> CESIUM["CesiumJS Renderer"]
```

**3D Tiles Architecture**

3D Tiles uses glTF as its primary content format for:
- Batched 3D models (B3DM): Buildings and structures
- Instanced 3D models (I3DM): Repeated objects like trees
- Direct glTF tiles: Standard glTF 2.0 content

Key features:
- **Hierarchical LOD**: Spatial octree/quadtree for streaming
- **Declarative styling**: Runtime visualization rules
- **Metadata integration**: Per-feature properties in batch tables

Sources: [README.md:120](), [README.md:203]()

### VRM

VRM extends glTF for VR avatar representation:

- **Humanoid mapping**: Standardized bone naming and constraints
- **Expression system**: Facial expressions via morph targets
- **Material extensions**: Anime/toon shader definitions
- **Spring bones**: Physics simulation for hair and clothing

VRM files are valid glTF 2.0 files with additional constraints and extensions specific to avatar use cases.

Sources: [README.md:121]()

## Tool Discovery Resources

### glTF Project Explorer

The official tool directory at `github.khronos.org/glTF-Project-Explorer/` provides:

- **Categorized listings**: Organized by tool type (exporters, viewers, loaders)
- **Search functionality**: Filter by platform, language, or feature support
- **Community submissions**: Open contribution model

Sources: [README.md:112]()

### glTF Generator Registry

The `glTF-Generator-Registry` repository maintains structured metadata about tools that create glTF assets:

```json
{
  "name": "Tool Name",
  "version": "1.0.0",
  "documentation": "https://...",
  "bugTracker": "https://...",
  "supportedFeatures": ["core", "extensions"]
}
```

This machine-readable registry enables:
- Automated tool discovery
- Feature comparison matrices
- Integration testing across tool chains

Sources: [README.md:116-117]()

## Community Resources

For questions about specific tools:

- **Discord**: `#gltf` channel at `khr.io/khrdiscord`
- **Forums**: Khronos Community forums at `community.khronos.org/c/gltf-general`
- **Slack**: Khronos Group Slack at `khr.io/slack`
- **Stack Overflow**: Questions tagged `gltf`

Sources: [README.md:10-12](), [README.md:23](), [README.md:124-125]()

---

# Page: Validation

# Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- specification/2.0/figures/gltfOverview-2.0.0d-small.png
- specification/2.0/figures/gltfOverview-2.0.0d.png

</details>



## Purpose and Scope

This page documents the validation tools, test assets, and strategies available for ensuring glTF specification compliance. Validation is critical in the glTF ecosystem to ensure interoperability between content creation tools (exporters), runtime engines (loaders), and viewing applications.

For information about the core specification structure and schemas that define validation rules, see [Repository Structure](#1.3). For guidance on handling compatibility and fallback mechanisms, see [Compatibility Considerations](#4.3).

---

## Overview of Validation in glTF

The glTF specification defines strict requirements through JSON schemas and prose documentation. Validation serves multiple purposes in the asset pipeline:

- **Specification Compliance**: Ensures assets conform to the glTF 2.0 specification
- **Schema Validation**: Verifies JSON structure matches the formal schema definitions
- **Semantic Validation**: Checks logical consistency (e.g., accessor bounds, index validity)
- **Extension Validation**: Validates extension-specific requirements and dependencies
- **Interoperability Testing**: Confirms assets work across different implementations

```mermaid
graph TB
    subgraph "Content Creation"
        DCC["DCC Tools<br/>(Blender, Maya, Max)"]
        EXPORTER["Exporters<br/>glTF-Blender-IO<br/>Maya2glTF"]
    end
    
    subgraph "Validation Layer"
        VALIDATOR["glTF Validator<br/>Specification compliance<br/>Schema validation"]
        ASSET_GEN["glTF-Asset-Generator<br/>Comprehensive test assets<br/>Edge case coverage"]
        SAMPLE_MODELS["Sample Models<br/>Reference implementations<br/>Known-good assets"]
    end
    
    subgraph "Consumption"
        VIEWER["Viewers<br/>Sample Viewer<br/>Sketchfab"]
        LOADER["Runtime Loaders<br/>Three.js, Babylon.js<br/>Unity, Unreal"]
    end
    
    DCC --> EXPORTER
    EXPORTER --> GLTF_ASSET["glTF Asset<br/>.gltf or .glb"]
    
    GLTF_ASSET --> VALIDATOR
    VALIDATOR --> VALIDATED["Validated Asset"]
    VALIDATOR -.reports.-> ISSUES["Validation Issues<br/>Errors, Warnings, Hints"]
    
    ASSET_GEN --> TEST_ASSETS["Test Assets"]
    TEST_ASSETS --> VALIDATOR
    
    SAMPLE_MODELS --> REFERENCE["Reference Assets"]
    REFERENCE --> VALIDATOR
    
    VALIDATED --> VIEWER
    VALIDATED --> LOADER
    
    ISSUES -.feedback.-> EXPORTER
```

**Sources:** [README.md:50-54]()

---

## The Official glTF Validator

The official glTF Validator is the authoritative tool for checking specification compliance. It is available as both a drag-and-drop web application and a command-line tool.

### Validator Features

The validator performs multiple validation passes:

1. **JSON Schema Validation**: Verifies structure against `schema/*.json` definitions
2. **GLB Container Validation**: Checks binary container format correctness
3. **Accessor Bounds Checking**: Ensures data accessors reference valid buffer ranges
4. **Index Validation**: Verifies mesh indices are within vertex attribute bounds
5. **URI Validation**: Checks resource URI syntax and accessibility
6. **Extension Validation**: Validates extension-specific requirements
7. **Cross-Reference Validation**: Ensures index references point to valid objects

### Validation Result Categories

The validator classifies issues into severity levels:

| Severity | Description | Impact |
|----------|-------------|--------|
| **Error** | Specification violation that prevents asset use | Asset is non-conformant |
| **Warning** | Potential issue that may cause problems | Asset may not work in all implementations |
| **Information** | Best practice suggestion | Asset works but could be optimized |
| **Hint** | Optional improvement | Minor quality enhancement |

### Using the Validator

**Web Interface**: The drag-and-drop validator is hosted at `http://github.khronos.org/glTF-Validator/`

**Command-Line Usage**: The validator can be integrated into build pipelines and automated testing workflows. It accepts both `.gltf` JSON files and `.glb` binary containers.

### Validation Report Structure

The validator generates structured JSON reports containing:

- **Summary Statistics**: Total vertex count, triangle count, texture dimensions
- **Issue List**: Categorized by severity with line numbers and property paths
- **Extension Support**: Lists used and required extensions
- **Resource Information**: Buffer sizes, image formats, compression status

```mermaid
graph LR
    subgraph "Validation Pipeline"
        INPUT["Input Asset<br/>.gltf or .glb"]
        PARSE["JSON Parser<br/>GLB Reader"]
        SCHEMA["Schema Validator<br/>JSON Schema check"]
        SEMANTIC["Semantic Validator<br/>Cross-reference checks<br/>Bounds validation"]
        EXTENSION["Extension Validator<br/>Extension-specific rules"]
        REPORT["Validation Report<br/>Errors, Warnings, Info, Hints"]
    end
    
    INPUT --> PARSE
    PARSE --> SCHEMA
    SCHEMA --> SEMANTIC
    SEMANTIC --> EXTENSION
    EXTENSION --> REPORT
    
    PARSE -.invalid JSON.-> ERROR1["Error: Parse failure"]
    SCHEMA -.schema mismatch.-> ERROR2["Error: Schema violation"]
    SEMANTIC -.out of bounds.-> ERROR3["Error: Invalid reference"]
    EXTENSION -.missing required.-> ERROR4["Error: Extension not found"]
```

**Sources:** [README.md:53]()

---

## glTF-Asset-Generator

The glTF-Asset-Generator is a comprehensive test suite that generates glTF assets covering edge cases, feature combinations, and specification requirements. It is essential for validating importer implementations.

### Test Asset Categories

The Asset Generator produces test assets organized by feature:

| Category | Description | Purpose |
|----------|-------------|---------|
| **Mesh Primitive Attributes** | Various attribute combinations (POSITION, NORMAL, TANGENT, TEXCOORD) | Test vertex attribute handling |
| **Mesh Primitive Modes** | Different topology types (POINTS, LINES, TRIANGLES, TRIANGLE_STRIP) | Test primitive rendering modes |
| **Material Properties** | PBR metallic-roughness variations | Test material property support |
| **Material Alpha Modes** | OPAQUE, MASK, BLEND with various combinations | Test alpha blending and masking |
| **Texture Coordinates** | Multiple texture coordinate sets, transforms | Test UV mapping |
| **Animation** | Various interpolation modes, target properties | Test animation system |
| **Skin** | Skeletal animation with joint hierarchies | Test skinning implementation |
| **Node Properties** | Transform matrices, TRS decomposition | Test scene graph transforms |
| **Buffer Interleaving** | Interleaved vs. non-interleaved data | Test buffer view stride handling |

### Test Asset Structure

Each test asset includes:

- **Positive Test Cases**: Valid glTF demonstrating correct feature usage
- **Negative Test Cases**: Invalid glTF for error handling validation
- **Minimal Assets**: Smallest possible assets testing single features
- **Comprehensive Assets**: Complex assets combining multiple features

### Integration with Validation Workflow

```mermaid
graph TB
    subgraph "Asset Generator"
        GENERATOR["glTF-Asset-Generator<br/>Test case definitions"]
        GENERATE["Generate Assets<br/>Programmatic creation"]
        TEST_SUITE["Test Asset Suite<br/>Positive and negative cases"]
    end
    
    subgraph "Validation Process"
        YOUR_LOADER["Your Loader<br/>Implementation under test"]
        VALIDATOR["glTF Validator<br/>Verify test assets"]
        REFERENCE["Reference Renderer<br/>Sample Viewer"]
    end
    
    subgraph "Results"
        PASSED["Passed Tests<br/>Feature support confirmed"]
        FAILED["Failed Tests<br/>Implementation issues"]
        VISUAL["Visual Comparison<br/>Rendering correctness"]
    end
    
    GENERATOR --> GENERATE
    GENERATE --> TEST_SUITE
    
    TEST_SUITE --> VALIDATOR
    VALIDATOR -.validates.-> TEST_SUITE
    
    TEST_SUITE --> YOUR_LOADER
    TEST_SUITE --> REFERENCE
    
    YOUR_LOADER --> PASSED
    YOUR_LOADER --> FAILED
    
    YOUR_LOADER -.compare rendering.-> VISUAL
    REFERENCE -.compare rendering.-> VISUAL
```

**Sources:** [README.md:51]()

---

## Sample Models

The glTF-Sample-Models repository provides reference implementations demonstrating correct usage of glTF features. These models serve as both validation references and learning resources.

### Sample Model Categories

**Core Features**:
- Basic meshes with single primitives
- Multi-primitive meshes
- Textured models with various material properties
- Animated models with skeletal and morph target animation

**Extension Examples**:
- `KHR_materials_pbrSpecularGlossiness` (legacy, now deprecated)
- `KHR_materials_transmission`, `KHR_materials_volume`
- `KHR_draco_mesh_compression`
- `KHR_lights_punctual`
- Extension combination examples

**Complexity Levels**:
- **Minimal Models**: Single-feature demonstrations
- **Standard Models**: Real-world assets with moderate complexity
- **Complex Models**: High-detail assets testing implementation limits

### Using Sample Models for Validation

Sample models serve multiple validation purposes:

1. **Exporter Testing**: Verify exported assets match known-good structure
2. **Loader Testing**: Confirm correct parsing and rendering
3. **Visual Regression Testing**: Compare rendering output against reference images
4. **Performance Benchmarking**: Measure loading and rendering performance

```mermaid
graph TB
    subgraph "Sample Model Repository"
        CORE["Core Samples<br/>Basic features<br/>Box, Cube, Triangle"]
        MATERIAL["Material Samples<br/>PBR variations<br/>Alpha modes, textures"]
        ANIMATION["Animation Samples<br/>Interpolation types<br/>Morph targets, skinning"]
        EXTENSION["Extension Samples<br/>KHR extensions<br/>Feature combinations"]
    end
    
    subgraph "Validation Use Cases"
        EXPORTER_TEST["Exporter Testing<br/>Compare output structure<br/>Verify feature support"]
        LOADER_TEST["Loader Testing<br/>Parse and render<br/>Check completeness"]
        VISUAL_TEST["Visual Testing<br/>Screenshot comparison<br/>Rendering accuracy"]
        LEARN["Learning Resource<br/>Example implementations<br/>Best practices"]
    end
    
    CORE --> EXPORTER_TEST
    MATERIAL --> EXPORTER_TEST
    ANIMATION --> EXPORTER_TEST
    EXTENSION --> EXPORTER_TEST
    
    CORE --> LOADER_TEST
    MATERIAL --> LOADER_TEST
    ANIMATION --> LOADER_TEST
    EXTENSION --> LOADER_TEST
    
    CORE --> VISUAL_TEST
    MATERIAL --> VISUAL_TEST
    ANIMATION --> VISUAL_TEST
    
    CORE --> LEARN
    MATERIAL --> LEARN
    ANIMATION --> LEARN
    EXTENSION --> LEARN
```

### Reference Rendering

The Khronos Sample Viewer provides the reference WebGL PBR implementation for visual validation. Comparing your renderer's output against the Sample Viewer ensures correct interpretation of material properties, lighting, and extensions.

**Sources:** [README.md:50-55]()

---

## Validation Best Practices

### During Asset Creation

**Pre-Export Checklist**:
- Verify units and scale are correct
- Ensure textures are power-of-two dimensions (when possible)
- Check UV coordinates are within valid ranges
- Validate material properties are physically plausible
- Test animations play correctly in DCC tool

**Post-Export Validation**:
1. Run asset through glTF Validator immediately
2. Address all errors before proceeding
3. Review warnings for potential compatibility issues
4. Test in multiple viewers (Sample Viewer, Sketchfab)
5. Verify file size is reasonable (check for uncompressed textures)

### Automated Validation Pipeline

Integrate validation into your build process:

```mermaid
graph LR
    subgraph "Automated Pipeline"
        COMMIT["Git Commit<br/>Asset changes"]
        CI["CI System<br/>GitHub Actions, Jenkins"]
        VALIDATE["Run Validator<br/>Check all .gltf files"]
        TEST["Run Test Suite<br/>Asset Generator cases"]
        VISUAL["Visual Tests<br/>Screenshot comparison"]
        DEPLOY["Deploy Assets<br/>Only if validation passes"]
    end
    
    COMMIT --> CI
    CI --> VALIDATE
    VALIDATE -.pass.-> TEST
    VALIDATE -.fail.-> BLOCK["Block Deployment<br/>Report errors"]
    TEST -.pass.-> VISUAL
    TEST -.fail.-> BLOCK
    VISUAL -.pass.-> DEPLOY
    VISUAL -.fail.-> BLOCK
```

### Common Validation Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| **Accessor out of bounds** | BufferView too small for accessor | Verify `byteOffset + count * stride <= bufferView.byteLength` |
| **Invalid indices** | Index references non-existent vertex | Ensure all indices are `< vertexCount` |
| **Missing required extension** | Extension in `extensionsRequired` not listed in `extensionsUsed` | Add to `extensionsUsed` array |
| **Invalid URI** | Malformed data URI or file path | Validate URI syntax, check file exists |
| **Unsupported image format** | Image MIME type not PNG or JPEG | Convert to supported format |
| **Non-normalized quaternion** | Rotation quaternion length != 1.0 | Normalize: `q / sqrt(x² + y² + z² + w²)` |
| **Negative scale determinant** | Mirroring in transform | Use separate mesh with flipped winding order |

### Extension-Specific Validation

When using extensions:

1. **Declare Properly**: All extensions must be in `extensionsUsed`
2. **Required vs Optional**: Use `extensionsRequired` only when fallback is impossible
3. **Test Without Extension**: Verify fallback behavior when extension is not supported
4. **Validate Extension Schema**: Each extension has its own schema validation rules

**Example: Validating Draco Compression**
- Verify `KHR_draco_mesh_compression` is in `extensionsUsed`
- Check `bufferView` referenced by Draco extension exists
- Ensure primitive has fallback attributes (non-compressed) when possible
- Test both Draco-capable and non-capable loaders

### Performance Validation

Beyond correctness, validate performance characteristics:

- **Triangle Count**: Check polygon density is appropriate for target platform
- **Draw Call Count**: Minimize by merging meshes where possible
- **Texture Resolution**: Ensure textures are appropriately sized
- **Buffer Size**: Verify binary data is reasonably compressed
- **Animation Complexity**: Check keyframe count and sampling rate

**Sources:** [README.md:50-54]()

---

## Validation Workflow Integration

### For Content Creators

1. **Export from DCC Tool** (Blender, Maya, 3DS Max)
2. **Run glTF Validator** on exported file
3. **Address Errors and Warnings** iteratively
4. **Preview in Sample Viewer** for visual verification
5. **Test in Target Application** (web viewer, game engine)
6. **Run Asset Generator Tests** if building a loader

### For Tool Developers

Building an exporter or loader requires comprehensive validation:

```mermaid
graph TD
    subgraph "Exporter Development"
        EXPORT_DEV["Develop Exporter<br/>Create glTF output"]
        EXPORT_VALIDATE["Validate Output<br/>Run validator on exports"]
        EXPORT_SAMPLE["Compare to Samples<br/>Match reference structure"]
        EXPORT_GENERATOR["Test with Generator<br/>Verify all features"]
    end
    
    subgraph "Loader Development"
        LOAD_DEV["Develop Loader<br/>Parse glTF input"]
        LOAD_VALIDATE["Validate Inputs<br/>Test with valid/invalid assets"]
        LOAD_SAMPLE["Load Samples<br/>Test reference models"]
        LOAD_GENERATOR["Run Generator Suite<br/>Test all features"]
        LOAD_VISUAL["Visual Validation<br/>Compare to Sample Viewer"]
    end
    
    EXPORT_DEV --> EXPORT_VALIDATE
    EXPORT_VALIDATE --> EXPORT_SAMPLE
    EXPORT_SAMPLE --> EXPORT_GENERATOR
    EXPORT_GENERATOR -.iterate.-> EXPORT_DEV
    
    LOAD_DEV --> LOAD_VALIDATE
    LOAD_VALIDATE --> LOAD_SAMPLE
    LOAD_SAMPLE --> LOAD_GENERATOR
    LOAD_GENERATOR --> LOAD_VISUAL
    LOAD_VISUAL -.iterate.-> LOAD_DEV
```

### VSCode Integration

The glTF VSCode Extension provides integrated validation workflow:

- **Inline Validation**: Real-time error highlighting in editor
- **Preview Pane**: 3D preview alongside JSON editing
- **Validation Report**: Detailed report in problems panel
- **Quick Fixes**: Suggested fixes for common issues

**Sources:** [README.md:70]()

---

## Validation Tools Reference

### Available Tools

| Tool | Type | Use Case | Access |
|------|------|----------|--------|
| **glTF Validator** | Web + CLI | Official validation | `http://github.khronos.org/glTF-Validator/` |
| **glTF-Asset-Generator** | Test suite | Comprehensive testing | GitHub repository |
| **Sample Models** | Asset library | Reference implementations | GitHub repository |
| **Sample Viewer** | Web renderer | Visual validation | `http://github.khronos.org/glTF-Sample-Viewer/` |
| **VSCode Extension** | Editor plugin | Development workflow | Visual Studio Marketplace |

### Validation Report Example

A typical validation report includes:

```json
{
  "uri": "model.gltf",
  "mimeType": "model/gltf+json",
  "validatorVersion": "2.0.0",
  "validatedAt": "2023-01-01T00:00:00Z",
  "issues": {
    "numErrors": 0,
    "numWarnings": 1,
    "numInfos": 2,
    "numHints": 1,
    "messages": [
      {
        "code": "ACCESSOR_MIN_MISMATCH",
        "message": "Declared minimum does not match actual data",
        "severity": 1,
        "pointer": "/accessors/0/min"
      }
    ]
  },
  "info": {
    "version": "2.0",
    "generator": "Blender 3.0.0",
    "extensionsUsed": ["KHR_materials_transmission"],
    "resources": [
      {
        "pointer": "/buffers/0",
        "mimeType": "application/octet-stream",
        "byteLength": 12345
      }
    ],
    "primitivesCount": 10,
    "maxAttributesUsed": 4
  }
}
```

### Interpreting Validation Results

**Critical Path Issues**:
- Address all **Errors** before deployment
- Review **Warnings** for compatibility with specific platforms
- Consider **Info** messages for optimization opportunities

**Extension Validation**:
- Verify `extensionsUsed` matches actual extension usage
- Check `extensionsRequired` is minimal (only truly required extensions)
- Test fallback rendering when extensions are unsupported

**Performance Indicators**:
- High primitive count may indicate need for mesh optimization
- Large buffer sizes suggest opportunities for compression
- Multiple small textures could be combined into atlases

**Sources:** [README.md:50-70]()

---

## Summary

Validation is a critical component of the glTF ecosystem that ensures interoperability across tools and platforms. The three-tier validation approach—official Validator for compliance checking, Asset Generator for comprehensive testing, and Sample Models for reference implementations—provides robust coverage for both content creators and tool developers.

Key takeaways:
- Always validate assets with the official glTF Validator before deployment
- Use glTF-Asset-Generator when developing importers to ensure comprehensive feature support
- Reference Sample Models for correct implementation patterns
- Integrate validation into automated build pipelines
- Test across multiple viewers and platforms for maximum compatibility

For tool ecosystem details, see [Tools Ecosystem](#4.1). For handling compatibility across glTF versions and extensions, see [Compatibility Considerations](#4.3).

**Sources:** [README.md:14-70]()

---

# Page: Compatibility Considerations

# Compatibility Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extensions/2.0/Archived/KHR_materials_pbrSpecularGlossiness/README.md
- extensions/2.0/Archived/KHR_techniques_webgl/README.md
- extensions/2.0/Khronos/KHR_materials_anisotropy/README.md
- extensions/2.0/Khronos/KHR_materials_clearcoat/README.md
- extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md
- extensions/2.0/Khronos/KHR_materials_ior/README.md
- extensions/2.0/Khronos/KHR_materials_iridescence/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/README.md
- extensions/2.0/Khronos/KHR_materials_sheen/figures/cushion.png
- extensions/2.0/Khronos/KHR_materials_specular/README.md
- extensions/2.0/Khronos/KHR_materials_transmission/README.md
- extensions/2.0/Khronos/KHR_materials_unlit/README.md
- extensions/2.0/Khronos/KHR_materials_volume/README.md
- extensions/2.0/Vendor/ADOBE_materials_clearcoat_specular/README.md
- extensions/2.0/Vendor/ADOBE_materials_thin_transparency/README.md
- extensions/README.md
- specification/2.0/Makefile
- specification/2.0/Specification.adoc
- specification/2.0/docinfo.html
- specification/2.0/figures/coordinate-system.png
- specification/2.0/figures/figures.pptx
- specification/2.0/figures/padding-mat2-1byte.svg
- specification/2.0/figures/padding-mat3-1byte.svg
- specification/2.0/figures/padding-mat3-2byte.svg
- specification/2.0/khronos.css

</details>



## Purpose and Scope

This document outlines key compatibility considerations for the glTF format, focusing on cross-platform support, extension handling, backward/forward compatibility, and implementation guidelines. This information is essential for developers implementing glTF parsers, exporters, or creating content that needs to work across multiple platforms and applications.

For validation-specific concerns, see [Validation](#4.1).

## Core Compatibility

glTF 2.0 introduces numerous improvements over glTF 1.0, but these versions are not directly compatible. Applications should clearly specify which version they support. This document primarily addresses compatibility considerations for glTF 2.0.

### File Format Compatibility

glTF supports both JSON (.gltf) and binary (.glb) formats. Both represent identical content with different packaging:

```mermaid
flowchart LR
    subgraph "glTF JSON Format (.gltf)"
        JSON["JSON Document"] --> ExtBin["External Binary (.bin)"]
        JSON --> ExtImg["External Images"]
    end
    
    subgraph "glTF Binary Format (.glb)"
        Header["GLB Header"] --> JsonChunk["JSON Chunk"]
        JsonChunk --> BinChunk["Binary Chunk"]
    end
```

Sources: [specification/2.0/README.md](), [README.md:6-45]()

### Data Access Compatibility

Consistent access to binary data is achieved through the accessor pattern:

```mermaid
flowchart TD
    App["Application"] --> |"Requests data"| Accessor["Accessor"]
    
    subgraph "Data Access Chain"
        Accessor --> |"Views into"| BufferView["BufferView"]
        BufferView --> |"References"| Buffer["Buffer"]
    end
    
    subgraph "Source Formats"
        Buffer --> GLB["GLB Binary Chunk"]
        Buffer --> BinFile["External .bin File"]
        Buffer --> DataURI["Data URI (embedded)"]
    end
```

This abstraction ensures data can be consistently accessed regardless of storage method.

Sources: [specification/2.0/schema/accessor.schema.json](), [specification/2.0/schema/bufferView.schema.json](), [specification/2.0/schema/glTF.schema.json]()

## Extension Compatibility

Extensions enhance glTF capabilities but may create compatibility challenges. Understanding how to handle extensions is critical for maximizing compatibility.

### Extension Mechanism

All extensions in glTF follow a consistent pattern:

```mermaid
flowchart TD
    glTF["glTF Root"] --> ExtUsed["extensionsUsed: array of names"]
    glTF --> ExtRequired["extensionsRequired: array of names"]
    
    subgraph "Any glTF Object"
        Object["Base glTF Object"] --> Extensions["extensions: {...}"]
        Extensions --> KHR["KHR_extension_name: {...}"]
        Extensions --> EXT["EXT_extension_name: {...}"]
        Extensions --> VENDOR["VENDOR_extension_name: {...}"]
    end
```

Sources: [extensions/README.md:134-158]()

### Extension Types and Requirements

The extension system has a hierarchical structure with different compatibility implications:

| Extension Type | Prefix | Status | Compatibility Implication |
|----------------|--------|--------|---------------------------|
| Khronos | KHR_ | Ratified | Most stable, covered by Khronos IP framework |
| Multi-vendor | EXT_ | Varies | Not covered by IP framework (with exceptions) |
| Vendor-specific | VENDOR_ | Vendor-defined | Least portable, specific to vendor requirements |

Extensions listed in `extensionsRequired` are critical for proper asset rendering, while those only in `extensionsUsed` can be gracefully ignored if unsupported.

```mermaid
flowchart LR
    subgraph "Extension Impact"
        ExtensionsUsed["extensionsUsed"] --> |"Lists all extensions"| AllExt["All extensions in the asset"]
        ExtensionsRequired["extensionsRequired"] --> |"Lists critical extensions"| CriticalExt["Critical for proper rendering"]
    end
    
    subgraph "Handling Logic"
        Parser["Parser/Renderer"] --> CheckRequired{"Support all\nrequired?"}
        CheckRequired -->|"Yes"| LoadAsset["Load asset normally"]
        CheckRequired -->|"No"| ErrorState["Error or fallback rendering"]
        
        LoadAsset --> CheckUsed{"Support all\nused?"}
        CheckUsed -->|"Yes"| FullSupport["Full feature support"]
        CheckUsed -->|"No"| PartialSupport["Ignore unsupported features"]
    end
```

Sources: [extensions/README.md:170-174](), [specification/2.0/schema/glTF.schema.json:9-26]()

### Determining Required Extensions

An extension is required if an asset cannot be properly loaded without it. Common examples include:

1. Mesh compression extensions (when no uncompressed fallback is provided)
2. Texture format extensions (when no standard format fallback exists)

Material extensions are typically not required since the core material can serve as a fallback.

Sources: [extensions/README.md:171-173]()

## Material Extension Compatibility

Material extensions present specific compatibility challenges due to their interaction with each other and the core material model.

### Extension Interactions and Exclusions

```mermaid
flowchart TD
    BaseMaterial["Core PBR Material"] --> Unlit["KHR_materials_unlit"]
    BaseMaterial --> SpecGloss["KHR_materials_pbrSpecularGlossiness\n(Archived)"]
    
    BaseMaterial --> Transmission["KHR_materials_transmission"]
    BaseMaterial --> Specular["KHR_materials_specular"]
    BaseMaterial --> IOR["KHR_materials_ior"]
    BaseMaterial --> Volume["KHR_materials_volume"]
    
    Transmission --- IOR
    Transmission --- Volume
    Specular --- IOR
    
    subgraph "Material Layers"
        BaseMaterial --> Clearcoat["KHR_materials_clearcoat"]
        BaseMaterial --> Sheen["KHR_materials_sheen"]
        BaseMaterial --> Anisotropy["KHR_materials_anisotropy"]
        BaseMaterial --> Iridescence["KHR_materials_iridescence"]
    end
    
    style Unlit fill:#f9f9f9
    style SpecGloss fill:#f9f9f9
```

This diagram shows the relationships between material extensions. Dotted lines indicate extensions that interact with each other.

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:41-42](), [extensions/2.0/Khronos/KHR_materials_specular/README.md:126-132](), [extensions/2.0/Khronos/KHR_materials_transmission/README.md:149-156]()

### Material Extension Exclusions

Many material extensions have explicit exclusions:

| Extension | Cannot be used with |
|-----------|---------------------|
| KHR_materials_volume | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_transmission | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_specular | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_ior | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_clearcoat | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_sheen | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_anisotropy | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |
| KHR_materials_iridescence | KHR_materials_pbrSpecularGlossiness, KHR_materials_unlit |

Mixing extensions that have the same exclusions may be possible, but the result when combining other incompatible extensions is undefined.

Sources: [extensions/2.0/Khronos/KHR_materials_volume/README.md:45-47](), [extensions/2.0/Khronos/KHR_materials_specular/README.md:47-50](), [extensions/2.0/Khronos/KHR_materials_transmission/README.md:49-53]()

### Special Cases

#### KHR_materials_unlit

Assets using `KHR_materials_unlit` can define fallback PBR parameters for renderers that don't support the extension. For best results:

- Set `metallicFactor` to `0` and `emissiveFactor` to `[0, 0, 0]`
- Set `roughnessFactor` greater than `0.5`
- Omit `metallicRoughnessTexture`, `occlusionTexture`, `emissiveTexture`, and `normalTexture`

Sources: [extensions/2.0/Khronos/KHR_materials_unlit/README.md:142-149]()

#### Archived Extensions

`KHR_materials_pbrSpecularGlossiness` has been superseded by `KHR_materials_specular`. Content using the archived extension should be migrated to the newer one.

Sources: [extensions/2.0/Archived/KHR_materials_pbrSpecularGlossiness/README.md:26]()

## Cross-Platform Considerations

### Base Format Portability

The core glTF 2.0 format is designed for maximum portability across platforms. Consider these guidelines for the most compatible assets:

1. Use only core features when maximum compatibility is required
2. Use `KHR_` extensions when additional features are needed but broad support is important
3. Include graceful fallbacks for extensions when possible

### Web Platform Specifics

When targeting web platforms:

1. Use compressed texture formats compatible with the web (KHR_texture_basisu)
2. Be aware of memory limitations on mobile browsers
3. Consider progressive loading approaches for large models

### Mobile Platform Considerations

Mobile platforms have specific constraints:

1. Use mesh compression (KHR_draco_mesh_compression, EXT_meshopt_compression) for bandwidth and memory efficiency
2. Be mindful of texture size limits on mobile GPUs
3. Consider simplified materials (even KHR_materials_unlit) for performance-constrained devices

## Implementation Strategies

### Handling Required Extensions

When implementing a glTF parser, use this approach for extensions:

```mermaid
flowchart TD
    Start["Parse glTF JSON"] --> CheckExtReq{"extensionsRequired\npresent?"}
    CheckExtReq -->|"No"| ParseCore["Parse core structure"]
    CheckExtReq -->|"Yes"| CheckSupport{"Support all\nrequired extensions?"}
    
    CheckSupport -->|"No"| ErrorState["Error: Cannot load asset"]
    CheckSupport -->|"Yes"| ParseCore
    
    ParseCore --> CheckExtUsed{"extensionsUsed\npresent?"}
    CheckExtUsed -->|"No"| Complete["Complete parsing"]
    CheckExtUsed -->|"Yes"| ProcessExts["Process supported extensions"]
    ProcessExts --> IgnoreUnsupported["Ignore unsupported extensions"]
    IgnoreUnsupported --> Complete
```

Sources: [extensions/README.md:159-174](), [specification/2.0/schema/glTF.schema.json:9-26]()

### Material Extension Processing Order

When multiple material extensions are present, proper processing order is important:

1. Process core material properties first
2. Apply KHR_materials_unlit if present (overriding standard PBR)
3. Apply volume, transmission, and IOR extensions
4. Apply surface material modifications (clearcoat, sheen, specular, etc.)
5. Apply emissive strength last

This order ensures proper layering of material properties.

### Animation Compatibility

When supporting animations:

1. Check supported interpolation types (LINEAR, STEP, CUBICSPLINE)
2. Verify target properties (translation, rotation, scale, weights)
3. Handle custom extension-defined target properties appropriately

Sources: [specification/2.0/schema/animation.sampler.schema.json:14-35](), [specification/2.0/schema/animation.channel.target.schema.json:13-32]()

## Best Practices for Maximum Compatibility

### Content Creation

1. **Provide fallbacks**: When using extensions, provide core glTF fallbacks when possible
2. **Avoid required extensions**: Mark extensions as required only when absolutely necessary
3. **Test across implementations**: Verify assets work in multiple viewers/engines
4. **Use standard extensions**: Prefer KHR extensions over vendor-specific ones

### Implementation

1. **Graceful fallbacks**: Handle missing extensions gracefully with sensible defaults
2. **Feature detection**: Clearly communicate supported and unsupported features
3. **Error handling**: Provide clear error messages for unsupported required extensions
4. **Validation**: Validate glTF assets against the schema and specification requirements

Sources: [extensions/README.md:134-174](), [README.md:53-56]()

## Conclusion

Compatibility considerations are crucial for creating and processing glTF assets that work across diverse environments. By understanding extension mechanisms, material interactions, and implementation strategies, developers can create robust glTF content and processing pipelines.

The glTF format continues to evolve, with new extensions being proposed and ratified. Stay current with the specification and extension registry to ensure ongoing compatibility.

Sources: [extensions/README.md:31-77](), [README.md:264-265]()