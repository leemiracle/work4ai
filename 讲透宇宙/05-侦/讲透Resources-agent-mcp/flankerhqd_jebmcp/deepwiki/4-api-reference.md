<!-- source: DeepWiki mcp.deepwiki.com · repo flankerhqd/jebmcp · page 4 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server_generated.py](jeb-mcp/src/jeb_mcp/server_generated.py)

</details>



This page provides complete reference documentation for all 16 tools/methods exposed by the jebmcp system. These methods are available to MCP clients (RooCode, Cline, Cursor) via the FastMCP server and are ultimately implemented by the JEB Pro plugin.

For information about client configuration and permission settings, see [Configuration Schema Reference](#5.3). For implementation details of the JSON-RPC protocol, see [JSON-RPC Server](#2.2). For information about running the FastMCP server, see [Running the Server](#3.3).

## Overview of API Architecture

The API surface consists of 16 methods defined in [jeb-mcp/src/jeb_mcp/server_generated.py:1-303]() and implemented in [jeb-mcp/src/jeb_mcp/MCP.py:327-812](). Each method is exposed at two levels:

```mermaid
graph LR
    Client["MCP Client<br/>(RooCode/Cline/Cursor)"]
    MCPTool["@mcp.tool() decorator<br/>in server_generated.py"]
    JSONRPCCall["make_jsonrpc_request()<br/>HTTP POST to :16161/mcp"]
    JSONRPCImpl["@jsonrpc decorator<br/>in MCP.py"]
    JEBCore["JEB Core APIs<br/>(IApkUnit, DecompilerHelper)"]
    
    Client -->|"MCP Protocol (stdio)"| MCPTool
    MCPTool -->|"Calls"| JSONRPCCall
    JSONRPCCall -->|"JSON-RPC 2.0 (HTTP)"| JSONRPCImpl
    JSONRPCImpl -->|"Uses"| JEBCore
```

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [jeb-mcp/src/jeb_mcp/MCP.py:91-161]()

## Method Categories

The 16 methods are organized into seven functional categories:

| Category | Methods | Read/Write | Primary Use Case |
|----------|---------|------------|------------------|
| **Connectivity** | `ping`, `check_connection` | Read | Health checks and connection verification |
| **Manifest Analysis** | `get_manifest`, `get_all_exported_activities`, `get_exported_activities_count`, `get_an_exported_activity_by_index` | Read | Android manifest inspection and attack surface enumeration |
| **Decompilation** | `get_class_decompiled_code`, `get_method_decompiled_code` | Read | Source code reconstruction |
| **Code Navigation** | `get_method_callers`, `get_method_overrides` | Read | Cross-reference analysis and call graph traversal |
| **Class Introspection** | `get_superclass`, `get_interfaces`, `get_class_methods`, `get_class_fields` | Read | Class structure analysis |
| **Refactoring** | `rename_class_name`, `rename_method_name`, `rename_class_field` | Write | Code transformation and readability improvement |
| **Common Requirements** | All methods require `filepath` parameter (absolute path to APK) | N/A | APK artifact management |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [README.md:66-102]()

## Common Patterns and Requirements

### Filepath Parameter

All methods (except `ping`) require a `filepath` parameter that specifies the absolute path to the target APK file. This path is used by [jeb-mcp/src/jeb_mcp/MCP.py:361-404]() to load or retrieve the APK artifact.

**Example:**
```
filepath: "/home/user/samples/target.apk"  ✓ Valid (absolute path)
filepath: "target.apk"                      ✗ Invalid (relative path)
filepath: "~/samples/target.apk"            ✗ Invalid (tilde expansion not supported)
```

### Signature Format

Many methods require Java-style internal addresses to identify code entities. The format is:

```mermaid
graph TB
    Package["Package:<br/>Lcom/example/app/"]
    Class["Class/Type:<br/>Lcom/example/app/MainActivity;"]
    Method["Method:<br/>Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V"]
    Field["Field:<br/>Lcom/example/app/MainActivity;->mFlag:Z"]
    
    Package -->|"Add class name + ;"| Class
    Class -->|"Add ->methodName(params)returnType"| Method
    Class -->|"Add ->fieldName:type"| Field
```

For detailed signature format rules, see [Signature Format Reference](#4.7).

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:80-86](), [jeb-mcp/src/jeb_mcp/MCP.py:528-533]()

### Error Handling

All methods may raise JSON-RPC errors with the following standard codes:

| Error Code | Description | Common Causes |
|------------|-------------|---------------|
| `-32601` | Method not found | Invalid method name in request |
| `-32602` | Invalid params | Wrong parameter count or types |
| `-32603` | Internal error | JEB API failure, file not found, invalid signature |
| `-32700` | Parse error | Malformed JSON in request |
| `-32600` | Invalid Request | Missing required fields or invalid JSON-RPC version |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:83-151]()

