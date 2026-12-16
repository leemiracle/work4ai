<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · extra page FFS Files and Section Types · fetched 2026-11-16 -->

# FFS Files and Section Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/uefi_fv/FFSCompressedSection.java](src/main/java/firmware/uefi_fv/FFSCompressedSection.java)
- [src/main/java/firmware/uefi_fv/FFSFreeformSubtypeSection.java](src/main/java/firmware/uefi_fv/FFSFreeformSubtypeSection.java)
- [src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java](src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java)
- [src/main/java/firmware/uefi_fv/FFSGenericSection.java](src/main/java/firmware/uefi_fv/FFSGenericSection.java)
- [src/main/java/firmware/uefi_fv/FFSRawFile.java](src/main/java/firmware/uefi_fv/FFSRawFile.java)
- [src/main/java/firmware/uefi_fv/FFSSection.java](src/main/java/firmware/uefi_fv/FFSSection.java)
- [src/main/java/firmware/uefi_fv/FFSSectionFactory.java](src/main/java/firmware/uefi_fv/FFSSectionFactory.java)
- [src/main/java/firmware/uefi_fv/FFSUISection.java](src/main/java/firmware/uefi_fv/FFSUISection.java)
- [src/main/java/firmware/uefi_fv/FFSVersionSection.java](src/main/java/firmware/uefi_fv/FFSVersionSection.java)
- [src/main/java/firmware/uefi_fv/FFSVolumeImageSection.java](src/main/java/firmware/uefi_fv/FFSVolumeImageSection.java)
- [src/main/java/firmware/uefi_fv/UEFIFFSConstants.java](src/main/java/firmware/uefi_fv/UEFIFFSConstants.java)
- [src/main/java/firmware/uefi_fv/UEFIFFSFile.java](src/main/java/firmware/uefi_fv/UEFIFFSFile.java)

</details>



## Purpose and Scope

This page documents the implementation of UEFI Firmware File System (FFS) file parsing and the section hierarchy within the `firmware.uefi_fv` package of `ghidra-firmware-utils`. It details how FFS file headers—including GUIDs, checksums, FFSv3 extended attributes, and padding—are decoded from a `BinaryReader`, how UI names are pre-scanned, and how the `FFSSectionFactory` dispatches byte streams into specific section implementations (`FFSSection` subclasses) such as compressed, GUID-defined, UI, version, volume image, freeform subtype, and raw sections.

Sources: `[src/main/java/firmware/uefi_fv/UEFIFFSFile.java:30-53]`, `[src/main/java/firmware/uefi_fv/FFSSection.java:28-43]()`

---

## UEFI FFS File Parsing (`UEFIFFSFile`)

UEFI Firmware Volumes contain Firmware File System (FFS) files. Each FFS file begins with a fixed header structure defining its file GUID, checksums, type, attributes, size, and operational state [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:31-46]().

### Header Structure and Fields

The `UEFIFFSFile` constructor reads these fields sequentially from a `BinaryReader` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:75-89]():
- **File GUID**: A 16-byte `UUID` parsed via `UUIDUtils.fromBinaryReader(reader)` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:77]().
- **Header Checksum**: 1 byte (`headerChecksum`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:78]().
- **File Checksum**: 1 byte (`fileChecksum`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:79]().
- **Type**: 1 byte (`type`) indicating file categories such as `FileType.RAW`, `FileType.PEIM`, `FileType.DRIVER`, `FileType.APPLICATION`, or `FileType.PAD` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:80](), `[src/main/java/firmware/uefi_fv/UEFIFFSConstants.java:38-57]`.
- **Attributes**: 1 byte (`attributes`) containing flags such as `Attributes.LARGE_FILE` (`0x01`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:81](), `[src/main/java/firmware/uefi_fv/UEFIFFSConstants.java:30-35]`.
- **Size**: 3 bytes (`u24`). If size equals `0xFFFFFF`, it denotes an FFSv3 large file [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:83-84]().
- **State**: 1 byte (`state`) [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:89]().
- **Extended Size**: 8 bytes (`u64`) read when `Attributes.LARGE_FILE` is set [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:104-107]().

### Special File Handling

- **Padding Files**: If `type == UEFIFFSConstants.FileType.PAD`, the parser skips the file body by advancing the reader pointer to `baseIndex + size` [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:90-96]().
- **Free Space Validation**: Files with all-ones (`ffffffff-ffff-ffff-ffff-ffffffffffff`) or all-zeros GUIDs are rejected as invalid FFS files [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:98-102]().
- **UI Name Pre-scanning**: Before registering the `GFile` instance with `FileSystemIndexHelper`, non-raw files are scanned to locate a `SectionType.USER_INTERFACE` section. If found, its unicode text is extracted into `uiName` to establish a readable filesystem name [src/main/java/firmware/uefi_fv/UEFIFFSFile.java:112-129]().

Sources: `[src/main/java/firmware/uefi_fv/UEFIFFSFile.java:30-134]`, `[src/main/java/firmware/uefi_fv/UEFIFFSConstants.java:26-58]`

---

## FFS Section Hierarchy and Factory Dispatch

Following the FFS file header, non-raw files contain one or more encapsulated sections. The `FFSSection` abstract class parses the common 4-byte section header (`u24` size and `u8` type, with 4-byte extended size handling for FFSv3) [src/main/java/firmware/uefi_fv/FFSSection.java:29-71]().

