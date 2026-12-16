<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 4 Executable File Formats · fetched 2026-11-16 -->

# Executable File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm.rb](metasm.rb)
- [metasm/exe_format/autoexe.rb](metasm/exe_format/autoexe.rb)
- [metasm/exe_format/macho.rb](metasm/exe_format/macho.rb)
- [metasm/exe_format/main.rb](metasm/exe_format/main.rb)
- [metasm/exe_format/shellcode.rb](metasm/exe_format/shellcode.rb)

</details>



The `exe_format/` directory in Metasm provides a unified framework for parsing, decoding, modifying, assembling, and serializing a wide variety of binary executable formats, object files, libraries, and container types. At the heart of this subsystem is the `Metasm::ExeFormat` base class [metasm/exe_format/main.rb:15-23](), which establishes complete decode/encode symmetry. Whether dealing with a raw flat binary blob or a complex multi-architecture container, Metasm treats executable files through consistent abstractions that integrate directly with the CPU architectures, disassembler, and C compiler backends.

For details on specific container implementations and compilation flows, refer to the child pages:
- [PE / COFF / MZ](#4.1)
- [ELF](#4.2)
- [Other Formats](#4.3)
- [Building Executables](#4.4)

---

## ExeFormat Architecture and Dispatch

The `ExeFormat` base class defines standard class methods for loading binary data from files or memory buffers, running decoding passes, compiling embedded or standalone C source code, and exporting finalized byte streams. Concrete subclasses implement specific file format specifications using declarative binary parsing tools like `SerialStruct`.

To facilitate automatic analysis of uncharacterized files, `Metasm::AutoExe` inspects magic bytes and headers via signature registration to dynamically instantiate the correct `ExeFormat` subclass [metasm/exe_format/autoexe.rb:9-36](). Similarly, `LoadedAutoExe` handles memory-mapped process dumps [metasm/exe_format/autoexe.rb:78-84]().

### Diagram: ExeFormat Inheritance and AutoExe Dispatch

```mermaid
graph TD
    AutoExe["AutoExe"] -->|inspects_signature| ExeclassFromSig["AutoExe.execlass_from_signature"]
    ExeclassFromSig -->|"\x7fELF"| ELF["ELF"]
    ExeclassFromSig -->|"MZ + PE"| PE["PE"]
    ExeclassFromSig -->|"feedface/etc"| MachO["MachO"]
    ExeclassFromSig -->|"fallback"| Shellcode["Shellcode"]
    
    ExeFormat["ExeFormat"] <|-- PE
    ExeFormat <|-- ELF
    ExeFormat <|-- MachO
    ExeFormat <|-- Shellcode
    ExeFormat <|-- AutoExe
```
Sources: [metasm/exe_format/main.rb:15-23](), [metasm/exe_format/autoexe.rb:9-84]()

---

## Decode and Encode Symmetry

Metasm treats file formats as bidirectional pipelines. Decoding a binary populates structured ruby objects and internal segment buffers, while encoding translates modified structures and relocated data back into raw binary buffers.

```mermaid
graph LR
    RawFile["VirtualFile.read"] -->|ExeFormat.load| Load["ExeFormat#load"]
    Load -->|decode| InternalStructs["Structured Objects & Sections"]
    InternalStructs -->|Modifications / Assembly| MutableState["Modified AST & Relocations"]
    MutableState -->|encode| EncodedBuffer["EncodedData"]
    EncodedBuffer -->|encode_string| FinalBinary["Binary Stream"]
```
Sources: [metasm/exe_format/main.rb:15-88](), [metasm/exe_format/main.rb:193-206]()

---

## PE / COFF / MZ

The Portable Executable (PE), Common Object File Format (COFF), and MS-DOS (MZ) stub implementations handle Windows binaries and object files. This includes parsing COFF file/section headers, PE optional headers, data directories (imports, exports, resources, thread local storage), relocation tables, and COFF archives (`COFFArchive`). It also provides support for memory-mapped process dumps (`LoadedPE`) and structural hashing (`imphash`/`pehash`).

For comprehensive coverage, see [PE / COFF / MZ](#4.1).

Sources: [metasm.rb:43-44](), [metasm/exe_format/main.rb:22-23]()

---

## ELF

The Executable and Linkable Format subsystem manages ELF headers, program segments, section headers, symbol tables, Global Offset Tables (GOT), Procedure Linkage Tables (PLT), dynamic linking tags, DWARF debug information, and exception frames (`eh_frame`). It also supports fat ELF binaries (`FatELF`) and memory-mapped ELF images (`LoadedELF`), alongside a full encoding and relocation pipeline.

For comprehensive coverage, see [ELF](#4.2).

Sources: [metasm.rb:22-23](), [metasm.rb:44]()

---

## Other Formats

Beyond PE and ELF, Metasm supports a wide spectrum of legacy, embedded, and alternative executable file formats, script bytecodes, and archive containers. This includes Mach-O, a.out, bFLT, XCOFF, Nintendo DS (NDS), GameBoy ROMs, GameCube/Wii DOLs, SWF binaries, ZIP archives, Java class files, Dalvik executables (DEX/DEY), Python compiled bytecode (PYC), WebAssembly (`WasmFile`), and the `AutoExe` format dispatcher.

For comprehensive coverage, see [Other Formats](#4.3).

Sources: [metasm.rb:45-53](), [metasm/exe_format/autoexe.rb:9-64]()

---

## Building Executables

Metasm can generate complete, runnable binary executables directly from assembly source files or standalone C source code. This involves utilizing format-specific assemblers, compilation drivers (`compile_c`), and operating system export tables (such as `WindowsExports` and `GNUExports`) to automatically handle symbol importing and entrypoint generation during auto-import routines.

For comprehensive coverage, see [Building Executables](#4.4).

Sources: [metasm.rb:56-57](), [metasm/exe_format/main.rb:91-128]()

---

