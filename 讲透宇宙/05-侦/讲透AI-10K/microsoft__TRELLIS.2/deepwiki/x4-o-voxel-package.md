<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · extra page O-Voxel Package · fetched 2026-11-19 -->

# O-Voxel Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The O-Voxel package is a core library that handles bidirectional conversion between textured meshes and the O-Voxel representation. This page documents the package's architecture, API surface, conversion operations, and performance characteristics. For conceptual information about the O-Voxel representation itself, see [O-Voxel Representation](#3.1). For information about other high-performance backends, see [FlexGEMM](#4.2.2) and [CuMesh](#4.2.3).

**Sources:** [README.md:1-224]()

## Package Overview

The O-Voxel package provides the essential infrastructure for working with the O-Voxel representation in TRELLIS.2. It is responsible for converting between traditional mesh representations and the field-free sparse voxel structure, as well as exporting final results to standard 3D formats.

The package enables two critical workflows:
- **Mesh → O-Voxel**: Converting textured meshes into the O-Voxel representation for training or processing (< 10s on single CPU)
- **O-Voxel → Mesh**: Decoding O-Voxel structures back to textured meshes for rendering and export (< 100ms on CUDA)

**Sources:** [README.md:42-43](), [README.md:193-194]()

## Package Architecture

The O-Voxel package is structured around conversion operations and post-processing utilities. The primary entry point for export functionality is through the `o_voxel.postprocess` module.

```mermaid
graph TB
    subgraph "o_voxel_package[o-voxel Package]"
        postprocess["o_voxel.postprocess"]
        conversion["Conversion Logic"]
        export["Export Utilities"]
    end
    
    subgraph "external_deps[External Dependencies]"
        cumesh["CuMesh<br/>Mesh Processing"]
        eigen["Eigen (optional)<br/>Linear Algebra"]
        torch["PyTorch<br/>Tensor Operations"]
    end
    
    subgraph "input_data[Input Data Structures]"
        vertices["vertices<br/>Tensor[N, 3]"]
        faces["faces<br/>Tensor[F, 3]"]
        attr_volume["attr_volume<br/>Sparse Attribute Volume"]
        coords["coords<br/>Voxel Coordinates"]
        attr_layout["attr_layout<br/>Attribute Channel Layout"]
    end
    
    subgraph "output_formats[Output Formats]"
        glb_obj["GLB Object<br/>pygltflib.GLTF2"]
        mesh_obj["Mesh Object<br/>vertices + faces + attrs"]
    end
    
    postprocess --> export
    postprocess --> conversion
    
    export --> cumesh
    conversion --> cumesh
    conversion -.optional.-> eigen
    
    input_data --> conversion
    conversion --> output_formats
    export --> output_formats
    
    cumesh --> torch
```

**Diagram: O-Voxel Package Architecture and Dependencies**

The package integrates tightly with CuMesh for high-performance mesh operations during both conversion and post-processing. Optional Eigen integration provides additional linear algebra capabilities for mathematical operations.

**Sources:** [README.md:193-199]()

## Core Data Structures

The O-Voxel package works with specific data structures that represent the sparse voxel format and its associated attributes.

| Structure | Type | Description |
|-----------|------|-------------|
| `vertices` | `Tensor[N, 3]` | Mesh vertex positions in 3D space |
| `faces` | `Tensor[F, 3]` | Triangle face indices into vertex array |
| `attr_volume` | Sparse Volume | Sparse tensor containing voxel attributes (color, roughness, etc.) |
| `coords` | `Tensor[V, 3]` | Integer coordinates of occupied voxels in the sparse grid |
| `attr_layout` | Layout Object | Describes the channel organization within `attr_volume` |
| `voxel_size` | `float` | Physical size of each voxel in world space |
| `aabb` | `List[List[float]]` | Axis-aligned bounding box `[[min_x, min_y, min_z], [max_x, max_y, max_z]]` |

The sparse representation stores only occupied voxels and their attributes, making it memory-efficient for complex geometry with large empty regions.

**Sources:** [README.md:152-167]()

## GLB Export API

The primary export function is `o_voxel.postprocess.to_glb`, which converts O-Voxel structures into the GLB format for use in standard 3D applications.

```mermaid
flowchart LR
    subgraph "inputs[Input Parameters]"
        vert["vertices<br/>Mesh Geometry"]
        faces_in["faces<br/>Triangle Indices"]
        attr["attr_volume<br/>Voxel Attributes"]
        coords_in["coords<br/>Voxel Positions"]
        layout["attr_layout<br/>Channel Layout"]
        vsize["voxel_size<br/>Scale Factor"]
        aabb_in["aabb<br/>Bounding Box"]
    end
    
    subgraph "processing[Processing Pipeline]"
        decimate["Decimation<br/>decimation_target"]
        remesh_op["Remeshing<br/>remesh_band<br/>remesh_project"]
        bake["Texture Baking<br/>texture_size"]
    end
    
    subgraph "output[Output]"
        glb_export["GLB Object<br/>extension_webp option"]
    end
    
    inputs --> processing
    processing --> output
```

