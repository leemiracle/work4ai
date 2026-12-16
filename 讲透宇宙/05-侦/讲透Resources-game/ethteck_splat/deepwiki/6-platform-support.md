<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 6 Platform Support · fetched 2026-11-16 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of platform support in splat, a binary splitting tool designed for retro video game platforms. It covers the currently supported platforms, configuration options, and architecture of platform-specific implementations. For detailed information on specific platform features, see [N64 Support](#6.1) and [PlayStation Support](#6.2).

## Supported Platforms

splat currently supports the following platforms:

| Platform | Description | Added in Version | Endianness |
|----------|-------------|------------------|------------|
| N64      | Nintendo 64 | Initial release  | Big        |
| PSX      | PlayStation | 0.7.10           | Little     |
| PS2      | PlayStation 2 | Multiple incremental updates | Little |
| PSP      | PlayStation Portable | 0.24.0  | Little     |

There are also references to iQue (Chinese N64 variant) support through compiler options.

Sources: [CHANGELOG.md:879-880](), [CHANGELOG.md:201-207](), [README.md:7-8]()

## Platform Architecture

The platform support in splat is implemented through a modular architecture that allows for platform-specific handling of binaries while sharing common functionality.

### Platform Implementation Diagram

```mermaid
classDiagram
    class Platform {
        +name: str
        +endianness: str
        +default_compiler: str
        +initialize_segments()
        +process_binary()
        +get_segment_classes()
    }
    
    Platform <|-- "N64Platform"
    Platform <|-- "PSXPlatform"
    Platform <|-- "PS2Platform" 
    Platform <|-- "PSPPlatform"
    
    class SegmentTypes {
        +common: dict
        +platform_specific: dict
    }
    
    Platform -- SegmentTypes : "registers segments with"
    
    class Configuration {
        +platform: str
        +compiler: str
        +endianness: str
        +platform_specific_options: dict
    }
    
    Configuration --> Platform : "initializes"
```

Sources: [CHANGELOG.md:719-723](), [CHANGELOG.md:201-207]()

### Platform Selection Process

```mermaid
sequenceDiagram
    participant "User" as User
    participant "YAML Config" as Config
    participant "Platform Factory" as Factory
    participant "Concrete Platform" as PlatformImpl
    participant "Segment Registry" as Registry
    
    User->>Config: Specifies platform: "n64"
    Config->>Factory: Create platform
    Factory->>PlatformImpl: Instantiate specific platform
    PlatformImpl->>PlatformImpl: Set default options (endianness, compiler)
    PlatformImpl->>Registry: Register platform-specific segment types
    PlatformImpl->>Config: Apply platform-specific configurations
```

Sources: [CHANGELOG.md:109-112]()

## Platform Configuration

### Basic Platform Configuration

To select a platform in your configuration YAML file, you need to specify the `platform` option:

```yaml
platform: n64  # Options: n64, psx, ps2, psp
```

Each platform has default values for other configuration options like `endianness` and `compiler`, but these can be overridden as needed.

### Platform-Specific Options

There are several options that have platform-specific effects:

| Option | Description | Platform-Specific Behavior |
|--------|-------------|----------------------------|
| `compiler` | Specifies the compiler used by the original game | Different platforms support different compilers |
| `endianness` | Byte order of the binary data (big/little) | N64 default: big, PlayStation platforms default: little |
| `add_set_gp_64` | Adds `.set gp=64` to assembly files | Defaults to `false` on psx and ps2 platforms |
| `ique_symbols` | Includes iQue-specific libultra symbols | Only applicable to N64 platform |

Sources: [CHANGELOG.md:502-503](), [CHANGELOG.md:57-62](), [CHANGELOG.md:804-805]()

### Supported Compilers by Platform

Different platforms support different compiler options:

| Platform | Supported Compilers |
|----------|---------------------|
| N64      | IDO, GCC, SN64, KMC, EGCS |
| PSX      | GCC, PSYQ |
| PS2      | GCC, MWCCPS2, EEGCC |
| PSP      | GCC |

Sources: [CHANGELOG.md:57-62](), [CHANGELOG.md:211-214]()

## Platform-Specific Segments

Each platform has unique segment types available, extending the common segment base classes:

```mermaid
graph TD
    CommonSegment["Common Segment Types"]
    N64Segs["N64-specific Segments"]
    PSXSegs["PSX-specific Segments"]
    PS2Segs["PS2-specific Segments"]
    PSPSegs["PSP-specific Segments"]
    
    CommonSegment --> Code["code"]
    CommonSegment --> Data["data"]
    CommonSegment --> Rodata["rodata"]
    CommonSegment --> Bss["bss"]
    CommonSegment --> LinkerOffset["linker_offset"]
    
    CommonSegment --> N64Segs
    CommonSegment --> PSXSegs
    CommonSegment --> PS2Segs
    CommonSegment --> PSPSegs
    
    N64Segs --> IPL3["ipl3"]
    N64Segs --> RSP["rsp"]
    N64Segs --> GFX["gfx"]
    N64Segs --> VTX["vtx"]
    N64Segs --> CI["ci4, ci8, etc."]
    N64Segs --> Palette["palette"]
    
    PS2Segs --> LIT4["lit4"]
    PS2Segs --> LIT8["lit8"]
    PS2Segs --> CTOR["ctor"]
    PS2Segs --> VTABLES["vtables"]
```

Sources: [CHANGELOG.md:234-238](), [CHANGELOG.md:724-731](), [CHANGELOG.md:817-821]()

## N64 Platform Support

The N64 platform was the first supported by splat and includes:

- Big-endian binary processing
- Support for N64-specific compression formats (Yay0, MIO0)
- Special handling for N64 graphics formats (display lists, vertices)
- N64-specific segment types for graphics and audio data

For more details, see [N64 Support](#6.1).

Sources: [README.md:7](), [CHANGELOG.md:382-385]()

## PlayStation Platform Support

Support for PlayStation family consoles was added incrementally:

- PSX (PlayStation) support was added in version 0.7.10
- PS2 support was enhanced over multiple releases
- PSP support was added in version 0.24.0

All PlayStation platforms share:
- Little-endian binary processing
- Support for PS-X EXE headers
- Platform-specific instruction set disassembly

For more details, see [PlayStation Support](#6.2).

Sources: [CHANGELOG.md:879-880](), [CHANGELOG.md:201-207](), [CHANGELOG.md:432-437]()

## Platform Extension

splat is designed to be extensible with support for adding new platforms. The platform implementation was refactored in version 0.12.0 to make this easier:

```mermaid
graph TD
    ExtendPlatform["Extend Platform Class"]
    RegisterSegments["Register Platform-Specific Segments"]
    SetDefaults["Set Platform Defaults"]
    ImplementDisasm["Implement Platform-Specific Disassembly"]
    
    ExtendPlatform --> RegisterSegments
    ExtendPlatform --> SetDefaults
    ExtendPlatform --> ImplementDisasm
    
    RegisterSegments --> CommonBase["Use Common Segment Base Classes"]
    RegisterSegments --> SpecificSeg["Implement Platform-Specific Segments"]
    
    SetDefaults --> Endianness["Set Default Endianness"]
    SetDefaults --> Compiler["Set Default Compiler"]
    SetDefaults --> Options["Set Platform-Specific Options"]
```

In version 0.11.0, the `splat.platforms` package was reorganized to use a more modular architecture, removing redundant platform-specific segment classes and making platform extension clearer.

Sources: [CHANGELOG.md:107-113](), [CHANGELOG.md:779-780]()

## Installation Requirements for Platform Support

When installing splat, you need to specify which platforms you want to support. The MIPS platforms (N64, PSX, PS2, PSP) share dependencies:

```bash
python3 -m pip install -U splat64[mips]
```

Sources: [README.md:16](), [pyproject.toml:21-28]()

## Conclusion

Platform support in splat is implemented through a modular architecture that allows for platform-specific handling of binaries while sharing common functionality. Each supported platform has its own implementation of the Platform class and specific segment types.

The configuration allows selecting the target platform and setting platform-specific options such as the compiler and endianness. The system is designed to be extensible, allowing for the addition of new platforms in the future.

---

