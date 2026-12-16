<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-r2pipe · page 5 Examples and Tutorials · fetched 2026-11-16 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/010-to-r2.py](python/examples/010-to-r2.py)
- [python/examples/bug.py](python/examples/bug.py)
- [python/examples/libgraph.py](python/examples/libgraph.py)
- [python/examples/ls](python/examples/ls)
- [python/examples/sync/talkto.py](python/examples/sync/talkto.py)
- [python/examples/syscall/int.py](python/examples/syscall/int.py)
- [python/examples/syscall/int.r2](python/examples/syscall/int.r2)
- [python/examples/syscall/int.sh](python/examples/syscall/int.sh)
- [python/examples/test-backends.py](python/examples/test-backends.py)
- [python/examples/test.py](python/examples/test.py)
- [r2core-js/tuto/Makefile](r2core-js/tuto/Makefile)
- [r2core-js/tuto/engine.js](r2core-js/tuto/engine.js)
- [r2core-js/tuto/index.html](r2core-js/tuto/index.html)
- [r2core-js/tuto/index.js](r2core-js/tuto/index.js)
- [r2core-js/tuto/main.html](r2core-js/tuto/main.html)
- [r2core-js/tuto/make.js](r2core-js/tuto/make.js)
- [r2core-js/tuto/package.json](r2core-js/tuto/package.json)
- [r2core-js/tuto/pako.js](r2core-js/tuto/pako.js)
- [r2core-js/tuto/tuto01.yaml](r2core-js/tuto/tuto01.yaml)

</details>



This document covers the practical examples and interactive tutorial systems provided in the r2pipe repository to help users learn and implement r2pipe integration patterns. The examples range from basic usage demonstrations to advanced integration scenarios, while the tutorial system provides an interactive web-based learning environment.

