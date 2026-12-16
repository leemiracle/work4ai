<!-- source: DeepWiki mcp.deepwiki.com · repo gtker/wow_messages · page 3 Message Parser · fetched 2026-11-16 -->

# Message Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wow_message_parser/src/base_printer/data/mod.rs](wow_message_parser/src/base_printer/data/mod.rs)
- [wow_message_parser/src/base_printer/data/pet_names.rs](wow_message_parser/src/base_printer/data/pet_names.rs)
- [wow_message_parser/src/base_printer/data/spells/mod.rs](wow_message_parser/src/base_printer/data/spells/mod.rs)
- [wow_message_parser/src/base_printer/data/spells/tbc.rs](wow_message_parser/src/base_printer/data/spells/tbc.rs)
- [wow_message_parser/src/base_printer/data/spells/vanilla.rs](wow_message_parser/src/base_printer/data/spells/vanilla.rs)
- [wow_message_parser/src/base_printer/data/spells/wrath.rs](wow_message_parser/src/base_printer/data/spells/wrath.rs)
- [wow_message_parser/src/base_printer/mod.rs](wow_message_parser/src/base_printer/mod.rs)
- [wow_message_parser/src/doc_printer/definer.rs](wow_message_parser/src/doc_printer/definer.rs)
- [wow_message_parser/src/doc_printer/mod.rs](wow_message_parser/src/doc_printer/mod.rs)
- [wow_message_parser/src/error_printer/mod.rs](wow_message_parser/src/error_printer/mod.rs)
- [wow_message_parser/src/error_printer/writer.rs](wow_message_parser/src/error_printer/writer.rs)
- [wow_message_parser/src/file_info.rs](wow_message_parser/src/file_info.rs)
- [wow_message_parser/src/main.rs](wow_message_parser/src/main.rs)
- [wow_message_parser/src/parser/mod.rs](wow_message_parser/src/parser/mod.rs)
- [wow_message_parser/src/parser/types/definer.rs](wow_message_parser/src/parser/types/definer.rs)
- [wow_message_parser/src/parser/types/mod.rs](wow_message_parser/src/parser/types/mod.rs)
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs](wow_message_parser/src/parser/types/parsed/parsed_tags.rs)
- [wow_message_parser/src/parser/types/tags.rs](wow_message_parser/src/parser/types/tags.rs)
- [wow_message_parser/src/parser/types/test_case.rs](wow_message_parser/src/parser/types/test_case.rs)
- [wow_message_parser/src/parser/types/version.rs](wow_message_parser/src/parser/types/version.rs)
- [wow_message_parser/src/path_utils.rs](wow_message_parser/src/path_utils.rs)
- [wow_message_parser/src/rust_printer/mod.rs](wow_message_parser/src/rust_printer/mod.rs)
- [wow_message_parser/src/rust_printer/structs/mod.rs](wow_message_parser/src/rust_printer/structs/mod.rs)
- [wow_message_parser/src/rust_printer/structs/print_tests.rs](wow_message_parser/src/rust_printer/structs/print_tests.rs)
- [wow_message_parser/src/test.rs](wow_message_parser/src/test.rs)
- [wow_world_base/src/extended/shared/mod.rs](wow_world_base/src/extended/shared/mod.rs)
- [wow_world_base/src/extended/tbc/creature_family.rs](wow_world_base/src/extended/tbc/creature_family.rs)
- [wow_world_base/src/extended/tbc/trigger/triggers.rs](wow_world_base/src/extended/tbc/trigger/triggers.rs)
- [wow_world_base/src/extended/vanilla/creature_family.rs](wow_world_base/src/extended/vanilla/creature_family.rs)
- [wow_world_base/src/extended/vanilla/trigger/triggers.rs](wow_world_base/src/extended/vanilla/trigger/triggers.rs)
- [wow_world_base/src/extended/wrath/creature_family.rs](wow_world_base/src/extended/wrath/creature_family.rs)
- [wow_world_base/src/extended/wrath/trigger/triggers.rs](wow_world_base/src/extended/wrath/trigger/triggers.rs)

</details>



