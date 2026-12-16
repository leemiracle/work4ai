<!-- source: DeepWiki mcp.deepwiki.com · repo guidance-ai/guidance · page 5 JSON and Structured Output · fetched 2026-11-19 -->

# JSON and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guidance/library/_json.py](guidance/library/_json.py)
- [guidance/library/_pydantic.py](guidance/library/_pydantic.py)
- [guidance/library/_sequences.py](guidance/library/_sequences.py)
- [tests/unit/library/test_pydantic.py](tests/unit/library/test_pydantic.py)
- [tests/unit/library/test_sequences.py](tests/unit/library/test_sequences.py)

</details>



## Purpose and Scope

This document explains how to use the Guidance library to generate structured data, specifically JSON output, from language models. The Guidance framework provides mechanisms to constrain language model generation to ensure valid syntax and structure, which is critical for downstream processing of model outputs.

While traditional prompting approaches may result in malformed JSON, Guidance guarantees syntactically valid output by using grammar-based constraints. This page covers the core `json()` function, integration with JSON schemas and Pydantic models, and best practices for generating structured outputs.

Sources: [guidance/library/_json.py:1-146]()

## JSON Generation Overview

JSON and Structured Output Generation Flow

```mermaid
graph TD
    subgraph "Schema Input"
        jsonSchema["JSON Schema Object"]
        pydanticModel["pydantic.BaseModel"]
        typeAdapter["pydantic.TypeAdapter"]
    end
    
    subgraph "Schema Processing"
        jsonFunc["json() function"]
        pydanticToJson["pydantic_to_json_schema()"]
        llgOptions["LLGJsonCompileOptions"]
    end
    
    subgraph "Grammar Generation"
        jsonNode["JsonNode"]
        ruleNode["RuleNode"]
        astGeneration["AST Generation"]
    end
    
    subgraph "Execution"
        parsingEngine["TokenParser/ByteParser"]
        llguidance["llguidance.LLInterpreter"]
        modelGeneration["Model Generation"]
        validJson["Valid JSON Output"]
    end
    
    jsonSchema --> jsonFunc
    pydanticModel --> pydanticToJson
    typeAdapter --> pydanticToJson
    pydanticToJson --> jsonFunc
    jsonFunc --> llgOptions
    jsonFunc --> jsonNode
    jsonNode --> ruleNode
    ruleNode --> astGeneration
    astGeneration --> parsingEngine
    parsingEngine --> llguidance
    llguidance --> modelGeneration
    modelGeneration --> validJson
```

The `json()` function at [guidance/library/_json.py:13-140]() translates JSON schemas or Pydantic models into `JsonNode` AST elements with `LLGJsonCompileOptions` configuration. These nodes become part of the grammar system that constrains language model generation to produce syntactically valid JSON through the llguidance parsing engine.

Sources: [guidance/library/_json.py:13-140](), [guidance/library/_pydantic.py:28-35](), [guidance/_ast.py]()

## Core Components

JSON Generation System Architecture

```mermaid
classDiagram
    class json_function {
        +name: Optional[str]
        +schema: Union[None, str, JSONSchema, Type[BaseModel], TypeAdapter]
        +temperature: Optional[float]
        +max_tokens: Optional[int]
        +separators: Optional[tuple[str, str]]
        +whitespace_flexible: bool
        +whitespace_pattern: Optional[str]
        +lenient: bool
        +Returns RuleNode
    }
    
    class JsonNode {
        +schema: dict
        +llg_options: LLGJsonCompileOptions
        +_llguidance_validate()
        +match()
    }
    
    class LLGJsonCompileOptions {
        +whitespace_flexible: bool
        +whitespace_pattern: Optional[str]
        +item_separator: str
        +key_separator: str
        +coerce_one_of: bool
        +lenient: bool
    }
    
    class RuleNode {
        +name: str
        +value: GrammarNode
        +capture()
        +with_temperature()
        +token_limit()
    }
    
    class pydantic_to_json_schema {
        +GenerateJsonSchemaSafe
        +model_json_schema()
        +json_schema()
    }
    
    class GenerateJsonSchemaSafe {
        +generate_inner()
        +validates non-string keys
    }
    
    json_function --> JsonNode: creates
    json_function --> LLGJsonCompileOptions: configures
    json_function --> RuleNode: wraps in
    json_function --> pydantic_to_json_schema: uses for conversion
    JsonNode --> LLGJsonCompileOptions: configured by
    pydantic_to_json_schema --> GenerateJsonSchemaSafe: uses
```

