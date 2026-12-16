<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · page 10 License · fetched 2026-12-14 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms under which the minimax-coding-plan-mcp project is distributed. It explains the MIT License that governs the use, modification, and distribution of this software, and identifies where licensing information appears in the codebase.

For information about contributing to the project and development workflows, see [Contributing](#9).

---

## License Type

The minimax-coding-plan-mcp project is distributed under the **MIT License**, a permissive open-source license that allows broad freedom to use, modify, and redistribute the software with minimal restrictions.

**Sources:** [LICENSE:1](), [README.md:29-31]()

---

## License Terms

### Permissions

The MIT License grants the following permissions to any person obtaining a copy of the software:

| Permission | Description |
|------------|-------------|
| **Use** | Freedom to use the software for any purpose, including commercial applications |
| **Modify** | Right to modify the source code and create derivative works |
| **Distribute** | Ability to distribute copies of the original software |
| **Sublicense** | Permission to incorporate the software into larger works under different licenses |
| **Sell** | Right to sell copies of the software or derivative works |
| **Private Use** | Freedom to use and modify the software privately without obligation to share changes |

**Sources:** [LICENSE:5-9]()

### Conditions

The license imposes two simple conditions:

1. **Copyright Notice Preservation**: The copyright notice must be included in all copies or substantial portions of the software
2. **License Text Inclusion**: The full license text must be included with all distributed copies

**Sources:** [LICENSE:11-13]()

### Disclaimer of Warranty

The software is provided "AS IS" without any warranty. The license explicitly disclaims:

- **Warranties of MERCHANTABILITY**: No guarantee that the software is suitable for any particular purpose
- **FITNESS FOR A PARTICULAR PURPOSE**: No assurance the software meets specific requirements
- **NONINFRINGEMENT**: No warranty regarding intellectual property rights

The authors and copyright holders bear no liability for claims, damages, or other liabilities arising from the software's use.

**Sources:** [LICENSE:15-21]()

---

## Copyright Information

```
Copyright 2025 MiniMax AI.
```

This copyright notice identifies MiniMax AI as the copyright holder for the year 2025. All rights are granted under the MIT License terms.

**Sources:** [LICENSE:3]()

---

## License Distribution in Project

### License File Location

The complete license text is located at:

```
LICENSE
```

This file contains the full, unmodified MIT License text with the MiniMax AI copyright notice.

**Sources:** [LICENSE:1-22]()

### License References in Documentation

#### License File Location in Project Structure

```mermaid
graph TB
    RepoRoot["Repository Root"]
    LicenseFile["LICENSE<br/>(Full MIT License Text)"]
    ReadmeMd["README.md<br/>(License Badge)"]
    PyProject["pyproject.toml<br/>(License Metadata)"]
    
    RepoRoot --> LicenseFile
    RepoRoot --> ReadmeMd
    RepoRoot --> PyProject
    
    ReadmeMd -.->|"references via badge"| LicenseFile
    PyProject -.->|"declares license type"| LicenseFile
```

**Sources:** [README.md:29-31](), [LICENSE:1]()

#### License Badge Display

The README.md displays a license badge that links to the LICENSE file:

```markdown
<img alt="Code License" src="https://img.shields.io/badge/_Code_License-MIT-FF4040?style=flat-square&labelColor=2C3E50"/>
```

This badge serves as a visual indicator of the project's licensing terms and provides a quick reference for users browsing the repository.

**Sources:** [README.md:29-31]()

---

## License Metadata in Package Configuration

While not visible in the provided files, Python packages typically declare license information in `pyproject.toml` for package distribution. This metadata ensures that package managers and registries (PyPI, TestPyPI) can properly categorize and display the license information.

The license classifier for MIT License in Python package metadata is typically:
```toml
license = "MIT"
```

This metadata allows:
- Package registries to display license information
- Automated license compliance tools to identify license terms
- Users to filter packages by license type

**Sources:** [README.md:29-31]()

---

## License Information Flow

### How License Information is Distributed

```mermaid
graph LR
    subgraph "Source Repository"
        LicenseFile["LICENSE file"]
        ReadmeBadge["README.md badge"]
    end
    
    subgraph "Package Distribution"
        PyPIDist["PyPI Package"]
        TestPyPIDist["TestPyPI Package"]
    end
    
    subgraph "Installation Methods"
        UvxInstall["uvx minimax-coding-plan-mcp"]
        UvInstall["uv pip install"]
        DirectClone["git clone"]
    end
    
    subgraph "End User Systems"
        InstalledPkg["Installed Package<br/>(includes LICENSE)"]
        ClonedRepo["Cloned Repository<br/>(includes LICENSE)"]
    end
    
    LicenseFile -->|"included in build"| PyPIDist
    LicenseFile -->|"included in build"| TestPyPIDist
    
    PyPIDist --> UvxInstall
    PyPIDist --> UvInstall
    TestPyPIDist --> UvxInstall
    TestPyPIDist --> UvInstall
    
    UvxInstall --> InstalledPkg
    UvInstall --> InstalledPkg
    
    LicenseFile -->|"cloned with repo"| DirectClone
    DirectClone --> ClonedRepo
    
    ReadmeBadge -.->|"references"| LicenseFile
```

**Sources:** [LICENSE:1-22](), [README.md:29-31]()

---

## Compliance Guidelines

### For Users

When using minimax-coding-plan-mcp, you must:

1. **Retain the License**: Include the LICENSE file in any distributions
2. **Preserve Copyright Notice**: Keep the copyright notice intact in source distributions
3. **Include License Text**: Provide the full MIT License text with any substantial portions of the code

You are **NOT** required to:
- Open-source your own code that uses this library
- Provide attribution in runtime displays or user interfaces
- Share modifications (though contributions are welcome)

### For Contributors

When contributing to the project, you implicitly agree that your contributions will be licensed under the same MIT License. See [Contributing](#9) for the full contribution workflow.

**Sources:** [LICENSE:1-22]()

---

## Full License Text

The complete MIT License text as it appears in the project:

```
MIT License

Copyright 2025 MiniMax AI.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-22]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **License Type** | MIT License |
| **Copyright Holder** | MiniMax AI |
| **Year** | 2025 |
| **License File** | `LICENSE` in repository root |
| **Key Permissions** | Use, modify, distribute, sublicense, sell |
| **Key Conditions** | Include copyright notice and license text |
| **Warranty** | None (provided "AS IS") |
| **Liability** | None (disclaimed) |

The MIT License provides maximum flexibility for users while protecting the copyright holder from liability, making it an ideal choice for open-source infrastructure software like MCP servers.

**Sources:** [LICENSE:1-22](), [README.md:29-31]()