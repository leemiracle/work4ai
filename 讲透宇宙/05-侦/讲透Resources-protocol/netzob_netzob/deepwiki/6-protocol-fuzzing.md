<!-- source: DeepWiki mcp.deepwiki.com · repo netzob/netzob · page 6 Protocol Fuzzing · fetched 2026-11-16 -->

# Protocol Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [README.rst](README.rst)
- [doc/documentation/source/conf.py](doc/documentation/source/conf.py)
- [doc/documentation/source/favicon.ico](doc/documentation/source/favicon.ico)
- [doc/documentation/source/index.rst](doc/documentation/source/index.rst)
- [doc/documentation/source/installation/python.rst](doc/documentation/source/installation/python.rst)
- [doc/documentation/source/language_specification/fuzzing.rst](doc/documentation/source/language_specification/fuzzing.rst)
- [doc/documentation/source/language_specification/fuzzing_automata.rst](doc/documentation/source/language_specification/fuzzing_automata.rst)
- [requirements.txt](requirements.txt)
- [src/netzob/Common/Utils/Decorators.py](src/netzob/Common/Utils/Decorators.py)
- [src/netzob/Common/Utils/MatrixList.py](src/netzob/Common/Utils/MatrixList.py)
- [src/netzob/Common/Utils/TypedList.py](src/netzob/Common/Utils/TypedList.py)
- [src/netzob/Model/Vocabulary/Preset.py](src/netzob/Model/Vocabulary/Preset.py)

</details>



## Purpose and Scope

Protocol Fuzzing in Netzob is a key capability that helps security evaluators create custom fuzzers for proprietary or undocumented protocols. This page covers the fuzzing mechanisms provided by Netzob, including message format fuzzing and protocol state machine fuzzing. For information about protocol modeling that forms the foundation for fuzzing, see [Protocol Modelization](#3.1). For details about traffic generation that can use fuzzing results, see [Traffic Generation and Simulation](#5).

## Overview of Protocol Fuzzing

Protocol fuzzing is the process of sending intentionally malformed data to protocol implementations to discover vulnerabilities or edge cases. Netzob provides a comprehensive fuzzing framework that supports both message format fuzzing (modifying field values) and automata fuzzing (manipulating protocol state transitions).

The core of Netzob's fuzzing capability is built around two main approaches:

1. **Message Format Fuzzing**: Alters field values within a symbol to generate invalid or unexpected data
2. **State Machine Fuzzing**: Manipulates the protocol's automata to explore different state transitions

### Key Fuzzing Components

```mermaid
graph TD
    A["Protocol Fuzzing"] --> B["Message Format Fuzzing"]
    A --> C["Automata Fuzzing"]
    
    B --> D["Preset"]
    B --> E["Mutators"]
    
    D --> D1["Fixed Values"]
    D --> D2["Fuzzing Configuration"]
    
    E --> E1["TypeMutators"]
    E --> E2["FieldMutators"]
    
    E1 --> E11["IntegerMutator"]
    E1 --> E12["StringMutator"]
    E1 --> E13["RawMutator"]
    E1 --> E14["Others..."]
    
    E2 --> E21["DomainMutator"]
    E2 --> E22["AltMutator"]
    E2 --> E23["AggMutator"]
    E2 --> E24["RepeatMutator"]
    
    C --> F["Automata.mutate()"]
    F --> F1["State Mutation"]
    F --> F2["Transition Mutation"]
```

Sources: [README.rst:53-56](), [src/netzob/Model/Vocabulary/Preset.py:84-86]()

## Message Format Fuzzing

Message format fuzzing in Netzob is primarily handled through the `Preset` class, which enables configuration of field values during symbol specialization. The `Preset` class can be used both for setting fixed values and for defining fuzzing strategies.

### Fuzzing Modes

Netzob supports two fundamental fuzzing modes:

| Mode | Description |
|------|-------------|
| `FuzzingMode.GENERATE` | Directly produces random messages without starting from a valid base |
| `FuzzingMode.MUTATE` | First generates a legitimate message from a symbol, then applies mutations to it |

Sources: [src/netzob/Model/Vocabulary/Preset.py:483-490]()

### Architecture of Message Format Fuzzing

```mermaid
graph LR
    A["Symbol"] --> B["Preset"]
    B --> C["Mutators"]
    
    C --> D["DomainMutator"]
    D --> D1["IntegerMutator"]
    D --> D2["StringMutator"]
    D --> D3["RawMutator"]
    D --> D4["IPv4Mutator"]
    D --> D5["TimestampMutator"]
    D --> D6["BitArrayMutator"]
    D --> D7["HexaStringMutator"]
    
    C --> E["VariableNodeMutators"]
    E --> E1["AltMutator"]
    E --> E2["AggMutator"]
    E --> E3["RepeatMutator"]
    
    B --> F["Generator"]
    F --> F1["xorshift (default)"]
    F --> F2["determinist"]
    F --> F3["custom generator"]
    
    B --> G["Symbol.specialize()"]
    G --> H["Fuzzed Messages"]
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:69-82](), [src/netzob/Model/Vocabulary/Preset.py:416-426]()

### Basic Fuzzing Example

To fuzz a field in a symbol:

```python
from netzob.all import *

# Create a symbol with one field
f_data = Field(domain=int8())
symbol = Symbol(fields=[f_data])

# Create a preset for the symbol
preset = Preset(symbol)

# Configure fuzzing for the field
preset.fuzz(f_data)

# Generate a fuzzed message
next(symbol.specialize(preset))
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:957-962]()