### The `json()` Function

The `json()` function at [guidance/library/_json.py:13-140]() is the primary interface for generating structured JSON output. It processes input schemas and creates a `JsonNode` wrapped in a `RuleNode` with optional constraints:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `name` | `Optional[str]` | Variable name for capturing output | `None` |
| `schema` | `Union[None, str, JSONSchema, Type[BaseModel], TypeAdapter]` | Structure definition | `None` |
| `temperature` | `Optional[float]` | Generation randomness control | `None` |
| `max_tokens` | `Optional[int]` | Token limit constraint | `None` |
| `separators` | `Optional[tuple[str, str]]` | JSON formatting separators | `(", ", ": ")` |
| `whitespace_flexible` | `bool` | Allow flexible whitespace | `False` |
| `whitespace_pattern` | `Optional[str]` | Custom whitespace regex | `None` |
| `lenient` | `bool` | Lenient parsing mode | `False` |

The function returns a `RuleNode` containing a `JsonNode` configured with `LLGJsonCompileOptions` at [guidance/library/_json.py:101-108]().

Sources: [guidance/library/_json.py:13-29](), [guidance/library/_json.py:101-108](), [guidance/library/_json.py:129-140]()

### JSON Schema Support

JSON schemas define the structure, types, and constraints for the generated JSON. The function supports:

- Type constraints (string, number, boolean, object, array)
- Enum values for specific options
- Object properties and required fields
- Array item definitions

Sources: [guidance/library/_json.py:35-74](), [notebooks/guaranteeing_valid_syntax.ipynb:182-195]()

### Pydantic Integration

Pydantic models offer a Python-native way to define JSON structures with type annotations. Guidance converts Pydantic models to JSON schemas internally.

- Supports standard Pydantic models
- Works with `TypeAdapter` for typing primitives
- Handles nested models and complex structures

Sources: [guidance/library/_json.py:84-92](), [guidance/library/_pydantic.py:1-36]()

## Basic Usage

### JSON Generation Process

The `json()` function at [guidance/library/_json.py:13-140]() creates structured output through the following process:

1. **Schema Processing**: Input schemas (JSON schema objects, Pydantic models, or TypeAdapters) are normalized
2. **Options Configuration**: `LLGJsonCompileOptions` are set based on function parameters
3. **Node Creation**: A `JsonNode` is created with the schema and options
4. **Rule Wrapping**: The `JsonNode` is wrapped in a `RuleNode` with optional constraints
5. **Generation**: The model generates JSON conforming to the grammar constraints

### Schema Input Types

The function accepts multiple schema input formats as defined at [guidance/library/_json.py:16-22]():

| Input Type | Processing Method | Example Usage |
|------------|-------------------|---------------|
| `None` | Any valid JSON | `json(name="any_json")` |
| `dict` | Direct JSON schema | `json(schema={"type": "object"})` |
| `str` | Parsed JSON schema | `json(schema='{"type": "string"}')` |
| `pydantic.BaseModel` | Converted via `pydantic_to_json_schema()` | `json(schema=MyModel)` |
| `pydantic.TypeAdapter` | Converted via `pydantic_to_json_schema()` | `json(schema=TypeAdapter(list[int]))` |

### Boolean Schema Handling

Special handling for boolean schemas at [guidance/library/_json.py:73-77]():
- `schema=False`: Raises `ValueError` (unsatisfiable)
- `schema=True`: Equivalent to `schema={}` (any valid JSON)

Sources: [guidance/library/_json.py:13-22](), [guidance/library/_json.py:73-86]()

## Schema-Based Generation

```mermaid
graph TD
    subgraph "Schema Definition"
        jsonSchema["JSON Schema"]
        pydanticModel["Pydantic Model"]
    end
    
    subgraph "Intermediate Representation"
        internalSchema["Grammar Structure"]
        constraints["Type & Format Constraints"]
    end
    
    subgraph "Generation Enforcement"
        tokenConstraints["Token-level Constraints"]
        structureValidation["Structure Validation"]
    end
    
    jsonSchema --> internalSchema
    pydanticModel --> internalSchema
    internalSchema --> constraints
    constraints --> tokenConstraints
    constraints --> structureValidation
```

