<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · extra page Historical Packers (Before 2000) · fetched 2026-11-16 -->

# Historical Packers (Before 2000)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the packers catalogued in the repository's **Before 2000** era section of the curated list. These tools targeted DOS-era formats (`COM`, `EXE`/MZ) and early Windows formats (Win32 PE). For packers released after 2000, see [Intermediate Packers (2000–2010)]() and [Modern Packers (After 2010)](). For background on executable formats and packing concepts, see [1.1 Executable Packing Concepts]().

---

## Historical Context

The pre-2000 packing era spans roughly three phases:

- **Early DOS era (~1987–1992):** Disk space was expensive and executables needed to fit within tight memory constraints. Tools focused on lossless compression of `COM` and `EXE` (MZ) files. The stub loader became a standard pattern: compressed data + a small decompression routine prepended to the file.
- **Late DOS era (~1992–1996):** Growing software piracy motivated the addition of encryption, anti-debugging tricks, and integrity checks. Tools like `COMProtector`, `CrackStop`, and `ExeGuard` mixed compression with copy protection.
- **Early Win32 era (~1995–2000):** The Portable Executable (PE) format arrived with Windows NT and Windows 95. A new wave of tools — `Neolite`, `PCShrink`, `PE Diminisher`, `PE-Protector`, `WWPack`, `PKlite`, `Morphine` — adapted to PE structure. The aPLib compression library became widely used.

The defining characteristic of this era is **size reduction as the primary goal**, in contrast to the anti-analysis focus of post-2000 tools.

Sources: [README.md:648-709]()

---

## Executable Formats Targeted

The following diagram maps the main target binary formats to the specific packer entries catalogued in this era.

**Diagram: Target Format Coverage**

```mermaid
graph TD
  subgraph "DOS_Formats"
    COM["COM (flat binary)"]
    MZ["EXE / MZ (DOS segmented)"]
    SYS["SYS (device driver)"]
  end
  subgraph "Windows_Formats"
    PE32["PE32 (Win9x/NT)"]
  end

  COM --> aPack["aPack"]
  COM --> C624["624"]
  COM --> ABK["ABK Scrambler"]
  COM --> AEP["AEP"]
  COM --> LGLZ["LGLZ"]
  COM --> TinyProg["TinyProg"]
  COM --> XorCopy["XorCopy"]
  COM --> XORER["XORER"]
  COM --> T_Pack["T-Pack"]
  COM --> CCPro["CC Pro"]
  COM --> XPack["XPack"]
  COM --> TRAP["TRAP"]
  COM --> COMProtector["COMProtector"]

  MZ --> LzExe["LzExe"]
  MZ --> PKlite["PKlite"]
  MZ --> WWPack["WWPack"]
  MZ --> Pro_Pack["Pro-Pack"]
  MZ --> AXE["AXE"]
  MZ --> Crunch["Crunch"]
  MZ --> AINEXE["AINEXE"]
  MZ --> EPack["EPack"]
  MZ --> RERP["RERP"]
  MZ --> RJCrush["RJCrush"]
  MZ --> XPA["XPA"]
  MZ --> Vacuum["Vacuum"]

  SYS --> SysPack["SysPack"]

  PE32 --> Neolite["Neolite"]
  PE32 --> PCShrink["PCShrink"]
  PE32 --> PE_Diminisher["PE Diminisher"]
  PE32 --> PE_Protector["PE-Protector"]
  PE32 --> PEPack["PEPack"]
  PE32 --> PEBundle["PEBundle"]
  PE32 --> Morphine["Morphine"]
  PE32 --> SecuPack["SecuPack"]
  PE32 --> CEXE["CEXE"]
  PE32 --> XE["XE"]
  PE32 --> VGCrypt["VGCrypt"]
```

Sources: [README.md:648-709]()

---

## Classification by Primary Technique

Packers of this era are classified by their dominant operation. While many tools are hybrid, the diagram below associates the tools with their primary functional intent as described in the repository.

**Diagram: Technique-to-Packer Mapping**

