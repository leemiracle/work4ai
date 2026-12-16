<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 8 ROM Loading · fetched 2026-11-16 -->

# ROM Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [docs/img/KirbyAndroid.png](docs/img/KirbyAndroid.png)
- [docs/img/KirbyRobobot.png](docs/img/KirbyRobobot.png)
- [include/crypto/aes_engine.hpp](include/crypto/aes_engine.hpp)
- [include/helpers.hpp](include/helpers.hpp)
- [include/loader/3dsx.hpp](include/loader/3dsx.hpp)
- [include/loader/ncch.hpp](include/loader/ncch.hpp)
- [include/loader/ncsd.hpp](include/loader/ncsd.hpp)
- [readme.md](readme.md)
- [src/core/crypto/aes_engine.cpp](src/core/crypto/aes_engine.cpp)
- [src/core/loader/3dsx.cpp](src/core/loader/3dsx.cpp)
- [src/core/loader/elf.cpp](src/core/loader/elf.cpp)
- [src/core/loader/ncch.cpp](src/core/loader/ncch.cpp)
- [src/core/loader/ncsd.cpp](src/core/loader/ncsd.cpp)

</details>



This document describes the ROM loading system in Panda3DS, which is responsible for parsing various ROM/executable formats, decrypting them if necessary, and mapping their contents into the emulated 3DS memory. This process is a crucial initial step in the emulation pipeline that prepares the environment for execution.

## Supported ROM Formats

Panda3DS supports multiple ROM and executable formats, each with its own loading mechanism:

| Format | File Extensions | Description |
|--------|----------------|-------------|
| NCSD | .3ds, .cci | Nintendo 3DS ROM format containing multiple partitions |
| NCCH | .cxi, .app, .ncch | Nintendo 3DS executable format |
| 3DSX | .3dsx | Homebrew executable format |
| ELF | .elf, .axf | Standard executable format |

Sources: [readme.md:69-73]()

## ROM Loading Flow

### ROM Format Detection and Loading Process

```mermaid
flowchart TD
    subgraph "ROM Loading Process"
        Start["User Input ROM File"] --> CheckFormat{"Determine Format"}
        
        CheckFormat -->|".3ds, .cci"| LoadNCSD["Memory::loadNCSD"]
        CheckFormat -->|".cxi, .app, .ncch"| LoadCXI["Memory::loadCXI"]
        CheckFormat -->|".3dsx"| Load3DSX["Memory::load3DSX"]
        CheckFormat -->|".elf, .axf"| LoadELF["Memory::loadELF"]
        
        LoadNCSD --> ParseNCSD["Parse NCSD Header<br>and Partitions"]
        ParseNCSD --> CheckNCSDEncryption{"Is Encrypted?"}
        
        LoadCXI --> ParseNCCH["Parse NCCH Header"]
        ParseNCCH --> CheckCXIEncryption{"Is Encrypted?"}
        
        CheckNCSDEncryption -->|"Yes"| NeedKeysNCSD{"Have AES Keys?"}
        NeedKeysNCSD -->|"No"| ErrorNoKeys["Error: Missing Keys"]
        NeedKeysNCSD -->|"Yes"| DecryptNCSD["Decrypt with AESEngine"]
        CheckNCSDEncryption -->|"No"| MapCXI["Memory::mapCXI"]
        DecryptNCSD --> MapCXI
        
        CheckCXIEncryption -->|"Yes"| NeedKeysCXI{"Have AES Keys?"}
        NeedKeysCXI -->|"No"| ErrorNoKeys
        NeedKeysCXI -->|"Yes"| DecryptCXI["Decrypt with AESEngine"]
        CheckCXIEncryption -->|"No"| MapCXI
        DecryptCXI --> MapCXI
        
        Load3DSX --> Parse3DSX["Parse 3DSX Header"]
        Parse3DSX --> Map3DSX["Memory::map3DSX"]
        
        LoadELF --> ParseELF["Parse ELF with ELFIO"]
        ParseELF --> MapELF["Map ELF Segments"]
        
        MapCXI --> SetEntryPoint["Set CPU Entry Point"]
        Map3DSX --> SetEntryPoint
        MapELF --> SetEntryPoint
        
        SetEntryPoint --> End["Begin Emulation"]
    end
```

