<!-- source: DeepWiki mcp.deepwiki.com · repo wader/fq · page 3 Format Decoders · fetched 2026-11-16 -->

# Format Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/formats.md](doc/formats.md)
- [doc/formats.svg](doc/formats.svg)
- [doc/formats_diagram.jq](doc/formats_diagram.jq)
- [format/all/all.fqtest](format/all/all.fqtest)
- [format/all/all.go](format/all/all.go)
- [format/bzip2/bzip2.go](format/bzip2/bzip2.go)
- [format/flac/flac.go](format/flac/flac.go)
- [format/flac/flac_frame.go](format/flac/flac_frame.go)
- [format/format.go](format/format.go)
- [format/gif/gif.go](format/gif/gif.go)
- [format/gzip/gzip.go](format/gzip/gzip.go)
- [format/id3/id3v2.go](format/id3/id3v2.go)
- [format/id3/testdata/txxx-wxxx](format/id3/testdata/txxx-wxxx)
- [format/id3/testdata/txxx-wxxx.fqtest](format/id3/testdata/txxx-wxxx.fqtest)
- [format/mpeg/avc_nalu.go](format/mpeg/avc_nalu.go)
- [format/mpeg/hevc_nalu.go](format/mpeg/hevc_nalu.go)
- [format/mpeg/mp3_frame.go](format/mpeg/mp3_frame.go)
- [format/ogg/ogg_page.go](format/ogg/ogg_page.go)
- [format/png/png.go](format/png/png.go)
- [pkg/decode/decode.go](pkg/decode/decode.go)

</details>



