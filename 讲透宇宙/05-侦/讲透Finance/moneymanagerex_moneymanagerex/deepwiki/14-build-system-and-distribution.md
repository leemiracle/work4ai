<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 14 Build System and Distribution · fetched 2026-11-12 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/paths.cpp](src/paths.cpp)
- [src/paths.h](src/paths.h)
- [src/wizard_update.cpp](src/wizard_update.cpp)
- [src/wizard_update.h](src/wizard_update.h)

</details>



## Purpose and Scope

This document describes the build system, packaging, and distribution infrastructure for MoneyManagerEx. It covers the CMake-based multi-platform build configuration, version management, dependency handling, resource packaging, platform-specific installers, portable mode support, and the automated update checking system. 

For information about runtime path and resource management, see [Path and Resource Management](#2.3). For update checking functionality, see [Update System](#2.2).

---

## Build System Architecture

MoneyManagerEx uses CMake as its build system to support compilation on Windows, macOS, and Linux. The build process extracts version information, manages dependencies, compiles source code, packages resources, and generates platform-specific installers.

```mermaid
graph TB
    NEWS["NEWS File<br/>(Version Source)"]
    CMAKE["CMakeLists.txt<br/>(Build Configuration)"]
    BUILDH["src/build.h<br/>(Generated)"]
    
    subgraph "Source Files"
        CPP["C++ Sources<br/>src/**/*.cpp"]
        HEADERS["Headers<br/>src/**/*.h"]
    end
    
    subgraph "Dependencies"
        WX["wxWidgets 3.2+"]
        WXSQL["wxSQLite3"]
        CURL["CURL"]
        FMT["fmt Library"]
        RAPID["RapidJSON"]
        LUA["Lua 5.4+"]
    end
    
    subgraph "Resources"
        PO["Translation Files<br/>po/*.po"]
        THEMES["themes/system-themes/"]
        REPORTS["general-reports/packages/"]
        RES["resources/"]
    end
    
    subgraph "Build Process"
        MSGFMT["msgfmt<br/>(PO to MO)"]
        ZIP["create_zip()<br/>(Resource Archives)"]
        COMPILE["C++ Compiler<br/>(MSVC/GCC/Clang)"]
    end
    
    subgraph "Output Artifacts"
        MMEXTHEME[".mmextheme Archives"]
        GRM[".grm Archives"]
        MO["MO Files"]
        BINARY["mmex Binary"]
    end
    
    NEWS --> CMAKE
    CMAKE --> BUILDH
    
    CMAKE --> WX
    CMAKE --> WXSQL
    CMAKE --> CURL
    CMAKE --> FMT
    CMAKE --> RAPID
    CMAKE --> LUA
    
    CPP --> COMPILE
    HEADERS --> COMPILE
    WX --> COMPILE
    WXSQL --> COMPILE
    CURL --> COMPILE
    FMT --> COMPILE
    
    COMPILE --> BINARY
    
    PO --> MSGFMT
    MSGFMT --> MO
    
    THEMES --> ZIP
    REPORTS --> ZIP
    ZIP --> MMEXTHEME
    ZIP --> GRM
    
    RES --> BINARY
    MO --> BINARY
    MMEXTHEME --> BINARY
    GRM --> BINARY
```

**Sources:** [CMakeLists.txt:1-107]()

---

## Version Management

### Version Extraction from NEWS File

The build system extracts version information from the NEWS file using regex patterns. This ensures that version numbers are maintained in a single authoritative location.

```mermaid
graph LR
    NEWS["NEWS File<br/>'Version 1.7.0 Alpha'"]
    REGEX["Regex Pattern<br/>^Version .*"]
    PARSE["Version Parser<br/>CMake string operations"]
    VARS["Version Variables<br/>MMEX_VERSION<br/>MMEX_VERSION_ALPHA<br/>MMEX_VERSION_BETA<br/>MMEX_VERSION_RC"]
    BUILDH["src/build.h<br/>#define MMEX_VERSION_WITH_UNSTABLE"]
    
    NEWS --> REGEX
    REGEX --> PARSE
    PARSE --> VARS
    VARS --> BUILDH
```

The version extraction logic supports semantic versioning with optional pre-release suffixes:

| Version String Format | Example | Variables Set |
|----------------------|---------|---------------|
| `X.Y.Z` | `1.7.0` | Stable release |
| `X.Y.Z Alpha` | `1.7.0 Alpha` | `MMEX_VERSION_ALPHA = 0` |
| `X.Y.Z Alpha N` | `1.7.0 Alpha 1` | `MMEX_VERSION_ALPHA = 1` |
| `X.Y.Z Beta` | `1.7.0 Beta` | `MMEX_VERSION_BETA = 0` |
| `X.Y.Z RC` | `1.7.0 RC` | `MMEX_VERSION_RC = 0` |

**Sources:** [CMakeLists.txt:23-92]()

### Generated Build Information

The build system generates `src/build.h` at configuration time with preprocessor definitions:

```cpp
#define BUILD_DATE __DATE__
#define BUILD_TIME __TIME__
#define MMEX_VERSION_WITH_UNSTABLE "1.7.0-Alpha.1"
```

**Sources:** [CMakeLists.txt:103-106]()

### Git Metadata

Git metadata is extracted during configuration and stored in CMake variables:

| Variable | Command | Purpose |
|----------|---------|---------|
| `GIT_BRANCH` | `git symbolic-ref --short -q HEAD` | Current branch name |
| `GIT_COMMIT_HASH` | `git log -1 --format=%h` | Short commit hash |
| `GIT_COMMIT_DATE` | `git log -1 --format=%cd --date=short` | Commit date (ISO format) |

**Sources:** [CMakeLists.txt:108-127]()

---

## Dependency Management

### Required Dependencies

MoneyManagerEx requires the following external libraries:

```mermaid
graph TB
    MMEX["mmex Executable"]
    
    subgraph "GUI Framework"
        WX["wxWidgets 3.2+<br/>Components:<br/>core, qa, html, xml,<br/>aui, adv, stc,<br/>webview, base"]
    end
    
    subgraph "Data & Storage"
        WXSQL["wxSQLite3<br/>Database with encryption"]
    end
    
    subgraph "Networking"
        CURL["CURL<br/>HTTP/HTTPS operations"]
    end
    
    subgraph "Parsing & Formatting"
        RAPID["RapidJSON<br/>JSON parsing"]
        FMT["fmt Library<br/>String formatting"]
    end
    
    subgraph "Scripting"
        LUA["Lua 5.4+<br/>Report scripting"]
    end
    
    MMEX --> WX
    MMEX --> WXSQL
    MMEX --> CURL
    MMEX --> RAPID
    MMEX --> FMT
    MMEX --> LUA
```

**Sources:** [CMakeLists.txt:339-449](), [CMakeLists.txt:452]()

### VCPKG Integration

The build system automatically detects and integrates with VCPKG package manager if available:

```mermaid
graph LR
    ENV["Environment Variable<br/>VCPKG_ROOT"]
    CHECK["CMake Check<br/>if VCPKG_ROOT defined"]
    TOOLCHAIN["Set CMAKE_TOOLCHAIN_FILE<br/>$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake"]
    TRIPLET["Set VCPKG_TARGET_TRIPLET<br/>from VCPKG_DEFAULT_TRIPLET"]
    DEPS["VCPKG-provided<br/>Dependencies"]
    
    ENV --> CHECK
    CHECK -->|Yes| TOOLCHAIN
    TOOLCHAIN --> TRIPLET
    TRIPLET --> DEPS
```

**Sources:** [CMakeLists.txt:59-72]()

### wxWidgets Configuration

wxWidgets is configured as an INTERFACE library target with proper include directories, compile definitions, and link libraries:

```cmake
# Component selection
find_package(wxWidgets 2.9.2 REQUIRED
    COMPONENTS core qa html xml aui adv stc webview base
    OPTIONAL_COMPONENTS scintilla)

# Interface library setup
add_library(wxWidgets INTERFACE)
target_include_directories(wxWidgets SYSTEM INTERFACE ${wxWidgets_INCLUDE_DIRS})
target_link_libraries(wxWidgets INTERFACE ${wxWidgets_LIBRARIES})
target_compile_options(wxWidgets INTERFACE ${wxWidgets_CXX_FLAGS})
target_compile_definitions(wxWidgets INTERFACE 
    ${wxWidgets_DEFINITIONS}
    wxNO_UNSAFE_WXSTRING_CONV=1)
```

**Sources:** [CMakeLists.txt:340-366]()

### CURL Configuration

The build system supports multiple methods of finding CURL:

1. **CMake Config Mode** (CURL >= 7.57): `find_package(CURL CONFIG)`
2. **PkgConfig Mode**: Uses `pkg-config` to locate library
3. **CMake Module Mode**: Traditional FindCURL.cmake

The system automatically detects whether CURL is static or shared and sets appropriate compile definitions (`CURL_STATICLIB` for static builds).

**Sources:** [CMakeLists.txt:368-449]()

---

## Resource Packaging

### Theme Packaging

Themes are packaged as `.mmextheme` ZIP archives containing SVG icons and JSON metadata.

```mermaid
graph TB
    THEMESDIR["themes/system-themes/<br/>Each subdirectory is a theme"]
    
    subgraph "Theme Contents"
        ICONS["SVG Icon Files"]
        MANIFEST["theme.json<br/>Metadata"]
        OTHER["Other Assets"]
    end
    
    GETSUBDIRS["GETSUBDIRS() Macro<br/>Scan for theme directories"]
    FOREACH["FOREACH Loop<br/>Process each theme"]
    ZIP["create_zip() Function<br/>Package as ZIP"]
    OUTPUT["<themename>.mmextheme<br/>Output in build directory"]
    TARGET["generate_theme_files<br/>CMake Custom Target"]
    
    THEMESDIR --> GETSUBDIRS
    GETSUBDIRS --> FOREACH
    FOREACH --> ZIP
    ZIP --> OUTPUT
    OUTPUT --> TARGET
    
    ICONS --> ZIP
    MANIFEST --> ZIP
    OTHER --> ZIP
```

The `create_zip()` function is a CMake wrapper around `cmake -E tar`:

```cmake
function(create_zip output_file input_files working_dir)
    add_custom_command(
        COMMAND ${CMAKE_COMMAND} -E tar "cf" "${output_file}" --format=zip -- ${input_files}
        WORKING_DIRECTORY "${working_dir}"
        OUTPUT  "${output_file}"
        DEPENDS ${input_files}
        COMMENT "Zipping to ${output_file}."
    )
endfunction()
```

**Sources:** [CMakeLists.txt:478-506]()

### Report Packaging

Custom reports are packaged as `.grm` (General Report Manager) archives:

```mermaid
graph TB
    REPORTSDIR["general-reports/packages/<br/>Organized by group/report"]
    
    subgraph "Report Components"
        DESC["description.txt<br/>Report metadata"]
        LUA["luacontent.lua<br/>Report logic"]
        SQL["sqlcontent.sql<br/>Data query"]
        TEMPLATE["template.htt<br/>HTML template"]
    end
    
    SCAN["Two-level directory scan<br/>Group → Report"]
    ZIP["create_zip() Function"]
    OUTPUT["<group>-<report>.grm<br/>Output archive"]
    TARGET["generate_grm_files<br/>CMake Custom Target"]
    
    REPORTSDIR --> SCAN
    SCAN --> ZIP
    ZIP --> OUTPUT
    OUTPUT --> TARGET
    
    DESC --> ZIP
    LUA --> ZIP
    SQL --> ZIP
    TEMPLATE --> ZIP
```

Archive naming convention: `<group>-<report>.grm` (e.g., `Cash Flow-Daily.grm`)

**Sources:** [CMakeLists.txt:508-522]()

---

## Platform-Specific Packaging

### Windows Packaging

Windows builds support two distribution modes via NSIS installer or ZIP archive:

```mermaid
graph TB
    BUILD["mmex.exe Build"]
    
    subgraph "Installation Mode"
        NSIS["NSIS Installer<br/>mmex-x.y.z-win64.exe"]
        NSIS_CONFIG["CPACK_NSIS_* Variables"]
        REGISTRY["Registry Entries"]
        SHORTCUTS["Start Menu Shortcuts"]
    end
    
    subgraph "Portable Mode"
        ZIP["ZIP Archive<br/>mmex-x.y.z-win64-portable.zip"]
        MMEXINI["mmexini.db3<br/>(Empty settings DB)"]
        PORTABLE_OPT["MMEX_PORTABLE_INSTALL<br/>CMake Option"]
    end
    
    subgraph "Included Components"
        WXDLLS["wxWidgets DLLs<br/>wx*321u*.dll"]
        WEBVIEW["WebView2Loader.dll"]
        MSVC["MSVC Runtime<br/>vcruntime*.dll"]
        UCRT["UCRT Libraries"]
    end
    
    BUILD --> NSIS
    BUILD --> ZIP
    
    PORTABLE_OPT -->|ON| MMEXINI
    MMEXINI --> ZIP
    
    NSIS_CONFIG --> NSIS
    NSIS --> REGISTRY
    NSIS --> SHORTCUTS
    
    WXDLLS --> NSIS
    WXDLLS --> ZIP
    WEBVIEW --> NSIS
    WEBVIEW --> ZIP
    MSVC --> NSIS
    MSVC --> ZIP
    UCRT --> NSIS
    UCRT --> ZIP
```

**wxWidgets DLL Detection:**

The build system detects wxWidgets DLL names based on version and configuration:

| Version Type | DLL Prefix | Example |
|--------------|------------|---------|
| Stable (3.2.0, 3.2.2) | `32u` | `wxmsw32u_core.dll` |
| Development (3.2.1, 3.2.3) | `321u` | `wxmsw321u_core.dll` |
| Debug | `321ud` | `wxmsw321ud_core.dll` |

Custom build suffixes are also checked: `vc_mmex.dll`, `vc_custom.dll`, `vc_x64_mmex.dll`, `vc_x64_custom.dll`

**Sources:** [CMakeLists.txt:551-637](), [CMakeLists.txt:842-854]()

### macOS Packaging

macOS applications are packaged as application bundles (`.app`) distributed via DMG:

```mermaid
graph TB
    BUILD["mmex Binary"]
    
    subgraph "Application Bundle Structure"
        BUNDLE["MMEX.app/"]
        CONTENTS["Contents/"]
        MACOS["MacOS/mmex<br/>(Executable)"]
        RESOURCES["Resources/<br/>mmex.icns"]
        SHAREDSUPPORT["SharedSupport/<br/>Documentation"]
        PLIST["Info.plist<br/>(Generated)"]
    end
    
    subgraph "DMG Package"
        DMG["Money Manager Ex.dmg"]
        BACKGROUND["dmg-background.png"]
        DS_STORE["DS_Store<br/>(Icon positions)"]
    end
    
    subgraph "Info.plist Properties"
        BUNDLE_NAME["CFBundleName"]
        BUNDLE_ID["CFBundleIdentifier<br/>org.moneymanagerex.mmex"]
        BUNDLE_VER["CFBundleVersion"]
        SHORT_VER["CFBundleShortVersionString"]
        ICON_FILE["CFBundleIconFile"]
    end
    
    BUILD --> BUNDLE
    BUNDLE --> CONTENTS
    CONTENTS --> MACOS
    CONTENTS --> RESOURCES
    CONTENTS --> SHAREDSUPPORT
    CONTENTS --> PLIST
    
    PLIST --> BUNDLE_NAME
    PLIST --> BUNDLE_ID
    PLIST --> BUNDLE_VER
    PLIST --> SHORT_VER
    PLIST --> ICON_FILE
    
    BUNDLE --> DMG
    BACKGROUND --> DMG
    DS_STORE --> DMG
```

**Info.plist Configuration:**

The bundle properties are set via CMake target properties:

| Property | Value |
|----------|-------|
| `MACOSX_BUNDLE_BUNDLE_NAME` | `MMEX` |
| `MACOSX_BUNDLE_EXECUTABLE_NAME` | `mmex` |
| `MACOSX_BUNDLE_GUI_IDENTIFIER` | `org.moneymanagerex.mmex` |
| `MACOSX_BUNDLE_BUNDLE_VERSION` | `1.7.0A1` (short form) |
| `MACOSX_BUNDLE_SHORT_VERSION_STRING` | `1.7.0` |
| `MACOSX_BUNDLE_INFO_PLIST` | `resources/MacOSXBundleInfo.plist.in` |

**Sources:** [CMakeLists.txt:321-327](), [CMakeLists.txt:531-549](), [CMakeLists.txt:834-841]()

### Linux Packaging

Linux builds generate distribution-specific packages based on detected Linux distribution:

```mermaid
graph TB
    DETECT["Linux Distribution Detection<br/>lsb_release or /etc/os-release"]
    
    subgraph "Debian-based Distributions"
        DEB["DEB Package<br/>mmex_x.y.z-1_amd64.deb"]
        DEB_META["Package Metadata<br/>Section: misc<br/>Priority: extra"]
        SHLIBDEPS["Automatic Dependency<br/>Resolution"]
    end
    
    subgraph "RPM-based Distributions"
        RPM["RPM Package<br/>mmex-x.y.z-1.fc38.x86_64.rpm"]
        RPM_META["Package Metadata<br/>License: GPL-2+"]
        AUTOREQ["Automatic Requirements<br/>Detection"]
    end
    
    subgraph "Slackware"
        TXZ["TXZ Package<br/>mmex-x.y.z-x86_64-1_slack15.0.txz"]
        SLACK_DESC["slack-desc<br/>Package description"]
        DOINST["doinst.sh<br/>Post-install script"]
    end
    
    subgraph "AppStream Metadata"
        APPSTREAM["org.moneymanagerex.MMEX.metainfo.xml"]
        NEWS_MERGE["appstreamcli news-to-metainfo<br/>Merge NEWS into metadata"]
        VALIDATE["appstreamcli validate<br/>Metadata validation"]
    end
    
    DETECT -->|Ubuntu, Debian,<br/>Linuxmint, Raspbian| DEB
    DETECT -->|Fedora, CentOS,<br/>openSUSE| RPM
    DETECT -->|Slackware| TXZ
    
    DEB_META --> DEB
    SHLIBDEPS --> DEB
    
    RPM_META --> RPM
    AUTOREQ --> RPM
    
    SLACK_DESC --> TXZ
    DOINST --> TXZ
    
    NEWS_MERGE --> APPSTREAM
    APPSTREAM --> VALIDATE
    VALIDATE --> DEB
    VALIDATE --> RPM
```

**AppStream Metadata Generation:**

The build system generates AppStream metadata with release information merged from the NEWS file:

1. **Version Detection:** Check `appstreamcli --version`
2. **Conditional Processing:**
   - AppStream < 0.12.9: Copy template directly (no NEWS merge)
   - AppStream 0.12.9-0.14.5: Merge "Miscellaneous" section into "Bugfix"
   - AppStream >= 0.14.6: Standard NEWS merge
3. **Validation:**
   - AppStream >= 0.15.4: Strict validation (`--strict --no-net`)
   - AppStream 0.12.3-0.15.3: Standard validation
   - AppStream < 0.12.3: Skip validation

**Sources:** [CMakeLists.txt:129-197](), [CMakeLists.txt:676-734](), [CMakeLists.txt:761-833]()

---

## Installation Paths and Directory Structure

### Path Configuration by Platform

```mermaid
graph LR
    subgraph "Windows"
        WIN_DOC[". (root)<br/>Documentation"]
        WIN_RES["res/<br/>Resources"]
        WIN_THEMES["res/themes/<br/>Themes"]
        WIN_REPORTS["res/reports/<br/>Reports"]
    end
    
    subgraph "macOS"
        MAC_DOC["MMEX.app/Contents/SharedSupport/doc/<br/>Documentation"]
        MAC_RES["MMEX.app/Contents/Resources/<br/>Resources"]
        MAC_THEMES["MMEX.app/Contents/Resources/themes/<br/>Themes"]
        MAC_REPORTS["MMEX.app/Contents/Resources/reports/<br/>Reports"]
    end
    
    subgraph "Linux"
        LINUX_DOC["share/doc/mmex/<br/>Documentation"]
        LINUX_RES["share/mmex/res/<br/>Resources"]
        LINUX_THEMES["share/mmex/res/themes/<br/>Themes"]
        LINUX_REPORTS["share/mmex/res/reports/<br/>Reports"]
    end
```

**CMake Variables:**

| Platform | `MMEX_DOC_DIR` | `MMEX_RES_DIR` |
|----------|----------------|----------------|
| Windows | `.` | `res` |
| macOS | `mmex.app/Contents/SharedSupport/doc` | `mmex.app/Contents/Resources` |
| Linux | `share/doc/mmex` | `share/mmex/res` |

**Sources:** [CMakeLists.txt:321-336]()

### Installed Files

The following files are installed by the build system:

**Documentation:**
- `contrib.txt`, `README.TXT`, `license.txt`
- `docs/` directory (help files)

**Resources:**
- JavaScript libraries: `ChartNew.js`, `apexcharts.min.js`, `jquery.min.js`, `sorttable.js`
- IE polyfills: `polyfill.min.js`, `classlist.min.js`, `resize-observer.js`
- Assets: `home_page.htt`, `drop.wav`, `cash.wav`, `mmex.png`, `mmex.svg`
- Theme archives: `*.mmextheme`
- Report archives: `*.grm`

**Linux-specific:**
- Desktop file: `org.moneymanagerex.MMEX.desktop`
- MIME type: `org.moneymanagerex.MMEX.mime.xml`
- AppStream metadata: `org.moneymanagerex.MMEX.metainfo.xml`
- Icon: `org.moneymanagerex.MMEX.svg`

**Sources:** [CMakeLists.txt:639-750]()

---

## Portable Mode

Portable mode allows MoneyManagerEx to run without installation by detecting a settings database file (`mmexini.db3`) in the application directory.

### Portable Mode Detection

```mermaid
graph TB
    START["GetUserDir() Called"]
    CHECK["Check for mmexini.db3<br/>in application directory"]
    PORTABLE["Portable Mode:<br/>Use application directory"]
    INSTALLED["Installed Mode:<br/>Use wxStandardPaths::GetUserDataDir()"]
    CREATE["Create directory if needed<br/>mkdir 0700"]
    RESULT["Return wxFileName"]
    
    START --> CHECK
    CHECK -->|"File is readable<br/>and writable"| PORTABLE
    CHECK -->|"File not found or<br/>not accessible"| INSTALLED
    INSTALLED --> CREATE
    PORTABLE --> RESULT
    CREATE --> RESULT
```

**Detection Logic:**

```cpp
const wxFileName mmex::GetUserDir(bool create)
{
    static wxFileName fname;
    
    if (!fname.IsOk())
    {
        // Check for portable mode
        fname = getSettingsPathPortable();  // Returns app_dir/mmexini.db3
        
        bool portable_file_ok = fname.IsFileWritable() && fname.IsFileReadable();
        
        if (!portable_file_ok)
        {
            // Use installed mode
            fname.AssignDir(wxStandardPaths::Get().GetUserDataDir());
            
            if (create && !fname.DirExists())
            {
                portable_file_ok = fname.Mkdir(0700, wxPATH_MKDIR_FULL);
            }
        }
        
        fname.SetFullName(wxGetEmptyString());
    }
    
    return fname;
}
```

**Sources:** [src/paths.cpp:78-103]()

### Portable Mode Paths

| Path Type | Portable Mode | Installed Mode |
|-----------|---------------|----------------|
| User Directory | Application directory | `wxStandardPaths::GetUserDataDir()` |
| Settings DB | `<app_dir>/mmexini.db3` | `<user_dir>/mmexini.db3` |
| Temp Folder | `<app_dir>/tmp/` | `<system_temp>/mmex_<user>_tmp/` |
| User Themes | `<app_dir>/themes/` | `<user_dir>/themes/` |

**Sources:** [src/paths.cpp:280-286](), [src/paths.cpp:121-125]()

### Enabling Portable Mode

**During Build:**

Set the CMake option `MMEX_PORTABLE_INSTALL=ON` to include an empty `mmexini.db3` file in the installation:

```cmake
option(MMEX_PORTABLE_INSTALL "Include an empty mmexini.db3 file in the Windows installation" OFF)

if(MMEX_PORTABLE_INSTALL)
    file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/mmexini.db3" "")
    install(FILES "${CMAKE_CURRENT_BINARY_DIR}/mmexini.db3"
        DESTINATION "${MMEX_DOC_DIR}")
endif()
```

**After Installation:**

Manually create an empty `mmexini.db3` file in the application directory.

**Sources:** [CMakeLists.txt:96](), [CMakeLists.txt:551-559]()

---

## Update Checking System

The update system checks for new releases from the GitHub API and presents them in a dialog.

### Update Check Architecture

```mermaid
graph TB
    TRIGGER["Update Check Triggered<br/>mmUpdate::checkUpdates()"]
    STABLE_CHECK["Check if current version<br/>is stable (is_stable)"]
    
    subgraph "API Selection"
        LATEST["Stable: Query latest release<br/>mmex::weblink::Latest"]
        RELEASES["Development: Query all releases<br/>mmex::weblink::Releases"]
    end
    
    HTTP["http_get_data()<br/>CURL request"]
    PARSE["RapidJSON Parse<br/>JSON response"]
    
    subgraph "Version Comparison"
        CURRENT["Current Version<br/>mmex::version::string"]
        SETTINGS["Last Checked Version<br/>Model_Setting"]
        COMPARE["Version::operator&lt;()<br/>Semantic version compare"]
    end
    
    FILTER["Filter by stability<br/>Skip prerelease if<br/>UPDATE_STABLE=1"]
    NEW_RELEASES["Build list of<br/>new releases"]
    
    WIZARD["mmUpdateWizard<br/>Display dialog"]
    
    TRIGGER --> STABLE_CHECK
    STABLE_CHECK --> LATEST
    STABLE_CHECK --> RELEASES
    LATEST --> HTTP
    RELEASES --> HTTP
    HTTP --> PARSE
    
    PARSE --> CURRENT
    PARSE --> SETTINGS
    CURRENT --> COMPARE
    SETTINGS --> COMPARE
    COMPARE --> FILTER
    FILTER --> NEW_RELEASES
    NEW_RELEASES --> WIZARD
```

**Sources:** [src/wizard_update.cpp:317-394]()

### Version Comparison

The `Version` class implements semantic version parsing and comparison:

```mermaid
graph LR
    TAG["Version Tag<br/>v1.7.0-alpha.1"]
    REGEX["Regex Pattern<br/>^v([0-9]+)\.([0-9]+)\.([0-9]+)-(alpha|beta|rc)(\.([0-9]+))?$"]
    
    subgraph "Version Components"
        MAJOR["MAJOR: 1"]
        MINOR["MINOR: 7"]
        PATCH["PATCH: 0"]
        TYPE["TYPE: -3 (alpha)"]
        NUM["NUM: 1"]
    end
    
    COMPARE["Component-wise<br/>Comparison<br/>v[0] through v[4]"]
    
    TAG --> REGEX
    REGEX --> MAJOR
    REGEX --> MINOR
    REGEX --> PATCH
    REGEX --> TYPE
    REGEX --> NUM
    
    MAJOR --> COMPARE
    MINOR --> COMPARE
    PATCH --> COMPARE
    TYPE --> COMPARE
    NUM --> COMPARE
```

**Version Type Encoding:**

| Type | `TYPE` Value |
|------|--------------|
| Alpha | `-3` |
| Beta | `-2` |
| RC | `-1` |
| Stable | `0` |

This encoding ensures proper ordering: `alpha < beta < rc < stable`

**Sources:** [src/wizard_update.cpp:232-312]()

### Update Wizard Dialog

The update wizard displays available updates with downloadable links:

```mermaid
graph TB
    WIZARD["mmUpdateWizard Dialog"]
    
    subgraph "Content Generation"
        HTML["HTML Template<br/>update_template"]
        RELEASES["Release Information<br/>From GitHub API"]
        MARKDOWN["Markdown Conversion<br/>md2html()"]
    end
    
    subgraph "Display Components"
        WEBVIEW["wxWebView<br/>Browser Control"]
        CHECKBOX["Show at Startup<br/>Checkbox"]
        OK["OK Button"]
    end
    
    subgraph "Platform-specific Links"
        WIN["Windows:<br/>mmex-X.Y.Z-win64.exe"]
        MAC["macOS:<br/>mmex-X.Y.Z-Darwin.dmg"]
        LINUX["Linux:<br/>GitHub release page"]
        PORTABLE["Portable:<br/>mmex-X.Y.Z-win64-portable.zip"]
    end
    
    WIZARD --> HTML
    HTML --> RELEASES
    RELEASES --> MARKDOWN
    MARKDOWN --> WEBVIEW
    
    WIZARD --> CHECKBOX
    WIZARD --> OK
    
    WEBVIEW --> WIN
    WEBVIEW --> MAC
    WEBVIEW --> LINUX
    WEBVIEW --> PORTABLE
```

**Download Link Generation:**

The dialog generates platform-specific download links:

- **Windows**: `mmex-{version}-win64{-portable}.{exe|zip}`
- **macOS**: `mmex-{version}-Darwin.dmg`
- **Linux**: GitHub release page URL

The system detects:
- Platform: `__APPLE__`, `__WXMSW__`, `__WXGTK__`
- Architecture: `_WIN64`, `__x86_64__`
- Portable mode: `mmex::isPortableMode()`

**Sources:** [src/wizard_update.cpp:59-222]()

### Update Settings Persistence

When the dialog is dismissed, it updates the last checked version:

```cpp
mmUpdateWizard::~mmUpdateWizard()
{
    bool isActive = showUpdateCheckBox_->GetValue();
    Model_Setting::instance().setString(
        "UPDATE_LAST_CHECKED_VERSION",
        (!isActive) ? top_version_ : ("v" + mmex::version::string).Lower()
    );
}
```

| Checkbox State | Setting Value | Effect |
|----------------|---------------|--------|
| Checked (Show at startup) | Current version | Will check again next time |
| Unchecked (Don't show) | Latest version | Won't show until newer version available |

**Sources:** [src/wizard_update.cpp:59-67]()

---

## Build Configuration Reference

### CMake Options

| Option | Default | Description |
|--------|---------|-------------|
| `MMEX_PORTABLE_INSTALL` | `OFF` | Include empty `mmexini.db3` for portable mode |
| `MMEX_ENCRYPTION_OPTIONAL` | `OFF` | Build even if wxSQLite3 lacks encryption support |

**Sources:** [CMakeLists.txt:96-97]()

### CMake Variables (Key Selections)

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `MMEX_VERSION` | Version without suffix | `1.7.0` |
| `MMEX_VERSION_WITH_UNSTABLE` | Full version string | `1.7.0-Alpha.1` |
| `MMEX_VERSION_FULL` | Alias for above | `1.7.0-Alpha.1` |
| `MMEX_EXE` | Executable name | `mmex` |
| `MMEX_DOC_DIR` | Documentation install path | Platform-dependent |
| `MMEX_RES_DIR` | Resource install path | Platform-dependent |

**Sources:** [CMakeLists.txt:88-100]()

### Compiler Configuration

**C++ Standard:**
```cmake
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
```

**Platform-specific Flags:**

| Platform | Compiler | Flags |
|----------|----------|-------|
| Windows | MSVC | `/D_CRT_SECURE_NO_WARNINGS`, `/MP` (multicore) |
| macOS | AppleClang | `-stdlib=libc++`, `-lc++abi` |

**Sources:** [CMakeLists.txt:226-240]()

### Build Acceleration (ccache/clcache)

The build system automatically detects and uses compilation caching tools:

- **Linux/macOS**: `ccache`
- **Windows**: `clcache`

Configuration is automatic when the tool is found in PATH.

**Sources:** [CMakeLists.txt:243-311]()

---

## CPack Configuration

CPack is used to generate platform-specific packages with common and platform-specific settings:

### Common Settings

| Variable | Value |
|----------|-------|
| `CPACK_PACKAGE_NAME` | `mmex` |
| `CPACK_PACKAGE_VERSION` | From `MMEX_VERSION_FULL` |
| `CPACK_PACKAGE_CONTACT` | `MoneyManagerEx Developers <developers@moneymanagerex.org>` |
| `CPACK_PACKAGE_DESCRIPTION_SUMMARY` | "Simple to use financial management software" |

### Platform-specific Generators

| Platform | Generator | Output Format |
|----------|-----------|---------------|
| Debian/Ubuntu | `DEB` | `.deb` |
| Fedora/CentOS | `RPM` | `.rpm` |
| Slackware | `TXZ` | `.txz` |
| macOS | `DragNDrop` | `.dmg` |
| Windows | `NSIS`, `ZIP` | `.exe`, `.zip` |

**Sources:** [CMakeLists.txt:761-854]()

---

## Summary

The MoneyManagerEx build system provides:

1. **Multi-platform Support**: Windows (MSVC), macOS (Xcode), Linux (GCC/Clang)
2. **Automatic Version Management**: Extracted from NEWS file with semantic versioning
3. **Flexible Dependency Management**: VCPKG integration with fallback to system libraries
4. **Resource Packaging**: Automated theme and report archive generation
5. **Platform-native Packaging**: NSIS installer (Windows), DMG (macOS), DEB/RPM (Linux)
6. **Portable Mode**: Self-contained execution without installation
7. **Update System**: GitHub API integration with semantic version comparison
8. **Build Optimization**: Automatic ccache/clcache detection

The system is designed to minimize manual configuration while providing flexibility for different deployment scenarios.

**Sources:** [CMakeLists.txt:1-854](), [src/paths.cpp:1-287](), [src/wizard_update.cpp:1-395]()

---

