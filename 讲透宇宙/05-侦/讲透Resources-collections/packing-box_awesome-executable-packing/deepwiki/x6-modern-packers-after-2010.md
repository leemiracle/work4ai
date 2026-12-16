<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Modern Packers (After 2010) · fetched 2026-11-16 -->

# Modern Packers (After 2010)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the executable packers catalogued under the **After 2010** era in the curated list [README.md:510-599](). It covers tools released or first documented after 2010 that target Windows PE, Linux ELF, macOS Mach-O, .NET assemblies, and mobile (Android/iOS) formats.

For definitions of packing techniques (compression, virtualization, obfuscation, etc.) and key terminology such as OEP, see [1.1](). For the three-era classification scheme and what distinguishes modern packers from their predecessors, see [1.4](). For packers from the 2000–2010 period, see [1.4.2](). For DOS-era historical packers, see [1.4.3]().

---

## Packing Techniques Represented

Modern (post-2010) packers cover a broader range of techniques than earlier generations. Many tools combine multiple techniques in a single pass.

| Technique | Description | Example Packers |
|-----------|-------------|-----------------|
| Compression | Reduces executable size; decompresses at runtime via stub | `UPX`, `MPRESS`, `Crinkler`, `Papaw`, `Squishy`, `zELF` |
| Encryption / Crypting | Encrypts code or data sections; decrypts at runtime | `ASPack`, `ELFCrypt`, `Ezuri`, `hXOR-Packer`, `Hyperion` |
| Virtualization | Translates native instructions to a custom virtual ISA executed by an embedded VM | `VMProtect`, `Themida`, `Code Virtualizer` |
| Obfuscation / Mutation | Alters code structure, headers, or metadata without changing behavior | `ConfuserEx`, `Astral-PE`, `ZProtect`, `AxProtector`, `ASM Guard` |
| Protection / Licensing | Adds anti-tamper, anti-debug, and license key enforcement | `PELock`, `Enigma Protector`, `Obsidium`, `ASProtect 32`, `ASProtect 64` |
| Bundling | Packs multiple files, DLLs, or data into a single executable | `EXE Bundle`, `Smart Packer`, `BoxedApp Packer`, `Enigma Virtual Box` |
| In-memory loading | Loads and executes code from memory without writing to disk | `Amber`, `Ward`, `Pakr` |
| Evasion | Specifically designed to evade AV/EDR detection at runtime | `Andromeda`, `PEzoNG`, `ProtectMyTooling` |

Sources: [README.md:510-599]()

---

**Diagram: Packing Technique Taxonomy with Representative Packers**

```mermaid
flowchart LR
    ROOT["After 2010 Packers"]

    ROOT --> COMP["Compression"]
    ROOT --> CRYPT["Encryption"]
    ROOT --> VIRT["Virtualization"]
    ROOT --> OBFUS["Obfuscation"]
    ROOT --> PROT["Protection / Licensing"]
    ROOT --> BUNDLE["Bundling"]

    COMP --> UPX["UPX"]
    COMP --> MPRESS["MPRESS"]
    COMP --> Crinkler["Crinkler"]
    COMP --> Papaw["Papaw"]
    COMP --> Squishy["Squishy"]
    COMP --> zELF["zELF"]

    CRYPT --> ASPack["ASPack"]
    CRYPT --> ELFCrypt["ELFCrypt"]
    CRYPT --> Ezuri["Ezuri"]
    CRYPT --> hXORPacker["hXOR-Packer"]
    CRYPT --> Hyperion["Hyperion"]

    VIRT --> VMProtect["VMProtect"]
    VIRT --> Themida["Themida"]
    VIRT --> CodeVirtualizer["Code Virtualizer"]
    VIRT --> EnigmaVirtualBox["Enigma Virtual Box"]

    OBFUS --> ConfuserEx["ConfuserEx"]
    OBFUS --> AstralPE["Astral-PE"]
    OBFUS --> ZProtect["ZProtect"]
    OBFUS --> AxProtector["AxProtector"]

    PROT --> PELock["PELock"]
    PROT --> Obsidium["Obsidium"]
    PROT --> EnigmaProtector["Enigma Protector"]
    PROT --> ASProtect32["ASProtect 32"]
    PROT --> ASProtect64["ASProtect 64"]

    BUNDLE --> EXEBundle["EXE Bundle"]
    BUNDLE --> SmartPacker["Smart Packer"]
    BUNDLE --> BoxedAppPacker["BoxedApp Packer"]
```