For implementation details of specific language bindings, see the individual language documentation pages ([Python Implementation](#3.1), [JavaScript/NodeJS Implementation](#3.2), etc.). For core architectural concepts, refer to [Core Architecture and Concepts](#2).

## Example Categories and Use Cases

The repository provides examples across multiple categories, each demonstrating different aspects of r2pipe usage:

```mermaid
graph TD
    subgraph "Python Examples"
        A["test.py"] --> B["Basic Usage Testing"]
        C["bug.py"] --> D["Command Verification"]
        E["libgraph.py"] --> F["Dependency Analysis"]
        G["test-backends.py"] --> H["Backend Comparison"]
        I["010-to-r2.py"] --> J["Tool Integration"]
        K["syscall/int.py"] --> L["Runtime Interception"]
    end
    
    subgraph "Tutorial System"
        M["r2core-js/tuto"] --> N["Interactive Learning"]
        O["tuto01.yaml"] --> P["Tutorial Configuration"]
        Q["engine.js"] --> R["Progress Tracking"]
    end
    
    subgraph "Core Concepts"
        S["Basic r2pipe Operations"]
        T["Backend Selection"]
        U["Advanced Integration"]
        V["Real-time Analysis"]
    end
    
    B --> S
    D --> S
    H --> T
    F --> U
    J --> U
    L --> V
    N --> S
    P --> S
    R --> S
```

Sources: [python/examples/test.py:1-24](), [python/examples/bug.py:1-36](), [python/examples/libgraph.py:1-67](), [python/examples/test-backends.py:1-40](), [python/examples/010-to-r2.py:1-51](), [python/examples/syscall/int.py:1-18](), [r2core-js/tuto/tuto01.yaml:1-30](), [r2core-js/tuto/engine.js:1-60]()

## Basic Usage Examples

### Simple r2pipe Operations

The foundational examples demonstrate basic r2pipe patterns:

| Example | Purpose | Key Operations |
|---------|---------|---------------|
| `test.py` | Basic binary analysis | `r2pipe.open()`, `cmd()`, `quit()` |
| `bug.py` | Command verification | Multiple `r2pipe.open()` instances, output validation |

The `test.py` example shows the minimal r2pipe workflow:

```python
# Basic pattern from test.py
r2 = r2pipe.open(curdir + "/ls", ["-2"])
r2.cmd("aa")  # Auto-analysis
pi1 = r2.cmd("pi 1 @e:scr.color=0").strip()
r2.quit()
```

Sources: [python/examples/test.py:7-23](), [python/examples/bug.py:19-35]()

### Backend Testing Framework

The `test-backends.py` example demonstrates r2pipe's multi-backend architecture:

```mermaid
graph LR
    A["test-backends.py"] --> B["Local Process"]
    A --> C["TCP Server"]
    A --> D["HTTP Server"]
    
    B --> E["r2pipe.open('/bin/ls')"]
    C --> F["r2pipe.open('tcp://127.0.0.1:9080')"]
    D --> G["r2pipe.open('http://127.0.0.1:9090')"]
    
    E --> H["Direct Process Communication"]
    F --> I["Network Socket Communication"]
    G --> J["HTTP REST Communication"]
```

The backend testing workflow follows this pattern:
1. **Server Setup**: Launch radare2 instances with network listeners
2. **Backend Testing**: Connect using different r2pipe backends
3. **Command Verification**: Execute identical commands across all backends
4. **Cleanup**: Terminate server processes

Sources: [python/examples/test-backends.py:7-39]()

## Advanced Integration Examples

### Library Dependency Analysis

The `libgraph.py` example demonstrates advanced r2pipe usage for creating dependency graphs:

```python
# Core functions from libgraph.py
def getlibs(lib):
    return r2.syscmdj("rabin2 -lj %s" % (lib))["libs"]

def makeNode(name):
    r2.cmd("agn %s" % (filter(name)))

def makeEdge(f, t):
    r2.cmd("age %s %s" % (filter(f), filter(t)))
```

This example showcases:
- **External Tool Integration**: Using `rabin2` via `syscmdj()`
- **Graph Generation**: Building visual dependency graphs
- **Recursive Analysis**: Traversing dependency trees
- **Output Formatting**: Supporting both ASCII and DOT formats

Sources: [python/examples/libgraph.py:22-62]()

### Tool Integration Framework

The `010-to-r2.py` example bridges 010 Editor templates with radare2:

```python
# Template parsing integration
dom = pfp.parse(data_file=binfile, template_file=template)
rows = dom._pfp__show(include_offset=True)

for line in rows.split("\n"):
    # Convert 010 Editor structures to r2 flags
    flagName = "struct." + filterFlagName(fn)
    print "f " + flagName + " = " + cols[0]
```

This demonstrates:
- **External Parser Integration**: Using `pfp` library for 010 Editor templates
- **Flag Generation**: Converting structures to radare2 flags
- **Batch Processing**: Automated conversion workflows

Sources: [python/examples/010-to-r2.py:25-50]()

## Interactive Web Tutorial System

The r2core-js tutorial provides a comprehensive web-based learning environment:

```mermaid
graph TB
    subgraph "Tutorial Architecture"
        A["main.html"] --> B["User Interface"]
        C["index.js"] --> D["Core Logic"]
        E["tuto01.yaml"] --> F["Tutorial Content"]
        G["engine.js"] --> H["Progress Engine"]
        I["pako.js"] --> J["r2core.js Loading"]
    end
    
    subgraph "User Interaction Flow"
        K["loadR2Core()"] --> L["Decompress r2core.js"]
        L --> M["Initialize WASM Module"]
        M --> N["ready()"]
        N --> O["Setup Event Handlers"]
        O --> P["runCommand()"]
        P --> Q["checkLevel()"]
        Q --> R["winLevel()"]
    end
    
    subgraph "Tutorial Features"
        S["Command Input"]
        T["Output Display"] 
        U["Speech Synthesis"]
        V["Progress Tracking"]
        W["Level Validation"]
    end
    
    B --> S
    D --> T
    D --> U
    H --> V
    H --> W
```

Sources: [r2core-js/tuto/main.html:1-41](), [r2core-js/tuto/index.js:1-169](), [r2core-js/tuto/engine.js:1-60]()

### Tutorial Configuration System

The tutorial system uses YAML configuration for content management:

```yaml
# Tutorial step structure from tuto01.yaml
- title: Welcome to the radare2 web tutorial! Press 'enter' in the input box to open the crackme
  expect:
          input: o crackme
- title: To start we must learn the question mark ('?') Command that will show the list of root commands.
  expect:
          input: ?
```

Tutorial validation supports multiple expectation types:
- **Input Matching**: Exact command input validation
- **Output Matching**: Expected command output verification  
- **Pattern Matching**: Suffix-based input validation (`inputEndsWith`)

The `checkLevel()` function implements validation logic:

```javascript
function checkLevel(inp, out) {
	var e = tutorial[level].expect;
	if (e.input) {
		return inp.trim() == e.input;
	}
	if (e.inputEndsWith) {
		return inp.trim().endsWith(e.inputEndsWith);
	}
	if (e.output) {
		return out.trim() == e.output;
	}
	return false;
}
```

Sources: [r2core-js/tuto/tuto01.yaml:6-30](), [r2core-js/tuto/engine.js:27-41]()

### Web Assembly Integration

The tutorial system loads radare2 as a WebAssembly module:

```javascript
// r2core.js loading and initialization
function loadR2Core() {
    var xhr = new XMLHttpRequest();
    xhr.open('GET', 'r2core.js.gz', true);
    xhr.responseType = 'arraybuffer';
    // Decompress using pako.js
    var res = pako.inflate(myBlob);
    // Execute as JavaScript
    var script = document.createElement('script');
    script.innerText = binaryString;
    document.head.appendChild(script);
}

function ready() {
    // Initialize WASM functions
    r2.cmd = Module.cwrap('r2_asmjs_cmd', 'string', ['number', 'string']);
    r2.openurl = Module.cwrap('r2_asmjs_openurl', 'void', ['number', 'string']);
}
```

This enables:
- **Browser-native radare2**: Full radare2 functionality in web browsers
- **No Server Dependencies**: Completely client-side execution
- **Interactive Learning**: Real-time command execution and feedback

Sources: [r2core-js/tuto/index.js:12-40](), [r2core-js/tuto/index.js:109-118]()

## Runtime Analysis Examples

### Syscall Interception

The syscall examples demonstrate runtime analysis capabilities:

```mermaid
graph LR
    A["int.r2"] --> B["Configure ESIL Environment"]
    B --> C["Load Binary Data"]
    C --> D["Set Interrupt Handler"]
    D --> E["int.py"]
    
    E --> F["Intercept INT 0x80"]
    F --> G["Parse System Call"]
    G --> H["Extract Parameters"]
    H --> I["Generate Output"]
    
    subgraph "Handler Logic"
        J["Exit Syscall (eax=1)"]
        K["Write Syscall (eax=4)"]
        L["INT3 Breakpoint"]
    end
    
    F --> J
    F --> K  
    F --> L
```

The interrupt handler processes different syscall types:

```python
# Syscall processing from int.py
r2p = r2pipe.open()
num = int(sys.argv[1])
if num == 0x80:
    r = r2p.cmdj("arj")  # Get registers as JSON
    if r["eax"] == 1:    # Exit syscall
        print "[SYSCALL EXIT] %d" % (r["ebx"])
    elif r["eax"] == 4:  # Write syscall
        msg = r2p.cmd("psz %d@%d" % (r["edx"], r["ecx"]))
        print "[WRITE SYSCALL] ==> %s" % (msg)
```

The configuration integrates Python handlers with radare2's ESIL emulation:

```
# From int.r2 - ESIL interrupt configuration
e asm.arch=x86
e asm.bits=32
"e cmd.esil.intr=#!pipe python int.py"
aei    # Initialize ESIL
10aes  # Execute 10 ESIL steps
```

Sources: [python/examples/syscall/int.py:5-17](), [python/examples/syscall/int.r2:1-10]()

## Tutorial Development Framework

The tutorial system provides a framework for creating interactive learning experiences:

### Build System Integration

```javascript
// Build process from make.js
const YAML = require('yamljs');
console.log('var tutorial = ' + JSON.stringify(YAML.parseFile('tuto01.yaml'), null, '  ') + ';');
```

The build system:
1. **Content Compilation**: Converts YAML to JavaScript objects
2. **Dependency Management**: Handles external libraries via npm
3. **Asset Processing**: Manages compression and loading of r2core.js

### Extensibility Framework

Tutorial developers can extend the system by:
- **Adding Validation Types**: Extending `checkLevel()` function
- **Custom Content**: Creating new YAML tutorial configurations  
- **Enhanced Interactions**: Adding new command processing logic
- **Visual Enhancements**: Modifying the HTML/CSS interface

Sources: [r2core-js/tuto/make.js:1-3](), [r2core-js/tuto/package.json:6-8](), [r2core-js/tuto/Makefile:1-6]()

---

