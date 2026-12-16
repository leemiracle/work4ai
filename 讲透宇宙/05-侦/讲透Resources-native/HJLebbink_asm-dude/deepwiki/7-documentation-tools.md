<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 7 Documentation Tools · fetched 2026-11-16 -->

# Documentation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Go/.idea/Go.iml](Go/.idea/Go.iml)
- [Go/LoadIntelDoc/.idea/.gitignore](Go/LoadIntelDoc/.idea/.gitignore)
- [Go/LoadIntelDoc/Main.go](Go/LoadIntelDoc/Main.go)
- [VS/Python/intel-doc-2-md/copy.cmd](VS/Python/intel-doc-2-md/copy.cmd)
- [VS/Python/intel-doc-2-md/get-pip.py](VS/Python/intel-doc-2-md/get-pip.py)
- [VS/Python/intel-doc-2-md/intel-doc-2-md.pyproj](VS/Python/intel-doc-2-md/intel-doc-2-md.pyproj)
- [VS/Python/intel-doc-2-md/inteldoc2md/__init__.py](VS/Python/intel-doc-2-md/inteldoc2md/__init__.py)
- [VS/Python/intel-doc-2-md/inteldoc2md/parser.py](VS/Python/intel-doc-2-md/inteldoc2md/parser.py)
- [VS/Python/intel-doc-2-md/inteldoc2md/pile.py](VS/Python/intel-doc-2-md/inteldoc2md/pile.py)
- [VS/Python/intel-doc-2-md/inteldoc2md/writer.py](VS/Python/intel-doc-2-md/inteldoc2md/writer.py)
- [VS/Python/intel-doc-2-md/main.py](VS/Python/intel-doc-2-md/main.py)
- [VS/Python/intel-doc-2-md/pile/__init__.py](VS/Python/intel-doc-2-md/pile/__init__.py)
- [VS/Python/intel-doc-2-md/pile/pile.py](VS/Python/intel-doc-2-md/pile/pile.py)
- [VS/Python/intel-doc-2-md/resources/architecture-instruction-set-extensions-programming-reference-selection.pdf](VS/Python/intel-doc-2-md/resources/architecture-instruction-set-extensions-programming-reference-selection.pdf)
- [VS/Python/intel-doc-2-md/resources/make.sh](VS/Python/intel-doc-2-md/resources/make.sh)
- [VS/Python/intel-doc-2-md/run.cmd](VS/Python/intel-doc-2-md/run.cmd)

</details>



This document describes the tools and processes used to generate technical documentation from Intel instruction manuals for the AsmDude system. These tools automate the extraction and conversion of assembly instruction information from PDF format to structured Markdown files, which are then used in the AsmDude documentation.

## Overview

The documentation tooling consists primarily of a Python-based PDF parsing and conversion system that extracts instruction specifications, descriptions, operations, and other details from Intel architecture manuals. This automated extraction ensures that instruction documentation is accurate and comprehensive, while maintaining a consistent format.

Sources: [VS/Python/intel-doc-2-md/main.py](), [VS/Python/intel-doc-2-md/inteldoc2md/writer.py:15-17]()

## System Architecture

The documentation generation system follows a structured pipeline from source PDF documents to formatted Markdown files.

### Documentation Generation Workflow

```mermaid
flowchart TD
    PDF["Intel PDF Manual"] --> Parser["PDF Parser"]
    Parser --> Piles["Content Piles"]
    Piles --> Writer["Markdown Writer"]
    Writer --> MD["Markdown Files"]
    MD --> Wiki["AsmDude Wiki Documentation"]
    
    subgraph "PDF Processing"
        Parser
        Piles
    end
    
    subgraph "Document Generation"
        Writer
        MD
    end
```

Sources: [VS/Python/intel-doc-2-md/main.py:21-28](), [VS/Python/intel-doc-2-md/inteldoc2md/parser.py]()

### Component Relationships

```mermaid
classDiagram
    class Parser {
        _document
        _device
        _interpreter
        _pages
        extract()
        parse()
        _read_file()
        _prepare_tools()
        _parse_page()
    }
    
    class Pile {
        verticals
        horizontals
        texts
        images
        parse_layout()
        split_piles()
        _get_instruction()
        _is_table()
        _is_opcode_table()
        gen_markdown()
    }
    
    class Writer {
        source
        write()
        close_file()
        _cleanup_hyphens()
        _find_prev_opcode_table()
        _find_next_opcode_table()
    }
    
    Parser --> Pile : creates
    Pile --> Writer : provides content to
    Writer --> "Markdown Files" : outputs
```

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/parser.py](), [VS/Python/intel-doc-2-md/inteldoc2md/pile.py](), [VS/Python/intel-doc-2-md/inteldoc2md/writer.py]()

## PDF Parsing System

