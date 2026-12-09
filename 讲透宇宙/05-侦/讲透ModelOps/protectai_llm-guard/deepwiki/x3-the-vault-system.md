<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · extra page The Vault System · fetched 2026-11-28 -->

# The Vault System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm_guard/input_scanners/anonymize.py](llm_guard/input_scanners/anonymize.py)
- [llm_guard/input_scanners/anonymize_helpers/__init__.py](llm_guard/input_scanners/anonymize_helpers/__init__.py)
- [llm_guard/input_scanners/anonymize_helpers/analyzer.py](llm_guard/input_scanners/anonymize_helpers/analyzer.py)
- [llm_guard/input_scanners/anonymize_helpers/ner_mapping.py](llm_guard/input_scanners/anonymize_helpers/ner_mapping.py)
- [llm_guard/output_scanners/sensitive.py](llm_guard/output_scanners/sensitive.py)
- [llm_guard/vault.py](llm_guard/vault.py)
- [tests/input_scanners/test_anonymize.py](tests/input_scanners/test_anonymize.py)
- [tests/output_scanners/test_deanonymize.py](tests/output_scanners/test_deanonymize.py)

</details>



The Vault is a core component of LLM Guard that maintains state between anonymization and deanonymization processes. It serves as a storage mechanism for mappings between placeholder text (e.g., "[REDACTED_PERSON_1]") and the original sensitive data that was detected in prompts. This enables privacy-preserving processing where sensitive information is shielded from the Large Language Model but can be restored in the final output.

