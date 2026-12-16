<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 7 Build and Packaging · fetched 2026-11-19 -->

# Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [renode](renode)
- [renode-test](renode-test)
- [tests/nunit_tests_provider.py](tests/nunit_tests_provider.py)
- [tests/renode-keywords.robot](tests/renode-keywords.robot)
- [tests/retry_and_timeout_listener.py](tests/retry_and_timeout_listener.py)
- [tests/robot_tests_provider.py](tests/robot_tests_provider.py)
- [tests/run_tests.py](tests/run_tests.py)
- [tests/tests_engine.py](tests/tests_engine.py)
- [tools/building/fetch_libraries.sh](tools/building/fetch_libraries.sh)
- [tools/common.sh](tools/common.sh)
- [tools/packaging/common_copy_files.sh](tools/packaging/common_copy_files.sh)
- [tools/packaging/export_linux_workdir.sh](tools/packaging/export_linux_workdir.sh)
- [tools/packaging/linux/renode-mono-template](tools/packaging/linux/renode-mono-template)
- [tools/packaging/linux_portable/additional.c](tools/packaging/linux_portable/additional.c)
- [tools/packaging/macos/macos_run.command](tools/packaging/macos/macos_run.command)
- [tools/packaging/make_linux_packages.sh](tools/packaging/make_linux_packages.sh)
- [tools/packaging/make_linux_portable.sh](tools/packaging/make_linux_portable.sh)
- [tools/packaging/make_osx_packages.sh](tools/packaging/make_osx_packages.sh)

</details>



This document provides comprehensive information about Renode's build system and packaging infrastructure. It explains how to build Renode from source, how the packaging system generates distribution packages for different platforms, and the structure of the build configuration files. For information about installing Renode from pre-built packages, see [Installation Guide](#1.1).

## Project Structure Overview

Renode uses a multi-project structure with a main executable project and several library and plugin projects. The project supports both .NET Framework 4.6.2 (for legacy builds) and .NET 6.0 (for modern builds), with separate project files for each.

```mermaid
graph TD
    subgraph "Project Organization"
        repo["Renode Repository"]
        repo --> src["src/"]
        repo --> lib["lib/"]
        repo --> tools["tools/"]
        repo --> tests["tests/"]
        
        src --> renodeProj["Renode/"]
        src --> infra["Infrastructure/"]
        src --> plugins["Plugins/"]
        
        renodeProj --> frameworkProj["Renode.csproj\n(.NET Framework 4.6.2)"]
        renodeProj --> netProj["Renode_NET.csproj\n(.NET 6.0)"]
        
        infra --> emulator["Core Emulation Engine"]
        
        plugins --> wireshark["WiresharkPlugin"]
        plugins --> cosim["CoSimulationPlugin"]
        plugins --> systemc["SystemCPlugin"]
        
        lib --> depends["External Dependencies\n(git submodules)"]
        
        tools --> packaging["packaging/"]
        tools --> building["building/"]
    end
```

Sources: [Renode.sln:1-379](), [Renode_NET.sln:1-246](), [.gitmodules:1-47]()

### Solution and Project Files

Renode maintains two parallel build systems:

1. **Traditional Mono/.NET Framework Build**: Uses `Renode.sln` and `Renode.csproj`
2. **Modern .NET Build**: Uses `Renode_NET.sln` and `Renode_NET.csproj`

The project files define build configurations, dependencies, and output settings.

```
Build Configuration Structure:

Renode.sln                      Renode_NET.sln
└── src/Renode/                 └── src/Renode/
    └── Renode.csproj               └── Renode_NET.csproj
```

Sources: [src/Renode/Renode.csproj:1-267](), [src/Renode/Renode_NET.csproj:1-89]()

### Dependencies

Renode uses Git submodules to manage external dependencies, which are primarily located in the `lib/` directory. Key dependencies include:

| Submodule | Purpose |
|-----------|---------|
| src/Infrastructure | Core emulation engine |
| lib/AntShell | Command-line interface |
| lib/Migrant | Serialization framework |
| lib/options-parser | Command-line argument parser |
| lib/termsharp | Terminal emulation |
| lib/ELFSharp | ELF file parser |

Sources: [.gitmodules:1-47]()

## Build System

The build system allows building Renode on different platforms (Linux, Windows, and macOS) with either .NET Framework or .NET 6.0.

```mermaid
flowchart TD
    subgraph "Build Process"
        source["Source Code"] --> buildScript["build.sh"]
        buildScript --> |"fetch dependencies"| fetchLibs["fetch_libraries.sh"]
        buildScript --> |"generate version info"| createInfo["createAssemblyInfo.sh"]
        buildScript --> platform{"Platform?"}
        
        platform -->|"Linux/macOS + .NET Framework"| mono["mono/mcs"]
        platform -->|"Windows + .NET Framework"| msbuild["MSBuild"]
        platform -->|".NET 6.0 (any platform)"| dotnet["dotnet build"]
        
        mono --> frameworkBuild[".NET Framework Build"]
        msbuild --> frameworkBuild
        dotnet --> netBuild[".NET 6.0 Build"]
        
        frameworkBuild --> outputBin["output/bin/Debug or Release"]
        netBuild --> outputBin
    end
```

Sources: [src/Renode/Renode.csproj:262-266](), [src/Renode/Renode_NET.csproj:73-88]()

### Build Configurations

Renode supports two main build configurations:

| Configuration | Description |
|---------------|-------------|
| Debug | Includes debug symbols, disables optimizations |
| Release | Enables optimizations, suitable for deployment |

The project also defines platform-specific configurations, such as `DebugHeadless` and `ReleaseHeadless` (for building without GUI support).

Sources: [Renode.sln:65-72](), [Renode_NET.sln:74-84]()

### Building from Source

To build Renode from source, use the `build.sh` script in the repository root directory:

1. For .NET Framework build (default):
   ```
   ./build.sh
   ```

2. For .NET 6.0 build:
   ```
   ./build.sh -d NET
   ```

3. To specify a configuration:
   ```
   ./build.sh -c Debug
   ```
   or
   ```
   ./build.sh -c Release
   ```

The build output is placed in the `output/bin/{Configuration}` directory.

## Packaging System

Renode includes scripts to create distribution packages for different platforms. The packaging scripts are located in the `tools/packaging` directory.

```mermaid
flowchart TD
    subgraph "Packaging System"
        binaries["Built Binaries"] --> packagingScripts{"Packaging Scripts"}
        
        packagingScripts --> linuxPackages["make_linux_packages.sh"]
        packagingScripts --> windowsPackages["make_windows_packages.sh"]
        packagingScripts --> osxPackages["make_osx_packages.sh"]
        packagingScripts --> portablePackage["make_linux_portable.sh"]
        packagingScripts --> condaPackage["conda/build.sh"]
        
        linuxPackages --> commonMake["common_make_packages.sh"]
        linuxPackages --> commonCopy["common_copy_files_package.sh"]
        commonMake --> fpm["fpm (Effing Package Management)"]
        fpm --> debPackage["Debian Package (.deb)"]
        fpm --> rpmPackage["RPM Package (.rpm)"]
        fpm --> archPackage["Arch Package (.pkg.tar.xz)"]
        
        windowsPackages --> commonMake
        windowsPackages --> commonCopy
        commonMake --> zipPackage["ZIP Package (.zip)"]
        commonMake --> wix["WiX Toolset"]
        wix --> msiPackage["MSI Installer (.msi)"]
        
        osxPackages --> commonMake
        osxPackages --> commonCopy
        commonMake --> dmgPackage["DMG Package (.dmg)"]
        
        portablePackage --> commonMake
        portablePackage --> commonPortable["common_copy_files_portable.sh"]
        commonMake --> portableLinux["Portable Linux Package (.tar.gz)"]
    end
```