Sources: [README.md:5-12](), [README.md:510-599]()

---

## Format and Platform Coverage

**Diagram: Selected After-2010 Packers Mapped to Target Formats**

```mermaid
flowchart TD
    subgraph WINPE["Windows PE / .NET"]
        UPX_P["UPX"]
        VMProtect_P["VMProtect"]
        Themida_P["Themida"]
        ASPack_P["ASPack"]
        MPRESS_P["MPRESS"]
        PEtite_P["PEtite"]
        ConfuserEx_P["ConfuserEx"]
        CodeVirt_P["Code Virtualizer"]
        AstralPE_P["Astral-PE"]
    end

    subgraph LINELF["Linux ELF"]
        UPX_E["UPX"]
        ELFCrypt_E["ELFCrypt"]
        Ezuri_E["Ezuri"]
        Papaw_E["Papaw"]
        zELF_E["zELF"]
        CodeVirt_E["Code Virtualizer"]
        Ward_E["Ward"]
    end

    subgraph MACHO["macOS Mach-O"]
        MPRESS_M["MPRESS"]
        CodeVirt_M["Code Virtualizer"]
        Pakr_M["Pakr"]
        OSXPacker_M["OS-X_Packer"]
    end

    subgraph MOBILE["Android / iOS"]
        APKProtect_A["APKProtect"]
        BangCle_A["BangCle"]
        DexGuard_A["DexGuard"]
        DexProtector_A["DexProtector"]
        LIAPP_A["LIAPP"]
    end
```

Sources: [README.md:510-599]()

---

## Full Packer Reference

