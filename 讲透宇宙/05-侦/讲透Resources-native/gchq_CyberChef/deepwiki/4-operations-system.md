<!-- source: DeepWiki mcp.deepwiki.com · repo gchq/CyberChef · page 4 Operations System · fetched 2026-11-16 -->

# Operations System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Gruntfile.js](Gruntfile.js)
- [babel.config.js](babel.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/Chef.mjs](src/core/Chef.mjs)
- [src/core/ChefWorker.js](src/core/ChefWorker.js)
- [src/core/Ingredient.mjs](src/core/Ingredient.mjs)
- [src/core/Operation.mjs](src/core/Operation.mjs)
- [src/core/Recipe.mjs](src/core/Recipe.mjs)
- [src/core/config/Categories.json](src/core/config/Categories.json)
- [src/core/config/scripts/generateConfig.mjs](src/core/config/scripts/generateConfig.mjs)
- [src/core/config/scripts/generateOpsIndex.mjs](src/core/config/scripts/generateOpsIndex.mjs)
- [src/core/config/scripts/newMinorVersion.mjs](src/core/config/scripts/newMinorVersion.mjs)
- [src/core/operations/GetTime.mjs](src/core/operations/GetTime.mjs)
- [src/core/operations/RandomizeColourPalette.mjs](src/core/operations/RandomizeColourPalette.mjs)
- [src/core/operations/YARARules.mjs](src/core/operations/YARARules.mjs)
- [src/web/HTMLIngredient.mjs](src/web/HTMLIngredient.mjs)
- [src/web/index.js](src/web/index.js)
- [tests/node/tests/operations.mjs](tests/node/tests/operations.mjs)
- [tests/operations/index.mjs](tests/operations/index.mjs)
- [tests/operations/tests/YARA.mjs](tests/operations/tests/YARA.mjs)
- [webpack.config.js](webpack.config.js)

</details>



CyberChef provides over 300 operations spanning cryptography, data encoding, file analysis, network protocols, and text processing. This document provides an overview of the operation system architecture and the major categories of transformations available.

The operations system is built around a modular architecture where each operation is a self-contained transformation that can be chained together in recipes. Operations range from simple text encoding to complex cryptographic algorithms and file format analysis.

