<!-- source: DeepWiki mcp.deepwiki.com · repo charles2gan/GDA-android-reversing-Tool · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python sample/GdaImport.py](python sample/GdaImport.py)
- [python sample/example6-deob.pyc](python sample/example6-deob.pyc)
- [python sample/example7-dumpJava.py](python sample/example7-dumpJava.py)
- [python sample/example8-decodestr.py](python sample/example8-decodestr.py)
- [python sample/example8-decodestr2.py](python sample/example8-decodestr2.py)
- [python sample/example9-disasmShellcode.py](python sample/example9-disasmShellcode.py)
- [script_decrypt_pic/gdascript-1.png](script_decrypt_pic/gdascript-1.png)
- [script_decrypt_pic/gdascript-2.png](script_decrypt_pic/gdascript-2.png)
- [script_decrypt_pic/gdascript-3.png](script_decrypt_pic/gdascript-3.png)
- [script_decrypt_pic/gdascript-4.png](script_decrypt_pic/gdascript-4.png)
- [script_decrypt_pic/gdascript-5.png](script_decrypt_pic/gdascript-5.png)
- [script_decrypt_pic/gdascript-6.png](script_decrypt_pic/gdascript-6.png)
- [script_decrypt_pic/gdascript-7.png](script_decrypt_pic/gdascript-7.png)
- [script_decrypt_pic/gdascript-8.png](script_decrypt_pic/gdascript-8.png)
- [script_decrypt_pic/gdascript-9.png](script_decrypt_pic/gdascript-9.png)

</details>



## Purpose and Scope

This document explains the advanced features of the GDA (Generic Disassembler for Android) tool that extend its core capabilities for complex analysis tasks. It covers specialized functionality for deobfuscation, script decryption, and analysis techniques useful for challenging applications and CTF (Capture The Flag) competitions.