The Message Parser is the core component of the WoW Messages system responsible for parsing `.wowm` message definition files and generating code for different target languages and formats. It serves as the bridge between the human-readable domain-specific language (WOWM) and the generated output code that implements World of Warcraft network message handling. For information about the WOWM language specification itself, see [WOWM Language Specification](#2.1).

## Parser Architecture

The Message Parser is designed as a multi-stage pipeline that processes message definitions into various output formats. It consists of several key components working together to transform WoW message definitions into usable code.

```mermaid
flowchart TD
    subgraph "Input"
        WOWM[".wowm Files"]
    end
    
    subgraph "Parser Components"
        Parser["Parser<br>(AuthParser)"]
        ParsedObjects["ParsedObjects"]
        Objects["Objects"]
        IR["intermediate_representation.json"]
        
        Parser -->|"parse_file()"| ParsedObjects
        ParsedObjects -->|"into_objects()"| Objects
        Objects -->|"write_intermediate_representation()"| IR
    end
    
    subgraph "Code Generators"
        RustPrinter["rust_printer"]
        DocPrinter["doc_printer"]
        WiresharkPrinter["wireshark_printer"]
        BasePrinter["base_printer"]
    end
    
    subgraph "Output"
        RustCode["Rust Code<br>(Multiple Crates)"]
        Documentation["Documentation"]
        Wireshark["Wireshark Dissectors"]
        BaseData["Base Data<br>(Items, Spells, etc.)"]
    end
    
    WOWM --> Parser
    Objects --> RustPrinter
    Objects --> DocPrinter
    Objects --> WiresharkPrinter
    
    RustPrinter --> RustCode
    DocPrinter --> Documentation
    WiresharkPrinter --> Wireshark
    BasePrinter --> BaseData
```

Sources:
- [wow_message_parser/src/main.rs:114-149]()
- [wow_message_parser/src/parser/mod.rs:104-107]()
- [wow_message_parser/src/parser/types/objects.rs]()
- [wow_message_parser/src/ir_printer.rs]()

## Parsing Pipeline

The Message Parser's workflow involves several transformation steps that convert the raw WOWM definitions into usable code. The main processing pipeline is defined in the `main.rs` file and consists of the following steps:

```mermaid
sequenceDiagram
    participant WOWM as .wowm Files
    participant Parser as Parser Module
    participant ParsedObjs as ParsedObjects
    participant Objs as Objects
    participant IR as IR JSON
    participant Printers as Code Generators
    participant Output as Generated Files
    
    WOWM->>Parser: Load from directory
    Parser->>ParsedObjs: Parse syntax
    ParsedObjs->>Objs: Transform to semantic model
    Objs->>IR: Serialize to JSON
    
    Objs->>Printers: Feed to generators
    
    Printers-->>Output: Generate Rust code
    Printers-->>Output: Generate documentation
    Printers-->>Output: Generate Wireshark dissectors
    Printers-->>Output: Generate base types
```

Sources:
- [wow_message_parser/src/main.rs:122-149]()
- [wow_message_parser/src/ir_printer.rs]()

## Parser Components

The parser system is composed of several key modules that each handle different aspects of the parsing and code generation process:

| Component | Responsibility | Key Files |
|-----------|---------------|-----------|
| Parser | Parse WOWM files using Pest grammar | `parser/mod.rs` |
| ParsedObjects | Initial parsed representation | `parser/types/parsed/parsed_object.rs` |
| Objects | Semantically structured representation | `parser/types/objects.rs` |
| RustPrinter | Generate Rust code | `rust_printer/mod.rs` |
| DocPrinter | Generate documentation | `doc_printer/mod.rs` |
| WiresharkPrinter | Generate Wireshark dissectors | `wireshark_printer/mod.rs` |
| BasePrinter | Generate base utilities and data | `base_printer/mod.rs` |

Sources:
- [wow_message_parser/src/parser/mod.rs]()
- [wow_message_parser/src/rust_printer/mod.rs]()
- [wow_message_parser/src/doc_printer/mod.rs]()
- [wow_message_parser/src/wireshark_printer/mod.rs]()
- [wow_message_parser/src/base_printer/mod.rs]()

## WOWM Parsing Process

The parser uses the Pest parsing library to implement a PEG (Parsing Expression Grammar) parser for the WOWM language. The parsing process occurs in multiple stages:

1. **Lexical Analysis**: The Pest grammar in `auth.pest` defines the lexical structure of the WOWM language
2. **Syntax Parsing**: The `parse_file` function parses a WOWM file into a structured syntax tree
3. **Semantic Analysis**: The parsed syntax is converted into semantic `ParsedObjects`
4. **Object Transformation**: `ParsedObjects` are transformed into the final `Objects` representation

```mermaid
flowchart LR
    WOWMFile["WOWM File<br>(Text)"] --> PestParser["Pest Parser<br>(AuthParser)"]
    PestParser --> ParsedStatements["Parsed<br>Statements"]
    ParsedStatements --> ParsedObjects["ParsedObjects<br>(Initial Representation)"]
    ParsedObjects --> Objects["Objects<br>(Semantic Model)"]
    
    subgraph "Semantic Objects"
        Container["Containers<br>(structs, messages)"]
        Definer["Definers<br>(enums, flags)"]
        TestCase["Test Cases"]
    end
    
    Objects --> Container
    Objects --> Definer
    Objects --> TestCase
```

Sources:
- [wow_message_parser/src/parser/mod.rs:80-102]()
- [wow_message_parser/src/parser/mod.rs:104-107]()
- [wow_message_parser/src/parser/types/parsed/parsed_object.rs]()
- [wow_message_parser/src/parser/types/objects.rs]()

## Parsing Implementation Details

The parsing system handles various types of message definitions including containers (structs, messages), definers (enums, flags), and test cases. Each parsed object type is represented by specialized structures that capture their semantics.

### Key Parsing Functions

| Function | Purpose | File |
|----------|---------|------|
| `parse_file` | Parse a WOWM file into ParsedObjects | `parser/mod.rs` |
| `parse_contents` | Parse WOWM text content | `parser/mod.rs` |
| `parse_statements` | Parse individual statements | `parser/mod.rs` |
| `parse_struct` | Parse struct/message definitions | `parser/mod.rs` |
| `parse_enum` | Parse enum/flag definitions | `parser/mod.rs` |
| `parse_test` | Parse test case definitions | `parser/mod.rs` |

The parser also implements robust error handling to provide clear and actionable feedback when parsing fails:

```mermaid
flowchart TD
    ParsingError["Parsing Error"]
    
    ParsingError --> ComplexNotFound["Complex Type Not Found"]
    ParsingError --> RecursiveType["Recursive Type"]
    ParsingError --> MissingEnumerator["Missing Enumerator"]
    ParsingError --> EnumHasBitwiseAnd["Enum Has Bitwise And"]
    ParsingError --> FlagHasEquals["Flag Has Equals"]
    ParsingError --> NoVersions["No Versions"]
    ParsingError --> IncorrectOpcode["Incorrect Opcode"]
    ParsingError --> InvalidSelfSize["Invalid Self Size"]
    ParsingError --> InvalidDefinerValue["Invalid Definer Value"]
    
    ComplexNotFound --> ErrorPrinter["Error Printer"]
    RecursiveType --> ErrorPrinter
    MissingEnumerator --> ErrorPrinter
    EnumHasBitwiseAnd --> ErrorPrinter
    FlagHasEquals --> ErrorPrinter
    NoVersions --> ErrorPrinter
    IncorrectOpcode --> ErrorPrinter
    InvalidSelfSize --> ErrorPrinter
    InvalidDefinerValue --> ErrorPrinter
    
    ErrorPrinter --> ExitCode["Exit with Error Code"]
```

Sources:
- [wow_message_parser/src/parser/mod.rs:104-107]()
- [wow_message_parser/src/parser/mod.rs:274-373]()
- [wow_message_parser/src/parser/mod.rs:242-273]()
- [wow_message_parser/src/parser/mod.rs:567-648]()
- [wow_message_parser/src/error_printer/mod.rs]()

## Object Model

After parsing, the WOWM files are represented as a structured object model. The core abstractions in this model are:

### Containers
Represent message and struct definitions, containing fields and defining how data is structured.

### Definers
Represent enums and flags, defining value sets and bit flags used in messages.

### Tags
Represent metadata associated with objects, such as version information and comments.

```mermaid
classDiagram
    class Objects {
        containers: Vec~Container~
        enums: Vec~Definer~
        flags: Vec~Definer~
        tests: Vec~TestCase~
        get_tags_of_object()
        all_containers()
        all_definers()
    }
    
    class Container {
        name: String
        container_type: ContainerType
        members: Vec~StructMember~
        tags: ObjectTags
        file_info: FileInfo
    }
    
    class Definer {
        name: String
        definer_ty: DefinerType
        fields: Vec~DefinerField~
        basic_type: IntegerType
        tags: ObjectTags
        file_info: FileInfo
    }
    
    class ObjectTags {
        all_versions: AllVersions
        rust_versions: AllRustVersions
        comment: Option~TagString~
        compressed: bool
        is_test: bool
        skip: bool
    }
    
    Objects --> "many" Container
    Objects --> "many" Definer
    Container --> "1" ObjectTags
    Definer --> "1" ObjectTags
```

Sources:
- [wow_message_parser/src/parser/types/objects.rs]()
- [wow_message_parser/src/parser/types/container.rs]()
- [wow_message_parser/src/parser/types/definer.rs]()
- [wow_message_parser/src/parser/types/tags.rs]()

## Code Generation

The Message Parser generates several types of output from the parsed object model:

### Rust Code Generation

The `rust_printer` module generates Rust code implementations for containers and definers. It handles:

- Struct definitions
- Enum and flag definitions
- Read/write implementations
- Message traits
- Test cases

The generated code properly handles different WoW versions (Vanilla, TBC, Wrath) and supports both sync and async I/O.

```mermaid
flowchart TD
    Objects["Objects"] --> Structs["Structs"]
    Objects --> Enums["Enums"]
    Objects --> Flags["Flags"]
    
    Structs --> StructPrinter["print_struct()"]
    Enums --> EnumPrinter["print_enum()"]
    Flags --> FlagPrinter["print_flag()"]
    
    StructPrinter --> |"generates"| StructImpl["Struct Implementation<br>with Read/Write"]
    EnumPrinter --> |"generates"| EnumImpl["Enum Implementation<br>with TryFrom"]
    FlagPrinter --> |"generates"| FlagImpl["Flag Implementation<br>with bitflags!"]
    
    StructImpl --> Files["Generated Files"]
    EnumImpl --> Files
    FlagImpl --> Files
```

Sources:
- [wow_message_parser/src/rust_printer/mod.rs]()
- [wow_message_parser/src/rust_printer/structs/mod.rs]()
- [wow_message_parser/src/rust_printer/structs/print_tests.rs]()

### Documentation Generation

The `doc_printer` module generates Markdown documentation for all types defined in the WOWM files, including:

- Message and struct documentation
- Enum and flag value documentation
- Version support information
- Examples and usage notes

Sources:
- [wow_message_parser/src/doc_printer/mod.rs]()
- [wow_message_parser/src/doc_printer/container.rs]()
- [wow_message_parser/src/doc_printer/definer.rs]()

### Wireshark Dissector Generation

The system also generates Wireshark dissectors for packet analysis, allowing the inspection of WoW network traffic using standard tools.

### Base Data Generation

The `base_printer` module generates base game data structures like:

- Item definitions
- Spell definitions
- Game world data
- NPC and object definitions

Sources:
- [wow_message_parser/src/base_printer/mod.rs]()
- [wow_message_parser/src/base_printer/data/items.rs]()
- [wow_message_parser/src/base_printer/data/spells/mod.rs]()

## Version Support

The parser handles multiple versions of the World of Warcraft protocol, tracking which objects are available in which versions. This is managed through the tagging system:

```mermaid
classDiagram
    class AllVersions {
        <<enumeration>>
        Login(BTreeSet~LoginVersion~)
        World(BTreeSet~WorldVersion~)
    }
    
    class LoginVersion {
        <<enumeration>>
        Specific(u8)
        All
    }
    
    class WorldVersion {
        <<enumeration>>
        Major(u8)
        Minor(u8, u8)
        Patch(u8, u8, u8)
        Exact(u8, u8, u8, u16)
        All
        overlaps(other: WorldVersion)
        covers(other: WorldVersion)
    }
    
    class MajorWorldVersion {
        <<enumeration>>
        Vanilla
        BurningCrusade
        Wrath
        module_name()
        update_mask()
    }
    
    AllVersions --> LoginVersion
    AllVersions --> WorldVersion
    WorldVersion --> MajorWorldVersion : tries to convert to
```

Sources:
- [wow_message_parser/src/parser/types/version.rs]()
- [wow_message_parser/src/parser/types/parsed/parsed_tags.rs]()
- [wow_message_parser/src/parser/types/tags.rs]()

## Tests and Validation

The parser includes a comprehensive test suite to ensure correct functionality. Tests validate:

- Parsing of different message types
- Error handling
- Code generation
- Encoder/decoder round-trip tests

Sources:
- [wow_message_parser/src/test.rs]()
- [wow_message_parser/src/rust_printer/structs/print_tests.rs]()

## Conclusion

The Message Parser forms the foundation of the WoW Messages system, translating the human-readable WOWM language into functional code that can handle World of Warcraft network protocols. It provides a robust and extensible system for working with WoW network messages across multiple game versions, with support for both synchronous and asynchronous I/O patterns.

---

