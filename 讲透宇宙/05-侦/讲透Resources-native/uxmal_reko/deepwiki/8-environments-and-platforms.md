<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 8 Environments and Platforms · fetched 2026-11-16 -->

# Environments and Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/PowerPC/PowerPcCallingConvention.cs](src/Arch/PowerPC/PowerPcCallingConvention.cs)
- [src/Arch/RiscV/RiscVCallingConvention.cs](src/Arch/RiscV/RiscVCallingConvention.cs)
- [src/Arch/X86/ThisCallConvention.cs](src/Arch/X86/ThisCallConvention.cs)
- [src/Arch/X86/X86CallingConvention.cs](src/Arch/X86/X86CallingConvention.cs)
- [src/Core/Output/BlockDecorator.cs](src/Core/Output/BlockDecorator.cs)
- [src/Core/Output/GlobalDataWriter.cs](src/Core/Output/GlobalDataWriter.cs)
- [src/Core/Platform.cs](src/Core/Platform.cs)
- [src/Core/Serialization/ArgumentDeserializer.cs](src/Core/Serialization/ArgumentDeserializer.cs)
- [src/Core/Serialization/ArgumentSerializer.cs](src/Core/Serialization/ArgumentSerializer.cs)
- [src/Core/Serialization/ISerializedTypeVisitor.cs](src/Core/Serialization/ISerializedTypeVisitor.cs)
- [src/Core/Serialization/ProcedureSerializer.cs](src/Core/Serialization/ProcedureSerializer.cs)
- [src/Core/Serialization/ProjectPersister.cs](src/Core/Serialization/ProjectPersister.cs)
- [src/Core/Serialization/SerializedEnumType.cs](src/Core/Serialization/SerializedEnumType.cs)
- [src/Core/Serialization/SerializedSignature.cs](src/Core/Serialization/SerializedSignature.cs)
- [src/Core/Serialization/SerializedType.cs](src/Core/Serialization/SerializedType.cs)
- [src/Core/Serialization/SerializedTypedef.cs](src/Core/Serialization/SerializedTypedef.cs)
- [src/Core/Services/IFileSystemService.cs](src/Core/Services/IFileSystemService.cs)
- [src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs](src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs)
- [src/Environments/AmigaOS/AmigaOSPlatform.cs](src/Environments/AmigaOS/AmigaOSPlatform.cs)
- [src/Environments/AtariTOS/TOSCallingConvention.cs](src/Environments/AtariTOS/TOSCallingConvention.cs)
- [src/Environments/C64/C64Platform.cs](src/Environments/C64/C64Platform.cs)
- [src/Environments/Cpm/CpmPlatform.cs](src/Environments/Cpm/CpmPlatform.cs)
- [src/Environments/Msdos/MsdosPlatform.cs](src/Environments/Msdos/MsdosPlatform.cs)
- [src/Environments/NeoGeo/PocketRomLoader.cs](src/Environments/NeoGeo/PocketRomLoader.cs)
- [src/Environments/Ps3/Ps3Platform.cs](src/Environments/Ps3/Ps3Platform.cs)
- [src/Environments/RT11/LdaFileLoader.cs](src/Environments/RT11/LdaFileLoader.cs)
- [src/Environments/RT11/Rt11CallingConvention.cs](src/Environments/RT11/Rt11CallingConvention.cs)
- [src/Environments/RT11/SavFileLoader.cs](src/Environments/RT11/SavFileLoader.cs)
- [src/Environments/RiscOS/RiscOSPlatform.cs](src/Environments/RiscOS/RiscOSPlatform.cs)
- [src/Environments/SegaGenesis/RomLoader.cs](src/Environments/SegaGenesis/RomLoader.cs)
- [src/Environments/Snes/SnesParser.cs](src/Environments/Snes/SnesParser.cs)
- [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs](src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs)
- [src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs](src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs](src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs](src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs](src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/TrampolineFinder.cs](src/Environments/SysV/ArchSpecific/TrampolineFinder.cs)
- [src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs](src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs)
- [src/Environments/SysV/GccMangledNameParser.cs](src/Environments/SysV/GccMangledNameParser.cs)
- [src/Environments/SysV/SysVPlatform.cs](src/Environments/SysV/SysVPlatform.cs)
- [src/Environments/SysV/libc.so.inc](src/Environments/SysV/libc.so.inc)
- [src/Environments/SysV/sysvcharacteristics.xml](src/Environments/SysV/sysvcharacteristics.xml)
- [src/Environments/Trs80/Dmk/Sector.cs](src/Environments/Trs80/Dmk/Sector.cs)
- [src/Environments/Trs80/Dmk/Track.cs](src/Environments/Trs80/Dmk/Track.cs)
- [src/Environments/Trs80/DmkLoader.cs](src/Environments/Trs80/DmkLoader.cs)
- [src/Environments/Trs80/Trs80.csproj](src/Environments/Trs80/Trs80.csproj)
- [src/Environments/Windows/BorlandMangledNamedParser.cs](src/Environments/Windows/BorlandMangledNamedParser.cs)
- [src/Environments/Windows/ModuleDefinitionLoader.cs](src/Environments/Windows/ModuleDefinitionLoader.cs)
- [src/Environments/Windows/MsMangledNameParser.cs](src/Environments/Windows/MsMangledNameParser.cs)
- [src/Environments/Windows/SignatureGuesser.cs](src/Environments/Windows/SignatureGuesser.cs)
- [src/Environments/Windows/Win16Platform.cs](src/Environments/Windows/Win16Platform.cs)
- [src/Environments/Windows/Win32MipsPlatform.cs](src/Environments/Windows/Win32MipsPlatform.cs)
- [src/Environments/Windows/Win32Platform.cs](src/Environments/Windows/Win32Platform.cs)
- [src/Environments/Windows/Win32ThumbPlatform.cs](src/Environments/Windows/Win32ThumbPlatform.cs)
- [src/Environments/Windows/Win_x86_64_Platform.cs](src/Environments/Windows/Win_x86_64_Platform.cs)
- [src/Environments/Windows/WineSpecFileLoader.cs](src/Environments/Windows/WineSpecFileLoader.cs)
- [src/Environments/Windows/msvcrt.inc](src/Environments/Windows/msvcrt.inc)
- [src/Environments/Xbox/Xbox/xboxkernel.def](src/Environments/Xbox/Xbox/xboxkernel.def)
- [src/Environments/Xbox/Xbox360/xbox360krnl.def](src/Environments/Xbox/Xbox360/xbox360krnl.def)
- [src/Environments/ZX81/ZX81Environment.cs](src/Environments/ZX81/ZX81Environment.cs)
- [src/Gui/MruList.cs](src/Gui/MruList.cs)
- [src/ImageLoaders/IntelHex/IntelHexLoader.cs](src/ImageLoaders/IntelHex/IntelHexLoader.cs)
- [src/ImageLoaders/IntelHex/IntelHexReader.cs](src/ImageLoaders/IntelHex/IntelHexReader.cs)
- [src/ImageLoaders/Llvm/LLVMPlatform.cs](src/ImageLoaders/Llvm/LLVMPlatform.cs)
- [src/ImageLoaders/TekHex/TekHexLoader.cs](src/ImageLoaders/TekHex/TekHexLoader.cs)
- [src/ImageLoaders/VmsExe/VmsExe.csproj](src/ImageLoaders/VmsExe/VmsExe.csproj)
- [src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs](src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs)
- [src/UnitTests/Core/Output/GlobalDataWriterTests.cs](src/UnitTests/Core/Output/GlobalDataWriterTests.cs)
- [src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs](src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs](src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProjectPersisterTests.cs](src/UnitTests/Core/Serialization/ProjectPersisterTests.cs)
- [src/UnitTests/Core/Serialization/SerializedLibraryTests.cs](src/UnitTests/Core/Serialization/SerializedLibraryTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSequenceTests.cs](src/UnitTests/Core/Serialization/SerializedSequenceTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSignatureTests.cs](src/UnitTests/Core/Serialization/SerializedSignatureTests.cs)
- [src/UnitTests/Environments/RT11/LdaFileLoaderTests.cs](src/UnitTests/Environments/RT11/LdaFileLoaderTests.cs)
- [src/UnitTests/Environments/SysV/GccMangledNameParserTests.cs](src/UnitTests/Environments/SysV/GccMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/BorlandMangledNameParserTests.cs](src/UnitTests/Environments/Windows/BorlandMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs](src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs)
- [src/UnitTests/Environments/Windows/ModuleDefinitionLoaderTests.cs](src/UnitTests/Environments/Windows/ModuleDefinitionLoaderTests.cs)
- [src/UnitTests/Environments/Windows/MsMangledNameParserTests.cs](src/UnitTests/Environments/Windows/MsMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/Win32PlatformTests.cs](src/UnitTests/Environments/Windows/Win32PlatformTests.cs)
- [src/UnitTests/Environments/Windows/WineSpecFileLoaderTests.cs](src/UnitTests/Environments/Windows/WineSpecFileLoaderTests.cs)
- [src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs](src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs)
- [src/UnitTests/Gui/Design/ImageMapSegmentDesignerTests.cs](src/UnitTests/Gui/Design/ImageMapSegmentDesignerTests.cs)
- [src/UnitTests/Mocks/FakePlatform.cs](src/UnitTests/Mocks/FakePlatform.cs)
- [src/UnitTests/TestSerializedTypeRenderer.cs](src/UnitTests/TestSerializedTypeRenderer.cs)
- [subjects/Elf/MIPS/redir/redir.reko/redir_data.c](subjects/Elf/MIPS/redir/redir.reko/redir_data.c)
- [subjects/Elf/MIPS/redir/redir.reko/redir_got.c](subjects/Elf/MIPS/redir/redir.reko/redir_got.c)
- [subjects/Elf/MIPS/redir/redir.reko/redir_rodata.c](subjects/Elf/MIPS/redir/redir.reko/redir_rodata.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.globals.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.globals.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.h](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.h)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.dis](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.dis)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.dis](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.dis)