### Type-Specific Fuzzing Options

Netzob provides specialized fuzzing capabilities for different data types:

#### Integer Fuzzing Options

| Option | Description |
|--------|-------------|
| `interval` | The scope of values to generate (default, full, or custom range) |
| `lengthBitSize` | Bit size for storing generated values (8, 16, 24, 32, 64) |

#### String Fuzzing Options

| Option | Description |
|--------|-------------|
| `endChar` | Terminal character(s) for the string |
| `interval` | Range for string length |
| `lengthBitSize` | Bit size for encoding the length |
| `naughtyStrings` | List of potentially dangerous strings |

#### Raw Data Fuzzing Options

| Option | Description |
|--------|-------------|
| `interval` | Range for data length |
| `lengthBitSize` | Bit size for encoding the length |

Sources: [src/netzob/Model/Vocabulary/Preset.py:538-570](), [src/netzob/Model/Vocabulary/Preset.py:579-627](), [src/netzob/Model/Vocabulary/Preset.py:656-687]()

### Advanced Fuzzing Configuration

#### Controlling the Number of Mutations

```python
# Set a maximum number of mutations (absolute limit)
preset.fuzz(symbol, counterMax=80)

# Set a maximum number of mutations (as a ratio of total possible values)
preset.fuzz(symbol, counterMax=0.001)  # 0.1% of all possible values
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:1160-1176]()

#### Using a Custom Generator

```python
# Use a custom generator function
def my_callable():
    return random.choice([b'\x41', b'\x42', b'\x43'])
    
preset[f1] = my_callable

# Use a custom iterator
my_iter = iter([b'\x41', b'\x42', b'\x43'])
preset[f1] = my_iter
```

Sources: [src/netzob/Model/Vocabulary/Preset.py:327-336](), [src/netzob/Model/Vocabulary/Preset.py:305-315]()

## Automata Fuzzing

In addition to message format fuzzing, Netzob supports fuzzing of protocol state machines through the `Automata.mutate()` method. This allows exploring different state transitions and protocol behaviors.

### Automata Fuzzing Process

```mermaid
graph TD
    A["Protocol State Machine"] --> B["Automata.mutate()"]
    B --> C["State Mutation"]
    B --> D["Transition Mutation"]
    
    C --> C1["Add States"]
    C --> C2["Remove States"]
    C --> C3["Modify States"]
    
    D --> D1["Add Transitions"]
    D --> D2["Remove Transitions"]
    D --> D3["Modify Transition Conditions"]
    
    B --> E["Mutated Automata"]
    E --> F["Actor"]
    F --> G["Traffic Generation"]
```

Sources: [doc/documentation/source/language_specification/fuzzing_automata.rst:3-8]()

## Integration with Other Netzob Components

Netzob's fuzzing capability is designed to integrate seamlessly with other components of the framework, particularly with Actors for communication and with the protocol modelization system.

### Fuzzing with Actors

Actors can use fuzzed messages at specific states in an automaton, allowing fine-tuned fuzzing strategies:

```mermaid
graph LR
    A["Preset"] --> B["Symbol"]
    A --> C["Fuzzing Configuration"]
    
    B --> D["Actor"]
    C --> D
    
    D --> E["Automaton"]
    D --> F["Channel"]
    
    F --> G["Network"]
    
    E --> E1["States"]
    E --> E2["Transitions"]
    
    E1 --> E11["State with Fuzzing"]
    E11 --> H["Fuzzed Message"]
```

Sources: [doc/documentation/source/index.rst:196-203]()

## Advanced Techniques

### Fuzzing Specific Fields at Specific States

Netzob allows targeting fuzzing to specific fields at specific states in an automaton:

```python
# Create a symbol with two fields
f1 = Field(name="header", domain=int8())
f2 = Field(name="payload", domain=Raw())
symbol = Symbol([f1, f2])

# Create an automaton with states
automaton = Automata()
state1 = State("INIT")
state2 = State("READY")
automaton.addState(state1)
automaton.addState(state2)

# Configure fuzzing for the payload field only
preset = Preset(symbol)
preset.fuzz(f2)  # Only fuzz the payload

# Create an actor that will use fuzzing only in state2
actor = Actor(automaton, [symbol], preset=preset, fuzzing_state=state2)
```

### Combining Message Format and Automata Fuzzing

For comprehensive protocol testing, both message format and automata fuzzing can be combined:

```python
# Create a symbol and configure fuzzing
symbol = Symbol([Field(Raw())])
preset = Preset(symbol)
preset.fuzz(symbol)

# Create and mutate an automaton
automaton = Automata()
# ... define states and transitions
automaton.mutate()

# Use both in an actor
actor = Actor(automaton, [symbol], preset=preset)
```

## Conclusion

Protocol fuzzing in Netzob provides a powerful way to test protocol implementations by generating invalid or unexpected data. By leveraging both message format fuzzing and automata fuzzing, security researchers can thoroughly test protocol implementations to find vulnerabilities or edge cases.

The flexible configuration options allow for fine-tuned control over the fuzzing process, from simple random value generation to complex targeted fuzzing at specific protocol states.

---

