<!-- source: DeepWiki mcp.deepwiki.com · repo redballoonsecurity/ofrak · page 4 Binary Analysis & Modification · fetched 2026-11-16 -->

# Binary Analysis & Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_patch_maker/CHANGELOG.md](ofrak_patch_maker/CHANGELOG.md)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py)
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py](ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/__init__.py](ofrak_patch_maker/ofrak_patch_maker_test/__init__.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py](ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py](ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py)
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py](ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)
- [ofrak_type/CHANGELOG.md](ofrak_type/CHANGELOG.md)
- [ofrak_type/ofrak_type/architecture.py](ofrak_type/ofrak_type/architecture.py)

</details>



This document explains OFRAK's capabilities for analyzing and modifying binaries. It covers how OFRAK leverages different disassembler backends, provides mechanisms for binary patching, and enables comprehensive binary modification workflows. For information about specific file formats, see [File Formats](#3.3), and for filesystem-related operations, see [Filesystem Abstractions](#3.4).

## Analysis Architecture

OFRAK uses a component-based architecture for binary analysis, integrating with various disassembler backends and providing specialized analyzers for different aspects of binary files.

```mermaid
graph TD
    subgraph "Binary Analysis Architecture"
        direction TB
        BinaryResource["Binary Resource"]
        ResourceTree["Resource Tree"]
        Analyzers["OFRAK Analyzers"]
        DisassemblerService["Disassembler Service"]
        
        BinaryResource --> |"unpack"| ResourceTree
        ResourceTree --> |"analyze"| Analyzers
        Analyzers --> |"use"| DisassemblerService
        
        subgraph "Disassembler Backends"
            direction LR
            Ghidra["Ghidra Backend"]
            Angr["Angr Backend"]
            BinaryNinja["Binary Ninja Backend"]
            Capstone["Capstone Backend"]
        end
        
        DisassemblerService --> Ghidra
        DisassemblerService --> Angr
        DisassemblerService --> BinaryNinja
        DisassemblerService --> Capstone
        
        Ghidra --> AnalysisResults["Analysis Results"]
        Angr --> AnalysisResults
        BinaryNinja --> AnalysisResults
        Capstone --> AnalysisResults
        
        AnalysisResults --> ResourceViews["Resource Views"]
        
        subgraph "Analysis Outputs"
            ComplexBlocks["Complex Blocks"]
            BasicBlocks["Basic Blocks"]
            Instructions["Instructions"]
            Strings["Strings"]
            Functions["Functions"]
        end
        
        ResourceViews --> ComplexBlocks
        ResourceViews --> BasicBlocks
        ResourceViews --> Instructions
        ResourceViews --> Strings
        ResourceViews --> Functions
    end
```

Sources:
- [disassemblers/ofrak_ghidra/CHANGELOG.md:11-20]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:64-69]()
- [ofrak_core/test_ofrak/components/test_string.py:38-57]()

### Disassembler Backends

OFRAK integrates with multiple disassembler backends to provide comprehensive binary analysis capabilities:

| Backend | Description | Features |
|---------|-------------|----------|
| Ghidra | Java-based disassembler from NSA | Full disassembly, decompilation, complex analysis |
| Angr | Python-based binary analysis framework | Symbolic execution, control flow analysis |
| Binary Ninja | Commercial disassembler | Intermediate language, graph view, API |
| Capstone | Lightweight disassembly framework | Fast disassembly, multi-architecture support |

These backends can be loaded into an OFRAK context to enable different analysis capabilities:

```python
import ofrak_ghidra
ofrak.injector.discover(ofrak_ghidra)
ghidra_context = await ofrak.create_ofrak_context()
```

Sources:
- [disassemblers/ofrak_ghidra/CHANGELOG.md:16-19]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:64-69]()

### Resource Views for Analysis

Analysis results are represented as resource views, which provide specialized interfaces for working with different types of binary elements:

```mermaid
flowchart TD
    subgraph "Analysis Resource Views Hierarchy"
        Resource["Resource"]
        
        Resource --> Instruction["Instruction View"]
        Resource --> BasicBlock["Basic Block View"]
        Resource --> ComplexBlock["Complex Block View"]
        Resource --> AsciiString["ASCII String View"]
        Resource --> ELF["ELF View"]
        
        Instruction --- InstructionAttributes["virtual_address\nsize\nmnemonic\noperands\nmode"]
        
        BasicBlock --- BasicBlockAttributes["virtual_address\nsize\ninstructions"]
        
        ComplexBlock --- ComplexBlockAttributes["virtual_address\nsize\nbasic_blocks\nname\nsymbol"]
        
        AsciiString --- AsciiStringAttributes["text"]
        
        ELF --- ELFAttributes["header\nprogram_headers\nsection_headers"]
    end
```

