<!-- source: DeepWiki mcp.deepwiki.com · repo redballoonsecurity/ofrak · page 2 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disassemblers/ofrak_ghidra/CHANGELOG.md](disassemblers/ofrak_ghidra/CHANGELOG.md)
- [docs/README.md](docs/README.md)
- [docs/environment-setup.md](docs/environment-setup.md)
- [docs/getting-started.md](docs/getting-started.md)
- [ofrak_core/ofrak/core/strings.py](ofrak_core/ofrak/core/strings.py)
- [ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib](ofrak_core/test_ofrak/components/assets/elf/libc_elf_dyn_lib)
- [ofrak_core/test_ofrak/components/test_string.py](ofrak_core/test_ofrak/components/test_string.py)
- [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb](ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb)
- [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb](ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb)

</details>



This guide provides practical information for users who want to work with OFRAK, a powerful binary analysis and modification framework. It covers the basics of OFRAK's workflow, components, and common usage patterns. For installation instructions, see [Installation](#2.1), for CLI usage, see [Command Line Interface](#2.2), for using the GUI, see [GUI](#2.3), and for a step-by-step tutorial, see [Tutorial](#2.4).

## OFRAK Workflow

OFRAK uses a straightforward workflow for analyzing and modifying binaries:

```mermaid
flowchart LR
    subgraph "OFRAK Workflow"
        direction LR
        A["Create Resource"] --> B["Unpack"]
        B --> C["Analyze"]
        C --> D["Modify"]
        D --> E["Pack"]
        E --> F["Export"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:144-147](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:321-330]()

1. **Create Resource**: Create an OFRAK resource from a source, typically a file on disk
2. **Unpack**: Decompose the resource into its constituent parts (using identifiers and unpackers)
3. **Analyze**: Extract information from resources (using analyzers)
4. **Modify**: Make changes to resources (using modifiers)
5. **Pack**: Reconstruct the resource from its modified children (using packers)
6. **Export**: Save the modified resource, typically to a file on disk

This workflow is flexible - you can skip steps or repeat them as needed for your specific use case.

## Core Concepts

### The Component System

OFRAK uses a component-based architecture to process resources. Each component has a specific role in the workflow:

```mermaid
classDiagram
    class "Component" {
        id: bytes
        targets: Tuple[Type[ResourceTag]]
        run(resource, config)
    }
    
    "Component" <|-- "Identifier"
    "Component" <|-- "Unpacker" 
    "Component" <|-- "Analyzer"
    "Component" <|-- "Modifier"
    "Component" <|-- "Packer"
    
    class "Identifier" {
        identify(resource, config) -> List[ResourceTag]
    }
    
    class "Unpacker" {
        unpack(resource, config)
    }
    
    class "Analyzer" {
        analyze(resource, config) -> ResourceAttributes
    }
    
    class "Modifier" {
        modify(resource, config)
    }
    
    class "Packer" {
        pack(resource, config)
    }
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:137-147]()

- **Identifiers**: Determine what type of data a resource contains
- **Unpackers**: Extract child resources from a parent resource
- **Analyzers**: Extract metadata and attributes from resources
- **Modifiers**: Change resource data or attributes
- **Packers**: Reconstruct a resource from its children

Components are executed automatically based on the resource's tags and the requested operation, or they can be manually run on specific resources.

### The Resource System

Resources are the fundamental data structures in OFRAK. They form a hierarchical tree representing the unpacked binary:

```mermaid
flowchart TD
    subgraph "Resource Hierarchy Example"
        Root["Root Resource (Binary File)"] --> ELF["ELF Resource"]
        ELF --> Header["ELF Header"]
        ELF --> ProgramHeaders["Program Headers"]
        ELF --> SectionHeaders["Section Headers"]
        ELF --> Sections["Sections"]
        Sections --> TextSection[".text Section (Code)"]
        Sections --> DataSection[".data Section"]
        TextSection --> Functions["Functions"]
        Functions --> Main["main() Function"]
        Main --> BasicBlocks["Basic Blocks"]
        BasicBlocks --> Instructions["Instructions"]
        DataSection --> Strings["Strings"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:169-173](), [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:66-83]()

Resources have:
- **Binary data**: The actual bytes of the resource
- **Tags**: Mark what type of data the resource represents
- **Attributes**: Metadata about the resource
- **Children**: Nested resources that were unpacked from this resource

### Resource Views

Resource views provide type-specific functionality for resources. They act as an interface to perform operations specific to a certain type of resource:

```mermaid
flowchart LR
    subgraph "Resource View System"
        Resource["Resource"] -- "view_as(Elf)" --> ElfView["Elf View"]
        Resource -- "view_as(ComplexBlock)" --> ComplexBlockView["ComplexBlock View"]
        Resource -- "view_as(AsciiString)" --> StringView["AsciiString View"]
        
        ElfView -. "get_header()" .-> ElfHeader["ELF Header Data"]
        ElfView -. "get_program_headers()" .-> ProgramHeaders["Program Headers Data"]
        ComplexBlockView -. "Symbol" .-> FunctionName["Function Name"]
        StringView -. "Text" .-> StringText["String Text"]
        
        ElfView -- "resource" --> Resource
        ComplexBlockView -- "resource" --> Resource
        StringView -- "resource" --> Resource
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:135-167]()

To use a resource view:
1. Call `view_as(ViewType)` on a resource
2. Call type-specific methods on the view
3. Access the underlying resource via the `resource` attribute

## Common Tasks

### Unpacking a Binary

```python
# Create OFRAK context
ofrak = OFRAK()
context = await ofrak.create_ofrak_context()

# Create root resource from file
root_resource = await context.create_root_resource_from_file("binary_file")

# Unpack recursively
unpack_result = await root_resource.unpack_recursively()
```

Sources: [ofrak_tutorial/notebooks_with_outputs/2_ofrak_internals.ipynb:42-67]()

### Navigating the Resource Tree

```python
# Get all direct children
children = await resource.get_children()

# Get all descendants
descendants = await resource.get_descendants()

# Filter resources by tag
elf_sections = await resource.get_descendants(
    r_filter=ResourceFilter.with_tags(ElfSection)
)

# Get a specific resource by attribute
main_function = await root_resource.get_only_descendant_as_view(
    v_type=ComplexBlock,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(ComplexBlock.Symbol, "main"),)
    ),
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:172-182]()

### Modifying Strings

OFRAK provides several ways to modify strings in binaries:

#### String Patching

```python
from ofrak.core.strings import StringPatchingModifier, StringPatchingConfig

# Patch a string at a specific offset
await resource.run(
    StringPatchingModifier,
    StringPatchingConfig(offset=0x1000, string="New string", null_terminate=True)
)
```

#### Find and Replace

```python
from ofrak.core.strings import StringFindReplaceModifier, StringFindReplaceConfig

# Find and replace all instances of a string
await resource.run(
    StringFindReplaceModifier,
    StringFindReplaceConfig(
        to_find="Original string",
        replace_with="New string",
        null_terminate=True,
        allow_overflow=False
    )
)
```

Sources: [ofrak_core/ofrak/core/strings.py:18-84](), [ofrak_core/test_ofrak/components/test_string.py:59-116]()

### Modifying Binary Data

For direct binary patching:

```python
from ofrak.core.binary import BinaryPatchModifier, BinaryPatchConfig

# Apply a binary patch at a specific offset
await resource.run(
    BinaryPatchModifier,
    BinaryPatchConfig(
        offset=0x1000,
        patch_bytes=b"\x90\x90\x90"  # NOP instructions
    )
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:302-330]()

### Modifying Code

To modify code, you typically:
1. Identify the code resource (function, basic block, or instruction)
2. Use assembler service to generate new code bytes
3. Replace the existing code with the new code

```python
# Get a specific instruction
ret_instruction = await main_cb.resource.get_only_descendant_as_view(
    v_type=Instruction,
    r_filter=ResourceFilter(
        attribute_filters=(ResourceAttributeValueFilter(Instruction.Mnemonic, "ret"),)
    )
)

# Assemble a new instruction
program_attributes = await root_resource.analyze(ProgramAttributes)
assembler_service = KeystoneAssemblerService()
new_instruction_bytes = await assembler_service.assemble(
    assembly="jmp 0x1000",
    vm_addr=ret_instruction.virtual_address,
    program_attributes=program_attributes
)

# Replace the instruction
range_in_root = await ret_instruction.resource.get_data_range_within_root()
await root_resource.run(
    BinaryPatchModifier,
    BinaryPatchConfig(
        offset=range_in_root.start,
        patch_bytes=new_instruction_bytes
    )
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:216-339]()

### Modifying ELF Files

To modify ELF-specific structures:

```python
# Get the ELF view
elf_view = await root_resource.view_as(Elf)

