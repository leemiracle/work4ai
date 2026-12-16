<!-- source: DeepWiki mcp.deepwiki.com · repo iddoeldor/frida-snippets · page 6 Memory Operations · fetched 2026-11-16 -->

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the memory manipulation capabilities in the Frida Snippets repository, including scanning, watching, and dumping memory. These operations are essential tools for dynamic analysis, reverse engineering, and security testing.

## Overview

The Frida Snippets repository provides three primary memory manipulation techniques:

1. **One-time Watchpoints**: Monitor when specific memory addresses are accessed
2. **Memory Segment Dumping**: Extract memory regions to files for analysis
3. **Memory Scanning**: Search through process memory for specific patterns or strings

These techniques help identify how applications handle sensitive data in memory, locate security vulnerabilities, and analyze runtime behavior without source code access.

## One-time Watchpoint

The one-time watchpoint technique lets you monitor when a specific memory address is accessed by intercepting the access through an exception handler.

```mermaid
flowchart TD
    A["Process.setExceptionHandler"] --> B["Interceptor.attach()"]
    B --> C["Memory.protect(address, '---')"]
    C --> D["Application accesses memory"]
    D --> E["Exception triggered"]
    E --> F["Log access details"]
    F --> G["Restore permissions"]
    G --> H["Continue execution"]
```

The implementation works by:
1. Setting up an exception handler to catch memory access violations
2. Removing all permissions from the target memory address
3. When memory is accessed, logging detailed context information
4. Restoring permissions to allow execution to continue

```javascript
Process.setExceptionHandler(function(exp) {
  console.warn(JSON.stringify(Object.assign(exp, { 
    _lr: DebugSymbol.fromAddress(exp.context.lr), 
    _pc: DebugSymbol.fromAddress(exp.context.pc) 
  }), null, 2));
  Memory.protect(exp.memory.address, Process.pointerSize, 'rw-');
  return true; // continue execution
});

Interceptor.attach(funcPtr, {
  onEnter: function (args) {
    console.log('onEnter', JSON.stringify({
      x2: this.context.x2,
      mprotect_ret: Memory.protect(this.context.x2, 2, '---'),
      errno: this.errno
    }, null, 2));
  },
  onLeave: function (retval) {
    console.log('onLeave');
  }
});
```

This technique is particularly useful for:
- Identifying which functions access sensitive data
- Debugging memory corruption issues
- Understanding memory access patterns in complex applications
- Capturing the full context (registers, call stack) when memory is accessed

Sources: [README.md:247-271]()

## Dump Memory Segments

The memory dumping feature allows you to extract memory segments with specific protection flags (e.g., readable and writable) to files for offline analysis.

```mermaid
flowchart LR
    A["Process.enumerateRanges('rw-')"] --> B["onMatch callback"]
    B --> C["Create file with base address name"]
    C --> D["Read memory content"]
    D --> E["Write to file"]
    E --> F["Log memory details"]
```

The implementation:

```javascript
Process.enumerateRanges('rw-', {
  onMatch: function (range) {
    var fname = `/sdcard/${range.base}_dump`;
    var f = new File(fname, 'wb');
    f.write(instance.base.readByteArray(instance.size));
    f.flush();
    f.close();
    console.log(`base=${range.base} size=${range.size} prot=${range.protection} fname=${fname}`);
  },
  onComplete: function () {}
});
```

This functionality is valuable for:
- Extracting runtime data structures
- Capturing decrypted content in memory
- Creating memory snapshots for forensic analysis
- Recovering assets or resources from memory

Sources: [README.md:2340-2354]()

## Memory Scan

The memory scanning functionality searches through process memory for specific strings or patterns and reports matches with their addresses.

```mermaid
flowchart TD
    A["Define search string"] --> B["Convert to hex pattern"]
    B --> C["Process.enumerateModulesSync()"]
    C --> D["For each module"]
    D --> E["Memory.scanSync()"]
    E --> F{"Matches found?"}
    F -->|"Yes"| G["Log module and match info"]
    F -->|"No"| H["Continue to next module"]
    D --> I["Handle exceptions"]
```

The repository provides two implementations for memory scanning:

### Implementation 1: Filter modules by path
```javascript
function memscan(str) {
  Process.enumerateModulesSync().filter(m => m.path.startsWith('/data')).forEach(m => {
    var pattern = str.split('').map(letter => letter.charCodeAt(0).toString(16)).join(' ');
    try {
      var res = Memory.scanSync(m.base, m.size, pattern);
      if (res.length > 0)
        console.log(JSON.stringify({m, res}));
    } catch (e) {
      console.warn(e);
    }
  });
}
```

### Implementation 2: Scan all modules
```javascript
var memscn = function (str) {
  Process.enumerateModulesSync().forEach(function (m) {
    var pattern = str.split('').map(function (l) { return l.charCodeAt(0).toString(16) }).join(' ');
    try {
      var res = Memory.scanSync(m.base, m.size, pattern);
      if (res.length > 0)
        console.log(JSON.stringify({m, res}, null, 2));
    } catch (e) {
      console.warn(e);
    }
  });
}
```

Key differences between implementations:
- First implementation filters modules to app-specific paths (starting with '/data')
- Second implementation scans all loaded modules
- Both handle exceptions that might occur during scanning
- Both convert search strings to hex patterns for use with `Memory.scanSync`

This technique is useful for:
- Finding sensitive data like credentials or tokens
- Locating encryption keys in memory
- Identifying specific data structures
- Discovering hardcoded secrets

Sources: [README.md:2365-2396]()

## Integration with Other Frida Capabilities

Memory operations can be combined with other Frida features for more comprehensive analysis:

```mermaid
flowchart LR
    subgraph "Memory Operations"
        A["One-time Watchpoint"]
        B["Dump Memory Segments"]
        C["Memory Scan"]
    end
    
    subgraph "Core Frida Features"
        D["Interceptor.attach()"]
        E["Java.perform()"]
        F["Module.findExportByName()"]
    end
    
    D -->|"Triggers"| A
    D -->|"Initiates"| B
    E -->|"Provides context"| C
    F -->|"Identifies targets"| A
    C -->|"Finds addresses for"| A
    A -->|"Identifies regions for"| B
```

Common integration patterns include:
1. Using memory scanning to locate sensitive data
2. Setting watchpoints on those addresses to monitor access
3. Dumping memory regions when important functions execute

## Practical Examples

### Finding and Monitoring Sensitive Data

This workflow combines all three memory operations to find and monitor sensitive data:

1. **Step 1: Scan memory for sensitive data**
```javascript
Java.perform(function() {
  memscan("password=");
  memscan("api_key=");
});
```

2. **Step 2: Set watchpoint on addresses found during scanning**
```javascript
var sensitiveAddr = ptr("0x12345678"); // Address from scan result
Process.setExceptionHandler(function(exp) {
  console.log("Access to sensitive data detected:");
  console.log(Thread.backtrace(exp.context, Backtracer.ACCURATE)
    .map(DebugSymbol.fromAddress).join("\n"));
  Memory.protect(exp.memory.address, Process.pointerSize, 'rw-');
  return true;
});
Memory.protect(sensitiveAddr, 64, '---');
```

3. **Step 3: Dump memory when sensitive data is accessed**
```javascript
Interceptor.attach(suspiciousFunctionPtr, {
  onLeave: function(retval) {
    console.log("Dumping memory segments after suspicious function call");
    Process.enumerateRanges('rw-', {
      onMatch: function(range) {
        if (range.size > 1024 && range.size < 1024*1024) {
          var filename = '/data/local/tmp/dump_' + range.base;
          var file = new File(filename, 'wb');
          file.write(range.base.readByteArray(range.size));
          file.close();
        }
      }
    });
  }
});
```

### Analyzing Cryptographic Operations

This example monitors a cryptographic function and extracts keys and data:

```javascript
Interceptor.attach(Module.findExportByName("libcrypto.so", "AES_decrypt"), {
  onEnter: function(args) {
    this.inputAddr = args[0];
    this.outputAddr = args[1];
    this.keyAddr = args[2];
    
    // Dump the encryption key
    console.log("AES Key: " + hexdump(this.keyAddr, { length: 16 }));
  },
  onLeave: function(retval) {
    // Dump the decrypted output
    console.log("Decrypted data: " + hexdump(this.outputAddr, { length: 32 }));
    
    // Set watchpoint to see who accesses the decrypted data
    Memory.protect(this.outputAddr, 32, '---');
  }
});
```

## Memory Components Relationship

The following diagram shows how the different memory operations relate to each other and to the memory components in a target application:

```mermaid
flowchart TD
    subgraph "Target Application Memory"
        A["Code Segment (.text)"]
        B["Data Segment (.data)"]
        C["Heap Memory"]
        D["Stack Memory"]
    end
    
    subgraph "Frida Memory Operations"
        E["One-time Watchpoint"]
        F["Memory Segment Dumping"]
        G["Memory Scan"]
    end
    
    G -->|"Finds patterns in"| A
    G -->|"Searches"| B
    G -->|"Locates runtime data in"| C
    
    E -->|"Monitors access to"| B
    E -->|"Tracks changes in"| C
    
    F -->|"Extracts"| B
    F -->|"Dumps"| C
    F -->|"Captures"| D
```

## Best Practices

### Performance Optimization

1. **Filter Memory Regions**: When dumping or scanning memory, narrow your focus:

```javascript
Process.enumerateRanges('rw-', {
  onMatch: function(range) {
    // Only process regions of reasonable size
    if (range.size > 1024 && range.size < 1024*1024) {
      // Process region
    }
  }
});
```

2. **Target Specific Modules**: Scan only relevant modules instead of all process memory:

```javascript
var appModules = Process.enumerateModulesSync()
  .filter(m => m.path.includes('com.example.app'));
appModules.forEach(m => {
  // Scan only app-specific modules
});
```

### Error Handling

Always include error handling for memory operations, as they can fail due to protection mechanisms:

```javascript
try {
  var result = Memory.scanSync(moduleBase, moduleSize, pattern);
  // Process results
} catch (e) {
  console.error("Scan failed: " + e.message);
}
```

### Combining Techniques

For comprehensive analysis, combine memory operations with contextual information:

```javascript
Interceptor.attach(targetFunc, {
  onEnter: function(args) {
    // Store function context
    this.context = { arg1: args[0], timestamp: new Date() };
  },
  onLeave: function(retval) {
    // Use stored context in memory operations
    if (this.context.arg1.toInt32() > 0) {
      memscan("confidential");
    }
  }
});
```

## Summary

Memory operations in Frida Snippets provide powerful capabilities for dynamic analysis and instrumentation:

| Operation | Primary Function | Key API | Use Cases |
|-----------|------------------|---------|-----------|
| One-time Watchpoint | Monitor memory access | `Memory.protect`, `Process.setExceptionHandler` | Tracking sensitive data access, debugging memory corruption |
| Memory Segment Dumping | Extract memory to files | `Process.enumerateRanges`, `readByteArray` | Capturing runtime data, extracting decrypted content |
| Memory Scanning | Find patterns in memory | `Memory.scanSync`, `Process.enumerateModulesSync` | Locating credentials, keys, signatures |

These techniques form a comprehensive toolkit for reverse engineering, security testing, and understanding complex application behavior at runtime.

Sources: [README.md:247-271](), [README.md:2340-2354](), [README.md:2365-2396]()

---

