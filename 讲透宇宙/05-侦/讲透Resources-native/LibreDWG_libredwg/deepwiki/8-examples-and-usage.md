<!-- source: DeepWiki mcp.deepwiki.com · repo LibreDWG/libredwg · page 8 Examples and Usage · fetched 2026-11-16 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwgadd.c](examples/dwgadd.c)
- [examples/dwgadd.example](examples/dwgadd.example)
- [examples/dwgadd.example_r10](examples/dwgadd.example_r10)
- [examples/dwgadd.example_r11](examples/dwgadd.example_r11)
- [examples/dwgadd.example_r1_4](examples/dwgadd.example_r1_4)
- [examples/dwgadd.example_r2_10](examples/dwgadd.example_r2_10)
- [examples/dwgadd_test.sh.in](examples/dwgadd_test.sh.in)
- [examples/load_dwg.c](examples/load_dwg.c)
- [examples/load_dwg.py](examples/load_dwg.py)

</details>



This page documents how to use the LibreDWG library in applications, showing various examples of both API usage and the command-line utilities that come with the package. For a detailed reference of the LibreDWG API, see [DWG Entity Structure](#7.2).

## Library Integration

Before using LibreDWG in your applications, you need to include the appropriate headers and link against the library.

### Including Headers

To access LibreDWG interface elements, include its header file in your C code:

```c
#include <dwg.h>
```

For the simplified API, you can also include:

```c
#include <dwg_api.h>
```

### Linking

When linking your application, specify `-lredwg`:

```
$ gcc -o myapp myapp.c -lredwg
```

For autotools-based projects, you can add the following to your `Makefile.am`:

```
AM_LDFLAGS += -lredwg
```

Note that the shared object library is named `libredwg` (with a system-specific extension like `.so`), but the linking flag is `-lredwg` without the "lib" prefix.

Sources: [examples/load_dwg.c:38-39]()

## Core Workflow

The typical workflow when using LibreDWG follows these steps:

```mermaid
flowchart TD
    subgraph "Reading DWG Files"
        A["Initialize Dwg_Data"] --> B["Call dwg_read_file()"]
        B --> C["Access data via Dwg_Data structure"]
        C --> D["Iterate through objects/entities"]
        D --> E["Process specific data"]
    end
    
    subgraph "Writing DWG Files"
        F["Initialize or modify Dwg_Data"] --> G["Setup object structures"]
        G --> H["Call dwg_write_file()"]
    end
    
    subgraph "Format Conversion"
        I["Read input format"] --> J["Process data"]
        J --> K["Write output format"]
    end
```

Sources: [examples/load_dwg.c:159-201](), [examples/dwgadd.c:158-240]()

## Reading and Processing DWG Files

Reading DWG files involves decoding the binary format into a `Dwg_Data` structure, which you can then navigate to access various elements of the drawing. For more detailed information on entity iteration and field access, see [Reading and Processing DWG Data](#8.2).

### Basic DWG Reading

The following example shows the basic pattern for reading a DWG file:

```c
#include <dwg.h>

int main(int argc, char *argv[])
{
    Dwg_Data dwg;
    int error;
    
    // Initialize the Dwg_Data structure
    memset(&dwg, 0, sizeof(Dwg_Data));
    
    // Read the DWG file
    error = dwg_read_file(argv[1], &dwg);
    if (error >= DWG_ERR_CRITICAL) {
        fprintf(stderr, "Error reading DWG file: %s\n", argv[1]);
        return 1;
    }
    
    // Process the data...
    
    // Free allocated memory when done
    dwg_free(&dwg);
    return 0;
}
```

### Navigating the DWG Structure

After reading a DWG file, you can navigate its structure to access entities in model space, paper space, or blocks.

```mermaid
classDiagram
    class "Dwg_Data" {
        +header
        +num_objects
        +object[]
        +header_vars
    }
    
    class "Dwg_Object" {
        +fixedtype
        +tio
    }
    
    class "Dwg_Entity_TEXT" {
        +text_value
        +ins_pt
    }
    
    "Dwg_Data" -- "Dwg_Object" : object[i]
    "Dwg_Object" -- "Dwg_Entity_TEXT" : tio.entity->tio.TEXT
```

The `load_dwg.c` example demonstrates iterating through the object array to find and modify specific entities:

```c
for (i = 0; i < dwg.num_objects; i++)
  {
    if (dwg.object[i].fixedtype == DWG_TYPE_TEXT)
      {
        Dwg_Entity_TEXT *_obj = dwg.object[i].tio.entity->tio.TEXT;
        // Access fields like _obj->ins_pt or _obj->text_value
      }
  }
```

Sources: [examples/load_dwg.c:159-183](), [examples/load_dwg.py:33-37]()

## Creating and Modifying DWG Files

LibreDWG provides several ways to create or modify DWG files, including programmatic API calls and the `dwgadd` utility. For a deep dive into creating entities and the script format, see [Creating and Modifying DWG Files](#8.1).

### Creating/Modifying Using the API

To modify a file, you read it, use `dwg_add_ENTITY` functions or direct structure manipulation, and then call `dwg_write_file`.

```c
// Adding a fingerprint text entity to model space
Dwg_Object_BLOCK_HEADER *hdr = dwg_get_block_header (dwg, &error);
Dwg_Entity_TEXT *ent = dwg_add_TEXT (hdr, text, pt, height);
if (ent) {
    ent->horiz_alignment = HORIZ_ALIGNMENT_RIGHT;
}
```

### Using the dwgadd Utility

The `dwgadd` utility interprets a domain-specific language to add entities. It supports reading existing DWGs/DXFs and appending new data.

```
# Example dwgadd commands
point (2 0 0)
text "test" (0.0 1.0 0.0) 8
line (0 1 0) (1 1 0)
circle (0.0 1.0 0.0) 0.5
```

Usage:
```bash
$ dwgadd -o output.dwg input.txt
```

Sources: [examples/load_dwg.c:74-103](), [examples/dwgadd.c:13-16](), [examples/dwgadd.example:1-26]()

## Python Usage

LibreDWG provides Python bindings via SWIG, allowing high-level access to the library's functionality.

```python
from libredwg import Dwg_Data, dwg_read_file, Dwg_Object_Array_getitem

a = Dwg_Data()
error = dwg_read_file("example.dwg", a)

for i in range(0, a.num_objects):
    obj = Dwg_Object_Array_getitem(a.object, i)
    print(f"Type: {obj.type}")
```

Sources: [examples/load_dwg.py:3-37]()

## Command-line Tools Overview

LibreDWG includes several command-line tools for conversion and inspection:

| Tool | Purpose | Primary Files |
|------|---------|---------------|
| `dwgadd` | Programmatic creation via script | [examples/dwgadd.c]() |
| `dwgread` | Reads and converts DWG to other formats | [programs/dwgread.c]() |
| `dwgwrite` | Writes DWG from other formats | [programs/dwgwrite.c]() |
| `dwg2dxf` | Specialized DWG to DXF converter | [programs/dwg2dxf.c]() |

### Version Support in Tools
The `dwgadd` tool allows targeting specific DWG versions using the `--as` or `-a` flag.

```mermaid
flowchart LR
    Script["dwgadd script"] --> Tool["dwgadd -a version"]
    Tool --> R2000["AC1015 (R2000)"]
    Tool --> R14["AC1014 (R14)"]
    Tool --> R11["AC1009 (R11)"]
    Tool --> R2_10["AC2.10 (R2.10)"]
```

Sources: [examples/dwgadd.c:127-145](), [examples/dwgadd_test.sh.in:112-132]()

## Summary of Child Pages

For more specific implementation details, please refer to the following child pages:

*   **[Creating and Modifying DWG Files](#8.1)**: Detailed guide on the `dwg_add_*` API, `dwg_write_file`, and the `dwgadd` script syntax.
*   **[Reading and Processing DWG Data](#8.2)**: Comprehensive coverage of `dwg_read_file`, entity iteration techniques, the Dynamic API (DynAPI), and Python binding usage.

Sources: [examples/dwgadd.c:1-50](), [examples/load_dwg.c:1-40]()

---

