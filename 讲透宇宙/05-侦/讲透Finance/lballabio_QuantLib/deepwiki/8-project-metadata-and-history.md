<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 8 Project Metadata and History · fetched 2026-11-12 -->

# Project Metadata and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/config.docs](Docs/pages/config.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [configure.ac](configure.ac)
- [ql/config.hpp.cfg](ql/config.hpp.cfg)
- [ql/experimental/Makefile.am](ql/experimental/Makefile.am)
- [ql/experimental/all.hpp](ql/experimental/all.hpp)
- [ql/patterns/singleton.hpp](ql/patterns/singleton.hpp)
- [ql/userconfig.hpp](ql/userconfig.hpp)
- [ql/version.cpp](ql/version.cpp)
- [ql/version.hpp](ql/version.hpp)
- [test-suite/compiledboostversion.cpp](test-suite/compiledboostversion.cpp)
- [tools/version_number.txt](tools/version_number.txt)

</details>



This page documents QuantLib's versioning system, licensing, contributor tracking, and release management processes. These metadata systems ensure consistent version identification across build systems, maintain proper attribution to contributors, and automate the release workflow.

For information about building the library with different configurations, see [Configuration Options](#4.2). For details about the CI/CD automation that validates releases, see [CI/CD Infrastructure](#6).

---

## Version Management System

QuantLib uses a three-component version number in the format `MAJOR.MINOR.PATCH` (e.g., `1.42.0`). During development, the version string includes a `-dev` suffix (e.g., `1.42-dev`). Release candidates append `-rc` (e.g., `1.41-rc`).

### Version Number Storage Locations

Version information must be manually synchronized across three primary files:

```mermaid
graph TB
    subgraph "Version Definition Files"
        CONFIGURE["configure.ac<br/>AC_INIT macro<br/>Line 2"]
        VERSION_HPP["ql/version.hpp<br/>QL_VERSION macro<br/>Line 35"]
        CMAKE["CMakeLists.txt<br/>QUANTLIB_VERSION_*<br/>Lines 7-10"]
    end
    
    subgraph "Generated Files"
        PKGCONFIG["quantlib.pc<br/>pkg-config metadata"]
        CONFIG_HPP["ql/config.hpp<br/>PACKAGE_VERSION"]
        QLDEFINES["ql/qldefines.hpp<br/>QL_HEX_VERSION"]
    end
    
    subgraph "Documentation"
        NEWS["News.md<br/>Release notes"]
        CHANGELOG["ChangeLog.txt<br/>Git commit log"]
    end
    
    CONFIGURE -->|"./autogen.sh<br/>./configure"| PKGCONFIG
    CONFIGURE -->|"./autogen.sh<br/>./configure"| CONFIG_HPP
    CMAKE -->|"cmake configure"| CONFIG_HPP
    CMAKE -->|"cmake configure"| QLDEFINES
    VERSION_HPP -.documents.-> NEWS
    
    style CONFIGURE fill:#e1f5ff
    style VERSION_HPP fill:#e1f5ff
    style CMAKE fill:#e1f5ff
```

**Version Number Components:**

| Component | File | Macro/Variable | Example Value |
|-----------|------|----------------|---------------|
| String | [configure.ac:2]() | `AC_INIT` second argument | `"1.42-dev"` |
| String | [ql/version.hpp:35]() | `QL_VERSION` | `"1.42-dev"` |
| Hexadecimal | [ql/version.hpp:38]() | `QL_HEX_VERSION` | `0x01420000` |
| Major | [CMakeLists.txt:7]() | `QUANTLIB_VERSION_MAJOR` | `1` |
| Minor | [CMakeLists.txt:8]() | `QUANTLIB_VERSION_MINOR` | `42` |
| Patch | [CMakeLists.txt:9]() | `QUANTLIB_VERSION_PATCH` | `0` |
| Package String | [CMakeLists.txt:14]() | `PACKAGE_VERSION` | `"1.42-dev"` |

Sources: [configure.ac:2-4](), [ql/version.hpp:35-38](), [CMakeLists.txt:6-18]()

### Version Update Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PR as Pull Request
    participant Bot as lballabio[bot]
    participant Files as Version Files
    
    Note over Dev,Files: Manual Version Update
    Dev->>Files: Edit configure.ac
    Dev->>Files: Edit ql/version.hpp
    Dev->>Files: Edit CMakeLists.txt
    Dev->>PR: Create PR
    
    Note over Bot,Files: Automated Release Process
    Bot->>Files: Update changelog<br/>(prepare-release-candidate.yml)
    Bot->>Files: Set version to X.Y-rc
    Bot->>Files: Tag release candidate
    
    Note over Bot,Files: After Testing
    Bot->>Files: Set version to X.Y
    Bot->>Files: Create release tag
    Bot->>Files: Set version to X.(Y+1)-dev
```

**Automated Workflows:**

The version update process is partially automated through GitHub Actions workflows:

- **[.github/workflows/prepare-release-candidate.yml]()** - Sets version to release candidate (`X.Y-rc`), updates `ChangeLog.txt`
- **[.github/workflows/prepare-release.yml]()** - Sets version to final release (`X.Y`)
- **[.github/workflows/increase-version-number.yml]()** - Increments to next development version (`X.(Y+1)-dev`)

These workflows modify [configure.ac:2](), [ql/version.hpp:35,38](), and [CMakeLists.txt:7-10]() using automated commits from the `lballabio[bot]` account.

Sources: [ChangeLog.txt:1-90](), [tools/version_number.txt:1-10]()

### Boost Version Compatibility

QuantLib tracks the Boost version it was compiled against to detect version mismatches:

```cpp
// ql/version.hpp
std::size_t compiledBoostVersion();
```

The function `compiledBoostVersion()` is implemented in [ql/version.cpp:38-41]() and marked with `QL_FORCE_NONINLINE` to prevent inlining. This ensures it returns the Boost version from the compiled library, not the header version seen by client code. The test suite validates this in [test-suite/compiledboostversion.cpp:34-40]().

Sources: [ql/version.hpp:44-48](), [ql/version.cpp:38-41](), [test-suite/compiledboostversion.cpp:34-40]()

---

## License and Copyright

QuantLib is released under a **modified BSD License** (also known as the XFree86-style license). This is a permissive, non-copyleft free software license that is GPL-compatible and OSI-certified.

### License Characteristics

```mermaid
graph LR
    subgraph "License Properties"
        BSD["Modified BSD License"]
        OSI["OSI Certified<br/>Open Source"]
        GPL["GPL Compatible"]
        NONCOPYLEFT["Non-Copyleft<br/>Free Software"]
    end
    
    subgraph "Permissions"
        REDISTRIBUTE["Redistribute<br/>Source & Binary"]
        MODIFY["Modify"]
        COMMERCIAL["Commercial Use<br/>with Proprietary<br/>Extensions"]
    end
    
    BSD --> OSI
    BSD --> GPL
    BSD --> NONCOPYLEFT
    BSD --> REDISTRIBUTE
    BSD --> MODIFY
    BSD --> COMMERCIAL
```

The license text is maintained in [LICENSE.TXT:1-219]() and documented in [Docs/pages/license.docs:1-30](). Key characteristics from the license documentation:

- **Non-copyleft**: Modifications and proprietary extensions can be commercialized
- **GPL-compatible**: Can be combined with GPL-licensed code
- **OSI-certified**: Meets Open Source Initiative certification criteria
- **Permissive attribution**: Requires copyright notice preservation but allows proprietary derivatives

Sources: [LICENSE.TXT:192-218](), [Docs/pages/license.docs:9-28]()

### Copyright Holders

The library has accumulated copyright from multiple organizations and individual contributors over 25+ years:

**Primary Organizations:**
- **RiskMap srl** (2000-2003) - Original authors
- **StatPro Italia srl** (2003-2021) - Primary maintainer
- **Ferdinando Ametrano** (2004-2015) - Core contributor
- **Klaus Spanderen** (2004-2025) - Longest individual contribution span

**Recent Contributors (2025):**
- Eugene Toder
- Hiroto Ogawa  
- Kareem Fareed
- Paolo D'Elia
- Sotirios Papathanasopoulos
- Uzair Beg
- William Day

The full copyright list in [LICENSE.TXT:2-181]() contains over 150 copyright entries spanning organizations, universities (e.g., Master IMAFA - Université de Nice), banks (e.g., Skandinaviska Enskilda Banken), and individual contributors.

Sources: [LICENSE.TXT:2-181](), [ChangeLog.txt:64-68]()

### License File Updates

The copyright list is automatically maintained:

```mermaid
graph LR
    subgraph "Automated Maintenance"
        WORKFLOW[".github/workflows/<br/>copyrights.yml"]
        BOT["lballabio[bot]"]
        LICENSE["LICENSE.TXT"]
    end
    
    subgraph "Manual Process"
        COMMIT["New Contribution<br/>with Copyright Header"]
        SCAN["Scan source files<br/>for Copyright lines"]
    end
    
    COMMIT --> SCAN
    SCAN --> WORKFLOW
    WORKFLOW --> BOT
    BOT --> LICENSE
    
    style WORKFLOW fill:#e1f5ff
```

The [.github/workflows/copyrights.yml]() workflow scans source files for copyright headers and updates [LICENSE.TXT:2-181]() automatically. Recent automated updates are visible in commits like [ChangeLog.txt:741-744]().

Sources: [ChangeLog.txt:741-744](), [LICENSE.TXT:1-219]()

---

## Contributors and Acknowledgments

### Contributor Tracking

QuantLib maintains a comprehensive list of 300+ contributors in [Contributors.txt:1-336](). The file is alphabetically sorted and includes:

**Contributor Categories:**
- Individual developers
- Corporate contributors (identified by affiliation)
- Academic contributors (universities, research institutions)

**Acknowledgment Format:**
```
Name,
Name,
Name,
...
and Name.
```

Recent additions (from [ChangeLog.txt:64-68]()):
- **2025 contributors**: 7 new contributors added in version 1.41

Sources: [Contributors.txt:1-336](), [ChangeLog.txt:64-68]()

### External Code Attribution

Beyond individual contributors, QuantLib acknowledges external code sources:

```mermaid
graph TB
    subgraph "External Code Sources"
        JACKEL["Peter Jäckel<br/>'Monte Carlo Methods in Finance'<br/>Book code"]
        ARGONNE["University of Chicago<br/>Argonne National Laboratory"]
        JOE_KUO["Stephen Joe & Frances Kuo<br/>Sobol sequences<br/>BSD-style license"]
    end
    
    subgraph "Integration Points"
        MCARLO["ql/methods/montecarlo/<br/>Monte Carlo framework"]
        SOBOL["ql/math/randomnumbers/<br/>Sobol sequence generators"]
    end
    
    JACKEL --> MCARLO
    JOE_KUO --> SOBOL
    ARGONNE -.general contribution.-> MCARLO
```

These attributions are documented in both [LICENSE.TXT:182-189]() and [Contributors.txt:330-335]().

Sources: [LICENSE.TXT:182-189](), [Contributors.txt:330-336]()

### Contributor Documentation

The contributor list is exposed through Doxygen documentation:

- [Docs/pages/authors.docs:20-23]() includes `Contributors.txt` via `\htmlinclude`
- The generated page appears in the reference documentation as a "Contributors" section

Sources: [Docs/pages/authors.docs:1-25]()

---

## Release Process

### Release Workflow Stages

The QuantLib release process involves three automated stages:

```mermaid
stateDiagram-v2
    [*] --> Development
    Development --> ReleaseCandidate: prepare-release-candidate.yml
    ReleaseCandidate --> Testing: CI validation
    Testing --> ReleaseCandidate: Fix issues
    Testing --> Final: prepare-release.yml
    Final --> Published: publish-release.yml
    Published --> NextDev: increase-version-number.yml
    NextDev --> Development
    
    note right of ReleaseCandidate
        Version: X.Y-rc
        ChangeLog condensed
        Tag: vX.Y-rc
    end note
    
    note right of Final
        Version: X.Y
        Tag: vX.Y
        GitHub release created
    end note
    
    note right of NextDev
        Version: X.(Y+1)-dev
        Ready for new features
    end note
```

**Workflow Files:**
1. **[.github/workflows/prepare-release-candidate.yml]()** - Initiated manually, creates RC tag
2. **[.github/workflows/prepare-release.yml]()** - Creates final release tag
3. **[.github/workflows/publish-release.yml]()** - Publishes documentation and artifacts
4. **[.github/workflows/increase-version-number.yml]()** - Increments version for next cycle

Sources: Workflow references from system overview context

### Changelog Management

The changelog follows a specific condensation process during release:

**Development Phase:**
- [ChangeLog.txt:1-XXXXX]() contains full git commit log
- Every commit is preserved with full details

**Release Candidate Phase:**
- Changelog is condensed to ~2000 lines (from [ChangeLog.txt:18]() showing 11008→1946 lines)
- Commit "Update changelog" triggers condensation
- Older releases moved to archive

**Example from Recent Release (v1.41-rc):**
```
commit 5225d64206cd4f2555b5cf3a03b20ca55405d934
Author: lballabio[bot] <224797326+lballabio-bot@users.noreply.github.com>
Date:   Mon, 5 Jan 2026 19:24:10 +0000

    Update changelog

 ChangeLog.txt | 11008 ++++++++++-------------------------------------
 1 file changed, 1946 insertions(+), 9062 deletions(-)
```

Sources: [ChangeLog.txt:12-30]()

### Version Tag Management

Version tags follow the pattern:

| Stage | Version String | Tag Name | Example Commit |
|-------|----------------|----------|----------------|
| Development | `X.Y-dev` | None | Normal development |
| Release Candidate | `X.Y-rc` | `vX.Y-rc` | [ChangeLog.txt:21-30]() |
| Final Release | `X.Y` | `vX.Y` | [ChangeLog.txt:1-10]() |

**Tag Creation Process:**
1. Bot commits version change to `configure.ac`, `ql/version.hpp`, `CMakeLists.txt`
2. Bot updates `ChangeLog.txt` (condensed for RC/release)
3. Bot creates annotated git tag
4. GitHub Actions workflow publishes release

Sources: [ChangeLog.txt:1-30]()

### Release Notes

Release notes are maintained in [News.md:1-42]():

**Structure:**
```markdown
Changes for QuantLib X.Y
========================

Removals and deprecations
-------------------------
[Details of removed/deprecated features]

Full list of pull requests
--------------------------
[Link to GitHub release page]
```

**Deprecation Policy:**
- Features deprecated in version X.Y are listed with migration guidance
- Removals occur in X.(Y+5) or later (e.g., v1.36 deprecations removed in v1.41)
- Each deprecated item includes reasoning and alternative approaches

Example from [News.md:10-31]():
- Old engine constructors deprecated with replacements specified
- Empty experimental headers deprecated (functionality moved to main library)
- Alternative approaches documented for each deprecation

Sources: [News.md:1-42]()

---

## Project Metadata File Locations

### Configuration and Metadata Files

```mermaid
graph TB
    subgraph "Build System Metadata"
        CONFIGURE["configure.ac<br/>Autotools configuration<br/>Version, package info"]
        CMAKE["CMakeLists.txt<br/>CMake configuration<br/>Version, options"]
        PKGCONFIG["quantlib.pc.in<br/>pkg-config template"]
    end
    
    subgraph "Library Metadata"
        VERSION["ql/version.hpp<br/>Version macros<br/>Boost compatibility"]
        CONFIG["ql/config.hpp.cfg<br/>CMake config template"]
        USERCONFIG["ql/userconfig.hpp<br/>Manual config<br/>(Windows)"]
    end
    
    subgraph "Documentation Metadata"
        LICENSE["LICENSE.TXT<br/>BSD license<br/>Copyright holders"]
        CONTRIBUTORS["Contributors.txt<br/>Contributor list"]
        NEWS["News.md<br/>Release notes"]
        CHANGELOG["ChangeLog.txt<br/>Git commit log"]
        HISTORY["Docs/pages/history.docs<br/>Version history page"]
    end
    
    CONFIGURE -->|generates| PKGCONFIG
    CONFIGURE -->|generates| CONFIG
    CMAKE -->|generates| CONFIG
    VERSION -.included in.-> CONFIG
```

**File Responsibilities:**

| File | Purpose | Update Method |
|------|---------|---------------|
| [configure.ac:1-577]() | Autotools version, feature detection | Manual + autogen.sh |
| [CMakeLists.txt:1-287]() | CMake version, build options | Manual |
| [ql/version.hpp:1-53]() | Version macros, Boost check | Manual |
| [ql/userconfig.hpp:1-165]() | Windows-specific manual config | Manual editing |
| [ql/config.hpp.cfg:1-47]() | CMake config template | Generated |
| [LICENSE.TXT:1-219]() | License and copyrights | Automated scan |
| [Contributors.txt:1-336]() | Contributor acknowledgments | Manual |
| [News.md:1-42]() | Release notes | Manual |
| [ChangeLog.txt:1-XXXXX]() | Full git history | Automated |

Sources: [configure.ac:1-577](), [CMakeLists.txt:1-287](), [ql/version.hpp:1-53](), [ql/userconfig.hpp:1-165](), [ql/config.hpp.cfg:1-47](), [LICENSE.TXT:1-219](), [Contributors.txt:1-336](), [News.md:1-42](), [ChangeLog.txt:1-90]()

### Documentation Pages

Doxygen-based documentation includes metadata pages:

- **[Docs/pages/history.docs:18-23]()** - Links to GitHub releases page
- **[Docs/pages/license.docs:1-30]()** - Embeds LICENSE.TXT and explains licensing
- **[Docs/pages/authors.docs:20-23]()** - Includes Contributors.txt
- **[Docs/pages/config.docs:1-161]()** - Documents configuration macros

These `.docs` files use Doxygen comment syntax to generate HTML documentation pages integrated into the reference manual.

Sources: [Docs/pages/history.docs:1-24](), [Docs/pages/license.docs:1-30](), [Docs/pages/authors.docs:1-25](), [Docs/pages/config.docs:1-161]()

---

## User Configuration System

QuantLib provides compile-time configuration through preprocessor macros documented in [Docs/pages/config.docs:19-160]().

### Configuration Macro Categories

**Error Reporting:**
- `QL_ERROR_FUNCTIONS` - Add function info to error messages
- `QL_ERROR_LINES` - Add file/line info to error messages
- `QL_ENABLE_TRACING` - Enable runtime tracing (performance impact)

**Safety and Performance:**
- `QL_EXTRA_SAFETY_CHECKS` - Extra runtime checks (may prevent inlining)
- `QL_FASTER_LAZY_OBJECTS` - Optimize notification propagation (default: ON)
- `QL_THROW_IN_CYCLES` - Throw on notification cycles vs. silent break

**Threading:**
- `QL_ENABLE_SESSIONS` - Thread-local singletons for multi-threaded use
- `QL_ENABLE_THREAD_SAFE_OBSERVER_PATTERN` - Thread-safe observer (for JVM/.NET GC)

**Standard Library vs. Boost:**
- `QL_USE_STD_ANY` - Use `std::any` instead of `boost::any` (default: ON)
- `QL_USE_STD_OPTIONAL` - Use `std::optional` instead of `boost::optional` (default: ON)  
- `QL_USE_STD_SHARED_PTR` - Use `std::shared_ptr` instead of `boost::shared_ptr` (default: OFF)

**Financial Conventions:**
- `QL_USE_INDEXED_COUPON` - Use indexed coupons vs. par coupons in floating legs
- `QL_HIGH_RESOLUTION_DATE` - Intraday datetime resolution (experimental)

**Testing:**
- `QL_ENABLE_PARALLEL_UNIT_TEST_RUNNER` - Parallel test execution on multi-core

### Configuration Methods by Platform

**Linux/Unix (Autotools):**
```bash
./configure --enable-sessions --enable-error-lines
```
Macros defined in generated [ql/config.hpp]() via [configure.ac:91-438]()

**Windows (Manual):**
Edit [ql/userconfig.hpp:24-164]() to uncomment desired macros:
```cpp
#ifndef QL_ERROR_FUNCTIONS
//#   define QL_ERROR_FUNCTIONS  // Uncomment to enable
#endif
```

**CMake (All platforms):**
```bash
cmake -DQL_ENABLE_SESSIONS=ON -DQL_ERROR_LINES=ON ..
```
Options defined in [CMakeLists.txt:41-72](), written to [ql/config.hpp]() via [ql/config.hpp.cfg:30-44]()

Sources: [ql/userconfig.hpp:24-164](), [configure.ac:91-438](), [CMakeLists.txt:41-72](), [ql/config.hpp.cfg:30-44](), [Docs/pages/config.docs:19-160]()

---

## Singleton Pattern and Sessions

The `Singleton` template class in [ql/patterns/singleton.hpp:24-113]() implements the singleton pattern with optional session support.

### Session-Based Singleton Behavior

```mermaid
graph LR
    subgraph "QL_ENABLE_SESSIONS undefined (default)"
        GLOBAL_OFF["Singleton::instance()"]
        SINGLE["Single static instance<br/>shared across all threads"]
        GLOBAL_OFF --> SINGLE
    end
    
    subgraph "QL_ENABLE_SESSIONS defined"
        GLOBAL_ON["Singleton<T, Global=false>"]
        LOCAL["thread_local static<br/>Per-thread instance"]
        GLOBAL_TRUE["Singleton<T, Global=true>"]
        SHARED["static instance<br/>Shared across threads"]
        
        GLOBAL_ON --> LOCAL
        GLOBAL_TRUE --> SHARED
    end
    
    style LOCAL fill:#e1f5ff
    style SHARED fill:#ffe1e1
```

**Implementation Details:**

When `QL_ENABLE_SESSIONS` is enabled ([ql/patterns/singleton.hpp:76-99]()):
- `Singleton<T, std::integral_constant<bool, false>>` returns `thread_local static T` 
- `Singleton<T, std::integral_constant<bool, true>>` returns `static T`
- Settings like evaluation date, index fixings become per-thread

**GCC Workaround:**
For GCC versions < 8.4, the `instance()` method is compiled with `-O0` due to compiler bug #91757 ([ql/patterns/singleton.hpp:78-84]()).

**Thread Safety:**
The singleton instance creation is thread-safe via C++11 static initialization guarantees. However, subsequent operations on the singleton must be synchronized within the singleton implementation itself ([ql/patterns/singleton.hpp:51-53]()).

Sources: [ql/patterns/singleton.hpp:24-113]()

---