**Diagram: GLB Export Pipeline via `o_voxel.postprocess.to_glb`**

### Function Signature

```python
o_voxel.postprocess.to_glb(
    vertices,           # Tensor[N, 3]: vertex positions
    faces,              # Tensor[F, 3]: face indices
    attr_volume,        # Sparse volume: voxel attributes
    coords,             # Tensor[V, 3]: voxel coordinates
    attr_layout,        # Layout: attribute channel configuration
    voxel_size,         # float: voxel size in world space
    aabb,               # [[x_min, y_min, z_min], [x_max, y_max, z_max]]
    decimation_target,  # int: target face count (e.g., 1000000)
    texture_size,       # int: texture resolution (e.g., 4096)
    remesh,             # bool: enable remeshing
    remesh_band,        # int: remeshing band parameter
    remesh_project,     # int: remeshing projection parameter
    verbose             # bool: enable logging
)
```

**Sources:** [README.md:152-167]()

### Export Parameters

| Parameter | Type | Purpose | Example Value |
|-----------|------|---------|---------------|
| `decimation_target` | `int` | Target number of faces after simplification | `1000000` |
| `texture_size` | `int` | Resolution of baked texture maps | `4096` |
| `remesh` | `bool` | Whether to apply remeshing for improved topology | `True` |
| `remesh_band` | `int` | Controls remeshing region width | `1` |
| `remesh_project` | `int` | Projection parameter for remeshing | `0` |
| `extension_webp` | `bool` | Export textures in WebP format (smaller files) | `True` |
| `verbose` | `bool` | Enable detailed logging during export | `True` |

The `decimation_target` of 1,000,000 faces is a common choice that balances detail with compatibility (nvdiffrast limit is 16,777,216 faces before decimation).

**Sources:** [README.md:160-166]()

## Usage Example

The following code demonstrates typical usage of the O-Voxel package for exporting a generated mesh:

```python
import o_voxel

# Assume 'mesh' is a result from Trellis2ImageTo3DPipeline
mesh.simplify(16777216)  # nvdiffrast limit

# Export to GLB with PBR materials
glb = o_voxel.postprocess.to_glb(
    vertices            =   mesh.vertices,
    faces               =   mesh.faces,
    attr_volume         =   mesh.attrs,
    coords              =   mesh.coords,
    attr_layout         =   mesh.layout,
    voxel_size          =   mesh.voxel_size,
    aabb                =   [[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target   =   1000000,
    texture_size        =   4096,
    remesh              =   True,
    remesh_band         =   1,
    remesh_project      =   0,
    verbose             =   True
)

# Export file with WebP texture compression
glb.export("sample.glb", extension_webp=True)
```

The output GLB file contains:
- Decimated mesh geometry
- PBR material textures (base color, roughness, metallic, opacity)
- UV mapping generated by CuMesh

**Note:** Exported GLB files use `OPAQUE` alpha mode by default. While the alpha channel is preserved in textures, it must be manually connected to the material's opacity input in 3D software to enable transparency.

**Sources:** [README.md:152-174]()

## Performance Characteristics

The O-Voxel package is designed for high-performance conversion operations with distinct CPU and GPU code paths:

```mermaid
graph LR
    subgraph "mesh_to_ovox[Mesh → O-Voxel]"
        mesh_input["Textured Mesh<br/>CPU Input"]
        cpu_convert["CPU Conversion<br/>Single-threaded"]
        ovox_result["O-Voxel Structure<br/>< 10 seconds"]
    end
    
    subgraph "ovox_to_mesh[O-Voxel → Mesh]"
        ovox_input["O-Voxel Structure<br/>GPU Input"]
        cuda_convert["CUDA Conversion<br/>Parallel Processing"]
        mesh_result["Textured Mesh<br/>< 100 milliseconds"]
    end
    
    mesh_input --> cpu_convert
    cpu_convert --> ovox_result
    
    ovox_input --> cuda_convert
    cuda_convert --> mesh_result
```

**Diagram: Bidirectional Conversion Performance**

### Benchmark Summary

| Operation | Hardware | Time | Notes |
|-----------|----------|------|-------|
| Mesh → O-Voxel | Single CPU Core | < 10 seconds | Rendering-free, optimization-free |
| O-Voxel → Mesh | CUDA GPU | < 100 milliseconds | Parallelized extraction |

The asymmetry in timing reflects the different use cases:
- **Mesh → O-Voxel**: Used primarily during dataset preparation, where CPU-based processing is acceptable
- **O-Voxel → Mesh**: Used during inference and interactive workflows, requiring real-time GPU acceleration

