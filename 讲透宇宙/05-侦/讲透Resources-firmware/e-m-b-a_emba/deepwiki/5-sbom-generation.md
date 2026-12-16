<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 5 SBOM Generation · fetched 2026-11-16 -->

# SBOM Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/banner/ICS-Edt-v1.4.0.txt](config/banner/ICS-Edt-v1.4.0.txt)
- [config/banner/Summertime-v1.4.2.txt](config/banner/Summertime-v1.4.2.txt)
- [config/banner/White_rabbit-v1.4.1.txt](config/banner/White_rabbit-v1.4.1.txt)
- [config/bin_version_identifiers/README.md](config/bin_version_identifiers/README.md)
- [config/bin_version_identifiers/log4j-core.json](config/bin_version_identifiers/log4j-core.json)
- [config/dependencytrack.env.template](config/dependencytrack.env.template)
- [config/distri_id.cfg](config/distri_id.cfg)
- [helpers/helpers_emba_sbom_helpers.sh](helpers/helpers_emba_sbom_helpers.sh)
- [modules/F14_tag_builder.sh](modules/F14_tag_builder.sh)
- [modules/F15_cyclonedx_sbom.sh](modules/F15_cyclonedx_sbom.sh)
- [modules/Q20_dependency_track_connector.sh](modules/Q20_dependency_track_connector.sh)
- [modules/S06_distribution_identification.sh](modules/S06_distribution_identification.sh)
- [modules/S08_main_package_sbom.sh](modules/S08_main_package_sbom.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_alpine_apk_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_alpine_apk_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_bsd_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_bsd_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_c_conanfile_txt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_c_conanfile_txt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_deb_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_deb_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_debian_pkg_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_debian_pkg_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_java_archives_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_java_archives_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_nodejs_pcklockparser.sh](modules/S08_main_package_sbom_modules/S08_submodule_nodejs_pcklockparser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_openwrt_ipk_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_openwrt_ipk_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_openwrt_pkg_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_openwrt_pkg_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_perl_cpan_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_perl_cpan_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_php_composer_lock.sh](modules/S08_main_package_sbom_modules/S08_submodule_php_composer_lock.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_pip_package_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_pip_package_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_pipfile_lock.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_pipfile_lock.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_poetry_lock_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_poetry_lock_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_requirements_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_requirements_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_rpm_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_rpm_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_rpm_pkg_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_rpm_pkg_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_ruby_gem_archive_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_ruby_gem_archive_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_rust_cargo_lock_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_rust_cargo_lock_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_sinamics_version_xml_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_sinamics_version_xml_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_windows_exifparser.sh](modules/S08_main_package_sbom_modules/S08_submodule_windows_exifparser.sh)
- [modules/S09_firmware_base_version_check.sh](modules/S09_firmware_base_version_check.sh)
- [modules/S116_qemu_version_detection.sh](modules/S116_qemu_version_detection.sh)
- [modules/S24_kernel_bin_identifier.sh](modules/S24_kernel_bin_identifier.sh)
- [modules/S25_kernel_check.sh](modules/S25_kernel_check.sh)
- [scan-profiles/default-sbom-vex.emba](scan-profiles/default-sbom-vex.emba)
- [scan-profiles/default-sbom.emba](scan-profiles/default-sbom.emba)
- [scan-profiles/quick-sbom.emba](scan-profiles/quick-sbom.emba)

</details>



## Purpose and Scope

This document explains how EMBA generates Software Bill of Materials (SBOM) for analyzed firmware. An SBOM is a formal, machine-readable inventory of software components and dependencies used in building the firmware. EMBA automatically identifies software components through various detection mechanisms—including package managers, static binary analysis, and emulation-based identification—and compiles this information into standardized formats like CycloneDX and SPDX.

## Overview of SBOM Generation

EMBA builds SBOMs by collecting component information across multiple analysis modules and consolidating it into a comprehensive CycloneDX SBOM using the `F15` module. The process handles component identification, metadata extraction, de-duplication, and format conversion.

