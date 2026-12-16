<!-- source: DeepWiki mcp.deepwiki.com · repo chame1eon/jnitrace · page 5 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jnitrace/jnitrace.py](jnitrace/jnitrace.py)

</details>



This guide provides comprehensive instructions on how to effectively use JNITrace for monitoring Java Native Interface (JNI) calls in Android applications. JNITrace enables dynamic analysis of the communication between Java and native code, making it a valuable tool for Android application reverse engineering.

For information about the overall architecture and technical components, see [Architecture](#2).

## Installation

JNITrace can be easily installed using pip, the Python package manager:

```
pip install jnitrace
```

### Prerequisites

Before using JNITrace, ensure you have the following:

* An Android device or emulator (supporting arm, arm64, x86, or x64 architecture)
* Frida server installed and running on the Android device (version > 14)
* A host computer with Python 3 and pip installed (Linux, macOS, or Windows)

To start the Frida server on your Android device:

```
adb shell /data/local/tmp/frida-server
```

Sources: [README.md:13-66]()

## Basic Usage

JNITrace requires at minimum two parameters to run:

```
jnitrace -l <library_name> <package_name>
```

* `-l <library_name>`: Specifies the native library to trace
* `<package_name>`: The Android package name to trace

Example:
```
jnitrace -l libnative-lib.so com.example.myapplication
```

To trace all libraries in an application, use the wildcard:
```
jnitrace -l * com.example.myapplication
```

### Basic Usage Workflow

```mermaid
flowchart LR
    subgraph "Host Computer"
        A["jnitrace command"] --> B["Frida Client"]
    end
    
    subgraph "Android Device"
        B --> C["Frida Server"]
        C --> D["Target App Process"]
        
        subgraph "Inside App"
            D --> E["JNI Interception"]
            E <--> F["Native Libraries"]
            E <--> G["Java Code"]
        end
    end
    
    E --> B
    B --> A
```

Sources: [README.md:26-34](), [jnitrace/jnitrace.py:552-627]()

## Command-Line Options

JNITrace provides numerous options for customizing the tracing process:

### Connection Options
* `-R <host:port>`: Connect to a remote Frida server (default: 127.0.0.1:27042)
* `-m <spawn|attach>`: Injection method (default: spawn)

### Filtering Options
* `-l <library>`: Specify libraries to trace (can be used multiple times, or use * for all)
* `-i <regex>`: Include only JNI methods matching the regex pattern
* `-e <regex>`: Exclude JNI methods matching the regex pattern
* `-I <string>`: Include only specific library exports
* `-E <string>`: Exclude specific library exports
* `--ignore-env`: Ignore JNIEnv calls
* `--ignore-vm`: Ignore JavaVM calls

### Output Options
* `-b <fuzzy|accurate|none>`: Control backtrace output (default: accurate)
* `--hide-data`: Hide detailed data in output
* `-o <file.json>`: Save trace data to a JSON file

### Integration Options
* `-p <script.js>`: Run a custom Frida script before JNITrace
* `-a <script.js>`: Run a custom Frida script after JNITrace
* `--aux <name=(string|bool|int)value>`: Pass custom parameters when spawning the application

### Command Line Options Diagram

```mermaid
graph TD
    subgraph "jnitrace Command Options"
        A["jnitrace"] --> B["Connection Options"]
        A --> C["Filtering Options"]
        A --> D["Output Options"]
        A --> E["Integration Options"]
        
        B --> B1["-R &lt;host:port&gt;\nRemote connection"]
        B --> B2["-m &lt;spawn|attach&gt;\nInjection method"]
        
        C --> C1["-l &lt;library&gt;\nLibraries to trace"]
        C --> C2["-i &lt;regex&gt;\nInclude methods"]
        C --> C3["-e &lt;regex&gt;\nExclude methods"]
        C --> C4["-I &lt;string&gt;\nInclude exports"]
        C --> C5["-E &lt;string&gt;\nExclude exports"]
        C --> C6["--ignore-env\nIgnore JNIEnv calls"]
        C --> C7["--ignore-vm\nIgnore JavaVM calls"]
        
        D --> D1["-b &lt;fuzzy|accurate|none&gt;\nBacktrace control"]
        D --> D2["--hide-data\nHide detailed data"]
        D --> D3["-o &lt;file.json&gt;\nSave to JSON"]
        
        E --> E1["-p &lt;script.js&gt;\nPrepend script"]
        E --> E2["-a &lt;script.js&gt;\nAppend script"]
        E --> E3["--aux &lt;name=(type)value&gt;\nCustom spawn parameters"]
    end
```

Sources: [jnitrace/jnitrace.py:473-522](), [README.md:35-58]()

## Advanced Features

### Filtering Methods

JNITrace allows you to include or exclude specific JNI methods to focus your analysis:

| Option | Purpose | Example |
|--------|---------|---------|
| `-i <regex>` | Include only methods matching pattern | `-i Get -i RegisterNatives` |
| `-e <regex>` | Exclude methods matching pattern | `-e ^Find -e GetEnv` |

This is particularly useful for reducing noise in large applications with many JNI calls.

### Library Export Filtering

Track only specific exported functions from native libraries:

| Option | Purpose | Example |
|--------|---------|---------|
| `-I <string>` | Include only specific exports | `-I stringFromJNI -I nativeMethod([B)V` |
| `-E <string>` | Exclude specific exports | `-E JNI_OnLoad -E nativeMethod` |

### Backtrace Options

Control the level of backtrace information:

| Option | Description |
|--------|-------------|
| `-b fuzzy` | Less accurate but more comprehensive |
| `-b accurate` | More reliable but potentially limited |
| `-b none` | Disable backtrace completely |

### Custom Scripts

Integrate custom Frida scripts with JNITrace:

* `-p <script.js>`: Runs before JNITrace, useful for bypassing anti-Frida techniques
* `-a <script.js>`: Runs after JNITrace is loaded

### JSON Output

Save the trace data to a JSON file for later analysis:

```
jnitrace -l libnative-lib.so -o trace.json com.example.myapplication
```

### Advanced Configuration Diagram

```mermaid
sequenceDiagram
    participant User
    participant JNITrace as "jnitrace"
    participant Filters as "Method Filters"
    participant Scripts as "Custom Scripts"
    participant Target as "Target App"
    participant Output as "Output Handler"
    
    User->>JNITrace: Start with options
    JNITrace->>Filters: Configure filters
    JNITrace->>Scripts: Load prepend script (if any)
    JNITrace->>Target: Inject tracing code
    JNITrace->>Scripts: Load append script (if any)
    Target->>Filters: JNI calls
    Filters->>Output: Filtered calls
    Output->>User: Console output
    Output->>Output: JSON file (if specified)
```

Sources: [README.md:35-58](), [jnitrace/jnitrace.py:473-627]()

## Interpreting Output

JNITrace displays the intercepted JNI calls in a structured format:

### Output Components

1. **Thread ID**: Each thread is assigned a unique color
2. **Method Name**: The JNI API method being called
3. **Arguments**: Prefixed with `|-`
4. **Return Values**: Prefixed with `|=`
5. **Backtrace**: Call stack if enabled

### Sample Output Structure

```
/* TID 1234 */
[+] JNIEnv->FindClass

|-  jclass*: 0x1234abcd    { "java/lang/String" }

|=  jclass: 0xfedcba98
```

In this example:
- Call came from thread ID 1234
- The JNI method called was `FindClass`
- The argument was a class name pointer
- The return value was a jclass reference

### Data Representation

For complex data types, JNITrace shows additional information:

1. **Method, Field, and Class IDs**: Shows Java type in curly braces
2. **Buffers**: Displayed as hexdumps below the argument value
3. **Java Method Calls**: Shows method signature information

### Output Format Diagram

```mermaid
graph TD
    subgraph "JNITrace Output Format"
        A["Thread ID"] --> B["Method Name"]
        B --> C["Arguments"]
        C --> D["Return Value"]
        D --> E["Backtrace (if enabled)"]
        
        C --> C1["Simple Types"]
        C --> C2["Complex Types"]
        
        C2 --> C21["Buffer Data\nHexdump"]
        C2 --> C22["Java References\nw/ Metadata"]
    end
```

Sources: [README.md:100-122](), [jnitrace/jnitrace.py:69-448]()

## Troubleshooting

### Common Issues

1. **Frida Connection Problems**
   - Ensure Frida server is running with `adb shell ps | grep frida-server`
   - Check the connection with `frida-ps -U` for USB or `frida-ps -R` for remote

2. **Target Application Crashes**
   - Try running with more selective method filtering using `-i` and `-e` options
   - Use `-m attach` instead of spawn for apps with anti-tampering

3. **Missing Data in Output**
   - JNITrace can only display data for methods it has observed
   - Run the application longer or interact with it to trigger more JNI calls

4. **Performance Issues**
   - Trace fewer libraries using specific `-l` parameters
   - Use method filtering with `-i`, `-e`, `-I`, and `-E`
   - Consider disabling backtrace with `-b none`

### Recommended Testing Environment

For best results, most testing has been done on an Android x86_64 emulator running Marshmallow. If you experience issues on other devices, consider testing on a similar emulator.

Sources: [README.md:166-179]()

## Advanced Usage Scenarios

### Anti-Frida Bypass

To bypass anti-debugging or anti-Frida protection:

```
jnitrace -l libnative-lib.so -p anti_frida_bypass.js com.example.protected
```

### Focusing on Specific Methods

For targeted analysis of specific JNI functionality:

```
jnitrace -l libnative-lib.so -i GetStringUTF -i RegisterNatives com.example.myapp
```

### Monitoring Library Loading

To focus only on library loading and registration:

```
jnitrace -l * -i RegisterNatives -i FindClass com.example.myapp
```

### Exporting for Further Analysis

Generate a JSON file for custom post-processing:

```
jnitrace -l * -o trace.json com.example.myapp
```

Sources: [README.md:35-58](), [jnitrace/jnitrace.py:473-637]()

---

