<!-- source: DeepWiki mcp.deepwiki.com · repo Neo23x0/signature-base · page 6 Integration and Usage · fetched 2026-11-19 -->

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yara-assemble.yml](.github/workflows/yara-assemble.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build-rules.py](build-rules.py)
- [makefile](makefile)
- [sig-base-rules.csv](sig-base-rules.csv)
- [yara/crime_malware_set_oct16.yar](yara/crime_malware_set_oct16.yar)
- [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar](yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar)
- [yara/gen_fake_amsi_dll.yar](yara/gen_fake_amsi_dll.yar)
- [yara/gen_webshells_ext_vars.yar](yara/gen_webshells_ext_vars.yar)

</details>



This document explains how to integrate and use the signature-base repository with security scanning tools, primarily [LOKI](https://github.com/Neo23x0/Loki) and [THOR Lite](https://www.nextron-systems.com/thor-lite/). It covers how to properly configure these scanners to use the signatures, how to handle external variables in YARA rules, and how to build and compile the rules for your specific environment.

For information about the repository structure, see [Repository Structure](#1.1). For details on external variables used in YARA rules, see [External Variables in YARA Rules](#6.1).

## Integration with LOKI and THOR Lite

The signature-base repository is designed primarily for use with LOKI and THOR Lite scanners. These tools are already configured to handle the external variables and special formats used in the signature-base rules.

### Integration Workflow

```mermaid
flowchart TD
    A["signature-base Repository"] --> B["YARA Rules"]
    A --> C["IOC Files"] 
    A --> D["ThreatIntel"]
    
    B --> E["LOKI Scanner"]
    B --> F["THOR Lite Scanner"]
    C --> E
    C --> F
    D --> E
    D --> F
    
    G["System to be Scanned"] --> E
    G --> F
    
    E --> H["Scan Results"]
    F --> H
```

Sources: [README.md:6-7]()

### Directory Structure for Integration

When integrating with LOKI or THOR Lite, you should maintain the following directory structure to ensure proper operation:

```mermaid
flowchart TD
    A["Root Directory"] --> B["loki.py/thor.exe"]
    A --> C["signature-base/"]
    
    C --> D["yara/"]
    C --> E["iocs/"]
    C --> F["threatintel/"]
    C --> G["misc/"]
    
    D --> D1["*.yar Files"]
    E --> E1["filename-iocs.txt"]
    E --> E2["hash-iocs.txt"]
    E --> E3["c2-iocs.txt"]
    F --> F1["get-otx-iocs.py"]
    F --> F2["get-misp-iocs.py"]
```

Sources: [README.md:14-19]()

### Setting Up LOKI with Signature-Base

1. Clone both repositories into the same parent directory:
   ```
   git clone https://github.com/Neo23x0/Loki.git
   git clone https://github.com/Neo23x0/signature-base.git
   ```

2. Ensure the signature-base directory is at the same level as the Loki directory or placed in the correct subfolder according to Loki's documentation.

3. Run Loki to perform a scan:
   ```
   python loki.py -p <path_to_scan>
   ```

Sources: [README.md:6]()

## Integration with Other Tools

While signature-base is optimized for LOKI and THOR Lite, you can use the YARA rules with other tools that support YARA. However, some rules use external variables that may cause errors in other tools.

### Handling External Variables

The following files use external variables and may cause errors with tools other than LOKI or THOR Lite:

```
- ./yara/generic_anomalies.yar
- ./yara/general_cloaking.yar
- ./yara/gen_webshells_ext_vars.yar
- ./yara/thor_inverse_matches.yar
- ./yara/yara_mixed_ext_vars.yar
- ./yara/configured_vulns_ext_vars.yar
- ./yara/gen_fake_amsi_dll.yar
- ./yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar
- ./yara/yara-rules_vuln_drivers_strict_renamed.yar
```

When using these rules with other tools, you have two options:
1. Remove the files listed above
2. Define the required external variables in your YARA command

Sources: [README.md:21-35](), [gen_webshells_ext_vars.yar:1-3]()

### External Variables Used

The following external variables are commonly used in the signature-base YARA rules:

| Variable Name | Type | Description | Example Value |
|---------------|------|-------------|---------------|
| `filename`    | string | Base name of the scanned file | "suspicious.exe" |
| `filepath`    | string | Full path to the scanned file | "C:\\Users\\Admin\\suspicious.exe" |
| `extension`   | string | File extension | "exe" |
| `filetype`    | string | Type of file based on header analysis | "PE" |
| `filemode`    | integer | File mode/permissions | 0 |
| `md5`         | string | MD5 hash of the file | "d41d8cd98f00b204e9800998ecf8427e" |
| `owner`       | string | File owner | "Administrator" |
| `group`       | string | File group | "Administrators" |

Sources: [makefile:8](), [build-rules.py:169-175]()

### Command Line Example for Other Tools

To use these rules with standard YARA command line tools, provide the required external variables:

```
yara -d filename="file.exe" -d filepath="/path/to/file.exe" -d extension="exe" -d filetype="PE" rule.yar file.exe
```

## Building and Compiling Rules

The signature-base repository includes a build system to compile YARA rules for optimal performance.

### Build System Workflow

```mermaid
flowchart LR
    A["YARA Rules (*.yar)"] --> B["build-rules.py"]
    B --> C["Validation"]
    C --> D["makefile"]
    D --> E["Compiled Rules (*.compiled)"]
    D --> F["Rule Metadata (sig-base-rules.csv)"]
    
    G["External Variables"] --> B
    
    H["mjolnir.py"] --> I["extractinfo Target"]
    I --> F
```

Sources: [makefile:1-40](), [build-rules.py:1-229]()

### Building the Rules

To build and compile the YARA rules:

1. Ensure you have the necessary prerequisites:
   - Python 3 with yara-python module
   - YARA library installed

2. Run the makefile:
   ```
   make all
   ```

   This will:
   - Clean previous builds
   - Download and compile YARA if needed
   - Compile all YARA rules into the `build/yara` directory

3. To extract rule metadata:
   ```
   make extractinfo
   ```
   
   This generates `sig-base-rules.csv` with rule metadata.

Sources: [makefile:11-14](), [makefile:20-24](), [.travis.yml:8-10]()

## CI/CD Integration

The repository includes CI/CD workflows for automatic rule assembly and validation.

### GitHub Actions Workflow

```mermaid
flowchart TD
    A["Push to master branch"] --> B["GitHub Actions Trigger"]
    B --> C["yara-assemble.yml"]
    C --> D["Assembles all YARA rules"]
    D --> E["Excludes rules with external variables"]
    E --> F["Creates signature-base.yar"]
    F --> G["Uploads as artifact"]
```

Sources: [.github/workflows/yara-assemble.yml:1-32]()

### Travis CI Integration

The repository also uses Travis CI for continuous integration testing:

1. The Travis CI configuration runs `build-rules.py` to validate all rules
2. Then executes `make all` to verify the build process works correctly

Sources: [.travis.yml:1-18]()

## Practical Usage Examples

### Scanning a System with LOKI

1. Set up LOKI and signature-base as described above
2. Run a basic scan:
   ```
   python loki.py -p C:\
   ```

3. Run a more targeted scan with specific IOCs:
   ```
   python loki.py -p C:\ --noindicator --dontwait --intense
   ```

### Scanning Memory Dumps

Both LOKI and THOR Lite can scan memory dumps for indicators of compromise:

1. Create a memory dump of the suspicious system
2. Run the scanner against the dump file:
   ```
   python loki.py -p /path/to/memory.dmp --noindicator
   ```

### Customizing Scans

You can customize scans by modifying the IOC files or creating your own rules:

1. Add custom hash values to `iocs/hash-iocs.txt`
2. Add suspicious filenames to `iocs/filename-iocs.txt`
3. Add custom YARA rules to the `yara` directory

### Integration with Other Security Tools

To integrate signature-base with other security frameworks:

1. Export the compiled rules:
   ```
   make all
   ```

2. Copy the resulting compiled rules from `build/yara` to your security tool's rules directory

3. If your tool doesn't support external variables, modify the rules or provide the variables as shown in the "Command Line Example for Other Tools" section

## Troubleshooting Integration Issues

### Common Issues with External Variables

If you encounter errors like `undefined identifier` when using the YARA rules with other tools, this indicates an external variable issue. Solutions include:

1. Remove the files listed in the "Handling External Variables" section
2. Define the external variables in your YARA command
3. Modify the rules to remove the external variable dependencies (not recommended as it may reduce detection capabilities)

### Build System Issues

If you encounter build system errors:

1. Ensure you have installed all required dependencies:
   ```
   pip install yara-python
   ```

2. Check that YARA is installed and accessible
3. For permissions issues, ensure you have write access to the build directory

Sources: [build-rules.py:149-215]()

## Conclusion

The signature-base repository provides powerful detection capabilities when used with compatible scanners like LOKI and THOR Lite. While integration with other tools is possible, special care must be taken with rules that use external variables. The build system allows for efficient compilation and use of the rules in various environments.

For additional details on specific YARA rules or IOC formats, refer to the respective sections in this wiki.

---