For detailed information about operation structure and UI, see [Operation Structure and UI](#4.1). For information about how operations are executed together, see [Data Processing Engine](#2.1).

## Operation Architecture Overview

Operations in CyberChef are built around a base `Operation` class that defines a consistent interface for data transformations. Each operation declares its input/output types, configuration parameters (called "ingredients"), and core transformation logic.

### Core Operation Structure

```mermaid
graph TD
    Operation["Operation Base Class"] --> Components["Core Components"]
    
    Components --> Name["name: Display name"]
    Components --> Module["module: Category grouping"]  
    Components --> Types["inputType/outputType: Data types"]
    Components --> Args["args[]: Configuration parameters"]
    Components --> Run["run(): Transformation logic"]
    
    Operation --> Categories["Operation Categories"]
    Categories --> Crypto["Cryptographic Operations<br/>AES, DES, RSA, Hashing"]
    Categories --> DataFormat["Data Format Operations<br/>Base64, Hex, JSON, XML"]
    Categories --> FileAnalysis["File Analysis Operations<br/>Extract, Parse, Detect"]
    Categories --> Network["Network Operations<br/>DNS, HTTP, IP analysis"]
    Categories --> Text["Text Processing<br/>Regex, Search, Transform"]
```

The operation system supports diverse transformation types, from simple text encoding to complex cryptographic operations and file format analysis.

Sources: [src/core/Operation.mjs:9-34](), [tests/node/tests/operations.mjs:23-36]()

## Major Operation Categories

CyberChef organizes operations into logical categories based on their functionality. Each category contains dozens of related operations that work with similar data types or solve related problems.

### Cryptographic Operations

Modern and historical cryptographic algorithms for encryption, decryption, and key derivation.

```mermaid
graph TD
    CryptoOps["Cryptographic Operations"] --> Modern["Modern Algorithms"]
    CryptoOps --> Historic["Historic Ciphers"]
    CryptoOps --> Hashing["Hashing Functions"]
    CryptoOps --> KeyDerivation["Key Derivation"]
    
    Modern --> AES["AES Encrypt/Decrypt<br/>AESDecrypt, AESEncrypt"]
    Modern --> Blowfish["blowfishEncrypt<br/>blowfishDecrypt"]
    Modern --> DES["DESEncrypt, DESDecrypt<br/>tripleDESEncrypt"]
    
    Historic --> ROT13["ROT13, Caesar Cipher"]
    Historic --> Atbash["atbashCipher"]
    Historic --> Affine["affineCipherEncode<br/>affineCipherDecode"]
    
    Hashing --> Standard["MD5, SHA1, SHA256<br/>SHA3, BLAKE2"]
    Hashing --> Specialized["HMAC, PBKDF2<br/>Argon2, bcrypt"]
```

Examples include `AESDecrypt`, `blowfishEncrypt`, `MD5`, `SHA256`, `HMAC`, `bcrypt`, and `scrypt` operations.

Sources: [src/core/config/Categories.json:89-174](), [tests/node/tests/operations.mjs:72-84](), [tests/node/tests/operations.mjs:186-214]()

### Data Format Operations

Operations for encoding, decoding, and converting between different data representations.

```mermaid
graph TD
    DataFormat["Data Format Operations"] --> TextEncoding["Text Encoding"]
    DataFormat --> BinaryFormat["Binary Formats"]
    DataFormat --> Structured["Structured Data"]
    
    TextEncoding --> Base64["toBase64, fromBase64"]
    TextEncoding --> Hex["toHex, fromHex"]
    TextEncoding --> URL["URL Encode/Decode"]
    
    BinaryFormat --> BCD["toBCD, fromBCD"]
    BinaryFormat --> Binary["fromBinary, toBinary"]
    BinaryFormat --> Decimal["fromDecimal, toDecimal"]
    
    Structured --> JSON["JSONBeautify, JSONMinify"]
    Structured --> XML["XMLBeautify, XMLMinify"]
    Structured --> BSON["BSONSerialise, BSONDeserialise"]
```

Examples include `toBase64`, `fromHex`, `JSONBeautify`, `URLDecode`, and format conversion operations.

Sources: [src/core/config/Categories.json:7-87](), [tests/node/tests/operations.mjs:33-34](), [tests/node/tests/operations.mjs:216-221]()

### File Analysis Operations

Operations for analyzing file formats, extracting metadata, and detecting file types.

```mermaid
graph TD
    FileAnalysis["File Analysis Operations"] --> Detection["File Type Detection"]
    FileAnalysis --> Extraction["Data Extraction"]
    FileAnalysis --> Metadata["Metadata Analysis"]
    
    Detection --> MagicBytes["scanForEmbeddedFiles<br/>File signature detection"]
    Detection --> FileType["Detect File Type"]
    
    Extraction --> Archives["Extract archive contents"]
    Extraction --> Embedded["Extract embedded files"]
    
    Metadata --> EXIF["removeEXIF<br/>Extract image metadata"]
    Metadata --> Headers["Parse file headers"]
```

Examples include `scanForEmbeddedFiles`, `removeEXIF`, and various file format parsers like `ELF Info`.

Sources: [src/core/config/Categories.json:284-332](), [tests/operations/index.mjs:70-78]()

### Network Operations

Operations for analyzing network protocols, parsing network data, and performing network-related transformations.

```mermaid
graph TD
    NetworkOps["Network Operations"] --> DNS["DNS Operations"]
    NetworkOps --> HTTP["HTTP Analysis"]
    NetworkOps --> IPAnalysis["IP Address Analysis"]
    
    DNS --> DNSLookup["DNS over HTTPS<br/>DNS queries"]
    
    HTTP --> Headers["Parse HTTP headers"]
    HTTP --> Cookies["Cookie analysis"]
    
    IPAnalysis --> IPFormat["changeIPFormat<br/>IP format conversion"]
    IPAnalysis --> SubnetCalc["Subnet calculations"]
    IPAnalysis --> NetBIOS["decodeNetBIOSName"]
```

Examples include `DNS over HTTPS`, `changeIPFormat`, and `decodeNetBIOSName` operations.

Sources: [src/core/config/Categories.json:247-282](), [tests/node/tests/operations.mjs:48-50]()

## Text Processing and Analysis Operations

Operations for manipulating, analyzing, and transforming text data.

```mermaid
graph TD
    TextOps["Text Processing Operations"] --> StringOps["String Manipulation"]
    TextOps --> RegexOps["Regular Expressions"]
    TextOps --> Analysis["Text Analysis"]
    TextOps --> Extraction["Data Extraction"]
    
    StringOps --> CaseOps["toCamelCase, toKebabCase<br/>toSnakeCase"]
    StringOps --> Escape["escapeString<br/>escapeUnicodeCharacters"]
    StringOps --> LineOps["addLineNumbers<br/>Sort, Reverse"]
    
    RegexOps --> FindReplace["findReplace"]
    RegexOps --> RegexMatch["regularExpression"]
    RegexOps --> Filter["filter operations"]
    
    Analysis --> Stats["Frequency analysis<br/>entropy, chiSquare"]
    Analysis --> Diff["diff operations"]
    Analysis --> Checksum["CRC, Adler32<br/>fletcher8Checksum"]
    
    Extraction --> ExtractData["extractDates<br/>Extract IP, Email, URLs"]
    Extraction --> Parse["Parse timestamps<br/>parseDateTime"]
```

Examples include `findReplace`, `entropy`, `extractDates`, `frequencyDistribution`, and `chiSquare` operations.

Sources: [src/core/config/Categories.json:334-432](), [tests/node/tests/operations.mjs:62-65](), [tests/node/tests/operations.mjs:67-70]()

## Specialized Operation Categories

### Mathematical and Utility Operations

```mermaid
graph TD
    MathUtils["Mathematical & Utility Operations"] --> Math["Mathematical Operations"]
    MathUtils --> Conversion["Unit Conversion"] 
    MathUtils --> Comparison["Comparison Operations"]
    
    Math --> Arithmetic["ADD, divide<br/>Basic arithmetic"]
    Math --> Bitwise["bitShiftLeft, bitShiftRight<br/>XOR, AND, OR"]
    
    Conversion --> Units["convertArea, convertMass<br/>convertSpeed, convertDistance"]
    Conversion --> DataUnits["convertDataUnits"]
    
    Comparison --> HashCompare["compareCTPHHashes<br/>compareSSDEEPHashes"]
    Comparison --> TextCompare["countOccurrences<br/>String comparison"]
```

Examples include `ADD`, `XOR`, `divide`, `convertArea`, and `compareCTPHHashes` operations.

Sources: [src/core/config/Categories.json:213-245](), [tests/node/tests/operations.mjs:44-60](), [tests/node/tests/operations.mjs:120-128]()

### Security and Analysis Tools

Advanced security analysis operations including YARA rules, vulnerability scanning, and specialized analysis tools.

```mermaid
graph TD
    SecurityOps["Security & Analysis Operations"] --> PatternMatch["Pattern Matching"]
    SecurityOps --> Forensics["Digital Forensics"]
    SecurityOps --> Validation["Data Validation"]
    
    PatternMatch --> YARA["YARARules<br/>Pattern detection"]
    PatternMatch --> Strings["strings operation<br/>Extract readable strings"]
    
    Forensics --> HashAnalysis["analyzeHash<br/>Hash identification"]
    Forensics --> FileCarving["File carving operations"]
    
    Validation --> UUID["generateUUID, analyseUUID"]
    Validation --> Checksums["CTPH, SSDEEP<br/>Integrity verification"]
```

Examples include `YARARules`, `analyzeHash`, `analyseUUID`, `CTPH`, and `strings` operations.

Sources: [src/core/config/Categories.json:434-450](), [tests/node/tests/operations.mjs:103-118](), [tests/operations/index.mjs:20-21]()

## Operation Configuration and Parameters

Operations use an "ingredient" system to define their configuration parameters. These ingredients automatically generate appropriate UI controls and handle parameter validation.

### Parameter Types and UI Controls

```mermaid
graph TD
    Ingredients["Operation Ingredients"] --> ParamTypes["Parameter Types"]
    
    ParamTypes --> BasicTypes["Basic Input Types"]
    ParamTypes --> SelectTypes["Selection Types"]
    ParamTypes --> AdvancedTypes["Advanced Types"]
    
    BasicTypes --> StringInput["string: Text input fields"]
    BasicTypes --> NumberInput["number: Numeric input"]
    BasicTypes --> BooleanInput["boolean: Checkboxes"]
    BasicTypes --> TextArea["text: Multi-line textarea"]
    
    SelectTypes --> OptionSelect["option: Dropdown selection"]
    SelectTypes --> EditableOption["editableOption: Editable dropdown"]
    SelectTypes --> PopulateOption["populateOption: Auto-populate"]
    
    AdvancedTypes --> ToggleString["toggleString: Multi-format input"]
    AdvancedTypes --> ArgSelector["argSelector: Conditional parameters"]
```

### Example Operation Configurations

| Operation | Key Parameters | Parameter Types |
|-----------|----------------|-----------------|
| `AESDecrypt` | Key, IV, Mode | toggleString, toggleString, option |
| `Bifid Cipher Encode` | Keyword | string |
| `Bcrypt` | Rounds | number |
| `YARARules` | Rules | text |

Sources: [src/web/HTMLIngredient.mjs:54-161](), [tests/node/tests/operations.mjs:72-84](), [tests/node/tests/operations.mjs:136-141](), [src/core/operations/YARARules.mjs:29-67]()

## Runtime Operation Execution

### Recipe Integration

Operations are executed within the context of a `Recipe`, which manages the sequence of transformations and data flow between operations.

```mermaid
sequenceDiagram
    participant Recipe as "Recipe"
    participant OpList as "opList[]"
    participant Operation as "Operation Instance"
    participant Dish as "Dish (Data Container)"
    
    Recipe->>Recipe: _hydrateOpList()
    Recipe->>OpList: Load operation modules
    OpList-->>Recipe: Hydrated operations
    
    loop For each operation
        Recipe->>Operation: Check disabled/breakpoint
        Recipe->>Dish: dish.get(op.inputType)
        Dish-->>Recipe: Formatted input
        Recipe->>Operation: op.run(input, args)
        Operation-->>Recipe: Output data
        Recipe->>Dish: dish.set(output, op.outputType)
    end
```

Sources: [src/core/Recipe.mjs:61-84](), [src/core/Recipe.mjs:183-234]()

### Error Handling

The operations system includes structured error handling through `OperationError` for user-facing errors and graceful degradation.

```mermaid
graph TD
    OpRun["Operation.run()"] --> TryCatch["try/catch block"]
    TryCatch --> OperationError["OperationError<br/>User-facing message"]
    TryCatch --> DishError["DishError<br/>Data type issue"]
    TryCatch --> GenericError["Generic Error<br/>Unexpected failure"]
    
    OperationError --> DisplayError["Display to user"]
    DishError --> DisplayError
    GenericError --> EnhanceError["Add operation context"]
    EnhanceError --> DisplayError
```

Sources: [src/core/Recipe.mjs:235-254](), [src/core/errors/OperationError.mjs:8-10]()

## UI Integration

### Operation Rendering

Operations are rendered in the web UI through `HTMLOperation` and `HTMLIngredient` classes that convert operation definitions into interactive form elements.

```mermaid
graph TD
    Operation["Operation Definition"] --> HTMLOperation["HTMLOperation"]
    HTMLOperation --> OperationHTML["Operation HTML Container"]
    
    ArgsArray["args[]"] --> HTMLIngredient["HTMLIngredient instances"]
    HTMLIngredient --> FormControls["HTML Form Controls"]
    
    OperationHTML --> OpTitle["Operation Title"]
    OperationHTML --> Ingredients["Ingredients Container"]
    OperationHTML --> RecipeIcons["Recipe Icons"]
    
    Ingredients --> FormControls
    FormControls --> TextInputs["Text Inputs"]
    FormControls --> Dropdowns["Select Dropdowns"]  
    FormControls --> Checkboxes["Boolean Checkboxes"]
    FormControls --> Textareas["Multi-line Text"]
```

Sources: [src/web/HTMLIngredient.mjs:49-161](), [src/web/index.js:19-21]()

### Operation State Management

Operation state changes in the UI trigger recipe execution through the application's event handling system.

```mermaid
sequenceDiagram
    participant User as "User Interaction"
    participant HTMLIngredient as "HTMLIngredient"
    participant App as "App / Manager"
    participant ChefWorker as "ChefWorker"
    participant Recipe as "Recipe"
    
    User->>HTMLIngredient: Change ingredient value
    HTMLIngredient->>App: Update State
    App->>ChefWorker: postMessage({action: 'bake'})
    ChefWorker->>Recipe: execute(dish)
```

Sources: [src/core/ChefWorker.js:53-56](), [src/core/ChefWorker.js:98-133](), [src/web/HTMLIngredient.mjs:21-41]()

---

