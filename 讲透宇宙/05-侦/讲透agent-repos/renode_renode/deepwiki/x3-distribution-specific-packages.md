<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · extra page Distribution-Specific Packages · fetched 2026-11-19 -->

# Distribution-Specific Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renode-test](renode-test)
- [tools/packaging/common_copy_files.sh](tools/packaging/common_copy_files.sh)
- [tools/packaging/export_linux_workdir.sh](tools/packaging/export_linux_workdir.sh)
- [tools/packaging/linux/renode-mono-template](tools/packaging/linux/renode-mono-template)
- [tools/packaging/linux_portable/additional.c](tools/packaging/linux_portable/additional.c)
- [tools/packaging/make_linux_packages.sh](tools/packaging/make_linux_packages.sh)
- [tools/packaging/make_linux_portable.sh](tools/packaging/make_linux_portable.sh)
- [tools/packaging/make_osx_packages.sh](tools/packaging/make_osx_packages.sh)

</details>



This page documents the creation of native packages for specific Linux distributions, macOS, and Windows. These packages integrate with system package managers and follow platform conventions for installation paths, dependencies, and metadata.

For self-contained portable packages that do not require system package managers, see [Linux Portable Packages](#7.3.1). For the overall build system, see [Build System Overview](#7.1).

---

## Purpose and Scope

Distribution-specific packages provide native installation experiences for different operating systems and distributions. Unlike portable packages, these packages:

- Install to standard system locations (e.g., `/opt/renode`, `/Applications`)
- Declare dependencies managed by system package managers
- Include desktop integration (menu entries, icons)
- Run post-install hooks for system updates
- Follow distribution-specific packaging conventions

The packaging system produces:
- **Debian packages** (.deb) for Ubuntu/Debian systems
- **RPM packages** (.rpm) for Fedora/RedHat/CentOS systems  
- **Arch packages** (.pkg.tar.xz) for Arch Linux
- **macOS disk images** (.dmg) containing app bundles
- **Windows installers** (.msi)

---

## Package Format Overview

| Format | Target Platform | Tool | Output Location | Key Features |
|--------|----------------|------|-----------------|--------------|
| .deb | Debian, Ubuntu | FPM | `output/packages/renode_*.deb` | APT integration, dependency tracking |
| .rpm | Fedora, RedHat, CentOS | FPM | `output/packages/renode_*.rpm` | YUM/DNF integration |
| .pkg.tar.xz | Arch Linux | FPM | `output/packages/renode_*.pkg.tar.xz` | Pacman integration |
| .dmg | macOS | hdiutil | `output/packages/renode_*.dmg` | Application bundle, drag-to-install |
| .msi | Windows | (WiX) | `output/packages/renode_*.msi` | Windows Installer integration |

**Sources:** [tools/packaging/make_linux_packages.sh:1-152](), [tools/packaging/make_osx_packages.sh:1-48]()

---

## Packaging System Architecture

```mermaid
graph TB
    subgraph "Build Artifacts"
        BuildOutput["Build Output<br/>output/bin/Release"]
        SourceFiles["Source Files<br/>scripts, platforms, tests"]
    end
    
    subgraph "Common Packaging"
        CommonCopy["common_copy_files.sh<br/>Copy platform-agnostic files"]
        CommonPackage["common_copy_files_package.sh<br/>Copy for native packages"]
        CommonMake["common_make_packages.sh<br/>Version & config"]
    end
    
    subgraph "Linux Packaging"
        LinuxScript["make_linux_packages.sh"]
        FPM["FPM Tool<br/>Effing Package Management"]
        WrapperGen["Wrapper Script Generation<br/>renode, renode-test"]
        
        DebPkg["DEB Package<br/>renode_*.deb"]
        RpmPkg["RPM Package<br/>renode_*.rpm"]
        ArchPkg["Arch Package<br/>renode_*.pkg.tar.xz"]
    end
    
    subgraph "macOS Packaging"
        MacScript["make_osx_packages.sh"]
        AppBundle["Renode.app<br/>Bundle Structure"]
        Hdiutil["hdiutil<br/>DMG Creator"]
        DmgPkg["DMG Package<br/>renode_*.dmg"]
    end
    
    subgraph "Installation Destinations"
        OptRenode["/opt/renode<br/>Linux Install Dir"]
        Applications["/Applications/Renode.app<br/>macOS Install Dir"]
        UsrBin["/usr/bin<br/>renode, renode-test"]
        DesktopEntry["/usr/share/applications<br/>Renode.desktop"]
    end
    
    BuildOutput --> CommonCopy
    SourceFiles --> CommonCopy
    CommonCopy --> CommonPackage
    CommonMake --> LinuxScript
    CommonMake --> MacScript
    
    CommonPackage --> LinuxScript
    CommonPackage --> MacScript
    
    LinuxScript --> WrapperGen
    LinuxScript --> FPM
    
    FPM --> DebPkg
    FPM --> RpmPkg
    FPM --> ArchPkg
    
    MacScript --> AppBundle
    AppBundle --> Hdiutil
    Hdiutil --> DmgPkg
    
    DebPkg -.->|installs to| OptRenode
    RpmPkg -.->|installs to| OptRenode
    ArchPkg -.->|installs to| OptRenode
    DebPkg -.->|creates| UsrBin
    DebPkg -.->|creates| DesktopEntry
    
    DmgPkg -.->|installs to| Applications
```

**Sources:** [tools/packaging/make_linux_packages.sh:1-152](), [tools/packaging/make_osx_packages.sh:1-48](), [tools/packaging/common_copy_files.sh:1-52]()

---

## Linux Native Packages

### FPM-Based Package Generation

Linux packages are generated using FPM (Effing Package Management), which provides a unified interface for creating DEB, RPM, and Arch packages from a common specification.

**Package Generation Flow:**

```mermaid
graph LR
    subgraph "Preparation Phase"
        CopyFiles["common_copy_files_package.sh<br/>Copy files to DIR"]
        GenWrappers["Generate Wrapper Scripts<br/>renode, renode-test"]
    end
    
    subgraph "FPM Invocation"
        GeneralFlags["GENERAL_FLAGS Array<br/>Metadata, files, mappings"]
        DistFlags["Distribution-Specific<br/>Dependencies"]
        FPMDeb["fpm -s dir -t deb"]
        FPMRpm["fpm -s dir -t rpm"]
        FPMArch["fpm -s dir -t pacman"]
    end
    
    subgraph "Package Structure"
        OptInstall["/opt/renode/*<br/>Main installation"]
        UsrBinScripts["/usr/bin/renode*<br/>Launcher scripts"]
        DesktopFiles["/usr/share/applications/<br/>Renode.desktop"]
        IconFiles["/usr/share/icons/<br/>Various sizes"]
    end
    
    CopyFiles --> GenWrappers
    GenWrappers --> GeneralFlags
    GeneralFlags --> DistFlags
    
    DistFlags --> FPMDeb
    DistFlags --> FPMRpm
    DistFlags --> FPMArch
    
    FPMDeb --> OptInstall
    FPMDeb --> UsrBinScripts
    FPMDeb --> DesktopFiles
    FPMDeb --> IconFiles
```

**FPM General Flags Configuration:**

[tools/packaging/make_linux_packages.sh:51-72]() defines the `GENERAL_FLAGS` array containing:
- Package metadata: name, version, license (MIT), vendor (Antmicro)
- File mappings: source paths to installation destinations
- Post-install/post-remove hooks: `linux/update_icon_cache.sh`
- Desktop integration: `.desktop` file and icons at multiple resolutions

**Sources:** [tools/packaging/make_linux_packages.sh:51-72]()

---

### Debian/Ubuntu Packages (.deb)

Debian packages are created with specific dependencies for Ubuntu and Debian-based distributions.

**Package Creation:**

```bash
fpm -s dir -t deb \
    -d "libmono-cil-dev >= $MONOVERSION" \
    -d "mono-runtime >= $MONOVERSION" \
    -d "python3 >= $PYTHONVERSION" \
    -d python3-pip \
    -d libgtk-3-0 \
    -d libgdiplus \
    -d screen \
    -d polkit-1-auth-agent \
    -d libc6-dev \
    -d gcc \
    --deb-no-default-config-files \
    "${GENERAL_FLAGS[@]}"
```

**Debian-Specific Dependencies:**

| Package | Purpose | Min Version |
|---------|---------|-------------|
| `libmono-cil-dev` | Mono development libraries | From `$MONOVERSION` |
| `mono-runtime` | Mono runtime | From `$MONOVERSION` |
| `python3` | Python runtime for tests | 3.8+ |
| `python3-pip` | Package installer for test dependencies | - |
| `libgtk-3-0` | GTK3 for GUI | - |
| `libgdiplus` | GDI+ implementation for Mono | - |
| `screen` | Terminal multiplexer for console access | - |
| `polkit-1-auth-agent` | PolicyKit authentication | - |
| `libc6-dev` | C standard library development files | - |
| `gcc` | GNU C Compiler for co-simulation plugins | - |

**Configuration:**
- `--deb-no-default-config-files`: Prevents treating all files as config files, avoiding prompts during upgrades

**Sources:** [tools/packaging/make_linux_packages.sh:74-92]()

---

### Fedora/RedHat Packages (.rpm)

RPM packages target Fedora, RedHat Enterprise Linux, and CentOS distributions with slightly different dependency naming conventions.

**Package Creation:**

```bash
fpm -s dir -t rpm \
    -d "mono-core >= $MONOVERSION" \
    -d python3-pip \
    -d gcc \
    -d redhat-rpm-config \
    -d gtk3 \
    -d libgdiplus \
    -d screen \
    -d polkit \
    "${GENERAL_FLAGS[@]}"
```

**RPM-Specific Dependencies:**

| Package | Purpose | Debian Equivalent |
|---------|---------|-------------------|
| `mono-core` | Mono runtime and core libraries | `mono-runtime` + `libmono-cil-dev` |
| `redhat-rpm-config` | RPM build configuration, required for GCC | `libc6-dev` |
| `gtk3` | GTK3 libraries | `libgtk-3-0` |
| `polkit` | PolicyKit | `polkit-1-auth-agent` |

**Sources:** [tools/packaging/make_linux_packages.sh:93-108]()

---

### Arch Linux Packages (.pkg.tar.xz)

Arch packages use Pacman format with XZ compression.

**Package Creation:**

```bash
fpm -s dir -t pacman --pacman-compression xz \
    -d mono -d libgdiplus -d gtk3 -d screen -d polkit -d gcc -d python3 -d python-pip \
    "${GENERAL_FLAGS[@]}"
```

**Known FPM Issue and Workaround:**

[tools/packaging/make_linux_packages.sh:115-144]() implements a workaround for FPM versions 1.12.0-1.14.1 that incorrectly name the output file with `.zst` extension despite using XZ compression. The script:

1. Detects if `.zst` file exists
2. Verifies it's actually XZ-compressed using `file` command
3. Renames to `.xz` extension if confirmed
4. Issues a warning to upgrade FPM

**Arch-Specific Dependencies:**

Dependencies use Arch package names: `mono`, `python-pip` (not `python3-pip`), etc.

**Sources:** [tools/packaging/make_linux_packages.sh:110-144]()

---

### Linux Wrapper Scripts

Native packages install launcher scripts in `/usr/bin` that check Mono version and invoke Renode.

**Wrapper Script Generation:**

```mermaid
graph TB
    subgraph "Script Generation"
        Template["linux/renode-mono-template<br/>Base template"]
        VersionVars["Version Variables<br/>MONOVERSION, MONO_MAJOR, MONO_MINOR"]
        Output["linux/renode<br/>Generated script"]
    end
    
    subgraph "Script Components"
        Shebang["#!/bin/sh"]
        VersionCheck["Check installed Mono version<br/>mono --version parsing"]
        Validation["Version validation<br/>Compare major.minor"]
        Execution["mono /opt/renode/bin/Renode.exe"]
    end
    
    Template --> VersionVars
    VersionVars --> Output
    Output --> Shebang
    Shebang --> VersionCheck
    VersionCheck --> Validation
    Validation --> Execution
```

**Generation Process** [tools/packaging/make_linux_packages.sh:39-46]():

```bash
COMMAND_SCRIPT=linux/renode
echo "#!/bin/sh" > $COMMAND_SCRIPT
echo "MONOVERSION=$MONOVERSION" >> $COMMAND_SCRIPT
echo "REQUIRED_MAJOR=$MONO_MAJOR" >> $COMMAND_SCRIPT
echo "REQUIRED_MINOR=$MONO_MINOR" >> $COMMAND_SCRIPT
tail -n +2 linux/renode-mono-template >> $COMMAND_SCRIPT
chmod +x $COMMAND_SCRIPT
```

**Mono Version Validation** [tools/packaging/linux/renode-mono-template:12-20]():

The wrapper extracts and compares Mono version components:
- Parses `mono --version` output to extract version string
- Splits into major and minor components
- Compares against required version
- Exits with error message if version is too old

**Sources:** [tools/packaging/make_linux_packages.sh:39-46](), [tools/packaging/linux/renode-mono-template:1-23]()

---

### Test Script Wrapper

A separate wrapper script `renode-test` provides access to the Robot Framework test suite.

**Test Wrapper Generation:**

[tools/packaging/make_linux_packages.sh:33-37]() creates the test wrapper using `copy_bash_tests_scripts` function, which:
- Copies `tests/common.sh` for shared functions
- Generates `renode-test` script
- Sets `RUNNER=mono` to use Mono runtime

**Test Script Structure** [renode-test:1-27]():

```bash
#!/usr/bin/env bash
ROOT_PATH="$(cd $(dirname $(readlink -f $0 2>/dev/null || echo $0)); echo $PWD)"
TESTS_FILE="$ROOT_PATH/tests/tests.yaml"
TESTS_RESULTS="$ROOT_PATH/output/tests"

. "${ROOT_PATH}/tools/common.sh"

$PYTHON_RUNNER -u "$ROOT_PATH/tests/run_tests.py" \
    --exclude "skip_${DETECTED_OS}" \
    --exclude "skip_host_${DETECTED_ARCH}" \
    --properties-file "$ROOT_PATH/output/properties.csproj" \
    -r "$TESTS_RESULTS" \
    -t "$TESTS_FILE" \
    "$@"
```

The script:
- Resolves its own path to find Renode installation
- Sources `common.sh` for OS detection and Python runner selection
- Invokes `run_tests.py` with appropriate exclusions and paths

**Sources:** [renode-test:1-27](), [tools/packaging/make_linux_packages.sh:33-37]()

---

### Desktop Integration

Linux packages include desktop environment integration through FreeDesktop.org standards.

**Desktop Entry** (`linux/Renode.desktop`):

Installed to `/usr/share/applications/Renode.desktop`, providing:
- Application menu entry
- Icon association
- Launch command
- Categories for desktop environment organization

**Icon Installation:**

Multiple icon resolutions are installed to `/usr/share/icons/hicolor/`:

| Size | Path |
|------|------|
| 16x16 | `hicolor/16x16/apps/renode.png` |
| 24x24 | `hicolor/24x24/apps/renode.png` |
| 32x32 | `hicolor/32x32/apps/renode.png` |
| 48x48 | `hicolor/48x48/apps/renode.png` |
| 64x64 | `hicolor/64x64/apps/renode.png` |
| 128x128 | `hicolor/128x128/apps/renode.png` |
| scalable | `hicolor/scalable/apps/renode.svg` |

**Post-Install Hook** [tools/packaging/make_linux_packages.sh:58-59]():

The `linux/update_icon_cache.sh` script is executed after installation and removal to refresh the system icon cache, ensuring the Renode icon appears in application menus immediately.

**Sources:** [tools/packaging/make_linux_packages.sh:58-72]()

---

## macOS Packages

macOS distribution uses a disk image (DMG) containing an application bundle that users drag to their Applications folder.

### Application Bundle Structure

```mermaid
graph TB
    subgraph "Renode.app Bundle Structure"
        Bundle["Renode.app<br/>Root Directory"]
        Contents["Contents/<br/>Bundle Contents"]
        MacOS["MacOS/<br/>Executables & Resources"]
        Resources["Resources/<br/>Icons"]
        
        InfoPlist["Info.plist<br/>Bundle metadata"]
        RunCommand["macos_run.command<br/>Launch script"]
        RunScript["macos_run.sh<br/>Helper script"]
        Icon["renode.icns<br/>macOS icon file"]
        
        InstallDir["Installation Directory<br/>/opt/renode equivalent"]
    end
    
    Bundle --> Contents
    Contents --> MacOS
    Contents --> Resources
    
    Contents --> InfoPlist
    MacOS --> RunCommand
    MacOS --> RunScript
    MacOS --> InstallDir
    Resources --> Icon
    
    InstallDir -.->|contains| Scripts["scripts/"]
    InstallDir -.->|contains| Platforms["platforms/"]
    InstallDir -.->|contains| Tests["tests/"]
    InstallDir -.->|contains| Bin["bin/"]
```

**Bundle Creation Process** [tools/packaging/make_osx_packages.sh:10-30]():

```bash
MACOS_APP_DIR=Renode.app
mkdir -p $MACOS_APP_DIR/Contents/{MacOS,Resources}/
DIR=$MACOS_APP_DIR/Contents/MacOS

# Copy platform files
. common_copy_files_package.sh

# Add macOS-specific files
cp macos/macos_run.sh $MACOS_APP_DIR/Contents/MacOS
cp macos/Info.plist $MACOS_APP_DIR/Contents/
cp macos/renode.icns $MACOS_APP_DIR/Contents/Resources
```

**Sources:** [tools/packaging/make_osx_packages.sh:10-30]()

---

### macOS Launch Script

The macOS package uses a `.command` file that can be double-clicked or executed from Terminal.

**Launch Script Generation** [tools/packaging/make_osx_packages.sh:32-38]():

```bash
COMMAND_SCRIPT=$MACOS_APP_DIR/Contents/MacOS/macos_run.command
echo "#!/bin/sh" >> $COMMAND_SCRIPT
echo "REQUIRED_MAJOR=$MONO_MAJOR" >> $COMMAND_SCRIPT
echo "REQUIRED_MINOR=$MONO_MINOR" >> $COMMAND_SCRIPT
tail -n +2 macos/macos_run.command >> $COMMAND_SCRIPT
chmod +x $COMMAND_SCRIPT
```

The generated script:
1. Checks for Mono installation
2. Validates Mono version meets requirements
3. Launches Renode.exe via Mono runtime

This is similar to the Linux wrapper but adapted for macOS conventions and paths within the app bundle.

**Sources:** [tools/packaging/make_osx_packages.sh:32-38]()

---

### DMG Creation

The macOS disk image is created using the `hdiutil` utility, which is part of macOS.

**DMG Generation** [tools/packaging/make_osx_packages.sh:40-41]():

```bash
hdiutil create \
    -volname Renode_$VERSION \
    -srcfolder $MACOS_APP_DIR \
    -ov \
    -format UDZO \
    $OUTPUT/renode_$VERSION.dmg
```

**hdiutil Parameters:**

| Parameter | Purpose |
|-----------|---------|
| `-volname` | Sets the volume name displayed when mounted |
| `-srcfolder` | Source application bundle directory |
| `-ov` | Overwrite existing DMG if present |
| `-format UDZO` | Use compressed read-only format (zlib) |

The resulting DMG file:
- Opens to show the Renode.app bundle
- Users drag to `/Applications` for installation
- Self-contained with all dependencies bundled
- Follows macOS installation conventions

**Sources:** [tools/packaging/make_osx_packages.sh:40-41]()

---

## Installation Directory Structure

All package types install to platform-specific standard locations with a consistent internal structure.

```mermaid
graph TB
    subgraph "Linux: /opt/renode"
        LinuxBin["bin/<br/>Renode.exe, DLLs"]
        LinuxScripts["scripts/<br/>.resc files"]
        LinuxPlatforms["platforms/<br/>.repl files"]
        LinuxTests["tests/<br/>Robot tests"]
        LinuxLicenses["licenses/<br/>Third-party licenses"]
        LinuxTools["tools/<br/>execution_tracer, etc."]
        LinuxPlugins["plugins/<br/>CoSimulation, SystemC"]
    end
    
    subgraph "macOS: /Applications/Renode.app/Contents/MacOS"
        MacDirs["Same structure as Linux<br/>bin/, scripts/, platforms/, tests/"]
    end
    
    subgraph "Common Files"
        RenodeRoot[".renode-root<br/>Marker file"]
        TestsYaml["tests/tests.yaml<br/>Test registry"]
        RequirementsTxt["tests/requirements.txt<br/>Python deps"]
        CommonSh["tests/common.sh<br/>Helper functions"]
    end
    
    LinuxBin -.->|Runtime| RenodeExe["Renode.exe"]
    LinuxTests -.->|Test suite| TestsYaml
    LinuxTools -.->|Analysis| ExecTracer["execution_tracer/"]
    LinuxPlugins -.->|Extensions| IntegrationLib["IntegrationLibrary/"]
```

**File Copying Implementation** [tools/packaging/common_copy_files.sh:1-52]():

The `common_copy_files.sh` script copies platform-independent files:

| Source | Destination | Purpose |
|--------|-------------|---------|
| `tests/metrics-analyzer` | `tests/metrics-analyzer` | Metrics analysis tools |
| `tests/peripherals` | `tests/peripherals` | Peripheral test suites |
| `tests/platforms` | `tests/platforms` | Platform-specific tests |
| `tests/*.py` | `tests/` | Test execution engine |
| `scripts/` | `scripts/` | RESC initialization scripts |
| `platforms/` | `platforms/` | REPL platform definitions |
| `tools/execution_tracer` | `tools/execution_tracer` | Execution tracing utilities |
| `tools/csv2resd` | `tools/csv2resd` | Sensor data converter |
| `src/Plugins/.../IntegrationLibrary` | `plugins/IntegrationLibrary` | Co-simulation headers |

**NUnit Test Exclusion** [tools/packaging/common_copy_files.sh:49-51]():

Native packages exclude NUnit tests (which require development environment):
```bash
$SED_COMMAND '/csproj$/d' $DIR/tests/tests.yaml
$SED_COMMAND '/nunit/d' $DIR/tests/run_tests.py
```

**Sources:** [tools/packaging/common_copy_files.sh:1-52]()

---

## Package Metadata Summary

**Common Metadata Across All Packages:**

| Field | Value |
|-------|-------|
| Name | `renode` |
| Version | From `$VERSION` variable |
| License | MIT |
| Vendor | Antmicro <renode@antmicro.com> |
| Maintainer | Antmicro <renode@antmicro.com> |
| URL | www.renode.io |
| Category | devel (development tools) |
| Architecture | native (architecture-independent metadata) |

**Version Determination:**

The `$VERSION` variable is sourced from `common_make_packages.sh`, which extracts it from the build artifacts or git tags.

**Sources:** [tools/packaging/make_linux_packages.sh:51-57]()

---

## Build Invocation

To create distribution-specific packages:

```bash
# Linux packages (DEB, RPM, Arch)
./tools/packaging/make_linux_packages.sh

# macOS DMG
./tools/packaging/make_osx_packages.sh

# Windows MSI
./tools/packaging/make_windows_packages.sh
```

**Prerequisites:**

- Renode must be built first (see [Building from Source](#7.2))
- Linux: FPM, Ruby gems, rpm-build, bsdtar
- macOS: hdiutil (built-in)
- Windows: WiX Toolset

**Output Location:**

All packages are created in `output/packages/` with version-stamped filenames:
- `renode_$VERSION.deb`
- `renode_$VERSION.rpm`
- `renode_$VERSION.pkg.tar.xz`
- `renode_$VERSION.dmg`
- `renode_$VERSION.msi`

**Sources:** [tools/packaging/make_linux_packages.sh:48-49](), [tools/packaging/make_osx_packages.sh:12-13]()

---

