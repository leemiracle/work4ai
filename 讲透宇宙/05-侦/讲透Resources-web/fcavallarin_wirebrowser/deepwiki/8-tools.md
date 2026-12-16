<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 8 Tools · fetched 2026-11-16 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/utils.js](src/app/utils.js)

</details>



## Purpose and Scope

The Tools module provides a collection of standalone utilities for common debugging and analysis tasks. These tools assist with data transformation operations frequently needed during security testing, API debugging, and reverse engineering workflows.

The Tools module focuses on lightweight, single-purpose utilities that operate independently of the browser state. For variable substitution and dynamic data injection, see [Variables and Utilities](#6.3). For HTTP request manipulation, see [Network Interceptor](#4).

**Sources:** [README.md:128-134]()

---

## Module Architecture

The Tools module integrates into Wirebrowser's React-based UI as a standalone panel accessible from the main application interface.

```mermaid
graph TB
    subgraph "Renderer Process"
        App["App.jsx<br/>Main UI Controller"]
        ToolsUI["ToolsUI<br/>Tools Module Component"]
        
        subgraph "Tool Components"
            StringTools["String Encoding/Decoding"]
            JWTTools["JWT Operations"]
        end
    end
    
    subgraph "Utilities"
        Utils["utils.js<br/>Helper Functions"]
    end
    
    App --> ToolsUI
    ToolsUI --> StringTools
    ToolsUI --> JWTTools
    
    StringTools --> Utils
    JWTTools --> Utils
    
    style ToolsUI fill:#f9f9f9
```

**Sources:** [README.md:128-134](), Architecture Diagram 1

---

## Available Tools

The Tools module provides two primary categories of utilities:

| Tool Category | Operations | Use Cases |
|--------------|------------|-----------|
| **String Encoding/Decoding** | Multiple encoding formats | Decode obfuscated data, prepare payloads, analyze encoded parameters |
| **JWT Operations** | Create, verify, decode JWTs | Token manipulation, authentication testing, session analysis |

**Sources:** [README.md:128-134]()

### String Encoding and Decoding

The string transformation tools support multiple encoding formats commonly encountered during debugging and security analysis:

**Common Formats:**
- Base64 encoding/decoding
- URL encoding/decoding (percent encoding)
- Hexadecimal encoding/decoding
- HTML entity encoding/decoding

These tools operate on string inputs and produce immediate transformations without requiring browser interaction or page state.

**Typical Workflows:**
1. Copy encoded data from intercepted requests (see [Network Interceptor](#4))
2. Decode using the appropriate format in Tools
3. Analyze or modify the decoded content
4. Re-encode for injection or replay

**Sources:** [README.md:128-134]()

### JWT (JSON Web Token) Operations

The JWT toolset provides three core operations for working with JSON Web Tokens:

```mermaid
graph LR
    subgraph "JWT Operations"
        Create["Create JWT<br/>Sign with secret"]
        Verify["Verify JWT<br/>Validate signature"]
        Decode["Decode JWT<br/>Extract payload"]
    end
    
    Input["Token or Claims"] --> Create
    Create --> Output["Signed JWT"]
    
    JWT["JWT String"] --> Verify
    Verify --> Status["Valid/Invalid"]
    
    JWT --> Decode
    Decode --> Claims["Header + Payload"]
    
    style Create fill:#f9f9f9
    style Verify fill:#f9f9f9
    style Decode fill:#f9f9f9
```

**Create JWT:**
- Define header and payload claims
- Specify signing algorithm (HS256, RS256, etc.)
- Provide secret or private key
- Generate signed token

**Verify JWT:**
- Input existing JWT string
- Provide verification key
- Validate signature and expiration
- Return validity status

**Decode JWT:**
- Parse JWT structure (header.payload.signature)
- Extract and display header claims
- Extract and display payload claims
- No signature verification performed (display-only)

**Common Use Cases:**
- Test authentication bypass by modifying token claims
- Analyze session tokens captured via network interception
- Generate test tokens for API endpoint testing (see [API Collection](#7))
- Verify token signatures during security assessments

**Sources:** [README.md:128-134]()

---

## Integration with Other Modules

The Tools module operates independently but complements other Wirebrowser features:

```mermaid
graph TB
    Network["Network Interceptor<br/>Captures encoded data"]
    Tools["Tools Module<br/>Transforms data"]
    API["API Collection<br/>Uses transformed data"]
    Automation["Automation Scripts<br/>Programmatic transforms"]
    
    Network -->|"Extract encoded<br/>headers/bodies"| Tools
    Tools -->|"Decoded/encoded<br/>data"| API
    Tools -.alternative.-> Automation
    
    Variables["Global Variables<br/>Store transformed values"]
    Tools -->|"Manual copy"| Variables
    Variables --> API
    Variables --> Automation
    
    style Tools fill:#f9f9f9
```

**Integration Points:**

| Source Module | Tools Usage | Target Module |
|--------------|-------------|---------------|
| Network Interceptor | Decode captured Authorization headers, cookies, or request bodies | API Collection or manual analysis |
| API Collection | Encode request bodies or headers before sending | Network Interceptor for execution |
| Automation | Alternative to manual encoding (scripts can use `Utils` functions) | Page scripts or Puppeteer scripts |

**Sources:** [README.md:128-134](), Architecture Diagram 2

---

## Comparison with Automation Utils

The Tools module provides **manual, UI-based** transformations, while the Automation module offers **programmatic** transformations:

| Aspect | Tools Module | Automation Utils |
|--------|-------------|------------------|
| Execution | Manual, single operations via UI | Automated, script-driven |
| Context | Stateless transformations | Can access browser state, pages, variables |
| Use Case | Quick encode/decode during analysis | Repeatable workflows, dynamic processing |
| API Access | No programmatic API | `Utils.getVar()`, HTTP helpers available |

For programmatic encoding/decoding within automation scripts, see [Variables and Utilities](#6.3). The `Utils` object provided to automation scripts includes helper functions that can perform similar transformations in code.

**Sources:** [README.md:128-134](), [src/app/utils.js:1-298]()

---

## Common Workflows

### Workflow 1: Decode and Modify API Token

```mermaid
sequenceDiagram
    participant User
    participant Network as Network Interceptor
    participant Tools as Tools Module
    participant API as API Collection
    
    User->>Network: "Intercept API request"
    Network->>User: "Display Authorization header"
    User->>Tools: "Paste JWT into Decode tool"
    Tools->>User: "Display claims: {userId: 123}"
    User->>Tools: "Create new JWT with userId: 456"
    Tools->>User: "Output modified token"
    User->>API: "Create request with new token"
    API->>Network: "Execute modified request"
```

**Steps:**
1. Capture request with JWT in [Network Interceptor](#4)
2. Copy JWT to Tools → Decode JWT
3. Analyze payload claims
4. Create new JWT with modified claims in Tools → Create JWT
5. Add modified token to [API Collection](#7) request
6. Execute request to test authorization bypass

**Sources:** [README.md:128-134]()

### Workflow 2: Decode Obfuscated Parameter

```mermaid
sequenceDiagram
    participant User
    participant Network as Network Interceptor
    participant Tools as Tools Module
    participant Analysis as Manual Analysis
    
    User->>Network: "View captured request"
    Network->>User: "Query param: ?data=SGVsbG8gV29ybGQ%3D"
    User->>Tools: "URL decode"
    Tools->>User: "SGVsbG8gV29ybGQ="
    User->>Tools: "Base64 decode"
    Tools->>User: "Hello World"
    User->>Analysis: "Analyze decoded content"
```

**Steps:**
1. Identify encoded parameter in [Network Interceptor](#4)
2. URL decode in Tools module
3. Recognize Base64 encoding
4. Base64 decode in Tools module
5. Analyze decoded plaintext

**Sources:** [README.md:128-134]()

---

## Technical Implementation Notes

The Tools module operates entirely in the **Renderer Process** (React UI) without requiring main process interactions for most operations. This architecture provides:

- **Immediate responsiveness:** No IPC overhead for transformations
- **Offline capability:** Encoding/decoding works without active browser session
- **Stateless design:** Each tool operation is independent

For JWT operations requiring cryptographic signing or verification, the module may use standard JavaScript crypto libraries available in the Electron renderer context.

**Sources:** Architecture Diagram 1, [src/app/utils.js:1-298]()

---

## Future Enhancements

Potential additions to the Tools module:

- **Hash Functions:** MD5, SHA-1, SHA-256 for integrity verification
- **Cryptography:** AES encryption/decryption for analyzing encrypted data
- **Text Utilities:** JSON formatting, XML parsing, regex testing
- **Timestamp Conversion:** Unix timestamp ↔ human-readable date
- **Character Encoding:** UTF-8, Latin-1, and other charset conversions

**Sources:** [README.md:128-134]()

---

