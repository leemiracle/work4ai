<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 8 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides information for developers who want to contribute to or extend the splat binary splitting tool. It covers the development environment setup, project structure, testing, and extension points. For information about using splat in your projects, see [Overview](#1) and [Getting Started](#1.2).

## Setting Up a Development Environment

Splat requires Python 3.9 or higher. You can set up a development environment using the following steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/ethteck/splat.git
   cd splat
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

This will install splat in development mode with all required dependencies, including:
- Core dependencies: PyYAML, pylibyaml, tqdm, intervaltree, colorama
- MIPS-specific dependencies: spimdisasm, rabbitizer, pygfxd, n64img, crunch64
- Development tools: mypy, black, types-PyYAML, types-colorama

Sources: [pyproject.toml:8-35]()

## Project Structure

Splat follows a modular architecture that separates concerns into different components.

```mermaid
graph TD
    subgraph "Core Components"
        SRC["src/splat"]
        UTIL["splat.util"]
        SEGTYPE["splat.segtypes"]
        PLATFORM["splat.platforms"]
        DISASM["splat.disassembler"]
        SCRIPTS["splat.scripts"]
    end

    SRC --> UTIL
    SRC --> SEGTYPE
    SRC --> PLATFORM
    SRC --> DISASM
    SRC --> SCRIPTS

    SCRIPTS --> SPLIT["split.py"]
    SCRIPTS --> CONFIG["create_config.py"]

    UTIL --> OPTIONS["options.py"]
    UTIL --> SYMBOLS["symbols.py"]
    UTIL --> CONF["conf.py"]

    SEGTYPE --> SEG_COMMON["common"]
    SEGTYPE --> SEG_N64["n64"]
    SEGTYPE --> SEG_PSX["psx"]
    SEGTYPE --> SEG_PS2["ps2"]
    SEGTYPE --> SEG_PSP["psp"]

    SEG_COMMON --> CODE["code.py"]
    SEG_COMMON --> DATA["data.py"]
    SEG_COMMON --> RODATA["rodata.py"]
    SEG_COMMON --> BSS["bss.py"]

    PLATFORM --> N64["n64.py"]
    PLATFORM --> PSX["psx.py"]
    PLATFORM --> PS2["ps2.py"]
    PLATFORM --> PSP["psp.py"]

    DISASM --> SPIMDISASM["spimdisasm_disassembler.py"]

    subgraph "External Dependencies"
        SPIMDISASM_LIB["spimdisasm"]
        RABBITIZER["rabbitizer"]
        N64IMG["n64img"]
        CRUNCH64["crunch64"]
    end

    SPIMDISASM --> SPIMDISASM_LIB
    DISASM --> RABBITIZER
    SEG_N64 --> N64IMG
    SEG_N64 --> CRUNCH64
```

Sources: [pyproject.toml:13-28]()

### Key Components

- **splat.util**: Contains utility functions and configuration management.
- **splat.segtypes**: Defines different segment types for handling various parts of the binary.
- **splat.platforms**: Platform-specific code for different gaming systems.
- **splat.disassembler**: Handles disassembly of code segments.
- **splat.scripts**: Contains entry points like split.py and create_config.py.

## Extension Points

Splat is designed to be extensible through various mechanisms. The two main extension points are custom segment types and platform support.

### Creating Custom Segment Types

Custom segment types allow you to handle specialized data formats or processing requirements.

```mermaid
classDiagram
    class Segment {
        +type: str
        +rom_start: int
        +rom_end: int
        +vram_start: int
        +split()
        +scan()
        +get_linker_entries()
    }
    
    class CommonSegment {
        +name: str
        +get_path()
    }
    
    class CustomSegment {
        +custom_property: any
        +custom_method()
    }
    
    Segment <|-- CommonSegment
    CommonSegment <|-- CustomSegment
    
    note for CustomSegment "Extend from appropriate base\nclass for your segment type"
```

To create a custom segment type:

1. Identify the appropriate base class to extend:
   - For general segments: `splat.segtypes.common.segment.Segment`
   - For code-related segments: `splat.segtypes.common.code.CommonSegCode`
   - For data-related segments: `splat.segtypes.common.data.CommonSegData`

2. Implement required methods:
   - `split()`: Generate output files
   - `scan()`: Analyze the segment before splitting
   - `get_linker_entries()`: Generate linker script entries

3. Register your segment type by placing it in the correct directory structure:
   - Platform-specific: `segtypes/<platform>/<type>.py`
   - Common: `segtypes/common/<type>.py`

Example directory structure:
```
segtypes/
├── common/
│   ├── segment.py
│   ├── code.py
│   └── data.py
├── n64/
│   ├── gfx.py
│   └── custom_segment.py
```

### Supporting New Platforms

Platform support in splat is modular, allowing for the addition of new gaming systems.

```mermaid
classDiagram
    class Platform {
        +name: str
        +process_segment_type()
        +create_segments()
        +get_default_options()
    }
    
    class N64Platform {
        +endianness: "big"
        +n64_specific_method()
    }
    
    class NewPlatform {
        +endianness: "little"|"big"
        +platform_specific_method()
    }
    
    Platform <|-- N64Platform
    Platform <|-- NewPlatform
```

To add support for a new platform:

1. Create a new platform class in `splat.platforms`
2. Implement platform-specific segment types in `splat.segtypes.<platform>`
3. Add any specialized disassembly logic needed for the platform

Sources: [CHANGELOG.md:330-367]()

## Testing

Testing your changes to splat is essential to ensure they work correctly and don't break existing functionality.

### Manual Testing

For testing your changes:

1. Create a test configuration file (YAML)
2. Prepare a small test binary
3. Run splat with your test configuration
4. Verify the output

Basic testing command:
```bash
python -m splat split path/to/config.yaml --rom path/to/binary
```

### Automated Testing

The splat project uses Continuous Integration (CI) to automatically test changes:

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Pipeline"]
    CI --> LINT["Linting (black, mypy)"]
    CI --> TEST["Run Tests"]
    CI --> CROSS["Cross-Platform Testing<br>Linux, Windows, MacOS"]
    
    LINT --> RESULT["Pass/Fail"]
    TEST --> RESULT
    CROSS --> RESULT
    
    RESULT --> MERGE["Ready to Merge"]
```

The CI system tests:
- Code formatting and type checking
- Compatibility across multiple operating systems
- Basic functionality tests

Sources: [CHANGELOG.md:14]()

## Extending Splat

When building extensions for splat, there are a few key considerations:

### Import Paths

Since splat can be used both as a Python package and as a submodule/subrepo, import paths need to be handled carefully:

For package installation:
```python
from splat.util import options
from splat.segtypes.common.segment import Segment
```

For submodule/subrepo usage:
```python
from ...util import options
from ..common.segment import Segment
```

Sources: [CHANGELOG.md:332-367]()

### Symbol Management

When working with symbols:

- Symbol attributes can be set in `symbol_addrs.txt`
- The `Symbol` class in `splat.util.symbols` handles symbol management
- Symbols can have attributes like `type`, `rom`, `size`, `visibility`, etc.

### Versioning

Splat follows semantic versioning:
- Major version: Breaking changes
- Minor version: New features without breaking changes
- Patch version: Bug fixes and small changes

When making changes that affect the API, make sure to document them appropriately.

Sources: [CHANGELOG.md:1-5]()

## Conclusion

Contributing to splat involves understanding its modular architecture and extension points. By following the guidelines in this document, you can effectively develop and test changes to splat, whether you're fixing bugs, adding features, or supporting new platforms.

For more information about specific components, see [Package Structure](#8.2).

---

