<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 3 Schema System · fetched 2026-11-28 -->

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guardrails/datatypes.py](guardrails/datatypes.py)
- [guardrails/schema/__init__.py](guardrails/schema/__init__.py)
- [guardrails/utils/pydantic_utils.py](guardrails/utils/pydantic_utils.py)
- [tests/unit_tests/test_datatypes.py](tests/unit_tests/test_datatypes.py)
- [tests/unit_tests/test_skeleton.py](tests/unit_tests/test_skeleton.py)

</details>



The Schema System defines the structure and constraints for LLM outputs in guardrails-ai. It accepts schema definitions in three formats (RAIL XML, Pydantic models, or string-based schemas) and transforms them into a unified internal representation used by the validation pipeline. This system bridges user-facing schema declarations with the runtime validation engine.

For information about how schemas are used during validation execution, see [Core Validation System](#2). For schema-based prompt generation, see [Guard and AsyncGuard](#2.1).

---

## Schema System Architecture

The Schema System follows a multi-stage transformation pipeline that converts various input formats into a standardized internal representation.

```mermaid
graph TB
    subgraph "Input Formats"
        RAIL["RAIL XML<br/>Declarative schema"]
        Pydantic["Pydantic BaseModel<br/>Python type hints"]
        String["String Schema<br/>Simple validators"]
    end
    
    subgraph "Parsing Layer"
        RAILParser["rail_string_to_schema()<br/>XML parsing"]
        PydanticInspector["Pydantic introspection<br/>Model analysis"]
        StringCompiler["String compilation<br/>Direct mapping"]
    end
    
    subgraph "Internal Representation"
        ProcessedSchema["ProcessedSchema<br/>Unified format"]
        JSONSchema["json_schema<br/>Type structure"]
        ValidatorMap["validator_map<br/>property_path -> validators"]
        OutputSchema["output_schema<br/>Type definitions"]
    end
    
    subgraph "Consumers"
        PromptGen["Prompt Generation<br/>LLM instructions"]
        ValidationPipeline["Validation Pipeline<br/>Runtime checks"]
        OpenAIFunc["OpenAI Functions<br/>Function calling"]
        TypeCoercion["coerce_types()<br/>Type conversion"]
    end
    
    RAIL --> RAILParser
    Pydantic --> PydanticInspector
    String --> StringCompiler
    
    RAILParser --> ProcessedSchema
    PydanticInspector --> ProcessedSchema
    StringCompiler --> ProcessedSchema
    
    ProcessedSchema --> JSONSchema
    ProcessedSchema --> ValidatorMap
    ProcessedSchema --> OutputSchema
    
    JSONSchema --> PromptGen
    ValidatorMap --> ValidationPipeline
    OutputSchema --> OpenAIFunc
    JSONSchema --> TypeCoercion
```

**Sources:** [guardrails/schema/:1-10](), [tests/unit_tests/test_skeleton.py:280-290]()

---

## Type System and Registry

The Schema System maintains a unified type registry that combines simple types from the API client with RAIL-specific types.

### Types Registry

The `types_registry` aggregates all supported data types from two sources:

| Source | Types Included | Purpose |
|--------|---------------|---------|
| `SimpleTypes` | Basic JSON types | Standard data types from guardrails-api-client |
| `RailTypes` | RAIL-specific types | Extended types for RAIL schema definitions |

```python
# From guardrails/datatypes.py
types_registry: List[str] = [
    *[st.value for st in SimpleTypes],
    *[rt.value for rt in RailTypes],
]
```

This registry is used throughout the system to validate type specifications in schemas and ensure type consistency during validation.

**Sources:** [guardrails/datatypes.py:1-11]()

---

## RAIL Schema Format

RAIL (Reliable AI Markup Language) provides an XML-based declarative syntax for defining output schemas with inline validation rules.

### RAIL Element Types

```mermaid
graph LR
    subgraph "Primitive Types"
        StringElem["&lt;string&gt;<br/>Text data"]
        IntegerElem["&lt;integer&gt;<br/>Whole numbers"]
        FloatElem["&lt;float&gt;<br/>Decimal numbers"]
        BooleanElem["&lt;boolean&gt;<br/>True/false"]
    end
    
    subgraph "Container Types"
        ObjectElem["&lt;object&gt;<br/>Key-value pairs"]
        ListElem["&lt;list&gt;<br/>Ordered sequences"]
    end
    
    subgraph "Advanced Types"
        ChoiceElem["&lt;choice&gt;<br/>Discriminated unions"]
        CaseElem["&lt;case&gt;<br/>Union variants"]
    end
    
    ObjectElem --> StringElem
    ObjectElem --> IntegerElem
    ObjectElem --> ObjectElem
    
    ListElem --> StringElem
    ListElem --> ObjectElem
    
    ChoiceElem --> CaseElem
    CaseElem --> ObjectElem
    CaseElem --> ListElem
```

**Sources:** [tests/unit_tests/test_skeleton.py:13-290]()

### RAIL Syntax Elements

#### Basic Structure

```xml
<rail version="0.1">
    <output>
        <string name="field_name" />
        <integer name="count" />
        <float name="score" />
    </output>
</rail>
```

#### Objects and Nesting

Objects define structured data with named properties:

```xml
<object name="user">
    <string name="username" />
    <integer name="age" />
</object>
```

**Sources:** [tests/unit_tests/test_skeleton.py:22-25]()

#### Lists

Lists define sequences of elements. They can contain primitives or complex objects:

```xml
<!-- List of primitives -->
<list name="tags">
    <string />
</list>

<!-- List of objects -->
<list name="users">
    <object>
        <string name="name" />
        <integer name="age" />
    </object>
</list>
```

**Sources:** [tests/unit_tests/test_skeleton.py:15-19](), [tests/unit_tests/test_skeleton.py:26-32]()

#### Choice Elements (Discriminated Unions)

Choice elements represent discriminated unions where one of several cases is selected based on a discriminator field:

```xml
<choice name="action" discriminator="action_type" on-fail-choice="exception">
    <case name="fight">
        <string name="fight_move" 
                validators="valid-choices: {['punch','kick','headbutt']}" />
    </case>
    <case name="flight">
        <string name="flight_direction" 
                validators="valid-choices: {['north','south','east','west']}" />
        <integer name="flight_speed" />
    </case>
</choice>
```

The discriminator field (`action_type` in this example) determines which case structure to validate against.

**Sources:** [tests/unit_tests/test_skeleton.py:86-108]()

### Validator Attachment in RAIL

Validators are attached to fields using the `validators` attribute with a specific syntax:

```xml
<string name="email"
        validators="valid-email on-fail-email=exception" />

<integer name="age"
         validators="valid-range: {[0, 120]} on-fail-valid-range=fix" />

<string name="category"
        validators="valid-choices: {['a','b','c']}"
        on-fail-valid-choices="exception" />
```

The validator string format is: `validator-name: args on-fail-validator=action`

Complex arguments (lists, dicts, numbers) are enclosed in braces `{}`:

```xml
validators="test-validator: {[1, 2, 3]} a b"
validators="test-validator: {{'key': 'value'}} arg1 arg2"
```

**Sources:** [tests/unit_tests/test_datatypes.py:19-43](), [tests/unit_tests/test_skeleton.py:91-105]()

### Field Attributes

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `name` | Field identifier | `name="username"` |
| `required` | Optional field flag | `required="false"` |
| `validators` | Validation rules | `validators="valid-email"` |
| `on-fail-*` | Per-validator failure action | `on-fail-valid-email="fix"` |
| `discriminator` | Choice discriminator field | `discriminator="type"` |
| `on-fail-choice` | Choice validation failure action | `on-fail-choice="exception"` |

**Sources:** [tests/unit_tests/test_skeleton.py:210-232]()

---

## Schema Transformation Pipeline

### RAIL to Internal Schema

The transformation from RAIL XML to internal representation follows this flow:

```mermaid
graph TB
    RAILString["RAIL XML String"]
    
    subgraph "rail_string_to_schema()"
        Parse["XML Parsing"]
        Extract["Element Extraction"]
        BuildSchema["Schema Building"]
    end
    
    ProcessedSchema["ProcessedSchema"]
    
    subgraph "ProcessedSchema Components"
        JSONSchema["json_schema:<br/>Type structure"]
        ValidatorMap["validator_map:<br/>Field validators"]
        OutputSchema["output_schema:<br/>Type definitions"]
    end
    
    RAILString --> Parse
    Parse --> Extract
    Extract --> BuildSchema
    BuildSchema --> ProcessedSchema
    
    ProcessedSchema --> JSONSchema
    ProcessedSchema --> ValidatorMap
    ProcessedSchema --> OutputSchema
```

The `rail_string_to_schema()` function parses RAIL XML and produces a `ProcessedSchema` object containing:
- **json_schema**: JSON Schema representation of the structure
- **validator_map**: Mapping from property paths to validator instances
- **output_schema**: Type definitions for output structure

**Sources:** [tests/unit_tests/test_skeleton.py:282-283]()

---

## Schema Validation

### Payload Validation

The `validate_payload()` function validates data against a JSON schema:

```python
# Validation process
processed_schema = rail_string_to_schema(rail_xml)
json_schema = processed_schema.json_schema
validate_payload(payload, json_schema)
```

On validation failure, `SchemaValidationError` is raised with details about the constraint violation.

**Sources:** [tests/unit_tests/test_skeleton.py:288-290]()

### Type Coercion

The `coerce_types()` function attempts to convert payload values to match the schema's expected types:

```python
from guardrails.utils.parsing_utils import coerce_types

# Coerce payload types to match schema
coerced_payload = coerce_types(payload, json_schema)
```

This is particularly useful when LLM outputs have correct values but incorrect types (e.g., string `"42"` instead of integer `42`).

**Sources:** [tests/unit_tests/test_skeleton.py:284-285]()

### Validation Flow

```mermaid
sequenceDiagram
    participant Guard
    participant Schema["ProcessedSchema"]
    participant Validator["validate_payload()"]
    participant Coercion["coerce_types()"]
    
    Guard->>Schema: Get json_schema
    Schema-->>Guard: Return schema
    
    alt Type coercion enabled
        Guard->>Coercion: coerce_types(payload, schema)
        Coercion-->>Guard: Coerced payload
    end
    
    Guard->>Validator: validate_payload(payload, schema)
    
    alt Validation passes
        Validator-->>Guard: Success
    else Validation fails
        Validator-->>Guard: SchemaValidationError
    end
```

**Sources:** [tests/unit_tests/test_skeleton.py:280-290]()

---

## JSON Extraction and Parsing

The Schema System includes utilities for extracting JSON from LLM outputs that may contain additional text or formatting.

### JSON Extraction Strategies

The `extract_json_from_ouput()` function handles multiple formats:

| Input Format | Example | Extraction Method |
|--------------|---------|-------------------|
| Code block with language | ` ```json\n{...}\n``` ` | Extract between markers |
| Anonymous code block | ` ```\n{...}\n``` ` | Extract between markers |
| Inline JSON | `{...}` | Direct parsing |
| Text with embedded JSON | `Here is data: {...}` | Pattern matching |

```python
from guardrails.utils.parsing_utils import extract_json_from_ouput

output, error = extract_json_from_ouput(llm_response)
if error:
    # Handle parsing error
    pass
else:
    # Use extracted JSON
    pass
```

**Sources:** [tests/unit_tests/utils/test_json_utils.py:1-126]()

### Error Handling

The extraction function returns a tuple `(output, error)`:
- **output**: Parsed JSON object if successful, `None` otherwise
- **error**: Exception message if parsing failed, `None` otherwise

This allows callers to distinguish between malformed JSON and missing JSON.

**Sources:** [tests/unit_tests/utils/test_json_utils.py:79-125]()

---

## Complex Schema Examples

### Nested Objects and Lists

Complex nested structures combine objects, lists, and primitives:

```xml
<rail version="0.1"><output>
    <list name="items">
        <object>
            <string name="name" />
            <list name="tags">
                <string />
            </list>
        </object>
    </list>
    <object name="metadata">
        <list name="scores">
            <float />
        </list>
    </object>
</output></rail>
```

**Sources:** [tests/unit_tests/test_skeleton.py:34-49]()

### Choice Within Lists

Choice elements can be nested within lists to represent sequences of discriminated unions:

```xml
<list name="actions">
    <choice discriminator="action_type">
        <case name="fight">
            <list name="fight">
                <string validators="valid-choices: {['punch','kick']}" />
            </list>
        </case>
        <case name="flight">
            <string name="direction" />
            <integer name="speed" />
        </case>
    </choice>
</list>
```

This allows payloads like:

```json
{
    "actions": [
        {"action_type": "fight", "fight": ["punch", "kick"]},
        {"action_type": "flight", "direction": "north", "speed": 1}
    ]
}
```

**Sources:** [tests/unit_tests/test_skeleton.py:120-163]()

### Choice Within Objects

Choice elements can also be embedded in objects alongside other fields:

```xml
<object name="response">
    <string name="id" />
    <choice name="result" discriminator="status">
        <case name="success">
            <string name="data" />
        </case>
        <case name="error">
            <string name="message" />
            <integer name="code" />
        </case>
    </choice>
</object>
```

**Sources:** [tests/unit_tests/test_skeleton.py:165-206]()

---

## Schema Validation Edge Cases

### Optional Fields

Fields marked with `required="false"` are optional and may be omitted from the payload:

```xml
<string name="optional_field" required="false" />
```

An empty payload `{}` is valid when all fields are optional.

**Sources:** [tests/unit_tests/test_skeleton.py:210-232]()

### Type Mismatches

Type coercion is attempted before validation. However, fundamentally incompatible types will fail:

| Schema Type | Payload Value | Coercible? |
|-------------|---------------|------------|
| `string` | `["array"]` | ❌ No |
| `string` | `{"obj": "val"}` | ❌ No |
| `integer` | `"42"` | ✅ Yes (with coercion) |
| `float` | `42` | ✅ Yes |

**Sources:** [tests/unit_tests/test_skeleton.py:248-277]()

### Missing Required Fields

When required fields are missing, validation fails with `SchemaValidationError`:

```python
# Schema requires "my_dict2" field
schema_with_required_field = rail_string_to_schema(rail)

# Payload missing "my_dict2"
incomplete_payload = {
    "my_list": [{"my_string": "value"}],
    "my_integer": 1
}

# Raises SchemaValidationError
validate_payload(incomplete_payload, schema_with_required_field.json_schema)
```

**Sources:** [tests/unit_tests/test_skeleton.py:51-83]()

---

## Integration with Validation Pipeline

The Schema System feeds into the validation pipeline through several touch points:

```mermaid
graph LR
    Schema["ProcessedSchema"]
    
    subgraph "Schema Outputs"
        JSONSchema["json_schema"]
        ValidatorMap["validator_map"]
        OutputSchema["output_schema"]
    end
    
    subgraph "Pipeline Stages"
        PreValidation["Pre-validation<br/>Type checking"]
        ValidatorExec["Validator Execution<br/>Constraint checking"]
        PostValidation["Post-validation<br/>Type coercion"]
    end
    
    Schema --> JSONSchema
    Schema --> ValidatorMap
    Schema --> OutputSchema
    
    JSONSchema --> PreValidation
    ValidatorMap --> ValidatorExec
    OutputSchema --> PostValidation
```

- **json_schema**: Used for structural validation before validators run
- **validator_map**: Maps property paths to validator instances for execution
- **output_schema**: Defines expected types for final output formatting

**Sources:** [tests/unit_tests/test_skeleton.py:280-290]()

---

## Summary

The Schema System provides a flexible, multi-format approach to defining LLM output structures:

1. **Three Input Formats**: RAIL XML for declarative schemas, Pydantic for Python-native definitions, and strings for simple cases
2. **Unified Representation**: All formats compile to `ProcessedSchema` with JSON Schema, validator mappings, and type definitions
3. **Type Registry**: Centralized type system combining simple and RAIL-specific types
4. **Validation Pipeline**: Integrated with payload validation, type coercion, and JSON extraction
5. **Complex Structures**: Support for nested objects, lists, and discriminated unions (choice elements)

The Schema System bridges user-facing schema declarations with the runtime validation engine, enabling precise control over LLM output structure and constraints.

**Sources:** [guardrails/datatypes.py:1-11](), [guardrails/schema/:1-10](), [tests/unit_tests/test_skeleton.py:1-291](), [tests/unit_tests/test_datatypes.py:1-44](), [tests/unit_tests/utils/test_json_utils.py:1-126]()

---

