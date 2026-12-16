<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Intermediate Packers (2000–2010) · fetched 2026-11-16 -->

# Intermediate Packers (2000–2010)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the packers listed in the **"Between 2000 and 2010"** section of the curated list [README.md:602-645](). These tools represent the growth era of executable packing, characterized by a shift from simple DOS-era compression toward sophisticated PE protection, RSA-based licensing systems, ELF encryption for Linux, and early instruction virtualization. For packers released after 2010, see [1.4.1 Modern Packers (After 2010)](1.4.1). For pre-2000 DOS-era tools, see [1.4.3 Historical Packers (Before 2000)](1.4.3).

---

## Era Characteristics

The 2000–2010 period saw the Windows Portable Executable (PE) format become the dominant packing target. This era introduced advanced obfuscation techniques such as polymorphic encryption and anti-debugging tricks designed to thwart the growing field of malware analysis.

**Packing Taxonomy Diagram** — techniques used by intermediate-era packers:

```mermaid
graph TD
    P["Between 2000 and 2010 Packers"]

    P --> COMPRESS["Compression\n20to4, FSG, Exe32Pack,\neXPressor, NSPack, RLPack,\nPECompact, mPack, sePACKER,\nUPack, WinUpack, XComp"]
    P --> ENCRYPT["Encryption / Crypting\nYoda Crypter, AverCryptor,\ncryptelf, CryptExec, HackStop,\nRSCC, RUCC, EXE Wrapper"]
    P --> PROTECT["Protection / Licensing\nACProtect, Sentinel HASP,\nTTProtect, tElock, EXECryptor,\nEXE Guarder, AT4RE Protector,\nYoda Protector"]
    P --> ELF_ENC["ELF Encryption (Linux)\nBurnEye, Shiva, cryptelf,\nCryptExec"]
    P --> VIRT["Virtualization\nx86.Virtualizer"]
    P --> COMPOUND["Compound (pack + protect)\nGHF Protector, NTPacker,\nAHPack"]
```

Sources: [README.md:602-645]()

---

## Complete Packer Reference

### Organized by Target Format

| Packer | Target Format | Primary Technique | Notable Features |
|---|---|---|---|
| `20to4` | PE (Win32) | Compression | Targets very small executables (~20 KB → <4 KB) [README.md:604]() |
| `ACProtect` | PE (Win32) | Protection | RSA-based registration key and unlock code [README.md:605]() |
| `AHPack` | PE, PE+ | Compression | Supports both 32-bit and 64-bit PE [README.md:606]() |
| `Application Protector` | PE (Win32) | Protection | General Windows application protection [README.md:607]() |
| `AT4RE Protector` | PE | Protection | ASM-written, minimal PE protector [README.md:608]() |
| `AverCryptor` | PE | Encryption | Hides files from antivirus engines [README.md:609]() |
| `BurnEye` | ELF (x86 Linux) | Encryption | ELF binary encryption, static binary [README.md:610]() |
| `ByteBoozer` | C64 | Compression | Commodore 64 executables only [README.md:611]() |
| `cryptelf` | ELF | Encryption | XOR-encrypts `.text` section, rewrites EP and `.note` segment [README.md:612]() |
| `CryptExec` | ELF | Encryption | On-demand function extraction at runtime [README.md:613]() |
| `EXE Guarder` | PE | Protection | Licensing + compression with password notice [README.md:614]() |
| `EXE Wrapper` | PE | Protection | Password-based execution control [README.md:615]() |
| `Exe32Pack` | PE (Win32 EXE, DLL) | Compression | Dynamic expansion on execution [README.md:616]() |
| `EXECryptor` | PE | Encryption/Protection | Anti-reverse engineering, anti-cracking [README.md:617]() |
| `ExeFog` | PE (Win32) | Compression | Simple PE packer [README.md:618]() |
| `eXPressor` | PE | Compression | Reduces EXE to approximately half original size [README.md:619]() |
| `FSG` | PE (Win32) | Compression | *Fast Small Good*; targets small executables [README.md:620]() |
| `GHF Protector` | PE | Compression/Protection | Built on `Morphine` and `AHPack` engines [README.md:621]() |
| `HackStop` | PE, COM | Encryption | Encrypter and protector [README.md:622]() |
| `Kkrunchy` | PE (Win32) | Compression | Targeted at 64 KB intro productions [README.md:623]() |
| `Laturi` | Mach-O (macOS) | Compression | Targets macOS 1k/4k/64k intros [README.md:624]() |
| `mPack` | PE (Win32) | Compression | Simple PE executable compressor [README.md:625]() |
| `NSPack` | PE (32/64-bit, DLL, OCX, SCR) | Compression | Broad PE family support [README.md:626]() |
| `NTPacker` | PE | Compression + Encryption | aPlib compression; optional XOR encryption [README.md:627]() |
| `PECompact` | PE (Win32) | Compression | Plug-in architecture for third-party protection [README.md:628]() |
| `RDMC` | PE | Compression | DMC algorithm [README.md:629]() |
| `RLPack` | PE (EXE, DLL) | Compression | Transparent compression, no functional change [README.md:630]() |
| `RSCC` | COM | Encryption | Polymorphic cryptor; files 300 B–60 KB [README.md:631]() |
| `RUCC` | COM, EXE | Compression | Based on `624` algorithm [README.md:632]() |
| `Sentinel HASP Envelope` | PE | Protection | Hardware-backed protection; anti-debug [README.md:633]() |
| `sePACKER` | PE | Compression | Compresses code section only [README.md:634]() |
| `Shiva` | ELF (Linux) | Encryption | ELF encryption under Linux [README.md:635]() |
| `tElock` | PE | Protection/Compression | Developer-oriented; size reduction [README.md:636]() |
| `TTProtect` | PE | Protection | Anti-modification, anti-decompilation [README.md:637]() |
| `UPack` | PE (Win32) | Compression | PE compressor [README.md:638]() |
| `UPX-Scrambler` | PE | Obfuscation | Scrambles UPX-packed files to prevent `-d` [README.md:639]() |
| `WinUpack` | PE (Win32) | Compression | GUI wrapper for `Upack` [README.md:640]() |
| `x86.Virtualizer` | PE (x86) | Virtualization | x86 instruction virtualization [README.md:641]() |
| `XComp` | PE32 | Compression | PE32 packer and rebuilder [README.md:642]() |
| `Yoda Crypter` | PE | Encryption | Polymorphic encryption; SoftICE detection; anti-dump [README.md:643]() |
| `Yoda Protector` | PE (Win32) | Protection | Open-source Windows 32-bit protector [README.md:644]() |

