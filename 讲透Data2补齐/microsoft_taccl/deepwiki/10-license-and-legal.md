<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 10 License and Legal · fetched 2026-11-22 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This page documents the license, security policies, and code of conduct that govern the TACCL project. Understanding these legal aspects is essential for both users and contributors to ensure proper usage and compliance.

## License

TACCL is released under the MIT License, a permissive open source license that allows for extensive freedom in usage while providing certain protections for the copyright holder.

```mermaid
graph TD
    TACCL["TACCL Repository"] -->|"Licensed under"| MIT["MIT License<br>(LICENSE file)"]
    MIT -->|"Covers"| Code["Source Code<br>- taccl/algorithm.py<br>- taccl/cli/*.py"]
    MIT -->|"Covers"| Examples["Example Files<br>- taccl/examples/sketch/*.json"]
    MIT -->|"Covers"| Docs["Documentation<br>- *.md files"]
    MIT -->|"Grants"| Rights["Rights:<br>- Use<br>- Copy<br>- Modify<br>- Distribute"]
    MIT -->|"Requires"| Notice["Include License &<br>Copyright Notice"]
    MIT -->|"Disclaims"| Warranty["No Warranty<br>No Liability"]
```

Sources: [LICENSE]()

### Key Terms of the MIT License

| Term | Description |
|------|-------------|
| Copyright | Copyright (c) Microsoft Corporation |
| Permissions | Use, copy, modify, publish, distribute, sublicense, and/or sell copies of the software |
| Conditions | The license and copyright notice must be included in all copies or substantial portions of the software |
| Limitations | The software is provided "as is" without warranty of any kind |
| Liability | The authors are not liable for any claims, damages, or other liability |

### License Compliance

When using TACCL code in your projects or making derivatives:

1. Include the full MIT License text from the [LICENSE]() file
2. Retain the copyright notice: "Copyright (c) Microsoft Corporation"
3. You are not required to make your own code open source, even if it incorporates TACCL code

## Security Policy

Microsoft takes the security of all its software products seriously, including the TACCL project. The security policy defined in SECURITY.md provides guidelines for reporting vulnerabilities.

```mermaid
sequenceDiagram
    participant User as "TACCL User"
    participant MSRC as "Microsoft Security<br>Response Center"
    participant Team as "TACCL Team"
    
    Note over User: "Discovers potential<br>security issue in TACCL"
    User->>MSRC: "Report vulnerability"
    Note over User,MSRC: "Follow SECURITY.md guidelines"
    Note over User,MSRC: "NOT via public GitHub issues"
    MSRC->>Team: "Forward validated report"
    Team->>Team: "Develop fix in private fork"
    Team->>Team: "Test fix against affected components"
    Team->>MSRC: "Submit patched version"
    MSRC->>User: "Coordinate disclosure"
```

Sources: [SECURITY.md]()

### Reporting Security Vulnerabilities

Security vulnerabilities should **not** be reported through public GitHub issues. Instead:

1. Report to the Microsoft Security Response Center (MSRC) at [https://msrc.microsoft.com/create-report](https://msrc.microsoft.com/create-report)
2. Or send an email to [secure@microsoft.com](mailto:secure@microsoft.com)
3. If possible, encrypt your message with MSRC's PGP key

When reporting, include as much information as possible:
- Type of issue
- Full paths of affected source files
- Steps to reproduce
- Potential impact
- Any proof-of-concept code

Microsoft follows the principle of Coordinated Vulnerability Disclosure, working with researchers to address issues before public disclosure.

## Code of Conduct

The TACCL project has adopted the Microsoft Open Source Code of Conduct to maintain a welcoming and inclusive community.

```mermaid
graph TD
    CoC["CODE_OF_CONDUCT.md"] -->|"Governs"| Interactions["TACCL Community Interactions"]
    
    Interactions -->|"When submitting"| PR["Pull Requests<br>to TACCL codebase"]
    Interactions -->|"When filing"| Issues["GitHub Issues<br>for bugs/features"]
    Interactions -->|"When reviewing"| Code["Code Reviews<br>on GitHub"]
    Interactions -->|"When discussing"| Discuss["Technical Discussions<br>in repository"]
    
    PR -->|"Expected behavior"| Respect["Respectful communication<br>& constructive feedback"]
    Issues -->|"Expected behavior"| Clear["Clear problem description<br>& civil discussion"]
    
    CoC -->|"Violations reported to"| Email["opencode@microsoft.com"]
```

Sources: [CODE_OF_CONDUCT.md]()

### Key Aspects of the Code of Conduct

- **Scope**: Applies to all spaces related to the TACCL project, including issues, pull requests, and discussions
- **Standards**: Sets expectations for respectful behavior and communication
- **Enforcement**: Violations can be reported to [opencode@microsoft.com](mailto:opencode@microsoft.com)
- **Full Document**: The complete code of conduct is available at [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/)

The code of conduct helps ensure that all participants can engage with the project in a positive and harassment-free environment.

## Trademarks and Attribution

- TACCL is developed and maintained by Microsoft Corporation
- Microsoft and any Microsoft products referenced are trademarks of the Microsoft group of companies
- Other trademarks referenced in the project belong to their respective owners

When using TACCL in academic or research contexts, please consider citing the project and its authors appropriately.

## Related Resources

- For contribution guidelines, see [Contributing](#9)

Sources: [LICENSE](), [SECURITY.md](), [CODE_OF_CONDUCT.md]()