Sources: [src/core/loader/ncsd.cpp:86-157](), [src/core/loader/ncsd.cpp:159-207](), [src/core/loader/3dsx.cpp:234-288](), [src/core/loader/elf.cpp:8-69]()

## Format-Specific Loading Mechanisms

### NCSD Loading (.3ds, .cci)

NCSD files are Nintendo 3DS ROM containers with up to 8 partitions. The loading process:

1. Opens and validates the file by checking for "NCSD" magic at offset 0x100
2. Parses the header to get the media size
3. Reads the partition table at offset 0x120, which contains offsets and lengths for up to 8 partitions
4. For each partition, initializes the corresponding NCCH structure
5. Focuses on partition 0 (the CXI partition), which contains the executable
6. Maps the CXI to memory by calling `mapCXI()`

Sources: [src/core/loader/ncsd.cpp:86-157]()

### NCCH/CXI Loading (.cxi, .app, .ncch)

CXI files are directly loadable NCCH executables. The emulator:

1. Creates a dummy NCSD structure with a single partition
2. Sets up the CXI partition's information
3. Loads the NCCH header and validates it
4. Maps the executable to memory using the same `mapCXI()` function used for NCSD files

Sources: [src/core/loader/ncsd.cpp:159-207]()

### 3DSX Loading (.3dsx)

3DSX is a homebrew executable format. The loading process:

1. Opens and validates the file by checking for "3DSX" magic
2. Reads the 3DSX header to get segment sizes and relocation information
3. Loads code, rodata, and data segments
4. Processes relocations to fix addresses
5. Optionally initializes a PRM (parameter) structure for homebrew applications
6. Maps segments to memory with appropriate permissions

Sources: [src/core/loader/3dsx.cpp:234-288](), [src/core/loader/3dsx.cpp:28-232]()

### ELF Loading (.elf, .axf)

ELF is a standard executable format. The emulator:

