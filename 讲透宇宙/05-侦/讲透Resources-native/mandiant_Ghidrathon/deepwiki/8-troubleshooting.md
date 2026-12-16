<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 8 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/python/jeputils.py](data/python/jeputils.py)
- [util/ghidrathon_configure.py](util/ghidrathon_configure.py)

</details>



This page provides solutions for common issues encountered when installing, configuring, and using Ghidrathon. It covers problems with the Python-Java bridge, environment setup, plugin loading, and runtime errors. For installation instructions, see [Installation and Setup](#2). For configuration details, see [Configuration Script](#2.2).

## Configuration Issues

### Jep Version Mismatch

The most common configuration issue is an incompatible Jep version. Ghidrathon requires exactly Jep version 4.2.0.

**Symptoms:**
- Configuration script fails with "Jep version is not supported" error
- Plugin fails to load in Ghidra
- Import errors when running Python scripts

**Solution:**
The configuration script validates the Jep version by checking [util/ghidrathon_configure.py:57-62]():
```
pip uninstall jep
pip install jep==4.2.0
python ghidrathon_configure.py /path/to/ghidra
```

### Python Environment Detection

**Symptoms:**
- "sys.executable value is not valid" error
- "sys.base_prefix value is not valid" error
- Configuration script cannot find Python interpreter

**Diagnosis Flow:**

```mermaid
graph TD
    Start["Configuration Script Started"] --> CheckJep["Check Jep Installation"]
    CheckJep --> JepOK{"Jep Found?"}
    JepOK -->|No| JepError["Error: Jep not installed"]
    JepOK -->|Yes| CheckVersion["Validate Jep Version"]
    CheckVersion --> VersionOK{"Version 4.2.0?"}
    VersionOK -->|No| VersionError["Error: Wrong Jep version"]
    VersionOK -->|Yes| CheckPython["Check sys.executable"]
    CheckPython --> PythonOK{"Valid executable?"}
    PythonOK -->|No| PythonError["Error: Invalid Python path"]
    PythonOK -->|Yes| CheckHome["Check sys.base_prefix"]
    CheckHome --> HomeOK{"Valid home dir?"}
    HomeOK -->|No| HomeError["Error: Invalid Python home"]
    HomeOK -->|Yes| WriteSave["Write ghidrathon.save"]
    WriteSave --> Success["Configuration Complete"]
```

**Solution:**
Verify your Python installation by running the configuration script with debug mode [util/ghidrathon_configure.py:37-38]():
```
python ghidrathon_configure.py -d /path/to/ghidra
```

Sources: [util/ghidrathon_configure.py:74-94]()

### Save File Path Issues

**Symptoms:**
- "Failed to write to save file" error
- Configuration appears successful but Ghidra doesn't recognize Python environment

**Common Causes:**
1. Insufficient permissions to write to Ghidra directory
2. Invalid `GHIDRATHON_SAVE_PATH` environment variable
3. Save file corrupted or in wrong format

**Solution:**
The save file location is determined by [util/ghidrathon_configure.py:97-124]():
- If `GHIDRATHON_SAVE_PATH` is set, uses that directory
- Otherwise, uses Ghidra installation directory
- File is always named `ghidrathon.save`

Verify permissions and check the save file contains valid JSON:
```
cat /path/to/ghidrathon.save
```

Sources: [util/ghidrathon_configure.py:21-22](), [util/ghidrathon_configure.py:97-124]()

## Runtime Errors

### Environment Information Logging

When runtime errors occur, Ghidrathon automatically logs environment details to help with debugging. The logging system captures [data/python/jeputils.py:14-23]():

- Python version
- System architecture 
- Operating system
- Ghidra version
- Java version
- Ghidrathon plugin version
- Jep version

**Environment Logging Flow:**

```mermaid
graph LR
    Exception["Runtime Exception"] --> CheckType["Check Exception Type"]
    CheckType --> AllowedType{"RuntimeError or OSError?"}
    AllowedType -->|Yes| LogDetails["Log Environment Details"]
    AllowedType -->|No| Skip["Skip Logging"]
    LogDetails --> OutputStderr["Output to stderr"]
    OutputStderr --> SystemInfo["Python, OS, Arch versions"]
    SystemInfo --> JavaInfo["Ghidra, Java versions"]
    JavaInfo --> PluginInfo["Ghidrathon, Jep versions"]
```

Sources: [data/python/jeputils.py:8-24]()

### Plugin Loading Failures

**Symptoms:**
- Ghidrathon plugin not visible in Ghidra's plugin manager
- "Python interpreter not found" errors
- Console shows Java exceptions related to Jep initialization

**Diagnosis:**
1. Verify `ghidrathon.save` file exists and contains valid JSON
2. Check that Python executable path in save file is still valid
3. Ensure Jep library is accessible from the configured Python environment
4. Verify Ghidra has read permissions for the save file

**Solution:**
Re-run the configuration script to regenerate the save file:
```
python ghidrathon_configure.py /path/to/ghidra
```

## Environment Problems

### Python Path and Module Issues

**Symptoms:**
- Import errors for Python modules
- "No module named 'jep'" errors in Ghidra console
- Python scripts fail to access third-party libraries

**Root Cause Analysis:**

```mermaid
graph TD
    ImportError["Python Import Error"] --> CheckSaveFile["Check ghidrathon.save"]
    CheckSaveFile --> SaveValid{"Save file valid?"}
    SaveValid -->|No| ReconfigSave["Reconfigure Ghidrathon"]
    SaveValid -->|Yes| CheckPythonPath["Check Python executable path"]
    CheckPythonPath --> PathValid{"Executable exists?"}
    PathValid -->|No| ReconfigPath["Update Python path"]
    PathValid -->|Yes| CheckJepInstall["Check Jep in Python environment"]
    CheckJepInstall --> JepInstalled{"Jep available?"}
    JepInstalled -->|No| InstallJep["Install Jep 4.2.0"]
    JepInstalled -->|Yes| CheckModules["Check module installation"]
    CheckModules --> ModulesOK{"Required modules available?"}
    ModulesOK -->|No| InstallModules["Install missing modules"]
    ModulesOK -->|Yes| CheckPermissions["Check file permissions"]
```

**Solution:**
1. Verify the Python environment specified in `ghidrathon.save` is correct
2. Test Jep installation independently:
   ```
   python -c "import jep; print(jep.__version__)"
   ```
3. Install missing modules in the correct Python environment
4. Re-run configuration if Python installation has changed

Sources: [util/ghidrathon_configure.py:40-45]()

### System Architecture Mismatches

**Symptoms:**
- Native library loading errors
- "Unsupported architecture" messages
- Jep initialization failures

**Common Causes:**
- 32-bit vs 64-bit mismatch between Java and Python
- Different architectures between Jep native library and system
- Missing native dependencies

**Solution:**
Verify architecture consistency:
```
java -version
python -c "import platform; print(platform.machine())"
python -c "import jep; jep.Jep()"  # Test Jep loading
```

## Plugin Integration Issues

### Console and Script Manager Integration

**Symptoms:**
- Ghidrathon console not appearing in Ghidra
- Python scripts not executing through Script Manager
- Missing menu items or toolbar buttons

**Troubleshooting Steps:**
1. Verify plugin is enabled in Plugin Manager
2. Check Ghidra console for initialization errors
3. Restart Ghidra after configuration changes
4. Verify plugin installation in correct Ghidra Extensions directory

### Debugging Tips

**Enable Debug Logging:**
Run configuration script with debug flag to see detailed information [util/ghidrathon_configure.py:37-38]():
```
python ghidrathon_configure.py -d /path/to/ghidra
```

**Verify Environment Variables:**
Check Python configuration details [util/ghidrathon_configure.py:135-143]():
- `sys.executable` - Python interpreter path
- `sys.base_prefix` - Python installation root
- `sys.prefix` - Current environment prefix

**Test Jep Functionality:**
Independently test Jep installation:
```python
import jep
with jep.Jep() as j:
    j.eval("print('Jep working correctly')")
```

Sources: [util/ghidrathon_configure.py:37-38](), [util/ghidrathon_configure.py:135-149](), [data/python/jeputils.py:11-24]()