Both conversions are "instant" in the sense that they avoid iterative optimization or rendering-based approaches used by traditional methods.

**Sources:** [README.md:40-43]()

## Topology Handling Capabilities

The O-Voxel representation, implemented by this package, supports arbitrary topology that traditional iso-surface methods cannot handle:

| Topology Type | Supported | Description |
|---------------|-----------|-------------|
| **Open Surfaces** | ✅ | Non-closed meshes like clothing, leaves, or paper-thin objects |
| **Non-manifold Geometry** | ✅ | Meshes with edges shared by more than two faces |
| **Internal Enclosed Structures** | ✅ | Nested geometry with internal cavities |
| **Sharp Features** | ✅ | Edges and corners without smoothing artifacts |
| **Multiple Materials** | ✅ | Different PBR properties per voxel/surface region |

This capability is fundamental to TRELLIS.2's ability to generate complex real-world objects without topology constraints.

**Sources:** [README.md:32-36]()

## Integration with Pipeline

The O-Voxel package integrates with the TRELLIS.2 pipeline through mesh objects that carry O-Voxel-specific attributes:

```mermaid
flowchart TB
    subgraph "pipeline[Trellis2ImageTo3DPipeline]"
        generate["pipeline.run(image)"]
    end
    
    subgraph "mesh_obj[Mesh Object]"
        verts["mesh.vertices"]
        face["mesh.faces"]
        attr["mesh.attrs"]
        coord["mesh.coords"]
        lay["mesh.layout"]
        vox["mesh.voxel_size"]
    end
    
    subgraph "ovoxel_pkg[o_voxel Package]"
        simplify["mesh.simplify()"]
        to_glb_fn["o_voxel.postprocess.to_glb()"]
    end
    
    subgraph "output_file[Output Files]"
        glb_file["*.glb<br/>Standard 3D Format"]
    end
    
    generate --> mesh_obj
    mesh_obj --> simplify
    simplify --> to_glb_fn
    mesh_obj --> to_glb_fn
    to_glb_fn --> output_file
```

**Diagram: O-Voxel Package Integration with Pipeline Output**

The mesh object returned by `Trellis2ImageTo3DPipeline.run()` contains all necessary O-Voxel attributes for export. The `simplify()` method reduces face count before export, ensuring compatibility with rendering engines like nvdiffrast (which has a 16,777,216 face limit).

**Sources:** [README.md:143-167]()

## Dependencies

The O-Voxel package relies on the following dependencies:

```mermaid
graph TB
    ovoxel["o-voxel Package"]
    
    cumesh["CuMesh<br/>Required"]
    torch_dep["PyTorch + CUDA<br/>Required"]
    eigen["Eigen<br/>Optional"]
    pygltf["pygltflib<br/>For GLB I/O"]
    
    ovoxel --> cumesh
    ovoxel --> torch_dep
    ovoxel -.-> eigen
    ovoxel --> pygltf
    
    cumesh --> torch_dep
```

**Diagram: O-Voxel Package Dependencies**

### Dependency Details

- **CuMesh**: Provides CUDA-accelerated mesh operations including remeshing, decimation, and UV unwrapping. See [CuMesh](#4.2.3) for details.
- **PyTorch + CUDA**: Required for tensor operations and GPU acceleration. Minimum CUDA 12.4 recommended.
- **Eigen**: Optional C++ template library for linear algebra operations, integrated via Git submodule. See [Eigen Integration](#4.2.4).
- **pygltflib**: Python library for reading and writing GLTF/GLB files.

**Sources:** [README.md:193-199]()

## Installation

The O-Voxel package is installed as part of the TRELLIS.2 setup process:

```bash
. ./setup.sh --o-voxel
```

This compiles the package with CUDA extensions and makes it available in the Python environment. The `CUDA_HOME` environment variable must point to a compatible CUDA Toolkit installation (12.4 recommended) before running the setup script.

**Sources:** [README.md:85-100]()

## Material Representation

The O-Voxel package handles PBR (Physically Based Rendering) materials encoded in the sparse attribute volume:

| Attribute Channel | Description | Value Range |
|------------------|-------------|-------------|
| **Base Color** | RGB diffuse/albedo color | `[0, 1]³` |
| **Roughness** | Surface roughness/glossiness | `[0, 1]` (0=smooth, 1=rough) |
| **Metallic** | Metallic vs. dielectric | `[0, 1]` (0=dielectric, 1=metal) |
| **Opacity** | Transparency/alpha | `[0, 1]` (0=transparent, 1=opaque) |

These channels are organized according to `attr_layout` and baked into texture maps during GLB export. The texture baking process samples the sparse voxel attributes onto the UV-unwrapped mesh surface at the resolution specified by `texture_size`.

**Sources:** [README.md:38-39]()

---