</details>



A **Platform** in Reko is an abstraction of the operating environment in which a binary program executes. While the `IProcessorArchitecture` defines the instruction set and registers, the `IPlatform` defines how that architecture is utilized by an operating system, including application binary interfaces (ABIs), system call mechanisms, and external library metadata [src/Core/Platform.cs:45-50]().

## The Platform Abstraction

The `Platform` base class provides a unified interface for Reko's analysis engines to query environment-specific details. Key responsibilities include:

*   **Calling Conventions**: Defining how parameters are passed (stack vs. registers) and how the stack is cleaned up [src/Core/Platform.cs:62-69]().
*   **Memory Layout**: Mapping well-known absolute addresses, such as interrupt vectors or BIOS data areas [src/Core/Platform.cs:93-97]().
*   **Register Usage**: Identifying which registers are "trashed" (volatile) or "preserved" (non-volatile) across function calls according to the platform's ABI [src/Core/Platform.cs:116-138]().
*   **System Services**: Resolving system calls (e.g., `int 21h` on MS-DOS or `syscall` on Linux) to named procedures [src/Core/Platform.cs:175-180]().
*   **Name Mangling**: Providing parsers to decode symbol names produced by specific compilers (e.g., MSVC or GCC) [src/Environments/Windows/MsMangledNameParser.cs:1-20]().