```mermaid
flowchart TD
    subgraph "Detection Phase"
        S06["S06_distribution_identification\nOS distribution detection"]
        S08["S08_main_package_sbom\nPackage manager parsers"]
        S09["S09_firmware_base_version_check\nStatic binary analysis"]
        S24["S24_kernel_bin_identifier\nKernel identification"]
        S116["S116_qemu_version_detection\nEmulation-based detection"]
    end

    subgraph "Processing & Helpers"
        helpers["helpers_emba_sbom_helpers.sh\nCPE/PURL generation & Deduplication"]
        json_files["JSON Component Files\nIndividual component records"]
    end

    subgraph "Aggregation & Output"
        F15["F15_cyclonedx_sbom\nSBOM generator"]
        F21["F21_sbom_post_processing\nCleanup & Enrichment"]
        Q20["Q20_dependency_track_connector\nExternal Upload"]
    end

    S06 --> helpers
    S08 --> helpers
    S09 --> helpers
    S24 --> helpers
    S116 --> helpers
    
    helpers --> json_files
    json_files --> F15
    F15 --> F21
    F21 --> Q20
```

Sources: [modules/F15_cyclonedx_sbom.sh:20-50](), [helpers/helpers_emba_sbom_helpers.sh:1-15](), [modules/S08_main_package_sbom.sh:19-37](), [modules/Q20_dependency_track_connector.sh:19-54]()

## Component Detection Methods

EMBA uses multiple detection techniques to identify software components, with each technique contributing to a consolidated inventory.

### OS Distribution Identification
The `S06_distribution_identification.sh` module identifies the base Linux distribution (e.g., Debian, OpenWRT, Alpine) by examining files like `/etc/os-release`, `/etc/banner`, or `/etc/lsb-release` [modules/S06_distribution_identification.sh:52-60](). It uses patterns defined in `distri_id.cfg` to extract names and versions [config/distri_id.cfg:1-27]().

### Package Manager Parsers (S08)
The `S08_main_package_sbom.sh` module acts as a central environment that loads specialized sub-modules for various package managers [modules/S08_main_package_sbom.sh:27-37]().

| Sub-module | Target Technology |
|---|---|
| `S08_submodule_debian_pkg_mgmt_parser` | Debian/Ubuntu `dpkg` status files |
| `S08_submodule_rpm_package_parser` | RedHat/CentOS RPM databases |
| `S08_submodule_java_archives_parser` | Java `.jar`/`.war` (Manifest/POM) [modules/S08_main_package_sbom_modules/S08_submodule_java_archives_parser.sh:19-41]() |
| `S08_submodule_python_pip_package_mgmt_parser` | Python `pip`, `requirements.txt`, `Poetry` |
| `S08_submodule_node_js_package_lock_parser` | Node.js `package-lock.json` |
| `S08_submodule_rust_cargo_lock_parser` | Rust `Cargo.lock` |

Sources: [scan-profiles/default-sbom.emba:56-79](), [modules/S08_main_package_sbom.sh:47-58]()

### Static Binary Analysis (S09)
`S09_firmware_base_version_check.sh` performs static analysis on binaries that were not identified by package managers [modules/S09_firmware_base_version_check.sh:117-124](). It uses JSON-based rule files in `config/bin_version_identifiers/` to grep for version strings within binary files [modules/S09_firmware_base_version_check.sh:48-51]().

### Kernel Identification (S24 & S25)
`S24_kernel_bin_identifier.sh` locates the Linux kernel binary and extracts version information using `vmlinux-to-elf` [modules/S24_kernel_bin_identifier.sh:155-157](). `S25_kernel_check.sh` then analyzes kernel modules (`.ko` files) to determine version strings and license info [modules/S25_kernel_check.sh:98-115]().

### Emulation-Based Detection (S116)
`S116_qemu_version_detection.sh` analyzes logs from `S115_usermode_emulator`. It identifies components that only reveal version information when executed (e.g., running `busybox --help`) [modules/S116_qemu_version_detection.sh:130-143]().