### Windows PE and .NET

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `Alienyze` | PE Win32 | Protection | Advanced software protection for 32-bit executables [README.md:512]() |
| `Alternate EXE Packer` | PE EXE/DLL | Compression | Based on UPX 3.96 [README.md:513]() |
| `Amber` | PE EXE/DLL/SYS | In-memory loading | Position-independent reflective PE loader; supports in-memory native PE execution [README.md:514]() |
| `Andromeda` | PE | Evasion | Uses RunPE technique to evade AV mitigation [README.md:515]() |
| `Armadillo` | PE | Protection/Licensing | Incorporates license manager and PE wrapper [README.md:517]() |
| `ASM Guard` | PE native | Multi-technique | Compression, anti-reverse, DRM, optimized loader [README.md:518]() |
| `ASPack` | PE Win32 | Compression/Encryption | Protection against non-professional reverse engineering [README.md:519]() |
| `ASProtect 32` | PE 32-bit | Protection/Licensing | Built-in copy protection system [README.md:520]() |
| `ASProtect 64` | PE 64-bit / .NET | Protection/Licensing | Targets 64-bit and .NET applications [README.md:521]() |
| `Astral-PE` | PE x32/x64 | Obfuscation | Low-level headers and entry-point mutator [README.md:522]() |
| `AutoIT` | PE | Encryption | Legitimate executable encryption service [README.md:524]() |
| `AxProtector` | PE | Encryption/Protection | Injects anti-debug and anti-disassembly into software [README.md:525]() |
| `Bero` (`BEP`) | PE Win32 | Compression | BeRo EXE Packer for 32-bit Windows [README.md:528]() |
| `BIN-crypter` | EXE | Encryption | Protection against crackers and decompilers [README.md:529]() |
| `Code Virtualizer` | PE/ELF/Mach-O | Virtualization | Cross-platform; region-level code virtualization [README.md:530]() |
| `ConfuserEx` | .NET | Obfuscation | Open-source .NET protector [README.md:531]() |
| `Crinkler` | PE Windows | Compression | Compressing linker targeting few-kilobyte executables (demoscene) [README.md:532]() |
| `DarkCrypt` | General files | Encryption | Total Commander plugin; 100 algorithms, 5 modes [README.md:533]() |
| `DotBundle` | .NET | Compression/Encryption | Embeds .NET libraries; password protection [README.md:536]() |
| `DotNetZ` | .NET | Compression | Lightweight command-line .NET compressor [README.md:537]() |
| `ElecKey` | PE | Protection/Licensing | Complete software protection and license management suite [README.md:538]() |
| `Enigma Protector` | PE | Protection/Licensing | Executable licensing and protection [README.md:541]() |
| `Enigma Virtual Box` | PE Windows | Bundling/Virtualization | Application virtualization for Windows [README.md:542]() |
| `Eronona-Packer` | EXE Win32 | Packing | Simple Win32 EXE packer [README.md:543]() |
| `EXE Bundle` | PE32 | Bundling | Bundles application files into a single PE32 [README.md:545]() |
| `EXE Stealth` | PE | Compression/Encryption | Polymorphic anti-cracking protection [README.md:546]() |
| `hXOR-Packer` | PE | Compression/Encryption | Huffman compression combined with XOR encryption [README.md:550]() |
| `Hyperion` | PE | Encryption | PE crypter; see *Hyperion: Implementation of a PE-Crypter* [README.md:551]() |
| `LM-X License Manager` | PE | Protection/Licensing | Anti-piracy license enforcement [README.md:555]() |
| `MPRESS` | PE/.NET/Mach-O | Compression/Protection | LZMA compression; targets three formats [README.md:558]() |
| `NetCrypt` | .NET | Packing | Proof-of-concept runtime packer for .NET; educational [README.md:559]() |
| `.netshrink` | .NET (Win/Linux) | Compression | LZMA compression for .NET executables [README.md:560]() |
| `NPack` | PE 32/64-bit | Compression | Compresses EXE, DLL, OCX, SCR [README.md:561]() |
| `Obsidium` | PE 32/64-bit | Protection/Licensing | Anti-reverse-engineering for Windows software and games [README.md:562]() |
| `Origami` | .NET | Packing | Compresses .NET assemblies; abuses PE format for data storage [README.md:564]() |
| `PE-Packer` | PE Win32 | Packing | Simple 32-bit PE packer [README.md:569]() |
| `PE-Toy` | PE | Packing | PE file packer [README.md:570]() |
| `PELock` | PE Windows | Protection/Licensing | Anti-tamper with software license key management [README.md:571]() |
| `PePacker` | PE | Encryption | Encrypts `.text` section; appends decryption stub [README.md:572]() |
| `PEShield` | PE 32-bit | Encryption | Encrypts 32-bit Windows EXE files [README.md:573]() |
| `PESpin` | PE | Protection | No extended description [README.md:574]() |
| `PEtite` | PE Win32 | Compression | Free compressor for EXE/DLL on Windows 9x through 7+ [README.md:575]() |
| `PEzoNG` | PE Windows | Evasion | Automated framework generating stealth binaries with low AV detection [README.md:576]() |
| `PEzor` | PE/Shellcode | Packing | Open-source shellcode and PE packer [README.md:577]() |
| `ProtectMyTooling` | PE (wrapper) | Multi-technique | Chains multiple packers and obfuscators; red-team utility [README.md:579]() |
| `RapidEXE` | PE | Bundling | Converts PHP/Python scripts to standalone executables [README.md:580]() |
| `Silent-Packer` | PE/ELF | Packing | Pure-C packer supporting both ELF and PE [README.md:583]() |
| `Simple-PE32-Packer` | PE32 | Compression | Uses aPLib compression library [README.md:584]() |
| `SimpleDPack` | PE Windows | Packing | Educational tool for studying PE structure [README.md:585]() |
| `Smart Packer` | PE 32/64-bit | Bundling/Compression | Packs applications with DLLs and data files; no install required [README.md:586]() |
| `Squishy` | PE 32/64-bit | Compression | Designed for 64 KB demoscene productions [README.md:587]() |
| `theArk` | PE x86 | Packing | Windows x86 PE packer in C++ [README.md:588]() |
| `Themida` | PE | Virtualization | Converts x86 instructions to virtual instructions in randomized ISA [README.md:589]() |
| `UPX` | PE/ELF/multi | Compression | Ultimate Packer for eXecutables; multi-format; most widely referenced [README.md:590]() |
| `VirtualMachineObfuscationPoC` | PE | Virtualization | Proof-of-concept VM-based obfuscation [README.md:591]() |
| `VMProtect` | PE | Virtualization | Non-standard-architecture VM; extremely hard to analyze statically [README.md:592]() |
| `xorPacker` | PE | Encryption | XOR cipher applied to all PE files [README.md:594]() |
| `ZProtect` | PE | Obfuscation | Renames metadata entities; supports advanced obfuscation methods [README.md:599]() |

