<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · page 7 Migration Guides · fetched 2026-11-16 -->

# Migration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/logo-square.png](assets/logo-square.png)
- [assets/logo-square.svg](assets/logo-square.svg)
- [assets/logo.png](assets/logo.png)
- [assets/logo.svg](assets/logo.svg)
- [contributing.md](contributing.md)
- [docs/assets/logo-square.png](docs/assets/logo-square.png)
- [docs/library/misc/v1.2-to-v1.3.md](docs/library/misc/v1.2-to-v1.3.md)
- [readme.md](readme.md)

</details>



This document provides comprehensive guidance for migrating between ZenKit versions and from legacy APIs. It covers breaking changes, API updates, and recommended migration paths to help you update your codebase efficiently.

For information about building and configuring ZenKit, see the [Build System](#5.1) documentation. For API usage examples, see the [Quick Start Guide](#1.2).

## Overview

ZenKit has undergone significant evolution since its inception as the "phoenix" library. The migration guides in this section help you navigate version updates, API redesigns, and breaking changes. The most significant migration occurred in v1.3, which introduced:

- Library rebranding from "phoenix" to "ZenKit"
- Complete API surface redesign
- Build system configuration updates
- Performance-critical I/O abstraction changes

## Version History and Breaking Changes

The following timeline shows major ZenKit versions and their breaking changes:

```mermaid
graph LR
    subgraph "Legacy"
        Phoenix["phoenix<br/>snake_case API<br/>buffer-based I/O"]
    end
    
    subgraph "v1.2"
        V12["v1.2<br/>Deprecated vdf_file<br/>Introduced Vfs"]
    end
    
    subgraph "v1.3"
        V13["v1.3<br/>Rebranded to ZenKit<br/>PascalCase API<br/>Read/Write streams<br/>Deprecation warnings"]
    end
    
    subgraph "Future"
        V2["v2.0 (planned)<br/>Remove phoenix compat<br/>Clean API surface"]
    end
    
    Phoenix --> V12
    V12 --> V13
    V13 --> V2
    
    Phoenix -.->|"Deprecated APIs"| V12
    V12 -.->|"phoenix namespace compat"| V13
    V13 -.->|"Remove compat layer"| V2
```

**Breaking Changes by Version:**

| Version | Breaking Changes | Deprecations |
|---------|-----------------|--------------|
| v1.2 | None | `vdf_file`, `archive_reader::read_raw_bytes()`, `way_net::waypoint(string)` |
| v1.3 | Removed v1.2 deprecations, CMake target rename, namespace change | `phoenix::` namespace, `snake_case` names, `buffer` API |
| v2.0 | Will remove phoenix compatibility layer | N/A |

Sources: [readme.md:11-12](), [docs/library/misc/v1.2-to-v1.3.md:1-175]()

## Build System Migration

### CMake Configuration Changes

The v1.3 update requires changes to your CMake configuration. The following diagram shows the mapping between old and new CMake variables and targets:

```mermaid
graph TB
    subgraph "v1.2 CMake"
        OldTarget["target_link_libraries(my_app phoenix)"]
        OldVars["Build Variables"]
        PBE["PHOENIX_BUILD_EXAMPLES"]
        PBT["PHOENIX_BUILD_TESTS"]
        PBS["PHOENIX_BUILD_SHARED"]
        PI["PHOENIX_INSTALL"]
        PDS["PHOENIX_DISABLE_SANITIZERS"]
    end
    
    subgraph "v1.3 CMake"
        NewTarget["target_link_libraries(my_app zenkit)"]
        NewVars["Build Variables"]
        ZBE["ZK_BUILD_EXAMPLES"]
        ZBT["ZK_BUILD_TESTS"]
        ZBS["ZK_BUILD_SHARED"]
        ZEI["ZK_ENABLE_INSTALL"]
        ZEA["ZK_ENABLE_ASAN (ON by default)"]
        ZED["ZK_ENABLE_DEPRECATION (ON)"]
    end
    
    OldTarget -->|"Rename"| NewTarget
    
    PBE --> ZBE
    PBT --> ZBT
    PBS --> ZBS
    PI --> ZEI
    PDS -->|"Inverted logic"| ZEA
    NewVars --> ZED
```

**Required CMake Updates:**

| Old Variable/Target | New Variable/Target | Notes |
|---------------------|---------------------|-------|
| `phoenix` | `zenkit` | CMake target name |
| `PHOENIX_BUILD_EXAMPLES` | `ZK_BUILD_EXAMPLES` | Direct rename |
| `PHOENIX_BUILD_TESTS` | `ZK_BUILD_TESTS` | Direct rename |
| `PHOENIX_BUILD_SHARED` | `ZK_BUILD_SHARED` | Direct rename |
| `PHOENIX_INSTALL` | `ZK_ENABLE_INSTALL` | Direct rename |
| `PHOENIX_DISABLE_SANITIZERS` | `ZK_ENABLE_ASAN` | Logic inverted; ASAN now ON by default |
| N/A | `ZK_ENABLE_DEPRECATION` | New; enables compatibility warnings (ON by default) |

Sources: [docs/library/misc/v1.2-to-v1.3.md:14-22]()

## Core API Migration Patterns

### Stream Abstraction Migration

The most performance-critical migration involves replacing `phoenix::buffer` with the `zenkit::Read` and `zenkit::Write` stream abstractions. This change significantly improves I/O performance, especially with memory-mapped files.

```mermaid
graph TB
    subgraph "Legacy Buffer API"
        BufferMmap["buffer::mmap(path)"]
        BufferParse["Class::parse(buffer)"]
        
        BufferMmap --> BufferParse
    end
    
    subgraph "Modern Stream API"
        ReadFrom["Read::from(path)<br/>Read::from(vector)<br/>Read::from(istream)"]
        ReadMemory["ReadMemory"]
        ReadFile["ReadFile"]
        ReadMmap["ReadMmap"]
        LoadMethod["instance.load(Read*)"]
        
        ReadFrom --> ReadMemory
        ReadFrom --> ReadFile
        ReadFrom --> ReadMmap
        ReadMemory --> LoadMethod
        ReadFile --> LoadMethod
        ReadMmap --> LoadMethod
    end
    
    BufferMmap -.->|"Migrate to"| ReadFrom
    BufferParse -.->|"Migrate to"| LoadMethod
```

**Migration Pattern:**

```cpp
// Before (v1.2)
phoenix::buffer buf = phoenix::buffer::mmap("file.MDL");
phoenix::model mdl = phoenix::model::parse(buf);

// After (v1.3 - Performance Optimal)
zenkit::Model mdl {};
auto r = zenkit::Read::from("file.MDL");  // Memory-mapped
mdl.load(r.get());

// After (v1.3 - From Memory)
std::vector<uint8_t> data = /* ... */;
auto r = zenkit::Read::from(std::move(data));
mdl.load(r.get());
```

**Stream Type Selection:**

| Source | Recommended Stream | Method |
|--------|-------------------|--------|
| File path | `Read::from(std::filesystem::path)` | Automatically uses `ReadMmap` |
| Memory buffer | `Read::from(std::vector<uint8_t>&&)` | Uses `ReadMemory` |
| Input stream | `Read::from(std::istream&)` | Uses `ReadFile` |
| VFS node | `VfsNode::open_read()` | Returns appropriate stream |

Sources: [docs/library/misc/v1.2-to-v1.3.md:79-126](), [readme.md:98-103]()

### Virtual File System Migration

The `phoenix::vdf_file` class was deprecated in v1.2 and removed in v1.3. It has been replaced by `zenkit::Vfs`.

```mermaid
graph TB
    subgraph "Legacy vdf_file API"
        VdfOpen["vdf_file::open(path)"]
        VdfMerge["vdf_file::merge(other, override)"]
        VdfFind["vdf_file::find_entry(name)"]
        VdfEntryOpen["vdf_entry::open()"]
        VdfBuffer["Returns buffer"]
        
        VdfOpen --> VdfMerge
        VdfMerge --> VdfFind
        VdfFind --> VdfEntryOpen
        VdfEntryOpen --> VdfBuffer
    end
    
    subgraph "Modern Vfs API"
        VfsMount["Vfs::mount_disk(path, behavior)"]
        VfsFind["Vfs::find(name)"]
        VfsNodeOpen["VfsNode::open_read()"]
        VfsRead["Returns Read*"]
        
        VfsMount --> VfsFind
        VfsFind --> VfsNodeOpen
        VfsNodeOpen --> VfsRead
    end
    
    VdfOpen -.->|"Replace with"| VfsMount
    VdfFind -.->|"Replace with"| VfsFind
    VdfEntryOpen -.->|"Replace with"| VfsNodeOpen
```

**Migration Pattern:**

```cpp
// Before (v1.2)
phoenix::vdf_file anims = phoenix::vdf_file::open("Anims.vdf");
phoenix::vdf_file worlds = phoenix::vdf_file::open("Worlds.vdf");
phoenix::vdf_file root {""};
root.merge(worlds, false);
root.merge(anims, false);
phoenix::vdf_entry* world = root.find_entry("NewWorld.zen");
phoenix::buffer buf = world->open();

// After (v1.3)
zenkit::Vfs vfs {};
vfs.mount_disk("Anims.vdf", zenkit::VfsOverwriteBehavior::OLDER);
vfs.mount_disk("Worlds.vdf", zenkit::VfsOverwriteBehavior::OLDER);
zenkit::VfsNode* world = vfs.find("NewWorld.zen");
auto buf = world->open_read();
```

**VFS Overwrite Behaviors:**

| Behavior | Description |
|----------|-------------|
| `VfsOverwriteBehavior::NONE` | Do not overwrite existing entries |
| `VfsOverwriteBehavior::ALL` | Always overwrite existing entries |
| `VfsOverwriteBehavior::OLDER` | Overwrite only if newer timestamp |
| `VfsOverwriteBehavior::NEWER` | Overwrite only if older timestamp |

Sources: [docs/library/misc/v1.2-to-v1.3.md:26-67]()

### Namespace and Naming Convention Migration

ZenKit v1.3 introduces a comprehensive naming convention update, changing from `snake_case` to `PascalCase` and renaming the primary namespace from `phoenix` to `zenkit`.

```mermaid
graph LR
    subgraph "phoenix Namespace"
        PhoenixVfs["phoenix::Vfs"]
        PhoenixBuffer["phoenix::buffer"]
        PhoenixModel["phoenix::model"]
        PhoenixAnim["phoenix::animation"]
        PhoenixScript["phoenix::script"]
        PhoenixVm["phoenix::vm"]
        PhoenixVobs["phoenix::vobs::*"]
    end
    
    subgraph "zenkit Namespace"
        ZenkitVfs["zenkit::Vfs"]
        ZenkitRead["zenkit::Read"]
        ZenkitModel["zenkit::Model"]
        ZenkitAnim["zenkit::ModelAnimation"]
        ZenkitScript["zenkit::DaedalusScript"]
        ZenkitVm["zenkit::DaedalusVm"]
        ZenkitVobs["zenkit::V* (VNpc, VLight, etc.)"]
    end
    
    PhoenixVfs -.->|"Namespace change"| ZenkitVfs
    PhoenixBuffer -.->|"Replaced by"| ZenkitRead
    PhoenixModel -.->|"Rename"| ZenkitModel
    PhoenixAnim -.->|"Rename"| ZenkitAnim
    PhoenixScript -.->|"Rename"| ZenkitScript
    PhoenixVm -.->|"Rename"| ZenkitVm
    PhoenixVobs -.->|"Flatten + Prefix"| ZenkitVobs
```

**Class Name Migrations:**

| Legacy Name | Modern Name | Notes |
|-------------|-------------|-------|
| `phoenix::buffer` | `zenkit::Read` / `zenkit::Write` | Fundamental change |
| `phoenix::animation` | `zenkit::ModelAnimation` | Descriptive rename |
| `phoenix::script` | `zenkit::DaedalusScript` | Clarifies language |
| `phoenix::vm` | `zenkit::DaedalusVm` | Clarifies language |
| `phoenix::bounding_box` | `zenkit::AxisAlignedBoundingBox` | Full form |
| `phoenix::obb` | `zenkit::OrientedBoundingBox` | Full form |
| `phoenix::messages` | `zenkit::CutsceneLibrary` | Descriptive rename |
| `phoenix::vobs::Light` | `zenkit::VLight` | Namespace flattening |
| `phoenix::vobs::Npc` | `zenkit::VNpc` | Namespace flattening |
| `phoenix::vobs::Trigger` | `zenkit::VTrigger` | Namespace flattening |

**Enum Member Migrations:**

All enum members changed from `snake_case` to `SCREAMING_SNAKE_CASE`:

```cpp
// Before
phoenix::archive_format::binary
phoenix::game_version::gothic_1

// After
zenkit::ArchiveFormat::BINARY
zenkit::GameVersion::GOTHIC_1
```

Sources: [docs/library/misc/v1.2-to-v1.3.md:130-174]()

### Include Path Migration

Header file names have been updated to match the new naming convention. The following diagram shows the mapping:

```mermaid
graph TB
    subgraph "Legacy Includes"
        OldAnimation["phoenix/animation.hh"]
        OldMath["phoenix/math.hh"]
        OldMessages["phoenix/messages.hh"]
        OldScript["phoenix/script.hh"]
        OldVm["phoenix/vm.hh"]
        OldPhoenix["phoenix/phoenix.hh"]
        OldProto["phoenix/proto_mesh.hh"]
        OldVob["phoenix/vobs/vob.hh"]
        OldMob["phoenix/vobs/mob.hh"]
        OldDaedalusClass["phoenix/ext/daedalus_class.hh"]
        OldDds["phoenix/ext/dds_convert.hh"]
    end
    
    subgraph "Modern Includes"
        NewAnimation["zenkit/ModelAnimation.hh"]
        NewBoxes["zenkit/Boxes.hh"]
        NewCutscene["zenkit/CutsceneLibrary.hh"]
        NewScript["zenkit/DaedalusScript.hh"]
        NewVm["zenkit/DaedalusVm.hh"]
        NewCore["zenkit/Error.hh<br/>zenkit/Date.hh<br/>zenkit/Logger.hh<br/>zenkit/Misc.hh"]
        NewMRM["zenkit/MultiResolutionMesh.hh"]
        NewVob["zenkit/vobs/VirtualObject.hh"]
        NewMovable["zenkit/vobs/MovableObject.hh"]
        NewDaedalus["zenkit/addon/daedalus.hh"]
        NewTexcvt["zenkit/addon/texcvt.hh"]
    end
    
    OldAnimation -.-> NewAnimation
    OldMath -.-> NewBoxes
    OldMessages -.-> NewCutscene
    OldScript -.-> NewScript
    OldVm -.-> NewVm
    OldPhoenix -.-> NewCore
    OldProto -.-> NewMRM
    OldVob -.-> NewVob
    OldMob -.-> NewMovable
    OldDaedalusClass -.-> NewDaedalus
    OldDds -.-> NewTexcvt
```

**Include Migration Rules:**

1. Change `#include <phoenix/...>` to `#include <zenkit/...>`
2. Convert filename from `snake_case.hh` to `PascalCase.hh`
3. Check the special cases in the table below

**Special Cases:**

| Old Include | New Include(s) | Reason |
|-------------|---------------|--------|
| `phoenix/animation.hh` | `zenkit/ModelAnimation.hh` | Clarified type |
| `phoenix/math.hh` | `zenkit/Boxes.hh` | Focused scope |
| `phoenix/messages.hh` | `zenkit/CutsceneLibrary.hh` | Descriptive name |
| `phoenix/script.hh` | `zenkit/DaedalusScript.hh` | Language prefix |
| `phoenix/vm.hh` | `zenkit/DaedalusVm.hh` | Language prefix |
| `phoenix/phoenix.hh` | `zenkit/Error.hh`, `zenkit/Date.hh`, `zenkit/Logger.hh`, `zenkit/Misc.hh` | Split utility header |
| `phoenix/proto_mesh.hh` | `zenkit/MultiResolutionMesh.hh` | Full name |
| `phoenix/vobs/vob.hh` | `zenkit/vobs/VirtualObject.hh` | Full name |
| `phoenix/vobs/mob.hh` | `zenkit/vobs/MovableObject.hh` | Full name |
| `phoenix/ext/daedalus_class.hh` | `zenkit/addon/daedalus.hh` | Reorganization |
| `phoenix/ext/dds_convert.hh` | `zenkit/addon/texcvt.hh` | Reorganization |

Sources: [docs/library/misc/v1.2-to-v1.3.md:142-154]()

## Deprecated API Removals

The following APIs were deprecated in v1.2 and removed in v1.3:

```mermaid
graph TB
    subgraph "Removed in v1.3"
        VdfFile["vdf_file"]
        WaynetWaypoint["way_net::waypoint(string)"]
        RawBytes["archive_reader::read_raw_bytes()"]
        ModelScriptParse["model_script::parse_binary(buffer)"]
        CameraLock["vobs::camera_lock_mode"]
        CameraAlign["vob.camera_alignment"]
    end
    
    subgraph "Replacements"
        VfsNew["Vfs"]
        WaypointsDirect["way_net.waypoints member"]
        RawBytesSize["archive_reader::read_raw_bytes(size_t)"]
        ModelScriptLoad["model_script::parse(buffer)"]
        SpriteAlign["sprite_alignment"]
        SpriteFacing["vob.sprite_camera_facing_mode"]
    end
    
    VdfFile -.->|"Use"| VfsNew
    WaynetWaypoint -.->|"Use"| WaypointsDirect
    RawBytes -.->|"Use"| RawBytesSize
    ModelScriptParse -.->|"Use"| ModelScriptLoad
    CameraLock -.->|"Use"| SpriteAlign
    CameraAlign -.->|"Use"| SpriteFacing
```

**Complete Removal List:**

| Removed API | Replacement | Migration Action |
|-------------|-------------|------------------|
| `vdf_file` class | `Vfs` class | Use `Vfs::mount_disk()` and `Vfs::find()` |
| `way_net::waypoint(std::string const&)` | Direct member access | Access `waypoints` vector directly |
| `archive_reader::read_raw_bytes()` | `archive_reader::read_raw_bytes(size_t)` | Specify byte count parameter |
| `model_script::parse_binary(buffer)` | `model_script::parse(buffer)` | Unified parse method |
| `vobs::camera_lock_mode` | `sprite_alignment` | Renamed for clarity |
| `vob.camera_alignment` | `vob.sprite_camera_facing_mode` | Renamed for clarity |

Sources: [docs/library/misc/v1.2-to-v1.3.md:68-77]()

## Migration Checklist

Use this checklist to ensure complete migration:

### Build System

- [ ] Update `CMakeLists.txt` to link against `zenkit` instead of `phoenix`
- [ ] Rename all `PHOENIX_*` variables to `ZK_*`
- [ ] Invert logic for `PHOENIX_DISABLE_SANITIZERS` → `ZK_ENABLE_ASAN`
- [ ] Consider enabling `ZK_ENABLE_DEPRECATION=ON` to identify issues
- [ ] Rebuild project and verify successful compilation

### Performance-Critical Changes

- [ ] Replace all `buffer::mmap()` calls with `Read::from(path)`
- [ ] Replace all `Class::parse(buffer)` calls with `instance.load(Read*)`
- [ ] Update VFS usage from `vdf_file` to `Vfs`
- [ ] Replace `VfsNode::open()` with `VfsNode::open_read()`
- [ ] Verify performance improvements in debug builds

### API Surface Updates

- [ ] Change all `phoenix::` namespace references to `zenkit::`
- [ ] Update include paths from `<phoenix/...>` to `<zenkit/...>`
- [ ] Rename class/struct/enum types from `snake_case` to `PascalCase`
- [ ] Update enum members to `SCREAMING_SNAKE_CASE`
- [ ] Apply special renames (e.g., `animation` → `ModelAnimation`)
- [ ] Flatten `phoenix::vobs::*` to `zenkit::V*` types

### Deprecated API Removal

- [ ] Remove any usage of `vdf_file` class
- [ ] Remove `way_net::waypoint(string)` calls
- [ ] Update `archive_reader::read_raw_bytes()` calls with size parameter
- [ ] Replace `model_script::parse_binary()` with `parse()`
- [ ] Rename `camera_lock_mode` to `sprite_alignment`
- [ ] Rename `camera_alignment` to `sprite_camera_facing_mode`

### Testing and Validation

- [ ] Run all unit tests
- [ ] Test file loading performance
- [ ] Verify VDF archive mounting
- [ ] Test Daedalus VM integration
- [ ] Validate archive reading/writing
- [ ] Check model and animation loading

Sources: [docs/library/misc/v1.2-to-v1.3.md:1-175]()

## Compatibility Layer

ZenKit v1.3 includes a compatibility layer that provides type aliases and deprecated APIs to ease migration. This layer is enabled by default through `ZK_ENABLE_DEPRECATION=ON`.

**Compatibility Features:**

- `phoenix` namespace aliases for common types
- `snake_case` type aliases for `PascalCase` types
- Deprecated method warnings with suggested replacements
- Backward-compatible enum values

**Recommended Approach:**

1. **Initial migration:** Enable deprecation warnings (`ZK_ENABLE_DEPRECATION=ON`)
2. **Identify issues:** Build project and review compiler warnings
3. **Gradual updates:** Migrate code section by section
4. **Validate:** Test after each migration step
5. **Clean build:** Eventually disable compatibility for clean codebase

**Warning:** The compatibility layer will be removed in v2.0. Complete migration before upgrading to v2.0.

Sources: [docs/library/misc/v1.2-to-v1.3.md:20-24]()

## Detailed Migration Guides

### v1.2 to v1.3 Migration

For comprehensive step-by-step migration instructions, code examples, and troubleshooting tips, refer to the dedicated migration guide in the documentation:

**Guide Location:** `docs/library/misc/v1.2-to-v1.3.md`

**Topics Covered:**
- Required CMake configuration changes
- Performance-critical I/O migration
- Complete API naming reference
- Code-by-code migration examples
- Common pitfalls and solutions

Sources: [readme.md:11-12](), [docs/library/misc/v1.2-to-v1.3.md:1-175]()

## Getting Help

If you encounter issues during migration:

1. **Check compiler warnings:** With `ZK_ENABLE_DEPRECATION=ON`, the compiler provides specific guidance
2. **Review the compatibility headers:** Located in `include/phoenix/`, these show type aliases
3. **Consult the Reference Documentation:** Available at the project website
4. **Open a discussion:** Use GitHub Discussions for migration questions
5. **Report bugs:** Open GitHub Issues for migration-related bugs

Sources: [readme.md:25-28](), [contributing.md:1-35]()