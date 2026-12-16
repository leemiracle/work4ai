<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · page 3 Tools and Applications · fetched 2026-11-16 -->

# Tools and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [disasmtool/disasmtool.c](disasmtool/disasmtool.c)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)

</details>



This section covers the command-line tools and utilities built on top of the core bddisasm libraries. These applications provide practical interfaces for instruction disassembly, shellcode emulation, and instruction table generation.

For information about the underlying libraries that power these tools, see [Core Libraries](#2). For language-specific bindings and programmatic interfaces, see [Language Bindings](#4).

## disasmtool CLI

The `disasmtool` is the primary command-line interface for the bddisasm system, providing both instruction decoding and shellcode emulation capabilities in a single executable.

### Application Architecture

```mermaid
graph TB
    subgraph "disasmtool Application"
        main["main()"]
        parser["parse_arguments()"]
        input_parser["parse_input()"]
        options["DISASM_OPTIONS"]
        
        subgraph "Command Handlers"
            handle_disasm["handle_disasm()"]
            handle_shemu["handle_shemu()"]
        end
        
        subgraph "Input Processing"
            file_reader["read_file()"]
            hex_parser["hex parsing logic"]
        end
        
        subgraph "Utility Functions"
            help["print_help()"]
            cleanup["cleanup_context()"]
            color["color output functions"]
        end
    end
    
    subgraph "Core Libraries"
        bddisasm_lib["bddisasm library"]
        bdshemu_lib["bdshemu library"]
    end
    
    subgraph "Input Sources"
        files["Binary Files"]
        hex_strings["Hex Strings"]
    end
    
    subgraph "Output"
        assembly["Disassembly Text"]
        trace["Emulation Trace"]
        stats["Performance Statistics"]
    end
    
    main --> parser
    parser --> input_parser
    parser --> options
    options --> handle_disasm
    options --> handle_shemu
    
    input_parser --> file_reader
    input_parser --> hex_parser
    
    files --> file_reader
    hex_strings --> hex_parser
    
    handle_disasm --> bddisasm_lib
    handle_shemu --> bdshemu_lib
    handle_shemu --> bddisasm_lib
    
    handle_disasm --> assembly
    handle_disasm --> stats
    handle_shemu --> trace
    
    main --> help
    main --> cleanup
    handle_disasm --> color
```

Sources: [disasmtool/disasmtool.c:1-689](), [disasmtool/CMakeLists.txt:24-25]()

### Command Modes

The `disasmtool` operates in two primary modes, controlled by the command argument:

| Command | Purpose | Handler Function | Output |
|---------|---------|------------------|---------|
| `decode` | Instruction disassembly (default) | `handle_disasm()` | Human-readable assembly text |
| `shemu` | Shellcode emulation | `handle_shemu()` | Emulation trace and results |

The command mode is determined during argument parsing and stored in the `DISASM_OPTIONS.Command` field, which can be either `commandDecode` or `commandShemu`.

Sources: [disasmtool/disasmtool.c:445-454](), [disasmtool/disasmtool.c:675-682]()

### Input Processing Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        file_input["-f filename"]
        hex_input["-h hexstring"]
    end
    
    subgraph "Input Processing"
        parse_input["parse_input()"]
        read_file["read_file()"]
        hex_parser["hex string parser"]
        
        subgraph "Hex Format Support"
            plain_hex["Plain: 33C090CCC3"]
            escaped_hex["Escaped: \\x33\\xC0\\x90\\xCC\\xC3"]
            prefixed_hex["0x prefixed formats"]
        end
    end
    
    subgraph "Buffer Management"
        file_buffer["malloc() buffer"]
        static_buffer["static hexbuf[4096]"]
        options_buffer["Options->Buffer"]
    end
    
    subgraph "Validation"
        size_check["size validation"]
        offset_check["offset bounds checking"]
    end
    
    file_input --> parse_input
    hex_input --> parse_input
    parse_input --> read_file
    parse_input --> hex_parser
    
    plain_hex --> hex_parser
    escaped_hex --> hex_parser
    prefixed_hex --> hex_parser
    
    read_file --> file_buffer
    hex_parser --> static_buffer
    
    file_buffer --> options_buffer
    static_buffer --> options_buffer
    
    options_buffer --> size_check
    options_buffer --> offset_check
```

Sources: [disasmtool/disasmtool.c:296-396](), [disasmtool/disasmtool.c:264-291](), [disasmtool/disasmtool.c:327-385]()

### Configuration Options

The `disasmtool` supports extensive configuration through command-line arguments:

#### Architecture and Mode Options
- `-b16`, `-b32`, `-b64`: Set decoding mode (16-bit, 32-bit, 64-bit)
- `-vintel`, `-vamd`, `-vany`: Set preferred vendor
- Feature flags: `-tall`, `-tmpx`, `-tcet`, `-tcldm`, `-tpiti`, `-tmovrs`, `-tbhi`, `-tnone`

#### Decode-Specific Options
- `-hl`: Enable syntax highlighting with colored output
- `-nv`: Suppress output (for performance testing)
- `-iv`: Display performance statistics
- `-exi`: Show extended instruction information
- `-bits`: Display instruction bit fields
- `-skip16`, `-skip1`: Skip bytes after each instruction

#### Emulation-Specific Options
- `-rax val`, `-rcx val`, etc.: Set register values for emulation
- `-k`: Enable kernel mode emulation (default is user mode)
- `-bw`: Bypass self-modifications during emulation
- `-skipdecoded`: Skip writing decoded output to disk

Sources: [disasmtool/disasmtool.c:503-641](), [disasmtool/disasmtool.c:418-425]()

### Build Configuration

The `disasmtool` is conditionally built based on the `BDD_INCLUDE_TOOL` CMake option and links against both core libraries:

```cmake
add_executable(disasmtool disasmtool.c handle_disasm.c handle_shemu.c)
target_link_libraries(disasmtool PRIVATE bddisasm::bddisasm bddisasm::bdshemu)
```

Sources: [disasmtool/CMakeLists.txt:24-25](), [CMakeLists.txt:253-255]()

## Instruction Table Generator

The `isagenerator` is a Python-based code generation system that creates the instruction lookup tables used by the bddisasm decoder.

### Generation Process

```mermaid
graph TD
    subgraph "Input Data"
        dat_files["*.dat instruction definitions"]
        spec_files["ISA specification files"]
    end
    
    subgraph "Generator Components"
        python_interp["Python3::Interpreter"]
        generate_script["generate_tables.py"]
        isagen_target["isagenerator_x86 target"]
    end
    
    subgraph "Generated Headers"
        instructions_h["instructions.h"]
        mnemonics_h["mnemonics.h"] 
        table_headers["table_*.h files"]
    end
    
    subgraph "Integration"
        bddisasm_build["bddisasm library build"]
        cmake_deps["CMake dependencies"]
    end
    
    dat_files --> generate_script
    spec_files --> generate_script
    python_interp --> generate_script
    generate_script --> isagen_target
    
    isagen_target --> instructions_h
    isagen_target --> mnemonics_h
    isagen_target --> table_headers
    
    instructions_h --> bddisasm_build
    mnemonics_h --> bddisasm_build
    table_headers --> bddisasm_build
    
    cmake_deps --> isagen_target
```

Sources: [isagenerator/CMakeLists.txt:8-14](), [CMakeLists.txt:257-260]()

### Build Integration

The instruction table generation is controlled by the `BDD_INCLUDE_ISAGENERATOR_X86` CMake option and requires Python 3:

```cmake
find_package(Python3 COMPONENTS Interpreter)
add_custom_target(
    isagenerator_x86
    COMMAND Python3::Interpreter generate_tables.py instructions
    WORKING_DIRECTORY "${CMAKE_CURRENT_LIST_DIR}"
    COMMENT "Generating instruction tables")
```

The generated headers are referenced in the main bddisasm build and include critical lookup tables for instruction decoding.

Sources: [isagenerator/CMakeLists.txt:5-14](), [CMakeLists.txt:134-144]()

## Testing Integration

Both tools integrate with the project's testing infrastructure:

### Test Execution
The `disasmtool` serves as the test driver for both decoder and emulator validation:

```cmake
add_custom_target(test ALL
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/main.py 
            --conf ${CMAKE_SOURCE_DIR}/bddisasm_test/conf-x86.json 
            --disasm $<TARGET_FILE:disasmtool>
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/main.py 
            --conf ${CMAKE_SOURCE_DIR}/bdshemu_test/conf-x86.json 
            --disasm $<TARGET_FILE:disasmtool>
    DEPENDS disasmtool
)
```

This configuration runs comprehensive test suites using the `disasmtool` executable as the validation engine.

Sources: [disasmtool/CMakeLists.txt:28-35]()

---

