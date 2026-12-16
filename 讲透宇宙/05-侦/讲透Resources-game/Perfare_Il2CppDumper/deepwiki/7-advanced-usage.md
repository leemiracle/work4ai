<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Il2CppDumper · page 7 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/Config.cs](Il2CppDumper/Config.cs)
- [Il2CppDumper/config.json](Il2CppDumper/config.json)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page covers advanced techniques and configurations for Il2CppDumper that go beyond basic usage. We'll explore complex scenarios, specialized configuration options, and methods for handling protected binaries. For basic usage instructions, see [Basic Usage](#1.2), and for information about integrating with disassemblers, see [Integration with Disassemblers](#6).

## Advanced Configuration Options

Il2CppDumper provides several configuration options that allow you to customize its behavior for specific scenarios. These options are stored in the `config.json` file.

```json
{
  "DumpMethod": true,
  "DumpField": true,
  "DumpProperty": true,
  "DumpAttribute": true,
  "DumpFieldOffset": true,
  "DumpMethodOffset": true,
  "DumpTypeDefIndex": true,
  "GenerateDummyDll": true,
  "GenerateStruct": true,
  "DummyDllAddToken": true,
  "RequireAnyKey": true,
  "ForceIl2CppVersion": false,
  "ForceVersion": 16,
  "ForceDump": false,
  "NoRedirectedPointer": false
}
```

### Output Control Options

These options control what information is included in the generated `dump.cs` file:

| Option | Description | Default |
|--------|-------------|---------|
| `DumpMethod` | Include method declarations | `true` |
| `DumpField` | Include field declarations | `true` |
| `DumpProperty` | Include property declarations | `false` |
| `DumpAttribute` | Include attribute information | `false` |
| `DumpFieldOffset` | Include field offsets | `true` |
| `DumpMethodOffset` | Include method offsets | `true` |
| `DumpTypeDefIndex` | Include TypeDef indices | `true` |

### Generation Options

These options control which output files are generated:

| Option | Description | Default |
|--------|-------------|---------|
| `GenerateDummyDll` | Generate dummy DLLs | `true` |
| `GenerateStruct` | Generate structure header files | `true` |
| `DummyDllAddToken` | Add token information to dummy DLLs | `true` |

### Advanced Handling Options

These options provide more control for special cases:

| Option | Description | Default |
|--------|-------------|---------|
| `ForceIl2CppVersion` | Override automatic Il2Cpp version detection | `false` |
| `ForceVersion` | Specific Il2Cpp version to use when forcing | `16` |
| `ForceDump` | Force files to be treated as memory-dumped files | `false` |
| `NoRedirectedPointer` | Treat pointers as non-redirected in dumped files | `false` |

Sources: [Il2CppDumper/Config.cs:1-21](), [Il2CppDumper/config.json:1-17]()

## Forcing Il2Cpp Version

In some cases, Il2CppDumper may not correctly detect the Il2Cpp version used by the target application. This is particularly common with older versions of Il2Cpp. You can force Il2CppDumper to use a specific version parser by setting the following configuration options:

```json
{
  "ForceIl2CppVersion": true,
  "ForceVersion": 16
}
```

This tells Il2CppDumper to use the v16 parser for processing the Il2Cpp binary, regardless of what version is detected. Note that this only affects the binary parser, not the metadata parser.

### Common Version Override Scenarios

- Android applications using Il2Cpp v20 may need to be processed with v16 parser
- Applications with custom or modified Il2Cpp runtimes
- Games with obfuscated Il2Cpp versions

```mermaid
flowchart TD
    A["Il2CppExecutor"] --> B{"ForceIl2CppVersion?"}
    B -->|"Yes"| C["Use ForceVersion value"]
    B -->|"No"| D["Auto-detect from binary"]
    C --> E["Select Il2Cpp Binary Parser"]
    D --> E
    E --> F["Parse Binary"]
    E --> G["Parse Metadata \n(uses header version)"]
```

Sources: [Il2CppDumper/Config.cs:16-17](), [README.md:91-92]()

## Working with Protected Binaries

Many games implement protection mechanisms to prevent reverse engineering. Il2CppDumper provides several approaches to work with protected binaries.

### Memory Dumping Approach

The most effective approach for bypassing protection is to dump the `libil2cpp.so` file from the game's memory during runtime:

```mermaid
flowchart TD
    A["Protected Game"] --> B["Memory Dump using GameGuardian"]
    B --> C["Dumped libil2cpp.so"]
    C --> D["Il2CppDumper"]
    D --> E{"ForceDump = true"}
    E -->|"Yes"| F["Process as Dumped File"]
    E -->|"No"| G["Auto-detection"]
    F --> H["Analysis Results"]
    G --> H
```

When working with memory-dumped files, you should consider these configuration options:

| Option | Setting | Purpose |
|--------|---------|---------|
| `ForceDump` | `true` | Forces Il2CppDumper to treat the file as a memory dump |
| `NoRedirectedPointer` | `true` | Required for dumps from certain devices where pointers are not redirected |

Sources: [README.md:112-118](), [Il2CppDumper/Config.cs:18-19]()

### Dealing with Pointer Redirection

When working with memory-dumped files, pointer redirection can be an issue. Pointer redirection occurs when the addresses in the dumped file do not match their actual locations in memory. The `NoRedirectedPointer` option can help in these scenarios.

