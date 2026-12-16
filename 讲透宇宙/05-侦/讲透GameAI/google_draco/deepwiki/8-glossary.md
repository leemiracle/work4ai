<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- README.md
- cmake/draco_install.cmake
- cmake/draco_options.cmake
- cmake/draco_targets.cmake
- docs/spec/04.00.00.conventions.md
- docs/spec/boundary.decoder.md
- docs/spec/core.functions.md
- docs/spec/edgebreaker.decoder.md
- docs/spec/metadata.decoder.md
- docs/spec/prediction.decoder.md
- docs/spec/prediction.multi.parallelogram.decoder.md
- docs/spec/prediction.normal.decoder.md
- docs/spec/prediction.parallelogram.decoder.md
- docs/spec/prediction.texcoords.decoder.md
- docs/spec/prediction.wrap.transform.md
- docs/spec/rans.decoding.md
- docs/spec/sequential.decoder.md
- docs/spec/sequential.integer.attribute.decoder.md
- docs/spec/variable.descriptions.md
- javascript/npm/draco3d/README.md
- javascript/npm/draco3dgltf/README.md
- src/draco/attributes/geometry_attribute.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_predictor_base.h
- src/draco/core/decoder_buffer.h

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Draco library. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the Draco compression engine.

## Core Concepts

### 1. Geometry Attribute
A `GeometryAttribute` is a generic container for data associated with a point cloud or mesh. Common types include positions, normals, colors, and texture coordinates.
*   **Implementation**: Defined in `GeometryAttribute` class [src/draco/attributes/geometry_attribute.h:102-103]().
*   **Unique ID**: Each attribute is assigned a `unique_id` to identify it during the encoding/decoding process [docs/spec/variable.descriptions.md:210-211]().

### 2. EdgeBreaker
A high-efficiency mesh connectivity compression algorithm that traverses the mesh and encodes its topology using a set of symbols (C, S, L, R, E).
*   **Symbols**:
    *   `TOPOLOGY_C`: Closing a hole [docs/spec/variable.descriptions.md:55]().
    *   `TOPOLOGY_S`: Split [docs/spec/variable.descriptions.md:56]().
    *   `TOPOLOGY_L`: Left [docs/spec/variable.descriptions.md:57]().
    *   `TOPOLOGY_R`: Right [docs/spec/variable.descriptions.md:58]().
    *   `TOPOLOGY_E`: End [docs/spec/variable.descriptions.md:59]().
*   **Valence EdgeBreaker**: An extension that uses vertex valences to improve compression ratios [docs/spec/04.00.00.conventions.md:34-36]().

### 3. Prediction Scheme
A mechanism used to reduce the entropy of attribute data by predicting values based on previously decoded information.
*   **Parallelogram Prediction**: Predicts a vertex position based on the other three vertices of a parallelogram formed by adjacent faces [docs/spec/variable.descriptions.md:25]().
*   **Multi-Parallelogram**: Uses multiple parallelograms for a single vertex to improve accuracy [docs/spec/prediction.decoder.md:112-115]().
*   **TexCoords Portable**: A specific predictor for texture coordinates that accounts for mapping discontinuities [docs/spec/prediction.texcoords.decoder.md:52-55]().

### 4. rANS (Range Asymmetric Numeral Systems)
The entropy coder used by Draco to compress symbols and residuals into a bitstream.
*   **Implementation**: Logic found in `rans_decoding.md` [docs/spec/rans.decoding.md:2-4]().
*   **Precision**: Configurable bit precision (e.g., `rabs_ans_p8_precision`) [docs/spec/variable.descriptions.md:67]().

---

## Code Entity Space Mapping

The following diagrams bridge natural language concepts to specific classes and functions within the Draco codebase.

### Attribute Decoding Pipeline
This diagram shows the flow of data from a `DecoderBuffer` through the specific attribute decoders.

