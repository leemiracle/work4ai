<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 9 Troubleshooting and FAQ · fetched 2026-11-16 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [NoribenSandbox.py](NoribenSandbox.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



This page provides troubleshooting guidance for common issues encountered when using Noriben, including error codes, configuration problems, VM integration issues, and debugging techniques. It covers both manual analysis with [Noriben.py](#3) and automated sandbox operations with [NoribenSandbox.py](#5.1).

For information about configuring Noriben settings, see [Configuration System](#4). For VM lifecycle management details, see [VM Lifecycle Management](#5.2).

---

## Error Code Reference

Noriben uses a standardized error code system defined in `noriben_errors` dictionaries. Understanding these codes is essential for diagnosing execution failures.

### Error Code Table

| Code | Error Message | Component | Common Causes |
|------|---------------|-----------|---------------|
| 0 | Successful execution | Both | No error occurred |
| 1 | PML file was not found | Noriben.py | Procmon didn't create output file, destructive malware deleted it |
| 2 | Unable to find procmon.exe | Noriben.py | Procmon not in PATH or configured path |
| 3 | Unable to create output directory | Noriben.py | Insufficient permissions, invalid path |
| 4 | Windows refusing execution based upon permissions | Noriben.py | Running without admin rights, UAC blocking |
| 5 | Could not create CSV | Noriben.py | Procmon conversion failed, disk full |
| 6 | Could not find malware file | Noriben.py | Invalid file path specified |
| 7 | Error converting PML to CSV | Noriben.py | Corrupted PML file, Procmon process failed |
| 8 | Error creating PML | Noriben.py | Procmon failed to launch or write backing file |
| 9 | Unknown error | Both | Unhandled exception occurred |
| 10 | Invalid arguments given | Noriben.py | Incorrect command-line syntax |
| 11 | Missing Python module | Both | Required dependency not installed |
| 12 | Error in host module configuration | Both | Malformed Noriben.config file |
| 13 | Required file not found | NoribenSandbox.py | Missing VMX, malware file, or other required file |
| 14 | Configuration issue | Both | Invalid configuration values |
| 50 | General error | Both | Catch-all for unexpected errors |

**Error Code Lookup Flow**

```mermaid
flowchart TD
    ERROR["Error Occurs"] --> CHECK{"Check Return Code"}
    CHECK --> CODE0["Code 0"] --> SUCCESS["Execution Successful"]
    CHECK --> CODE1_8["Codes 1-8"] --> PROCMON_ISSUE["Procmon-Related Issue"]
    CHECK --> CODE9_14["Codes 9-14"] --> CONFIG_ISSUE["Configuration/Setup Issue"]
    CHECK --> CODE50["Code 50"] --> GENERAL["General Exception"]
    
    PROCMON_ISSUE --> PROC_CHECK{"Check Procmon"}
    PROC_CHECK --> PROC_EXISTS["Verify procmon.exe path"]
    PROC_CHECK --> PROC_PERMS["Check admin permissions"]
    PROC_CHECK --> PROC_FILES["Verify PML/CSV files"]
    
    CONFIG_ISSUE --> CONF_CHECK{"Check Configuration"}
    CONF_CHECK --> CONF_FILE["Validate Noriben.config syntax"]
    CONF_CHECK --> CONF_DEPS["Verify Python dependencies"]
    CONF_CHECK --> CONF_PATHS["Check file paths"]
    
    GENERAL --> DEBUG["Enable debug mode<br/>Review logs"]
```

**Sources:** [Noriben.py:191-222](), [NoribenSandbox.py:46-83]()

---

## Common Issues by Category

### Configuration Issues

#### Missing or Invalid Noriben.config

**Symptom:** Error code 12, exception when starting

**Diagnosis:**
- [Noriben.py:225-271]() parses configuration using `configparser`
- Syntax errors in INI format cause `MissingSectionHeaderError` at [Noriben.py:264-266]()

**Solution:**
1. Verify file exists in script directory or specified path
2. Check for proper `[Noriben]` and `[Filters]` section headers
3. Ensure no missing `=` signs in key-value pairs
4. Validate UTF-8 encoding (required at [Noriben.py:241]())

**Example Valid Configuration Structure:**
```
[Noriben]
procmon = Procmon.exe
timeout_seconds = 30
debug = False

[Filters]
global_approvelist = explorer.exe,chrome.exe
```

#### Python Module Dependencies

**Symptom:** Error code 11, ImportError messages

**Missing Module Matrix:**

| Module | Import Location | Required For | Optional |
|--------|----------------|--------------|----------|
| `configparser` | [Noriben.py:161-164]() | Configuration parsing | No |
| `yara` | [Noriben.py:144-149]() | YARA signature scanning | Yes |
| `requests` | [Noriben.py:152-158]() | VirusTotal integration | Yes |
| `magic` | [NoribenSandbox.py:43]() | File type detection | No (sandbox) |
| `pyautogui` | [Noriben.py:285-287]() | Human emulation | Yes |

**Solution:**
```bash
# Core dependencies
pip install configparser

# Optional dependencies
pip install yara-python requests python-magic pyautogui
```

**Sources:** [Noriben.py:143-165](), [NoribenSandbox.py:43]()

---

### Procmon Integration Issues

#### Procmon Not Found (Error Code 2)

**Symptom:** Script terminates immediately with "Unable to find procmon.exe"

**Diagnosis Flow:**

```mermaid
flowchart TD
    START["check_procmon() called"] --> CONFIG["Read config['procmon']"]
    CONFIG --> CHECK1["file_exists(procmon_exe)"]
    
    CHECK1 -->|Yes| FOUND["Return path"]
    CHECK1 -->|No| CHECK2["Search PATH environment"]
    
    CHECK2 -->|Found| FOUND
    CHECK2 -->|Not Found| CHECK3["Search script_cwd"]
    
    CHECK3 -->|Found| FOUND
    CHECK3 -->|Not Found| ERROR["Return empty string"]
    
    ERROR --> TERMINATE["terminate_self(2)"]
```

**Solution:**
1. Verify Procmon executable exists at configured path
2. Check `procmon` setting in Noriben.config
3. Place Procmon.exe in script directory
4. Ensure using correct architecture (Procmon.exe vs Procmon64.exe)

**Sources:** [Noriben.py:679-701]()

#### PML File Not Created (Error Code 8)

**Symptom:** Procmon appears to run but no PML file generated

**Common Causes:**
- Insufficient disk space
- Anti-malware blocking Procmon driver installation
- Corrupted Procmon installation
- Running in incompatible Windows environment (e.g., Windows PE)

**Debug Commands:**

At [Noriben.py:819-823](), Procmon is launched with:
```
procmon.exe /BackingFile "path\to.pml" /Quiet /Minimized [/LoadConfig "filter.pmc"]
```

**Troubleshooting Steps:**
1. Run Procmon manually to verify driver installation
2. Check Event Viewer for driver loading errors
3. Ensure running with Administrator privileges
4. Verify backing file path is writable

#### PML to CSV Conversion Fails (Error Code 7)

**Symptom:** PML file exists but CSV conversion fails

**Process:** [Noriben.py:774-803]() executes:
```
procmon.exe /OpenLog "file.pml" /SaveApplyFilter /saveas "file.csv"
```

**Common Issues:**
- PML file corrupted by destructive malware
- Procmon process timeout (handled at [Noriben.py:844-847]())
- Insufficient memory for large PML files
- Disk space exhausted during conversion

**Solution:**
1. Try opening PML manually in Procmon GUI
2. Increase timeout if large file (default 600 seconds at [Noriben.py:844]())
3. Check available disk space
4. Re-run analysis with shorter timeout to reduce PML size

**Sources:** [Noriben.py:774-848]()

---

### VM Automation Issues

#### VM Snapshot Not Found

**Symptom:** Error during revert operation, "Possible unknown snapshot"

**Affected Code:** [NoribenSandbox.py:203-230]()

**Hypervisor-Specific Handling:**

```mermaid
flowchart LR
    subgraph VMware
        VMW_REVERT["vmrun -T ws revertToSnapshot"] --> VMW_CHECK{"Return Code"}
        VMW_CHECK -->|0| VMW_SUCCESS["Snapshot Found"]
        VMW_CHECK -->|Non-zero| VMW_ERROR["Invalid Snapshot Name"]
    end
    
    subgraph VirtualBox
        VBOX_POWEROFF["VBoxManage controlvm poweroff"] --> VBOX_RESTORE["VBoxManage snapshot restore"]
        VBOX_RESTORE --> VBOX_CHECK{"Return Code"}
        VBOX_CHECK -->|0| VBOX_SUCCESS["Snapshot Found"]
        VBOX_CHECK -->|1| VBOX_NORMAL["VM Not Running<br/>(Normal)"]
        VBOX_CHECK -->|Other| VBOX_ERROR["Invalid Snapshot"]
    end
```

**Solution:**
1. List available snapshots:
   - VMware: `vmrun listSnapshots vm.vmx`
   - VirtualBox: `VBoxManage snapshot {UUID} list`
2. Update `vm_snapshot` in Noriben.config with exact name
3. Note: VirtualBox requires UUID instead of VM name
4. Snapshot names with spaces must be quoted in config

#### File Copy Operations Fail

**Symptom:** Errors when copying malware or retrieving reports

**VMware Copy Command:** [NoribenSandbox.py:249-263]()
```
vmrun -gu USER -gp PASS copyFileFromHostToGuest vmx.vmx "source" "dest"
```

**VirtualBox Copy Command:** [NoribenSandbox.py:254-257]()
```
VBoxManage guestcontrol UUID copyto --username USER --password PASS "source" "dest"
```

**Common Issues:**

| Issue | Diagnosis | Solution |
|-------|-----------|----------|
| Guest not fully booted | VM startup incomplete | Add sleep delay after VM start |
| VMware Tools not installed | Guest integration unavailable | Install/update VMware Tools |
| VirtualBox Guest Additions not installed | Guest control unavailable | Install Guest Additions |
| Incorrect credentials | Authentication failed | Verify `vm_user` and `vm_pass` in config |
| Path with spaces | Command parsing error | Ensure paths quoted in config |
| Windows network profile | Network location awareness blocks | Set network to Private |

**Debugging Path Issues:**

At [NoribenSandbox.py:180-199](), paths are constructed as:
```python
guest_noriben_path = os.path.expanduser(config['guest_noriben_path'].format(config['vm_user']))
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
```

Verify path resolution with `--debug` flag.

**Sources:** [NoribenSandbox.py:203-263](), [NoribenSandbox.py:279-333]()

#### Guest VM Execution Fails

**Symptom:** VM powers on but Noriben doesn't execute

**Execution Command Structure:** [NoribenSandbox.py:359-383]()

**VMware:**
```
vmrun -T ws -gu USER -gp PASS runProgramInGuest vmx -activeWindow -interactive "python.exe" "Noriben.py" -t 300 --headless --output "C:\path"
```

**VirtualBox:**
```
VBoxManage guestcontrol UUID start --username USER --password USER --exe "python.exe" -- "Noriben.py" -t 300 --headless --output "C:\path"
```

**Troubleshooting Decision Tree:**

```mermaid
flowchart TD
    FAIL["Guest Execution Fails"] --> CHECK_VM{"VM Booted?"}
    
    CHECK_VM -->|No| BOOT["Increase wait time<br/>after VM start"]
    CHECK_VM -->|Yes| CHECK_PYTHON{"Python installed?"}
    
    CHECK_PYTHON -->|No| INSTALL_PY["Install Python in guest<br/>Update guest_python_path"]
    CHECK_PYTHON -->|Yes| CHECK_NORIBEN{"Noriben.py exists?"}
    
    CHECK_NORIBEN -->|No| COPY["Use --update flag<br/>or copy manually"]
    CHECK_NORIBEN -->|Yes| CHECK_PERMS{"Admin permissions?"}
    
    CHECK_PERMS -->|No| FIX_PERMS["Disable UAC<br/>or run as admin"]
    CHECK_PERMS -->|Yes| CHECK_PROCMON{"Procmon installed?"}
    
    CHECK_PROCMON -->|No| INSTALL_PM["Copy Procmon to guest"]
    CHECK_PROCMON -->|Yes| CHECK_NETWORK{"Network access needed?"}
    
    CHECK_NETWORK -->|Yes| FIX_NET["Check firewall<br/>Verify network adapter"]
    CHECK_NETWORK -->|No| DEBUG["Enable debug mode<br/>Check guest logs"]
```

**Sources:** [NoribenSandbox.py:359-389]()

---

### External Service Integration Issues

#### VirusTotal API Failures

**Symptom:** VT queries fail or timeout

**Integration Code:** [Noriben.py:460-557]()

**Rate Limiting Handling:**

At [Noriben.py:514-517](), HTTP 204 responses trigger:
```python
if http_response.status_code == 204:
    print('[!] VirusTotal Rate Limit Exceeded. Sleeping for 60 seconds.')
    time.sleep(60)
    return virustotal_query_hash(hashval, path)  # Retry
```

**Common Issues:**

| Status Code | Meaning | Handled At | Solution |
|-------------|---------|------------|----------|
| 204 | Rate limit exceeded | [Noriben.py:514-517]() | Automatic retry after 60s |
| 404 | File not found | [Noriben.py:519-525]() | Automatic upload attempted |
| 200 | Success | [Noriben.py:527-553]() | Parse response |
| Connection error | Network failure | [Noriben.py:510-512]() | Returns empty string |

**VT Queuing:** When `response_code == -2` (queued for analysis), [Noriben.py:533-536]() waits 30 seconds and retries.

**Disabling VT:**
- Remove `virustotal_api_key` from Noriben.config
- Set `use_virustotal = False` (determined at [Noriben.py:169]())

**Sources:** [Noriben.py:434-557]()

#### YARA Rule Errors

**Symptom:** "Syntax Error found in YARA file" messages

**Rule Loading Process:**

```mermaid
flowchart TD
    START["yara_import_rules(path)"] --> LIST["List .yar files in folder"]
    LIST --> CHECK["yara_rule_check(yara_files)"]
    
    CHECK --> COMPILE{"For each rule:<br/>yara.compile(filepath)"}
    COMPILE -->|Success| VALID["Add to valid_rules"]
    COMPILE -->|SyntaxError| LOG["log_debug() error<br/>Skip file"]
    
    VALID --> COMPILE_ALL["yara.compile(filepaths)"]
    LOG --> COMPILE_ALL
    
    COMPILE_ALL -->|Success| RULES["Return rules object"]
    COMPILE_ALL -->|Error| DISABLE["Disable YARA scanning"]
```

**Error Handling:** [Noriben.py:560-612]()
- Individual file syntax errors are caught and logged
- Script continues with remaining valid rules
- All syntax errors disable YARA entirely

**Common YARA Issues:**
- Incompatible YARA rule version
- Missing module dependencies in rules
- Invalid regular expressions
- Encoding issues in rule files

**Solution:**
1. Test rules with `yara-python` directly
2. Update to compatible YARA version
3. Remove or fix offending rule file
4. Check YARA module availability

**File Scanning:** [Noriben.py:615-640]() scans on `CreateFile` events

**Sources:** [Noriben.py:560-640]()

---

## Debugging Techniques

### Debug Mode

**Enabling Debug Output:**

| Method | Syntax | Scope |
|--------|--------|-------|
| Noriben.config | `debug = True` | Persistent |
| Command line | `--debug` or `-d` | Single run |
| NoribenSandbox | `--debug` or `-d` | Host operations |

**Debug Logging System:**

```mermaid
flowchart TD
    LOG_CALL["log_debug(msg, override)"] --> CHECK_DEBUG{"config['debug']<br/>or override?"}
    
    CHECK_DEBUG -->|No| SKIP["Skip logging"]
    CHECK_DEBUG -->|Yes| CHECK_FILE{"debug_file set?"}
    
    CHECK_FILE -->|No| BUFFER["Append to<br/>debug_messages[]"]
    CHECK_FILE -->|Yes| CHECK_BUFFER{"debug_messages<br/>has items?"}
    
    CHECK_BUFFER -->|Yes| INIT["Initialize logging.basicConfig"]
    INIT --> WRITE_BUFFER["Write buffered messages"]
    WRITE_BUFFER --> CLEAR["Clear debug_messages"]
    CLEAR --> WRITE_MSG["logging.debug(msg)"]
    
    CHECK_BUFFER -->|No| WRITE_MSG
```

**Debug Output Locations:**
- Standard output (console)
- Debug log file: `Noriben_<timestamp>_debug.txt` at [Noriben.py:1147-1150]()
- VT dump file: `Noriben_<timestamp>.vt.json` at [Noriben.py:1139-1144]()

**Sources:** [Noriben.py:321-354](), [Noriben.py:1139-1150]()

### Troubleshoot Mode

**Purpose:** Pause execution on exit to view error messages before window closes

**Enabling:** [Noriben.py:58-59]()
```python
# --troubleshoot option to pause the program upon exit
```

**Functionality:** [Noriben.py:315-318]()
```python
if config['troubleshoot']:
    errormsg = '[*] Configured to pause for troubleshooting. Press enter to close Noriben.'
    input(errormsg)
sys.exit(error)
```

**Use Cases:**
- Running from batch files or shortcuts
- Automated execution where console window closes immediately
- Capturing error messages before termination

### Re-analyzing Existing Data

**Symptom:** Need to adjust filters or test new YARA rules without re-executing malware

**CSV Re-analysis:** [Noriben.py:1174-1175]()
```bash
python Noriben.py --csv existing_file.csv
```

**PML Re-analysis:** [Noriben.py:1176-1177]()
```bash
python Noriben.py --pml existing_file.pml
```

**Process Flow:**

```mermaid
flowchart LR
    PML["Existing PML File"] --> CONVERT["process_pml_to_csv()"]
    CONVERT --> CSV["CSV File"]
    
    CSV --> PARSE["parse_csv()"]
    CSV_DIRECT["Existing CSV File"] --> PARSE
    
    PARSE --> FILTER["Apply Current Filters"]
    FILTER --> ENRICH["YARA + VT Enrichment"]
    ENRICH --> REPORT["Generate Reports"]
```

**Benefits:**
- Test filter modifications without malware execution
- Add YARA rules to existing analysis
- Update VirusTotal results for files that were queued
- Generate reports with different output options

**Sources:** [Noriben.py:1174-1177](), [Noriben.py:1241-1270]()

### Manual Intervention with --dontrun

**Purpose:** Stage VM and files without executing malware

**NoribenSandbox Usage:** [NoribenSandbox.py:604-605]()
```bash
python NoribenSandbox.py --file malware.exe -x
```

**Behavior:** [NoribenSandbox.py:183-189]()
- Copies malware to guest
- Launches Noriben without `--cmd` parameter
- Noriben monitors but doesn't execute anything
- Analyst can manually run malware with debugger attached

**Even More Control - --dontrunanything:** [NoribenSandbox.py:606-607]()
```bash
python NoribenSandbox.py --file malware.exe -xx
```

At [NoribenSandbox.py:337-339](), this stops execution before Noriben runs, allowing complete manual control.

**Sources:** [NoribenSandbox.py:183-189](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:604-607]()

---

## Platform-Specific Issues

### Windows-Specific

#### UAC and Permissions (Error Code 4)

**Symptom:** "Windows is refusing execution based upon permissions"

**Procmon Requirement:** Must run with Administrator privileges to load kernel driver

**Solutions:**
1. Run PowerShell/CMD as Administrator
2. Disable UAC (requires reboot)
3. Configure script to auto-elevate (not recommended for security)

#### Path with Spaces Issues

**Affected Operations:**
- Procmon command-line invocation
- File path parsing in CSV
- VMware/VirtualBox command construction

**Handling:** Paths are quoted at:
- [Noriben.py:793](): `'"{}" /OpenLog "{}"'`
- [NoribenSandbox.py:251](): `'"{}" -gu {} -gp {} copyFileFromHostToGuest'`

### macOS Host Issues

**NoribenSandbox.sh:** [NoribenSandbox.sh]() provides shell-based automation for macOS

**Common Issues:**
- VMware Fusion path differences from Workstation
- `vmrun` location not in PATH
- Case-sensitive filesystem affecting path resolution
- Permission issues with copied files

**VMware Fusion vmrun Location:**
```
/Applications/VMware Fusion.app/Contents/Library/vmrun
```

### Linux Host Issues

**Python Version:** Requires Python 3 (checked at [Noriben.py:1169-1171]())

**VMware Workstation Linux:**
- `vmrun` typically in `/usr/bin/vmrun` or `/usr/local/bin/vmrun`
- May require `vmware-vix` package installation

**VirtualBox Linux:**
- `VBoxManage` in `/usr/bin/VBoxManage`
- Guest Additions version must match host VirtualBox version

---

## Frequently Asked Questions

### Configuration and Setup

**Q: Where should I place Noriben.config?**

A: The configuration file is searched in order:
1. Path specified by `--config` argument
2. Script directory (same folder as Noriben.py)
3. Current working directory

Verified at [Noriben.py:1178-1187]() and [NoribenSandbox.py:632-642]()

**Q: Can I use Noriben without a configuration file?**

A: No. Since version 2.0, Noriben.config is required. The script will terminate with error code 12 if not found.

**Q: Do I need a VirusTotal API key?**

A: No. VirusTotal integration is optional. If `virustotal_api_key` is not set or `virustotal.api` file doesn't exist, VT queries are simply skipped.

**Q: How do I disable specific features?**

A: Set these in Noriben.config:
- YARA scanning: Leave `yara_folder` empty or set to non-existent path
- VirusTotal: Remove `virustotal_api_key`
- Path generalization: `generalize_paths = False`
- Debug output: `debug = False`

### Execution Issues

**Q: Why does Procmon capture too much noise?**

A: Two filtering stages exist:
1. **Capture-time filtering:** ProcmonConfiguration.pmc (see [Procmon Filter Configuration](#4.3))
2. **Post-processing filtering:** Approvelist in Noriben.config (see [Approvelist System](#4.2))

For cleaner output, customize both filter levels.

**Q: How long should timeout be?**

A: Depends on malware type:
- Simple droppers: 30-60 seconds
- Complex malware with C2: 300+ seconds (5 minutes)
- Ransomware: 60-120 seconds

Configured at `timeout_seconds` in Noriben.config or `-t` flag.

**Q: Can I interrupt execution early?**

A: Yes. Press Ctrl+C when running Noriben.py manually. In automated mode with `-t`, execution stops after timeout.

At [Noriben.py:1299-1305](), Ctrl+C is caught and Procmon is terminated gracefully.

**Q: What if malware deletes Noriben or Procmon during execution?**

A: Version 1.7.2+ includes protective checks:
- [Noriben.py:1312-1326]() verifies PML and PMC files still exist between timeout checks
- If files are deleted, analysis terminates with appropriate error
- Consider using VM snapshots to revert destructive changes

### VM Automation

**Q: Which hypervisor should I use?**

A: Both VMware and VirtualBox are supported:

| Feature | VMware | VirtualBox |
|---------|--------|------------|
| Maturity | More stable | Newer implementation |
| Snapshot handling | Direct revert | Requires poweroff first |
| Screenshot capture | Yes | No |
| Cross-platform | Windows, macOS, Linux | Windows, macOS, Linux |
| License | Commercial (Workstation/Fusion) | Open source |

Specify with `--vbox` flag or set `vm_hypervisor = vbox` in config.

**Q: Can I use snapshots with spaces in names?**

A: Yes. Ensure the name is quoted in the configuration file and command line. Fixed in version 1.2.1 at [NoribenSandbox.py:17-18]()

**Q: How do I automate multiple samples?**

A: Use `--dir` with optional `--recursive`:
```bash
python NoribenSandbox.py --dir /path/to/malware --recursive --skip
```

The `--skip` flag at [NoribenSandbox.py:746-748]() avoids re-running samples that already have `_NoribenReport.zip` files.

**Q: Why does --update fail to copy files?**

A: Common causes:
- `host_noriben_path` not set in config
- VMware Tools / Guest Additions not installed
- Incorrect guest path format
- Guest VM not fully booted

Debug at [NoribenSandbox.py:268-333]()

### Output and Analysis

**Q: Why are there no network events in the report?**

A: Possible reasons:
1. Malware didn't generate network traffic
2. Network adapter disabled in VM
3. Windows Firewall blocking connections
4. Procmon filter excluding network operations (check ProcmonConfiguration.pmc)
5. Network approvelist too aggressive

Network parsing at [Noriben.py:1025-1067]()

**Q: Can I modify reports after generation?**

A: Yes. Use `--csv` to re-process with updated:
- Approvelist filters
- YARA rules
- VirusTotal results (for previously queued files)
- Path generalization settings

**Q: What's the difference between TXT and CSV reports?**

A: Three output formats are generated:
- **TXT:** Human-readable, categorized by event type
- **CSV:** Machine-parsable, all events with timestamps
- **Timeline CSV:** Chronological view of all events

See [Report Formats](#6.1) for details.

**Q: How do I search across multiple reports?**

A: Use NoribenRead.py (see [NoribenRead.py](#7.1)):
```bash
python NoribenRead.py --dir /reports --txt "evil.exe"
```

### Performance and Limits

**Q: Why does conversion take so long?**

A: PML to CSV conversion time scales with capture duration:
- 1 minute capture: ~10-30 seconds conversion
- 5 minute capture: ~60-180 seconds conversion
- 10+ minute capture: Several minutes conversion

Timeout protection at [Noriben.py:844]() (default 600 seconds / 10 minutes)

**Q: What's the maximum file size for analysis?**

A: No hard limit, but practical constraints:
- Large PML files (>5GB) may cause memory issues during conversion
- CSV parsing loads line-by-line at [Noriben.py:874-875]() to handle large files
- VM disk space must accommodate PML, CSV, and ZIP outputs

**Q: Can I reduce output size?**

A: Yes:
1. Shorter timeout reduces capture volume
2. More aggressive approvelist filters
3. Use ProcmonConfiguration.pmc to filter at capture time
4. Disable YARA/VT to reduce report metadata

**Q: How many samples can I process in batch mode?**

A: Limited by:
- Disk space for reports
- Time constraints (each sample takes `timeout_seconds` + overhead)
- Error tolerance: [NoribenSandbox.py:742-744]() stops after `error_tolerance` failures (default 5)

**Error Tolerance Mechanism:**

```mermaid
flowchart TD
    START["Process Sample"] --> EXECUTE["run_file()"]
    EXECUTE --> CHECK{"Return Code = 0?"}
    
    CHECK -->|Yes| NEXT["Process Next Sample"]
    CHECK -->|No| INCREMENT["error_count += 1"]
    
    INCREMENT --> THRESHOLD{"error_count >=<br/>error_tolerance?"}
    THRESHOLD -->|No| NEXT
    THRESHOLD -->|Yes| STOP["Exit with code 100"]
```

**Sources:** [NoribenSandbox.py:742-744]()

---

## Error Resolution Quick Reference

**Quick Diagnosis Table:**

| Symptom | Most Likely Cause | Check | Fix |
|---------|-------------------|-------|-----|
| Immediate exit with code 2 | Procmon not found | Path to procmon.exe | Install Procmon, update config |
| No PML file created | Permission denied | Admin rights | Run as Administrator |
| CSV conversion timeout | Large PML file | File size | Reduce timeout, increase conversion timeout |
| VM won't start | Snapshot not found | Snapshot name | List snapshots, update config |
| File copy fails | Guest tools missing | VMware Tools / GA | Install guest integration tools |
| No output files | Wrong output path | `output_folder` config | Create directory, fix path |
| Empty network section | Firewall blocking | Windows Firewall | Disable temporarily or add rules |
| YARA errors | Incompatible rules | YARA version | Update rules or disable YARA |
| VT rate limit | Too many queries | API tier | Wait or upgrade API key |
| Error code 12 | Bad config syntax | Noriben.config format | Validate INI syntax |

---

**Sources:** [Noriben.py:191-318](), [Noriben.py:679-848](), [Noriben.py:1156-1326](), [NoribenSandbox.py:46-125](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:576-765]()

---

