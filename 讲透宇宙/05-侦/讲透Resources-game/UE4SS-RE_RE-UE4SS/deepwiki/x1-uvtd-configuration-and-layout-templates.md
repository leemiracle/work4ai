<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · extra page UVTD Configuration and Layout Templates · fetched 2026-11-16 -->

# UVTD Configuration and Layout Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/generated_include/MacroSetter.hpp](UE4SS/generated_include/MacroSetter.hpp)
- [UVTD/include/UVTD/Config.hpp](UVTD/include/UVTD/Config.hpp)
- [UVTD/include/UVTD/ConfigUtil.hpp](UVTD/include/UVTD/ConfigUtil.hpp)
- [UVTD/include/UVTD/PDBNameInfo.hpp](UVTD/include/UVTD/PDBNameInfo.hpp)
- [UVTD/src/Config.cpp](UVTD/src/Config.cpp)
- [assets/Default_UVTD_Configs/Config/class_rename_map.json](assets/Default_UVTD_Configs/Config/class_rename_map.json)
- [assets/Default_UVTD_Configs/Config/member_rename_map.json](assets/Default_UVTD_Configs/Config/member_rename_map.json)
- [assets/Default_UVTD_Configs/Config/object_items.json](assets/Default_UVTD_Configs/Config/object_items.json)
- [assets/Default_UVTD_Configs/Config/pdbs_to_dump.json](assets/Default_UVTD_Configs/Config/pdbs_to_dump.json)
- [assets/Default_UVTD_Configs/Config/suffix_definitions.json](assets/Default_UVTD_Configs/Config/suffix_definitions.json)
- [assets/Default_UVTD_Configs/Config/types_filter.json](assets/Default_UVTD_Configs/Config/types_filter.json)
- [assets/Default_UVTD_Configs/Config/types_not_to_dump.json](assets/Default_UVTD_Configs/Config/types_not_to_dump.json)
- [assets/Default_UVTD_Configs/Config/valid_udt_names.json](assets/Default_UVTD_Configs/Config/valid_udt_names.json)
- [assets/Default_UVTD_Configs/Config/virtual_generator_includes.json](assets/Default_UVTD_Configs/Config/virtual_generator_includes.json)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_17_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_23_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_23_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_24_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_24_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_25_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_25_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_CasePreserving_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_CasePreserving_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_4_27_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_00_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_01_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_01_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_02_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_02_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_03_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_03_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_04_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_04_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_05_Template.ini)
- [assets/MemberVarLayoutTemplates/MemberVariableLayout_5_08_Template.ini](assets/MemberVarLayoutTemplates/MemberVariableLayout_5_08_Template.ini)
- [assets/VTableLayoutTemplates/VTableLayout_5_08_Template.ini](assets/VTableLayoutTemplates/VTableLayout_5_08_Template.ini)

</details>



## Purpose and Scope
This document details the configuration system and generated layout templates of the UnrealVTableDumper (UVTD) tool within the UE4SS codebase. It covers the JSON-based configuration schema (`types_filter.json`, `pdbs_to_dump.json`, rename maps, `object_items.json`), the singleton configuration loader (`RC::UVTD::UVTDConfig`), the utility access layer (`RC::UVTD::ConfigUtil`), PDB filename parsing (`RC::UVTD::PDBNameInfo`), and the structure and parsing of engine-version-specific `MemberVariableLayout` and `VTableLayout` template INI files used during code generation and runtime initialization.

---

## 1. UVTD Configuration Architecture (`UVTDConfig` and `ConfigUtil`)

The configuration subsystem relies on a singleton pattern managed by `RC::UVTD::UVTDConfig` [UVTD/include/UVTD/Config.hpp:55-101]() and accessed via inline utility functions inside the `RC::UVTD::ConfigUtil` namespace [UVTD/include/UVTD/ConfigUtil.hpp:12-188](). During initialization, the configuration loader reads schema definitions from the configuration directory using the Glaze JSON library (`glz::read_json`) [UVTD/src/Config.cpp:75-150]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    direction TB
    ConfigDir["Config Directory"] -->|Load JSON| UVTDConfig["RC::UVTD::UVTDConfig (Singleton)"]
    UVTDConfig -->|Exposes Collections| ConfigUtil["RC::UVTD::ConfigUtil Namespace"]
    ConfigUtil -->|Provides Getters| Dumpers["UVTD Dumpers & Generators"]
    
    style UVTDConfig fill:#none
    style ConfigUtil fill:#none
    style Dumpers fill:#none
    
    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 1: Configuration Loading and Access Architecture linking JSON files to `UVTDConfig` and `ConfigUtil`.*