Sources: [tools/packaging/make_linux_packages.sh:1-153](), [tools/packaging/make_windows_packages.sh:1-42](), [tools/packaging/make_osx_packages.sh:1-48](), [tools/packaging/make_linux_portable.sh:1-169](), [tools/packaging/common_copy_files.sh:1-52]()

### Common Packaging Components

The packaging scripts share common functionality through several helper scripts:

| Script | Purpose |
|--------|---------|
| common_make_packages.sh | Defines common variables and functions |
| common_copy_files.sh | General file copying for all packages |
| common_copy_files_package.sh | Additional file copying for standard packages |
| common_copy_files_portable.sh | Specialized file copying for portable packages |

Sources: [tools/packaging/common_copy_files.sh:1-52]()

### Linux Package Creation

The `make_linux_packages.sh` script creates DEB (Debian/Ubuntu), RPM (Fedora/RHEL), and Arch Linux packages using the `fpm` tool.

Requirements:
- fpm (gem)
- rpm
- bsdtar

To create Linux packages:
```
cd tools/packaging
./make_linux_packages.sh
```

The packages are created in the `output/packages` directory with names like:
- `renode-{version}.deb`
- `renode-{version}.rpm`
- `renode-{version}.pkg.tar.xz`

Sources: [tools/packaging/make_linux_packages.sh:1-153]()

### Windows Package Creation

The `make_windows_packages.sh` script creates a ZIP archive and an MSI installer using the WiX Toolset.

To create Windows packages:
```
cd tools/packaging
./make_windows_packages.sh
```

The packages are created in the `output/packages` directory with names like:
- `renode-{version}.zip`
- `renode-{version}.msi`

Sources: [tools/packaging/make_windows_packages.sh:1-42](), [tools/packaging/windows/RenodeSetup/SetupProject.wixproj:1-64]()

### macOS Package Creation

The `make_osx_packages.sh` script creates a DMG disk image for macOS.

To create macOS packages:
```
cd tools/packaging
./make_osx_packages.sh
```

The package is created in the `output/packages` directory with a name like:
- `renode-{version}.dmg`

Sources: [tools/packaging/make_osx_packages.sh:1-48]()

### Portable Linux Package Creation

The `make_linux_portable.sh` script creates a portable Linux package that can run without installing Mono. It bundles the necessary Mono runtime libraries with the application.

To create a portable Linux package:
```
cd tools/packaging
./make_linux_portable.sh
```

The package is created in the `output/packages` directory with a name like:
- `renode-{version}.linux-portable.tar.gz`

Sources: [tools/packaging/make_linux_portable.sh:1-169](), [tools/packaging/linux_portable/additional.c:1-236]()

### Conda Package Creation

Renode can also be packaged for Conda, a package management system popular in the scientific community. The Conda packaging files are in the `tools/packaging/conda` directory.

To create a Conda package:
```
cd tools/packaging/conda
./build.sh
```

Sources: [tools/packaging/conda/build.sh:1-102]()

## Package Contents

All Renode packages include:

| Contents | Description |
|----------|-------------|
| Binaries | Renode executable and libraries |
| Scripts | Helper scripts and platform definitions |
| Tests | Test files for verifying functionality |
| Licenses | Legal documentation |
| Documentation | User and reference documentation |

Each package is configured to install the files in the appropriate locations for its target platform and includes the necessary launcher scripts.

Sources: [tools/packaging/common_copy_files.sh:5-47]()

## Working with Test Packages

Renode includes test scripts that can be used to verify the functionality of a built or packaged version:

- Linux/macOS: `renode-test` script
- Windows: `renode-test.bat` script

These scripts are included in the packages and can be used to run the Robot Framework tests.

Sources: [tools/packaging/make_linux_packages.sh:33-38](), [renode-test.bat:1-25]()

---