---

## Connectivity and Health

### ping

**Signature:**
```python
@mcp.tool()
def ping() -> str
```

**Description:**  
Simple health check that verifies the JSON-RPC server is running and responsive. Returns the string `"pong"`.

**Parameters:** None

**Returns:** `str` - Always returns `"pong"`

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:327-330]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

**Example Usage:**
```python
# FastMCP client call
result = mcp.call_tool("ping")
# Returns: "pong"
```

**Use Cases:**
- Verify JSON-RPC server on `127.0.0.1:16161` is accepting connections
- Confirm JEB Pro MCP.py plugin is loaded and running
- Network connectivity test before attempting expensive operations

### check_connection

**Note:** This method is referenced in client configurations ([README.md:67,85]()) but is not implemented in the codebase. Clients should use `ping` for connectivity testing.

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:327-330](), [jeb-mcp/src/jeb_mcp/server_generated.py:8-11]()

---

## Manifest and Activity Analysis

### get_manifest

**Signature:**
```python
@mcp.tool()
def get_manifest(filepath: Annotated[str, "full apk file path."]) -> str
```

**Description:**  
Retrieves and returns the complete AndroidManifest.xml file contents as a string. The manifest is parsed by JEB and formatted as readable XML.

**Parameters:**
- `filepath` (str): Absolute path to APK file

**Returns:** `str` - Complete AndroidManifest.xml contents, or `None` if the file is not an APK or has no manifest

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:406-432]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:14-17]()

**Caching:** The manifest is cached in `apk_cached_data` dictionary and reused for subsequent calls with the same APK. Cache is cleared when a new APK is loaded ([jeb-mcp/src/jeb_mcp/MCP.py:422-432]()).

**Example Usage:**
```python
manifest = mcp.call_tool("get_manifest", "/path/to/app.apk")
# Returns: '<?xml version="1.0" encoding="utf-8"?>\n<manifest xmlns:android="http://schemas.android.com/apk/res/android" ...'
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:406-432](), [jeb-mcp/src/jeb_mcp/server_generated.py:14-17]()

### get_all_exported_activities

**Signature:**
```python
@mcp.tool()
def get_all_exported_activities(filepath: Annotated[str, "full apk file path."]) -> list[str]
```

**Description:**  
Analyzes the AndroidManifest.xml and returns a list of all exported Activity component names. An Activity is considered exported if:
- It explicitly sets `android:exported="true"`, OR
- It omits `android:exported` but includes at least one `<intent-filter>` (implicit export)

Activities with `android:exported="false"` are never included, even if they have intent filters.

**Activity Name Normalization:**

```mermaid
graph TB
    Input["Activity Name<br/>in Manifest"]
    
    Case1["Starts with '.'<br/>(e.g., '.MainActivity')"]
    Case2["Contains no '.'<br/>(e.g., 'MainActivity')"]
    Case3["Full qualified name<br/>(e.g., 'com.example.MainActivity')"]
    
    Result1["Prepend package name<br/>→ 'com.example.app.MainActivity'"]
    Result2["Add both forms:<br/>- 'MainActivity'<br/>- 'com.example.app.MainActivity'"]
    Result3["Use as-is<br/>→ 'com.example.MainActivity'"]
    
    Input --> Case1
    Input --> Case2
    Input --> Case3
    
    Case1 --> Result1
    Case2 --> Result2
    Case3 --> Result3
