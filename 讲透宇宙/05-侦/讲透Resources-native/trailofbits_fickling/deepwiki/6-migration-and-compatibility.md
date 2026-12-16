<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 6 Migration and Compatibility · fetched 2026-11-16 -->

# Migration and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/pickle.py](fickling/pickle.py)

</details>



This document covers version compatibility, breaking changes, and migration paths for the fickling library. It provides guidance for users upgrading between versions and handling deprecated functionality.

For detailed step-by-step migration instructions for the module rename, see [Module Deprecation Guide](#6.1).

## Overview of Breaking Changes

The primary compatibility concern in fickling's development history is the major module reorganization that occurred in version 0.0.8, where the core module `fickling.pickle` was renamed to `fickling.fickle` to avoid naming conflicts with Python's standard library `pickle` module.

### Major Module Rename (v0.0.8)

The most significant breaking change affects the core module import path:

| Before v0.0.8 | After v0.0.8 |
|---------------|--------------|
| `from fickling.pickle import *` | `from fickling.fickle import *` |
| `import fickling.pickle` | `import fickling.fickle` |

## Migration Timeline

```mermaid
timeline
    title "fickling Migration Timeline"
    section Pre v0.0.8
        Legacy Module : fickling.pickle
                      : Core functionality
                      : Full API available
    section v0.0.8
        Deprecation Warning : fickling.pickle deprecated
                           : fickling.fickle introduced
                           : Backward compatibility maintained
    section Future Release
        Module Removal : fickling.pickle removed
                      : fickling.fickle only
                      : Breaking change
```

Sources: [fickling/pickle.py:5-10]()

## Current Compatibility Layer

The current implementation maintains backward compatibility through a deprecation wrapper that preserves existing functionality while warning users about the impending change.

### Deprecation Implementation

```mermaid
graph TD
    UserCode["User Code<br/>import fickling.pickle"]
    DepWrapper["fickling.pickle<br/>Deprecation Wrapper"]
    Warning["DeprecationWarning<br/>stacklevel=2"]
    CoreModule["fickling.fickle<br/>Core Implementation"]
    
    UserCode --> DepWrapper
    DepWrapper --> Warning
    DepWrapper --> CoreModule
    
    DepWrapper --> UserCode
```

The deprecation mechanism works through a simple import redirection with warning:

- All functionality from `fickling.fickle` is re-exported via `from fickling.fickle import *`
- A `DeprecationWarning` is issued with `stacklevel=2` to point to the user's import statement
- Full backward compatibility is maintained during the transition period

Sources: [fickling/pickle.py:1-11]()

## Version Compatibility Matrix

| fickling Version | fickling.pickle | fickling.fickle | Status | Python Versions |
|------------------|-----------------|-----------------|---------|-----------------|
| < 0.0.8 | ✅ Primary | ❌ N/A | Legacy | 3.7+ |
| 0.0.8+ | ⚠️ Deprecated | ✅ Primary | Transition | 3.7+ |
| Future | ❌ Removed | ✅ Only | Breaking | 3.7+ |

## Migration Impact Assessment

### Low Impact Changes
- API functionality remains identical
- No behavioral changes to core features
- Import path modification only

### Medium Impact Changes  
- Build systems and CI/CD may need updates
- Documentation and examples require revision
- IDE auto-imports may reference deprecated module

### High Impact Changes
- Future removal will break unmigrated code
- Third-party integrations must be updated
- Automated tools may need configuration changes

## Migration Process Overview

```mermaid
graph LR
    subgraph "Assessment Phase"
        Audit["Code Audit<br/>Find imports"]
        Dependencies["Check Dependencies<br/>Third-party usage"]
    end
    
    subgraph "Migration Phase"  
        Update["Update Imports<br/>pickle → fickle"]
        Test["Regression Testing<br/>Verify functionality"]
        Deploy["Deploy Changes<br/>Remove warnings"]
    end
    
    subgraph "Validation Phase"
        Monitor["Monitor Warnings<br/>Check logs"]
        Verify["Verify Operation<br/>No deprecations"]
    end
    
    Audit --> Dependencies
    Dependencies --> Update
    Update --> Test
    Test --> Deploy
    Deploy --> Monitor
    Monitor --> Verify
```

The migration process involves systematic replacement of import statements while maintaining full functionality testing throughout the transition.

Sources: [fickling/pickle.py:5-10]()

## Compatibility Best Practices

### For Library Users
- Update imports proactively before the deprecation deadline
- Test applications thoroughly after migration  
- Monitor deprecation warnings in logs
- Pin fickling versions if immediate migration is not feasible

### For Library Developers
- Use the new `fickling.fickle` module in new code
- Avoid depending on the deprecated `fickling.pickle` module
- Document the migration requirement for downstream users
- Consider version constraints in dependency specifications

### For CI/CD Systems
- Configure warning detection for deprecation messages
- Update automated import checking tools
- Validate that no deprecated imports remain in production deployments
- Plan staged rollouts to validate compatibility

Sources: [fickling/pickle.py:1-11]()

---