### Section Factory Dispatch

`FFSSectionFactory` inspects the section type byte at offset `3` of the current reader position and instantiates the appropriate subclass [src/main/java/firmware/uefi_fv/FFSSectionFactory.java:29-79]().

```mermaid
graph TD
  UEFIFFSFile["UEFIFFSFile"] -->|parseSection| FFSSectionFactory["FFSSectionFactory"]
  FFSSectionFactory -->|COMPRESSION| FFSCompressedSection["FFSCompressedSection"]
  FFSSectionFactory -->|GUID_DEFINED| FFSGUIDDefinedSection["FFSGUIDDefinedSection"]
  FFSSectionFactory -->|VERSION| FFSVersionSection["FFSVersionSection"]
  FFSSectionFactory -->|USER_INTERFACE| FFSUISection["FFSUISection"]
  FFSSectionFactory -->|FIRMWARE_VOLUME_IMAGE| FFSVolumeImageSection["FFSVolumeImageSection"]
  FFSSectionFactory -->|FREEFORM_SUBTYPE_GUID| FFSFreeformSubtypeSection["FFSFreeformSubtypeSection"]
  FFSSectionFactory -->|default| FFSGenericSection["FFSGenericSection"]
```

Sources: `[src/main/java/firmware/uefi_fv/FFSSectionFactory.java:29-79]`, `[src/main/java/firmware/uefi_fv/FFSSection.java:29-71]`

---

### Section Implementations

| Section Class | Section Type Constant | Description & Specific Header Fields | Sources |
|---|---|---|---|
| `FFSGenericSection` | Default / Others | Parses only the common header and treats the remaining bytes as a generic binary body. | `[src/main/java/firmware/uefi_fv/FFSGenericSection.java:25-55]()` |
| `FFSCompressedSection` | `COMPRESSION` (`0x01`) | Contains a `u32` uncompressed size, `u8` compression type (`NOT_COMPRESSED`, `STANDARD_COMPRESSION`, or `CUSTOMIZED_COMPRESSION`), followed by compressed payload data. Decompresses data using EFI/Tiano or LZMA streams. | `[src/main/java/firmware/uefi_fv/FFSCompressedSection.java:35-118]()` |
| `FFSGUIDDefinedSection` | `GUID_DEFINED` (`0x02`) | Contains a 16-byte section definition `UUID`, `u16` data offset, and `u16` attributes. Handles specialized sub-payloads including Tiano compression, LZMA compression, and CRC-32 validation. | `[src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java:38-151]()` |
| `FFSUISection` | `USER_INTERFACE` (`0x15`) | Contains a unicode string (`wchar_t[]`) representing the user-friendly name of the parent FFS file. | `[src/main/java/firmware/uefi_fv/FFSUISection.java:26-70]()` |
| `FFSVersionSection` | `VERSION` (`0x14`) | Contains a `u16` build number and a unicode version string (`wchar_t[]`). | `[src/main/java/firmware/uefi_fv/FFSVersionSection.java:26-64]()` |
| `FFSVolumeImageSection` | `FIRMWARE_VOLUME_IMAGE` (`0x17`) | Contains an embedded UEFI firmware volume image, parsed by invoking `UEFIFirmwareVolumeHeader`. | `[src/main/java/firmware/uefi_fv/FFSVolumeImageSection.java:26-50]()` |
| `FFSFreeformSubtypeSection` | `FREEFORM_SUBTYPE_GUID` (`0x18`) | Contains a 16-byte subtype `UUID` defining the structural format of the payload data. | `[src/main/java/firmware/uefi_fv/FFSFreeformSubtypeSection.java:30-68]()` |
| `FFSRawFile` | N/A (Raw FFS File) | Represents raw binary data streams within FFS files that lack standard section headers or contain nested firmware volumes. | `[src/main/java/firmware/uefi_fv/FFSRawFile.java:30-56]()` |

---

### Decompression and GUID-Defined Section Flow

When parsing `FFSGUIDDefinedSection`, the parser evaluates the section definition GUID to determine whether decompression or integrity validation is required [src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java:73-151]().

```mermaid
graph TD
  FFSGUIDDefinedSection["FFSGUIDDefinedSection"] -->|Read GUID| GuidCheck{"Section Definition GUID"}
  GuidCheck -->|TIANO_COMPRESS_GUID| TianoBlock["EFIDecompressor / TianoDecompressor"]
  GuidCheck -->|LZMA_COMPRESS_GUID| LzmaBlock["LZMACompressorInputStream"]
  GuidCheck -->|CRC32_GUID| CrcBlock["Validate CRC-32 Checksum"]
  GuidCheck -->|Other GUID| DirectBlock["Parse Nested Sections Directly"]
  TianoBlock --> ParseUncompressed["parseNestedSections"]
  LzmaBlock --> ParseUncompressed
  CrcBlock --> ParseUncompressed
  DirectBlock --> ParseUncompressed
```

Sources: `[src/main/java/firmware/uefi_fv/FFSGUIDDefinedSection.java:73-151]`, `[src/main/java/firmware/uefi_fv/FFSCompressedSection.java:67-118]`

---

