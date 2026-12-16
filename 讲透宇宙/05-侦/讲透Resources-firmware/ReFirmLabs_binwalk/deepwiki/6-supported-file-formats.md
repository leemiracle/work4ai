<!-- source: DeepWiki mcp.deepwiki.com · repo ReFirmLabs/binwalk · page 6 Supported File Formats · fetched 2026-11-16 -->

# Supported File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extractors/gpg.rs](src/extractors/gpg.rs)
- [src/signatures/apfs.rs](src/signatures/apfs.rs)
- [src/signatures/bmp.rs](src/signatures/bmp.rs)
- [src/signatures/cpio.rs](src/signatures/cpio.rs)
- [src/signatures/cramfs.rs](src/signatures/cramfs.rs)
- [src/signatures/ecos.rs](src/signatures/ecos.rs)
- [src/signatures/gpg.rs](src/signatures/gpg.rs)
- [src/signatures/gzip.rs](src/signatures/gzip.rs)
- [src/signatures/jffs2.rs](src/signatures/jffs2.rs)
- [src/signatures/linux.rs](src/signatures/linux.rs)
- [src/signatures/lz4.rs](src/signatures/lz4.rs)
- [src/signatures/pcap.rs](src/signatures/pcap.rs)
- [src/signatures/pem.rs](src/signatures/pem.rs)
- [src/signatures/srec.rs](src/signatures/srec.rs)
- [src/signatures/tarball.rs](src/signatures/tarball.rs)
- [src/signatures/yaffs.rs](src/signatures/yaffs.rs)
- [src/signatures/zstd.rs](src/signatures/zstd.rs)
- [src/structures/linux.rs](src/structures/linux.rs)

</details>