Sources: [UVTD/include/UVTD/Config.hpp:55-101](), [UVTD/include/UVTD/ConfigUtil.hpp:12-188](), [UVTD/src/Config.cpp:75-150]()

---

##. 2. JSON Configuration Files and Filters

UVTD uses several JSON configuration files located under the configuration directory to control symbol processing, type filtering, and target PDB selection.

### Type Filtering (`types_filter.json`)
The `types_filter.json` file categorizes types into distinct filter lists managed by `RC::UVTD::TypeFilterCategory`:
* **Complete Exclusion (`CompleteExclusion`)**: Types entirely omitted from reflection and dumping (e.g., helper structs, system internals).
* **Exclude From Getters (`ExcludeFromGetters`)**: Types excluded from automated getter method generation.
* **Exclude From Sol Bindings (`ExcludeFromSolBindings`)**: Types excluded from Sol2 Lua binding generation.

```json
{
  "complete_exclusion": [
    "FUnversionedStructSchema",
    "UAISystemBase",
    "UBlueprint"
  ],
  "exclude_from_getters": [
    "FVector2D",
    "TStatId"
  ]
}
```
*[assets/Default_UVTD_Configs/Config/types_filter.json:1-131]() provides the comprehensive default exclusion lists.*

### Object Items (`object_items.json`)
`object_items.json` defines the core UDTs and engine classes inspected by UVTD, specifying bit flags indicating whether an item is valid for VTable analysis (`valid_for_vtable`) and/or member variable offset collection (`valid_for_member_vars`) [assets/Default_UVTD_Configs/Config/object_items.json:1-303]().

### Target PDBs (`pdbs_to_dump.json`)
`pdbs_to_dump.json` maintains an ordered array of relative paths pointing to engine PDB files spanning Unreal Engine versions `4.07` through `5.08` [assets/Default_UVTD_Configs/Config/pdbs_to_dump.json:1-33]().

Sources: [assets/Default_UVTD_Configs/Config/types_filter.json:1-131](), [assets/Default_UVTD_Configs/Config/object_items.json:1-303](), [assets/Default_UVTD_Configs/Config/pdbs_to_dump.json:1-33]()

---

## 3. Rename Maps and Version Normalization

To handle engine refactoring across minor and major versions without breaking client code, UVTD implements both class and member-level rename maps.

### Class Rename Map (`class_rename_map`)
The `class_rename_map` maps a PDB class name to the normalized name under which it is emitted [UVTD/include/UVTD/Config.hpp:77-82](). For instance, if the engine renamed a class outright (such as `UAssetClassProperty` becoming `USoftClassProperty` in `4.18` with an identical memory layout), emitting the old class under the unified new name guarantees a single set of member offsets across all versions.

### Member Rename Map (`member_rename_map`)
`member_rename_map.json` defines structured member renames using the `MemberRenameInfo` schema [assets/Default_UVTD_Configs/Config/member_rename_map.json:1-68](), [UVTD/include/UVTD/Config.hpp:22-28]():

```cpp
struct MemberRenameInfo
{
    File::StringType mapped_name{};
    File::StringType mapped_type_name{};
    bool generate_alias_setter{false};
    File::StringType description{};
};
```
For example, private fields in `UObjectBase` (`Class`, `Name`, `Outer`) are mapped to their internal reflections (`ClassPrivate`, `NamePrivate`, `OuterPrivate`) with alias setter generation enabled [assets/Default_UVTD_Configs/Config/member_rename_map.json:1-23]().

Sources: [UVTD/include/UVTD/Config.hpp:22-82](), [assets/Default_UVTD_Configs/Config/member_rename_map.json:1-68]()

