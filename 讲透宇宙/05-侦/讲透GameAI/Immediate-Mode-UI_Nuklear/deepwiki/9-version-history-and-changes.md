<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 9 Version History and Changes · fetched 2026-11-12 -->

# Version History and Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example/canvas.c
- example/extended.c
- example/file_browser.c
- example/skinning.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h

</details>



This page documents the evolution of the Nuklear library through its version history. It provides a chronological record of changes, enhancements, bug fixes, and API modifications that have occurred throughout the development of the library. For information about the specific features and components of Nuklear, please refer to the relevant sections in the [Overview](#1) and [Core Architecture](#3) pages.

## Versioning System

Nuklear follows semantic versioning with a three-component version number format (X.Y.Z):

- **X**: Major version number - incremented for API and library breaking changes
- **Y**: Minor version number - incremented for non-breaking API and library changes
- **Z**: Patch version number - incremented for bug fixes with no direct changes to the API

```mermaid
graph LR
    A["Version: X.Y.Z"] --> B["X: Major Version"]
    A --> C["Y: Minor Version"]
    A --> D["Z: Patch Version"]
    
    B --> B1["Breaking API Changes"]
    C --> C1["Non-breaking Additions/Changes"]
    D --> D1["Bug Fixes"]
```

Sources: [src/CHANGELOG:1-9]()

## Version Timeline

The following diagram illustrates the major version transitions of Nuklear, highlighting significant architectural shifts in the library:

```mermaid
flowchart LR
    A["v1.x.x
    (2016-2017)
    Initial Release"] --> B["v2.x.x
    (2017-2018)
    Window Position & Size API"]
    
    B --> C["v3.x.x
    (2018)
    Color System Changes"]
    
    C --> D["v4.x.x
    (2018-Present)
    Buffer Management
    & Type System"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
```

Sources: [src/CHANGELOG:85-104](), [src/CHANGELOG:95-107](), [src/CHANGELOG:109-113]()

## Major Version Milestones

### Version 4.x.x (2018-Present)

Version 4 introduced substantial changes to how Nuklear handles buffers and memory management. This major version also introduced improved type handling and significantly enhanced many core components of the library.

#### Key Changes in 4.x

- **Memory Management**: Changed how buffers are cleared and handled, removing automatic buffer clearing in `nk_draw_list_clear` [src/CHANGELOG:86-88]()
- **Boolean Type**: Added `nk_bool` with `NK_INCLUDE_STANDARD_BOOL` flag [src/CHANGELOG:57-58]()
- **Font System**: Improved memory handling for font atlas [src/CHANGELOG:55-56]()
- **9-Slice Scaling**: Added 9-slice scaling support for widget styles [src/CHANGELOG:43-44]()
- **Input Handling**: Added `NK_KEYSTATE_BASED_INPUT` to improve state-based backends [src/CHANGELOG:83-84]()
- **Widget Accessibility**: Added widget disable functionality with `nk_widget_disable_begin()` and `nk_widget_disable_end()` [src/CHANGELOG:18-19]()
- **Font Rendering**: Fixed font baking and merging issues [src/CHANGELOG:44-47]()

### Version 3.x.x (2018)

Version 3 introduced significant changes to the color system and improved many visual elements.

#### Key Changes in 3.x

- **Color System**: Revamped the color picker API, adding conversion between float and byte color representations [src/CHANGELOG:95-100]()
- **Panel Window**: Fixed border drawing and cursor data calculation [src/CHANGELOG:90-92]()
- **Group API**: Added `nk_group_begin_titled` for separated group identifier and title [src/CHANGELOG:93-94]()

### Version 2.x.x (2017)

Version 2 represented a significant API change in how window positioning and sizing works.

#### Key Changes in 2.x

- **Window API**: Changed window positioning and sizing API to require window name and operate outside the window building process [src/CHANGELOG:109-112]()
- **Window Flags**: Added `NK_WINDOW_NO_INPUT` and `NK_WINDOW_NOT_INTERACTIVE` flags [src/CHANGELOG:145-146]()
- **Scrolling**: Added horizontal scrolling support [src/CHANGELOG:149-150]()
- **Window Management**: Fixed issues with window closing behavior [src/CHANGELOG:108-109]()

### Version 1.x.x (2016-2017)

The initial major version of Nuklear established the foundation of the library.

#### Key Changes in 1.x

- **Layout System**: Added various layout improvements including auto layout with minimum row height [src/CHANGELOG:126-132]()
- **Font System**: Simplified font atlas memory management [src/CHANGELOG:345-348]()
- **Widget Features**: Added text wrapping, property editing, file browser, and other UI components [src/CHANGELOG:164-165](), [src/CHANGELOG:142-143]()
- **Window Management**: Added scrollbar hiding, software cursor support, and other window features [src/CHANGELOG:339-343]()

## Component Evolution

The following diagram illustrates how key components of Nuklear have evolved across versions:

```mermaid
graph TD
    subgraph "Core Evolution"
        A1["Window Management"] --> A2["v1.x: Basic Scrolling"]
        A2 --> A3["v2.x: Position API Change"]
        A3 --> A4["v3.x: Panel Improvements"]
        A4 --> A5["v4.x: Enhanced Window Flags"]
        
        B1["Font System"] --> B2["v1.x: Initial Implementation"]
        B2 --> B3["v2.x: Font Improvements"]
        B3 --> B4["v3.x: Font Merging Fixes"]
        B4 --> B5["v4.x: Font Atlas Allocator"]
        
        C1["Input System"] --> C2["v1.x: Basic Input"]
        C2 --> C3["v2.x: Key & Button Improvements"]
        C3 --> C4["v3.x: Mouse & Key Fixes"]
        C4 --> C5["v4.x: State-Based Input"]
    end
```

Sources: [src/CHANGELOG:149-150](), [src/CHANGELOG:109-112](), [src/CHANGELOG:92-93](), [src/CHANGELOG:83-84](), [src/CHANGELOG:345-349](), [src/CHANGELOG:55-56]()

## Release Frequency

The following table summarizes the release pace of Nuklear across years:

| Year | Major Versions | Minor Versions | Patch Versions | Notable Changes |
|------|---------------|----------------|----------------|-----------------|
| 2016 | 1.x           | 1.00 - 1.40    | Multiple       | Initial library establishment |
| 2017 | 1.x → 2.x     | 1.41 - 2.00    | Multiple       | Window API revision |
| 2018 | 2.x → 3.x → 4.x | 2.01 - 4.01    | Multiple       | Color system, buffer management |
| 2019 | 4.x           | 4.01 - 4.04    | Multiple       | Font baking, scrolling API |
| 2020 | 4.x           | 4.04 - 4.06    | Multiple       | Boolean type, combo system |
| 2021 | 4.x           | 4.06 - 4.09    | Multiple       | 9-slice scaling, spacer widget |
| 2022 | 4.x           | 4.09 - 4.10    | Multiple       | Rule widget, window fixes |
| 2023 | 4.x           | 4.10 - 4.12    | Multiple       | Widget alignment, disable API |
| 2024-2025 | 4.x       | 4.12          | Multiple       | Type conversion fixes, scrolling fixes |

Sources: [src/CHANGELOG:10-62]()

## Backward Compatibility Considerations

Nuklear provides guidance on backward compatibility through its changelog when breaking changes occur. Major version changes (e.g., 1.x → 2.x) typically introduce breaking changes to the API. The most significant backward compatibility considerations to be aware of include:

1. **Window API (v2.0.0)**: Changed how window position and size are modified, requiring the window name and function calls to happen outside the window building process [src/CHANGELOG:109-112]()

2. **Color API (v3.0.0)**: Changed the color picker API due to issues with conversion between float and byte color representations [src/CHANGELOG:95-100]()

3. **Buffer Management (v4.0.0)**: Changed how `nk_draw_list_clear` works, no longer clearing provided buffers [src/CHANGELOG:86-88]()

4. **Type System (v4.04.0)**: Added `nk_bool` type, which may impact code that assumed boolean types [src/CHANGELOG:57-58]()

```mermaid
flowchart TD
    A[Code Migration] --> B{Major Version Change?}
    B -->|Yes| C["Check Changelog for Breaking Changes"]
    B -->|No| D["Check for Relevant Bug Fixes"]
    
    C --> E["Update Code to Comply with API Changes"]
    C --> F["Test All UI Functionality"]
    
    D --> G["Apply Relevant Bug Fixes"]
    D --> H["Minimal Testing Required"]
    
    E --> I["Full Regression Testing"]
    G --> I
```

Sources: [src/CHANGELOG:109-112](), [src/CHANGELOG:95-100](), [src/CHANGELOG:86-88](), [src/CHANGELOG:57-58]()

## Fixing Memory Issues

Over time, Nuklear has addressed various memory-related issues:

1. **Memory Leaks**: Fixed memory leaks caused by popups, panels, and repeated closing [src/CHANGELOG:168-169]()

2. **Buffer Management**: Improved handling of command buffers and fixed issues with buffer allocation sizes [src/CHANGELOG:58-59]()

3. **Font System**: Enhanced memory management for font atlas and fixed segmentation faults during font rebaking [src/CHANGELOG:78-80]()

4. **Window Pool**: Moved window/table pool into the header to simplify memory management [src/CHANGELOG:336-338]()

Sources: [src/CHANGELOG:168-169](), [src/CHANGELOG:58-59](), [src/CHANGELOG:78-80](), [src/CHANGELOG:336-338]()

## Common Bug Fixes

Throughout its development, Nuklear has resolved numerous bugs. Some of the most significant categories of fixes include:

1. **Layout Issues**: Fixed row spacing, panel padding, and widget positioning problems [src/CHANGELOG:143-144](), [src/CHANGELOG:312-313]()

2. **Input Handling**: Improved keyboard input, mouse interactions, and event processing [src/CHANGELOG:272-274](), [src/CHANGELOG:141-142]()

3. **Drawing Glitches**: Fixed rendering issues with various widgets and visual elements [src/CHANGELOG:178-179](), [src/CHANGELOG:118-119]()

4. **Window Behavior**: Addressed issues with window closing, minimizing, and focus management [src/CHANGELOG:108-109](), [src/CHANGELOG:165-166]()

5. **Text Editing**: Fixed numerous text input, cursor, and editing bugs [src/CHANGELOG:194-196](), [src/CHANGELOG:151-153]()

Sources: [src/CHANGELOG:143-144](), [src/CHANGELOG:312-313](), [src/CHANGELOG:272-274](), [src/CHANGELOG:141-142](), [src/CHANGELOG:178-179](), [src/CHANGELOG:118-119](), [src/CHANGELOG:108-109](), [src/CHANGELOG:165-166](), [src/CHANGELOG:194-196](), [src/CHANGELOG:151-153]()

## Contributing to Nuklear

When contributing to Nuklear, it's important to understand how version numbers are incremented. The project follows these guidelines:

1. **Major Version (X)**: Incremented for API or library breaking changes that require users to update their code
2. **Minor Version (Y)**: Incremented for non-breaking API additions or changes that maintain backward compatibility
3. **Patch Version (Z)**: Incremented for bug fixes that do not change the API

The changelog in Nuklear is maintained in the `src/CHANGELOG` file with the format:
```
[date] ([x.y.z]) - [description]
- [changes]
```

All contributors should ensure their changes are properly documented in this format.

Sources: [src/CHANGELOG:1-9]()

---

