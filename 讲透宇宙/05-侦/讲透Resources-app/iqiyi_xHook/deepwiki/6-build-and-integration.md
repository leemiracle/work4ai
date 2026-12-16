<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 6 Build and Integration · fetched 2026-11-16 -->

# Build and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [xhookwrapper/build.gradle](xhookwrapper/build.gradle)
- [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](xhookwrapper/gradle/wrapper/gradle-wrapper.properties)
- [xhookwrapper/xhook/build.gradle](xhookwrapper/xhook/build.gradle)

</details>



This page documents how to build xHook from source and integrate it into Android projects. For information about using xHook's API after integration, refer to the [API Documentation](#4).

## Prerequisites

Before building xHook, you need the following development tools:

- Android SDK (API level 14 or higher)
- Android NDK
- Gradle 4.10.1 or compatible version
- Git (for cloning the repository)

Sources: [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](), [xhookwrapper/xhook/build.gradle:9-11]()

## Build Configuration

xHook is configured as an Android library with the following specifications:

| Configuration | Value |
|---------------|-------|
| Library Version | 1.2.0 |
| Compile SDK | 29 |
| Build Tools | 29.0.2 |
| Minimum SDK | 14 |
| Target SDK | 29 |
| Java Compatibility | 1.6 |

The native libraries are packaged from the `libs` directory in the source tree.

Sources: [xhookwrapper/xhook/build.gradle:4-16](), [xhookwrapper/xhook/build.gradle:27-31]()

## Build Process

**Build Process Flow**

```mermaid
graph TD
    A["Clone Repository"] --> B["Navigate to xhookwrapper"]
    B --> C["Run ./gradlew :xhook:build"]
    C --> D["Generate xhook-release.aar"]
    
    subgraph "Build Process Steps"
        C --> E["Compile Java (sourceCompatibility 1.6)"]
        C --> F["Include JNI libs from libs/ directory"]
        C --> G["Configure Android SDK (minSdk 14, targetSdk 29)"]
        E --> D
        F --> D
        G --> D
    end
    
    D --> H["AAR Ready for Integration"]
```

Sources: [xhookwrapper/xhook/build.gradle](), [xhookwrapper/build.gradle:3-16]()

### Building from Source

1. Clone the repository:
   ```
   git clone https://github.com/iqiyi/xHook.git
   ```

2. Navigate to the wrapper project:
   ```
   cd xHook/xhookwrapper
   ```

3. Build the library using Gradle:
   ```
   ./gradlew :xhook:build
   ```

4. The built AAR file will be located at:
   ```
   xhook/build/outputs/aar/xhook-release.aar
   ```

Sources: [xhookwrapper/build.gradle](), [xhookwrapper/xhook/build.gradle]()

## Integration Methods

**Integration Flow**

```mermaid
graph TD
    A["Choose Integration Method"] --> B["AAR Library"]
    A --> C["Maven (com.qiyi.xhook:xhook:1.2.0)"]
    A --> D["Source Module"]
    
    B --> E["Add xhook-release.aar to libs/"]
    E --> F["Add implementation(name:'xhook-release',ext:'aar')"]
    
    C --> G["Add implementation 'com.qiyi.xhook:xhook:1.2.0'"]
    
    D --> H["Include in settings.gradle"]
    H --> I["Add implementation project(':xhook')"]
    
    F --> J["Initialize in Application class"]
    G --> J
    I --> J
    
    J --> K["XHook.getInstance().init(context)"]
    K --> L["Register hooks with xhook_register()"]
    L --> M["XHook.getInstance().refresh(async)"]
```

Sources: [xhookwrapper/xhook/build.gradle:32-43]()

### Using the AAR Library

1. Copy the built AAR file to your project's `libs` directory
2. Ensure your app's `build.gradle` includes:
   ```gradle
   repositories {
       flatDir {
           dirs 'libs'
       }
   }
   
   dependencies {
       implementation(name: 'xhook-release', ext: 'aar')
   }
   ```

