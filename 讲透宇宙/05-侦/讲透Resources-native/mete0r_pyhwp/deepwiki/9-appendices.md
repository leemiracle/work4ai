<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 9 Appendices · fetched 2026-11-16 -->

# Appendices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [README](README)
- [VERSION.txt](VERSION.txt)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)

</details>



## Purpose and Scope

This section provides supplementary reference material for the pyhwp project. It covers:

- **HWP Binary Specification References** (see [9.1](#9.1)) - Official documentation from Hancom Inc.
- **Security and CVE History** (see [9.2](#9.2)) - Security updates and vulnerability mitigations
- **Platform Support Matrix** (see [9.3](#9.3)) - Python versions and platform compatibility
- **Troubleshooting Guide** (see [9.4](#9.4)) - Common issues and their solutions

For information about development setup and testing infrastructure, see [Development Guide](#7). For API usage details, see [API Reference](#8).

---

## Version and Release Information

The current development version is specified in [VERSION.txt:1]().

### Release History Summary

The project maintains detailed version history in [CHANGES:1-125]() documenting feature additions, bug fixes, and security updates across 16 beta releases since version 0.1b2.

| Version | Release Date | Key Changes |
|---------|--------------|-------------|
| 0.1b16 | unreleased | CVE-2023-0286, CVE-2022-2309 security updates |
| 0.1b15 | 2020-05-30 | Support for undocumented Numbering.Kind value 6 |
| 0.1b14 | 2020-05-17 | Python 3.8 compatibility fix |
| 0.1b13 | 2020-05-17 | Replace docopt with argparse, BinData decompression workaround |
| 0.1b12 | 2019-04-08 | Python 3.x support added |
| 0.1b11 | 2019-03-21 | Remove PyCrypto, add cryptography |
| 0.1b10 | 2019-03-21 | Drop Python 2.5/2.6, prefer olefile |
| 0.1b9 | 2016-02-26 | hwp5html improvements, distdoc SHA1 fix |
| 0.1b8 | 2014-11-03 | hwp5view viewer, xml/models commands |
| 0.1b7 | 2014-01-31 | Distribution docs support |

**Sources:** [CHANGES:1-125]()

---

## Security and Dependency Evolution

### Dependency Timeline Diagram

```mermaid
graph TD
    subgraph "0.1b10 and Earlier (2019-03)"
        OLD_PY["Python 2.5, 2.6, 2.7"]
        OLD_PYCRYPTO["PyCrypto<br/>CVE-2013-7458<br/>CVE-2018-6594"]
        OLD_OLE["OleFileIO_PL"]
    end
    
    subgraph "0.1b11 (2019-03)"
        V11_PY["Python 2.7"]
        V11_CRYPT["cryptography<br/>(replaces PyCrypto)"]
        V11_OLE["olefile preferred"]
    end
    
    subgraph "0.1b12 (2019-04)"
        V12_PY["Python 2.7, 3.x"]
        V12_CRYPT["cryptography"]
        V12_OLE["olefile"]
        V12_NEW["Remove hypua2jamo<br/>Add colorlog optional"]
    end
    
    subgraph "0.1b13-15 (2020)"
        V13_PY["Python 2.7, 3.5-3.8"]
        V13_CRYPT["cryptography"]
        V13_OLE["olefile"]
        V13_PARSE["argparse replaces docopt"]
    end
    
    subgraph "0.1b16 (current)"
        CURR_PY["Python 2.7, 3.5-3.8"]
        CURR_CRYPT["cryptography >= 40.0.1<br/>CVE-2023-0286"]
        CURR_LXML["lxml >= 4.9.2<br/>CVE-2022-2309"]
        CURR_OLE["olefile >= 0.46"]
    end
    
    OLD_PY --> V11_PY
    V11_PY --> V12_PY
    V12_PY --> V13_PY
    V13_PY --> CURR_PY
    
    OLD_PYCRYPTO --> V11_CRYPT
    V11_CRYPT --> V12_CRYPT
    V12_CRYPT --> V13_CRYPT
    V13_CRYPT --> CURR_CRYPT
    
    OLD_OLE --> V11_OLE
    V11_OLE --> V12_OLE
    V12_OLE --> V13_OLE
    V13_OLE --> CURR_OLE
    
    CURR_LXML
```

**Sources:** [CHANGES:1-57]()

### Critical Security Updates

The following table summarizes security vulnerabilities addressed through dependency updates:

| CVE ID | Affected Dependency | Fixed In Version | Mitigation |
|--------|---------------------|------------------|------------|
| CVE-2023-0286 | cryptography | 0.1b16 | Requires `cryptography >= 40.0.1` |
| CVE-2022-2309 | lxml | 0.1b16 | Requires `lxml >= 4.9.2` |
| CVE-2013-7458 | PyCrypto | 0.1b11 | Removed PyCrypto entirely |
| CVE-2018-6594 | PyCrypto | 0.1b11 | Replaced with cryptography library |

**Important Note:** Version 0.1b16 includes explicit minimum version constraints to address these CVEs. Systems using earlier versions should upgrade immediately.

**Sources:** [CHANGES:7-8](), [CHANGES:43-45]()

---

## Platform and Python Version Support

### Current Support Matrix

As specified in [README:27](), the project currently supports:

```mermaid
graph LR
    subgraph "Python Interpreters"
        CPY27["CPython 2.7"]
        CPY35["CPython 3.5"]
        CPY36["CPython 3.6"]
        CPY37["CPython 3.7"]
        CPY38["CPython 3.8"]
    end
    
    subgraph "Core Dependencies"
        CRYPT["cryptography >= 40.0.1"]
        LXML["lxml >= 4.9.2"]
        OLE["olefile >= 0.46"]
    end
    
    subgraph "Optional Dependencies"
        COLOR["colorlog<br/>(for colored logging)"]
    end
    
    CPY27 --> CRYPT
    CPY35 --> CRYPT
    CPY36 --> CRYPT
    CPY37 --> CRYPT
    CPY38 --> CRYPT
    
    CPY27 --> LXML
    CPY35 --> LXML
    CPY36 --> LXML
    CPY37 --> LXML
    CPY38 --> LXML
    
    CPY27 --> OLE
    CPY35 --> OLE
    CPY36 --> OLE
    CPY37 --> OLE
    CPY38 --> OLE
    
    CPY27 -.optional.-> COLOR
    CPY35 -.optional.-> COLOR
    CPY36 -.optional.-> COLOR
    CPY37 -.optional.-> COLOR
    CPY38 -.optional.-> COLOR
```

**Sources:** [README:27-30]()

### Historical Platform Support

| Version Range | Python 2.x | Python 3.x | PyPy | Jython |
|---------------|------------|------------|------|--------|
| 0.1b2 - 0.1b9 | 2.5, 2.6, 2.7 | No | 2.0.2 | 2.5.3 |
| 0.1b10 - 0.1b11 | 2.7 only | No | Yes | No |
| 0.1b12 - present | 2.7 | 3.5, 3.6, 3.7, 3.8 | Yes | 2.7 |

**Sources:** [CHANGES:34-56]()

### Platform-Specific Notes

**Python 3.8:** Fixed in version 0.1b14 with changes to `xmldump_flat` function ([CHANGES:21]()).

**PyPy Support:** Added in version 0.1b2 ([CHANGES:124]()).

**Jython:** Supported in version 0.1b12 and later with Python 2.7 API compatibility.

---

## License and Legal Information

### Software License

The project is licensed under the **GNU Affero General Public License v3.0** (AGPLv3).

- Full license text: http://www.gnu.org/licenses/agpl-3.0.html
- Copyright holder: mete0r (2010-2023)
- License location: See [README:49-67]()

Key license terms:

```
This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
```

**Sources:** [README:49-67]()

### Disclosure and Specification References

The project was developed according to the **HWP Binary Specification 1.1** published by Hancom Inc.:

> "This program has been developed in accordance with a public document named 'HWP Binary Specification 1.1' published by Hancom Inc."

For detailed information about the HWP specification, see [9.1 HWP Binary Specification References](#9.1).

**Sources:** [README:72-74]()

---

## Documentation and Internationalization

### Multi-Language Support

The project provides full Korean (한국/조선어) translation in addition to English documentation, as evidenced by the extensive `.po` files in the codebase:

| Component | Translation Status |
|-----------|-------------------|
| Introduction | Complete ([intro.po](docs/translated/ko/LC_MESSAGES/intro.po)) |
| hwp5proc commands | Complete ([hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)) |
| Converters | Complete ([converters.po](docs/translated/ko/LC_MESSAGES/converters.po)) |
| Index pages | Complete ([index.po](docs/translated/ko/LC_MESSAGES/index.po)) |

### Documentation Locations

- Official Documentation: https://pyhwp.readthedocs.io
- Korean Documentation: https://pyhwp.readthedocs.io/ko/latest
- PyPI Distribution: https://pypi.org/project/pyhwp/
- Source Repository: https://github.com/mete0r/pyhwp
- Issue Tracker: https://github.com/mete0r/pyhwp/issues

**Sources:** [README:35-38](), [docs/translated/ko/LC_MESSAGES/intro.po:1-200]()

---

## Known Issues and Limitations

### Experimental Features

Several features are marked as experimental and subject to change:

1. **Document Conversion** (ODT, HTML, TXT) - Marked experimental in [README:10]()
2. **XML Output Format** - The `hwp5proc xml` command output format may change ([CHANGES:73](), [CHANGES:94]())
3. **hwp5view Viewer** - Experimental WebKitGTK+ viewer ([CHANGES:72]())

### Documented Workarounds

**BinData Decompression Issues:** Version 0.1b13 includes workarounds for BinData decompression problems (issues #175, #176) as noted in [CHANGES:28]().

**Undocumented Format Values:** Version 0.1b15 adds support for Numbering.Kind value of 6, which is not in the official specification ([CHANGES:14-15]()).

### Deprecation Notices

**Removed Dependencies:**
- `hypua2jamo` - Removed in 0.1b12, no automatic Hanyang PUA to Hangul Jamo conversion ([CHANGES:36-37]())
- `PyCrypto` - Removed in 0.1b11 due to CVE-2013-7458 and CVE-2018-6594 ([CHANGES:43-45]())
- `docopt` - Replaced with `argparse` in 0.1b13 ([CHANGES:27]())

**Sources:** [CHANGES:14-57](), [README:10]()

---

## Installation Methods

### PyPI Installation

```bash
# Install into virtualenv
virtualenv pyhwp
pyhwp/bin/pip install --pre pyhwp

# Install into user directory
pip install --user --pre pyhwp
```

**Note:** The `--pre` flag is required because all versions are currently beta releases.

### From Source

```bash
git clone https://github.com/mete0r/pyhwp
cd pyhwp
# See Development Guide (7) for detailed setup
```

**Sources:** [README:15-22]()

---

## Quick Troubleshooting Decision Tree

```mermaid
graph TD
    START["Issue with pyhwp?"]
    
    START --> INSTALL_Q["Installation problem?"]
    START --> SECURITY_Q["Security/CVE concern?"]
    START --> COMPAT_Q["Compatibility issue?"]
    START --> FEATURE_Q["Feature not working?"]
    
    INSTALL_Q -->|Yes| CHECK_PY["Check Python version<br/>2.7, 3.5-3.8?"]
    CHECK_PY -->|No| UPGRADE_PY["Upgrade Python"]
    CHECK_PY -->|Yes| CHECK_DEPS["Install dependencies<br/>cryptography, lxml, olefile"]
    
    SECURITY_Q -->|Yes| CHECK_VER["Check version:<br/>Using 0.1b16+?"]
    CHECK_VER -->|No| UPGRADE["Upgrade to latest:<br/>pip install --upgrade --pre pyhwp"]
    CHECK_VER -->|Yes| CHECK_DEPS_VER["Verify dependency versions:<br/>cryptography >= 40.0.1<br/>lxml >= 4.9.2"]
    
    COMPAT_Q -->|Yes| PY38["Python 3.8?"]
    PY38 -->|Yes| USE_B14["Use 0.1b14 or later"]
    PY38 -->|No| CHECK_PYPY["PyPy or Jython?"]
    CHECK_PYPY -->|Yes| USE_B12["Use 0.1b12 or later"]
    
    FEATURE_Q -->|Yes| EXPERIMENTAL["Is it experimental?<br/>(ODT, HTML, TXT, XML, view)"]
    EXPERIMENTAL -->|Yes| CHECK_DOCS["See Troubleshooting Guide<br/>(9.4)"]
    EXPERIMENTAL -->|No| FILE_ISSUE["File issue:<br/>github.com/mete0r/pyhwp/issues"]
    
    UPGRADE --> DONE["Try again"]
    CHECK_DEPS --> DONE
    CHECK_DEPS_VER --> DONE
    USE_B14 --> DONE
    USE_B12 --> DONE
    CHECK_DOCS --> DONE
    UPGRADE_PY --> DONE
    
    DONE["Resolved?"]
    DONE -->|No| FILE_ISSUE
```

**Sources:** [README:24-40](), [CHANGES:1-125]()

For detailed troubleshooting procedures, see [9.4 Troubleshooting Guide](#9.4).

---

## Contributors and Maintenance

**Primary Maintainer:** mete0r (https://github.com/mete0r)

**Contributing:**
- Issue Tracker: https://github.com/mete0r/pyhwp/issues
- Pull Requests: https://github.com/mete0r/pyhwp/pulls
- Feedbacks and contributions are welcome per [README:39]()

**Acknowledgments:**
- Hodong Kim: distdoc SHA1 offset fix in 0.1b9 ([CHANGES:67]())
- Changwoo Ryu: Distribution docs algorithm in 0.1b7 ([CHANGES:86]())

**Sources:** [README:42-44](), [CHANGES:67](), [CHANGES:86]()

---

