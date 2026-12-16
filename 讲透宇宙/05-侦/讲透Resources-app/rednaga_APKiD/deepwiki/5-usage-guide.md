<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/APKiD · page 5 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)

</details>



This guide provides comprehensive instructions for installing and using APKiD, a tool designed to identify compilers, packers, obfuscators, and other characteristics in Android applications. For information about the underlying architecture and how APKiD works internally, see [System Architecture](#2). For details about the YARA rules that power APKiD's detection capabilities, see [YARA Rules System](#3).

## Installation Methods

APKiD can be installed and used in several ways. Choose the method that best fits your needs.

```mermaid
flowchart TD
    id1["Installation Options"] --> id2["Standard Installation"]
    id1 --> id3["Docker Installation"]
    id1 --> id4["Development Installation"]
    
    id2 --> id5["pip install apkid"]
    id3 --> id6["git clone https://github.com/rednaga/APKiD"]
    id3 --> id7["docker build . -t rednaga:apkid"]
    id3 --> id8["docker/apkid.sh <file>"]
    id4 --> id9["git clone https://github.com/rednaga/APKiD"]
    id4 --> id10["python prep-release.py"]
    id4 --> id11["pip install -e .[dev,test]"]
```

Sources: [README.md:22-26](), [README.md:27-41](), [README.md:90-104]()

### Standard Installation

The simplest way to install APKiD is through pip:

```bash
pip install apkid
```

This will install the latest stable version from PyPI along with all required dependencies.

Sources: [README.md:22-26]()

### Docker Installation

If you prefer to use Docker, follow these steps:

```bash
git clone https://github.com/rednaga/APKiD
cd APKiD/
docker build . -t rednaga:apkid
docker/apkid.sh ~/path/to/your/application.apk
```

The Docker method avoids potential conflicts with your local Python environment and ensures a consistent execution environment.

Sources: [README.md:27-41]()

### Development Installation

If you want to develop APKiD, add your own rules, or modify the existing ones:

```bash
git clone https://github.com/rednaga/APKiD
cd APKiD
python prep-release.py
pip install -e .[dev,test]
```

For Windows users, additional steps are required:

```bash
pip install yara-python==3.11.0
pip install wheel
pip wheel --wheel-dir=yara-python-dex git+https://github.com/MobSF/yara-python-dex.git
pip install --no-index --find-links=yara-python-dex yara-python-dex
```

Sources: [README.md:90-115]()

## Basic Usage

The basic command syntax for APKiD is:

```bash
apkid [options] FILE [FILE ...]
```

Where `FILE` can be an APK, DEX, or a directory containing multiple files to scan.

```mermaid
flowchart LR
    id1["User Input"] --> id2["apkid Command"]
    id2 --> id3["Scanner"]
    id3 --> id4["YARA Rules Processing"]
    id4 --> id5["Results Output"]
    
    id2 -- "File(s)" --> id6["APK/DEX/Directory"]
    id2 -- "Options" --> id7["Scan Parameters"]
    id2 -- "Output" --> id8["Format Selection"]
    
    id6 --> id3
    id7 --> id3
    id4 --> id8
    id8 --> id5
```

Sources: [README.md:42-70]()

### Examples

Basic scan of an APK file:

```bash
apkid example.apk
```

Scan a specific DEX file:

```bash
apkid classes.dex
```

Scan all files in a directory:

```bash
apkid -r /path/to/directory/
```

Output results in JSON format:

```bash
apkid -j example.apk
```

Sources: [README.md:42-70]()

## Command Line Options

APKiD provides several command line options to customize its behavior:

### General Options

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help message and exit |
| `-v, --verbose` | Log debug messages |

### Scanning Options

| Option | Description |
|--------|-------------|
| `-t TIMEOUT, --timeout TIMEOUT` | YARA scan timeout in seconds |
| `-r, --recursive` | Recurse into subdirectories |
| `--scan-depth SCAN_DEPTH` | Depth to scan when processing nested ZIP files |
| `--entry-max-scan-size ENTRY_MAX_SCAN_SIZE` | Maximum size of ZIP entries to scan (in bytes); 0 = no limit |
| `--typing {magic,filename,none}` | Method to determine which files to scan |

### Output Options

| Option | Description |
|--------|-------------|
| `-j, --json` | Output scan results in JSON format |
| `-o DIR, --output-dir DIR` | Write individual results to specified directory (implies --json) |

Sources: [README.md:42-70]()

## Advanced Usage

APKiD can handle complex scenarios like deep scanning of APK files, processing multiple files, and outputting detailed results in various formats.

```mermaid
flowchart TD
    id1["Advanced Usage Patterns"] --> id2["Deep Scanning"]
    id1 --> id3["Batch Processing"]
    id1 --> id4["Custom Output"]
    
    id2 --> id5["apkid --scan-depth 3 app.apk"]
    id3 --> id6["apkid -r directory/"]
    id4 --> id7["apkid -j -o results/ files/"]
    
    id5 -- "Processes" --> id8["APK → ZIP Entries → Nested ZIPs"]
    id6 -- "Processes" --> id9["Multiple Files in Directory"]
    id7 -- "Creates" --> id10["JSON Files in results/"]
```

Sources: [README.md:42-70]()

### Scanning Nested Archives

APKiD can scan nested archives (ZIPs within ZIPs) up to a specified depth:

```bash
apkid --scan-depth 3 app.apk
```

This is useful for detecting obfuscation techniques that use nested packaging.

### Controlling File Size Limits

To limit scanning to files below a certain size (to avoid timeouts with very large files):

```bash
apkid --entry-max-scan-size 10485760 large-app.apk  # Limit to 10MB files
```

### JSON Output Format

For programmatic use or integration with other tools, JSON output is available:

```bash
apkid -j app.apk
```

The JSON output includes detailed information about the detected characteristics, organized by file type and detection category.

### Saving Results to Files

To save individual scan results to separate files:

```bash
apkid -o results_directory/ app.apk
```

This will create JSON files in the specified directory, with one file per scanned entry.

Sources: [README.md:42-70]()

## Troubleshooting

### Common Issues

1. **Missing Dependencies**: If you encounter import errors, ensure all dependencies are installed: 
   ```bash
   pip install -U apkid
   ```

2. **Permission Issues**: If installation fails due to permission errors:
   ```bash
   pip install apkid --user
   ```

3. **YARA Rule Compilation**: For development installations, if rules changes don't reflect in scans, run:
   ```bash
   python prep-release.py
   ```

4. **Docker Issues**: If Docker scans fail, ensure the container has proper access to the files:
   ```bash
   # Use absolute paths when mounting volumes
   docker/apkid.sh $(pwd)/your-app.apk
   ```

Sources: [README.md:100-106]()

## Integration Examples

APKiD can be integrated into automated analysis pipelines or used as part of larger security assessment workflows:

1. **Batch scanning** of multiple APKs:
   ```bash
   find /path/to/apks -name "*.apk" -exec apkid -j {} \; > scan_results.json
   ```

2. **CI/CD integration** for automated app security analysis:
   ```bash
   apkid -j -o $CI_OUTPUT_DIR $APK_PATH
   ```

3. **Combining with other tools** for comprehensive analysis:
   ```bash
   apkid -j app.apk > apkid_results.json && other_tool app.apk
   ```

This concludes the APKiD Usage Guide. For more information on contributing to the project or developing new rules, see [Development & Contribution](#6).

---