```mermaid
graph LR
  subgraph "Compression_Focus"
    LzExe2["LzExe"]
    PKlite2["PKlite"]
    WWPack2["WWPack"]
    aPack2["aPack"]
    LGLZ2["LGLZ"]
    Shrinker2["Shrinker"]
    Neolite2["Neolite"]
    PCShrink2["PCShrink"]
    PE_Dim2["PE Diminisher"]
    TinyProg2["TinyProg"]
    Megalite2["Megalite"]
    PACK2["PACK"]
    Vacuum2["Vacuum"]
    T_Pack2["T-Pack"]
    C624_2["624"]
  end
  subgraph "Encryption_Obfuscation"
    AVPack2["AVPack"]
    COMProtector2["COMProtector"]
    CrackStop2["CrackStop"]
    Crunch2["Crunch"]
    ExeGuard2["ExeGuard"]
    Scorpion2["Scorpion"]
    TRAP2["TRAP"]
    Morphine2["Morphine"]
    VGCrypt2["VGCrypt"]
    JMCryptExe2["JMCryptExe"]
    ABK2["ABK Scrambler"]
    BIN_Lock2["BIN-Lock"]
    BitLok2["BitLok"]
    XorCopy2["XorCopy"]
    XORER2["XORER"]
    PIRIT2["$PIRIT"]
    Gardian2["Gardian Angel"]
  end
  subgraph "Hybrid_Protection"
    WWPack3["WWPack"]
    PE_Protector2["PE-Protector"]
    PEPack2["PEPack"]
    AINEXE2["AINEXE"]
    SecuPack2["SecuPack"]
    FSE2["FSE"]
    AEP2["AEP"]
    Mask2["Mask"]
  end
  subgraph "Bundling_Relocation"
    PEBundle2["PEBundle"]
    RERP2["RERP"]
    RJCrush2["RJCrush"]
    XE2["XE"]
  end
```

Sources: [README.md:648-709]()

---

## Full Catalog

The table below lists all packers from the **Before 2000** section [README.md:648-709]().

