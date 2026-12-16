<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glTF · page 3 Extension System · fetched 2026-11-12 -->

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

