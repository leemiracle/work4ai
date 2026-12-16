<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 9 Licensing · fetched 2026-11-16 -->

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)

</details>



This document explains the licensing terms for r2ghidra, including the GNU Lesser General Public License version 3 (LGPLv3) under which the project is distributed, implications for users and developers, requirements for distribution and modification, and the licenses of third-party dependencies.

For information about building and distributing r2ghidra, see [Build System](#6). For information about extending r2ghidra functionality, see [Extending r2ghidra](#8.2).

---

## License Overview

r2ghidra is distributed under the **GNU Lesser General Public License version 3 (LGPLv3)**. This license is specified in the [COPYING:1-2]() file at the root of the repository.

The LGPLv3 is a permissive copyleft license that allows r2ghidra to be used as a library component in both open-source and proprietary applications, while requiring that modifications to r2ghidra itself remain open source.

### Key License Characteristics

| Aspect | Requirement |
|--------|-------------|
| **Use** | Permitted for any purpose, commercial or non-commercial |
| **Modification** | Allowed; modified versions must be distributed under LGPLv3 |
| **Distribution** | Must include license text and source code or installation information |
| **Linking** | Proprietary applications may link dynamically without source disclosure |
| **Patent Grant** | Includes implicit patent license from contributors |
| **Warranty** | Provided "as-is" with no warranty |

**Diagram: r2ghidra License Hierarchy**

```mermaid
graph TB
    subgraph "r2ghidra Project"
        r2ghidra["r2ghidra<br/>LGPLv3"]
        CorePlugin["core_ghidra.cpp<br/>LGPLv3"]
        AnalPlugin["anal_ghidra.cpp<br/>LGPLv3"]
        R2Arch["R2Architecture.cpp<br/>LGPLv3"]
        R2Scope["R2Scope.cpp<br/>LGPLv3"]
        R2TypeFactory["R2TypeFactory.cpp<br/>LGPLv3"]
        SleighAsm["SleighAsm.cpp<br/>LGPLv3"]
    end
    
    subgraph "External Dependencies"
        GhidraNative["ghidra-native<br/>Apache 2.0"]
        Pugixml["pugixml<br/>MIT"]
        Zlib["zlib<br/>zlib License"]
        Radare2["radare2<br/>LGPLv3"]
    end
    
    subgraph "User Application"
        ProprietaryApp["Proprietary Application<br/>Any License"]
        OpenSourceApp["Open Source Application<br/>Any License"]
    end
    
    r2ghidra --> CorePlugin
    r2ghidra --> AnalPlugin
    r2ghidra --> R2Arch
    r2ghidra --> R2Scope
    r2ghidra --> R2TypeFactory
    r2ghidra --> SleighAsm
    
    r2ghidra --> GhidraNative
    r2ghidra --> Pugixml
    r2ghidra --> Zlib
    r2ghidra --> Radare2
    
    ProprietaryApp -.dynamic linking.-> r2ghidra
    OpenSourceApp -.static/dynamic linking.-> r2ghidra
```

Sources: [COPYING:1-166]()

---

## GNU Lesser General Public License v3

The LGPLv3 is based on the GNU General Public License version 3 (GPLv3) with additional permissions that make it suitable for library use. The license text in [COPYING:9-11]() states:

> "This version of the GNU Lesser General Public License incorporates the terms and conditions of version 3 of the GNU General Public License, supplemented by the additional permissions listed below."

### License Definitions

The LGPLv3 defines several key terms in [COPYING:13-41]():

| Term | Definition | Implication |
|------|------------|-------------|
| **The Library** | r2ghidra itself, including all source files | Subject to LGPLv3 terms |
| **Application** | Any work that uses r2ghidra's interface but is not based on it | Can be under any license |
| **Combined Work** | A work produced by combining/linking an Application with r2ghidra | Special linking provisions apply |
| **Linked Version** | The particular version of r2ghidra used in a Combined Work | Determines compatibility requirements |
| **Minimal Corresponding Source** | Source code for the Combined Work, excluding Application code | Only r2ghidra modifications must be disclosed |
| **Corresponding Application Code** | Object/source code for the Application itself | Does not need to be disclosed |

### Exception to Section 3 of GPLv3

The most important provision is in [COPYING:42-45]():

> "You may convey a covered work under sections 3 and 4 of this License without being bound by section 3 of the GNU GPL."

This means that unlike GPLv3, **LGPLv3 does not require applications that use r2ghidra to be open source**. This exception is what distinguishes LGPL from GPL and makes r2ghidra suitable for integration into proprietary software.

**Diagram: License Requirements by Usage Scenario**

```mermaid
graph TB
    subgraph "Usage Scenarios"
        UseAsIs["Use r2ghidra unmodified<br/>via dynamic linking"]
        ModifyR2ghidra["Modify r2ghidra source<br/>and distribute"]
        StaticLink["Statically link r2ghidra<br/>into application"]
        CreateDerivative["Create derivative work<br/>based on r2ghidra"]
    end
    
    subgraph "Requirements: Use As-Is"
        DynamicReq1["No source disclosure<br/>for your application"]
        DynamicReq2["Allow users to replace<br/>r2ghidra library"]
        DynamicReq3["Include copyright notices<br/>in documentation"]
    end
    
    subgraph "Requirements: Modifications"
        ModReq1["Distribute modified source<br/>under LGPLv3"]
        ModReq2["Document all changes<br/>prominently"]
        ModReq3["Provide install instructions<br/>if required"]
    end
    
    subgraph "Requirements: Static Linking"
        StaticReq1["Provide object files<br/>for relinking"]
        StaticReq2["OR: Use shared library<br/>mechanism instead"]
        StaticReq3["Include full license<br/>text"]
    end
    
    subgraph "Requirements: Derivative Works"
        DerivReq1["Entire work must be<br/>LGPLv3 or compatible"]
        DerivReq2["Disclose full source<br/>code"]
        DerivReq3["Cannot add further<br/>restrictions"]
    end
    
    UseAsIs --> DynamicReq1
    UseAsIs --> DynamicReq2
    UseAsIs --> DynamicReq3
    
    ModifyR2ghidra --> ModReq1
    ModifyR2ghidra --> ModReq2
    ModifyR2ghidra --> ModReq3
    
    StaticLink --> StaticReq1
    StaticLink --> StaticReq2
    StaticLink --> StaticReq3
    
    CreateDerivative --> DerivReq1
    CreateDerivative --> DerivReq2
    CreateDerivative --> DerivReq3
```

Sources: [COPYING:42-127]()

---

## Implications for Users

### Using r2ghidra As-Is

If you use r2ghidra without modification, you have minimal obligations:

1. **No Source Disclosure Required**: Your application source code does not need to be disclosed
2. **Dynamic Linking Preferred**: Load r2ghidra as a plugin to radare2 (the standard use case)
3. **Include Copyright Notices**: Include attribution in your documentation or about dialog

The typical usage pattern—installing r2ghidra via `r2pm` or package managers and using it through radare2's plugin system—fully complies with the license without any additional requirements.

### Commercial Use

r2ghidra can be used in commercial applications without restriction. The LGPLv3 explicitly permits commercial use, and dynamic linking (the standard integration method) does not require disclosing your proprietary application source code.

### Redistribution

If you redistribute r2ghidra (unmodified), you must:

1. **Include License Text**: Distribute the complete [COPYING:1-166]() file
2. **Preserve Copyright Notices**: Maintain all existing copyright headers
3. **Provide Source Access**: Either include source or provide instructions to obtain it

Sources: [COPYING:79-127]()

---

## Implications for Developers

### Modifying r2ghidra

If you modify r2ghidra source code and distribute your modified version, the requirements from [COPYING:47-61]() apply:

1. **License Modifications Under LGPLv3**: All changes must be released under LGPLv3
2. **Document Changes**: Clearly mark what was modified and when
3. **Provide Source Code**: Make the complete modified source available
4. **Maintain Functionality**: If your changes add new dependencies on application-provided functions, ensure graceful degradation

#### Example: Adding Custom Output Format

If you modify [core_ghidra.cpp]() to add a custom decompilation output format and distribute binaries:

- ✅ **Allowed**: Modifications can be distributed
- ⚠️ **Required**: Modified source must be provided under LGPLv3
- ⚠️ **Required**: Changes must be documented
- ✅ **Allowed**: Can be used in proprietary applications via dynamic linking

### Creating Derivative Works

A derivative work is one that incorporates substantial portions of r2ghidra code rather than just linking to it. Examples include:

- Copying classes like `R2Architecture` or `R2Scope` into a different project
- Creating a new decompiler that reuses significant r2ghidra code
- Forking r2ghidra to create a different tool

**Requirements for derivative works:**
- Entire derivative must be licensed under LGPLv3 or GPL-compatible license
- Cannot add additional restrictions
- Must provide complete source code

### Combined Works and Linking

The [COPYING:79-127]() section on Combined Works provides detailed requirements for applications that link with r2ghidra:

**Diagram: Linking Scenarios and Requirements**

```mermaid
graph TB
    subgraph "Dynamic Linking (Recommended)"
        DynLink["Application loads r2ghidra<br/>at runtime via radare2 plugin system"]
        DynReq1["Application can be<br/>any license"]
        DynReq2["Users can replace<br/>r2ghidra.so/dll"]
        DynReq3["Include copyright notice<br/>in application"]
        DynReq4["Provide copy of LGPLv3<br/>with distribution"]
    end
    
    subgraph "Static Linking"
        StatLink["Application embeds<br/>r2ghidra code"]
        StatReq1["Must provide object files<br/>for relinking"]
        StatReq2["OR: Switch to shared<br/>library mechanism"]
        StatReq3["Include installation<br/>information"]
        StatReq4["Minimal Corresponding Source<br/>must be available"]
    end
    
    subgraph "Header-Only Use"
        HeaderUse["Application includes<br/>r2ghidra headers"]
        HeaderReq1["If only using definitions:<br/>no restrictions"]
        HeaderReq2["If using substantial code<br/>from headers: LGPLv3 applies"]
        HeaderReq3["Must include copyright<br/>notice"]
    end
    
    DynLink --> DynReq1
    DynLink --> DynReq2
    DynLink --> DynReq3
    DynLink --> DynReq4
    
    StatLink --> StatReq1
    StatLink --> StatReq2
    StatLink --> StatReq3
    StatLink --> StatReq4
    
    HeaderUse --> HeaderReq1
    HeaderUse --> HeaderReq2
    HeaderUse --> HeaderReq3
```

Sources: [COPYING:79-127]()

### Object Code and Installation Information

If statically linking, [COPYING:99-126]() requires providing either:

**Option 4d0**: Convey the Minimal Corresponding Source and Corresponding Application Code in a form suitable for relinking

**Option 4d1**: Use a suitable shared library mechanism (dynamic linking)

Most developers should choose **Option 4d1** (dynamic linking), which is the standard r2ghidra deployment model.

---

## Dependency Licenses

r2ghidra depends on several third-party libraries, each with its own license:

### Dependency License Summary

| Dependency | License | Type | Compatibility |
|------------|---------|------|---------------|
| **ghidra-native** | Apache License 2.0 | Permissive | ✅ LGPLv3 compatible |
| **pugixml** | MIT License | Permissive | ✅ LGPLv3 compatible |
| **zlib** | zlib License | Permissive | ✅ LGPLv3 compatible |
| **radare2** | LGPLv3 | Copyleft | ✅ Same license |

### ghidra-native (Apache 2.0)

The Ghidra decompiler components (`libdecomp_static.a`, `slgh_static.a`) are licensed under Apache License 2.0. This is a permissive license compatible with LGPLv3. Key provisions:

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ⚠️ Patent grant included
- ⚠️ Must preserve copyright notices

The Apache 2.0 license does not impose copyleft requirements, so linking with LGPLv3 code (r2ghidra) is permitted.

### pugixml (MIT License)

Used in [R2PrintC]() for XML parsing. MIT License is highly permissive:

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ✅ Sublicensing allowed
- ⚠️ Must include copyright notice

### zlib (zlib License)

Used in [R2LoadImage]() for compression. Similar to MIT License:

- ✅ Commercial use allowed
- ✅ Modification allowed
- ✅ Distribution allowed
- ⚠️ Must acknowledge use in documentation

### radare2 (LGPLv3)

r2ghidra is a plugin for radare2, which is also LGPLv3. Since both use the same license, there are no compatibility concerns.

**Diagram: License Compatibility Flow**

```mermaid
graph LR
    subgraph "Permissive Dependencies"
        Apache["ghidra-native<br/>Apache 2.0"]
        MIT["pugixml<br/>MIT"]
        Zlib["zlib<br/>zlib"]
    end
    
    subgraph "r2ghidra Layer"
        R2Ghidra["r2ghidra<br/>LGPLv3"]
    end
    
    subgraph "Host Application"
        R2["radare2<br/>LGPLv3"]
    end
    
    subgraph "User Application"
        App["Your Application<br/>Any License"]
    end
    
    Apache -->|"Compatible"| R2Ghidra
    MIT -->|"Compatible"| R2Ghidra
    Zlib -->|"Compatible"| R2Ghidra
    
    R2Ghidra -->|"Plugin Interface"| R2
    
    App -->|"Dynamic Link"| R2
    App -->|"Uses Plugin"| R2Ghidra
```

Sources: Repository structure (ghidra-native, third-party directories)

---

## Distribution Requirements

### Binary Distribution

When distributing compiled r2ghidra binaries (e.g., `.so`, `.dll`, `.dylib` files):

**Required Components:**

1. **License Text**: Include complete [COPYING:1-166]() file
2. **Copyright Notices**: Preserve all copyright headers from source files
3. **Attribution**: Credit r2ghidra project and contributors
4. **Source Access**: Provide source code or written offer to provide it

**Optional but Recommended:**

- Include README with build instructions
- Document any configuration or dependencies
- Provide link to official repository: https://github.com/radareorg/r2ghidra

### Source Distribution

When distributing source code (e.g., via `git clone` or tarballs):

**Required:**
- Include [COPYING]() file in distribution root
- Preserve all copyright headers in source files
- Include build system files ([meson.build](), [Makefile.acr]())
- Maintain git submodule references if applicable

### Package Distribution

When creating packages (e.g., `.deb`, `.rpm`, `.pkg` files):

**Required:**
- Package metadata must declare LGPLv3 license
- Include license file in package documentation directory
- Provide source package or repository reference
- Respect packaging system conventions for license placement

Example from Debian packaging:
- License file: `/usr/share/doc/r2ghidra/copyright`
- Source reference in package control file

Sources: [COPYING:1-166]()

---

## Modification Requirements

### Source Code Modifications

When modifying r2ghidra source files, [COPYING:47-61]() requires:

1. **Mark Changes**: Add comments indicating what changed and when
2. **Preserve Headers**: Maintain existing copyright headers
3. **Add Your Copyright**: You may add your copyright for substantial contributions
4. **Document New Features**: Update documentation to reflect changes

**Example Modification Header:**

```cpp
// Original copyright preserved from R2Architecture.cpp
// Modified 2024 by Your Name <your@email.com>
// Changes: Added support for new architecture XYZ
```

### Contribution Requirements

If contributing modifications back to the r2ghidra project:

- Contributions are accepted under LGPLv3
- You retain copyright but grant LGPLv3 license
- Maintainers may require Developer Certificate of Origin (DCO)
- Follow project contribution guidelines in repository

### Forking and Derivative Projects

If creating a fork or derivative:

**Permitted:**
- Create public fork under LGPLv3
- Modify extensively for different purposes
- Distribute modified versions

**Required:**
- License fork under LGPLv3 or compatible
- Clearly identify as modified version
- Provide complete source code
- Cannot use "r2ghidra" name for incompatible forks (trademark considerations)

---

## Compliance Checklist

### For Users of Unmodified r2ghidra

- [ ] Using r2ghidra through radare2 plugin system (dynamic linking)
- [ ] No modifications to r2ghidra source code
- [ ] Copyright notices included in application documentation (if redistributing)
- [ ] License file provided with any r2ghidra distribution

### For Developers Modifying r2ghidra

- [ ] All modifications documented in source code
- [ ] Modified source code released under LGPLv3
- [ ] Complete source code provided with binary distributions
- [ ] [COPYING]() file included in all distributions
- [ ] Changes do not add incompatible license requirements
- [ ] Installation/build instructions provided

### For Static Linking Scenarios

- [ ] Object files provided for relinking, OR
- [ ] Shared library mechanism used instead
- [ ] Installation Information provided (if applicable)
- [ ] Minimal Corresponding Source available
- [ ] Full license text included with distribution

### For Commercial Distributions

- [ ] Dynamic linking method used (recommended)
- [ ] Copyright notices in product documentation
- [ ] License file accessible to users
- [ ] No additional restrictions imposed on r2ghidra
- [ ] Source code available (for r2ghidra modifications only)

---

## Frequently Asked Questions

### Can I use r2ghidra in closed-source commercial software?

**Yes.** When using r2ghidra via dynamic linking (the standard plugin model), your application can remain closed-source. You only need to:
- Include copyright notices
- Provide the r2ghidra license file
- Allow users to update the r2ghidra library independently

### Do I need to open-source my radare2 scripts that use r2ghidra?

**No.** Scripts and automation that call r2ghidra functionality are considered "Applications" under [COPYING:22-25](), not derivative works. They can remain proprietary.

### What if I modify r2ghidra for internal use only?

If modifications are **never distributed** outside your organization, you are not required to share the source code. However, if you deploy modified r2ghidra to customers or partners, source disclosure is required.

### Can I sell products that include r2ghidra?

**Yes.** LGPLv3 does not restrict commercial use or commercial distribution. You can sell products that include r2ghidra as long as you comply with the license terms (include license file, allow library replacement, etc.).

### How do I provide "Installation Information"?

For [COPYING:116-126](), Installation Information means:
- Build instructions for relinking the application with modified r2ghidra
- Toolchain and compiler information
- Any special procedures needed to install a modified r2ghidra library

If using dynamic linking, this typically means documenting the library search path and plugin installation directory.

### Are Ghidra's Sleigh specifications covered by LGPLv3?

Sleigh specifications (`.sla`, `.pspec`, `.cspec` files) from ghidra-native are covered by Apache License 2.0, not LGPLv3. These files can be used and distributed under Apache 2.0 terms.

---

## Legal Disclaimer

This document provides a technical explanation of r2ghidra's licensing and is not legal advice. For legal questions about license compliance, consult with a qualified attorney. The official license terms are contained in [COPYING:1-166](), and in case of any discrepancy between this documentation and the license file, the license file takes precedence.

For licensing questions specific to your use case, you may contact the r2ghidra maintainers at https://github.com/radareorg/r2ghidra.

Sources: [COPYING:1-166]()