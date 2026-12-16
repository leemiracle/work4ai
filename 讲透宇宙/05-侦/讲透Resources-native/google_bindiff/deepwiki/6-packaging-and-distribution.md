<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · page 6 Packaging and Distribution · fetched 2026-11-16 -->

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java)
- [kokoro/deb/build.sh](kokoro/deb/build.sh)
- [kokoro/dmg/build.sh](kokoro/dmg/build.sh)
- [kokoro/docker/debian10_java11/Dockerfile](kokoro/docker/debian10_java11/Dockerfile)
- [kokoro/java/build.sh](kokoro/java/build.sh)
- [kokoro/java/dockerized_build.sh](kokoro/java/dockerized_build.sh)
- [kokoro/msi/build.bat](kokoro/msi/build.bat)
- [packaging/deb/bindiff/debian/README](packaging/deb/bindiff/debian/README)
- [packaging/deb/bindiff/debian/bindiff.install](packaging/deb/bindiff/debian/bindiff.install)
- [packaging/deb/bindiff/debian/bindiff.lintian-overrides](packaging/deb/bindiff/debian/bindiff.lintian-overrides)
- [packaging/deb/bindiff/debian/bindiff.postinst](packaging/deb/bindiff/debian/bindiff.postinst)
- [packaging/deb/bindiff/debian/bindiff.postrm](packaging/deb/bindiff/debian/bindiff.postrm)
- [packaging/deb/bindiff/debian/changelog](packaging/deb/bindiff/debian/changelog)
- [packaging/deb/bindiff/debian/compat](packaging/deb/bindiff/debian/compat)
- [packaging/deb/bindiff/debian/control](packaging/deb/bindiff/debian/control)
- [packaging/deb/bindiff/debian/copyright](packaging/deb/bindiff/debian/copyright)
- [packaging/deb/bindiff/debian/rules](packaging/deb/bindiff/debian/rules)
- [packaging/deb/bindiff/debian/source/format](packaging/deb/bindiff/debian/source/format)
- [packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop](packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop)
- [packaging/dmg/Scripts/postinstall](packaging/dmg/Scripts/postinstall)
- [packaging/msi/Jre.wxs](packaging/msi/Jre.wxs)
- [packaging/msi/Setup.wxs](packaging/msi/Setup.wxs)
- [packaging/msi/bindiff-windows-installer.sln](packaging/msi/bindiff-windows-installer.sln)
- [packaging/msi/bindiff-windows-installer.wixproj](packaging/msi/bindiff-windows-installer.wixproj)

</details>