### Schema Components

| Schema Property | Description | Example |
|-----------------|-------------|---------|
| `type` | Defines the data type | `"type": "string"` |
| `properties` | Object property definitions | `"properties": {"name": {"type": "string"}}` |
| `items` | Array item definitions | `"items": {"type": "integer"}` |
| `enum` | Restricted value set | `"enum": ["red", "green", "blue"]` |
| `required` | Required object properties | `"required": ["id", "name"]` |

Sources: [notebooks/guaranteeing_valid_syntax.ipynb:182-199]()

### Schema Conversion

The `pydantic_to_json_schema()` function at [guidance/library/_pydantic.py:28-35]() handles conversion from Pydantic models to JSON schemas:

| Input Type | Conversion Method | Implementation |
|------------|-------------------|----------------|
| `pydantic.BaseModel` | `model_json_schema()` | Uses `GenerateJsonSchemaSafe` |
| `pydantic.TypeAdapter` | `json_schema()` | Uses `GenerateJsonSchemaSafe` |

The `GenerateJsonSchemaSafe` class at [guidance/library/_pydantic.py:7-25]() extends Pydantic's schema generation to catch unsupported features:

- **Non-string keys**: Raises `TypeError` for dictionary keys that aren't strings, since JSON only supports string keys
- **Type validation**: Ensures generated schemas are compatible with JSON generation constraints

The conversion process at [guidance/library/_json.py:78-86]() handles multiple input formats:
- JSON schema strings are parsed with `json.loads()`
- Pydantic models/adapters are converted via `pydantic_to_json_schema()`
- Schema objects are used directly after validation

Sources: [guidance/library/_pydantic.py:7-25](), [guidance/library/_pydantic.py:28-35](), [guidance/library/_json.py:78-86]()

### Schema Validation

The validation process at [guidance/library/_json.py:122-127]() uses the llguidance backend to verify schema compatibility:

- **Pre-generation validation**: The `JsonNode._llguidance_validate()` method checks if the schema can be properly compiled
- **Error catching**: Identifies unsupported schema features or invalid constraints before generation starts
- **Backend compatibility**: Ensures the schema works with the llguidance parsing engine

The validation flag `VALIDATE = True` at [guidance/library/_json.py:122]() enables this checking, though it's noted that this may not always match the actual backend being used.

Sources: [guidance/library/_json.py:122-127]()

## Pydantic Integration

Pydantic Model to JSON Schema Conversion Flow

```mermaid
graph TD
    subgraph "Pydantic Input Types"
        baseModel["pydantic.BaseModel subclass"]
        typeAdapter["pydantic.TypeAdapter instance"]
    end
    
    subgraph "Schema Generation"
        pydanticToJsonSchema["pydantic_to_json_schema()"]
        generateJsonSchemaSafe["GenerateJsonSchemaSafe"]
        modelJsonSchema["model_json_schema()"]
        adapterJsonSchema["json_schema()"]
    end
    
    subgraph "Validation & Safety"
        keyTypeCheck["Non-string key detection"]
        typeError["TypeError for invalid keys"]
        validatedSchema["Validated JSON Schema"]
    end
    
    subgraph "JSON Generation"
        jsonFunction["json() function"]
        jsonNode["JsonNode with schema"]
        generatedOutput["Valid JSON output"]
    end
    
    baseModel --> pydanticToJsonSchema
    typeAdapter --> pydanticToJsonSchema
    pydanticToJsonSchema --> generateJsonSchemaSafe
    generateJsonSchemaSafe --> modelJsonSchema
    generateJsonSchemaSafe --> adapterJsonSchema
    modelJsonSchema --> keyTypeCheck
    adapterJsonSchema --> keyTypeCheck
    keyTypeCheck --> typeError
    keyTypeCheck --> validatedSchema
    validatedSchema --> jsonFunction
    jsonFunction --> jsonNode
    jsonNode --> generatedOutput
```

### Schema Generation Process

The `pydantic_to_json_schema()` function at [guidance/library/_pydantic.py:28-35]() handles two input types:

1. **BaseModel classes**: Uses `schema.model_json_schema(schema_generator=GenerateJsonSchemaSafe)`
2. **TypeAdapter instances**: Uses `schema.json_schema(schema_generator=GenerateJsonSchemaSafe)`

### Safety Validation

The `GenerateJsonSchemaSafe` class at [guidance/library/_pydantic.py:7-25]() extends Pydantic's `GenerateJsonSchema` to catch incompatible schemas:

- **Dictionary key validation**: Checks `schema["keys_schema"]["type"]` for non-string keys
- **JSON compatibility**: Raises `TypeError` with message "JSON does not support non-string keys, got type {key_type}"
- **Schema structure preservation**: Calls `super().generate_inner(schema)` for valid schemas

This prevents runtime errors during JSON generation by catching type incompatibilities at schema conversion time.

Sources: [guidance/library/_pydantic.py:7-25](), [guidance/library/_pydantic.py:28-35](), [tests/unit/library/test_pydantic.py:173-183]()

### Complex Model Features

Guidance supports advanced Pydantic features as demonstrated in the test suite:

#### Nested Models
Test cases at [tests/unit/library/test_pydantic.py:103-116]() show support for deeply nested `BaseModel` structures with default factories and field customization.

#### Discriminated Unions
The `TestDiscriminatedUnion` class at [tests/unit/library/test_pydantic.py:255-294]() validates support for:
- Multiple discriminated union types with `Literal` type fields
- `Field(..., discriminator="type")` configuration
- Proper validation of required discriminator fields

#### Generic Models
The `TestGeneric` class at [tests/unit/library/test_pydantic.py:215-253]() demonstrates:
- `Generic[T]` type variable support
- Parameterized generic types like `SimpleGeneric[int]`
- Type validation for generic constraints

#### Container Types
Test coverage includes:
- **Tuples**: Variadic (`Tuple[int, ...]`), homogeneous, and heterogeneous at [tests/unit/library/test_pydantic.py:142-165]()
- **Lists**: Nested object lists at [tests/unit/library/test_pydantic.py:186-200]()
- **Dictionaries**: String-keyed dictionaries with object values at [tests/unit/library/test_pydantic.py:168-183]()

#### Literal Types
Support for `Literal` values with multiple types (string, int, bool) as shown at [tests/unit/library/test_pydantic.py:136-139]().

Sources: [tests/unit/library/test_pydantic.py:103-116](), [tests/unit/library/test_pydantic.py:136-165](), [tests/unit/library/test_pydantic.py:186-213](), [tests/unit/library/test_pydantic.py:215-253](), [tests/unit/library/test_pydantic.py:255-294]()

## Advanced Features

### Customizing Output Format

The `LLGJsonCompileOptions` configuration at [guidance/library/_json.py:101-108]() controls JSON formatting:

| Parameter | Type | Description | Default Logic |
|-----------|------|-------------|---------------|
| `separators` | `tuple[str, str]` | (item_separator, key_separator) | `(", ", ": ")` or `(",", ":")` if flexible |
| `whitespace_flexible` | `bool` | Allow flexible whitespace | `False`, set to `True` if `whitespace_pattern` provided |
| `whitespace_pattern` | `Optional[str]` | Custom whitespace regex | `None` |
| `lenient` | `bool` | Lenient parsing mode | `False` |
| `coerce_one_of` | `bool` | Coerce oneOf schemas | `True` (hardcoded) |

#### Separator Logic

The separator selection at [guidance/library/_json.py:91-99]() follows this logic:
- If `whitespace_flexible` or `whitespace_pattern` is set: use compact separators `(",", ":")`
- Otherwise: use spaced separators `(", ", ": ")`
- Custom separators must be a tuple of exactly 2 strings

#### Options Object Creation

The `LLGJsonCompileOptions` object is created at [guidance/library/_json.py:101-108]() with all formatting parameters and passed to the `JsonNode` constructor at [guidance/library/_json.py:117-120]().

Sources: [guidance/library/_json.py:88-99](), [guidance/library/_json.py:101-108](), [guidance/library/_json.py:117-120]()

### Generation Control

The `json()` function applies generation constraints through the `RuleNode` wrapper at [guidance/library/_json.py:134-140]():

