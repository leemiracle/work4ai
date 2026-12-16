<!-- source: DeepWiki mcp.deepwiki.com · repo ax/apk.sh · page 6 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apk.sh](apk.sh)

</details>



This document provides solutions to common issues encountered when using the apk.sh tool. It focuses on resolving errors related to dependencies, command execution, APK manipulation, and system configuration. For general information about using the tool, see [Overview](#1) and [Command Reference](#2).

## Common Error Patterns

Understanding common error patterns can help quickly identify and resolve issues with apk.sh. Most errors fall into specific categories, as shown in the diagram below:

```mermaid
flowchart TD
    A["Error Occurs"] --> B{"Error Category"}
    
    B --> C["Dependency Error"]
    B --> D["File Not Found"]
    B --> E["Command Execution Failure"]
    B --> F["APK Manipulation Error"]
    B --> G["Permission Issue"]
    
    C --> C1["Missing tool<br>(apktool, adb, etc.)"]
    D --> D1["Specified file<br>doesn't exist"]
    E --> E1["Command returned<br>non-zero exit code"]
    F --> F1["Decode/Build/Patch<br>operation failed"]
    G --> G1["Insufficient<br>privileges"]
    
    C1 --> H["Troubleshooting<br>Solution"]
    D1 --> H
    E1 --> H
    F1 --> H
    G1 --> H
```

Sources: [apk.sh:137-193](), [apk.sh:202-219]()

## Dependency-Related Issues

### Missing Dependencies

If you see errors related to missing tools, the script will typically try to install them automatically. However, if automatic installation fails, you may need to install them manually.

| Dependency | Error Symptom | Solution |
|------------|---------------|----------|
| apktool | "[!] No apktool found!" | Script will attempt to download it. If download fails, download manually from GitHub and place in `~/.apk.sh/` |
| apksigner | "[!] No apksigner found in path!" | Install Android SDK Build Tools |
| zipalign | "zipalign: command not found" | Install Android SDK Build Tools |
| adb | "adb: command not found" | Install Android SDK Platform Tools |
| unxz | "[>] No unxz found!" | Install xz-utils package (`apt install xz-utils` on Debian/Ubuntu) |
| unzip | "[>] No unzip found!" | Install unzip package (`apt install unzip` on Debian/Ubuntu) |

Sources: [apk.sh:137-193]()

### Failed Dependency Installation

If the automatic installation of dependencies fails, you might see the following error:

```
[!] <command> return errors!
[>] Bye!
```

**Solution:**

1. Check your internet connection
2. Check if you have write permission to `~/.apk.sh/` directory
3. Try manually installing the required component
4. For Android SDK tools, you can install them via Android Studio or the sdkmanager

Sources: [apk.sh:98-134]()

## Command-Specific Issues

### Pull Command Issues

```mermaid
flowchart TD
    A["Pull Command Error"] --> B{"Error Type"}
    
    B --> C["Package Not Found<br>'cant find package'"]
    B --> D["ADB Connection Error"]
    B --> E["Split APK Merge Failure"]
    
    C --> C1["Check package name<br>Check if app is installed"]
    D --> D1["Ensure device is connected<br>Ensure USB debugging is enabled<br>Run 'adb devices' to verify"]
    E --> E1["Manual extraction may be required<br>Check logs for specific merge error"]
    
    C1 --> F["Pull command<br>succeeds"]
    D1 --> F
    E1 --> F
```

Common errors:

1. **Package Not Found**: `[>] Sorry, cant find package <package_name>`
   - Verify the package name is correct
   - Ensure the app is installed on the connected device
   - Use `adb shell pm list packages | grep <keyword>` to find the correct package name

2. **Split APK Merge Issues**: Errors during the combining of split APKs
   - Look for specific errors in resource identifiers
   - Check if there's an issue with manifest modifications

Sources: [apk.sh:512-633]()

### Decode Command Issues

Common errors:

1. **APK Not Found**: `[!] File <file_name> not found!`
   - Check if the APK file exists in the current directory
   - Verify the APK filename is spelled correctly, including case

2. **Apktool Decode Errors**:
   - `brut.androlib.AndrolibException`: Often indicates issues with the APK structure
   - `java.io.IOException`: Could indicate permission issues or disk space problems
   - `brut.androlib.err.CantFind9PatchChunk`: Indicates issues with resource files

**Solutions for "already interned" apktool errors:**

Add the `--only-main-classes` flag when decoding:

```
./apk.sh decode <apkname.apk> --only-main-classes
```

Sources: [apk.sh:221-229](), [README.md:42-42]()

### Build Command Issues

Common errors:

1. **Directory Not Found**: `[!] File <directory_name> not found!`
   - Verify the directory exists and is spelled correctly

2. **Build Process Failures**:
   - `brut.androlib.AndrolibException: brut.common.BrutException: could not exec command`
   - `W: error: failed processing manifest`

**Solutions for manifest-related build errors:**

The script includes workarounds for common issues with manifests:

- Android attribute compatibility issues (e.g., `android:dataExtractionRules`)
- `android:extractNativeLibs` set to false (which can cause installation failures)

Sources: [apk.sh:231-248](), [apk.sh:668-677]()

### Patch Command Issues

```mermaid
flowchart TD
    A["Patch Command<br>Errors"] --> B{"Error Type"}
    
    B --> C["Architecture Error"]
    B --> D["Main Activity Not Found"]
    B --> E["Smali Patching Failure"]
    B --> F["Frida Gadget Download Failure"]
    
    C --> C1["Use supported arch:<br>arm, arm64, x86, x86_64"]
    D --> D1["APK structure issue<br>Try direct patching with --no-src"]
    E --> E1["Try --no-src for<br>direct bytecode patching"]
    F --> F1["Check internet connection<br>Download Frida gadget manually"]
    
    C1 --> G["Successful<br>Patching"]
    D1 --> G
    E1 --> G
    F1 --> G
```

Common errors:

1. **Missing Required Parameters**: `[!] Pass the --arch param with a supported arch`
   - Always provide the target architecture with `--arch` (arm, arm64, x86, x86_64)

2. **Unsupported Architecture**: `[!] Architecture not supported!`
   - Use one of the supported architectures: arm, arm64, x86, x86_64

3. **Main Activity Not Found**: `[>] $CLASS_PATH NOT FOUND!`
   - The script couldn't locate the main activity in the APK
   - Try using `--no-src` flag to use direct bytecode patching instead of smali modification

4. **DEX Patching Failure**: `[!] Can't find the dex with $MAIN_ACTIVITY! Sorry.`
   - The activity class couldn't be found in any DEX file
   - Verify the APK structure or try without the `--no-src` flag

Sources: [apk.sh:276-509](), [apk.sh:737-806]()

## System and Configuration Issues

### File Permission Problems

If you encounter permission-related errors:

1. Check permissions on the APK files you're manipulating
2. Ensure you have write permissions to the current directory
3. Check permissions for the `~/.apk.sh/` directory where dependencies are stored

### Java-Related Issues

Since apk.sh uses Java-based tools (apktool, DEXPatch), Java issues may occur:

1. **Java Not Found**: Ensure Java is installed (`java -version`)
2. **Java Version Compatibility**: Some tools may require specific Java versions
3. **Java Memory Issues**: For large APKs, you might need to increase Java memory allocation

## Advanced Troubleshooting

### Split APK Issues

Complex errors can occur when dealing with app bundles/split APKs:

1. **Resource Merging Problems**: Issues combining resources from different split APKs
   - Check the logs for specific resource conflicts
   - The script attempts to fix resource IDs with `APKTOOL_DUMMY_` prefixes

2. **Manifest Merging Issues**: Problems combining manifest entries
   - The script tries to disable APK splitting in the manifest
   - Manual modifications might be needed in complex cases

Sources: [apk.sh:524-626]()

### Signing Issues

If you encounter APK signing errors:

1. **Keystore Problems**: `keytool error: java.io.FileNotFoundException`
   - The script tries to create a keystore automatically if one doesn't exist
   - If automatic creation fails, you may need to manually create a keystore

2. **Zipalign Errors**: Issues with the alignment of the APK
   - Make sure zipalign is properly installed
   - Try running the alignment manually: `zipalign -p 4 <input.apk> <output.apk>`

Sources: [apk.sh:250-273]()

## Logs and Debugging

For deeper troubleshooting, examine these important log sources:

1. **Script Output**: The main output of apk.sh contains valuable error information
2. **Apktool Logs**: For more detailed apktool errors
3. **Java Exceptions**: Stack traces from Java tools provide detailed error context

## Common Error Remediation Strategies

Here's a general approach for troubleshooting apk.sh issues:

```mermaid
flowchart TD
    A["Error occurs<br>with apk.sh"] --> B["Check error message<br>for specific clues"]
    
    B --> C["Is it a<br>dependency issue?"]
    C -->|"Yes"| D["Install missing<br>dependencies"]
    C -->|"No"| E["Is it a<br>file issue?"]
    
    E -->|"Yes"| F["Check file existence<br>and permissions"]
    E -->|"No"| G["Is it a<br>command-specific error?"]
    
    G -->|"Yes"| H["Check command-specific<br>troubleshooting section"]
    G -->|"No"| I["Try command with<br>--no-src or --no-res flags"]
    
    D --> J["Retry<br>operation"]
    F --> J
    H --> J
    I --> J
    
    J --> K["Did error<br>resolve?"]
    K -->|"Yes"| L["Success!"]
    K -->|"No"| M["Try direct execution<br>of underlying tools<br>(apktool, etc.)"]
    
    M --> N["Identify specific<br>error from tool output"]
    N --> O["Search online for<br>specific error solutions"]
    O --> J
```

Sources: [apk.sh:43-57](), [apk.sh:202-209]()

## Environment-Specific Issues

### Linux-Specific Issues

1. **32-bit vs 64-bit**: Some Android tools have different behaviors on 32-bit vs 64-bit Linux
2. **Distribution Differences**: Package names and installation methods may vary between distributions

### macOS-Specific Issues

1. **Command Line Tools**: Ensure XCode command line tools are installed
2. **GNU vs BSD Commands**: Some bash commands might behave differently on macOS

### Windows-Specific Issues (WSL)

1. **Path Issues**: Windows paths vs Unix paths can cause problems in WSL
2. **ADB Connection**: Device connection through WSL might require additional configuration

## Conclusion

Most issues with apk.sh can be resolved by ensuring dependencies are correctly installed, files exist in the expected locations, and using the appropriate command flags for complex APKs.

For issues not covered in this guide, you can:

1. Examine the script output for specific error messages
2. Check the output of underlying tools (apktool, dexpatch, etc.)
3. Try running individual components manually to isolate the issue

If you continue to encounter problems, consider filing an issue on the [GitHub repository](https://github.com/ax/apk.sh) with detailed information about the error and your environment.