### Platform to Code Entity Mapping

The following diagram shows how high-level platform concepts map to specific classes within the Reko codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        OS["Operating System Environment"]
        ABI["Calling Convention / ABI"]
        SysCall["System Services / Syscalls"]
        Metadata["Type Libraries / Headers"]
    end

    subgraph "Code Entity Space"
        IPlatform["IPlatform Interface"]
        BasePlatform["Platform (Base Class)"]
        CC["ICallingConvention"]
        Svc["SystemService"]
        TLib["TypeLibrary"]
    end

    OS --> IPlatform
    IPlatform --> BasePlatform
    ABI --> CC
    SysCall --> Svc
    Metadata --> TLib

    BasePlatform -.->|defines| CC
    BasePlatform -.->|manages| TLib
    TLib -.->|contains| Svc
```
**Sources:** [src/Core/Platform.cs:49-180](), [src/Core/Types/TypeLibrary.cs:1-50](), [src/Environments/SysV/SysVPlatform.cs:40-45]()

---

## Supported Environments

Reko implements several concrete platforms, each tailoring the analysis to a specific OS:

| Platform | Class | Key Characteristics |
| :--- | :--- | :--- |
| **Windows (32-bit)** | `Win32Platform` | Supports `stdcall`, `cdecl`, `fastcall`, and `thiscall`. Uses MSVC keywords [src/Environments/Windows/Win32Platform.cs:40-114](). |
| **Windows (16-bit)** | `Win16Platform` | 16-bit segmented architecture, defaults to `pascal` calling convention [src/Environments/Windows/Win16Platform.cs:38-52](). |
| **System V (ELF)** | `SysVPlatform` | Generic platform for Linux/Unix-like systems. Uses `ArchSpecificFactory` to handle variations across CPU types [src/Environments/SysV/SysVPlatform.cs:40-54](). |
| **MS-DOS** | `MsdosPlatform` | Real-mode environment with heavy reliance on interrupt-based services (e.g., `int 21h`) [src/Environments/Msdos/MsdosPlatform.cs:46-65](). |
| **AmigaOS** | `AmigaOSPlatform` | M68k-based environment using `a6` register as a library base pointer for service calls [src/Environments/AmigaOS/AmigaOSPlatform.cs:48-73](). |

### Environment Implementation Relationships

This diagram illustrates how specific platforms inherit from the base `Platform` class and interact with architecture-specific factories.

```mermaid
graph BT
    subgraph "Platform Implementations"
        Win32["Win32Platform"]
        Win16["Win16Platform"]
        MSDOS["MsdosPlatform"]
        SysV["SysVPlatform"]
        Amiga["AmigaOSPlatform"]
    end

    Win32 --> Platform
    Win16 --> Platform
    MSDOS --> Platform
    SysV --> Platform
    Amiga --> Platform

    subgraph "Factories and Helpers"
        ArchFact["ArchSpecificFactory"]
        CC_X86["X86CallingConvention"]
    end

    SysV -.-> ArchFact
    Win32 -.-> CC_X86
    ArchFact -.-> CC_X86