```mermaid
graph TD
    "DecoderBuffer"["DecoderBuffer [src/draco/core/decoder_buffer.h]"] --> "AttributesDecoder"["AttributesDecoder [src/draco/compression/attributes/attributes_decoder.h]"]
    "AttributesDecoder" --> "SequentialAttributeDecoder"["SequentialAttributeDecoder [src/draco/compression/attributes/sequential_attribute_decoder.h]"]
    
    subgraph "Specialized Decoders"
        "SequentialAttributeDecoder" --> "SeqIntDecoder"["SequentialIntegerAttributeDecoder [docs/spec/sequential.integer.attribute.decoder.md]"]
        "SequentialAttributeDecoder" --> "SeqNormalDecoder"["SequentialNormalAttributeDecoder [src/draco/compression/attributes/sequential_normal_attribute_decoder.h]"]
    end

    "SeqIntDecoder" --> "PredictionScheme"["PredictionScheme [docs/spec/prediction.decoder.md]"]
    "PredictionScheme" --> "ComputeOriginalValue()"["ComputeOriginalValue() [docs/spec/prediction.decoder.md:203]"]
```
**Sources**: [src/draco/compression/attributes/attributes_decoder.h:111-112](), [src/draco/compression/attributes/sequential_attribute_decoder.h:120-121](), [docs/spec/prediction.decoder.md:203-207]().

### EdgeBreaker Connectivity Flow
This diagram maps the EdgeBreaker traversal logic to the specification functions.

```mermaid
graph LR
    "DecodeEdgeBreaker"["DecodeEdgebreakerConnectivityData() [docs/spec/edgebreaker.decoder.md:36]"] --> "ParseSplit"["ParseTopologySplitEvents() [docs/spec/edgebreaker.decoder.md:18]"]
    "DecodeEdgeBreaker" --> "Traversal"["EdgebreakerTraversalStart() [docs/spec/edgebreaker.decoder.md:44]"]
    
    subgraph "Traversal Symbols"
        "Traversal" --> "TOPOLOGY_S"["NewActiveCornerReached(TOPOLOGY_S) [docs/spec/edgebreaker.decoder.md:179]"]
        "Traversal" --> "TOPOLOGY_C"["NewActiveCornerReached(TOPOLOGY_C) [docs/spec/edgebreaker.decoder.md:152]"]
    end
    
    "TOPOLOGY_S" --> "UpdateCorners"["UpdateCornersAfterMerge() [docs/spec/edgebreaker.decoder.md:129]"]
```
**Sources**: [docs/spec/edgebreaker.decoder.md:18-21](), [docs/spec/edgebreaker.decoder.md:36-46](), [docs/spec/edgebreaker.decoder.md:129-132](), [docs/spec/edgebreaker.decoder.md:146-152]().

---

## Technical Terms Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Quantization** | The process of mapping a large set of values to a smaller set, used for lossy compression of floats. | `attribute_quantization_transform.h` [CMakeLists.txt:96-97]() |
| **Octahedron Transform** | A method for compressing normals by mapping them to a 2D octahedron surface. | `attribute_octahedron_transform.h` [CMakeLists.txt:94-95]() |
| **Corner** | In a mesh, a corner represents the association of a face with one of its vertices. | `kInvalidCornerIndex` [docs/spec/variable.descriptions.md:47]() |
| **LEB128** | Variable-length integer encoding (Little Endian Base 128). | `varUI32` / `LEB128()` [docs/spec/04.00.00.conventions.md:63]() |
| **Bitstream Version** | Versioning for the Draco encoded format to ensure backward compatibility. | `major_version`, `minor_version` [docs/spec/variable.descriptions.md:85-88]() |
| **Transcoder** | A tool to convert between 3D formats (e.g., glTF to Draco-compressed glTF). | `draco_transcoder` [README.md:71-72]() |

---

## File Format Structure

A Draco file is logically divided into four main sections as defined in the specification:

1.  **Header**: Contains the "DRACO" string, versioning, and encoder type (Mesh vs. Point Cloud) [docs/spec/04.00.00.conventions.md:5-6](), [docs/spec/variable.descriptions.md:82-84]().
2.  **Metadata**: (Optional) Key-value pairs associated with the geometry or specific attributes [docs/spec/04.00.00.conventions.md:6]().
3.  **Connectivity**: Data defining how points are connected (e.g., EdgeBreaker symbols or sequential indices) [docs/spec/04.00.00.conventions.md:6]().
4.  **Attributes**: The actual vertex data (positions, normals, etc.) after prediction and entropy coding [docs/spec/04.00.00.conventions.md:6]().

**Sources**: [docs/spec/04.00.00.conventions.md:5-13](), [docs/spec/variable.descriptions.md:82-95]().