---

## 4. PDB Naming and Suffix Mechanics (`PDBNameInfo`)

PDB files follow the naming convention `Major_Minor[_Suffix1][_Suffix2]` (e.g., `4_27`, `5_01_CasePreserving`) [UVTD/include/UVTD/PDBNameInfo.hpp:18-21](). The `RC::UVTD::PDBNameInfo` struct parses these strings into structured components to support specialized build variants and macro generation.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    direction TB
    PDBFile["PDB Filename Stem"] -->|"PDBNameInfo::parse()"| Parser["RC::UVTD::PDBNameInfo"]
    Parser -->|Extracts| MajMin["Major & Minor Version"]
    Parser -->|Extracts| Suffixes["Suffix Array & Count"]
    Parser -->|Derives| BaseVer["base_version (e.g. 4_27)"]
    Parser -->|Derives| MacroGen["suffix_to_macro() -> WithMacro"]
    
    style Parser fill:#none
    style MajMin fill:#none
    style Suffixes fill:#none
    style BaseVer fill:#none
    style MacroGen fill:#none
    
    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 2: PDB filename parsing and suffix resolution flow utilizing `RC::UVTD::PDBNameInfo`.*

The helper `ConfigUtil::HasSuffixVariant` scans `pdbs_to_dump` to verify if a suffix variant exists for a specific base version [UVTD/include/UVTD/ConfigUtil.hpp:172-179](), while `GetSuffixIfdefMacro` resolves preprocessor guards such as `WITH_CASE_PRESERVING_NAME` [UVTD/include/UVTD/ConfigUtil.hpp:159-168]().

Sources: [UVTD/include/UVTD/PDBNameInfo.hpp:18-176](), [UVTD/include/UVTD/ConfigUtil.hpp:159-179]()

---

## 5. Generated Layout Template INIs

UVTD generates and consumes layout template INIs (e.g., `MemberVariableLayout_4_26_Template.ini` and `VTableLayout_5_08_Template.ini`) per engine version. These files define absolute byte offsets, total struct sizes, and bitfield packing rules.

### Structure of `MemberVariableLayout` INIs
Each section corresponds to a reflected class or struct, listing member offsets in hexadecimal notation alongside metadata comments detailing type sizes and bitfield specifications [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:1-127]():

```ini
[UObjectBase]
; Total Size: 0x28
; EObjectFlags                        Size: 0x0004
ObjectFlags = 0x8
; int32                               Size: 0x0004
InternalIndex = 0xC
; UClass*                             Size: 0x0008
ClassPrivate = 0x10
; FName                               Size: 0x0008
NamePrivate = 0x18
; UObject*                            Size: 0x0008
OuterPrivate = 0x20
UEP_TotalSize = 0x28

[UGameViewportClient]
; uint32                              Size: 0x0004
bShowTitleSafeZone = 0x6C:0:1:4
```

### INI Parsing and Macro Application
At build and initialization time, UE4SS parses these template INIs using helper macro setters [UE4SS/generated_include/MacroSetter.hpp:1-22](). Bitfield indicators are parsed to extract bit positions, bit lengths, and storage sizes:

```cpp
auto ParseMemberOffset = [](const File::StringType& val_str, auto& offsets, auto& bitfields, const File::StringType& member_name)
{
    try {
        int32_t offset = std::stoi(val_str, nullptr, 0);
        offsets.emplace(member_name, offset);
        size_t colon1 = val_str.find(':');
        if (colon1 != File::StringType::npos && colon1 + 1 < val_str.size()) {
            uint8_t bit_pos = static_cast<uint8_t>(std::stoi(val_str.substr(colon1 + 1)));
            uint8_t bit_len = 1;
            uint8_t storage_size = 1;
            // Additional bitfield extraction...
            bitfields.emplace(member_name, Unreal::BitfieldInfo{bit_pos, bit_len, storage_size});
        }
    } catch (const std::exception&) {}
};
```

Sources: [assets/MemberVarLayoutTemplates/MemberVariableLayout_4_26_Template.ini:1-127](), [UE4SS/generated_include/MacroSetter.hpp:1-22]()

---