This page documents the cross-platform packaging and distribution system for BinDiff. It covers how BinDiff is packaged for Windows, Linux, and macOS platforms, including the specific build processes, package formats, and distribution mechanisms. For information about the build system itself, see [Build System](#5).

## Overview

BinDiff is distributed across three major platforms (Windows, Linux, macOS) using platform-specific packaging formats. Each package format follows the platform's conventions while maintaining a consistent user experience and feature set.

```mermaid
flowchart TD
    subgraph "Source Code"
        SourceCode["BinDiff Source Repository"]
    end

    subgraph "Build System"
        BuildProcess["Build Process"]
        CMake["CMake Build"]
    end

    subgraph "Platform Packaging"
        WindowsMSI["Windows MSI Installer"]
        DebianPackage["Debian Package (.deb)"]
        MacOSPackage["macOS Package (.pkg/.dmg)"]
    end

    subgraph "Distribution"
        Release["Release Distribution"]
        CodeSigning["Code Signing"]
        Notarization["Notarization (macOS)"]
    end

    SourceCode --> BuildProcess
    BuildProcess --> CMake
    CMake --> WindowsMSI
    CMake --> DebianPackage
    CMake --> MacOSPackage
    WindowsMSI --> CodeSigning
    DebianPackage --> Release
    MacOSPackage --> CodeSigning
    CodeSigning --> Release
    CodeSigning --> Notarization
    Notarization --> Release
```

Sources: [packaging/msi/Setup.wxs:17-32](), [packaging/deb/bindiff/debian/control:1-22](), [kokoro/dmg/build.sh:1-221]()

## Package Formats and Contents

BinDiff is distributed in the following formats:

| Platform | Package Format | Build Tool | Key Files |
|----------|---------------|------------|-----------|
| Windows  | MSI Installer | WiX Toolset | `bindiff8.msi` |
| Linux    | Debian Package | debuild | `bindiff_8_amd64.deb` |
| macOS    | DMG/PKG | pkgbuild/productbuild | `BinDiff8.dmg`, `bindiff.pkg` |

### Common Package Components

All platform packages contain the following core components:

```mermaid
flowchart TD
    BinDiff["BinDiff Package"]
    
    subgraph "Executables"
        BindiffCLI["bindiff\n(Command-line Tool)"]
        BindiffConfigSetup["bindiff_config_setup\n(Configuration Utility)"]
        Binexport2dump["binexport2dump\n(BinExport Format Tool)"]
    end
    
    subgraph "UI Components"
        BindiffJAR["bindiff.jar\n(Java UI)"]
        BundledJRE["Bundled JRE"]
    end
    
    subgraph "Plugins"
        IDAPlugins["IDA Pro Plugins\n(bindiff8_ida*.dll/so/dylib\nbinexport12_ida*.dll/so/dylib)"]
        BinaryNinjaPlugins["Binary Ninja Plugins\n(binexport12_binaryninja.dll/so/dylib)"]
        GhidraPlugins["Ghidra Extension"]
    end
    
    subgraph "Configuration"
        BindiffJSON["bindiff.json\n(Configuration File)"]
        BindiffConfigProto["bindiff_config.proto\n(Config Schema)"]
    end
    
    BinDiff --> Executables
    BinDiff --> UIComponents
    BinDiff --> Plugins
    BinDiff --> Configuration
```

Sources: [packaging/msi/Setup.wxs:154-194](), [packaging/deb/bindiff/debian/bindiff.install:1-29](), [kokoro/dmg/build.sh:85-104]()

## Windows MSI Installer

The Windows installer is built using the Windows Installer XML (WiX) toolset. It creates a `.msi` package that handles installation, upgrade, and removal of BinDiff.

### Windows Installer Structure

```mermaid
flowchart TD
    subgraph "Windows MSI Package"
        MSIPackage["BinDiff8.msi"]
    end
    
    subgraph "Directory Structure"
        ProgramFiles["C:\\Program Files\\BinDiff"]
        Bin["bin/"]
        Plugins["Plugins/"]
        ExtraDir["Extra/"]
        JRE["jre/"]
        CommonAppData["C:\\ProgramData\\BinDiff"]
    end
    
    subgraph "Installation Steps"
        Upgrade["Major Upgrade Check"]
        OSCheck["Windows Version Check"]
        InstallFiles["Install Files"]
        SetupConfig["Configure bindiff.json"]
        SetupPlugins["Setup Disassembler Plugins"]
        AddToPath["Add to System PATH"]
    end
    
    MSIPackage --> Upgrade
    Upgrade --> OSCheck
    OSCheck --> InstallFiles
    InstallFiles --> SetupConfig
    SetupConfig --> SetupPlugins
    
    InstallFiles --> ProgramFiles
    ProgramFiles --> Bin
    ProgramFiles --> Plugins
    ProgramFiles --> ExtraDir
    ProgramFiles --> JRE
    InstallFiles --> CommonAppData
    SetupPlugins --> AddToPath
```

Sources: [packaging/msi/Setup.wxs:17-57](), [packaging/msi/Setup.wxs:95-147](), [packaging/msi/Setup.wxs:154-348](), [packaging/msi/bindiff-windows-installer.wixproj:1-62]()

### Windows Installer Features

The Windows MSI installer provides several configurable features during installation:

1. Core Components (required)
2. Bundled Java Runtime Environment
3. Standalone Command-line BinDiff
4. System PATH environment variable integration
5. Roboto Font installation

The installer also handles:
- Automatic upgrades from previous versions
- User-specific plugin configuration
- System vs. user-level installation options
- Start menu shortcuts and documentation links

Sources: [packaging/msi/Setup.wxs:404-464](), [packaging/msi/Setup.wxs:123-146](), [packaging/msi/Setup.wxs:180-229]()

## Debian Package for Linux

BinDiff is packaged for Linux using the Debian packaging format (.deb). This package follows Debian packaging conventions while adapting to BinDiff's specific requirements.

### Debian Package Structure

```mermaid
flowchart TD
    subgraph "Debian Package"
        DebPackage["bindiff_8_amd64.deb"]
    end
    
    subgraph "Directory Structure"
        OptBindiff["/opt/bindiff/"]
        Bin["bin/"]
        Libexec["libexec/"]
        Plugins["plugins/"]
        Extra["extra/"]
        JRE["jre/"]
        EtcBindiff["/etc/opt/bindiff/"]
        ConfigFile["bindiff.json"]
        SystemdService["systemd User Service"]
    end
    
    subgraph "Installation Scripts"
        Preinst["preinst"]
        Postinst["postinst"]
        Prerm["prerm"]
        Postrm["postrm"]
    end
    
    DebPackage --> OptBindiff
    OptBindiff --> Bin
    OptBindiff --> Libexec
    OptBindiff --> Plugins
    OptBindiff --> Extra
    OptBindiff --> JRE
    DebPackage --> EtcBindiff
    EtcBindiff --> ConfigFile
    DebPackage --> SystemdService
    
    DebPackage --> Postinst
    Postinst --> ConfigFile
    Postinst --> SystemdService
    DebPackage --> Postrm
```

Sources: [packaging/deb/bindiff/debian/bindiff.install:1-29](), [packaging/deb/bindiff/debian/bindiff.postinst:1-81](), [packaging/deb/bindiff/debian/bindiff.postrm:1-45](), [packaging/deb/bindiff/debian/control:1-22]()

### Debian Package Specifics

The Debian package for BinDiff has several notable characteristics:

1. Uses `/opt/bindiff` as the installation directory (non-standard Debian location)
2. Stores configuration in `/etc/opt/bindiff`
3. Installs a systemd user service (`bindiff-plugins.service`) for plugin setup
4. Includes desktop file integration for application menus
5. Provides hooks for per-user plugin setup

The postinstall script (`postinst`) handles:
- Setting up the correct paths in the configuration file
- Creating user-specific plugin links for currently logged-in users
- Enabling the systemd service for plugin management
- Displaying helpful information about plugin setup

Sources: [packaging/deb/bindiff/debian/bindiff.postinst:19-67](), [packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop:1-12](), [packaging/deb/bindiff/debian/bindiff.install:16-16]()

## macOS Package

BinDiff for macOS is distributed as both a PKG installer package and a DMG disk image containing the installer. The packaging process includes code signing and notarization for release builds.

### macOS Package Structure

```mermaid
flowchart TD
    subgraph "macOS Distribution"
        DMGFile["BinDiff8.dmg"]
        PKGFile["bindiff.pkg"]
    end
    
    subgraph "Directory Structure"
        Applications["/Applications/BinDiff/"]
        AppBundle["BinDiff.app"]
        Plugins["Plugins/"]
        Extra["Extra/"]
        LibrarySupport["/Library/Application Support/BinDiff/"]
        ConfigFile["bindiff.json"]
        LaunchAgent["LaunchAgent"]
    end
    
    subgraph "Installation Steps"
        InstallFiles["Install Files"]
        CreateSymlinks["Create Command-line Symlinks"]
        ConfigureBindiff["Configure bindiff.json"]
        DetectIDA["Auto-detect IDA Pro"]
        SetupLaunchAgent["Setup Launch Agent"]
    end
    
    DMGFile --> PKGFile
    PKGFile --> InstallFiles
    InstallFiles --> Applications
    Applications --> AppBundle
    Applications --> Plugins
    Applications --> Extra
    InstallFiles --> LibrarySupport
    LibrarySupport --> ConfigFile
    InstallFiles --> LaunchAgent
    
    InstallFiles --> CreateSymlinks
    CreateSymlinks --> ConfigureBindiff
    ConfigureBindiff --> DetectIDA
    DetectIDA --> SetupLaunchAgent
```

Sources: [kokoro/dmg/build.sh:90-114](), [packaging/dmg/Scripts/postinstall:1-80]()

### macOS Package Specifics

The macOS packaging has several unique features:

1. Creates a Universal application bundle (Apple Silicon + Intel)
2. Uses a post-install script to set up symlinks and configuration
3. Automatically detects installed IDA Pro installations
4. Installs a LaunchAgent for per-user plugin setup on login
5. Code signing and notarization for security

The post-install script handles:
- Creating symlinks in `/usr/local/bin` for command-line tools
- Setting the installation location in the configuration file
- Auto-detecting IDA Pro and configuring the path
- Setting up the launch agent for plugin configuration

Sources: [packaging/dmg/Scripts/postinstall:28-77](), [kokoro/dmg/build.sh:113-157](), [kokoro/dmg/build.sh:174-190]()

## Build Systems

BinDiff uses a series of specialized build scripts for each platform to create the distribution packages.

### Build Process Flow

```mermaid
flowchart TD
    subgraph "Source and Dependencies"
        Source["BinDiff Source Code"]
        BundledJRE["JRE for Bundling"]
        BuildTools["Platform-specific Build Tools"]
    end
    
    subgraph "Build Scripts"
        WindowsBuild["Windows MSI Build\n(kokoro/msi/build.bat)"]
        LinuxBuild["Linux DEB Build\n(kokoro/deb/build.sh)"]
        MacOSBuild["macOS DMG/PKG Build\n(kokoro/dmg/build.sh)"]
    end
    
    subgraph "Artifacts"
        MSI["bindiff8.msi"]
        DEB["bindiff_8_amd64.deb"]
        DMG["BinDiff8.dmg"]
        PKG["bindiff.pkg"]
    end
    
    subgraph "Release Processing"
        CodeSign["Code Signing"]
        Notarize["Notarization (macOS only)"]
        Distribute["Distribution"]
    end
    
    Source --> WindowsBuild
    Source --> LinuxBuild
    Source --> MacOSBuild
    BundledJRE --> WindowsBuild
    BundledJRE --> LinuxBuild
    BundledJRE --> MacOSBuild
    BuildTools --> WindowsBuild
    BuildTools --> LinuxBuild
    BuildTools --> MacOSBuild
    
    WindowsBuild --> MSI
    LinuxBuild --> DEB
    MacOSBuild --> DMG
    MacOSBuild --> PKG
    
    MSI --> CodeSign
    DMG --> CodeSign
    PKG --> CodeSign
    DEB --> Distribute
    
    CodeSign --> Distribute
    CodeSign --> Notarize
    Notarize --> Distribute
```

Sources: [kokoro/msi/build.bat:1-128](), [kokoro/deb/build.sh:1-107](), [kokoro/dmg/build.sh:1-221]()

### Platform-Specific Build Details

#### Windows MSI Build

The Windows build process:
1. Uses the WiX toolset to generate an MSI installer
2. Builds a bundled JRE using `jlink` for minimal footprint
3. Automatically generates components for the JRE and Ghidra plugins
4. Supports code signing for release builds

Sources: [kokoro/msi/build.bat:69-79](), [kokoro/msi/build.bat:80-86](), [kokoro/msi/build.bat:87-109](), [kokoro/msi/build.bat:111-127]()

#### Linux Debian Build

The Linux build process:
1. Uses `debuild` to create a Debian package
2. Builds a bundled JRE using `jlink`
3. Automatically generates installation manifests
4. Strips and removes RPATH from binaries
5. Supports GPG signing for release builds

Sources: [kokoro/deb/build.sh:33-41](), [kokoro/deb/build.sh:42-49](), [kokoro/deb/build.sh:91-97](), [packaging/deb/bindiff/debian/rules:1-32]()

#### macOS DMG/PKG Build

The macOS build process:
1. Uses `jpackage` to create the initial application bundle
2. Modifies the bundle to support Universal Binaries (Intel/ARM)
3. Uses `pkgbuild` and `productbuild` to create the installer package
4. Creates a DMG disk image containing the installer
5. Handles code signing and notarization for release builds

Sources: [kokoro/dmg/build.sh:38-54](), [kokoro/dmg/build.sh:55-84](), [kokoro/dmg/build.sh:160-172](), [kokoro/dmg/build.sh:173-190](), [kokoro/dmg/build.sh:192-221]()

## Version Management

BinDiff uses version numbers across all packaging systems. The current version information is maintained in several files:

- Windows MSI: `packaging/msi/Setup.wxs` (lines 24-25)
- Debian: `packaging/deb/bindiff/debian/changelog` (line 1)
- Java UI: `java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java` (lines 23-25)
- Build scripts: `kokoro/*/build.*` (variable `bindiff_release`)

```mermaid
flowchart TD
    subgraph "Version Information Sources"
        MSIVersion["Windows MSI\nSetup.wxs"]
        DebianVersion["Debian Package\nchangelog"]
        JavaVersion["Java UI\nConstants.java"]
        BuildScripts["Build Scripts\nbindiff_release var"]
    end
    
    subgraph "Package Versioning"
        WindowsMSI["Windows MSI\nProduct/Package Version"]
        DebianPkg["Debian Package\nVersion"]
        MacOSPkg["macOS PKG/DMG\nVersion"]
        UIVersion["UI Version Display"]
    end
    
    MSIVersion --> WindowsMSI
    DebianVersion --> DebianPkg
    JavaVersion --> UIVersion
    BuildScripts --> WindowsMSI
    BuildScripts --> DebianPkg
    BuildScripts --> MacOSPkg
```

Sources: [packaging/msi/Setup.wxs:24-25](), [packaging/deb/bindiff/debian/changelog:1-7](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java:23-25](), [kokoro/dmg/build.sh:12-13](), [kokoro/deb/build.sh:12-13](), [kokoro/msi/build.bat:9-10]()

## Release vs. CI Builds

The packaging system distinguishes between release builds and continuous integration (CI) builds:

| Feature | Release Build | CI Build |
|---------|--------------|----------|
| Code Signing | Yes | No |
| Notarization (macOS) | Yes | No |
| Version Number | Official release version | Development version |
| Distribution | Public release | Internal testing |

The build scripts detect whether they are running in release mode and conditionally apply the appropriate steps. For example, in the macOS build script:

```bash
if [[ $1 == release ]]; then
  # Release build, code sign and notarize the artifacts
  echo "Code signing bundle artifacts..."
  # ... code signing commands ...
fi
```

Sources: [kokoro/dmg/build.sh:115-157](), [kokoro/msi/build.bat:39-41](), [kokoro/deb/build.sh:98-106]()

## Conclusion

BinDiff's packaging and distribution system provides platform-specific packages that follow each operating system's conventions while maintaining consistent functionality. The system handles platform-specific requirements like code signing, installation paths, and integration with system services. The build scripts automate the creation of these packages, supporting both development builds for testing and signed release builds for distribution.

---