To access these specialized views, OFRAK provides the `view_as` method:

```python
# Example of accessing an ELF view
elf_view = await root_resource.view_as(Elf)
program_header = await elf_view.get_program_headers()

# Example of filtering for a specific resource view
main_complex_block = await root_resource.get_only_descendant_as_view(
    v_type=ComplexBlock,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(ComplexBlock.Symbol, "main"),)
    )
)
```

Sources:
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:153-158]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:172-178]()

### String Analysis

OFRAK provides capabilities for analyzing strings in binaries through the `StringsUnpacker` and `AsciiStringAnalyzer` components:

```mermaid
flowchart TD
    subgraph "String Analysis Process"
        BinaryResource["Binary Resource"]
        StringsUnpacker["StringsUnpacker"]
        StringResources["String Resources"]
        AsciiStringAnalyzer["AsciiStringAnalyzer"]
        AsciiStringView["AsciiString View"]
        
        BinaryResource --> |"run"| StringsUnpacker
        StringsUnpacker --> |"creates"| StringResources
        StringResources --> |"analyze"| AsciiStringAnalyzer
        AsciiStringAnalyzer --> |"produces"| AsciiStringView
    end
```

The `StringsUnpacker` identifies strings in binary data using regular expressions:

```python
# Pattern for strings in non-code regions (at least 2 printable characters)
SHORT_STRING_PATTERN = re.compile(b"([ -~\n\t\r]{2,})\x00")

# Pattern for strings in code regions (at least 8 printable characters)
LONG_STRING_PATTERN = re.compile(b"([ -~\n\t\r]{8,})\x00")
```

Sources:
- [ofrak_core/ofrak/core/strings.py:122-134]()
- [ofrak_core/test_ofrak/components/test_string.py:38-57]()

## Modification Architecture

OFRAK provides several mechanisms for modifying binaries, from direct in-place editing to sophisticated patch creation and application.

```mermaid
flowchart TD
    subgraph "Binary Modification Architecture"
        BinaryResource["Binary Resource"]
        ModificationTargets["Modification Targets"]
        Modifiers["OFRAK Modifiers"]
        ModifiedResource["Modified Resource"]
        
        BinaryResource --> |"identify"| ModificationTargets
        ModificationTargets --> |"apply"| Modifiers
        Modifiers --> |"produce"| ModifiedResource
        
        subgraph "Modification Types"
            InPlaceModification["In-Place Modification"]
            BinaryPatching["Binary Patching"]
            StringPatching["String Patching"]
            FunctionReplacement["Function Replacement"]
        end
        
        Modifiers --> InPlaceModification
        Modifiers --> BinaryPatching
        Modifiers --> StringPatching
        Modifiers --> FunctionReplacement
        
        subgraph "Patch Making System"
            PatchMaker["PatchMaker"]
            ToolchainSystem["Toolchain System"]
            PatchRegionConfig["PatchRegionConfig"]
        end
        
        FunctionReplacement --> PatchMaker
        PatchMaker --> ToolchainSystem
        PatchMaker --> PatchRegionConfig
    end
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker/patch_maker.py]() (inference)
- [ofrak_core/ofrak/core/strings.py:33-46]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()

### In-Place Instruction Rewriting

OFRAK supports direct modification of instructions through the combination of an assembler service and binary patching:

```mermaid
flowchart TD
    subgraph "Instruction Rewriting Process"
        direction TB
        FindInstruction["Find Instruction"]
        AssembleNewInstruction["Assemble New Instruction"]
        PatchBinary["Patch Binary"]
        
        FindInstruction --> AssembleNewInstruction
        AssembleNewInstruction --> PatchBinary
        
        subgraph "Components"
            KeystoneAssembler["KeystoneAssemblerService"]
            BinaryPatchModifier["BinaryPatchModifier"]
        end
        
        AssembleNewInstruction --> |"uses"| KeystoneAssembler
        PatchBinary --> |"uses"| BinaryPatchModifier
    end
```

Example workflow from the tutorial:

1. Find the specific instruction to modify:
```python
ret_instruction = await main_cb.resource.get_only_descendant_as_view(
    v_type=Instruction,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(Instruction.Mnemonic, "ret"),)
    )
)
```

2. Assemble the new instruction:
```python
new_instruction = await assembler_service.assemble(
    assembly=f"jmp {main_cb.virtual_address}",
    vm_addr=ret_instruction.virtual_address,
    program_attributes=program_attributes,
)
```

3. Apply the patch:
```python
await root_resource.run(
    BinaryPatchModifier,
    BinaryPatchConfig(
        offset=range_in_root.start,
        patch_bytes=new_instruction,
    ),
)
```

Sources:
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:218-229]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:257-272]()
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()

### String Patching

OFRAK provides specialized modifiers for patching strings in binaries:

- `StringPatchingModifier`: Patches a string at a specific offset
- `StringFindReplaceModifier`: Finds and replaces all occurrences of a string

```python
# Example of string patching at a specific offset
config = StringPatchingConfig(10, "Oh hello there!", null_terminate=True)
await resource.run(StringPatchingModifier, config)