```

**Parameters:**
- `filepath` (str): Absolute path to APK file

**Returns:** `list[str]` - List of fully qualified Activity class names

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:435-507]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:20-33]()

**Caching:** Results are cached in `apk_cached_data["exported_activities"]` ([jeb-mcp/src/jeb_mcp/MCP.py:465-506]()).

**Example Usage:**
```python
activities = mcp.call_tool("get_all_exported_activities", "/path/to/app.apk")
# Returns: ['com.example.app.MainActivity', 'com.example.app.LoginActivity', ...]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:435-507](), [jeb-mcp/src/jeb_mcp/server_generated.py:20-33]()

### get_exported_activities_count

**Signature:**
```python
@mcp.tool()
def get_exported_activities_count(filepath: Annotated[str, "full apk file path."]) -> int
```

**Description:**  
Returns the count of exported activities without retrieving the full list. Internally calls `get_all_exported_activities()` and returns the length.

**Parameters:**
- `filepath` (str): Absolute path to APK file

**Returns:** `int` - Number of exported activities

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:510-513]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:36-49]()

**Example Usage:**
```python
count = mcp.call_tool("get_exported_activities_count", "/path/to/app.apk")
# Returns: 5
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:510-513](), [jeb-mcp/src/jeb_mcp/server_generated.py:36-49]()

### get_an_exported_activity_by_index

**Signature:**
```python
@mcp.tool()
def get_an_exported_activity_by_index(
    filepath: Annotated[str, "full apk file path."],
    index: Annotated[int, "index"]
) -> str
```

**Description:**  
Retrieves a single exported activity by zero-based index. Useful for iterating through activities without loading the entire list into memory.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `index` (int): Zero-based index (0 to count-1)

**Returns:** `str` - Activity class name, or `None` if index is out of bounds

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:516-522]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:52-68]()

**Example Usage:**
```python
activity = mcp.call_tool("get_an_exported_activity_by_index", "/path/to/app.apk", 0)
# Returns: "com.example.app.MainActivity"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:516-522](), [jeb-mcp/src/jeb_mcp/server_generated.py:52-68]()

---

## Code Decompilation

### get_method_decompiled_code

**Signature:**
```python
@mcp.tool()
def get_method_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"]
) -> str
```

**Description:**  
Decompiles a single method from the APK and returns the Java source code. Uses JEB's `DecompilerHelper` to perform decompilation.

**Method Signature Format:**
```
Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V
└─────────┬─────────────┘  └──┬───┘ └────────┬─────────┘ └┬┘
     Class Name          Method Name    Parameters      Return Type
```

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `method_signature` (str): Fully-qualified method signature in Java internal format

**Returns:** `str` - Decompiled Java source code, or `None` if method not found or decompilation fails

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:525-558]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

**Decompilation Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant getOrLoadApk
    participant IDexUnit
    participant DecompilerHelper
    participant IMethod
    
    Client->>getOrLoadApk: Load APK
    getOrLoadApk-->>Client: IApkUnit
    Client->>IDexUnit: getDex()
    Client->>IDexUnit: getMethod(signature)
    IDexUnit-->>Client: IMethod or null
    Client->>DecompilerHelper: getDecompiler(codeUnit)
    Client->>DecompilerHelper: decompileMethod(signature)
    DecompilerHelper-->>Client: boolean (success/failure)
    Client->>DecompilerHelper: getDecompiledMethodText(signature)
    DecompilerHelper-->>Client: Decompiled source code
```

**Example Usage:**
```python
code = mcp.call_tool(
    "get_method_decompiled_code",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V"
)
# Returns: "protected void onCreate(Bundle savedInstanceState) {\n    super.onCreate(savedInstanceState);\n    ..."
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:525-558](), [jeb-mcp/src/jeb_mcp/server_generated.py:71-93]()

### get_class_decompiled_code

**Signature:**
```python
@mcp.tool()
def get_class_decompiled_code(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> str
```

