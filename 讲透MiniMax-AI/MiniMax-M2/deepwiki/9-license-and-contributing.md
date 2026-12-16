<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2 · page 9 License and Contributing · fetched 2026-12-14 -->

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms and contribution guidelines for the MiniMax-M2 repository. It is intended for users, developers, and organizations who wish to use, modify, or contribute to the MiniMax-M2 codebase and associated assets.

- For information about the model's architecture and technical systems, see [Model Architecture](#2).
- For deployment and usage instructions, see [Getting Started](#4).
- For API usage and message format requirements, see [API Reference](#8).

---

## Purpose and Scope

This document covers:

- The legal terms under which the MiniMax-M2 codebase and model weights are released.
- The rights and responsibilities of users and contributors.
- The process for contributing code, documentation, or other assets to the project.

It does **not** cover technical usage, deployment, or API details (see the relevant pages above).

Sources:  
[README.md:34-36]()  
[LICENSE:1-21]()

---

## License Terms

The MiniMax-M2 repository is released under the MIT License. This is a permissive open-source license that allows broad use, modification, and redistribution, subject to the following conditions:

### Key Provisions

| Provision                | Description                                                                                 |
|--------------------------|---------------------------------------------------------------------------------------------|
| Permission               | Free use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies allowed. |
| Attribution              | The copyright notice and license must be included in all copies or substantial portions.    |
| Warranty Disclaimer      | The software is provided "as is", without warranty of any kind.                             |
| Liability Disclaimer     | Authors are not liable for any claim, damages, or other liability.                          |

#### Excerpt from LICENSE

```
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

#### License Diagram

```mermaid
flowchart TD
    "MITLicense[LICENSE]" --> "User"
    "MITLicense[LICENSE]" --> "Contributor"
    "User" -->|"May use, copy, modify, merge, publish, distribute, sublicense, sell"| "Software"
    "Contributor" -->|"May submit code, docs, assets"| "Repository"
    "User" -->|"Must include LICENSE in copies"| "RedistributedSoftware"
    "MITLicense[LICENSE]" -->|"No warranty, no liability"| "AllParties"
```

Sources:  
[LICENSE:1-21]()  
[README.md:34-36]()

---

## Contributor Guidelines

Contributions to MiniMax-M2 are welcome. By submitting a contribution (code, documentation, or other assets), you agree to license your contribution under the MIT License, consistent with the rest of the repository.

### How to Contribute

1. **Fork the Repository**  
   Create a personal fork of the MiniMax-M2 repository.

2. **Create a Feature Branch**  
   Work on your changes in a separate branch.

3. **Follow Coding Standards**  
   - Write clear, maintainable code.
   - Document new features or changes.
   - Add or update tests if applicable.

4. **Submit a Pull Request**  
   - Describe your changes and their purpose.
   - Reference related issues if relevant.
   - Ensure your PR passes all CI checks.

5. **Review Process**  
   - Project maintainers will review your submission.
   - You may be asked to make revisions before merging.

6. **Attribution**  
   - Your contribution will be attributed in the repository history.

### Contact

For questions or to discuss major contributions, contact the maintainers at [model@minimax.io](mailto:model@minimax.io).

#### Contribution Workflow Diagram

```mermaid
flowchart TD
    "Contributor" -->|"Forks repo"| "PersonalFork"
    "PersonalFork" -->|"Creates feature branch"| "FeatureBranch"
    "FeatureBranch" -->|"Implements changes"| "LocalChanges"
    "LocalChanges" -->|"Submits pull request"| "PullRequest"
    "PullRequest" -->|"Reviewed by maintainers"| "Review"
    "Review" -->|"Merged if approved"| "MainRepo"
    "Review" -->|"Revision requested"| "FeatureBranch"
```

Sources:  
[README.md:137-170]()  
[LICENSE:1-21]()

---

## Mapping: Legal and Contribution Entities in the Codebase

The following diagram connects the natural language concepts of "license" and "contribution" to their concrete representations in the repository.

### Diagram: "Legal and Contribution Entities in Codebase"

```mermaid
flowchart TD
    "LICENSE[LICENSE]" -->|"Defines terms for"| "AllSourceFiles"
    "README[README.md]" -->|"Links to"| "LICENSE[LICENSE]"
    "README[README.md]" -->|"Describes contribution process"| "Contributor"
    "Contributor" -->|"Submits PRs to"| "GitHubRepo[github.com/MiniMax-AI/MiniMax-M2]"
    "GitHubRepo" -->|"Tracks history of"| "Contributions"
```

Sources:  
[README.md:34-36, 137-170]()  
[LICENSE:1-21]()

---

## Frequently Asked Questions

| Question                                      | Answer                                                                                   |
|------------------------------------------------|------------------------------------------------------------------------------------------|
| Can I use MiniMax-M2 in commercial products?   | Yes, the MIT License permits commercial use.                                             |
| Do I need to include the license in my product?| Yes, you must include the LICENSE text in all copies or substantial portions of the code.|
| Can I modify and redistribute the model?       | Yes, modification and redistribution are allowed.                                        |
| Is there any warranty or support?              | No, the software is provided "as is", without warranty or support.                       |
| How do I report a security issue?              | Contact the maintainers at [model@minimax.io](mailto:model@minimax.io).                  |

Sources:  
[LICENSE:1-21]()  
[README.md:137-170]()

---

## Summary Table: License and Contribution Mapping

| Entity                | Codebase Location      | Description                                      |
|-----------------------|-----------------------|--------------------------------------------------|
| License Text          | `LICENSE`             | Legal terms for use, modification, and distribution|
| License Reference     | `README.md`           | Links to LICENSE and describes open-source status |
| Contribution Process  | `README.md`           | Outlines how to contribute and contact info       |
| Maintainer Contact    | `README.md`           | Email: model@minimax.io                          |

Sources:  
[README.md:34-36, 137-170]()  
[LICENSE:1-21]()

---

## Additional Resources

- For technical details on deployment, see [Getting Started](#4).
- For API and message format requirements, see [API Reference](#8).
- For model architecture and design, see [Model Architecture](#2).

---

**End of License and Contributing documentation.**