1. Uses the ELFIO library to parse the ELF file
2. Iterates through ELF segments
3. Maps each segment to memory with permissions based on ELF flags
4. Sets the region to USA by default (ELF doesn't specify regions)

Sources: [src/core/loader/elf.cpp:8-69]()

## Decryption Process

For encrypted ROMs, Panda3DS uses the `Crypto::AESEngine` class:

```mermaid
flowchart TD
    subgraph "Decryption Process"
        Start["Encrypted NCCH/NCSD"] --> LoadKeys["Load AES Keys<br>from aes_keys.txt"]
        LoadKeys --> CheckKeyType{"Encryption Type?"}
        
        CheckKeyType -->|"Fixed Key"| UseZeroKey["Use Zero Key"]
        CheckKeyType -->|"Normal"| UseKeySlot["Use Normal Keyslot"]
        CheckKeyType -->|"Seed-based"| CheckSeed{"Have Seed?"}
        
        CheckSeed -->|"No"| SeedError["Error: Missing Seed"]
        CheckSeed -->|"Yes"| CalculateSeedKey["Calculate Key<br>from Seed & KeyY"]
        
        UseZeroKey --> DecryptSections["Decrypt Necessary Sections"]
        UseKeySlot --> DecryptSections
        CalculateSeedKey --> DecryptSections
        
        DecryptSections --> DecryptedNCCH["Decrypted NCCH/NCSD"]
    end
```

Key aspects of the decryption process:

1. AES keys are loaded from "aes_keys.txt" in the emulator's sysdata directory
2. For seed-based encryption, seeds are loaded from "seeddb.bin"
3. The NCCH header contains flags indicating encryption type
4. Different sections (ExeFS, RomFS) may use different keys
5. CryptoPP library is used for the actual AES-CTR decryption

Sources: [src/core/loader/ncch.cpp:14-274](), [src/core/crypto/aes_engine.cpp:13-153](), [include/crypto/aes_engine.hpp:15-178]()

## Memory Mapping

After loading and decryption (if needed), the ROM segments must be mapped into the emulated 3DS memory:

```mermaid
flowchart TD
    subgraph "Memory Mapping Process"
        ROM["ROM File Contents"] --> ExtractSections["Extract Code Sections"]
        
        ExtractSections --> TextSeg["Text Segment"]
        ExtractSections --> RodataSeg["Rodata Segment"]
        ExtractSections --> DataSeg["Data Segment"]
        ExtractSections --> BSSSeg["BSS Segment<br>(Initialize to 0)"]
        
        AllocateStack["Allocate Stack"] --> StackMem["Stack Memory"]
        
        TextSeg --> VirtualMap["Map to Virtual Memory"]
        RodataSeg --> VirtualMap
        DataSeg --> VirtualMap
        BSSSeg --> VirtualMap
        StackMem --> VirtualMap
        
        VirtualMap --> SetPermissions["Set Memory Permissions"]
        
        SetPermissions --> TextPerms["Text: Read+Execute"]
        SetPermissions --> RodataPerms["Rodata: Read-only"]
        SetPermissions --> DataPerms["Data: Read+Write"]
        SetPermissions --> BSSPerms["BSS: Read+Write"]
        SetPermissions --> StackPerms["Stack: Read+Write"]
        
        TextPerms --> SetEntryPoint["Set CPU Entry Point<br>to Text Start"]
    end
```

The memory mapping process involves:

1. Extracting code, rodata, data, and BSS sections from the ROM
2. Calculating required memory sizes (aligned to page boundaries)
3. Allocating stack space for the main thread
4. Finding physical address space in FCRAM
5. Copying the ROM segments to that physical space
6. Setting up virtual memory mappings with appropriate permissions:
   - Text segment (code) → Read+Execute
   - Rodata segment (constants) → Read-only
   - Data segment (initialized variables) → Read+Write
   - BSS segment (uninitialized variables) → Read+Write (zeroed)
7. Setting the CPU entry point to the start of the text segment

Sources: [src/core/loader/ncsd.cpp:8-84](), [src/core/loader/3dsx.cpp:28-232](), [src/core/loader/elf.cpp:8-69]()

## Region Detection

During ROM loading, Panda3DS also detects the intended region for the game:

1. For NCCH files, it reads the SMDH (icon) file in the ExeFS
2. It extracts the region lockout information from the SMDH
3. It sets the emulated console region accordingly
4. If no region is detected, it defaults to USA for CXI files

Region detection affects system behavior and service initialization to match the expected environment for the game.

Sources: [src/core/loader/ncch.cpp:276-320](), [src/core/loader/ncsd.cpp:8-84]()

## Encryption Key Management

To load encrypted ROMs, users must provide encryption keys:

1. Create a `sysdata` folder in the emulator's app data directory
2. Add a file called `aes_keys.txt` containing the necessary keys
3. For seed-based encryption, add a `seeddb.bin` file with title seeds
4. The key file format uses lines like `slot0x2CKeyX=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`
5. The generator constant is required in the format `generator=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`

The AESEngine supports various key slots used by the 3DS, including:
- NCCHKey0 (0x2C)
- NCCHKey1 (0x25)
- NCCHKey2 (0x18)
- NCCHKey3 (0x1B)

Sources: [include/crypto/aes_engine.hpp:88-93](), [src/core/crypto/aes_engine.cpp:13-153]()

## CXI Mapping Process

The CXI mapping process (the final stage for commercial games) includes:

1. Extracting text, rodata, data, and BSS segment information
2. Allocating stack for the main thread
3. Calculating memory requirements and finding available FCRAM space
4. Copying ROM segments to FCRAM
5. Setting up virtual memory mappings with appropriate permissions
6. Setting the entrypoint to the start of the text segment
7. Detecting and setting the game's region

Sources: [src/core/loader/ncsd.cpp:8-84]()

---

