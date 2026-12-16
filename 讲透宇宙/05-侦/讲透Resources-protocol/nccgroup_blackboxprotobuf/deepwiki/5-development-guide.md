<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/blackboxprotobuf · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Vagrantfile](Vagrantfile)
- [lib/Makefile](lib/Makefile)
- [lib/tests/py_test/test_json.py](lib/tests/py_test/test_json.py)
- [lib/tests/py_test/test_length_delim.py](lib/tests/py_test/test_length_delim.py)
- [lib/tests/py_test/test_payloads.py](lib/tests/py_test/test_payloads.py)
- [lib/tests/py_test/test_typedef.py](lib/tests/py_test/test_typedef.py)
- [lib/tests/py_test/test_varint.py](lib/tests/py_test/test_varint.py)

</details>



This guide provides comprehensive information for developers who want to contribute to, extend, or understand the internal workings of the blackboxprotobuf project. It covers the development environment setup, testing infrastructure, build processes, and code organization from a contributor's perspective.

For information about using the library APIs, see [Core Library](#2). For details about the user-facing tools, see [User Interfaces](#3).

## Project Structure and Development Workflow

The blackboxprotobuf project is organized as a multi-component system with a comprehensive development infrastructure supporting both Python 2 and Python 3, extensive testing, and automated publishing workflows.

### Development Architecture Overview

```mermaid
graph TB
    subgraph "Development Environment"
        Vagrant["Vagrant VM<br/>Ubuntu 22.04"]
        Poetry["Poetry<br/>Dependency Management"]
        VirtEnv2["Python 2<br/>virtualenv"]
        VirtEnv3["Python 3<br/>poetry env"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest<br/>Test Runner"]
        Hypothesis["hypothesis<br/>Property-based Testing"]
        Strategies["strategies.py<br/>Test Data Generation"]
        TestModules["Test Modules<br/>test_*.py"]
    end
    
    subgraph "Build System"
        Makefile["Makefile<br/>Build Automation"]
        MyPy["mypy<br/>Type Checking"]
        Black["black<br/>Code Formatting"]
        PoetryBuild["poetry build<br/>Package Building"]
    end
    
    subgraph "Quality Assurance"
        TypeCheck["Type Checking<br/>--strict mode"]
        TestPy2["Python 2 Tests<br/>Legacy Support"]
        TestPy3["Python 3 Tests<br/>Primary Target"]
        PropertyTests["Property-based Tests<br/>Fuzzing"]
    end
    
    subgraph "Core Library"
        LibModules["blackboxprotobuf.lib<br/>Core Implementation"]
        TypeSystem["typedef.py<br/>TypeDef/FieldDef"]
        Encoders["Encoding Engine<br/>length_delim, varint, fixed"]
        Payloads["Payload Handlers<br/>grpc, gzip"]
    end
    
    %% Development workflow connections
    Vagrant --> Poetry
    Vagrant --> VirtEnv2
    Poetry --> VirtEnv3
    
    %% Testing connections
    Makefile --> Pytest
    Makefile --> MyPy
    Makefile --> Black
    Pytest --> Hypothesis
    Pytest --> Strategies
    Strategies --> TestModules
    
    %% Quality connections
    MyPy --> TypeCheck
    Pytest --> TestPy2
    Pytest --> TestPy3
    Hypothesis --> PropertyTests
    
    %% Testing targets core
    TestModules --> LibModules
    PropertyTests --> TypeSystem
    PropertyTests --> Encoders
    PropertyTests --> Payloads
```

Sources: [Vagrantfile:1-28](), [lib/Makefile:1-23](), [lib/tests/py_test/test_length_delim.py:21-33]()

### Test Data Generation and Property-Based Testing

The project uses a sophisticated testing approach combining traditional unit tests with property-based testing using Hypothesis. The test data generation is centralized in a `strategies` module that creates realistic protobuf messages and type definitions.

```mermaid
graph LR
    subgraph "Test Data Generation"
        StrategiesModule["strategies.py<br/>Custom Strategies"]
        InputMap["input_map<br/>Type-specific Generators"]
        GenMessage["gen_message()<br/>Message Generation"]
        GenMessageAnon["gen_message(anon=True)<br/>Anonymous Type Inference"]
    end
    
    subgraph "Property-Based Tests"
        InverseTests["Inverse Property Tests<br/>encode → decode = identity"]
        GuessTests["Type Guessing Tests<br/>Anonymous decoding"]
        RoundTripTests["Round-trip Tests<br/>binary → json → binary"]
        OrderingTests["Field Ordering Tests<br/>Preserve message structure"]
    end
    
    subgraph "Test Implementation"
        TestLengthDelim["test_length_delim.py<br/>Core message processing"]
        TestVarint["test_varint.py<br/>Varint encoding/decoding"]
        TestJson["test_json.py<br/>JSON conversion"]
        TestPayloads["test_payloads.py<br/>Payload encoding"]
        TestTypedef["test_typedef.py<br/>Type definition handling"]
    end
    
    subgraph "Core Library Under Test"
        LengthDelimModule["length_delim.py<br/>encode_lendelim_message<br/>decode_lendelim_message"]
        VarintModule["varint.py<br/>encode_uvarint<br/>decode_uvarint"]
        TypeMaps["type_maps.py<br/>ENCODERS/DECODERS"]
        ConfigModule["config.py<br/>Config class"]
    end
    
    %% Strategy connections
    StrategiesModule --> InputMap
    StrategiesModule --> GenMessage
    StrategiesModule --> GenMessageAnon
    
    %% Property test connections
    GenMessage --> InverseTests
    GenMessageAnon --> GuessTests
    InputMap --> RoundTripTests
    GenMessage --> OrderingTests
    
    %% Test implementation
    InverseTests --> TestLengthDelim
    GuessTests --> TestLengthDelim
    RoundTripTests --> TestJson
    InverseTests --> TestVarint
    
    %% Testing targets
    TestLengthDelim --> LengthDelimModule
    TestVarint --> VarintModule
    TestLengthDelim --> TypeMaps
    TestJson --> ConfigModule
```

Sources: [lib/tests/py_test/test_length_delim.py:40-48](), [lib/tests/py_test/test_length_delim.py:96-114](), [lib/tests/py_test/test_json.py:38-57](), [lib/tests/py_test/test_varint.py:89-95]()

## Testing Infrastructure

The testing system is built around pytest with extensive use of Hypothesis for property-based testing. Tests are organized into focused modules that verify specific components of the library.

### Core Testing Patterns

The test suite employs several key patterns:

| Test Pattern | Purpose | Example Functions |
|--------------|---------|-------------------|
| **Inverse Property** | Verify encode→decode identity | `test_bytes_inverse`, `test_message_inverse` |
| **Anonymous Decoding** | Test type inference without schemas | `test_anon_decode`, `test_anon_json_decode` |
| **Cross-validation** | Compare against Google's protobuf library | `test_uvarint_encode`, `test_varint_decode` |
| **Round-trip** | Test full workflow chains | `test_message_json_inverse` |
| **Edge Cases** | Handle malformed/boundary inputs | `test_bounds_varints` |

### Property-Based Test Examples

The `test_length_delim.py` module demonstrates comprehensive property-based testing:

```python
@given(x=strategies.gen_message())
def test_message_inverse(x):
    config = Config()
    typedef, message = x
    encoded = length_delim.encode_lendelim_message(
        message, config, TypeDef.from_dict(typedef)
    )
    decoded, typedef_out, _, pos = length_delim.decode_lendelim_message(
        encoded, config, TypeDef.from_dict(typedef), 0
    )
```

This pattern ensures that any message generated by the `strategies.gen_message()` function can be encoded and then decoded back to the original form.

Sources: [lib/tests/py_test/test_length_delim.py:96-114](), [lib/tests/py_test/test_length_delim.py:116-125](), [lib/tests/py_test/test_varint.py:88-95]()

### Test Data Strategies

The `strategies` module (referenced but not shown in files) provides generators for:

- **Primitive Types**: `input_map["bytes"]`, `input_map["string"]`, `input_map["uint"]`
- **Complex Messages**: `gen_message()` with nested type definitions
- **Anonymous Messages**: `gen_message(anon=True)` for type inference testing
- **Packed Fields**: `input_map["packed_uint"]`, `input_map["packed_float"]`

Sources: [lib/tests/py_test/test_length_delim.py:41](), [lib/tests/py_test/test_length_delim.py:314-320](), [lib/tests/py_test/test_varint.py:89]()

## Build System and Development Tools

The build system is centered around a `Makefile` that orchestrates multiple tools for different Python versions and development tasks.

### Build Targets and Tools

```mermaid
graph TB
    subgraph "Primary Build Targets"
        All["make all<br/>check + test_py2 + test_py3"]
        Check["make check<br/>mypy --strict"]
        TestPy2["make test_py2<br/>pytest with Python 2"]
        TestPy3["make test_py3<br/>pytest with Python 3"]
        Format["make format<br/>black code formatter"]
    end
    
    subgraph "Python 2 Environment"
        SetupPy2["make setup_py2"]
        VirtualEnv2["python2 -m virtualenv<br/>/tmp/bbpb-python2-tmp"]
        RequirementsPy2["requirements-python2-dev.txt"]
        PytestPy2["python2 -m pytest"]
    end
    
    subgraph "Python 3 Environment"
        PoetryEnv["poetry env use python3"]
        PoetryRun["poetry run python"]
        PytestPy3["poetry run python -m pytest"]
        MyPyCheck["poetry run mypy --strict"]
        BlackFormat["poetry run black ."]
    end
    
    subgraph "Publishing Pipeline"
        PrePublish["make prepublish"]
        PoetryBuild["poetry build"]
        TestPyPI["poetry config repositories.test-pypi"]
        PublishTest["poetry publish -r test-pypi"]
        PublishProd["poetry publish"]
    end
    
    %% Build flow
    All --> Check
    All --> TestPy2
    All --> TestPy3
    
    %% Python 2 flow
    TestPy2 --> SetupPy2
    SetupPy2 --> VirtualEnv2
    SetupPy2 --> RequirementsPy2
    TestPy2 --> PytestPy2
    
    %% Python 3 flow
    TestPy3 --> PoetryEnv
    TestPy3 --> PytestPy3
    Check --> MyPyCheck
    Format --> BlackFormat
    
    %% Publishing flow
    PrePublish --> PoetryBuild
    PrePublish --> TestPyPI
```

Sources: [lib/Makefile:1-23]()

### Development Environment Setup

The project provides a Vagrant-based development environment that ensures consistent setup across different host systems:

**Vagrant Configuration:**
- **Base**: Ubuntu 22.04 (bento/ubuntu-22.04)
- **Sync**: rsync-based file synchronization to `/home/vagrant/blackboxprotobuf`
- **Provisioning**: Automated installation of dependencies

**Installed Tools:**
- `protobuf-compiler` for .proto file validation
- `jython` for Burp Suite extension development
- `python2`, `python3-pip` for dual Python support
- `poetry` for Python 3 dependency management
- `virtualenv` for Python 2 environment isolation

**Setup Commands:**
```bash
# In the Vagrant VM
cd blackboxprotobuf/lib
poetry env use python3 && poetry install --no-root
poetry run mypy --install-types
```

Sources: [Vagrantfile:4-28]()

### Type Checking and Code Quality

The project enforces strict type checking using mypy with the `--strict` flag, ensuring comprehensive type safety across the codebase. The type checking covers:

- **Strict Mode**: All optional type checking features enabled
- **Installation**: Automatic type stub installation via `poetry run mypy --install-types`
- **Integration**: Type checking integrated into the main build via `make check`

Code formatting is handled by `black` with standard configuration, ensuring consistent code style across all Python files.

Sources: [lib/Makefile:14-15](), [Vagrantfile:25]()

## Advanced Testing Techniques

### Cross-Library Validation

The varint tests demonstrate sophisticated cross-validation against Google's protobuf library:

```python
@given(x=strategies.input_map["uint"])
def test_uvarint_encode(x):
    encoded_google = bytearray()
    encoder._EncodeVarint(_gen_append_bytearray(encoded_google), x)
    encoded_bbpb = varint.encode_uvarint(x)
    assert encoded_google == encoded_bbpb
```

This ensures that blackboxprotobuf's varint encoding is byte-for-byte compatible with the reference implementation.

Sources: [lib/tests/py_test/test_varint.py:150-156](), [lib/tests/py_test/test_varint.py:138-147]()

### Message Ordering and Immutability Tests

The test suite includes sophisticated tests for message field ordering preservation and typedef immutability:

**Field Ordering**: The `test_message_ordering` function verifies that field order is preserved during encode/decode cycles, which is crucial for maintaining binary compatibility when processing non-protobuf data.

**Typedef Immutability**: The `test_immutable_typedef` function ensures that type definitions are never modified during decode operations, preventing subtle bugs in type inference.

Sources: [lib/tests/py_test/test_length_delim.py:278-311](), [lib/tests/py_test/test_length_delim.py:448-508]()

### Payload Encoding Tests

The payload testing system validates support for different encoding schemes:

```python
@given(data=st.binary(), alg=st.sampled_from(["grpc", "gzip", "none"]))
def test_find_payload_inverse(data, alg):
    encoded = payloads.encode_payload(data, alg)
    decoders = payloads.find_decoders(encoded)
```

This ensures that payload detection and encoding work correctly across different compression and framing schemes.

Sources: [lib/tests/py_test/test_payloads.py:107-121](), [lib/tests/py_test/test_payloads.py:31-62]()

## Contributing Guidelines

### Development Workflow

1. **Environment Setup**: Use `vagrant up` for consistent development environment
2. **Testing**: Run `make all` to execute full test suite across Python versions  
3. **Type Checking**: Ensure `make check` passes with strict mypy validation
4. **Code Formatting**: Use `make format` to apply consistent styling
5. **Testing Strategy**: Add property-based tests for new functionality using Hypothesis

### Test Requirements

New functionality should include:
- **Inverse property tests** proving encode/decode identity
- **Anonymous decoding tests** for type inference features  
- **Cross-validation tests** against reference implementations where applicable
- **Edge case handling** with explicit error condition testing

The comprehensive test suite ensures that blackboxprotobuf maintains compatibility and correctness across its supported use cases and environments.

Sources: [lib/Makefile:1-23](), [lib/tests/py_test/test_length_delim.py:21-33](), [Vagrantfile:1-28]()

---