# Get program headers
program_headers = await elf_view.get_program_headers()

# Modify a program header
await program_header.resource.run(
    ElfProgramHeaderModifier,
    ElfProgramHeaderModifierConfig(p_flags=new_flags)
)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:303-313]()

### Packing and Saving

After making modifications, pack the resource and save it to disk:

```python
# Pack the resource
await root_resource.pack()

# Flush to disk
await root_resource.flush_data_to_disk("output_file")
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:347-348]()

## Using OFRAK with Different Backends

OFRAK can use various disassembler backends for binary analysis:

```mermaid
flowchart LR
    subgraph "OFRAK Disassembler Backends"
        OFRAK["OFRAK Core"] --> Ghidra["Ghidra Backend"]
        OFRAK --> Angr["Angr Backend"]
        OFRAK --> BinaryNinja["Binary Ninja Backend"]
        OFRAK --> Capstone["Capstone Backend"]
        
        Ghidra --> GhidraAnalyzer["GhidraAnalysisIdentifier"]
        Ghidra --> ComplexBlockUnpacker["ComplexBlockUnpacker"]
        Ghidra --> BasicBlockUnpacker["GhidraBasicBlockUnpacker"]
        
        Angr --> AngrAnalyzer["AngrAnalysisIdentifier"]
        BinaryNinja --> BNAnalyzer["BinaryNinjaAnalysisIdentifier"]
        Capstone --> CapstoneDisassembler["CapstoneDisassembler"]
    end
```

Sources: [ofrak_tutorial/notebooks_with_outputs/4_simple_code_modification.ipynb:65-67](), [disassemblers/ofrak_ghidra/CHANGELOG.md:12-13]()

To use a specific backend:

```python
# For Ghidra
import ofrak_ghidra
ofrak.injector.discover(ofrak_ghidra)

# For Angr
import ofrak_angr
ofrak.injector.discover(ofrak_angr)

# For Capstone (often used alongside other backends)
import ofrak_capstone
ofrak.injector.discover(ofrak_capstone)
```

Each backend has different capabilities and performance characteristics. Ghidra provides the most comprehensive analysis but is slower, while Capstone is fast but provides less contextual information.

## Complete Example

Here's a complete example of a typical OFRAK workflow that modifies a binary to make an executable region non-executable:

```python
async def make_elf_load_header_noexec(ofrak_context, input_filename, output_filename):
    # Create resource from file
    root_resource = await ofrak_context.create_root_resource_from_file(input_filename)
    
    # Unpack the resource
    await root_resource.unpack_recursively()
    
    # Get ELF view to access ELF-specific functionality
    elf_view = await root_resource.view_as(Elf)
    
    # Find the executable LOAD program header
    exec_load_program_header = None
    for program_header in await elf_view.get_program_headers():
        if (
            program_header.p_type == ElfProgramHeaderType.LOAD.value
            and program_header.p_flags & MemoryPermissions.X.value
        ):
            exec_load_program_header = program_header
            break
    
    # Modify it to remove executable permission
    await exec_load_program_header.resource.run(
        ElfProgramHeaderModifier,
        ElfProgramHeaderModifierConfig(
            p_flags=exec_load_program_header.p_flags & ~MemoryPermissions.X.value
        ),
    )
    
    # Pack the resource
    await root_resource.pack()
    
    # Save to disk
    await root_resource.flush_data_to_disk(output_filename)
```

Sources: [ofrak_tutorial/notebooks_with_outputs/3_binary_format_modification.ipynb:339-351]()

## Next Steps

Now that you understand the basics of using OFRAK, you can:

1. Learn how to install OFRAK in [Installation](#2.1)
2. Explore the command-line interface in [Command Line Interface](#2.2)
3. Learn about the visual analysis tool in [GUI](#2.3)
4. Follow the step-by-step tutorial in [Tutorial](#2.4)

For more advanced usage and examples, refer to the examples directory in the OFRAK repository.

---