For information about PII detection and handling, see [PII & Sensitive Data Protection](#3.2).

## Implementation Overview

The Vault has a minimalist but effective design focused on tuple storage and retrieval.

```mermaid
classDiagram
    class Vault {
        -_tuples: List[Tuple]
        +__init__(tuples: Optional[List[Tuple]])
        +append(new_tuple: Tuple)
        +extend(new_tuples: List[Tuple])
        +remove(tuple_to_remove: Tuple)
        +get() List[Tuple]
        +placeholder_exists(placeholder: str) bool
    }
```

The implementation is brief but powerful, consisting of just 36 lines of code:

Sources: [llm_guard/vault.py:1-36]()

## Data Flow Architecture

The Vault sits between the anonymization and deanonymization processes, acting as an essential bridge in the data processing pipeline:

### Vault in System Context

```mermaid
flowchart TD
    User([User]) -->|"Prompt with\nsensitive data"| InputScanner
    
    subgraph "LLM Guard"
        InputScanner["Anonymize\nInput Scanner"] -->|"Sanitized prompt\nwith placeholders"| LLM["LLM"]
        InputScanner -->|"Store mappings\n(placeholder, original)"| Vault[(Vault)]
        LLM -->|"Output with\nplaceholders"| OutputScanner["Deanonymize\nOutput Scanner"]
        Vault -->|"Retrieve mappings"| OutputScanner
    end
    
    OutputScanner -->|"Restored output\nwith original data"| User
```

Sources: 
- [llm_guard/input_scanners/anonymize.py:46-357]()
- [llm_guard/vault.py:1-36]()

## Vault Interface

The Vault provides a simple API for storing and retrieving data:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `__init__` | Initialize the vault | `tuples: Optional[List[Tuple]]` | None |
| `append` | Add a single tuple | `new_tuple: Tuple` | None |
| `extend` | Add multiple tuples | `new_tuples: List[Tuple]` | None |
| `remove` | Remove a tuple | `tuple_to_remove: Tuple` | None |
| `get` | Get all stored tuples | None | `List[Tuple]` |
| `placeholder_exists` | Check if a placeholder exists | `placeholder: str` | `bool` |

Sources: [llm_guard/vault.py:1-36]()

## Integration with Anonymization

The Vault is primarily used by the `Anonymize` input scanner during the detection and replacement of sensitive information:

```mermaid
sequenceDiagram
    participant User
    participant Anonymize as "Anonymize Scanner"
    participant Vault
    participant LLM
    
    User->>Anonymize: "Raw prompt with sensitive data"
    activate Anonymize
    
    Anonymize->>Anonymize: "Detect entities (NER + regex)"
    Anonymize->>Anonymize: "Generate placeholders"
    Anonymize->>Vault: "append((placeholder, original))"
    activate Vault
    Vault-->>Anonymize: "Stored"
    deactivate Vault
    
    Anonymize-->>User: "Sanitized prompt with placeholders"
    deactivate Anonymize
    
    User->>LLM: "Pass sanitized prompt"
```

The anonymization process follows these steps:

1. The `Anonymize` scanner detects sensitive entities using NLP models and regex patterns
2. For each detected entity, it creates a placeholder (e.g., `[REDACTED_PERSON_1]`)
3. The mapping between placeholder and original value is stored in the Vault
4. The sanitized prompt with placeholders is returned

Key code sections that implement this flow:

```python
# Inside Anonymize.scan() method
sanitized_prompt, anonymized_results = self._anonymize(
    prompt, merged_results, self._vault, self._use_faker
)

# Store mappings in vault
for entity_placeholder, entity_value in anonymized_results:
    if not self._vault.placeholder_exists(entity_placeholder):
        self._vault.append((entity_placeholder, entity_value))
```

Sources:
- [llm_guard/input_scanners/anonymize.py:239-306]() - The _anonymize method
- [llm_guard/input_scanners/anonymize.py:312-357]() - The scan method

## Integration with Deanonymization

The `Deanonymize` output scanner uses the Vault to retrieve the original values and replace placeholders in the LLM output:

```mermaid
sequenceDiagram
    participant LLM
    participant Deanonymize as "Deanonymize Scanner"
    participant Vault
    participant User
    
    LLM->>Deanonymize: "LLM output with placeholders"
    activate Deanonymize
    
    Deanonymize->>Vault: "get()"
    activate Vault
    Vault-->>Deanonymize: "List of (placeholder, original) tuples"
    deactivate Vault
    
    Deanonymize->>Deanonymize: "Replace placeholders\nwith original values"
    
    Deanonymize-->>User: "Final output with restored data"
    deactivate Deanonymize
```

The deanonymization process supports multiple matching strategies:

| Strategy | Description |
|----------|-------------|
| `EXACT` | Replace only exact matches of placeholders |
| `CASE_INSENSITIVE` | Match placeholders regardless of case |
| `FUZZY` | Match similar text using fuzzy matching |
| `COMBINED_EXACT_FUZZY` | Combine exact and fuzzy matching |

Sources: 
- [tests/output_scanners/test_deanonymize.py:10-89]()

## Example Usage

### Basic Vault Usage

The following example demonstrates the basic usage pattern of the Vault:

```python
from llm_guard.vault import Vault

# Create a new vault
vault = Vault()

# Store sensitive data mappings
vault.append(("[REDACTED_PERSON_1]", "John Doe"))
vault.append(("[REDACTED_EMAIL_1]", "john.doe@example.com"))

# Check if a placeholder exists
exists = vault.placeholder_exists("[REDACTED_PERSON_1]")  # True

# Retrieve all mappings
mappings = vault.get()  # List of tuples
```

### With Anonymize and Deanonymize

The Vault is typically used with the `Anonymize` and `Deanonymize` scanners:

```python
from llm_guard.vault import Vault
from llm_guard.input_scanners import Anonymize
from llm_guard.output_scanners import Deanonymize

# Create shared Vault instance
vault = Vault()

# Configure scanners with the vault
anonymize = Anonymize(vault)
deanonymize = Deanonymize(vault)

# Process input with anonymization
prompt = "My name is John Doe and my email is john@example.com"
sanitized_prompt, valid, score = anonymize.scan(prompt)

# LLM processes sanitized prompt...
llm_output = "Hello [REDACTED_PERSON_1], I've sent a confirmation to [REDACTED_EMAIL_ADDRESS_1]"

# Restore original values in output
final_output, valid, score = deanonymize.scan(sanitized_prompt, llm_output)
```

Sources:
- [tests/output_scanners/test_deanonymize.py:32-42]()
- [examples/langchain.py:28-352]()

## Security and Limitations

### Security Considerations

1. **Memory Protection**: The Vault stores sensitive data in memory, requiring proper memory management.
2. **No Built-in Encryption**: The data is stored in plaintext within the Vault.
3. **Request Isolation**: When using a shared Vault across multiple requests, ensure proper isolation.

### Implementation Limitations

1. **In-memory Only**: The Vault has no persistence mechanism.
2. **No Automatic Cleanup**: Entries remain until explicitly removed.
3. **String-based Placeholders**: Limited to text replacement operations.

## Technical Specifications

The Vault is built as a lightweight component with minimal dependencies. It interacts with these main components:

1. Input scanner `Anonymize`: Uses the Vault to store sensitive data mappings
2. Output scanner `Deanonymize`: Uses the Vault to retrieve and restore sensitive data
3. Integration code: Ensures the same Vault instance is shared between scanners

Sources:
- [llm_guard/vault.py:1-36]()
- [llm_guard/input_scanners/anonymize.py:104-104]()
- [tests/output_scanners/test_deanonymize.py:32-42]()

---