**Description:**  
Decompiles an entire class from the APK and returns the complete Java source code including all methods, fields, and nested classes.

**Class Signature Format:**
```
Lcom/example/app/MainActivity;
└────────┬─────────────────┘└┘
    Package Path         Semicolon terminator
```

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature in Java internal format

**Returns:** `str` - Complete decompiled Java class source code, or `None` if class not found or decompilation fails

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:561-594]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:96-117]()

**Example Usage:**
```python
code = mcp.call_tool(
    "get_class_decompiled_code",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: "package com.example;\n\nimport android.app.Activity;\n...\npublic class MainActivity extends Activity {\n    ..."
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:561-594](), [jeb-mcp/src/jeb_mcp/server_generated.py:96-117]()

---

## Code Analysis and Navigation

### get_method_callers

**Signature:**
```python
@mcp.tool()
def get_method_callers(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"]
) -> list[(str, str)]
```

**Description:**  
Performs cross-reference analysis to find all locations that call the specified method. Uses JEB's `ActionXrefsData` to query the analysis database.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `method_signature` (str): Fully-qualified method signature

**Returns:** `list[tuple[str, str]]` - List of (address, details) tuples where:
  - `address`: Caller method signature
  - `details`: Additional context about the call site

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:597-627]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:120-134]()

**Cross-Reference Query Process:**

```mermaid
graph TB
    Method["IMethod<br/>from signature"]
    ActionXrefsData["ActionXrefsData<br/>(result container)"]
    ActionContext["ActionContext<br/>(QUERY_XREFS)"]
    PrepareExecution["codeUnit.prepareExecution()"]
    Results["Addresses + Details<br/>tuples"]
    
    Method -->|"getItemId()"| ActionContext
    ActionContext -->|"pass to"| PrepareExecution
    PrepareExecution -->|"populates"| ActionXrefsData
    ActionXrefsData -->|"extract"| Results
```

**Example Usage:**
```python
callers = mcp.call_tool(
    "get_method_callers",
    "/path/to/app.apk",
    "Lcom/example/Utils;->encrypt([B)[B"
)
# Returns: [
#   ("Lcom/example/MainActivity;->sendData(Ljava/lang/String;)V", "Call at offset +0x1A"),
#   ("Lcom/example/NetworkManager;->upload([B)Z", "Call at offset +0x2C"),
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:597-627](), [jeb-mcp/src/jeb_mcp/server_generated.py:120-134]()

### get_method_overrides

**Signature:**
```python
@mcp.tool()
def get_method_overrides(
    filepath: Annotated[str, "full apk file path."],
    method_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;->bar(I[JLjava/Lang/String;)V"]
) -> list[(str, str)]
```

**Description:**  
Finds all methods that override the specified method in subclasses. Useful for understanding polymorphism and virtual method dispatch.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `method_signature` (str): Fully-qualified method signature

**Returns:** `list[tuple[str, str]]` - List of (address, details) tuples for overriding methods

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:630-655]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:137-151]()

**Example Usage:**
```python
overrides = mcp.call_tool(
    "get_method_overrides",
    "/path/to/app.apk",
    "Lcom/example/BaseHandler;->handle(Ljava/lang/String;)V"
)
# Returns: [
#   ("Lcom/example/LoginHandler;->handle(Ljava/lang/String;)V", "Override in subclass"),
#   ("Lcom/example/DataHandler;->handle(Ljava/lang/String;)V", "Override in subclass"),
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:630-655](), [jeb-mcp/src/jeb_mcp/server_generated.py:137-151]()

---

## Class Introspection

### get_superclass

**Signature:**
```python
@mcp.tool()
def get_superclass(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> str
```

**Description:**  
Retrieves the superclass (parent class) signature for the specified class.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `str` - Superclass signature, or `None` if class not found or has no superclass

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:658-672]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:154-165]()

**Example Usage:**
```python
superclass = mcp.call_tool(
    "get_superclass",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: "Landroid/app/Activity;"
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:658-672](), [jeb-mcp/src/jeb_mcp/server_generated.py:154-165]()

### get_interfaces

**Signature:**
```python
@mcp.tool()
def get_interfaces(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> list[str]
```

**Description:**  
Retrieves all interface signatures implemented by the specified class.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `list[str]` - List of interface signatures, or empty list if none

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:675-694]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:168-179]()

