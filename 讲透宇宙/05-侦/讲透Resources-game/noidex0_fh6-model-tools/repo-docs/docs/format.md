# burG Binary Format Specification

This document describes the binary formats used by the burG container system in **Forza Horizon 6** (Playground Games). It is the result of reverse-engineering three reference cars and validated against a 638-car corpus.

All integers are **little-endian** unless stated otherwise. FourCC tags are stored reversed; the bytes read backward spell the tag name (e.g. `hseM` on disk = `Mesh`).

## About this document

The format spec is organised by file type. Use this guide to find what you need:

| If you're working with... | Read... |
|---|---|
| `.modelbin` (3D meshes, skeletons) | [§1](#1-burg-container) (container) + [§2](#2-modelbin--mesh-format) (mesh format) + [§8](#8-coordinate-system) (coordinates) |
| `.swatchbin` (textures) | [§1](#1-burg-container) (container) + [§3](#3-swatchbin--texture-format) (texture format) |
| `.materialbin` (shader parameters) | [§4](#4-materialbin--shader-parameters) |
| `ManufacturerColors.bin` (paint palettes) | [§5](#5-manufacturercolorsbin--paint-palette) |
| `LightPresets.bin_debug` (lighting rigs) | [§6](#6-lightpresetsbin_debug--ldib-format) |
| `.avpins`, `Lights.bin`, `aovolumetexture.bin` | [§7](#7-other-formats) |

Sections marked with ⚠ cover partially-decoded formats; field meanings may be incomplete.

---

## 1. burG Container

### File layout

```
[File header 20 B]   magic="burG", version, file size, chunk count N
[Chunk table N×24 B] per chunk: id(rev), flags, unk/metadata ptr, offset, compressed size, uncompressed size
[Metadata region]    Name+BBox records; each Mesh chunk's `unk` field is an absolute offset into this region
[Chunk data blocks]  raw chunk payloads at the offsets declared in the chunk table
```

### Chunk types

| Tag | Role |
|-----|------|
| `Gurb` | File header (the magic itself) |
| `Name` | Mesh name + per-LOD bounding box (metadata region) |
| `Skel` | Skeleton hierarchy and bind-pose matrices |
| `Mrph` | Morph targets (observed empty) |
| `MatI` | Material info (sub-records: `ITAM`, `RPTM`, `ARTXU`, `TSTA`) |
| `Mesh` | LOD descriptor , one per LOD per render pass |
| `IndB` | Shared index buffer (uint32 triangle list, all LODs concatenated) |
| `VLay` | Vertex layout declaration |
| `VerB` | Vertex buffer (three present; see §2) |
| `MBuf` | Skinning buffer; stride=16, same vertex count as VerB[1] |
| `Modl` | Top-level model container (18 B, reference only) |
| `TXCB` | Texture pixel payload , sole chunk in every `.swatchbin` |
| `TXCH` | Texture metadata header (width, height, mip count, format ID) , in metadata region |
| `MNCL` | Paint palette , sole chunk in `ManufacturerColors.bin` (on-disk tag `LCNM`) |

---

## 2. modelbin , Mesh Format

### 2.1 Vertex buffer split

| Buffer | Stride | Content |
|--------|--------|---------|
| `VerB[0]` | 8 B | Positions: 3 × SNORM16 decoded against per-LOD BBox; W unused |
| `VerB[1]` | 40 B | Normals, UVs (UV0-UV3), tangent frame, AO mask , for vertex indices `0 .. vb1_count-1` |
| `VerB[2]` | 40 B | Same layout as VerB[1] , for vertex indices `vb1_count .. end` (LOD5 / shadow proxy) |

All VerB chunks have a **16-byte header**:

```python
struct.unpack_from('<IIHHI', payload, 0)
# → (vertex_count, data_size, stride, element_count, first_format_code)
```

Vertex data starts at `payload[16]`.

### 2.2 Position decode , VerB[0]

```python
coord = bbox_min + (raw_int16 + 32768) / 65535.0 * (bbox_max - bbox_min)
```

### 2.3 Normal decode , VerB[1] bytes 0-3

Read as two `int16` for NX, NY (divide by 32767). Also read the same 4 bytes as `uint32`; bits [31:30] = W-bits.

```
NZ = sqrt(max(0, 1 - NX² - NY²))
if W_bits & 2: NZ = -NZ
```

### 2.4 VerB[1] field map

```
 0- 1  int16     NX (SNORM16)
 2- 3  int16     NY (SNORM16)
 4- 7  2×int16   UV0 (primary surface UV)
 8-11  2×int16   UV1 (likely lightmap)
12-15  2×int16   UV2
16-19  2×int16   UV3 (mirrors UV0 for most verts)
20-23  uint32    UV4 , always zero
24-35  12 B      Tangent frame , 3 × R10G10B10A2_UNORM (§2.5)
36     uint8     AO mask (R channel; range 69-109)
37-38  uint8     Vertex colour G, B , always 0
39     uint8     Vertex colour A , always 0xFF
```

### 2.5 Tangent frame decode

Format: `R10G10B10A2_UNORM` (DXGI format code 0x18). Confirmed by VLay element descriptors and DXIL shader disassembly.

```python
def decode_r10g10b10a2_tangent(four_bytes):
    v = struct.unpack_from('<I', four_bytes, 0)[0]
    x_raw = (v      ) & 0x3FF  # bits[9:0]
    y_raw = (v >> 10) & 0x3FF  # bits[19:10]
    z_raw = (v >> 20) & 0x3FF  # bits[29:20]
    w_raw = (v >> 30) & 0x3   # bits[31:30]
    # shader: component = UNORM_float * 2.0 - 1.0
    x = x_raw / 1023.0 * 2 - 1
    y = y_raw / 1023.0 * 2 - 1
    z = z_raw / 1023.0 * 2 - 1
    w = w_raw / 3.0 * 2 - 1         # sign ±1
    L = math.sqrt(x*x + y*y + z*z)
    if L: x /= L; y /= L; z /= L
    return x, y, z, (1.0 if w >= 0 else -1.0)
```

**Important:** TANGENT[0] (bytes 24-27) is dead code (eliminated by the compiler). TANGENT[1] and TANGENT[2] (bytes 28-35) are WorldTangent1/2 for the car paint anisotropy shader; they are **not** UV-space tangents and are **not** perpendicular to the surface normal. Do not export these as glTF `TANGENT_0`. Recalculate tangents from UV0 in Blender.

### 2.6 MBuf , Skinning buffer

**Header (16 bytes):** `struct.unpack_from('<IIHHI', data, off)` → `(vertex_count, data_size, stride=16, influence_count=2, unk=10)`. Note: stride and influence_count are **uint16**, not uint32.

**Per-vertex data:** 6 active bytes + 10 zero bytes (stride=16). Two bone influences per vertex.

**Bone encoding (no separate palette):**
- Primary bone   = `root_bone` from Mesh chunk header (+0x08) , constant per LOD mesh
- Secondary bone = b[5] raw byte as direct global bone index (>60 = null / no 2nd influence)
- w_primary      = b[2] / (b[2] + b[4])
- w_secondary    = b[4] / (b[2] + b[4])

Some assemblies have two MBuf chunks; concatenate them in order.

### 2.7 Mesh chunk header

```
+0x00  uint16  0xFFFF (constant across all chunks)
+0x02  uint16  pass flag (0=geometry, 1=shadow)
+0x04  uint32  0xFFFFFFFF (constant)
+0x08  uint16  root_bone , global bone index for rigid meshes, 0xFFFF for multi-bone
+0x0A  uint16  count field (3, 4, or 8 , varies by LOD)
+0x0C  uint8   sub-flag (0x00, 0x01, or 0x02)
+0x0D  uint8   sub-flag (0xFF, 0x01, or 0x02)
+0x0E  uint16  value (0x0011=17 or 0x0038=56)
+0x10  16 B    constant block: 00 00 01 00 00 00 01 01 04 00 00 00 00 00 00 00
+0x20  32 B    16H descriptor: 16 × uint16; h[1]=idx_start, h[5]=idx_count
```

### 2.8 LOD indexing

Shadow-pass Mesh chunks have the same `(index_start, index_count)` as their geometry counterparts; deduplicate on this pair to suppress shadow duplicates. LOD labels come from Name+BBox metadata records (e.g. `hood_a_LODS0`, `hood_a_LOD1` ... `hood_a_LOD5`).

### 2.9 Name+BBox record layout

```
emaN(4) + uint32(4) + xoBB(4) + uint16=0x0180(2) + uint16 N(2) + name(N-8 bytes) + 6×float32 BBox
```

BBox starts at `record_base + 8 + N`. `N` at offset +14 encodes `name_len + 8`.

### 2.10 Skel , Skeleton chunk

61 bones. Format: `uint16 bone_count`, then N variable-size records:

```
[uint32 name_len] [char* name] [uint16 parent] [uint16 first_child] [uint16 next_sibling] [float32×16 bind_pose_matrix = 64 B]
```

Row-major 4×4 matrix, translation in row 3. All bind-pose rotations are identity. Bone positions in world space, Y-up/Z-forward/X-right.

---

## 3. swatchbin , Texture Format

`.swatchbin` files are burG containers with a single `TXCB` chunk. The TXCH metadata record (on-disk tag `HCXT`) is at absolute offset 0x2C.

### 3.1 TXCH field layout

Offsets relative to the `HCXT` tag byte:

| Offset | Size | Field |
|--------|------|-------|
| +0x20 | uint32 | Width (pixels) |
| +0x24 | uint32 | Height (pixels) |
| +0x2E | uint8 | Mip count (includes base level) |
| +0x48 | uint32 | Format ID |

### 3.2 Format ID → DDS pixel format

| ID | Format | Notes |
|----|--------|-------|
| 0 | BC4_UNORM (ATI1) | Impact / splatter masks |
| 3 | BC4_UNORM (ATI1) | Livery masks, ground AO |
| 4 | BC4_UNORM (ATI1) | Ground AO variant (possibly BC4_SNORM) |
| 5 | BC5_UNORM (ATI2) | Normal maps |
| 9 | BC7_UNORM (DX10 98) | Base colour + alpha |
| 11 | R16G16B16A16_UNORM (DX10 11) | ProxyLOD special texture |
| 13 | R8G8B8A8_UNORM (DX10 28) | Wiper motion masks |
| 19 | R8_UNORM | Ambient occlusion maps |

---

## 4. materialbin , Shader Parameters

`.materialbin` files are burG containers with 3 chunks. All `carpaint_calibrated` files are exactly 448 bytes.

### 4.1 Chunk tags

| Semantic tag | On-disk bytes | Size | Content |
|---|---|---|---|
| `MATL` | `LTAM` | 88 B | Null-terminated shader path |
| `DUTM` | `MTUD` | 1 B | Single byte 0x00; purpose unknown |
| `MTPR` | `RPTM` | 197 B | Per-colour-variant shader parameter values |

### 4.2 MTPR chunk layout , carpaint_calibrated

```
byte[0]: group_count = 5
then 5 groups, each:
  [03 04]           2-byte header
  [26 bytes]        constant preamble (parameter-identity hashes)
  [N × float32]     per-colour-variant values
```

| Group | Decoded label | Content |
|-------|---------------|---------|
| 0 | scalar_A | 1 × float32 , unknown PBR scalar (0.0200 for all tested colours) |
| 1 | primary_RGB | 3 × float32 RGB + f32(1.0) alpha , face-on paint colour |
| 2 | scalar_B | 1 × float32 , unknown PBR scalar (varies 0.00-0.90) |
| 3 | glancing_RGB | 3 × float32 RGB + f32(1.0) alpha , glancing-angle colour flop |
| 4 | scalar_C/D | 2 × float32 , unknown PBR scalars |

Trailing 8 zero bytes.

The 26-byte preamble encodes parameter identity via an unknown hash function (same as the LDFB name-hash table). Cracking this would name all 5 parameter slots.

---

## 5. ManufacturerColors.bin , Paint Palette

burG container with a single `MNCL` chunk (on-disk tag `LCNM`). Two record formats exist.

### 5.1 Format v1 (`unk1=0x01`)

| Field | Size | Notes |
|-------|------|-------|
| color_count | uint8 | Number of paint options |
| *then N color records:* | | |
| unk1 | uint8 | 0x01 |
| part_count | uint8 | Always 7 |
| padding | 3 B | zeros |
| part names | 7 × pascal | Body, Hood, Mirror, Wing, p_WingEndPlates, p_WingPlane, p_WingStruts |
| rgb | 3 × float32 | Linear-light R, G, B (no gamma) |
| materialbin_path | pascal | Full path to `.materialbin` |
| separator | uint8 | 0x01 |
| rgb_copy | 3 × float32 | Identical duplicate of rgb |
| terminal | uint16 | 0x0000 |

### 5.2 Format v2+ (`unk1 != 0x01`)

Extends v1 with one or more secondary-colour groups inserted after `materialbin_path`. `unk1` values observed: `0x02`, `0x03`, `0x06`.

Each secondary group:

| Field | Size | Notes |
|-------|------|-------|
| secondary_part_count | uint8 | Parts carrying this secondary colour |
| secondary_padding | 3 B | zeros |
| secondary_part_names | N × pascal | e.g. Body_SecondaryColor, Stripes |
| secondary_rgb | 3 × float32 | Linear-light RGB |
| secondary_materialbin | pascal | Materialbin path for secondary-coloured parts |

After all secondary groups: 27-byte tail.

Pascal strings: 1-byte length prefix + ASCII bytes, no null terminator.

To convert linear RGB to sRGB uint8: apply the standard IEC 61966-2-1 transfer function, then multiply by 255.

---

## 6. LightPresets.bin_debug , LDIB Format

Two sections: PRST (preset records) and NAME (preset name strings).

### 6.1 File structure

```
"LDIB" + file_size + version=2 + car:<CarID> string
PRST section: "PRST" + sec_size + lib_count=98 + car_count + reserved=0
  → lib_count × uint32 offset table (relative to data_base)
  → sequential preset records
NAME section: "NAME" + sec_size + total_count=98
  → 98 × uint32 offset table (relative to str_base)
  → null-terminated ASCII name strings
```

### 6.2 Preset index layout

`[0..car_count-1]` = car-specific; `[car_count..97]` = shared library. Shared library includes BulbType\_HALOGEN/LED/XENON, Colour\_AMBER/HALOGEN/Red/White/XENON/XENON\_B/YELLOW, and 69 named presets.

### 6.3 Preset record format (TLV)

| Type | Header | Body |
|------|--------|------|
| 0 (property bag) | `uint32 light_count=0` × 2, `uint32 property_count` | TLV stream + `uint16 0x0000` + `uint32 next_size` |
| ≥1 (light source) | `uint32 light_count` × 2, `uint32 shared_field`, `light_count × 2 uint32` sub-headers | TLV stream + `uint8 0x00` + `uint32 next_size` |

TLV: `(tag:uint8, len:uint8, data[len])`.

### 6.4 Key TLV tags

| Tag | Len | Meaning |
|-----|-----|---------|
| 0x02 | 12 | `float[3]` RGB colour (linear) , primary |
| 0x03 | 4 | `float` intensity |
| 0x05 | 4 | `float` outer cone angle (degrees) |
| 0x06 | 4 | `float` inner cone angle (degrees) |
| 0x0C | 1 | `bool` flag |
| 0x11 | 12 | `float[3]` RGB , secondary channel |
| 0x1D | 12 | `float[3]` RGB , tertiary channel |
| 0x28 | 12 | `float[3]` RGB , quaternary channel |
| 0x31 | 12 | `float[3]` RGB , quinary channel |

---

## 7. Other Formats

### 7.1 Avpins , Autovista Points of Interest

Plain UTF-8 XML with optional BOM. Interactive car showcase scripting. Root element `<PointsOfInterest Template="...">`. Contains named camera viewpoints, per-POI visibility cones with world-space positions, and state-machine pre/post conditions.

### 7.2 Lights.bin

Not a burG container. Magic `0xDEADBEEF`, version 1. Header: `magic(4) + version(4) + light_count(4) + max_path_len(4)`. Followed by a path table (linked-list of ASCII paths referencing `.modelbin` assemblies) and per-light data blocks (~1,550 bytes each). Data block structure not yet decoded.

### 7.3 aovolumetexture.bin , AO Volume

Not a burG container. Magic `TVOA` (literal ASCII). 32-byte header: version=3, dims 128×64×128 voxels, world extents ±5×4×5 m. Contains a probe table (N × 16 B world-space positions) and a BC4-encoded 3D volume at offset `52 + N×16 + 24`. Additional BC4 data follows the mip-0 volume; purpose not yet decoded.

---

## 8. Coordinate System

burG uses **Y-up, Z-forward, left-handed**.

glTF uses **Y-up, -Z forward, right-handed**.

Conversion for glTF export:
- Negate Z on all positions, normals, and bone-matrix translation rows
- Reverse triangle winding order: (a,b,c) → (a,c,b)

---

## References

- [glTF 2.0 Specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)
- [BCn texture formats (Microsoft)](https://learn.microsoft.com/en-us/windows/win32/direct3d11/texture-block-compression-in-direct3d-11)
- [DDS file format](https://learn.microsoft.com/en-us/windows/win32/direct3ddds/dx-graphics-dds-pguide)
