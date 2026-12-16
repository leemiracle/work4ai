<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 8 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitmodules](.gitmodules)
- [rpfm_lib/src/binary/reader.rs](rpfm_lib/src/binary/reader.rs)
- [rpfm_lib/src/binary/reader_test.rs](rpfm_lib/src/binary/reader_test.rs)
- [rpfm_lib/src/binary/writer.rs](rpfm_lib/src/binary/writer.rs)
- [rpfm_lib/src/binary/writer_test.rs](rpfm_lib/src/binary/writer_test.rs)
- [rpfm_lib/src/files/bmd/battlefield_building_list/building/mod.rs](rpfm_lib/src/files/bmd/battlefield_building_list/building/mod.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/v10.rs](rpfm_lib/src/files/bmd/capture_location_set/v10.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/v11.rs](rpfm_lib/src/files/bmd/capture_location_set/v11.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/v2.rs](rpfm_lib/src/files/bmd/capture_location_set/v2.rs)
- [rpfm_lib/src/files/bmd/common/building_link/mod.rs](rpfm_lib/src/files/bmd/common/building_link/mod.rs)
- [rpfm_lib/src/files/bmd/common/building_link/v2.rs](rpfm_lib/src/files/bmd/common/building_link/v2.rs)
- [rpfm_lib/src/files/bmd/common/building_reference/mod.rs](rpfm_lib/src/files/bmd/common/building_reference/mod.rs)
- [rpfm_lib/src/files/bmd/common/building_reference/v1.rs](rpfm_lib/src/files/bmd/common/building_reference/v1.rs)
- [rpfm_lib/src/files/bmd/v26.rs](rpfm_lib/src/files/bmd/v26.rs)
- [rpfm_lib/src/files/db/db_test.rs](rpfm_lib/src/files/db/db_test.rs)
- [rpfm_lib/src/files/esf/cbab.rs](rpfm_lib/src/files/esf/cbab.rs)
- [rpfm_lib/src/files/esf/esf_test.rs](rpfm_lib/src/files/esf/esf_test.rs)
- [rpfm_lib/src/files/loc/loc_test.rs](rpfm_lib/src/files/loc/loc_test.rs)
- [rpfm_lib/src/files/rfile_test.rs](rpfm_lib/src/files/rfile_test.rs)
- [rpfm_lib/src/integrations/assembly_kit/mod.rs](rpfm_lib/src/integrations/assembly_kit/mod.rs)
- [rpfm_lib/src/integrations/assembly_kit/table_data.rs](rpfm_lib/src/integrations/assembly_kit/table_data.rs)
- [rpfm_lib/src/integrations/assembly_kit/table_definition.rs](rpfm_lib/src/integrations/assembly_kit/table_definition.rs)
- [rpfm_lib/src/integrations/assembly_kit/test_table_data.rs](rpfm_lib/src/integrations/assembly_kit/test_table_data.rs)
- [rpfm_lib/src/integrations/assembly_kit/test_table_definition.rs](rpfm_lib/src/integrations/assembly_kit/test_table_definition.rs)
- [test_files/ak_test/TWaD__kv_battle_ai_ability_usage_variables.xml](test_files/ak_test/TWaD__kv_battle_ai_ability_usage_variables.xml)
- [test_files/ak_test/_kv_battle_ai_ability_usage_variables.xml](test_files/ak_test/_kv_battle_ai_ability_usage_variables.xml)
- [test_files/ak_test/achievements.xsd](test_files/ak_test/achievements.xsd)
- [test_files/test_decode.animpack](test_files/test_decode.animpack)
- [test_files/test_decode_esf_cbab.esf](test_files/test_decode_esf_cbab.esf)

</details>



The RPFM project employs a multi-layered testing strategy to ensure the integrity of binary file parsing, schema-driven decoding, and complex modding operations. The infrastructure consists of low-level unit tests for binary I/O, format-specific decoder tests using fixtures, and a Continuous Integration (CI) pipeline powered by GitHub Actions.

## Unit Testing: Binary I/O

The foundation of RPFM's testing is the verification of the `ReadBytes` and `WriteBytes` traits. These traits extend standard I/O to handle Total War-specific data types like `cauleb128` and optional integers.

### Implementation Details
- **`ReadBytes` Tests**: Located in [rpfm_lib/src/binary/reader_test.rs:11-20](). These tests use `std::io::Cursor` to simulate binary streams and verify that data types (e.g., `u24`, `bool`, `i32`) are correctly extracted from raw byte slices [rpfm_lib/src/binary/reader_test.rs:26-100]().
- **`WriteBytes` Tests**: Located in [rpfm_lib/src/binary/writer_test.rs:11-20](). These verify that Rust types are serialized into the exact byte sequences expected by the game engine, such as little-endian integers and null-terminated strings [rpfm_lib/src/binary/writer_test.rs:24-260]().