| Name | Target Format(s) | Primary Technique | Notable Detail |
|---|---|---|---|
| `32Lite` | Win32 EXE | Compression | For Watcom C/C++ compiled executables |
| `624` | DOS COM | Compression | COM files smaller than 25,000 bytes |
| `ABK Scrambler` | DOS COM | Encryption/Scrambling | Recoded from ABKprot |
| `AEP` | COM, EXE | Encoding + Protection | Addition Encode-Protective |
| `AINEXE` | DOS EXE | Compression | Part of the AIN Archiver suite |
| `aPack` | DOS COM, EXE | Compression | 16-bit real-mode executables |
| `AVPack` | COM, EXE | Encryption | Locks to a single PC; hardware-bound |
| `AXE` | DOS EXE | Compression | General program compression |
| `BIN-Lock` | DOS COM | Scrambling | Anti-reverse-engineering via scrambling |
| `BitLok` | COM, EXE | Protection | COM and EXE file protector |
| `CauseWay Compressor` | DOS EXE | Compression | Targets CauseWay DOS extender executables |
| `CC Pro` | COM, EXE | Compression | Compression utility |
| `CEXE` | Win32 EXE | Compression | Requires WinNT/2000; does not run on Win95/98 |
| `COMProtector` | DOS COM | Encryption + Anti-debug | Random encryption + anti-debugging tricks |
| `CrackStop` | DOS EXE | Protection | Security envelope against crackers |
| `Crunch` | COM, EXE | Encryption | File encryptor |
| `EPack` | DOS COM, EXE | Compression | Works with DOS and Win95 files |
| `ExeGuard` | DOS EXE | Protection + Anti-debug | Free protector; anti-debugging to prevent hacking |
| `EXELOCK 666` | DOS EXE | Protection | Copyright enforcement tool |
| `Fire-Pack` | — | Compression | Minimal documentation |
| `FSE` | COM, EXE | Protection | Final Fantasy Security Envelope; freeware |
| `Gardian Angel` | COM, EXE | Encryption + Anti-debug | Variety of anti-debugging tricks |
| `JMCryptExe` | DOS EXE | Encryption | DOS EXE encrypter |
| `LGLZ` | DOS COM, EXE | Compression | Uses modified LZ77 algorithm |
| `LzExe` | DOS EXE | Compression | One of the earliest DOS EXE compressors |
| `Mask` | DOS COM | Encryption + Anti-debug | Prevents cracking via encryption |
| `Megalite` | DOS EXE | Compression | MS-DOS executable compressor |
| `Mess` | COM, EXE | Protection | Freeware equivalent of HackStop |
| `Morphine` | PE (Win32) | Encryption | PE file encryption; also used in 2000–2010 era tooling |
| `Neolite` | Win32 EXE, DLL | Compression | 32-bit Windows executables and DLLs |
| `PACK` | EXE | Compression | Executable files compressor |
| `Pack-Ice` | — | Compression | Minimal documentation |
| `PCShrink` | Win9x/NT EXE | Compression | Uses the aPLib compression library |
| `PE Diminisher` | Win32 PE | Compression | Simple PE packer using aPLib |
| `PE-Protector` | Win9x/ME PE | Encryption + Protection | Strong protection against reverse engineering |
| `PEBundle` | Win32 PE | Bundling | Physically attaches DLLs to an executable |
| `PEPack` | Win32 PE | Compression | Based on code from PE-SHiELD |
| `PKlite` | DOS, Win EXE | Compression | PKWARE's compressor; widely known and referenced |
| `Pro-Pack` | DOS EXE | Compression | DOS executable compressor |
| `RERP` | EXE | Relocation | ROSE's EXE Relocation Packer |
| `RJCrush` | COM, EXE | Compression | Supports overlay compression |
| `Scorpion` | COM, EXE | Encryption + Protection | File encrypter/protector |
| `SecuPack` | Win32 EXE | Compression | Win32 executable compressor |
| `Shrinker` | DOS, Win16/32 | Compression | Up to 70% compression on 16-bit and 32-bit programs |
| `SPack` | — | Compression | Minimal documentation |
| `$PIRIT` | COM, EXE | Polymorphic Encryption | Polymorphic encryptor |
| `SysPack` | DOS SYS | Compression | Device driver compressor |
| `T-Pack` | DOS COM | Compression | LZ77; optimized for small files (e.g., BBS files) |
| `TinyProg` | COM, EXE | Compression | Combined COM and EXE compressor |
| `TRAP` | COM, EXE | Encryption + Protection | Encrypter and protector |
| `Vacuum` | DOS32 EXE | Compression | Runtime compressor for DOS32 executables |
| `VGCrypt` | Win PE | Encryption | PE crypter for Win95/98/NT |
| `WinLite` | Win EXE | Compression | Similar to PKlite/Diet/WWPack; targets DOS executables via Windows |
| `WWPack` | DOS EXE | Compression + Protection | Compresses relocation tables; optimizes headers; protects from hacking |
| `XE` | Win32 PE | Bundling/Rebuilding | PE32 image file packer and rebuilder |
| `XorCopy` | DOS COM | Encryption | XOR-based COM file encrypter |
| `XORER` | DOS COM | Encryption | XOR-based COM file encrypter |
| `XPA` | DOS EXE | Compression | DOS executable packer |
| `XPack` | COM, EXE, SYS | Compression | Supports EXE, COM, and SYS formats |

Sources: [README.md:648-709]()

---

## Notable Entries

### `LzExe`
One of the earliest and most referenced DOS EXE compressors [README.md:675](). It established the stub-based decompression pattern that most subsequent packers followed: a small decompression routine is prepended to the compressed payload.

### `PKlite`
Published by PKWARE (the authors of PKZIP), `PKlite` was one of the most widely deployed DOS executable compressors of the early 1990s [README.md:688](). It supported both DOS `COM` and `EXE` formats.

