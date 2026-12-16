<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 8 Error Handling and Troubleshooting · fetched 2026-11-16 -->

# Error Handling and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/inject_mobilenet.py](example/inject_mobilenet.py)
- [example/inject_pytorch.py](example/inject_pytorch.py)
- [example/numpy_poc.py](example/numpy_poc.py)
- [example/trace_binary.py](example/trace_binary.py)
- [fickling/exception.py](fickling/exception.py)

</details>



This document covers fickling's exception handling system, common error scenarios, debugging techniques, and troubleshooting guidance. It focuses on understanding and resolving issues that arise during pickle security analysis, file loading, and code injection operations.

For information about specific security analysis results and severity levels, see [Security Analysis System](#2.2). For runtime protection mechanisms, see [Runtime Protection Hooks](#2.4).

## Exception Hierarchy

fickling defines custom exception classes to handle specific error conditions related to pickle security and file operations. The exception system is designed to provide clear, actionable error information while maintaining security boundaries.

### Custom Exception Types

```mermaid
graph TD
    Exception["Exception<br/>(Python Built-in)"]
    UnsafeFileError["UnsafeFileError<br/>Security violation detected"]
    WrongMethodError["WrongMethodError<br/>Incorrect method usage"]
    
    Exception --> UnsafeFileError
    Exception --> WrongMethodError
    
    subgraph "Exception Details"
        UFE_Props["filepath: str<br/>info: dict<br/>Security analysis results"]
        WME_Props["msg: str<br/>Error description"]
    end
    
    UnsafeFileError --> UFE_Props
    WrongMethodError --> WME_Props
```

**Sources:** [fickling/exception.py:1-18]()

The `UnsafeFileError` is raised when security analysis detects potentially dangerous content in pickle files. It includes the file path and detailed security analysis information. The `WrongMethodError` indicates improper API usage or method calls.

### Exception Usage Patterns

```mermaid
graph LR
    subgraph "Security Analysis Flow"
        LoadFile["fickling.load()"]
        AnalyzeFile["analysis.check_safety()"]
        CheckResults["Safety Results"]
        RaiseException["UnsafeFileError"]
    end
    
    subgraph "Method Validation Flow"
        APICall["API Method Call"]
        ValidateUsage["Validate Parameters"]
        CheckMethod["Method Compatibility"]
        RaiseWrongMethod["WrongMethodError"]
    end
    
    LoadFile --> AnalyzeFile
    AnalyzeFile --> CheckResults
    CheckResults --> RaiseException
    
    APICall --> ValidateUsage
    ValidateUsage --> CheckMethod
    CheckMethod --> RaiseWrongMethod
    
    CheckResults -->|"LIKELY_SAFE"| Success["Continue Processing"]
    CheckResults -->|"SUSPICIOUS/LIKELY_UNSAFE"| RaiseException
```

**Sources:** [fickling/exception.py:1-9](), [example/numpy_poc.py:32-36]()

## Common Error Scenarios

### Security-Related Errors

| Error Type | Trigger Conditions | Example Context |
|------------|-------------------|-----------------|
| `UnsafeFileError` | Detection of malicious code patterns | Loading pickle with `os.system` calls |
| `UnsafeFileError` | ML model with unsafe imports | PyTorch model with arbitrary code execution |
| `UnsafeFileError` | Suspicious opcode sequences | Pickle attempting to bypass security |

### File Processing Errors

Common file-related issues include:

- **Invalid pickle format**: Corrupted or non-pickle files passed to fickling
- **Version compatibility**: Pickle protocol version mismatches
- **Missing dependencies**: PyTorch models without torch installation
- **File access issues**: Permission errors or missing files

### API Usage Errors

The `WrongMethodError` typically occurs in these scenarios:

- Calling methods in incorrect sequence
- Passing invalid parameters to injection methods
- Using deprecated API patterns
- Mismatched method signatures

**Sources:** [fickling/exception.py:11-18](), [example/inject_mobilenet.py:16-21]()

## Debugging and Tracing

### Execution Tracing

fickling provides comprehensive tracing capabilities for understanding pickle execution flow and debugging security issues:

```mermaid
graph TB
    subgraph "Tracing Workflow"
        BinaryInput["Binary Pickle Data"]
        LoadPickled["Pickled.load()"]
        CreateInterpreter["Interpreter(fickled)"]
        CreateTrace["Trace(interpreter)"]
        RunTrace["trace.run()"]
        GenerateAST["AST Output"]
    end
    
    subgraph "Trace Information"
        OpcodeTrace["Opcode Execution<br/>PROTO, FRAME, MARK"]
        StackTrace["Stack Operations<br/>Push/Pop Operations"]
        VariableTrace["Variable Assignments<br/>_var0, _var1, etc."]
        FunctionTrace["Function Calls<br/>__import__, getattr"]
    end
    
    BinaryInput --> LoadPickled
    LoadPickled --> CreateInterpreter
    CreateInterpreter --> CreateTrace
    CreateTrace --> RunTrace
    RunTrace --> GenerateAST
    
    RunTrace --> OpcodeTrace
    RunTrace --> StackTrace
    RunTrace --> VariableTrace
    RunTrace --> FunctionTrace
```

**Sources:** [example/trace_binary.py:12-18]()

### Debugging Workflow

The typical debugging process involves multiple layers of analysis:

```mermaid
graph LR
    subgraph "Problem Identification"
        ErrorOccurs["Exception Raised"]
        ExamineException["Examine Exception Details"]
        CheckFilepath["Verify File Path"]
        ReviewInfo["Review Security Info"]
    end
    
    subgraph "Analysis Phase"
        TraceExecution["Enable Tracing"]
        DecompileCode["Generate AST"]
        IdentifyPatterns["Identify Malicious Patterns"]
        CheckOpcodes["Analyze Opcodes"]
    end
    
    subgraph "Resolution Phase"
        ModifySafety["Adjust Safety Checks"]
        UseContextMgr["Apply Context Managers"]
        UpdateAllowlist["Update ML Allowlist"]
        DocumentFindings["Document Security Findings"]
    end
    
    ErrorOccurs --> ExamineException
    ExamineException --> CheckFilepath
    CheckFilepath --> ReviewInfo
    ReviewInfo --> TraceExecution
    
    TraceExecution --> DecompileCode
    DecompileCode --> IdentifyPatterns
    IdentifyPatterns --> CheckOpcodes
    
    CheckOpcodes --> ModifySafety
    ModifySafety --> UseContextMgr
    UseContextMgr --> UpdateAllowlist
    UpdateAllowlist --> DocumentFindings
```

**Sources:** [example/trace_binary.py:1-18](), [fickling/exception.py:7-8]()

## Troubleshooting Guide

### UnsafeFileError Resolution

When encountering `UnsafeFileError`, follow this systematic approach:

1. **Examine the security info**: The exception contains detailed analysis results
2. **Check file legitimacy**: Verify the pickle source and expected content
3. **Review detected patterns**: Understand what triggered the security warning
4. **Apply appropriate handling**: Use context managers or override settings if safe

### Tracing Malicious Behavior

For suspicious pickle files, tracing reveals the execution pattern:

```mermaid
graph TD
    subgraph "Malicious Pattern Detection"
        ImportOS["__import__('os')"]
        GetAttr["getattr(os, 'system')"]
        SystemCall["system('malicious_cmd')"]
    end
    
    subgraph "Trace Output Analysis"
        VarAssignments["_var0 = __import__('os')<br/>_var1 = getattr(_var0, 'system')<br/>_var2 = _var1('id')"]
        OpcodeSequence["STACK_GLOBAL → REDUCE → TUPLE1 → REDUCE"]
        SecurityImplications["Code Execution Detected"]
    end
    
    ImportOS --> GetAttr
    GetAttr --> SystemCall
    
    VarAssignments --> OpcodeSequence
    OpcodeSequence --> SecurityImplications
```

**Sources:** [example/trace_binary.py:83-86](), [example/numpy_poc.py:16-17]()

### ML Model Issues

PyTorch and ML model-specific troubleshooting:

| Issue | Symptoms | Resolution |
|-------|----------|------------|
| Model loading failures | Import errors, missing torch | Install required ML libraries |
| Injection failures | `WrongMethodError` on inject | Check injection method parameters |
| Format detection issues | Wrong file type identified | Use explicit format specification |

### Performance and Memory Issues

Large pickle files or complex models may cause:

- **Memory exhaustion**: Use streaming analysis for large files
- **Slow analysis**: Enable parallel processing where available
- **Timeout errors**: Increase analysis timeouts for complex files

**Sources:** [example/inject_pytorch.py:10-20](), [example/inject_mobilenet.py:28-34]()

## Best Practices for Error Handling

### Defensive Programming Patterns

```python
# Example pattern for safe pickle handling
try:
    result = fickling.load(filepath)
    safety_info = fickling.analysis.check_safety(result)
    if safety_info.severity == "LIKELY_UNSAFE":
        # Handle unsafe content appropriately
        raise UnsafeFileError(filepath, safety_info.to_dict())
except UnsafeFileError as e:
    # Log security violation and take appropriate action
    logger.warning(f"Security issue detected: {e}")
    # Implement fallback behavior
except Exception as e:
    # Handle unexpected errors
    logger.error(f"Unexpected error processing {filepath}: {e}")
```

### Context Manager Usage

Use context managers to ensure proper cleanup and security boundaries:

- Apply scoped security policies
- Ensure resources are properly released
- Maintain security state consistency
- Handle nested security contexts

### Logging and Monitoring

Implement comprehensive error logging:

- Log all `UnsafeFileError` instances with full context
- Monitor for patterns in security violations
- Track file processing performance metrics
- Maintain audit trails for security decisions

**Sources:** [fickling/exception.py:1-18](), [example/numpy_poc.py:34-35]()