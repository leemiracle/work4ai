<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 11 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [UniExtract.au3](UniExtract.au3)
- [todo.txt](todo.txt)

</details>



This guide addresses common issues users may encounter when using Universal Extractor 2 and provides solutions for resolving them. For information about installation and basic usage, see [Universal Extractor 2 Overview](#1).

## Understanding Error Handling in UniExtract2

When Universal Extractor encounters an issue, it uses a system of status codes to identify specific problems. These codes are crucial for diagnosing extraction issues.

### Error Status Codes System

```mermaid
flowchart TD
    A["terminate() Function"] --> B["STATUS Constants"]
    B --> C["File Issues"]
    B --> D["Process Issues"]
    B --> E["Output Issues"]
    
    C --> C1["STATUS_INVALIDFILE\n(Invalid File)"]
    C --> C2["STATUS_UNKNOWNEXT\n(Unknown Extension)"]
    C --> C3["STATUS_UNKNOWNEXE\n(Unknown Executable)"]
    C --> C4["STATUS_NOTPACKED\n(Not Packed)"]
    
    D --> D1["STATUS_TIMEOUT\n(Process Timeout)"]
    D --> D2["STATUS_MISSINGEXE\n(Missing Helper Binary)"]
    D --> D3["STATUS_NOTSUPPORTED\n(Format Not Supported)"]
    D --> D4["STATUS_PASSWORD\n(Password Required)"]
    
    E --> E1["STATUS_INVALIDDIR\n(Invalid Directory)"]
    E --> E2["STATUS_NOFREESPACE\n(No Free Space)"]
    E --> E3["STATUS_MOVEFAILED\n(Failed to Move Files)"]
    E --> E4["STATUS_MISSINGPART\n(Missing File Part)"]
```

Sources: [UniExtract.au3:106-110]()

### Recommended Troubleshooting Workflow

This diagram illustrates the systematic approach to diagnose and resolve extraction problems:

```mermaid
flowchart TD
    A["Issue Encountered"] --> B{"File Recognized?"}
    B -->|No| C["Use FileScan_Trid()\nand FileScan_ExeInfo()"]
    C --> D["Try Extraction with\nOverride (/type=arctype)"]
    B -->|Yes| E{"Extraction Failed?"}
    E -->|Yes| F{"Known Error?"}
    F -->|Yes| G["Apply Specific Solution\nBased on STATUS Code"]
    F -->|No| H["Submit Feedback via\nGUI_Feedback() Function"]
    E -->|No| I["Success!"]
```

Sources: [UniExtract.au3:375-463](), [UniExtract.au3:901-1001]()

## Common Issues and Solutions

### File Type Detection Problems

#### Unknown File Format

**Symptoms:**
- Error messages: "Unknown file type" or "Unknown executable"
- Status codes: `$STATUS_UNKNOWNEXT` or `$STATUS_UNKNOWNEXE`

**Solutions:**
1. Use scan mode to identify the file type:
   ```
   UniExtract.exe file.ext /scan
   ```

2. Override the file type detection:
   ```
   UniExtract.exe file.ext /type=arctype
   ```
   Where `arctype` is one of the extraction types defined in the `$aExtractionTypes` array.

3. For executable files, specialized unpacking may be necessary:
   - UPX-packed executables are handled by the `unpack()` function with `$PACKER_UPX`
   - ASPack-packed executables use `$PACKER_ASPACK` with `AspackDie.exe`

**Technical Notes:**
- File type detection uses multiple methods in sequence: file extensions, TrID, Exeinfo PE, and PEiD
- The detection hierarchy is managed by the `StartExtraction()` function

Sources: [UniExtract.au3:375-463](), [UniExtract.au3:901-1001]()

#### TrID Detection Fails from UNC Path

**Symptoms:**
- File type detection fails when running from a network path (\\server\share)

**Solution:**
- Copy the file to a local drive before extraction
- Use the `/type` parameter to specify the file type manually

Sources: [todo.txt:28]()

### Password-Protected Archives

**Symptoms:**
- Prompt for password during extraction
- Status code: `$STATUS_PASSWORD`

**Solutions:**
1. Enter the correct password when prompted
2. Create a password list file at the location defined by `$sPasswordFile`:
   ```
   %APPDATA%\Bioruebe\UniExtract\passwords.txt
   ```
   Format: One password per line

Sources: [UniExtract.au3:726]()

### Output Location Issues

#### Files Not Extracted to Expected Location

**Symptoms:**
- Files appear in unexpected locations
- Status code: `$STATUS_MOVEFAILED`

**Solutions:**
1. Check if the output directory has write permissions
2. Verify path doesn't contain special characters
3. Use the `/sub` parameter to extract to a subdirectory of the input file's location

**Technical Notes:**
- Output directory processing is handled by `ValidateOutputDirectory()`
- Special parameters `/sub` and `/last` modify output behavior

Sources: [UniExtract.au3:525-556]()

#### Extracting to Root Directories

**Symptoms:**
- When extracting to C:\ or another root directory, files appear in UniExtract's directory

**Solution:**
- Use a subdirectory as the output location (e.g., C:\extracted)
- Ensure you have write permissions for the destination

Sources: [todo.txt:25]()

#### Insufficient Disk Space

**Symptoms:**
- Extraction fails due to lack of space
- Status code: `$STATUS_NOFREESPACE`

**Solutions:**
1. Free up space on the destination drive
2. Choose a different output location with more space
3. Make sure the "Check free space" option (`$bOptCheckFreeSpace`) is enabled in preferences

Sources: [UniExtract.au3:145]()

#### Unicode Filename Issues

**Symptoms:**
- Files with non-ASCII characters aren't handled correctly
- Unicode files not moved to the output directory when using the `unpack()` function

**Solutions:**
1. Enable Unicode filename handling with `$checkUnicode = 1`
2. Avoid paths with Unicode characters for command-line operations
3. For Unicode files, the application can use either `$UNICODE_MOVE` or `$UNICODE_COPY` modes

Sources: [UniExtract.au3:100](), [todo.txt:26](), [UniExtract.au3:896-901]()

### Helper Binary Issues

#### Missing Helper Applications

**Symptoms:**
- Error indicating a missing extractor
- Status code: `$STATUS_MISSINGEXE`

**Solutions:**
1. When prompted about missing files, select "Yes" to download them
2. Check if any helper application is blocked by anti-virus software
3. The repair function will attempt to download required binaries

**Technical Notes:**
- Helper binaries are defined as constants in `UniExtract.au3`
- The application checks for their existence before attempting extraction

Sources: [UniExtract.au3:204-297]()

#### Helper Application Crashes

**Symptoms:**
- Error messages from specific extractors
- Incomplete extraction results

**Solutions:**
1. Check logs stored in `$logdir` for specific error messages
2. Try an alternative extraction method:
   ```
   UniExtract.exe file.ext /type=7z
   ```
   7-Zip can handle many archive formats as a fallback

**Known Issues:**
- is6cab extractor might crash with "... is not working anymore"
- lit extraction fails if output directory contains spaces
- Converting to ISO fails when ISO file already exists

Sources: [todo.txt:27-32](), [todo.txt:52-56]()

### Batch Processing Issues

**Symptoms:**
- Batch extraction stops in the middle of processing multiple files
- Status code: `$STATUS_BATCH`

**Solutions:**
1. Some extractors may request user input (like overwrite confirmations)
2. Extract files individually if batch processing fails
3. Ensure none of the files require passwords or other user interaction

**Technical Notes:**
- When multiple instances of UniExtract run, files are added to the batch queue
- This behavior is controlled by the `AddToBatch()` function and the Singleton check

Sources: [UniExtract.au3:367-369](), [todo.txt:54]()

### Installation and Update Issues

#### Update Problems

**Symptoms:**
- Updater fails to download or apply updates
- Program crashes after updating

**Solutions:**
1. Do not manually replace files in the program directory
2. Use the built-in updater through the `CheckUpdate()` function
3. If the updater fails, download the complete package from the official GitHub repository

**Technical Notes:**
- Updates are managed by `UniExtractUpdater.exe` or `UniExtractUpdater_NoAdmin.exe`
- The update URL is defined in `$sUpdateURL`
- Nightly builds are available by setting `$bOptNightlyUpdates = 1`

Sources: [UniExtract.au3:76-79](), [UniExtract.au3:89-90]()

#### Anti-virus and SmartScreen Warnings

**Symptoms:**
- Anti-virus software flags UniExtract components as malicious
- Windows SmartScreen shows "Windows protected your PC" message

**Solutions:**
1. These are false positives - UniExtract uses many specialized tools
2. Add Universal Extractor to your anti-virus software's exception list
3. For SmartScreen warnings, click "More info" then "Run anyway"

Sources: [README.md:30-36]()

#### Context Menu Integration Issues

**Symptoms:**
- Context menu entries don't appear or don't work correctly

**Solutions:**
1. Reinstall context menu entries from Edit → Context Menu Entries
2. Check registry permissions
3. For "all users" integration, run as administrator

**Technical Notes:**
- Context menu entries are defined in the `$CM_Shells` array
- Registry keys are defined in `$regcurrent` and `$regall` variables

Sources: [UniExtract.au3:301-302](), [UniExtract.au3:312-318]()

## Technical Reference

This table summarizes key troubleshooting components in the codebase:

| Component | Description | Code Location |
|-----------|-------------|--------------|
| Status Constants | Define error states for `terminate()` | [UniExtract.au3:106-110]() |
| FilenameParse() | Processes input file path | [UniExtract.au3:500-523]() |
| ValidateOutputDirectory() | Validates output paths | [UniExtract.au3:525-556]() |
| StartExtraction() | Main extraction workflow | [UniExtract.au3:375-463]() |
| FileScan_* Functions | File type detection methods | [UniExtract.au3:901-1093]() |
| Timeout Setting | Controls process timeout | [UniExtract.au3:744-747]() |
| MoveInputFileIfNecessary() | Handles Unicode filenames | Referenced in [UniExtract.au3:404]() |

## Reporting Bugs

If you encounter issues not covered in this guide:

1. Use the "Give feedback" option from the Help menu
2. Open an issue on the GitHub repository
3. Include detailed information:
   - File type (using scan mode results)
   - Exact error message
   - Steps to reproduce

The feedback system automatically collects diagnostic information including file type detection results, which helps in resolving the issue.

**Note:** When extraction fails, you'll be automatically prompted to send feedback (unless disabled in preferences with `$bOptAskForFeedback = 0`).

Sources: [README.md:97-102](), [UniExtract.au3:164]()