# Example of find-and-replace
config = StringFindReplaceConfig(
    to_find="me the way",
    replace_with="WHAT!!!",
    null_terminate=True
)
await resource.run(StringFindReplaceModifier, config)
```

Sources:
- [ofrak_core/ofrak/core/strings.py:18-46]()
- [ofrak_core/ofrak/core/strings.py:49-84]()
- [ofrak_core/test_ofrak/components/test_string.py:59-110]()

## Patch Making System

The Patch Making system is a sophisticated component for creating and applying patches to binaries. It sits at the core of OFRAK's binary modification capabilities.

```mermaid
flowchart TD
    subgraph "Patch Making System"
        SourceCode["Source Code"]
        PatchMaker["PatchMaker"]
        BOM["BOM (Bill of Materials)"]
        PatchRegionConfig["PatchRegionConfig"]
        FEM["FEM (Firmware Extension Module)"]
        ModifiedBinary["Modified Binary"]
        
        SourceCode --> |"input to"| PatchMaker
        PatchMaker --> |"creates"| BOM
        BOM --> |"configured by"| PatchRegionConfig
        BOM --> |"combined with"| FEM
        PatchRegionConfig --> |"defines regions for"| FEM
        FEM --> |"applied to"| ModifiedBinary
        
        subgraph "Toolchain System"
            Toolchain["Toolchain"]
            Compiler["Compiler"]
            Assembler["Assembler"]
            Linker["Linker"]
        end
        
        PatchMaker --> |"uses"| Toolchain
        Toolchain --> Compiler
        Toolchain --> Assembler
        Toolchain --> Linker
    end
```

Sources:
- [ofrak_patch_maker/CHANGELOG.md:64-67]()
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:23-84]()
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:87-171]()

### Toolchain System

The Toolchain system provides cross-compilation capabilities for different architectures:

```mermaid
flowchart TD
    subgraph "Toolchain Hierarchy"
        AbstractToolchain["Toolchain (Abstract)"]
        
        AbstractToolchain --> GNUToolchain["Abstract_GNU_Toolchain"]
        AbstractToolchain --> LLVMToolchain["LLVM_Toolchain"]
        
        GNUToolchain --> GNU10["GNU_10_Toolchain"]
        
        GNU10 --> GNUX86_64["GNU_X86_64_LINUX_EABI_10_3_0_Toolchain"]
        GNU10 --> GNUX86_32["GNU_X86_32_LINUX_EABI_10_3_0_Toolchain"]
        GNU10 --> GNUARM["GNU_ARM_NONE_EABI_10_2_1_Toolchain"]
        GNU10 --> GNUAVR["GNU_AVR_5_Toolchain"]
        GNU10 --> GNUSPARC["GNU_BCC_SPARC_Toolchain"]
        
        AbstractToolchain --- ToolchainMethods["preprocess()\ncompile()\nassemble()\nlink()\ngenerate_linker_include_file()"]
    end
```

Each Toolchain implementation provides methods for preprocessing, compiling, assembling, and linking code for a specific architecture. The toolchain is configured through a `ToolchainConfig` object:

```python
tc_config = ToolchainConfig(
    file_format=BinFileType.ELF,
    force_inlines=True,
    relocatable=False,
    no_std_lib=True,
    no_jump_tables=True,
    no_bss_section=True,
    create_map_files=True,
    compiler_optimization_level=CompilerOptimizationLevel.FULL,
    debug_info=True,
)

toolchain = GNU_ARM_NONE_EABI_10_2_1_Toolchain(processor_info, tc_config)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/abstract.py:31-526]()
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu.py:22-379]()
- [ofrak_patch_maker/ofrak_patch_maker/toolchain/gnu_arm.py:9-60]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:120-132]()

### Bill of Materials (BOM)

The Bill of Materials (BOM) represents the compiled source code and associated metadata for a patch:

```python
# Example of creating a BOM
bom = patch_maker.make_bom(
    name="example_1",
    source_list=[source_path],
    object_list=[],
    header_dirs=[source_dir],
)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:125-130]()

### Patch Region Configuration

The `PatchRegionConfig` specifies where patches should be placed in the target binary:

```python
# Example of creating segments for a patch
text_segment = Segment(
    segment_name=".text",
    vm_address=0x6FE173D0,
    offset=0,
    is_entry=False,
    length=0x100,
    access_perms=MemoryPermissions.RX,
)

# Mapping segments to object files
segment_dict = {object_path: (text_segment,)}

# Creating a PatchRegionConfig
patch_region_config = PatchRegionConfig("example_patch", segment_dict)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:60-80]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:144-172]()

### Firmware Extension Module (FEM)

The FEM is the final, executable patch that can be applied to a binary:

```python
# Example of creating a FEM
fem = patch_maker.make_fem([(bom, patch_region_config)], exec_path)
```

Sources:
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:81]()
- [ofrak_patch_maker/ofrak_patch_maker_test/toolchain_c.py:168]()

## Architecture Support

OFRAK supports a wide range of architectures through its flexible toolchain system:

| Architecture | Toolchain Support | Description |
|--------------|------------------|-------------|
| x86 (32-bit) | GNU_X86_32_LINUX_EABI_10_3_0_Toolchain | Intel x86 32-bit architecture |
| x86 (64-bit) | GNU_X86_64_LINUX_EABI_10_3_0_Toolchain | Intel/AMD x86-64 architecture |
| ARM (32-bit) | GNU_ARM_NONE_EABI_10_2_1_Toolchain | 32-bit ARM architecture (including Thumb mode) |
| ARM (64-bit) | Support via ArchInfo | AArch64 architecture |
| AVR | GNU_AVR_5_Toolchain | Atmel AVR microcontroller architecture |
| SPARC | GNU_BCC_SPARC_Toolchain | SPARC RISC architecture |
| MIPS | Support via ArchInfo | MIPS RISC architecture |
| PowerPC | Support via ArchInfo | PowerPC RISC architecture |
| M68K | Support via ArchInfo | Motorola 68000 architecture |

The `ArchInfo` class provides a unified way to specify architecture details:

```python
# Example ARM architecture specification
arm_arch = ArchInfo(
    isa=InstructionSet.ARM,
    sub_isa=SubInstructionSet.ARMv8A,
    bit_width=BitWidth.BIT_32,
    endianness=Endianness.LITTLE_ENDIAN,
    processor=ProcessorType.GENERIC_A9_V7_THUMB,
)
```

Sources:
- [ofrak_type/ofrak_type/architecture.py:10-182]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_x86_toolchain.py:5-55]()
- [ofrak_patch_maker/ofrak_patch_maker_test/test_arm_toolchain.py:36-94]()

## Binary Analysis & Modification Workflow

The typical workflow for analyzing and modifying binaries in OFRAK follows this pattern:

```mermaid
flowchart TD
    subgraph "Binary Analysis & Modification Workflow"
        CreateResource["Create Resource from Binary"]
        Unpack["Unpack Binary"]
        Analyze["Analyze Binary"]
        GetViews["Get Views of Components"]
        Modify["Modify Components"]
        Pack["Pack Binary"]
        Flush["Flush to Disk"]
        
        CreateResource --> Unpack
        Unpack --> Analyze
        Analyze --> GetViews
        GetViews --> Modify
        Modify --> Pack
        Pack --> Flush
    end
```

Example workflow from the tutorials:

```python
async def chase_tail(ofrak_context, input_filename, output_filename):
    # Create resource and unpack
    root_resource = await ofrak_context.create_root_resource_from_file(input_filename)
    await root_resource.unpack_recursively()
    
    # Find components to modify (get views)
    main_cb = await get_main_complex_block(root_resource)
    ret_instruction = await get_complex_block_ret_instruction(main_cb)
    
    # Get necessary information for modification
    program_attributes = await root_resource.analyze(ProgramAttributes)
    
    # Create the modification
    looping_instruction = await get_looping_instruction(
        main_cb, ret_instruction, program_attributes
    )
    
    # Apply the modification
    range_in_root = await ret_instruction.resource.get_data_range_within_root()
    await root_resource.run(
        BinaryPatchModifier,
        BinaryPatchConfig(
            offset=range_in_root.start,
            patch_bytes=looping_instruction,
        ),
    )
    
    # Pack and save the modified binary
    await root_resource.pack()
    await root_resource.flush_data_to_disk(output_filename)
```

Sources:
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351]()
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:136-153]()

The binary analysis and modification capabilities in OFRAK provide a comprehensive framework for working with binaries, from simple in-place instruction rewriting to sophisticated patch creation and application. These capabilities are built on top of the core resource model and component system, which allow for a highly flexible and extensible approach to binary analysis and modification.

---

