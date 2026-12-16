<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Object File Formats · fetched 2026-11-17 -->

# Object File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Compilation.zig](src/Compilation.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)

</details>



## Purpose and Scope

This document describes the object file formats supported by the Zig linker and how they are represented internally. It covers the structure and key components of ELF, Mach-O, COFF/PE, and WebAssembly formats. For information about how symbols are resolved and relocations are applied within these formats, see [Symbol Resolution and Relocation](#2.7.2). For details on debug information generation during linking, see [Debug Information in Linking](#2.7.3).

## Format Abstraction Layer

The Zig linker abstracts different object file formats through a common `link.File` interface that dispatches to format-specific implementations.

```mermaid
graph TB
    linkFile["link.File<br/>(base interface)"]
    
    Elf["link/Elf.zig<br/>ELF Format Handler"]
    MachO["link/MachO.zig<br/>Mach-O Format Handler"]
    Coff["link/Coff.zig<br/>COFF/PE Format Handler"]
    Wasm["link/Wasm.zig<br/>WebAssembly Format Handler"]
    
    linkFile --> Elf
    linkFile --> MachO
    linkFile --> Coff
    linkFile --> Wasm
    
    ElfSections["Sections MultiArrayList<br/>- shdr: elf.Elf64_Shdr<br/>- atom_list<br/>- free_list"]
    ElfSymbols["Symbol Tables<br/>- symtab: ArrayList<br/>- dynsym: DynsymSection<br/>- strtab, dynstrtab"]
    ElfPhdrs["Program Headers<br/>- phdrs: ArrayList<br/>- PT_LOAD, PT_DYNAMIC, etc."]
    
    MachOSegments["segments: ArrayList<br/>macho.segment_command_64"]
    MachOSections["sections: MultiArrayList<br/>Section metadata"]
    MachOSymbols["Symbol Management<br/>- symtab: ArrayList<br/>- strtab: ArrayList<br/>- resolver: SymbolResolver"]
    
    CoffNodes["nodes: MultiArrayList<Node><br/>File structure components"]
    CoffSections["Section Tables<br/>- image_section_table<br/>- pseudo_section_table<br/>- object_section_table"]
    CoffImports["import_table: ImportTable<br/>DLL imports"]
    
    WasmSections["Section Organization<br/>- func_types<br/>- object_functions<br/>- object_globals<br/>- object_tables"]
    WasmSegments["Data Management<br/>- object_data_segments<br/>- object_custom_segments"]
    
    Elf --> ElfSections
    Elf --> ElfSymbols
    Elf --> ElfPhdrs
    
    MachO --> MachOSegments
    MachO --> MachOSections
    MachO --> MachOSymbols
    
    Coff --> CoffNodes
    Coff --> CoffSections
    Coff --> CoffImports
    
    Wasm --> WasmSections
    Wasm --> WasmSegments
```

**Format Selection**

The output format is determined by the target's object format (`target.ofmt`):
- `.elf` → ELF handler
- `.macho` → Mach-O handler  
- `.coff` → COFF/PE handler
- `.wasm` → WebAssembly handler

Sources: [src/link.zig:1-100](), [src/Compilation.zig:1-100](), [src/link/Elf.zig:1-50](), [src/link/MachO.zig:1-50](), [src/link/Coff.zig:1-50](), [src/link/Wasm.zig:1-50]()

## ELF Format (Executable and Linking Format)

### ELF Structure Overview

```mermaid
graph TB
    ElfFile["ELF Binary File"]
    
    Ehdr["ELF Header<br/>elf.Elf64_Ehdr<br/>- e_ident magic<br/>- e_machine<br/>- e_phoff, e_shoff"]
    
    Phdrs["Program Headers<br/>phdrs: ArrayList&lt;Elf64_Phdr&gt;<br/>- PT_LOAD segments<br/>- PT_DYNAMIC<br/>- PT_INTERP<br/>- PT_GNU_EH_FRAME"]
    
    Sections["Section Headers<br/>sections.shdr<br/>- .text code<br/>- .data initialized data<br/>- .bss uninitialized<br/>- .rodata constants"]
    
    SymSections["Symbol Sections<br/>- .symtab main symbols<br/>- .strtab strings<br/>- .dynsym dynamic symbols<br/>- .dynstr dynamic strings"]
    
    RelocSections["Relocation Sections<br/>- .rela.dyn<br/>- .rela.plt<br/>- rela_dyn: ArrayList"]
    
    SpecialSections["Special Sections<br/>- .got GOT entries<br/>- .plt PLT stubs<br/>- .dynamic dynamic info<br/>- .eh_frame exception info"]
    
    ElfFile --> Ehdr
    ElfFile --> Phdrs
    ElfFile --> Sections
    ElfFile --> SymSections
    ElfFile --> RelocSections
    ElfFile --> SpecialSections
```

**ELF Header and Program Headers**

The ELF format uses a two-level addressing scheme:
- **Sections** (`elf.Elf64_Shdr`): Used by linkers, provide detailed layout
- **Segments** (`elf.Elf64_Phdr`): Used by loaders, group sections for runtime

Sources: [src/link/Elf.zig:1-100](), [src/link/Elf.zig:193-280]()

### ELF Section Organization

The linker maintains sections in a `MultiArrayList` structure with parallel arrays:

| Field | Type | Purpose |
|-------|------|---------|
| `shdr` | `elf.Elf64_Shdr` | Section header metadata |
| `atom_list` | Atom list | Linked list of atoms in section |
| `atom_list_2` | Sorted list | Atoms sorted by priority |
| `free_list` | Free list | Available space tracking |
| `thunks` | Thunk list | Range extension thunks |
| `relocs` | Relocation list | Relocations to apply |

**Section Indexes Tracking**

The `section_indexes` structure tracks special sections:

```mermaid
graph LR
    SectionIndexes["section_indexes: SectionIndexes"]
    
    Text[".text<br/>executable code"]
    Data[".data<br/>initialized data"]
    Bss[".bss<br/>zero-initialized"]
    
    Got[".got<br/>Global Offset Table"]
    Plt[".plt<br/>Procedure Linkage Table"]
    Dynamic[".dynamic<br/>dynamic linking info"]
    
    Symtab[".symtab<br/>symbol table"]
    Strtab[".strtab<br/>string table"]
    Shstrtab[".shstrtab<br/>section name strings"]
    
    EhFrame[".eh_frame<br/>exception handling"]
    EhFrameHdr[".eh_frame_hdr<br/>EH index"]
    
    SectionIndexes --> Text
    SectionIndexes --> Data
    SectionIndexes --> Bss
    SectionIndexes --> Got
    SectionIndexes --> Plt
    SectionIndexes --> Dynamic
    SectionIndexes --> Symtab
    SectionIndexes --> Strtab
    SectionIndexes --> Shstrtab
    SectionIndexes --> EhFrame
    SectionIndexes --> EhFrameHdr
```

Sources: [src/link/Elf.zig:105-128](), [src/link/Elf.zig:35-47]()

### ELF Symbol Management

```mermaid
graph TB
    SymbolTables["ELF Symbol Tables"]
    
    Symtab["symtab: ArrayList&lt;Elf64_Sym&gt;<br/>All symbols for linking"]
    Strtab["strtab: ArrayList&lt;u8&gt;<br/>Symbol name strings"]
    
    Dynsym["dynsym: DynsymSection<br/>Dynamic symbols only<br/>- imports<br/>- exports"]
    Dynstrtab["dynstrtab: ArrayList&lt;u8&gt;<br/>Dynamic symbol strings"]
    
    Resolver["resolver: SymbolResolver<br/>Symbol resolution state"]
    
    LocalSyms["Local Symbols<br/>STB_LOCAL<br/>file-scope visibility"]
    GlobalSyms["Global Symbols<br/>STB_GLOBAL<br/>cross-file visibility"]
    WeakSyms["Weak Symbols<br/>STB_WEAK<br/>optional definitions"]
    
    SymbolTables --> Symtab
    SymbolTables --> Strtab
    SymbolTables --> Dynsym
    SymbolTables --> Dynstrtab
    SymbolTables --> Resolver
    
    Symtab --> LocalSyms
    Symtab --> GlobalSyms
    Symtab --> WeakSyms
```

**Symbol Structure**

Each `Symbol` contains [src/link/Elf/Symbol.zig:1-30]():
- `value`: Allocated address
- `name_offset`: Index into string table
- `file_index`: Source file reference
- `ref`: Reference to `Atom` or merge subsection
- `output_section_index`: Target section
- `esym_index`: Index of source `elf.Elf64_Sym`
- `version_index`: Symbol version (for shared libraries)
- `flags`: Import/export/merge flags

Sources: [src/link/Elf.zig:48-87](), [src/link/Elf/Symbol.zig:1-60]()

### ELF Atoms and Memory Layout

**Atom Structure**

An `Atom` represents a contiguous block of code or data [src/link/Elf/Atom.zig:1-40]():

```mermaid
graph LR
    Atom["Atom"]
    
    Fields["Core Fields<br/>- value: i64 address<br/>- size: u64<br/>- alignment<br/>- input_section_index<br/>- output_section_index"]
    
    Links["Linked List<br/>- prev_atom_ref<br/>- next_atom_ref"]
    
    Relocs["Relocations<br/>- relocs_section_index"]
    
    State["State Flags<br/>- alive: bool<br/>- visited: bool"]
    
    Atom --> Fields
    Atom --> Links
    Atom --> Relocs
    Atom --> State
```

**Atom Allocation**

Atoms are allocated in sections with space tracking:
1. Check free list for suitable gap
2. Allocate at end if no gap found
3. Pad to ideal capacity for future growth
4. Track via linked list in section

Sources: [src/link/Elf/Atom.zig:1-160](), [src/link/Elf.zig:485-595]()

### ELF Synthetic Sections

The linker generates several synthetic sections at link time:

```mermaid
graph TB
    Synthetic["Synthetic Sections"]
    
    Got["got: GotSection<br/>Global Offset Table<br/>- entries: ArrayList"]
    Plt["plt: PltSection<br/>Procedure Linkage Table<br/>- lazy binding stubs"]
    PltGot["plt_got: PltGotSection<br/>PLT for GOT entries"]
    
    Dynamic["dynamic: DynamicSection<br/>- DT_NEEDED libraries<br/>- DT_SONAME<br/>- DT_RPATH"]
    
    Hash["hash: HashSection<br/>Symbol hash table<br/>SysV hash algorithm"]
    GnuHash["gnu_hash: GnuHashSection<br/>GNU hash table<br/>Bloom filters"]
    
    Verneed["verneed: VerneedSection<br/>Version requirements"]
    Versym["versym: ArrayList&lt;Versym&gt;<br/>Symbol versions"]
    
    CopyRel["copy_rel: CopyRelSection<br/>Copy relocations"]
    
    Synthetic --> Got
    Synthetic --> Plt
    Synthetic --> PltGot
    Synthetic --> Dynamic
    Synthetic --> Hash
    Synthetic --> GnuHash
    Synthetic --> Verneed
    Synthetic --> Versym
    Synthetic --> CopyRel
```

Sources: [src/link/Elf.zig:60-87](), [src/link/Elf/synthetic_sections.zig:1-100]()

### ELF Object Files

Input object files are parsed and tracked:

```mermaid
graph TB
    Object["Object: Input ELF File"]
    
    Header["header: elf.Elf64_Ehdr<br/>ELF header"]
    Shdrs["shdrs: ArrayList&lt;Shdr&gt;<br/>Section headers"]
    
    Symtab["symtab: ArrayList&lt;Sym&gt;<br/>Symbol table"]
    Strtab["strtab: ArrayList&lt;u8&gt;<br/>String table"]
    
    Atoms["atoms: ArrayList&lt;Atom&gt;<br/>Code/data blocks"]
    AtomIndexes["atoms_indexes<br/>Section to atom mapping"]
    
    Groups["groups: ArrayList&lt;Group&gt;<br/>COMDAT groups"]
    
    MergeSections["input_merge_sections<br/>String/constant merging"]
    
    EhFrame["EH Frame Data<br/>- fdes: ArrayList&lt;Fde&gt;<br/>- cies: ArrayList&lt;Cie&gt;<br/>- eh_frame_data"]
    
    Object --> Header
    Object --> Shdrs
    Object --> Symtab
    Object --> Strtab
    Object --> Atoms
    Object --> AtomIndexes
    Object --> Groups
    Object --> MergeSections
    Object --> EhFrame
```

Sources: [src/link/Elf/Object.zig:1-100](), [src/link/Elf/Object.zig:40-63]()

## Mach-O Format (macOS/iOS)

### Mach-O Structure Overview

```mermaid
graph TB
    MachOFile["Mach-O Binary File"]
    
    Header["Mach-O Header<br/>macho.mach_header_64<br/>- magic: 0xFEEDFACF<br/>- cputype, cpusubtype<br/>- filetype<br/>- ncmds, sizeofcmds"]
    
    LoadCmds["Load Commands<br/>- LC_SEGMENT_64<br/>- LC_SYMTAB<br/>- LC_DYSYMTAB<br/>- LC_DYLD_INFO<br/>- LC_UUID<br/>- LC_CODE_SIGNATURE"]
    
    Segments["Segments<br/>segment_command_64<br/>- __PAGEZERO<br/>- __TEXT<br/>- __DATA<br/>- __LINKEDIT"]
    
    Sections["Sections<br/>Within segments<br/>- __text code<br/>- __data writable data<br/>- __const read-only<br/>- __bss zero-fill"]
    
    Linkedit["__LINKEDIT Data<br/>- Symbol table<br/>- String table<br/>- Indirect symbols<br/>- Relocations<br/>- Code signature"]
    
    MachOFile --> Header
    MachOFile --> LoadCmds
    LoadCmds --> Segments
    Segments --> Sections
    MachOFile --> Linkedit
```

**Segment Organization**

Mach-O uses segments that contain sections:

| Segment | Purpose | Sections |
|---------|---------|----------|
| `__PAGEZERO` | Null page trap | None |
| `__TEXT` | Executable code | `__text`, `__stubs`, `__stub_helper` |
| `__DATA` | Writable data | `__data`, `__bss`, `__got`, `__la_symbol_ptr` |
| `__LINKEDIT` | Link-time data | Symbol tables, relocations |

Sources: [src/link/MachO.zig:1-100](), [src/link/MachO.zig:25-57]()

### Mach-O Load Commands

```mermaid
graph TB
    LoadCommands["Load Commands"]
    
    Symtab["symtab_cmd: LC_SYMTAB<br/>- symoff: symbol table offset<br/>- nsyms: symbol count<br/>- stroff: string table offset<br/>- strsize: string table size"]
    
    Dysymtab["dysymtab_cmd: LC_DYSYMTAB<br/>- ilocalsym, nlocalsym<br/>- iextdefsym, nextdefsym<br/>- iundefsym, nundefsym<br/>- indirectsymoff"]
    
    DyldInfo["dyld_info_cmd: LC_DYLD_INFO<br/>- rebase_off, rebase_size<br/>- bind_off, bind_size<br/>- weak_bind_off<br/>- lazy_bind_off<br/>- export_off"]
    
    Uuid["uuid_cmd: LC_UUID<br/>Build UUID"]
    
    FuncStarts["function_starts_cmd<br/>Function start addresses"]
    
    DataInCode["data_in_code_cmd<br/>Data islands in code"]
    
    CodeSig["codesig_cmd: LC_CODE_SIGNATURE<br/>Code signing data"]
    
    LoadCommands --> Symtab
    LoadCommands --> Dysymtab
    LoadCommands --> DyldInfo
    LoadCommands --> Uuid
    LoadCommands --> FuncStarts
    LoadCommands --> DataInCode
    LoadCommands --> CodeSig
```

Sources: [src/link/MachO.zig:36-42]()

### Mach-O Symbol Management

```mermaid
graph TB
    SymbolMgmt["Mach-O Symbol Management"]
    
    Symtab["symtab: ArrayList&lt;nlist_64&gt;<br/>All symbols<br/>- n_strx: string index<br/>- n_type: symbol type<br/>- n_sect: section index<br/>- n_value: address"]
    
    Strtab["strtab: ArrayList&lt;u8&gt;<br/>Symbol name strings"]
    
    Indsymtab["indsymtab: Indsymtab<br/>Indirect symbol table<br/>Maps stubs to imports"]
    
    Resolver["resolver: SymbolResolver<br/>Symbol resolution"]
    
    LocalSyms["Local Symbols<br/>File-scope"]
    GlobalSyms["Global Symbols<br/>Exported definitions"]
    UndefSyms["Undefined Symbols<br/>External references"]
    
    SymbolMgmt --> Symtab
    SymbolMgmt --> Strtab
    SymbolMgmt --> Indsymtab
    SymbolMgmt --> Resolver
    
    Symtab --> LocalSyms
    Symtab --> GlobalSyms
    Symtab --> UndefSyms
```

**Mach-O Symbol Sections**

The `nlist_64` structure represents each symbol with:
- `n_strx`: Offset into string table
- `n_type`: Type and scope flags (N_UNDF, N_ABS, N_SECT, N_INDR)
- `n_sect`: Section number (1-based)
- `n_desc`: Reference flags
- `n_value`: Symbol value/address

Sources: [src/link/MachO.zig:60-77]()

### Mach-O Synthetic Sections

```mermaid
graph LR
    Synthetic["Mach-O Synthetic Sections"]
    
    Got["got: GotSection<br/>Global Offset Table"]
    Stubs["stubs: StubsSection<br/>Import stubs"]
    StubsHelper["stubs_helper: StubsHelperSection<br/>Stub helper code"]
    
    LaSymPtr["la_symbol_ptr: LaSymbolPtrSection<br/>Lazy symbol pointers"]
    TlvPtr["tlv_ptr: TlvPtrSection<br/>Thread-local pointers"]
    
    ObjcStubs["objc_stubs: ObjcStubsSection<br/>Objective-C stubs"]
    
    Rebase["rebase_section: Rebase<br/>Rebase opcodes"]
    Bind["bind_section: Bind<br/>Binding opcodes"]
    WeakBind["weak_bind_section: WeakBind<br/>Weak binding opcodes"]
    LazyBind["lazy_bind_section: LazyBind<br/>Lazy binding opcodes"]
    
    ExportTrie["export_trie: ExportTrie<br/>Export trie structure"]
    UnwindInfo["unwind_info: UnwindInfo<br/>Compact unwind info"]
    DataInCode["data_in_code: DataInCode<br/>Data regions in code"]
    
    Synthetic --> Got
    Synthetic --> Stubs
    Synthetic --> StubsHelper
    Synthetic --> LaSymPtr
    Synthetic --> TlvPtr
    Synthetic --> ObjcStubs
    Synthetic --> Rebase
    Synthetic --> Bind
    Synthetic --> WeakBind
    Synthetic --> LazyBind
    Synthetic --> ExportTrie
    Synthetic --> UnwindInfo
    Synthetic --> DataInCode
```

Sources: [src/link/MachO.zig:63-77]()

### Mach-O File Types

The linker processes different Mach-O file types:

```mermaid
graph TB
    Files["Input Files"]
    
    ZigObject["zig_object: ZigObject<br/>Compiler-generated"]
    Internal["internal_object: InternalObject<br/>Synthetic symbols"]
    Objects["objects: ArrayList&lt;ObjectFile&gt;<br/>External object files"]
    Dylibs["dylibs: ArrayList&lt;DylibFile&gt;<br/>Dynamic libraries"]
    
    Files --> ZigObject
    Files --> Internal
    Files --> Objects
    Files --> Dylibs
```

Sources: [src/link/MachO.zig:15-23]()

## COFF/PE Format (Windows)

### COFF/PE Structure Overview

```mermaid
graph TB
    PeFile["PE/COFF Binary File"]
    
    MsDosStub["MS-DOS Stub<br/>msdos_stub: 120 bytes<br/>- DOS header<br/>- DOS stub program<br/>- PE header offset"]
    
    Signature["PE Signature<br/>'PE\\0\\0'"]
    
    CoffHeader["COFF Header<br/>coff.CoffHeader<br/>- Machine type<br/>- NumberOfSections<br/>- TimeDateStamp<br/>- PointerToSymbolTable<br/>- NumberOfSymbols"]
    
    OptionalHeader["Optional Header<br/>IMAGE_OPTIONAL_HEADER<br/>- Magic PE32/PE32+<br/>- AddressOfEntryPoint<br/>- ImageBase<br/>- SectionAlignment<br/>- FileAlignment<br/>- Subsystem"]
    
    DataDirs["Data Directories<br/>- Import Table<br/>- Export Table<br/>- Resource Table<br/>- Exception Table<br/>- Certificate Table<br/>- Base Relocation<br/>- Debug Directory<br/>- TLS Table<br/>- Load Config"]
    
    SectionTable["Section Table<br/>IMAGE_SECTION_HEADER[]<br/>- .text<br/>- .data<br/>- .rdata<br/>- .idata<br/>- .pdata"]
    
    ImportTable["Import Table<br/>import_table: ImportTable<br/>DLL dependencies"]
    
    PeFile --> MsDosStub
    PeFile --> Signature
    PeFile --> CoffHeader
    PeFile --> OptionalHeader
    OptionalHeader --> DataDirs
    PeFile --> SectionTable
    PeFile --> ImportTable
```

**PE Sections**

Standard PE sections:

| Section | Purpose | Characteristics |
|---------|---------|-----------------|
| `.text` | Executable code | CODE, EXECUTE, READ |
| `.data` | Initialized data | INITIALIZED_DATA, READ, WRITE |
| `.rdata` | Read-only data | INITIALIZED_DATA, READ |
| `.idata` | Import data | INITIALIZED_DATA, READ, WRITE |
| `.tls$` | Thread-local storage | INITIALIZED_DATA, READ, WRITE |

Sources: [src/link/Coff.zig:38-98](), [src/link/Coff.zig:275-311]()

### COFF Node Structure

The COFF linker uses a node-based layout system:

```mermaid
graph TB
    Nodes["nodes: MultiArrayList&lt;Node&gt;"]
    
    FileNode["file: File root node"]
    HeaderNode["header: PE headers"]
    SignatureNode["signature: PE signature"]
    CoffHeaderNode["coff_header: COFF header"]
    OptHeaderNode["optional_header: Optional header"]
    DataDirsNode["data_directories: Data directories"]
    SectionTableNode["section_table: Section headers"]
    
    ImageSections["image_section nodes<br/>Output sections"]
    
    ImportNodes["Import Nodes<br/>- import_directory_table<br/>- import_lookup_table<br/>- import_address_table<br/>- import_hint_name_table"]
    
    PseudoSections["pseudo_section nodes<br/>Compiler-generated sections"]
    ObjectSections["object_section nodes<br/>Input file sections"]
    
    SymbolNodes["Symbol Nodes<br/>- global<br/>- nav<br/>- uav<br/>- lazy_code<br/>- lazy_const_data"]
    
    Nodes --> FileNode
    Nodes --> HeaderNode
    Nodes --> SignatureNode
    Nodes --> CoffHeaderNode
    Nodes --> OptHeaderNode
    Nodes --> DataDirsNode
    Nodes --> SectionTableNode
    Nodes --> ImageSections
    Nodes --> ImportNodes
    Nodes --> PseudoSections
    Nodes --> ObjectSections
    Nodes --> SymbolNodes
```

Sources: [src/link/Coff.zig:99-235]()

### COFF Symbol Tables

```mermaid
graph TB
    SymbolMgmt["COFF Symbol Management"]
    
    SymbolTable["symbol_table: ArrayList&lt;Symbol&gt;<br/>All symbols"]
    Strings["String Management<br/>- strings: HashMap<br/>- string_bytes: ArrayList"]
    
    ImageSections["image_section_table<br/>Output section symbols"]
    PseudoSections["pseudo_section_table<br/>Pseudo section symbols"]
    ObjectSections["object_section_table<br/>Input section symbols"]
    
    Globals["globals: AutoArrayHashMap<br/>GlobalName → Symbol.Index"]
    
    Navs["navs: AutoArrayHashMap<br/>Nav.Index → Symbol.Index"]
    Uavs["uavs: AutoArrayHashMap<br/>Uav.Index → Symbol.Index"]
    Lazy["lazy: EnumArray<br/>Lazy symbol maps"]
    
    SymbolMgmt --> SymbolTable
    SymbolMgmt --> Strings
    SymbolMgmt --> ImageSections
    SymbolMgmt --> PseudoSections
    SymbolMgmt --> ObjectSections
    SymbolMgmt --> Globals
    SymbolMgmt --> Navs
    SymbolMgmt --> Uavs
    SymbolMgmt --> Lazy
```

**Symbol Structure**

Each `Symbol` [src/link/Coff.zig:315-333]() contains:
- `ni`: Node index in mapped file
- `rva`: Relative virtual address
- `size`: Symbol size
- `loc_relocs`: Relocations within this symbol
- `target_relocs`: Relocations targeting this symbol
- `section_number`: Output section
- `type`: Symbol type
- `storage_class`: Visibility

Sources: [src/link/Coff.zig:1-50](), [src/link/Coff.zig:315-400]()

### COFF Import Table

```mermaid
graph LR
    ImportTable["import_table: ImportTable"]
    
    Entry["Entry per DLL<br/>- import_lookup_table_ni<br/>- import_address_table_si<br/>- import_hint_name_table_ni<br/>- len: entry count<br/>- hint_name_len"]
    
    ILT["Import Lookup Table<br/>IMAGE_THUNK_DATA[]<br/>Hint/name or ordinal"]
    
    IAT["Import Address Table<br/>IMAGE_THUNK_DATA[]<br/>Filled by loader"]
    
    HintName["Hint/Name Table<br/>IMAGE_IMPORT_BY_NAME[]<br/>- Hint: u16<br/>- Name: string"]
    
    ImportTable --> Entry
    Entry --> ILT
    Entry --> IAT
    Entry --> HintName
```

The import table supports DLL imports:
- Entries are indexed by DLL name via `Adapter` hash
- Each entry tracks lookup table, address table, and hint/name table
- Import Address Table is patched by Windows loader at runtime

Sources: [src/link/Coff.zig:237-273]()

## WebAssembly Format

### WebAssembly Binary Structure

```mermaid
graph TB
    WasmFile["WebAssembly Module"]
    
    Magic["Magic Header<br/>0x00 'asm' 0x01 0x00 0x00 0x00"]
    
    TypeSection["Type Section<br/>func_types: AutoArrayHashMap<br/>Function signatures"]
    
    ImportSection["Import Section<br/>- function_imports<br/>- global_imports<br/>- table_imports<br/>- memory_imports"]
    
    FunctionSection["Function Section<br/>- object_functions<br/>- functions list"]
    
    TableSection["Table Section<br/>- object_tables<br/>Function reference tables"]
    
    MemorySection["Memory Section<br/>- object_memories<br/>- memories: wasm.Memory"]
    
    GlobalSection["Global Section<br/>- object_globals<br/>- globals list"]
    
    ExportSection["Export Section<br/>- function_exports<br/>- global_exports"]
    
    CodeSection["Code Section<br/>- mir_instructions<br/>- mir_extra<br/>- mir_locals"]
    
    DataSection["Data Section<br/>- object_data_segments<br/>- object_datas"]
    
    CustomSections["Custom Sections<br/>- object_custom_segments<br/>- 'name' section<br/>- 'producers' section<br/>- 'target_features'"]
    
    WasmFile --> Magic
    WasmFile --> TypeSection
    WasmFile --> ImportSection
    WasmFile --> FunctionSection
    WasmFile --> TableSection
    WasmFile --> MemorySection
    WasmFile --> GlobalSection
    WasmFile --> ExportSection
    WasmFile --> CodeSection
    WasmFile --> DataSection
    WasmFile --> CustomSections
```

Sources: [src/link/Wasm.zig:1-100]()

### WebAssembly Type System

```mermaid
graph TB
    Types["WebAssembly Types"]
    
    FuncTypes["func_types: AutoArrayHashMap<br/>FunctionType → void<br/>Deduped signatures"]
    
    FuncType["FunctionType<br/>- params: []Valtype<br/>- returns: []Valtype"]
    
    Valtypes["Valtype Enum<br/>- i32, i64<br/>- f32, f64<br/>- v128<br/>- funcref, externref"]
    
    Types --> FuncTypes
    FuncTypes --> FuncType
    FuncType --> Valtypes
```

**Function Organization**

Functions are organized in stages:

| Category | Data Structure | Purpose |
|----------|---------------|---------|
| Type signatures | `func_types` | Deduplicated function types |
| Imports | `object_function_imports` | External function declarations |
| Definitions | `object_functions` | Defined functions from objects |
| Zig functions | `navs_exe` / `navs_obj` | Compiler-generated functions |
| Function table | `zcu_indirect_function_set` | Address-taken functions |

Sources: [src/link/Wasm.zig:82-90](), [src/link/Wasm.zig:174-198]()

### WebAssembly Data Layout

```mermaid
graph TB
    DataLayout["WebAssembly Data Layout"]
    
    DataSegments["object_data_segments<br/>ArrayList&lt;ObjectDataSegment&gt;<br/>Logical segments"]
    
    DataSymbols["object_datas<br/>ArrayList&lt;ObjectData&gt;<br/>Individual data symbols"]
    
    DataImports["object_data_imports<br/>AutoArrayHashMap<br/>External data references"]
    
    CustomSegments["object_custom_segments<br/>AutoArrayHashMap<br/>Non-standard sections"]
    
    Memory["memories: wasm.Memory<br/>- limits.min<br/>- limits.max<br/>- flags.is_shared"]
    
    DataLayout --> DataSegments
    DataLayout --> DataSymbols
    DataLayout --> DataImports
    DataLayout --> DataSegments
    DataLayout --> CustomSegments
    DataLayout --> Memory
```

**Data Segment Types**

Data segments can be:
- **Active**: Placed at fixed offset during instantiation
- **Passive**: Copied via `memory.init` instruction (requires `--passive-init`)

Sources: [src/link/Wasm.zig:111-124]()

### WebAssembly Relocations

```mermaid
graph LR
    Relocations["WebAssembly Relocations"]
    
    ObjectRelocs["object_relocations<br/>MultiArrayList&lt;ObjectRelocation&gt;<br/>Relocations from objects"]
    
    RelocTable["object_relocations_table<br/>ObjectSectionIndex → Slice<br/>Per-section relocation ranges"]
    
    OutRelocs["out_relocs<br/>MultiArrayList&lt;OutReloc&gt;<br/>Object file output relocs"]
    
    Fixups["Fixup Lists<br/>- uav_fixups: UavFixup[]<br/>- nav_fixups: NavFixup[]<br/>- func_table_fixups"]
    
    Relocations --> ObjectRelocs
    Relocations --> RelocTable
    Relocations --> OutRelocs
    Relocations --> Fixups
```

**Relocation Types**

WebAssembly supports several relocation types:
- `R_WASM_FUNCTION_INDEX_LEB`: Function index
- `R_WASM_TABLE_INDEX_SLEB`: Table index
- `R_WASM_GLOBAL_INDEX_LEB`: Global variable index
- `R_WASM_MEMORY_ADDR_*`: Memory addresses (various encodings)
- `R_WASM_TYPE_INDEX_LEB`: Type signature index

Sources: [src/link/Wasm.zig:106-150]()

### WebAssembly Symbol Tables

For object file output, the linker maintains:

```mermaid
graph TB
    SymbolOutput["WebAssembly Symbol Output"]
    
    SymbolTable["symbol_table: AutoArrayHashMap<br/>String → void<br/>Symbols to emit"]
    
    Navs["navs_obj: AutoArrayHashMap<br/>Nav.Index → ZcuDataObj"]
    Uavs["uavs_obj: AutoArrayHashMap<br/>Uav.Index → ZcuDataObj"]
    
    Imports["imports: AutoArrayHashMap<br/>Nav.Index → void<br/>External symbols"]
    
    Exports["Export Tables<br/>- nav_exports<br/>- uav_exports"]
    
    SymbolOutput --> SymbolTable
    SymbolOutput --> Navs
    SymbolOutput --> Uavs
    SymbolOutput --> Imports
    SymbolOutput --> Exports
```

Sources: [src/link/Wasm.zig:151-194]()

## Format-Specific Features

### Position Independent Code (PIC)

Different formats handle PIC differently:

| Format | PIC Mechanism | Key Structures |
|--------|---------------|----------------|
| ELF | GOT + PLT | `.got`, `.plt`, `.rela.dyn`, `.rela.plt` |
| Mach-O | GOT + stubs | `__got`, `__stubs`, `__la_symbol_ptr` |
| COFF | Import tables | `.idata`, Import Address Table |
| Wasm | Function table | Indirect calls via `call_indirect` |

Sources: [src/link/Elf.zig:65-80](), [src/link/MachO.zig:64-70]()

### Thread-Local Storage (TLS)

```mermaid
graph LR
    TlsFormat["Thread-Local Storage"]
    
    ElfTls["ELF TLS<br/>- .tdata section<br/>- .tbss section<br/>- R_*_TLS_* relocs<br/>- __tls_get_addr calls"]
    
    MachOTls["Mach-O TLS<br/>- __thread_data<br/>- __thread_bss<br/>- __thread_vars<br/>- tlv_ptr section"]
    
    CoffTls["COFF TLS<br/>- .tls$ sections<br/>- TLS Directory<br/>- TLS callbacks"]
    
    WasmTls["Wasm TLS<br/>- __tls_base global<br/>- __tls_size constant<br/>- Manual threading"]
    
    TlsFormat --> ElfTls
    TlsFormat --> MachOTls
    TlsFormat --> CoffTls
    TlsFormat --> WasmTls
```

Sources: [src/link/Elf/ZigObject.zig:38-40](), [src/link/Wasm.zig:271-277]()

### Debug Information Sections

Each format stores debug info differently:

**ELF**: Separate DWARF sections
- `.debug_info`, `.debug_abbrev`, `.debug_line`, `.debug_str`
- `.debug_aranges`, `.debug_rnglists`, `.debug_loclists`
- `.eh_frame` for exception handling

**Mach-O**: dSYM bundles
- `d_sym: ?DebugSymbols` separate bundle
- DWARF sections in dSYM file
- `.debug_*` sections in relocatable objects

**COFF**: CodeView format
- `.debug$S` symbol information
- `.debug$T` type information  
- PDB file for full debug info

**WebAssembly**: DWARF in custom sections
- `dwarf: ?Dwarf` structure
- Custom sections with debug data
- Name section for symbol names

Sources: [src/link/Elf/ZigObject.zig:91-168](), [src/link/MachO.zig:9-10](), [src/link/Dwarf.zig:1-50]()

---