This page provides a comprehensive overview of the file formats that Binwalk can identify and extract. Binwalk is designed to recognize a wide range of file formats commonly found in firmware images, including compressed data, filesystems, executables, and various firmware-specific formats. For information about adding support for new file formats, see [Adding New Signatures](#5.2) and [Adding New Extractors](#5.3).

## File Format Detection System

Binwalk uses a signature-based detection system to identify file formats within binary data. Each supported file format has one or more defined "magic byte" patterns and a parser function that validates potential matches.

### Signature System Architecture

```mermaid
classDiagram
    class MagicPatterns {
        +patterns() -> Vec~Signature~
    }
    
    class Signature {
        +String name
        +bool short
        +usize magic_offset
        +bool always_display
        +Vec~Vec~u8~~ magic
        +fn parser
        +String description
        +Option~Extractor~ extractor
    }
    
    class SignatureParser {
        <<Function>>
        +fn(&[u8], usize) -> Result~SignatureResult, SignatureError~
    }
    
    class SignatureResult {
        +usize offset
        +String name
        +usize confidence
        +usize size
        +String description
    }
    
    class Extractor {
        +ExtractorType utility
        +String extension
        +Vec~String~ arguments
        +Vec~i32~ exit_codes
        +bool do_not_recurse
    }
    
    MagicPatterns --> Signature: defines
    Signature --> SignatureParser: uses
    Signature --> Extractor: optionally links to
```

Sources: [src/magic.rs:4-814](), [src/signatures.rs:1-107]()

## Categories of Supported File Formats

Binwalk supports a wide range of file formats across several categories:

### File Format Categories

```mermaid
flowchart TB
    BW["Binwalk Format Support"]
    
    BW --> COMP["Compressed\nData"]
    BW --> FS["Filesystems"]
    BW --> FW["Firmware\nHeaders"]
    BW --> EXEC["Executables"]
    BW --> ARCH["Archives"]
    BW --> IMG["Images/Media"]
    BW --> CRYPT["Cryptographic\nData"]
    BW --> MISC["Miscellaneous"]
    
    COMP --> |"formats"| C1["gzip, bzip2, lzma,\nxz, zstd, lz4, lzop,\nzlib, lzfse"]
    
    FS --> |"formats"| FS1["squashfs, jffs2, ext,\ncramfs, romfs, yaffs,\nfat, ubifs, qnx_ifs"]
    
    FW --> |"formats"| FW1["uimage, dlob, seama,\ncfe, trx, tplink, chk,\njboot variants"]
    
    EXEC --> |"formats"| E1["ELF, PE, Linux kernel,\nLinux boot images"]
    
    ARCH --> |"formats"| A1["tarball, zip, 7zip,\nrar, cab, deb, iso9660"]
    
    IMG --> |"formats"| I1["bmp, jpeg, png,\ngif, svg, riff"]
    
    CRYPT --> |"formats"| CR1["PEM certificates,\nRSA/AES data,\nopenssl, luks"]
    
    MISC --> |"formats"| M1["device tree blobs,\nMBR/GPT partitions,\nAndroid sparse"]
```

Sources: [src/magic.rs:6-924]()

## Comprehensive List of Supported Formats

The following table provides details about all file formats currently supported by Binwalk:

| Format | Description | Extractable | Source Module |
|--------|-------------|-------------|--------------|
| gzip | Compressed data, deflate algorithm | Yes | `signatures::gzip`, `extractors::gzip` |
| bzip2 | Compressed data, BWT algorithm | Yes | `signatures::bzip2`, `extractors::bzip2` |
| lzma | Compressed data, LZMA algorithm | Yes | `signatures::lzma`, `extractors::lzma` |
| xz | Compressed data, LZMA2 algorithm | Yes | `signatures::xz`, `extractors::lzma` |
| zstd | Compressed data, Zstandard compression | Yes | `signatures::zstd`, `extractors::zstd` |
| lz4 | Compressed data, LZ4 algorithm | Yes | `signatures::lz4`, `extractors::lz4` |
| lzop | Compressed data, LZO algorithm | Yes | `signatures::lzop`, `extractors::lzop` |
| zlib | Compressed data, zlib format | Yes | `signatures::zlib`, `extractors::zlib` |
| lzfse | Compressed data, LZFSE algorithm | Yes | `signatures::lzfse`, `extractors::lzfse` |
| squashfs | Compressed read-only filesystem | Yes | `signatures::squashfs`, `extractors::squashfs` |
| jffs2 | Journalling Flash File System v2 | Yes | `signatures::jffs2`, `extractors::jffs2` |
| ext | Extended filesystem (ext2/3/4) | Yes | `signatures::ext`, `extractors::tsk` |
| cramfs | Compressed ROM filesystem | Yes | `signatures::cramfs`, `extractors::sevenzip` |
| romfs | Read-only memory filesystem | Yes | `signatures::romfs`, `extractors::romfs` |
| yaffs | Yet Another Flash File System | Yes | `signatures::yaffs`, `extractors::yaffs2` |
| fat | FAT filesystem | Yes | `signatures::fat`, `extractors::tsk` |
| ubifs | UBI filesystem | Yes | `signatures::ubi`, `extractors::ubi` |
| qnx_ifs | QNX IFS filesystem | Yes | `signatures::qnx`, `extractors::dumpifs` |
| uimage | U-Boot image format | Yes | `signatures::uimage`, `extractors::uimage` |
| dlob | DLOB firmware format | No | `signatures::dlob` |
| seama | SEAMA firmware header | No | `signatures::seama` |
| cfe | CFE bootloader | No | `signatures::cfe` |
| trx | TRX firmware format | Yes | `signatures::trx`, `extractors::trx` |
| tplink | TP-Link firmware format | No | `signatures::tplink` |
| chk | Netgear CHK firmware format | No | `signatures::chk` |
| jboot | JBOOT firmware images (multiple variants) | Yes | `signatures::jboot`, `extractors::jboot` |
| elf | Executable and Linkable Format | No | `signatures::elf` |
| pe | Windows Portable Executable | No | `signatures::pe` |
| linux_kernel | Linux kernel image | Yes | `signatures::linux`, `extractors::linux` |
| linux_boot_image | Linux boot image | No | `signatures::linux` |
| tarball | Tape archive | Yes | `signatures::tarball`, `extractors::tarball` |
| zip | ZIP archive | Yes | `signatures::zip`, `extractors::sevenzip` |
| 7zip | 7-Zip archive | Yes | `signatures::sevenzip`, `extractors::sevenzip` |
| rar | RAR archive | Yes | `signatures::rar`, `extractors::rar` |
| cab | Microsoft Cabinet archive | Yes | `signatures::cab`, `extractors::cab` |
| deb | Debian package | No | `signatures::deb` |
| iso9660 | ISO9660 filesystem/image | Yes | `signatures::iso9660`, `extractors::iso9660` |
| bmp | Bitmap image | Yes | `signatures::bmp`, `extractors::bmp` |
| jpeg | JPEG image | Yes | `signatures::jpeg`, `extractors::jpeg` |
| png | PNG image | Yes | `signatures::png`, `extractors::png` |
| gif | GIF image | Yes | `signatures::gif`, `extractors::gif` |
| svg | Scalable Vector Graphics | Yes | `signatures::svg`, `extractors::svg` |
| riff | Resource Interchange File Format | Yes | `signatures::riff`, `extractors::riff` |
| pem_certificate | PEM certificate | Yes | `signatures::pem`, `extractors::pem` |
| pem_public_key | PEM public key | Yes | `signatures::pem`, `extractors::pem` |
| pem_private_key | PEM private key | Yes | `signatures::pem`, `extractors::pem` |
| gpg_signed | GPG signed data | Yes | `signatures::gpg`, `extractors::gpg` |
| openssl | OpenSSL encrypted data | Yes | `signatures::openssl`, `extractors::encfw` |
| luks | Linux Unified Key Setup | No | `signatures::luks` |
| aes | AES cryptographic constants (various) | No | `signatures::aes` |
| rsa | RSA encrypted data | No | `signatures::rsa` |
| dtb | Device Tree Blob | Yes | `signatures::dtb`, `extractors::dtb` |
| mbr | Master Boot Record | Yes | `signatures::mbr`, `extractors::mbr` |
| efigpt | EFI GUID Partition Table | Yes | `signatures::efigpt`, `extractors::sevenzip` |
| android_sparse | Android sparse image format | Yes | `signatures::androidsparse`, `extractors::androidsparse` |
| pcapng | Packet capture format | Yes | `signatures::pcap`, `extractors::pcap` |
| qcow | QEMU QCOW disk image | No | `signatures::qcow` |
| dmg | Apple Disk Image | Yes | `signatures::dmg`, `extractors::dmg` |
| vxworks_symtab | VxWorks symbol table | Yes | `signatures::vxworks`, `extractors::vxworks` |
| cpio | CPIO archive | Yes | `signatures::cpio`, `extractors::sevenzip` |
| srec | Motorola S-record | Yes | `signatures::srec`, `extractors::srec` |
| arcadyan | Arcadyan obfuscated LZMA | Yes | `signatures::arcadyan`, `extractors::arcadyan` |

Sources: [src/magic.rs:6-924](), [src/signatures.rs:108-201](), [src/extractors.rs:142-194]()

## Signature Definition Structure

Binwalk defines each file format signature in the `magic.rs` file using the `signatures::common::Signature` structure. Each signature includes:

- A unique name identifier
- Magic byte patterns to identify the file format
- A parser function to validate and extract information from the format
- A human-readable description
- An optional extractor for extracting the file content

### Example Signature Definition

```rust
signatures::common::Signature {
    name: "gzip".to_string(),
    short: false,
    magic_offset: 0,
    always_display: false,
    magic: signatures::gzip::gzip_magic(),
    parser: signatures::gzip::gzip_parser,
    description: signatures::gzip::DESCRIPTION.to_string(),
    extractor: Some(extractors::gzip::gzip_extractor()),
}
```

Sources: [src/magic.rs:7-17]()

## File Format Extraction System

Binwalk can extract many of the file formats it identifies. The extraction system is split into two types:

1. **Internal extractors** - Implemented in Rust and compiled into Binwalk
2. **External extractors** - Command-line utilities invoked by Binwalk

### Extraction System Architecture

```mermaid
classDiagram
    class Binwalk {
        +scan(data) -> Vec~SignatureResult~
        +extract(data, results) -> HashMap
    }
    
    class Extractor {
        +ExtractorType utility
        +String extension
        +Vec~String~ arguments
        +Vec~i32~ exit_codes
    }
    
    class ExtractorType {
        <<enumeration>>
        Internal(fn)
        External(String)
        None
    }
    
    class InternalExtractor {
        <<Function>>
        +fn(&[u8], usize, Option~&str~) -> ExtractionResult
    }
    
    class ExtractionResult {
        +bool success
        +Option~usize~ size
    }
    
    class SignatureResult {
        +usize offset
        +String name
        +usize confidence
        +usize size
        +String description
    }
    
    Binwalk --> SignatureResult: produces
    Binwalk --> Extractor: uses
    Extractor --> ExtractorType: contains
    ExtractorType --> InternalExtractor: may contain
    SignatureResult --> Extractor: paired with
```

Sources: [src/extractors.rs:1-140]()

## Signature Detection and Extraction Process

The process of identifying and extracting file formats in Binwalk follows these steps:

### File Analysis Workflow

```mermaid
flowchart TD
    Input["Input Binary\nData"] --> Scan["Scan for Magic\nBytes Patterns"]
    Scan --> Match{"Match Found?"}
    Match -->|Yes| Parser["Run Format-Specific\nParser"]
    Match -->|No| Next["Continue\nScanning"]
    Parser --> Valid{"Valid Format?"}
    Valid -->|Yes| Result["Create SignatureResult\nwith Format Details"]
    Valid -->|No| Next
    Result --> Extract{"Extract Requested?"}
    Extract -->|Yes| Extractor["Run Associated\nExtractor"]
    Extract -->|No| Display["Display Results\nOnly"]
    Extractor --> Output["Extracted\nFiles"]
    Next --> End["End of\nFile?"]
    End -->|No| Scan
    End -->|Yes| Done["Analysis\nComplete"]
    Display --> Done
    Output --> Done
```

Sources: [src/magic.rs:4-814](), [src/extractors.rs:1-140]()

## File Format Structure Parsing

For many file formats, Binwalk includes structure parsers that can extract detailed information about the format. These structure parsers are located in the `structures` module.

### Structure Parsing System

```mermaid
classDiagram
    class SignatureParser {
        <<Function>>
        +fn(&[u8], usize) -> Result~SignatureResult, SignatureError~
    }
    
    class StructureParser {
        <<Function>>
        +fn(&[u8]) -> Result~StructureData, StructureError~
    }
    
    class CommonParse {
        +parse(&[u8], structure, endian) -> Result~HashMap, StructureError~
        +size(structure) -> usize
    }
    
    SignatureParser --> StructureParser: uses
    StructureParser --> CommonParse: uses
```

Sources: [src/structures.rs:1-97]()

## Examples of File Format Detection

When Binwalk scans a binary file, it identifies file formats based on their magic byte patterns and then validates them using format-specific parsers. Here's an example of what detection looks like for a few common formats:

### QEMU QCOW Image Format

```
QEMU QCOW Image, version: 2, storage media size: 0x10000000 bytes, cluster block size: 0x10000 bytes, encryption method: None
```

The QCOW format parser extracts detailed information including version, media size, cluster block size, and encryption method.

Sources: [src/signatures/qcow.rs:1-25](), [src/structures/qcow.rs:1-106]()

## Special Cases and Advanced Format Support

Some file formats require special handling due to encryption, obfuscation, or complex internal structures.

### Encrypted Firmware

Binwalk can identify and sometimes decrypt encrypted firmware images using the encryption detection signatures (like OpenSSL encrypted data) and corresponding extractors.

Sources: [src/extractors/encfw.rs:1-55]()

## Adding Support for New File Formats

To add support for a new file format, you need to:

1. Create a new signature module in `src/signatures/`
2. Define the magic byte patterns for detection
3. Implement a parser function to validate and extract information
4. Optionally create an extractor in `src/extractors/`
5. Add the signature to the patterns list in `src/magic.rs`

For more details on this process, see [Adding New Signatures](#5.2) and [Adding New Extractors](#5.3).

---