## SBOM Data Structure and Helpers

The `helpers_emba_sbom_helpers.sh` script provides the core logic for building standardized component records.

### Metadata and Identifiers
EMBA generates both CPE and PURL identifiers for every component:
- **CPE Generation**: `build_cpe_identifier` constructs CPE 2.3 strings [helpers/helpers_emba_sbom_helpers.sh:656-681]().
- **PURL Generation**: `build_generic_purl` creates Package URLs based on the packaging system and architecture [helpers/helpers_emba_sbom_helpers.sh:303-332]().

### Deduplication and Merging
The `build_sbom_json_hashes_arr` function handles deduplication [helpers/helpers_emba_sbom_helpers.sh:72-88]().
1. **Hash Check**: If a component with the same SHA-512 hash, name, and version exists, it is skipped [helpers/helpers_emba_sbom_helpers.sh:127-138]().
2. **Merge Logic**: If the name and version match but the hash differs (e.g., the same library in two different paths), the paths are merged into a single component entry [helpers/helpers_emba_sbom_helpers.sh:143-155]().

### Confidence Levels
EMBA assigns a `CONFIDENCE_LEVEL` to detections (1=very-low to 4=high) [modules/S09_firmware_base_version_check.sh:66-67](). Emulation-based results typically default to level 3 [modules/S116_qemu_version_detection.sh:24]().

Sources: [helpers/helpers_emba_sbom_helpers.sh:27-66](), [helpers/helpers_emba_sbom_helpers.sh:72-187]()

## SBOM Compilation (F15)

The `F15_cyclonedx_sbom.sh` module is the final aggregator. It performs the following steps:
1. **Metadata Generation**: Sets BOM format (CycloneDX), spec version (1.5), and tool info [modules/F15_cyclonedx_sbom.sh:32-86]().
2. **Component Collection**: Aggregates all individual JSON files generated by detection modules [modules/F15_cyclonedx_sbom.sh:111-120]().
3. **Dependency Tree**: Integrates the dependency tree built in `S08` [modules/S08_main_package_sbom.sh:60-90](), [modules/F15_cyclonedx_sbom.sh:153-169]().
4. **Format Conversion**: Uses the `cyclonedx` CLI tool to convert the primary JSON output into XML, SPDX, and Protobuf formats [modules/F15_cyclonedx_sbom.sh:196-198]().

```mermaid
classDiagram
    class F15_cyclonedx_sbom {
        +lSBOM_SPEC_VERS: 1.5
        +lSBOM_FORMAT: CycloneDX
        +generate_metadata()
        +aggregate_components()
        +aggregate_dependencies()
    }
    class helpers_emba_sbom_helpers {
        +build_sbom_json_properties_arr()
        +build_sbom_json_hashes_arr()
        +build_generic_purl()
        +build_cpe_identifier()
    }
    F15_cyclonedx_sbom ..> helpers_emba_sbom_helpers : uses for normalization
```

Sources: [modules/F15_cyclonedx_sbom.sh:172-198](), [helpers/helpers_emba_sbom_helpers.sh:27-66]()

## Dependency Track Integration (Q20)

The `Q20_dependency_track_connector.sh` module allows for automated uploading of the generated SBOM to a Dependency Track instance [modules/Q20_dependency_track_connector.sh:19-25]().

- **Workflow**: It waits for `F15_cyclonedx_sbom` to finish [modules/Q20_dependency_track_connector.sh:40-45]().
- **Upload**: Uses `curl` to POST the SBOM to the Dependency Track API [modules/Q20_dependency_track_connector.sh:77-85]().
- **Enrichment**: It maps EMBA tags (from `F14_tag_builder.sh`) to Dependency Track project tags [modules/Q20_dependency_track_connector.sh:70-74]().
- **Feedback**: Provides a direct link to the project in the Dependency Track UI upon successful upload [modules/Q20_dependency_track_connector.sh:97-105]().

Sources: [modules/Q20_dependency_track_connector.sh:56-111]()

---