### Mapping: Binary Logic to Code
| Logic Component | Code Entity | File Reference |
| :--- | :--- | :--- |
| **LEB128 Decoding** | `read_cauleb128` | [rpfm_lib/src/binary/reader.rs:245-265]() |
| **LEB128 Encoding** | `write_cauleb128` | [rpfm_lib/src/binary/writer.rs:146-172]() |
| **Test Suite (Read)** | `mod reader_test` | [rpfm_lib/src/binary/reader_test.rs:1-122]() |
| **Test Suite (Write)** | `mod writer_test` | [rpfm_lib/src/binary/writer_test.rs:1-150]() |

**Sources:** [rpfm_lib/src/binary/reader.rs](), [rpfm_lib/src/binary/writer.rs](), [rpfm_lib/src/binary/reader_test.rs](), [rpfm_lib/src/binary/writer_test.rs]()

---

## File Format Integration Tests

RPFM uses a "Round-Trip" testing methodology for complex file formats. A file is decoded into its internal representation and then re-encoded to binary. The test passes if the resulting binary is identical to the original source.

### Test Fixtures (`test_files`)
The project maintains a `test_files` directory containing sample assets from various Total War titles:
- **PackFiles**: `test_decode_rfile.pack` [rpfm_lib/src/files/rfile_test.rs:21]()
- **Loc Tables**: `test_decode.loc` [rpfm_lib/src/files/loc/loc_test.rs:23]()
- **AnimPack**: `test_decode.animpack` [test_files/test_decode.animpack:1]()
- **Assembly Kit**: XML definitions and data samples [test_files/ak_test/achievements.xsd]()

### Decoder Validation Flow
The following diagram illustrates the data flow for a standard format test (e.g., `test_encode_rfile`):

Title: RFile Round-Trip Validation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Binary File"]
        B["Decoded Object"]
        C["Re-encoded Binary"]
    end

    subgraph "Code Entity Space"
        direction LR
        D["RFile::new_from_file()"]
        E["RFile::decode()"]
        F["RFileDecoded::Pack"]
        G["Pack::encode()"]
        H["assert_eq!(before, after)"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> C
    C --> H
    A --> H
```

**Sources:** [rpfm_lib/src/files/rfile_test.rs:19-61](), [rpfm_lib/src/files/loc/loc_test.rs:21-40](), [rpfm_lib/src/files/db/db_test.rs]()

---

## Assembly Kit Integration Testing

The Assembly Kit (AK) integration involves parsing complex XML schemas and data. Testing here ensures that RPFM can correctly interpret CA's official raw data to update its own internal schemas.

### Implementation
- **Schema Updates**: The `update_schema_from_raw_files` function is tested by providing mock AK directories [rpfm_lib/src/integrations/assembly_kit/mod.rs:76-83]().
- **XML Parsing**: `RawDefinition` and `RawTable` structs use `serde_xml_rs` to deserialize AK files [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:109-120]().
- **V0 (Legacy) Support**: Specific tests ensure that `.xsd` files from Empire/Napoleon are parsed correctly despite lacking explicit relationship metadata [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:49-57]().

**Sources:** [rpfm_lib/src/integrations/assembly_kit/mod.rs](), [rpfm_lib/src/integrations/assembly_kit/table_definition.rs](), [rpfm_lib/src/integrations/assembly_kit/table_data.rs]()

---

## CI/CD Workflow (GitHub Actions)

RPFM utilizes GitHub Actions to automate testing across every push and pull request. The workflow is defined in `.github/workflows/test.yml`.

### Workflow Steps
1. **Environment Setup**: Runs on `ubuntu-latest` and initializes the Rust stable toolchain [github/workflows/test.yml:11-19]().
2. **Submodule Sync**: Checks out the repository including submodules for `schemas` and `old_ak_files` [github/workflows/test.yml:13-15]().
3. **Caching**: Caches the `target/` directory and Cargo registry to accelerate subsequent builds [github/workflows/test.yml:21-33]().
4. **Compilation**: Builds all core crates (`rpfm_lib`, `rpfm_extensions`, `rpfm_server`, etc.) [github/workflows/test.yml:34-38]().
5. **Test Execution**: Runs `cargo test` across the workspace [github/workflows/test.yml:40-45]().

Title: CI Pipeline Execution
```mermaid
graph LR
    subgraph "GitHub Actions Runner"
        step1["actions/checkout@v4 (with submodules)"]
        step2["actions-rs/toolchain@v1"]
        step3["actions/cache@v4"]
        step4["cargo build -p rpfm_lib ..."]
        step5["cargo test --workspace"]
    end

    step1 --> step2
    step2 --> step3
    step3 --> step4
    step4 --> step5
```

### External Dependencies
The testing infrastructure relies on several submodules defined in `.gitmodules`:
- **schemas**: [schemas:1-4]() - Required for decoding DB tables during integration tests.
- **old_ak_files**: [old_ak_files:5-8]() - Required for testing Assembly Kit Version 0 parsing.

**Sources:** [.github/workflows/test.yml](), [.gitmodules]()

---

