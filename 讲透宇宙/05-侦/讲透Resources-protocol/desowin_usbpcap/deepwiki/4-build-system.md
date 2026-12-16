<!-- source: DeepWiki mcp.deepwiki.com · repo desowin/usbpcap · page 4 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor_build.bat](appveyor_build.bat)
- [build_release.bat](build_release.bat)
- [config.bat](config.bat)
- [driver_attestation_signing.bat](driver_attestation_signing.bat)

</details>



The USBPcap build system manages the compilation, signing, and packaging of both the kernel-mode driver and user-mode command line tool. The system supports multiple Windows versions (Windows 7, 8, and 10) and architectures (x86 and x64), with specialized signing processes for each target platform.

For information about the NSIS installer and deployment process, see [Installation and Deployment](#5). For details about the driver compilation process, see [Build Configuration](#4.1) and [Build Scripts and Compilation](#4.2).

## Build System Architecture

The build system consists of several batch scripts that orchestrate the compilation, signing, and packaging process:

```mermaid
graph TB
    subgraph "Configuration"
        config["config.bat"]
        version["_USBPCAP_VERSION"]
        signtool["_USBPCAP_SIGNTOOL"]
        signing_opts["_USBPCAP_SIGN_OPTS_SHA256"]
    end
    
    subgraph "Build Scripts"
        build_release["build_release.bat"]
        driver_build["driver_build.bat"]
        driver_build_win8["driver_build_win8.bat"]
        attestation["driver_attestation_signing.bat"]
        appveyor["appveyor_build.bat"]
    end
    
    subgraph "Build Targets"
        win7_x86["Windows 7 x86"]
        win7_x64["Windows 7 x64"]
        win8_x86["Windows 8 x86"]
        win8_x64["Windows 8 x64"]
        win10_cab["Windows 10 CAB files"]
    end
    
    subgraph "Build Artifacts"
        driver_sys["USBPcap.sys"]
        driver_inf["USBPcap.inf"]
        driver_pdb["USBPcap.pdb"]
        cmd_exe["USBPcapCMD.exe"]
        catalog["USBPcap*.cat"]
    end
    
    config --> build_release
    config --> driver_build
    config --> driver_build_win8
    config --> attestation
    config --> appveyor
    
    build_release --> driver_build
    build_release --> driver_build_win8
    build_release --> attestation
    
    driver_build --> win7_x86
    driver_build --> win7_x64
    driver_build_win8 --> win8_x86
    driver_build_win8 --> win8_x64
    attestation --> win10_cab
    
    win7_x86 --> driver_sys
    win7_x64 --> driver_sys
    win8_x86 --> driver_sys
    win8_x64 --> driver_sys
    win10_cab --> driver_sys
    
    win7_x86 --> cmd_exe
    win7_x64 --> cmd_exe
    
    driver_sys --> catalog
    driver_inf --> catalog
```

*Sources: [config.bat:1-24](), [build_release.bat:1-42](), [driver_attestation_signing.bat:1-39](), [appveyor_build.bat:1-34]()*

## Build Configuration System

The build system is centrally configured through `config.bat`, which defines critical build parameters:

| Configuration Variable | Purpose | Default Value |
|------------------------|---------|---------------|
| `_USBPCAP_SIGNTOOL` | Path to SignTool executable | `"C:\Program Files (x86)\Windows Kits\8.1\bin\x64\signtool.exe"` |
| `_USBPCAP_SIGN_OPTS_SHA256` | Code signing options | Test certificate with SHA256 timestamping |
| `_USBPCAP_VERSION` | Installer version | `"1.5.4.0"` |

The configuration supports both development and release builds through different signing certificates and options. Development builds use test certificates that require `TESTSIGNING` mode, while release builds use production certificates from certificate authorities.

*Sources: [config.bat:6-23]()*

## Build Process Flow

The main build process follows a structured workflow managed by `build_release.bat`:

```mermaid
flowchart TD
    start["build_release.bat"]
    clean["Remove Release directory"]
    
    subgraph "Windows 7 Build"
        win7_dirs["Create Release/Windows7 directories"]
        win7_x86_build["driver_build.bat x86 WIN7"]
        win7_x64_build["driver_build.bat x64 WIN7"]
        copy_cmd["Copy USBPcapCMD.exe files"]
    end
    
    subgraph "Windows 8 Build"
        win8_dirs["Create Release/Windows8 directories"]
        win8_x86_build["driver_build_win8.bat x86"]
        win8_x64_build["driver_build_win8.bat x86_amd64"]
    end
    
    subgraph "Windows 10 Attestation"
        attestation_call["driver_attestation_signing.bat"]
        create_cab_x86["CreateCab x86"]
        create_cab_x64["CreateCab x64"]
        makecab["MakeCab /f Windows10-*.ddf"]
    end
    
    manual_sign["Manual signing prompt"]
    complete["Build complete"]
    
    start --> clean
    clean --> win7_dirs
    win7_dirs --> win7_x86_build
    win7_x86_build --> win7_x64_build
    win7_x64_build --> copy_cmd
    copy_cmd --> win8_dirs
    win8_dirs --> win8_x86_build
    win8_x86_build --> win8_x64_build
    win8_x64_build --> attestation_call
    attestation_call --> create_cab_x86
    create_cab_x86 --> create_cab_x64
    create_cab_x64 --> makecab
    makecab --> manual_sign
    manual_sign --> complete
```

The process creates separate builds for different Windows versions because of varying driver signing requirements. Windows 10 requires attestation signing, which involves creating CAB files for submission to Microsoft's Hardware Dev Center Dashboard.

*Sources: [build_release.bat:3-42](), [driver_attestation_signing.bat:6-38]()*

## Code Signing and Attestation

The build system implements a multi-tiered signing approach:

### Development Signing
Development builds use test certificates defined in `_USBPCAP_SIGN_OPTS_SHA256`:
- Uses `USBPcapTestCert.pfx` certificate
- Includes SHA256 timestamping via Symantec
- Requires `TESTSIGNING` boot configuration

### Release Signing
Release builds support production certificates:
- Configurable certificate authority cross-certificates
- SHA256 signature algorithm
- Timestamping for long-term validity

### Windows 10 Attestation
Windows 10 builds require special attestation signing:
- Creates CAB files using `MakeCab` with DDF configuration
- Packages `USBPcap.inf`, `USBPcap.sys`, and `USBPcap.pdb`
- Requires EV Code Signing certificate for submission

*Sources: [config.bat:9-18](), [driver_attestation_signing.bat:19-38]()*

## CI/CD Integration

The AppVeyor build system (`appveyor_build.bat`) provides automated builds with:

### Build Environment Setup
- Visual Studio 2013 (`vcvarsall.bat x86_amd64`)
- MSBuild integration with solution files
- Automated catalog generation via `Inf2cat.exe`

### Build Variables
| Variable | Purpose | Value |
|----------|---------|-------|
| `USBPcap_catalog` | Catalog file name | `USBPcapamd64.cat` |
| `USBPcap_OS` | Target OS version | `8_X64` |
| `USBPcap_builddir` | Build output directory | `x64\Win8Release\dirs-Package` |

### Build Process
1. Convert nmake to MSBuild using `Nmake2MsBuild dirs`
2. Build solution with `MSBuild dirs.sln`
3. Sign driver using test certificate
4. Generate catalog files
5. Copy artifacts to output directory

*Sources: [appveyor_build.bat:1-34]()*

## Directory Structure

The build system creates the following output structure:

```
Release/
├── Windows7/
│   ├── x86/
│   │   ├── USBPcap.sys
│   │   ├── USBPcap.inf
│   │   └── USBPcap.pdb
│   └── x64/
│       ├── USBPcap.sys
│       ├── USBPcap.inf
│       └── USBPcap.pdb
├── Windows8/
│   ├── x86/
│   │   ├── USBPcap.sys
│   │   ├── USBPcap.inf
│   │   └── USBPcap.pdb
│   └── x64/
│       ├── USBPcap.sys
│       ├── USBPcap.inf
│       └── USBPcap.pdb
├── USBPcapCMD_x86.exe
├── USBPcapCMD_x64.exe
└── Windows10*/
    └── *.cab (attestation packages)
```

*Sources: [build_release.bat:7-22](), [driver_attestation_signing.bat:31-36]()*

---

