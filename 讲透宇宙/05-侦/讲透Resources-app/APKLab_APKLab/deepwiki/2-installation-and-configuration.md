<!-- source: DeepWiki mcp.deepwiki.com · repo APKLab/APKLab · page 2 Installation and Configuration · fetched 2026-11-16 -->

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [src/data/constants.ts](src/data/constants.ts)
- [src/tools/adb.ts](src/tools/adb.ts)

</details>



This document covers the installation process for the APKLab extension in VS Code and explains all available configuration options. For information about using the extension's features after installation, please refer to [APK Analysis Workflow](#5).

## Installation

APKLab can be installed through the VS Code Marketplace or Open VSX Registry. The extension requires certain system dependencies to function properly.

### Installing the Extension

You can install APKLab through either of these methods:

1. From VS Code:
   - Open the Extensions view (`Ctrl+Shift+X`)
   - Search for "APKLab"
   - Click "Install"

2. From the command line:
   ```bash
   code --install-extension Surendrajat.apklab
   ```

3. From [Open VSX Registry](https://open-vsx.org/extension/Surendrajat/apklab)

4. From [VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=Surendrajat.apklab)

### System Requirements

APKLab requires the following system dependencies:

| Dependency | Version | Required for | Verification |
|------------|---------|--------------|--------------|
| JDK | 8+ | All operations | Run `java -version` |
| quark-engine | >=21.01.6 | Malware analysis | Run `quark` |
| adb | Any | Installing APKs to devices | Run `adb devices` |
| Git | Any | Optional for repo initialization | Run `git --version` |

The extension will automatically download and configure other required tools like Apktool, Jadx, and uber-apk-signer if they are not already configured.

```mermaid
flowchart TD
    subgraph "Installation Process"
        install["Install APKLab Extension"]
        checkDeps["Check for Dependencies"]
        getMissing["Download Missing Tools"]
        configTools["Configure Tools"]
        readyToUse["Extension Ready to Use"]
        
        install --> checkDeps
        checkDeps -->|"Missing tools"| getMissing
        checkDeps -->|"All tools available"| readyToUse
        getMissing --> configTools
        configTools --> readyToUse
    end
    
    subgraph "Required System Dependencies"
        jdk["JDK 8+"]
        quark["quark-engine\n(optional)"]
        adb["adb"]
    end
    
    subgraph "Auto-Downloaded Tools"
        apktool["apktool.jar"]
        jadx["jadx"]
        signer["uber-apk-signer.jar"]
        apkmitm["apk-mitm"]
    end

    checkDeps -.-> jdk
    checkDeps -.-> quark
    checkDeps -.-> adb
    getMissing --> apktool
    getMissing --> jadx
    getMissing --> signer
    getMissing --> apkmitm
```

Sources: [package.json:9-11](), [README.md:64-75]()

## Configuration

APKLab provides several configuration options to customize its behavior. These can be accessed through VS Code's settings interface:

1. Open VS Code Settings: `File > Preferences > Settings`
2. Search for "APKLab" to see all available configuration options

### Tool Paths Configuration

By default, APKLab manages tool dependencies automatically. However, you can configure specific versions of tools by setting their paths manually:

| Setting | Description | Default | Example Value |
|---------|-------------|---------|---------------|
| `apklab.apktoolPath` | Full path to the apktool JAR file | Auto-downloaded | `/home/user/tools/apktool_2.6.1.jar` |
| `apklab.apkSignerPath` | Full path to the uber-apk-signer JAR file | Auto-downloaded | `/home/user/tools/uber-apk-signer-1.2.1.jar` |
| `apklab.jadxDirPath` | Full path to the jadx directory | Auto-downloaded | `/home/user/tools/jadx-1.4.1` |

### Keystore Configuration

To use your own keystore for signing APKs (instead of the default debug keys):

| Setting | Description | Example Value |
|---------|-------------|---------------|
| `apklab.keystorePath` | Path to your Java keystore (`.jks` or `.keystore`) | `/home/user/keys/release.keystore` |
| `apklab.keystorePassword` | Password for your keystore | `keystorePassword123` |
| `apklab.keyAlias` | Alias of the key in the keystore | `release_key` |
| `apklab.keyPassword` | Password for the specific key | `keyPassword123` |

### Additional Configuration Options

| Setting | Description | Default | 
|---------|-------------|---------|
| `apklab.initProjectDirAsGit` | Initialize project directory as Git repository | `false` |
| `apklab.updateTools` | Check for tool updates and show notifications | `true` |

```mermaid
flowchart LR
    subgraph "VS Code Settings"
        direction TB
        config["apklab.*\nConfiguration Options"]
        
        subgraph "Tool Path Settings"
            apktoolPath["apklab.apktoolPath"]
            apkSignerPath["apklab.apkSignerPath"]
            jadxDirPath["apklab.jadxDirPath"]
        end
        
        subgraph "Keystore Settings"
            keystorePath["apklab.keystorePath"]
            keystorePassword["apklab.keystorePassword"]
            keyAlias["apklab.keyAlias"]
            keyPassword["apklab.keyPassword"]
        end
        
        subgraph "Additional Settings"
            initGit["apklab.initProjectDirAsGit"]
            updateTools["apklab.updateTools"]
        end
        
        config --> apktoolPath
        config --> apkSignerPath
        config --> jadxDirPath
        config --> keystorePath
        config --> keystorePassword
        config --> keyAlias
        config --> keyPassword
        config --> initGit
        config --> updateTools
    end
    
    subgraph "Extension Operations"
        decodeAPK["Decode APK\n(Apktool)"]
        decompileJava["Decompile to Java\n(Jadx)"]
        signAPK["Sign APK\n(uber-apk-signer)"]
        initRepo["Initialize Git Repo"]
        updateDeps["Update Dependencies"]
    end
    
    apktoolPath --> decodeAPK
    jadxDirPath --> decompileJava
    apkSignerPath --> signAPK
    keystorePath --> signAPK
    keystorePassword --> signAPK
    keyAlias --> signAPK
    keyPassword --> signAPK
    initGit --> initRepo
    updateTools --> updateDeps
```

Sources: [package.json:170-218](), [README.md:110-148]()

### Data and Configuration Storage

APKLab stores its data and downloaded tools in the `.apklab` directory in the user's home folder:

```
~/.apklab/
  ├── config.json         # Local configuration cache
  ├── apktool.jar         # Downloaded apktool
  ├── uber-apk-signer.jar # Downloaded apk signer
  └── jadx/               # Downloaded jadx decompiler
```

The extension fetches tool update information from an online configuration source at `https://apklab.surendrajat.xyz/apklab_update_config.json`.

Sources: [src/data/constants.ts:23-31]()

## Initial Setup Validation

After installing the extension, you can verify that everything is set up correctly by:

1. Opening the Command Palette (`Ctrl+Shift+P`)
2. Running the command `APKLab: Open an APK`
3. Selecting an APK file to analyze

If any required tools are missing, APKLab will automatically download and configure them for you (provided that the essential system requirements like JDK are already installed).

## Troubleshooting

If you encounter issues with the extension, try these troubleshooting steps:

1. Verify that all system requirements are installed and accessible in your PATH
2. Check the APKLab output channel (View → Output → APKLab) for error messages
3. Try manually setting the tool paths in your VS Code settings if auto-download fails
4. Ensure your installed version of VS Code is 1.75.0 or newer

For persistent issues, check the [bug tracker](https://github.com/APKLab/APKLab/issues) or open a new issue.

Sources: [package.json:9-11](), [README.md:151-152]()

---