```
**Sources:** [src/Environments/Windows/Win32Platform.cs:40-41](), [src/Environments/SysV/SysVPlatform.cs:40-41](), [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:32-47]()

---

## Calling Conventions
Calling conventions define how data is passed between procedures. Reko uses the `ICallingConvention` interface to model stack cleanup (caller vs. callee), register allocation, and parameter ordering. For details, see [Calling Conventions](#8.1).

**Sources:** [src/Core/Platform.cs:62-69](), [src/Environments/Windows/Win32Platform.cs:152-194]()

---

## Type Libraries and Metadata
To identify external functions (like `printf` or `WinMain`), Reko uses type libraries stored in `.xml` or `.inc` files. These libraries contain signatures and system call metadata that the `Platform` loads during analysis. For details, see [Type Libraries and Metadata](#8.2).

**Sources:** [src/Core/Platform.cs:167-171](), [src/Environments/SysV/libc.so.inc:1-100](), [src/UnitTests/Core/Serialization/SerializedLibraryTests.cs:71-93]()

---

## Name Mangling
Compilers often encode type information into symbol names (e.g., `?foo@@YAHH@Z`). Reko includes specific parsers to decode these strings:
*   **Microsoft Mangling**: Handled by `MsMangledNameParser` for MSVC binaries [src/Environments/Windows/MsMangledNameParser.cs:1-20]().
*   **GCC/Itanium Mangling**: Handled by `GccMangledNameParser` for ELF binaries [src/Environments/SysV/GccMangledNameParser.cs:1-20]().

**Sources:** [src/Environments/Windows/MsMangledNameParser.cs:1-20](), [src/Environments/SysV/GccMangledNameParser.cs:1-20]()

---

