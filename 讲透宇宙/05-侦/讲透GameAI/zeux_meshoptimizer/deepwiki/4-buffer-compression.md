<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 4 Buffer Compression · fetched 2026-11-12 -->

# Buffer Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gltf/fileio.cpp
- gltf/json.cpp
- src/indexcodec.cpp
- src/meshoptimizer.h
- src/vertexcodec.cpp
- src/vertexfilter.cpp

</details>



## Purpose and Overview

The Buffer Compression system provides efficient algorithms for compressing vertex and index buffers in 3D meshes. These algorithms help reduce storage size and transmission bandwidth without sacrificing decoding performance. Unlike general-purpose mesh compression libraries that prioritize compression ratio over performance, this system is designed to maintain fast GPU-friendly vertex/index layouts while still achieving high-speed decoding.

The system is implemented across several core files, primarily [src/vertexcodec.cpp:1-5]() and [src/indexcodec.cpp:1-10](), with specialized attribute filters in [src/vertexfilter.cpp:1-5]().

Sources: [src/vertexcodec.cpp:1-5](), [src/indexcodec.cpp:1-10](), [src/vertexfilter.cpp:1-5]()

## Compression Architecture

The Buffer Compression system consists of two main components: a vertex buffer codec and an index buffer codec. Both provide fast encoding and decoding operations while maintaining lossless compression (assuming input data is already quantized).

### System Component Mapping
The following diagram maps high-level compression concepts to specific code entities within the library.

```mermaid
flowchart TD
    subgraph "Vertex Pipeline (vertexcodec.cpp)"
        V_Enc["meshopt_encodeVertexBuffer"] --> V_Block["getVertexBlockSize"]
        V_Block --> V_Zig["zigzag / rotate"]
        V_Zig --> V_Bits["encodeBytesGroup"]
        V_Bits --> V_Dec["meshopt_decodeVertexBuffer"]
    end
    
    subgraph "Index Pipeline (indexcodec.cpp)"
        I_Enc["meshopt_encodeIndexBuffer"] --> I_FIFO["EdgeFifo / VertexFifo"]
        I_FIFO --> I_VByte["encodeVByte"]
        I_VByte --> I_Dec["meshopt_decodeIndexBuffer"]
    end

    subgraph "Filter Pipeline (vertexfilter.cpp)"
        F_Oct["meshopt_encodeFilterOct"]
        F_Quat["meshopt_encodeFilterQuat"]
        F_Exp["meshopt_encodeFilterExp"]
    end

    V_Dec -.-> F_Oct
```
Sources: [src/vertexcodec.cpp:125-147](), [src/vertexcodec.cpp:149-164](), [src/indexcodec.cpp:19-21](), [src/indexcodec.cpp:80-88](), [src/vertexfilter.cpp:77-110]()

The compression pipeline is designed to work in stages:
1.  **Preparation**: Input data is prepared through quantization, filtering, and optimal vertex ordering.
2.  **Encoding**: The prepared data is encoded using specialized algorithms.
3.  **Optional external compression**: The encoded data can be further compressed with general-purpose compressors like `zstd` or `deflate`.

## Vertex Buffer Compression

The vertex buffer compression algorithm works by exploiting the spatial coherence of vertex data. It processes data in blocks (defined by `kVertexBlockSizeBytes` and `kVertexBlockMaxSize`) to ensure efficient cache usage during decoding [src/vertexcodec.cpp:128-129]().

### Delta and Zigzag Encoding
Vertices are encoded as deltas from previous vertices. The library uses `zigzag` encoding [src/vertexcodec.cpp:154-159]() to map signed integers to unsigned integers, making them more suitable for bit-packing. For 4-byte data, a bit rotation via `rotate` [src/vertexcodec.cpp:149-152]() is often applied to move the sign bit and improve compression.

### Byte Group Encoding
After delta encoding, the resulting data is further encoded using byte groups of 16 bytes (`kByteGroupSize`) [src/vertexcodec.cpp:130](). The encoder selects the most efficient bit representation (0, 1, 2, 4, or 8 bits) for each group [src/vertexcodec.cpp:135-136]().

For details, see [Vertex Buffer Compression](#4.1).

Sources: [src/vertexcodec.cpp:128-136](), [src/vertexcodec.cpp:149-164]()

## Index Buffer Compression

The index buffer compression algorithm is optimized for triangle lists and leverages triangle coherence. It employs two main strategies:

1.  **Edge FIFO**: A 16-entry buffer (`EdgeFifo`) tracks recent edges to encode triangles that share edges with recently processed ones [src/indexcodec.cpp:20]().
2.  **Vertex FIFO**: A 16-entry buffer (`VertexFifo`) tracks recently used vertices to encode them with fewer bits [src/indexcodec.cpp:19]().

The algorithm uses `encodeVByte` [src/indexcodec.cpp:80-88]() to store remaining indices using variable-length encoding. For sequential data like line lists, `meshopt_encodeIndexSequence` provides a specialized delta-encoding scheme.

For details, see [Index Buffer Compression](#4.2).

Sources: [src/indexcodec.cpp:19-21](), [src/indexcodec.cpp:80-88]()

## Vertex Attribute Filtering

Specialized filters are provided for data that doesn't compress well with simple delta encoding, such as normals or floating-point values.

-   **Octahedral Encoding**: `meshopt_encodeFilterOct` compresses 3D unit vectors into 2D octahedral coordinates [src/vertexfilter.cpp:77-108]().
-   **Quaternion Encoding**: `meshopt_encodeFilterQuat` optimizes 4D rotations [src/vertexfilter.cpp:110-148]().
-   **Exponential Encoding**: `meshopt_encodeFilterExp` handles floating-point data by sharing exponents [src/vertexfilter.cpp:150-172]().

For details, see [Vertex Attribute Filtering](#4.3).

Sources: [src/vertexfilter.cpp:77-172]()

## SIMD Optimized Decoding

The decoding process is heavily optimized using SIMD instructions. The library includes a dispatch mechanism that selects the best implementation at compile-time or runtime based on the target architecture [src/vertexcodec.cpp:7-72]().

### SIMD Architecture Support
| Platform | Macro Trigger | Instruction Set |
| :--- | :--- | :--- |
| x86/x64 | `SIMD_SSE` | SSSE3 [src/vertexcodec.cpp:11-13]() |
| x86/x64 (Exp) | `SIMD_AVX` | AVX512 VBMI2 [src/vertexcodec.cpp:15-19]() |
| ARM | `SIMD_NEON` | NEON [src/vertexcodec.cpp:35-37]() |
| WebAssembly | `SIMD_WASM` | WASM SIMD128 [src/vertexcodec.cpp:45-51]() |

The vertex decoder uses these instructions to process 16-byte groups in parallel, reaching speeds of several GB/s on modern hardware.

Sources: [src/vertexcodec.cpp:7-72](), [src/vertexfilter.cpp:7-38]()

## Compatibility and Versioning

The library maintains compatibility through versioned headers. The vertex codec uses `kVertexHeader` (0xa0) and `gEncodeVertexVersion` [src/vertexcodec.cpp:123-125](). The index codec uses `kIndexHeader` (0xe0) and `kSequenceHeader` (0xd0) [src/indexcodec.cpp:13-14]().

To ensure long-term stability of compressed assets, users can pin the encoding version using `meshopt_encodeVertexVersion` and `meshopt_encodeIndexVersion`.

Sources: [src/vertexcodec.cpp:123-125](), [src/indexcodec.cpp:13-17]()

---