```mermaid
flowchart TD
    A["Memory Dumped File"] -->|"NoRedirectedPointer = false"| B["Apply Address Redirection"]
    A -->|"NoRedirectedPointer = true"| C["Use Raw Addresses"]
    B --> D["Process Binary"]
    C --> D
```

Sources: [README.md:98-99](), [Il2CppDumper/Config.cs:19]()

## Manual Mode vs. Auto Mode

Il2CppDumper offers both automatic and manual modes for processing files:

```mermaid
flowchart TD
    A["Il2CppDumper"] --> B{"Auto Mode \n(Successful?)"}
    B -->|"Yes"| C["Automatic Processing"]
    B -->|"No"| D["Manual Mode"]
    D --> E["User inputs ImageBase"]
    D --> F["User specifies CodeRegistration/MetadataRegistration addresses"]
    E --> G["Process Binary"]
    F --> G
```

### When to Use Manual Mode

Manual mode is required when:
1. Il2CppDumper cannot automatically locate key structures in the binary
2. The binary uses custom or non-standard formats
3. The binary has been heavily modified or protected

In manual mode, you'll need to provide:
- The image base address
- The addresses of `g_CodeRegistration` and `g_MetadataRegistration` functions

These addresses can typically be found by:
1. Loading the binary in a disassembler (IDA Pro, Ghidra)
2. Searching for references to strings from Unity's IL2CPP runtime
3. Analyzing function call patterns typical of IL2CPP initialization

Sources: [README.md:108-110]()

## Advanced Output Utilization

### Working with Generated Scripts

Il2CppDumper generates several script files that can be used with disassemblers. These scripts contain information about:
- Method names and addresses
- String literals
- Type definitions and their relationships

```mermaid
graph TD
    A["Il2CppDumper"] --> B["script.json"]
    A --> C["stringliteral.json"]
    A --> D["il2cpp.h"]
    
    B --> E["ida.py"]
    B --> F["ghidra.py"]
    B --> G["Il2CppBinaryNinja"]
    
    C --> E
    C --> F
    C --> G
    
    D --> H["ida_with_struct.py"]
    D --> I["ghidra_with_struct.py"]
```

### Utilizing Dummy DLLs

The generated dummy DLLs can be used for:
1. Extracting `MonoBehaviour` and `MonoScript` data
2. Understanding class hierarchies and relationships
3. Integration with Unity asset extraction tools like UtinyRipper or UABE

```mermaid
graph TD
    A["DummyDll"] --> B["dnSpy/ILSpy"]
    A --> C["UtinyRipper"]
    A --> D["UABE"]
    
    B -->|"Class Analysis"| E["Behavior Understanding"]
    C -->|"Asset Extraction"| F["Game Resources"]
    D -->|"Bundle Unpacking"| F
```

Sources: [README.md:32-69]()

## Special Case Handling

### WebAssembly (WASM) Format Support

For WebAssembly format games, Il2CppDumper provides the `ghidra_wasm.py` script that works with the ghidra-wasm-plugin:

```mermaid
flowchart TD
    A["WASM Game Files"] --> B["Il2CppDumper"]
    B --> C["ghidra_wasm.py"]
    C --> D["Ghidra with \nWASM Plugin"]
    D --> E["Analyzed WASM Code"]
```

Sources: [README.md:61-63]()

### Nintendo Switch (NSO) Format

For Nintendo Switch games, Il2CppDumper supports the NSO format:

```mermaid
flowchart TD
    A["NSO Format File"] --> B["Il2CppDumper"]
    B --> C["Extract Metadata"]
    C --> D["Generate Outputs"]
```

Sources: [README.md:12]()

## Workflow Examples

Here are some common advanced workflow scenarios:

### Android Protected Games Workflow

```mermaid
flowchart TD
    A["Protected Android Game"] --> B["Root Device"]
    B --> C["Memory Dump using GameGuardian/Zygisk-Il2CppDumper"]
    C --> D["libil2cpp.so (dumped)"]
    C --> E["global-metadata.dat"]
    D --> F["Il2CppDumper"]
    E --> F
    F -->|"ForceDump = true\nNoRedirectedPointer = true"| G["Analysis Results"]
```

### Unity WebGL Games Workflow

```mermaid
flowchart TD
    A["WebGL Game"] --> B["Extract WASM Files"]
    B --> C["Identify il2cpp.wasm"]
    B --> D["Extract global-metadata.dat"]
    C --> E["Il2CppDumper"]
    D --> E
    E --> F["ghidra_wasm.py"]
    F --> G["Ghidra with WASM Plugin"]
```

### Older Unity Games Workflow

```mermaid
flowchart TD
    A["Older Unity Game"] --> B["Extract GameAssembly.dll/libil2cpp.so"]
    B --> C["Extract global-metadata.dat"]
    B --> D["Il2CppDumper"]
    C --> D
    D -->|"ForceIl2CppVersion = true\nForceVersion = appropriate version"| E["Analysis Results"]
```

Sources: [README.md:91-118]()

## Conclusion

This page covered advanced usage scenarios and configuration options for Il2CppDumper. For troubleshooting common issues, refer to [Troubleshooting](#7.1), and for specific techniques for handling protected binaries, see [Working with Protected Binaries](#7.2).

---

