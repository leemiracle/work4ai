<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 10 Troubleshooting & FAQ · fetched 2026-11-16 -->

# Troubleshooting & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/commands/trace-run.md](docs/commands/trace-run.md)
- [docs/config.md](docs/config.md)
- [docs/faq.md](docs/faq.md)
- [docs/index.md](docs/index.md)

</details>



This page provides solutions to common issues encountered when using GEF (GDB Enhanced Features) and answers frequently asked questions. It aims to help users resolve problems with installation, configuration, and usage of GEF. For information about contributing to GEF development, see [Development & Contribution](#6).

## Environment and Compatibility Requirements

Before troubleshooting specific issues, ensure your environment meets GEF's requirements.

### Version Compatibility Matrix

GEF has specific version requirements for both GDB and Python. The table below shows compatibility across GEF releases:

| GEF version | GDB version required | Python version required |
|:----------:|:--------------------:|:----------------------:|
| 2018.02 | 7.2+ | Python 2.7, Python 3.4+ |
| 2020.03 | 7.4+ | Python 2.7, Python 3.4+ |
| 2022.01 | 8.0+ | Python 3.6+ |
| 2024.09 | 10.0+ | Python 3.10+ |

Current GEF development is optimized for GDB 10.0+ and Python 3.10+. Using older versions may result in limited functionality or errors.

Sources: [docs/compat.md:1-11](), [.python-version:1-2](), [.pylintrc:55-56]()

### Troubleshooting Process Flowchart

The diagram below illustrates a recommended troubleshooting process for GEF issues:

```mermaid
flowchart TD
    Start["Issue with GEF"] --> CheckEnv["Check Environment Requirements"]
    CheckEnv --> GDBVersion["Is GDB Version ≥ 10.0?"]
    CheckEnv --> PythonVersion["Is Python Version ≥ 3.10?"]
    
    GDBVersion -->|No| UpgradeGDB["Upgrade GDB"]
    PythonVersion -->|No| UpgradePython["Upgrade Python"]
    
    GDBVersion -->|Yes| CheckGEFSetup["Check GEF Setup"]
    PythonVersion -->|Yes| CheckGEFSetup
    
    CheckGEFSetup --> GEFMissing["Run 'gef missing'"]
    CheckGEFSetup --> DebugMode["Enable Debug Mode: 'gef config gef.debug 1'"]
    
    GEFMissing --> FixMissing["Address Missing Commands"]
    DebugMode --> GetErrorDetails["Collect Error Details"]
    
    FixMissing --> TestAgain["Test GEF Again"]
    GetErrorDetails --> TestAgain
    
    TestAgain -->|Issue Persists| SearchWiki["Search Wiki/Discord"]
    SearchWiki -->|Not Found| ReportIssue["Report Issue on GitHub"]
```

Sources: [docs/faq.md:37-47](), [docs/faq.md:102-126]()

## Common Installation Issues

### Cannot Set Up GEF

**Issue**: GEF fails to initialize properly.

**Solution**:
1. Verify GDB version: `gdb --version` (should be 10.0+)
2. Verify Python version: `python3 --version` (should be 3.10+)
3. Check for missing commands: `gef missing`
4. For distribution-specific issues, use a package manager: `apt install gdb` (Debian/Ubuntu)

**Note**: Most recent Linux distributions ship with GDB that meets GEF's requirements.

Sources: [docs/faq.md:37-50]()

### Missing Commands

**Issue**: Some GEF commands fail to load.

**Solution**:
1. Run `gef missing` to identify unloaded commands
2. Missing commands usually don't affect GEF's overall functionality
3. If critical commands are missing, ensure your environment meets all requirements

Sources: [docs/faq.md:39-40]()

## Runtime Issues

### GDB Crashes with SIGSEGV When Starting with GEF

**Issue**: GDB crashes with a segmentation fault when starting with GEF loaded.

**Error**: 
```
GEF ready, type `gef' to start, `gef config' to configure
53 commands loaded, using Python engine 3.4
[*] 5 commands could not be loaded, run `gef missing` to know why.
[+] Configuration from '/root/.gef.rc' restored
Reading symbols from ./bof-aarch64...(no debugging symbols found)...done.
Segmentation fault (core dumped)
```

**Solution**: This is typically caused by a bug in the readline library. To fix:
1. Edit `~/.gef.rc`
2. Add or modify:
   ```
   [gef]
   readline_compat = True
   ```

Sources: [docs/faq.md:52-78]()

### Character Display Issues with Python 3

**Issue**: Weird characters or display issues when using GDB with Python 3.

**Solution**: This is typically caused by character encoding issues. Python 3 relies on UTF-8 for displaying characters correctly.

1. Set your locale to UTF-8:
   ```bash
   LC_ALL=en_US.UTF-8 gdb /path/to/your/binary
   ```
2. For persistent solution, set this in your shell configuration file (~/.bashrc, ~/.zshrc, etc.)

Sources: [docs/faq.md:128-140]()

### Common Issue Areas in GEF Architecture

The following diagram shows common areas where issues might appear in GEF:

```mermaid
graph TD
    subgraph "GEF Issue Areas"
        Core["GEF Core System"] --- Setup["Setup & Configuration"]
        Core --- CmdSys["Command System"]
        Core --- ArchLayer["Architecture Layer"]
        Core --- MemSys["Memory System"]
        
        Setup --- InstIssue["Installation Issues"]
        Setup --- CompIssue["Compatibility Issues"]
        Setup --- ConfIssue["Configuration Issues"]
        
        CmdSys --- MissingCmd["Missing Commands"]
        CmdSys --- CmdExec["Command Execution Errors"]
        
        ArchLayer --- ArchSupport["Architecture Support Issues"]
        ArchLayer --- ArmIssue["ARM-Specific Issues"]
        
        MemSys --- MemAccess["Memory Access Problems"]
        MemSys --- HeapAnalysis["Heap Analysis Errors"]
        MemSys --- PatternIssue["Pattern Analysis Issues"]
    end
```

Sources: [docs/faq.md:1-196]()

## Architecture-Specific Issues

### ARM Memory Corruption with `gdb_exception_RETURN_MASK_ERROR`

**Issue**: On ARM platforms, GDB crashes with `gdb_exception_RETURN_MASK_ERROR` when using GEF.

**Solution**: This is a bug in specific versions of GDB packaged with some ARM distributions (e.g., Raspbian/Kali), not a GEF issue. The recommended solution is to compile GDB from source with a newer version (8.1+).

**Note**: Do not file this as a GEF issue as it's related to GDB itself.

Sources: [docs/faq.md:142-172]()

## Advanced Troubleshooting

### Enabling Debug Mode

When experiencing issues that are difficult to diagnose, enable GEF's debug mode:

```
gef➤ gef config gef.debug 1
```

This will provide more detailed error information when issues occur, including:
- Python exception tracebacks
- Error locations
- Variable values

This information is essential when reporting bugs to the GEF developers.

Sources: [docs/faq.md:102-126]()

### Debugging Container Processes

**Issue**: Need to debug a process running in a container.

**Solution**:
1. Find the process ID on the host: `docker top <container ID> -o pid | awk '!/PID/' | xargs -I'{}' pstree -psa {}`
2. Attach GDB to the process: `gdb --pid=$PID` (may require sudo)
3. For better results, consider:
   - Installing GDB and GEF inside the container
   - Using the official GEF Docker image: `crazyhugsy/gef`

Sources: [docs/faq.md:184-195]()

## Frequently Asked Questions

### Why use GEF over PEDA?

While PEDA is a fantastic tool, GEF offers several advantages:
1. **Multi-architecture support**: GEF supports all architectures supported by GDB (x86, ARM, AARCH64, MIPS, PowerPC, SPARC), whereas PEDA is primarily designed for Intel architectures.
2. **Active development**: GEF is actively maintained with regular updates and new features.
3. **Modern features**: GEF includes features that don't exist in PEDA.

Sources: [docs/faq.md:3-14]()

### Can I use GEF with other GDB plugins?

**Yes!** GEF can be used alongside other GDB plugins. Recommended complementary plugins include:
- [!exploitable](https://github.com/jfoote/exploitable/)
- [Voltron](https://github.com/snare/voltron)

Sources: [docs/faq.md:80-91]()

### How do I report a bug in GEF?

1. Enable debug mode: `gef config gef.debug 1`
2. Reproduce the issue to collect detailed error information
3. Open an issue on [GitHub](https://github.com/hugsy/gef/issues):
   - Provide a thorough description of the bug
   - Include the error output with debug mode enabled
   - Share steps to reproduce the issue

Sources: [docs/faq.md:102-126]()

### Where can I get help if my issue isn't listed here?

1. **Join the Discord channel**: [GDB-GEF Discord](https://discord.gg/HCS8Hg7) is the primary support channel.
2. **Check GitHub Issues**: Search existing [issues](https://github.com/hugsy/gef/issues) for similar problems.
3. **Create a new issue**: If all else fails, create a detailed issue report on GitHub.

Sources: [docs/faq.md:174-182]()

## Getting the Latest GEF Version

Since GEF is constantly improving, upgrading to the latest version can often resolve issues:

```bash
# Update GEF
wget -O ~/.gdbinit-gef.py -q https://gef.blah.cat/dev
echo source ~/.gdbinit-gef.py >> ~/.gdbinit
```

For older GDB versions (< 10.0), you can use `gef-legacy`:

```bash
# For older GDB versions
wget -O ~/.gdbinit-gef.py -q https://gef.blah.cat/legacy
echo source ~/.gdbinit-gef.py >> ~/.gdbinit
```

Some pre-compiled static binaries for recent GDB and GDBServer can be downloaded from the [`gdb-static`](https://github.com/hugsy/gdb-static) repository.

Sources: [docs/faq.md:16-35]()