**Example Usage:**
```python
interfaces = mcp.call_tool(
    "get_interfaces",
    "/path/to/app.apk",
    "Lcom/example/NetworkManager;"
)
# Returns: ["Ljava/io/Closeable;", "Ljava/lang/Runnable;"]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:675-694](), [jeb-mcp/src/jeb_mcp/server_generated.py:168-179]()

### get_class_methods

**Signature:**
```python
@mcp.tool()
def get_class_methods(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> list[str]
```

**Description:**  
Retrieves all method signatures defined in the specified class (excluding inherited methods).

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `list[str]` - List of fully-qualified method signatures

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:697-717]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:182-193]()

**Example Usage:**
```python
methods = mcp.call_tool(
    "get_class_methods",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: [
#   "Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V",
#   "Lcom/example/MainActivity;->onResume()V",
#   "Lcom/example/MainActivity;->initViews()V",
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:697-717](), [jeb-mcp/src/jeb_mcp/server_generated.py:182-193]()

### get_class_fields

**Signature:**
```python
@mcp.tool()
def get_class_fields(
    filepath: Annotated[str, "full apk file path."],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"]
) -> list[str]
```

**Description:**  
Retrieves all field signatures defined in the specified class (excluding inherited fields).

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature

**Returns:** `list[str]` - List of fully-qualified field signatures

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:720-740]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:196-207]()

**Example Usage:**
```python
fields = mcp.call_tool(
    "get_class_fields",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;"
)
# Returns: [
#   "Lcom/example/MainActivity;->mTextView:Landroid/widget/TextView;",
#   "Lcom/example/MainActivity;->mHandler:Landroid/os/Handler;",
#   "Lcom/example/MainActivity;->TAG:Ljava/lang/String;",
#   ...
# ]
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:720-740](), [jeb-mcp/src/jeb_mcp/server_generated.py:196-207]()

---

## Refactoring Operations

These methods modify the APK's metadata within JEB's analysis database. Changes are **not** saved to disk automatically.

### rename_class_name

**Signature:**
```python
@mcp.tool()
def rename_class_name(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified signature e.g. Lcom/abc/Foo;"],
    new_class_name: Annotated[str, "new name without package, e.g. 'MyNewClass'"]
) -> bool
```

**Description:**  
Renames a class within JEB's analysis database. The new name should be the simple class name only (no package prefix or type suffix).

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature to rename
- `new_class_name` (str): New simple class name (e.g., `"MyNewClass"`, not `"Lcom/example/MyNewClass;"`)

**Returns:** `bool` - `True` if rename succeeded, `False` if class not found or operation failed

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:743-759]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:210-233]()

**Example Usage:**
```python
success = mcp.call_tool(
    "rename_class_name",
    "/path/to/app.apk",
    "Lcom/example/a;",
    "LoginManager"
)
# Returns: True
# Class is now known as "LoginManager" in JEB (displayed as Lcom/example/LoginManager;)
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:743-759](), [jeb-mcp/src/jeb_mcp/server_generated.py:210-233]()

### rename_method_name

**Signature:**
```python
@mcp.tool()
def rename_method_name(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified class signature e.g. Lcom/abc/Foo;"],
    method_signature: Annotated[str, "fully-qualified method signature e.g. Lcom/abc/Foo;->bar(I)V"],
    new_method_name: Annotated[str, "new name without parameters, e.g. 'myNewMethod'"]
) -> bool
```

**Description:**  
Renames a method within JEB's analysis database. The method is located by iterating through all methods in the class and comparing signatures.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature containing the method
- `method_signature` (str): Fully-qualified method signature to rename
- `new_method_name` (str): New simple method name (e.g., `"processData"`, not including parameters)

**Returns:** `bool` - `True` if rename succeeded, `False` if class or method not found

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:762-784]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:236-268]()