Sources: [README.md:512-599]()

---

### Linux ELF

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `Code Virtualizer` | ELF | Virtualization | Cross-platform; see also Windows PE entry [README.md:530]() |
| `ELF Packer` | ELF 64-bit | Encryption | Decrypts payload at runtime [README.md:539]() |
| `ELF-Encrypter` | ELF | Encryption | Multiple encryption algorithms [README.md:540]() |
| `ELF-Packer` | ELF x86_64 | Encryption | Polymorphic runtime code segment cryptor [README.md:544]() |
| `ELFCrypt` | ELF | Encryption | RC4 encryption [README.md:547]() |
| `ELFkickers` | ELF | Manipulation | Collection of ELF access and manipulation programs [README.md:548]() |
| `ELFuck` | ELF i386 | Packing | Based on sk2 by sd [README.md:549]() |
| `Ezuri` | ELF Linux | Encryption | Simple Linux ELF runtime crypter [README.md:550]() |
| `GzExe` | ELF (shell) | Compression | Wraps executable in a compressed shell script [README.md:552]() |
| `m0dern_p4cker` | ELF Linux | Packing | Linux-only modern ELF packer [README.md:556]() |
| `MidgetPack` | ELF | Packing | Comparable to `burneye` and `upx` [README.md:557]() |
| `oplzkwp` | ELF | Encryption | PRESENT cipher + blake244; on-the-fly payload encryption [README.md:563]() |
| `Papaw` | ELF | Compression | LZMA, Zstandard, or Deflate; permissive license [README.md:568]() |
| `pocrypt` | ELF64 Linux | Encryption | Naive proof-of-concept crypter [README.md:578]() |
| `ps2-packer` | ELF (PS2) | Compression | Creates packed ELF files for PlayStation 2 [README.md:581]() |
| `Silent-Packer` | ELF/PE | Packing | Pure-C packer; see also PE entry [README.md:583]() |
| `UPX` | ELF/PE/multi | Compression | See also PE entry [README.md:590]() |
| `Ward` | ELF | In-memory loading | Creates stealthy droppers; loads malicious ELFs in-memory [README.md:593]() |
| `Woody Wood Packer` | ELF | Encryption | Encrypts ELF and injects self-decryption code [README.md:595]() |
| `zELF` | ELF64 Linux x86_64 | Compression | 22 compression codecs; ML-based codec selection [README.md:597]() |

Sources: [README.md:530-597]()

---

### macOS Mach-O

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `Code Virtualizer` | Mach-O | Virtualization | Cross-platform; see also PE and ELF entries [README.md:530]() |
| `MPRESS` | Mach-O/PE/.NET | Compression/Protection | LZMA; see also PE/.NET entries [README.md:558]() |
| `OS-X_Packer` | Mach-O | Packing | Binary packer for the Mach-O file format [README.md:565]() |
| `Pakr` | Mach-O (macOS) | In-memory loading | In-memory packer for macOS Mach-O bundles [README.md:567]() |