The PDF parsing component uses the pdfminer library to extract content from Intel instruction manuals. It processes the PDF layout and organizes the content into "piles" that can be further processed.

### Parser Component

The Parser component (`inteldoc2md/parser.py`) is responsible for:

1. Opening and reading PDF files
2. Extracting pages using PDFMiner
3. Processing page layouts
4. Creating Pile objects to organize the extracted content

```python
# Key functionality
def extract(self, page_num_start=None, page_num_end=None):
    # Extracts pages from PDF document
    
def parse(self, page_num=None):
    # Parses extracted pages into piles
    # Returns list of piles
```

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/parser.py:21-76]()

### Content Organization

The core of the system is the `Pile` class, which organizes PDF content elements (text, tables, images) into structured collections that can be analyzed and processed.

```mermaid
flowchart TD
    A["PDF Page Layout"] --> B["MyPile.parse_layout()"]
    B --> C["Content Categorization"]
    C --> D1["Text Elements"]
    C --> D2["Table Elements"]
    C --> D3["Image Elements"]
    D1 --> E["Instruction Detection"]
    D2 --> F["Table Structure Analysis"]
    E --> G["Content Piles"]
    F --> G
    D3 --> G
    G --> H["Markdown Generation"]
```

The system detects instruction headings, descriptions, and related tables using format analysis and positioning within the PDF. Tables are particularly important for capturing instruction encoding details and opcodes.

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:19-162](), [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:235-264]()

## Markdown Generation

After parsing and organizing the content, the Writer component converts the structured data into Markdown files, one per instruction.

### Writer Component

The Writer (`inteldoc2md/writer.py`) handles:

1. Generating Markdown from the parsed piles
2. Formatting instruction details properly
3. Cleaning up text (handling hyphens, formatting)
4. Saving files with appropriate names

```python
# Key functionality
def write(self, piles):
    # Processes piles and generates markdown
    
def close_file(self, instruction, markdown):
    # Saves a markdown file for an instruction
```

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/writer.py:90-159]()

### Markdown Content Structure

The generated Markdown follows a consistent structure for each instruction:

| Section | Content |
|---------|---------|
| Header | Instruction name and brief description |
| Description | Detailed explanation of the instruction |
| Operation | Pseudocode showing instruction operation |
| Instruction Operand Encoding | Table showing operand encoding details |
| Flags Affected | Description of flag register effects |
| Exceptions | Details on exceptions the instruction may cause |

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:316-456]()

### Table Processing

The system has specialized handling for instruction tables, particularly opcode tables which are critical for instruction documentation.

```mermaid
flowchart TD
    A["Table Detection"] --> B["Table Structure Analysis"]
    B --> C["Row/Column Coordinates"]
    C --> D["Cell Content Extraction"]
    D --> E["Analyze Table Type"]
    E --> F1["Opcode Table"]
    E --> F2["Operand Encoding Table"]
    F1 --> G["Markdown Table Generation"]
    F2 --> G
```

The system detects table boundaries, extracts cell contents, and converts complex PDF tables into clean Markdown tables.

Sources: [VS/Python/intel-doc-2-md/inteldoc2md/pile.py:458-648]()

## Usage Process

The documentation generation process follows these steps:

1. Obtain the Intel architecture manual PDFs
2. (Optional) Use `resources/make.sh` to extract relevant pages
3. Run the conversion tool with `main.py` pointing to the source PDF
4. Generated Markdown files are created in the `output` directory
5. Files are copied to the AsmDude wiki documentation folder

### Command Line Usage

```
python main.py path/to/intel/manual.pdf
```

The system can also be configured to process specific page ranges:

```python
# To extract a selected range of pages
parser.extract(start_page, end_page)
```

Sources: [VS/Python/intel-doc-2-md/main.py:1-33](), [VS/Python/intel-doc-2-md/run.cmd](), [VS/Python/intel-doc-2-md/copy.cmd]()

## Alternative Text Extraction Tool

The repository also contains a Go-based tool for simpler PDF text extraction, which may be used for preliminary analysis of documentation files.

```mermaid
flowchart LR
    A["PDF Document"] --> B["Go Text Extractor"]
    B --> C["Raw Text Output"]
```

This tool uses the UniDoc PDF library to extract text content from PDFs but doesn't handle structure and formatting like the Python-based system.

Sources: [Go/LoadIntelDoc/Main.go:46-93]()

## Integration with AsmDude

The generated Markdown files are used to provide comprehensive instruction documentation for the AsmDude extension, enabling features like:

1. Quick information tooltips for instructions
2. Detailed instruction reference
3. Syntax highlighting based on instruction properties
4. Operand validation based on instruction specifications

This automated documentation extraction ensures that AsmDude's instruction reference stays accurate and complete, based directly on official Intel specifications.