Sources: [README.md:604-644]()

---

### Technique Mapping to Code Entities

The following diagram bridges the natural language categories to the specific packer names catalogued in the list.

```mermaid
graph LR
    subgraph "Compression_Category"
        FSG["FSG"]
        PECompact["PECompact"]
        NSPack["NSPack"]
        RLPack["RLPack"]
        eXPressor["eXPressor"]
        UPack["UPack"]
        WinUpack["WinUpack"]
    end
    subgraph "Encryption_Category"
        YodaCrypter["Yoda Crypter"]
        AverCryptor["AverCryptor"]
        cryptelf["cryptelf"]
        Shiva["Shiva"]
        BurnEye["BurnEye"]
    end
    subgraph "Protection_Category"
        ACProtect["ACProtect"]
        SentinelHASP["Sentinel HASP Envelope"]
        TTProtect["TTProtect"]
        EXECryptor["EXECryptor"]
        YodaProtector["Yoda Protector"]
    end
    subgraph "Virtualization_Category"
        x86Virtualizer["x86.Virtualizer"]
    end
```

Sources: [README.md:604-644]()

---

## Highlighted Tools

### ACProtect
`ACProtect` ([README.md:605]()) targets Win32 PE executables. It is notable for using **RSA asymmetric cryptography** to create and verify registration keys, making it an early example of a commercially-oriented protection packer that integrates a full license key management system.

### BurnEye
`BurnEye` ([README.md:610]()) is one of the few ELF-targeting tools in this era. It is a static x86-Linux binary that encrypts ELF executables. It is a precursor to tools like `Shiva` and `cryptelf`. The `Dataset of Packed ELF` ([README.md:469]()) includes BurnEye-packed samples for research.

### FSG (Fast Small Good)
`FSG` ([README.md:620]()) is a compact Win32 PE compressor focused on minimizing size for small executables. It is frequently cited in research datasets such as `PackingData` ([README.md:487]()) as a representative packer of this decade.

### Yoda Crypter
`Yoda Crypter` ([README.md:643]()) combines multiple advanced techniques:
- Polymorphic encryption.
- SoftICE and debugger detection.
- Anti-dumping and anti-disassembling tricks.
- Import table encryption and PE header erasure.

### x86.Virtualizer
`x86.Virtualizer` ([README.md:641]()) provides **code virtualization**, translating native x86 instructions into a custom virtual instruction set. This technique became the standard for modern high-end protectors like `VMProtect` (see [1.4.1](1.4.1)).

---

## Relationship to Research Datasets

Many intermediate packers are used as benchmarks in the `Scientific Research` [README.md:144-453]() section.

**Dataset Association Diagram:**

```mermaid
graph TD
    D1["PackingData [README.md:487]"] --> P1["FSG"]
    D1 --> P2["PECompact"]
    D1 --> P3["Yoda Crypter"]
    D1 --> P4["NSPack"]
    D1 --> P5["RLPack"]
    
    D2["Dataset of Packed ELF [README.md:469]"] --> P6["BurnEye"]
    D2 --> P7["UPX (Intermediate Versions)"]
```

Sources: [README.md:469-487](), [README.md:604-644]()

---

## Transition to the Modern Era

The intermediate era concluded with the emergence of early virtualization (`x86.Virtualizer`) and complex multi-layered protection (`Yoda Crypter`). These tools laid the groundwork for the post-2010 era of "super-packers" like `Themida` and `VMProtect`. While many of these tools are no longer actively maintained, they remain critical for understanding the evolution of anti-analysis techniques and are still supported by modern detection tools like `DIE` and `Capa` [README.md:658-675]().

Sources: [README.md:602-645](), [README.md:658-675]()

---