### `WWPack`
`WWPack` went beyond compression: it compressed relocation tables, optimized the file header, and included protection against reverse engineering [README.md:704](). This combination foreshadowed the approach taken by post-2000 tools such as `FSG` and `PECompact`.

### `COMProtector`
Specifically targets the DOS `COM` format and adds both random encryption and multiple anti-debugging tricks [README.md:663](). It represents an early instance of layered protection (obfuscation + anti-analysis).

### `$PIRIT`
A polymorphic encryptor for both `COM` and `EXE` formats [README.md:696](). Polymorphism — generating a different decryption stub on each packing run — is a key technique still used in modern malware.

### `Morphine`
Operates on the Win32 PE format [README.md:679](). It was later used as a component in `GHF Protector` [README.md:621]() from the 2000–2010 era. Its PE encryption approach influenced subsequent PE protectors.

### `PCShrink` and `PE Diminisher`
Both tools rely on the **aPLib** compression library [README.md:683-684](), which also appears as a standalone tool in the repository's Tools section [README.md:719](). This library became a standard compression backend for multiple packers.

Sources: [README.md:648-709](), [README.md:621](), [README.md:719]()

---

## Compression Algorithms in Use

The following table summarizes the compression and encoding algorithms that appear across Before 2000 packers.

| Algorithm | Tools Using It | Notes |
|---|---|---|
| LZ77 / LZ-derivative | `LzExe`, `LGLZ`, `T-Pack` | Foundational dictionary compression |
| aPLib | `PCShrink`, `PE Diminisher` | Also used by `NTPacker` in 2000–2010 era |
| XOR | `XorCopy`, `XORER` | Simple symmetric key obfuscation |
| Polymorphic encryption | `$PIRIT`, `COMProtector` | Variable decryption stub on each run |
| Custom/proprietary | `WWPack`, `PKlite`, `Vacuum` | Vendor-specific compression schemes |

Sources: [README.md:648-709](), [README.md:627]()

---

## Evolution into the 2000–2010 Era

**Diagram: Technique Lineage Across Eras**

```mermaid
timeline
  title "Packing Technique Progression"
  section "Before 2000"
    "Stub-based decompression" : "LzExe"
                              : "PKlite"
    "Anti-debugging tricks" : "COMProtector"
                           : "ExeGuard"
    "Polymorphic encryption" : "$PIRIT"
    "PE format support" : "Neolite"
                       : "Morphine"
  section "2000-2010"
    "PE compression mature" : "FSG"
                           : "PECompact"
    "ELF support" : "BurnEye"
                 : "Shiva"
    "Licensing/protection focus" : "ACProtect"
                                 : "EXECryptor"
  section "After 2010"
    "Virtualization" : "Themida"
                    : "VMProtect"
    "Cross-platform" : "UPX"
                    : "MPRESS"
```

Several design patterns from the Before 2000 era persist directly into later tools:
- The **stub-based decompression** pattern is still the basis of modern packers.
- `Morphine` from this era is explicitly referenced as a component engine in `GHF Protector` [README.md:621]().
- The **aPLib library** first used in `PCShrink` appears in `NTPacker` [README.md:627]() from the 2000–2010 era.

Sources: [README.md:602-709](), [README.md:621](), [README.md:627]()

---

## Reference Archives

Three archival collections in the Tools section are particularly relevant to this era:

| Archive | Description | Coverage |
|---|---|---|
| `Defacto2 Packers Archive` | 460 binary and data file packers for MS-DOS and Windows32 [README.md:736]() | 1990s and 2000s |
| `Defacto2 Analyzers Archive` | 60 binary file analysers for MS-DOS and Windows32 [README.md:737]() | 1990s and 2000s |
| `Defacto2 Unpackers Archive` | 152 binary file unpackers for MS-DOS and Windows32 [README.md:738]() | 1990s and 2000s |

Many of the Before 2000 packers link directly to the **Defacto2** archive or the **SAC** (Slovak Antivirus Center) archive as their canonical source.

Sources: [README.md:736-738](), [README.md:648-709]()

---