**Example Usage:**
```python
success = mcp.call_tool(
    "rename_method_name",
    "/path/to/app.apk",
    "Lcom/example/MainActivity;",
    "Lcom/example/MainActivity;->a(Ljava/lang/String;)V",
    "sendAnalytics"
)
# Returns: True
# Method now displayed as Lcom/example/MainActivity;->sendAnalytics(Ljava/lang/String;)V
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:762-784](), [jeb-mcp/src/jeb_mcp/server_generated.py:236-268]()

### rename_class_field

**Signature:**
```python
@mcp.tool()
def rename_class_field(
    filepath: Annotated[str, "full apk file path"],
    class_signature: Annotated[str, "fully-qualified class signature e.g. Lcom/abc/Foo;"],
    field_signature: Annotated[str, "fully-qualified field signature e.g. Lcom/abc/Foo;->flag1:Z"],
    new_field_name: Annotated[str, "new name without type, e.g. 'myNewField'"]
) -> bool
```

**Description:**  
Renames a field within JEB's analysis database. The field is located by iterating through all fields in the class and comparing signatures.

**Parameters:**
- `filepath` (str): Absolute path to APK file
- `class_signature` (str): Fully-qualified class signature containing the field
- `field_signature` (str): Fully-qualified field signature to rename
- `new_field_name` (str): New simple field name (e.g., `"isEnabled"`, not including type)

**Returns:** `bool` - `True` if rename succeeded, `False` if class or field not found

**Implementation:** [jeb-mcp/src/jeb_mcp/MCP.py:787-811]()  
**Tool Definition:** [jeb-mcp/src/jeb_mcp/server_generated.py:271-302]()

**Example Usage:**
```python
success = mcp.call_tool(
    "rename_class_field",
    "/path/to/app.apk",
    "Lcom/example/Config;",
    "Lcom/example/Config;->a:Z",
    "isDebugMode"
)
# Returns: True
# Field now displayed as Lcom/example/Config;->isDebugMode:Z
```

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:787-811](), [jeb-mcp/src/jeb_mcp/server_generated.py:271-302]()

---

## Signature Format Reference

Java-style internal addresses are used throughout the API to identify code entities. This format is standard in DEX/Dalvik bytecode analysis.

### Format Components

```mermaid
graph TB
    subgraph "Package Name"
        P1["Original: com.example.app"]
        P2["Internal: Lcom/example/app/"]
        P1 --> P2
    end
    
    subgraph "Class/Type Name"
        C1["Original: MainActivity"]
        C2["Internal: Lcom/example/app/MainActivity;"]
        C1 --> C2
    end
    
    subgraph "Method Signature"
        M1["Original: void onCreate(Bundle b)"]
        M2["Internal: Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V"]
        M1 --> M2
    end
    
    subgraph "Field Signature"
        F1["Original: boolean mFlag"]
        F2["Internal: Lcom/example/app/MainActivity;->mFlag:Z"]
        F1 --> F2
    end