| Control Parameter | Implementation | Function Used |
|-------------------|----------------|---------------|
| `temperature` | `with_temperature(rule, temperature)` | Controls randomness in generation |
| `max_tokens` | `token_limit(rule, max_tokens)` | Sets maximum token generation limit |
| `name` | `capture(rule, name)` | Captures output in named variable |

#### Application Order

The constraint application follows this sequence at [guidance/library/_json.py:134-140]():
1. **Temperature**: Applied first if specified
2. **Token limit**: Applied second if specified  
3. **Capture**: Applied last if name is provided

This creates a layered `RuleNode` structure where each constraint wraps the previous one, ensuring proper precedence and execution order.

Sources: [guidance/library/_json.py:134-140](), [guidance/_grammar.py]()

## Sequence Operations for Arrays

The sequence operations in [guidance/library/_sequences.py:1-31]() provide fine-grained control over array-like structures:

| Function | Implementation | Use Case |
|----------|----------------|----------|
| `sequence()` | `repeat(value, min=min_length, max=max_length)` | Variable-length sequences |
| `exactly_n_repeats()` | `repeat(value, min=n_repeats, max=n_repeats)` | Fixed-length sequences |
| `at_most_n_repeats()` | `repeat(value, min=0, max=n_repeats)` | Bounded sequences |
| `one_or_more()` | `repeat(value, min=1)` | Non-empty sequences |
| `zero_or_more()` | `repeat(value, min=0)` | Optional sequences |

### Testing Coverage

The test suite at [tests/unit/library/test_sequences.py:9-257]() validates:

- **Exact repetition**: `TestExactlynRepeats` class tests fixed-count generation
- **Bounded repetition**: `TestAtMostnRepeats` class tests upper-bound constraints  
- **Flexible sequences**: `TestSequence` class tests min/max length combinations
- **Selection integration**: Tests with `select()` function for constrained choices
- **Failure modes**: Validation of constraint violations and error boundaries

These operations work with JSON schemas by providing array length constraints beyond basic JSON schema capabilities.

Sources: [guidance/library/_sequences.py:7-30](), [tests/unit/library/test_sequences.py:9-40](), [tests/unit/library/test_sequences.py:42-76](), [tests/unit/library/test_sequences.py:79-257]()

## Best Practices

### Ensuring Valid Output

1. **Provide Clear Schemas**: The more specific your schema, the better the output
2. **Use Enums for Constrained Values**: Limit choices to valid options
3. **Test with Schema Validation**: Validate generated output against your schema
4. **Handle Optional Fields Explicitly**: Use `Optional[Type]` in Pydantic models

### Performance Considerations

1. **Schema Complexity**: More complex schemas may slow down generation
2. **Token Limits**: Set appropriate `max_tokens` to prevent excessive generation
3. **Temperature**: Lower temperature (0.0-0.3) generally produces more consistent structured output

### Error Handling

1. **Schema Validation**: Guidance validates schemas before generation
2. **Warnings**: Pay attention to warnings about unsupported features
3. **Lenient Mode**: Use `lenient=True` for more permissive generation, but be cautious

Sources: [guidance/library/_json.py:121-133](), [notebooks/guaranteeing_valid_syntax.ipynb:214-217]()

## Complete Example Workflow

```mermaid
graph TD
    subgraph "Schema Definition"
        defineSchema["Define Schema\n(JSON or Pydantic)"]
    end
    
    subgraph "Model Setup"
        initModel["Initialize Language Model"]
    end
    
    subgraph "Generation"
        setupPrompt["Setup Context/Prompt"]
        addJsonGen["Add json() Generation"]
        execute["Execute Generation"]
    end
    
    subgraph "Result Processing"
        accessResult["Access Result via Name"]
        parseJSON["Parse JSON String"]
        validateOutput["Validate Output"]
        useData["Use Structured Data"]
    end
    
    defineSchema --> addJsonGen
    initModel --> setupPrompt
    setupPrompt --> addJsonGen
    addJsonGen --> execute
    execute --> accessResult
    accessResult --> parseJSON
    parseJSON --> validateOutput
    validateOutput --> useData
```

This workflow illustrates the complete process from schema definition to using the structured output in downstream applications, ensuring valid JSON throughout.

Sources: [notebooks/guaranteeing_valid_syntax.ipynb:39-166]()

---