Sources: [xhookwrapper/xhook/build.gradle:46-48]()

### Using Maven

The xHook library is configured for Maven publication with artifact ID `xhook`, group ID `com.qiyi.xhook`, and version `1.2.0`:

```gradle
dependencies {
    implementation 'com.qiyi.xhook:xhook:1.2.0'
}
```

Sources: [xhookwrapper/xhook/build.gradle:32-43]()

### Including as a Module

1. Add the xHook source to your project
2. In your project's `settings.gradle`:
   ```gradle
   include ':app', ':xhook'
   project(':xhook').projectDir = new File('path/to/xhook/xhookwrapper/xhook')
   ```
3. In your app's `build.gradle`:
   ```gradle
   dependencies {
       implementation project(':xhook')
   }
   ```

Sources: [xhookwrapper/build.gradle:18-23]()

## Project Structure

When integrated, xHook exists as a library layer between your application and the target libraries you wish to hook. The diagram below illustrates how the different components interact.

**xHook Component Architecture**

```mermaid
graph TD
    subgraph "Android Application"
        AppCode["Application Code (MainActivity, etc.)"]
        JNICode["Application JNI Code"]
    end
    
    subgraph "xHook Library Components"
        XHookJava["XHookJava (Singleton Interface)"]
        NativeHandler["NativeHandler (JNI Bridge)"]
        
        subgraph "Native Implementation"
            xh_core["xh_core.c (xh_core_register, xh_core_refresh)"]
            xh_elf["xh_elf.c (xh_elf_init, xh_elf_hook)"]
            xh_util["xh_util.c (Memory & Protection Utils)"]
            xh_log["xh_log.c (Logging Functions)"]
        end
    end
    
    subgraph "Target Libraries"
        SysLibs["System Libraries (libc.so, etc.)"]
        ThirdPartyLibs["Third-party Libraries"]
        AppNativeLibs["App Native Libraries"]
    end
    
    AppCode --> XHookJava
    XHookJava --> NativeHandler
    NativeHandler --> xh_core
    xh_core --> xh_elf
    xh_core --> xh_util
    xh_core --> xh_log
    xh_elf --> xh_util
    xh_util --> xh_log
    xh_core --> SysLibs
    xh_core --> ThirdPartyLibs
    xh_core --> AppNativeLibs
    JNICode --> SysLibs
    JNICode --> ThirdPartyLibs
    JNICode --> AppNativeLibs
```

Sources: (Based on the architectural diagrams provided in the system overview)

## Basic Integration Example

After integrating the xHook library, initialize it in your application:

```java
public class MyApplication extends Application {
    @Override
    public void onCreate() {
        super.onCreate();
        // Initialize xHook
        XHook.getInstance().init(this);
        
        // Register hooks and refresh
        // ...
        
        // Refresh hooks (async or sync)
        XHook.getInstance().refresh(true); // true for async
    }
}
```

For details on registering hooks and using xHook features, refer to [API Documentation](#4).

## Troubleshooting

### Common Integration Issues

| Issue | Solution |
|-------|----------|
| Missing native libraries | Ensure AAR contains all required ABIs in the libs directory |
| Initialization errors | Check that XHook is initialized before registering hooks |
| Hook failures | Verify library paths and hook registration patterns |
| Development branching | For contributions, submit PRs to the `dev` branch, not `master` |

### Branch Management

When contributing to xHook, note the branch management practices:

1. `master` branch - latest (pre-)release branch used for tags
2. `dev` branch - stable development branch where all PRs should be submitted

Sources: [CONTRIBUTING.md:13-26]()

### Build Compatibility

If you encounter build issues, ensure your Gradle version is compatible with the project settings. The project uses Gradle 4.10.1 as specified in the wrapper properties.

Sources: [xhookwrapper/gradle/wrapper/gradle-wrapper.properties]()

---