Format Decoders are the core components in fq that transform binary data into structured, queryable representations. They enable fq to support over 160 different file formats, protocols, and encodings, from media containers to network protocols. This page explains how the format decoder system works in fq and how it relates to the overall architecture. For information about using these decoders through the command line interface, see [Command-Line Interface](#4.1).

## Format Decoder Architecture

Format decoders in fq follow a consistent architecture that enables flexible, extensible binary format decoding with bit-level precision.

```mermaid
graph TD
    subgraph "Format Registry System"
        Registry["Format Registry"]
        Groups["Format Groups"]
        Probe["Probe Mechanism"]
    end
    
    subgraph "Format Decoder Components"
        Decoder["Format Decoder"]
        DecodeFn["Decode Function"]
        Options["Decoder Options"]
        Dependencies["Format Dependencies"]
    end
    
    subgraph "Decoding Process"
        Binary["Binary Data"]
        BitIO["Bit-level I/O"]
        Tree["Value Tree"]
    end
    
    Registry -->|"manages"| Decoder
    Decoder -->|"implements"| DecodeFn
    Decoder -->|"may have"| Options
    Decoder -->|"may have"| Dependencies
    Decoder -->|"belongs to"| Groups
    Groups -->|"enables"| Probe
    
    Binary -->|"read by"| BitIO
    BitIO -->|"used by"| DecodeFn
    DecodeFn -->|"builds"| Tree
```

Sources: [pkg/decode/decode.go:43-176](pkg/decode/decode.go:43-176), [format/format.go:46-190](format/format.go:46-190)

## Format Registry

The Format Registry is a centralized system that manages all available format decoders. It handles format registration, organization into groups, and format probing for automatic detection.

```mermaid
graph TD
    RegisterFormat["interp.RegisterFormat()"]
    FormatStruct["decode.Format struct"]
    Registry["Format Registry"]
    Groups["Format Groups"]
    
    RegisterFormat -->|"adds to"| Registry
    FormatStruct -->|"defines"| DecodeFn["Decode Function"]
    FormatStruct -->|"defines"| Description["Description"]
    FormatStruct -->|"defines"| GroupsField["Groups"]
    FormatStruct -->|"defines"| Dependencies["Dependencies"]
    FormatStruct -->|"defines"| DefaultInArg["Default Options"]
    
    GroupsField -->|"references"| Groups
    
    subgraph "Predefined Groups"
        Image["Image"]
        Audio["Audio"]
        Container["Media Container"]
        Network["Network Formats"]
        Probe["Probe"]
    end
```

Each format decoder is registered during initialization using the `interp.RegisterFormat` function. For example, here's how the PNG format is registered:

Sources: [format/png/png.go:21-33](format/png/png.go:21-33), [format/all/all.go:1-71](format/all/all.go:1-71)

### Format Groups

Format Groups organize decoders into logical categories that serve different purposes:

| Group | Purpose | Examples |
|-------|---------|----------|
| `Probe` | Formats that can be automatically detected | MP4, PNG, FLAC |
| `Image` | Image file formats | PNG, JPEG, GIF |
| `INET_Packet` | Internet protocol packets | IPv4, IPv6 |
| `IP_Packet` | IP protocol payloads | TCP, UDP, ICMP |
| `Link_Frame` | Link-layer frames | Ethernet, SLL |
| `TCP_Stream` | TCP-based protocols | HTTP, TLS |
| `UDP_Payload` | UDP-based protocols | DNS |

These groups not only organize formats logically but also enable the hierarchical decoding of nested formats. For instance, a PCAP file may contain Ethernet frames, which contain IP packets, which contain TCP segments, which contain TLS records.

Sources: [format/format.go:46-56](format/format.go:46-56)

## Decoder Implementation

A Format Decoder implements the logic to parse a specific binary format. Each decoder is defined by:

1. A **Decode Function** that reads and interprets binary data
2. Optional **Dependencies** on other format decoders
3. Optional **Options** for customizing decoding behavior

### Decode Function

The decode function is the core of a format decoder. It processes binary data bit by bit or byte by byte, interpreting it according to the format specification and building a structured representation:

```go
func flacDecode(d *decode.D) any {
    d.FieldUTF8("magic", 4, d.StrAssert("fLaC"))
    
    // Decode metadatablocks
    _, v := d.FieldFormat("metadatablocks", &flacMetadatablocksGroup, nil)
    
    // Decode frames
    d.FieldArray("frames", func(d *decode.D) {
        for d.NotEnd() {
            d.FieldFormat("frame", &flacFrameGroup, flacFrameIn)
        }
    })
    
    return nil
}
```

The decoder uses the `decode.D` context to read and interpret fields from the binary data with bit-level precision.

Sources: [format/flac/flac.go:35-85](format/flac/flac.go:35-85)

### Field Decoding Methods

Format decoders use various methods to read and interpret fields:

| Method | Description | Example |
|--------|-------------|---------|
| `FieldU8`, `FieldU16`, etc. | Read unsigned integers of various bit widths | `d.FieldU8("version")` |
| `FieldS8`, `FieldS16`, etc. | Read signed integers of various bit widths | `d.FieldS16("value")` |
| `FieldBool` | Read a 1-bit boolean field | `d.FieldBool("is_enabled")` |
| `FieldUTF8` | Read UTF-8 encoded text | `d.FieldUTF8("magic", 4)` |
| `FieldFormat` | Decode a nested format | `d.FieldFormat("payload", &someGroup, opts)` |
| `FieldStruct` | Group fields into a structure | `d.FieldStruct("header", func(d) {...})` |
| `FieldArray` | Create an array of fields | `d.FieldArray("entries", func(d) {...})` |

These methods enable decoders to handle complex binary structures while building a queryable representation.

Sources: [pkg/decode/decode.go:384-1159](pkg/decode/decode.go:384-1159)

### Dependencies

Formats often depend on other formats for decoding nested structures. For example, an MP4 file contains various audio and video formats:

```go
Dependencies: []decode.Dependency{
    {Groups: []*decode.Group{format.AAC_Frame}, Out: &aacFrameGroup},
    {Groups: []*decode.Group{format.AVC_AU}, Out: &avcAUGroup},
    {Groups: []*decode.Group{format.HEVC_AU}, Out: &hevcAUGroup},
    // Additional dependencies...
}
```

These dependencies allow fq to handle complex nested formats while maintaining modularity in the codebase.

Sources: [format/mp4/mp4.go:22-50](format/mp4/mp4.go:22-50)

### Options

Format options allow customizing decoding behavior. They are defined as Go structs with field tags:

```go
type MP4_In struct {
    DecodeSamples  bool `doc:"Decode track samples"`
    SkipSamples    bool `doc:"Skip track samples"`
    AllowTruncated bool `doc:"Allow box to be truncated"`
}
```

These options can be specified when invoking a decoder, either programmatically or through the command line using `-o` flags.

Sources: [format/format.go:359-363](format/format.go:359-363)

## The Decoding Process

The decoding process in fq follows these key steps:

```mermaid
sequenceDiagram
    participant Input as "Binary Input"
    participant Probe as "Format Probing"
    participant Registry as "Format Registry"
    participant Decoder as "Format Decoder"
    participant BitIO as "Bit-level I/O"
    participant Value as "Value Tree"
    
    Input->>Probe: Binary data
    Probe->>Registry: Identify format
    Registry->>Decoder: Select appropriate decoder
    Decoder->>BitIO: Read binary data
    BitIO->>Decoder: Provide bit-level access
    Decoder->>Value: Build structured representation
    Value->>Decoder: Return decoded structure
```

1. **Format Selection**: Either explicitly specified by the user or automatically detected through probing
2. **Bit-level Reading**: Reading binary data with bit-level precision
3. **Field Decoding**: Interpreting binary data as structured fields
4. **Dependency Handling**: Invoking nested format decoders
5. **Value Tree Construction**: Building a queryable representation

Sources: [pkg/decode/decode.go:44-176](pkg/decode/decode.go:44-176)

### Bit-level Precision

A key strength of fq is its bit-level precision in decoding. Unlike many tools that operate at byte level, fq can read and interpret data at the bit level:

```go
// Example from MP3 frame header decoding
d.FieldU11("sync", d.UintAssert(0x7ff), scalar.UintBin)
d.FieldU2("mpeg_version", mpegVersionNames)
d.FieldU2("layer", layerNames)
d.FieldU1("protection_absent")
```

This precision is essential for formats where field boundaries don't align with byte boundaries, such as video codecs and audio formats.

Sources: [format/mpeg/mp3_frame.go:400-550](format/mpeg/mp3_frame.go:400-550)

## Supported Format Categories

fq supports an extensive range of binary formats across multiple categories:

### Media Container Formats
- MP4 (ISOBMFF, QuickTime)
- Matroska
- AVI
- OGG

### Audio Formats
- MP3
- FLAC
- AAC
- Vorbis

### Image Formats
- PNG
- JPEG
- GIF
- WebP

### Video Codecs
- H.264/AVC
- H.265/HEVC
- VP8/VP9
- AV1

### Network Protocols
- TCP/IP
- DNS
- TLS

### Compression Formats
- gzip
- bzip2
- zip

### Database Formats
- PostgreSQL heap/btree/control files

### Serialization Formats
- JSON
- CBOR
- Protobuf
- XML
- YAML

The full list of supported formats can be viewed with `fq --help formats`.

Sources: [README.md:32-166](README.md:32-166), [doc/formats.md:1-148](doc/formats.md:1-148)

## Format Decoder Hierarchy

The format decoders in fq form a hierarchical structure where formats can depend on other formats for nested decoding:

```mermaid
graph TD
    subgraph "Container Formats"
        MP4["MP4"]
        Matroska["Matroska"]
        PCAP["PCAP"]
    end
    
    subgraph "Audio Codecs"
        AAC["AAC"]
        MP3["MP3"]
        FLAC["FLAC"]
    end
    
    subgraph "Video Codecs"
        AVC["H.264/AVC"]
        HEVC["H.265/HEVC"]
        VP9["VP9"]
    end
    
    subgraph "Network Protocols"
        Ethernet["Ethernet"]
        IPv4["IPv4"]
        TCP["TCP"]
        TLS["TLS"]
    end
    
    MP4 -->|contains| AAC
    MP4 -->|contains| AVC
    MP4 -->|contains| HEVC
    
    Matroska -->|contains| FLAC
    Matroska -->|contains| AVC
    
    PCAP -->|contains| Ethernet
    Ethernet -->|contains| IPv4
    IPv4 -->|contains| TCP
    TCP -->|contains| TLS
```

This hierarchical structure allows fq to decode complex nested formats while maintaining a modular codebase.

Sources: [format/format.go:46-190](format/format.go:46-190), [doc/formats.md:1-146](doc/formats.md:1-146)

## Creating Custom Format Decoders

To create a custom format decoder for fq:

1. Create a new Go package in the `format/` directory
2. Implement a decode function that reads and interprets the binary format
3. Register the format during initialization
4. Add any necessary dependencies and options

Here's a skeleton example:

```go
package myformat

import (
    "github.com/wader/fq/format"
    "github.com/wader/fq/pkg/decode"
    "github.com/wader/fq/pkg/interp"
)

func init() {
    interp.RegisterFormat(
        format.MyFormat, // Define this in format/format.go
        &decode.Format{
            Description: "My Custom Format",
            Groups:      []*decode.Group{format.Probe}, // Add to probe group for auto-detection
            DecodeFn:    myFormatDecode,
        })
}

func myFormatDecode(d *decode.D) any {
    // Magic signature check for probing
    d.FieldUTF8("signature", 4, d.StrAssert("MYCF"))
    
    // Version information
    d.FieldU8("version")
    
    // Main content decoding
    d.FieldStruct("content", func(d *decode.D) {
        // Format-specific decoding logic...
    })
    
    return nil // Or return specific information if needed
}
```

For detailed information on implementing new decoders, refer to the development documentation in [Adding New Format Decoders](#5.1).

Sources: [README.md:274-277](README.md:274-277), [doc/dev.md](doc/dev.md)

## Format Options

Most format decoders support options to customize their behavior. These options can be specified when invoking fq through the command line:

```
fq -d mp4 -o decode_samples=false file.mp4
```

Or when using a format decoder in a query:

```
fq 'mp4({decode_samples: false})' file.mp4
```

The global `force` option can be used with any format to ignore some format assertion errors:

```
fq -d mp4 -o force=true file.mp4
```

Sources: [doc/formats.md:150-157](doc/formats.md:150-157)

## Format Probing

Format probing allows fq to automatically detect the appropriate format for a file when not explicitly specified. Formats in the `Probe` group implement probing logic that checks for signatures, magic numbers, or structural patterns.

Probing follows a priority order to handle formats with similar signatures:

```go
const (
    ProbeOrderBinUnique = 0   // binary with unlikely overlap
    ProbeOrderBinFuzzy  = 100 // binary with possible overlap
    ProbeOrderTextJSON  = 200 // text json has prio as yaml overlap
    ProbeOrderTextFuzzy = 300 // text with possible overlap
)
```

This ensures that the most specific formats are tried before more general ones.

Sources: [format/format.go:10-16](format/format.go:10-16)

## Conclusion

Format Decoders are the foundation of fq's ability to work with binary data. They provide a flexible, extensible framework for decoding a wide variety of formats with bit-level precision. By understanding how these decoders work, users can better utilize fq for binary data analysis and developers can extend fq with new format support.

For information on how to use these decoders through the command line interface, see [Command-Line Interface](#4.1). For details on specific formats, use `fq --help formats` or refer to the formats documentation.

---