Sources: [README.md:530](), [README.md:558](), [README.md:565-567]()

---

### Mobile (Android / iOS)

| Packer | Target | Technique | Notes |
|--------|--------|-----------|-------|
| `APKProtect` | Android APK | Encryption/Shell | Java and C++ protection [README.md:516]() |
| `BangCle` | Android DEX | Encryption | Loads encrypted DEX from memory dynamically [README.md:526]() |
| `DexGuard` | Android APK | Obfuscation | App obfuscation and security protocols [README.md:534]() |
| `DexProtector` | Android/iOS | Multi-layer RASP | Protects against static and dynamic analysis [README.md:535]() |
| `LIAPP` | Mobile (Android/iOS) | Protection | General mobile app security solution [README.md:554]() |

Sources: [README.md:516-554]()

---

## VM-Based Packers

Three packers in this section implement instruction virtualization — the strongest technique in common use. All three are commercial products from established vendors and appear in multiple academic papers.

| Packer | Vendor | Supported Platforms | ISA Property | Key Paper References |
|--------|--------|---------------------|-------------|----------------------|
| `VMProtect` | vmpsoft.com | Windows PE | Non-standard, fixed per build | *x64Unpack* [README.md:457]() |
| `Themida` | Oreans Technologies | Windows PE | Randomized per protection session | *UnThemida* [README.md:447]() |
| `Code Virtualizer` | Oreans Technologies | Windows PE, Linux ELF, macOS Mach-O | Custom per session | *Dealing with virtualization packers* [README.md:55]() |

**Diagram: VM-Based Packer Execution Architecture**

```mermaid
flowchart TD
    ORIG["Original Native x86/x64 Instructions"]
    TRANSLATE["Translation at Pack Time"]
    VMBYTECODE["Custom VM Bytecode\nnon-standard ISA stored in packed binary"]
    VMENGINE["Embedded VM Engine\ndispatcher plus handler table"]
    DISPATCH["VM Dispatcher\nfetches next bytecode instruction"]
    HANDLER["VM Handler\nexecutes one virtual instruction"]
    NATIVE["Native CPU\nexecutes non-virtualized regions"]

    ORIG --> TRANSLATE
    TRANSLATE --> VMBYTECODE
    TRANSLATE --> VMENGINE
    VMBYTECODE --> DISPATCH
    VMENGINE --> DISPATCH
    DISPATCH --> HANDLER
    HANDLER --> DISPATCH
    HANDLER --> NATIVE
```

Sources: [README.md:530](), [README.md:589](), [README.md:592]()

---

## Multi-Format and Widely Referenced Packers

### `UPX`

Listed at [README.md:590](). Open-source, supports PE, ELF, and many other formats. Supports lossless decompression via `upx -d` unless the packer header has been manually scrambled. Appears in the `PackingData` dataset [README.md:487]().

### `MPRESS`

Listed at [README.md:558](). Uses LZMA compression. Targets three different formats (PE, .NET executables, and macOS Mach-O). Referenced in the IDA Pro Bochs plugin documentation [README.md:828]().

### `ASPack`

Listed at [README.md:519](). Win32 PE compression and basic protection. Appears in the `PackingData` dataset [README.md:487]() alongside its companion tools `ASProtect 32` and `ASProtect 64`.

### `ProtectMyTooling`

Listed at [README.md:579](). Acts as a multi-packer orchestration wrapper. Chains other packers and obfuscators in sequence.

---

## Relationship to Datasets and Tools

Packers listed on this page are directly referenced in several datasets and tool evaluations:

- The `PackingData` dataset [README.md:487]() includes samples packed by `ASPack`, `MPRESS`, `UPX`, `PECompact`, and others.
- Detection tools such as `PEiD`, `DIE`, and `PyPackerDetect` (see [1.5.1]()) maintain signatures for these packers.
- Unpacking tools such as `Unipacker` and `MalUnpack` (see [1.5.2]()) target PE packers including `UPX` and `MPRESS`.

Sources: [README.md:487-488](), [README.md:786-803]()

---