```

### Type Encoding

| Java Type | Internal Encoding | Example |
|-----------|------------------|---------|
| `void` | `V` | Return type of `onCreate(Bundle)V` |
| `boolean` | `Z` | Field type in `mFlag:Z` |
| `byte` | `B` | Parameter in `write(B)V` |
| `char` | `C` | Parameter in `charAt(I)C` |
| `short` | `S` | Field in `mShort:S` |
| `int` | `I` | Parameter in `add(II)I` |
| `long` | `J` | Parameter in `sleep(J)V` |
| `float` | `F` | Field in `mFloat:F` |
| `double` | `D` | Parameter in `sqrt(D)D` |
| `ClassName` | `Lpackage/path/ClassName;` | `Ljava/lang/String;` |
| `ClassName[]` | `[Lpackage/path/ClassName;` | `[Ljava/lang/Object;` |
| `int[]` | `[I` | Parameter in `sort([I)V` |
| `int[][]` | `[[I` | Multi-dimensional array |

### Complete Examples

**Package:**
```
com.example.app  →  Lcom/example/app/
```

**Class:**
```
com.example.app.MainActivity  →  Lcom/example/app/MainActivity;
```

**Method with No Parameters:**
```
void onResume()  →  Lcom/example/app/MainActivity;->onResume()V
```

**Method with Primitive Parameters:**
```
int add(int x, int y)  →  Lcom/example/app/Calculator;->add(II)I
```

**Method with Object Parameters:**
```
void onCreate(Bundle savedInstanceState)  
→  Lcom/example/app/MainActivity;->onCreate(Landroid/os/Bundle;)V
```

**Method with Mixed Parameters:**
```
String format(int code, String template, Object[] args)
→  Lcom/example/app/Formatter;->format(ILjava/lang/String;[Ljava/lang/Object;)Ljava/lang/String;
```

**Field - Primitive Type:**
```
boolean mFlag  →  Lcom/example/app/Config;->mFlag:Z
```

**Field - Object Type:**
```
TextView mTextView  →  Lcom/example/app/MainActivity;->mTextView:Landroid/widget/TextView;
```

**Field - Array Type:**
```
String[] mItems  →  Lcom/example/app/ListManager;->mItems:[Ljava/lang/String;
```

### Common Pitfalls

| Incorrect | Correct | Note |
|-----------|---------|------|
| `com.example.MainActivity` | `Lcom/example/MainActivity;` | Missing `L` prefix and `;` suffix |
| `Lcom.example.MainActivity;` | `Lcom/example/MainActivity;` | Use `/` not `.` in path |
| `Lcom/example/MainActivity` | `Lcom/example/MainActivity;` | Missing `;` terminator |
| `MainActivity;->onCreate(Bundle)V` | `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V` | Need fully qualified class and parameter types |
| `onCreate(Landroid/os/Bundle;)` | `Lcom/example/MainActivity;->onCreate(Landroid/os/Bundle;)V` | Missing class prefix and return type |

**Sources:** [jeb-mcp/src/jeb_mcp/MCP.py:528-533](), [jeb-mcp/src/jeb_mcp/server_generated.py:80-86](), [jeb-mcp/src/jeb_mcp/server_generated.py:104-109]()

---

## API Method Summary Table

| Method | Category | Parameters | Return Type | Write Operation |
|--------|----------|------------|-------------|-----------------|
| `ping` | Connectivity | None | `str` | No |
| `get_manifest` | Manifest | `filepath` | `str` | No |
| `get_all_exported_activities` | Manifest | `filepath` | `list[str]` | No |
| `get_exported_activities_count` | Manifest | `filepath` | `int` | No |
| `get_an_exported_activity_by_index` | Manifest | `filepath`, `index` | `str` | No |
| `get_method_decompiled_code` | Decompilation | `filepath`, `method_signature` | `str` | No |
| `get_class_decompiled_code` | Decompilation | `filepath`, `class_signature` | `str` | No |
| `get_method_callers` | Navigation | `filepath`, `method_signature` | `list[tuple]` | No |
| `get_method_overrides` | Navigation | `filepath`, `method_signature` | `list[tuple]` | No |
| `get_superclass` | Introspection | `filepath`, `class_signature` | `str` | No |
| `get_interfaces` | Introspection | `filepath`, `class_signature` | `list[str]` | No |
| `get_class_methods` | Introspection | `filepath`, `class_signature` | `list[str]` | No |
| `get_class_fields` | Introspection | `filepath`, `class_signature` | `list[str]` | No |
| `rename_class_name` | Refactoring | `filepath`, `class_signature`, `new_class_name` | `bool` | **Yes** |
| `rename_method_name` | Refactoring | `filepath`, `class_signature`, `method_signature`, `new_method_name` | `bool` | **Yes** |
| `rename_class_field` | Refactoring | `filepath`, `class_signature`, `field_signature`, `new_field_name` | `bool` | **Yes** |

**Sources:** [jeb-mcp/src/jeb_mcp/server_generated.py:1-303](), [jeb-mcp/src/jeb_mcp/MCP.py:327-812]()

---