For information about basic functionality, refer to [Core Functionality](#3), and for plugin development specifics, see [Plugin System](#4).

## Deobfuscation Tools

GDA provides powerful mechanisms to uncover obfuscated code and data in Android applications, with particular strengths in string decryption.

### String Decryption Techniques

GDA offers multiple approaches to decoding obfuscated strings in Android applications:

```mermaid
graph TD
    A["Obfuscated APK"] --> B["GDA Analysis"]
    B --> C["Method 1: Smali Pattern Matching"]
    B --> D["Method 2: Bytecode Fingerprinting"]
    
    C --> E["Analyze smalicode via GetSmaliCodeById"]
    E --> F["Identify string references"]
    F --> G["Apply decodeString function"]
    
    D --> H["Extract bytecode via DumpHexData"]
    H --> I["Search for bytecode patterns"]
    I --> J["Extract string indices"]
    J --> G
    
    G --> K["Replace string via SetStringById"]
    K --> L["Deobfuscated Strings"]
```

#### Method 1: Smali Code Analysis

This approach locates encrypted strings by analyzing smali code patterns and identifying calls to decryption methods.

```python
# String decryption example
def decodeString(gda, idx):
    rawstr = gda.GetStringById(idx)
    if rawstr == None:
        return ''
    stri = rawstr
    ret = list(stri)
    i = len(stri)-1
    while i >= 0:
        ret[i] = chr(ord(stri[i])^39)  # XOR with 39
        if i <= 0:
            break
        i = i-1
        ret[i] = chr(ord(stri[i])^101)  # XOR with 101
        i = i-1
    return ''.join(ret)
```

This code shows a typical XOR-based string decryption algorithm. The function uses GDA's `GetStringById` to retrieve strings and can be paired with `SetStringById` to update the application with decrypted values.

Sources: [python sample/example8-decodestr.py:9-25]()

#### Method 2: Bytecode Fingerprinting

For more complex obfuscation, GDA can analyze bytecode patterns directly:

```python
# Extract method bytecode
callorHex = gda.DumpHexData(callor.offset+0x10, callor.size-0x10, callor.size-0x10, 0)

# Search for signatures (e.g., "c94f" representing method 0x4fc9)
pos = callorHex.find('c94f', start, end-1)
if pos >= 0 and callorHex[pos-4:pos-2] == '71':
    # Extract string index and decode
    strIdx1 = callorHex[pos-6:pos-4]
    strIdx2 = callorHex[pos-8:pos-6]
    strIdx = strIdx1 + strIdx2
```

This approach is more effective for heavily obfuscated applications where regular smali pattern matching might fail.

Sources: [python sample/example8-decodestr2.py:27-72]()

### Key Deobfuscation APIs

| Method | Purpose |
|--------|---------|
| `GetStringById(idx, dexId)` | Retrieve string by index |
| `SetStringById(idx, str, dexId)` | Update string with decrypted value |
| `GetSmaliCodeById(idx, dexId)` | Get smali code for analysis |
| `DumpHexData(offset, size, width, mode, dexId)` | Extract raw bytecode |
| `FindClassId(descriptor, dexId)` | Find class by name |

Sources: [python sample/GdaImport.py:95-107](), [python sample/GdaImport.py:134-138]()

## Script Decryption

Android applications often contain encrypted scripts (JavaScript, Shell, etc.) that GDA can help analyze and decrypt. The process involves:

```mermaid
graph TD
    A["Android Application"] --> B["GDA Analysis Engine"]
    B --> C["1. Identify Script Container Classes"]
    C --> D["2. Extract Encrypted Script Data"]
    D --> E["3. Analyze Decryption Routine"]
    E --> F["4. Implement Custom Decryptor"]
    F --> G["5. Execute Decryption"]
    G --> H["Decrypted Script"]
    
    subgraph "GDA Functions Used"
    I["GetClassCodeById() - Find script containers"]
    J["GetMethodNameById() - Identify decryption methods"]
    K["GetSmaliCodeById() - Analyze decryption logic"]
    L["DumpBin() - Extract encrypted data"]
    end
```

### Implementation Steps

1. **Identify script containers**: Search for classes that handle scripts (often have names like `ScriptEngine`, `JSBridge`, etc.)
2. **Extract the encrypted script**: Locate storage mechanisms (assets, resources, or hardcoded strings)
3. **Analyze the decryption routine**: Use GDA's code analysis features to understand the algorithm
4. **Implement a custom decryptor**: Create a Python plugin that replicates the decryption process
5. **Decrypt and analyze**: Process the encrypted data to recover the original script

### Example: Decrypting Script Files

```python
def GDA_MAIN(gda_obj):
    gda = gda_obj
    
    # Find script container class
    script_class_idx = gda.FindClassId("com/example/app/ScriptManager")
    
    # Analyze decryption method
    decrypt_method_code = gda.GetSmaliCodeById(decrypt_method_idx)
    
    # Extract encryption key (example)
    key = extract_key_from_code(decrypt_method_code)
    
    # Implement decryption algorithm
    def decrypt_script(encrypted_data, key):
        # Implementation based on analysis
        decrypted = []
        for i in range(len(encrypted_data)):
            decrypted.append(chr(encrypted_data[i] ^ key[i % len(key)]))
        return ''.join(decrypted)
    
    # Apply decryption
    decrypted_script = decrypt_script(encrypted_data, key)
    gda.log(decrypted_script)
```

Sources: [script_decrypt_pic/gdascript-2.png]()

## CTF Examples

GDA is particularly useful for Capture The Flag (CTF) challenges involving Android applications. Here are common scenarios and techniques:

```mermaid
graph TD
    A["CTF APK Challenge"] --> B["GDA Analysis"]
    
    B --> C["String Decryption Challenges"]
    B --> D["Hidden Functionality Challenges"]
    B --> E["Native Code Challenges"]
    
    C --> C1["Use GetStringById/SetStringById"]
    C --> C2["Create custom decoders"]
    
    D --> D1["Analyze app flow with GetJavaCodeById"]
    D --> D2["Search for hidden classes/methods"]
    
    E --> E1["Use DisasmBinData for shellcode"]
    E --> E2["Analyze native libraries"]
    
    C1 --> F["Extract Flag"]
    C2 --> F
    D1 --> F
    D2 --> F
    E1 --> F
    E2 --> F
```

### String Decryption CTF Example

Many CTF challenges involve finding flags hidden in encrypted strings:

```python
def GDA_MAIN(gda_obj):
    gda = gda_obj
    Dex0 = gda.DexList[0]
    
    # Target specific decryption method or scan all methods
    for method_idx in potential_decrypt_methods:
        method = Dex0.MethodTable[str(method_idx)]
        
        # Look for strings processed by this method
        for str_idx in method.refStringIdxList:
            encrypted = gda.GetStringById(str_idx)
            decrypted = custom_decrypt_function(encrypted)
            
            # Look for flag format (e.g., "CTF{...}")
            if "CTF{" in decrypted:
                gda.log("Found flag: " + decrypted)
                return 0
```

### Disassembly Challenges

Some CTF challenges involve analyzing shellcode or native binaries:

```python
def GDA_MAIN(gda):
    # Example shellcode analysis
    data = '3223224332435354325f32257547488568458625'  # Hex-encoded data
    binary_data = data.decode('hex')
    
    # Disassemble and analyze
    disasm = gda.DisasmBinData(binary_data, len(binary_data))
    gda.log(disasm)
```

Sources: [python sample/example9-disasmShellcode.py:1-7]()

## Python Plugin Interface

The GDA plugin system enables extending functionality through Python scripts. The interface provides comprehensive access to an application's structure and content.

```mermaid
graph TD
    A["Android APK"] --> B["GDA Core"]
    B --> C["Python Plugin Interface"]
    
    C --> D["GdaImport.py"]
    D --> E["DexHeader Class"]
    D --> F["MethodInfo Class"]
    D --> G["ClassInfo Class"]
    D --> H["GdaDex Class"]
    D --> I["GDAInterface Class"]
    
    I --> J["GetAppString()"]
    I --> K["GetPermission()"]
    I --> L["GetStringById()"]
    I --> M["GetSmaliCodeById()"]
    I --> N["GetJavaCodeById()"]
    I --> O["DumpHexData()"]
    I --> P["DisasmBinData()"]
    
    C --> Q["Custom Plugin"]
    Q --> R["GDA_MAIN() entry point"]
    R --> S["Analysis Logic"]
    S --> T["Result Output"]
```

### Key Classes and Methods

| Class | Purpose |
|-------|---------|
| `DexHeader` | Access DEX file header information |
| `MethodInfo` | Contains method details, callers, and code references |
| `ClassInfo` | Contains class structure and inheritance information |
| `GdaDex` | Represents a complete DEX file structure |
| `GDAInterface` | Main interface for plugin interaction with GDA |

The plugin API provides numerous methods for analysis:

```python
# String manipulation
rawstr = gda.GetStringById(idx)  # Get string by index
gda.SetStringById(idx, new_str)  # Replace string

# Code analysis
smali_code = gda.GetSmaliCodeById(idx)  # Get Smali code
java_code = gda.GetJavaCodeById(idx)    # Get Java code
class_code = gda.GetClassCodeById(idx)  # Get class code

# Binary analysis
hex_data = gda.DumpHexData(offset, size, width, mode)  # Extract binary data
disasm = gda.DisasmBinData(data, len(data))  # Disassemble binary
```

Sources: [python sample/GdaImport.py:89-187]()

### Example: Dumping Java Code

The following example shows how to extract and save Java code from a class:

```python
def GDA_MAIN(gda_obj):
    gda = gda_obj
    Dex0 = gda.DexList[0]
    
    for classCode in Dex0.ClassList:
        code = gda.GetClassCodeById_Ex(classCode.idx)
        if len(code) > 1000:  # Only dump large classes
            gda.log(code)
            java_file_name = classCode.className + '.java'
            with open(java_file_name, 'w') as tofile:
                tofile.write(code)
            break
    return 0
```

Sources: [python sample/example7-dumpJava.py:1-18]()

## Conclusion

GDA's advanced features provide powerful capabilities for complex analysis tasks. By combining these features, analysts can effectively tackle obfuscated applications, solve CTF challenges, and perform in-depth Android application analysis.

For additional information on developing plugins, refer to the [Plugin System](#4) documentation, and for core functionality explanations, see the [Core Functionality](#3) page.

Sources: [python sample/GdaImport.py](), [python sample/example8-decodestr.py](), [python sample/example8-decodestr2.py](), [python sample/example7-dumpJava.py](), [python sample/example9-disasmShellcode.py](), [script_decrypt_pic/gdascript-2.png]()

---

