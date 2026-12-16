<!-- source: DeepWiki mcp.deepwiki.com · repo SigmaHQ/sigma · page 5 Contributing to Sigma · fetched 2026-11-19 -->

# Contributing to Sigma

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/false_positive_report.yml](.github/ISSUE_TEMPLATE/false_positive_report.yml)
- [.github/ISSUE_TEMPLATE/rule_proposal.md](.github/ISSUE_TEMPLATE/rule_proposal.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.yamllint](.yamllint)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Releases.md](Releases.md)
- [images/sigma_logo_dark.png](images/sigma_logo_dark.png)
- [images/sigma_logo_light.png](images/sigma_logo_light.png)
- [rules-emerging-threats/2023/TA/Lazarus/README.md](rules-emerging-threats/2023/TA/Lazarus/README.md)
- [rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml](rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml)
- [rules/windows/file/file_event/file_event_win_adsi_cache_creation_by_uncommon_tool.yml](rules/windows/file/file_event/file_event_win_adsi_cache_creation_by_uncommon_tool.yml)
- [rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml](rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml](rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml](rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml)
- [rules/windows/process_creation/proc_creation_win_susp_execution_path.yml](rules/windows/process_creation/proc_creation_win_susp_execution_path.yml)
- [rules/windows/process_creation/proc_creation_win_susp_ntfs_short_name_path_use_image.yml](rules/windows/process_creation/proc_creation_win_susp_ntfs_short_name_path_use_image.yml)
- [tests/reference-archiver.py](tests/reference-archiver.py)
- [tests/sigma-package-release.py](tests/sigma-package-release.py)

</details>



This page provides a comprehensive guide on how to contribute to the Sigma project, including the process for submitting pull requests, creating rules, and reporting issues. This document is focused on the contribution workflow and best practices; for information about rule structure and format, see [Rule Structure and Format](#1.2).

## Overview of the Contribution Process

Contributing to Sigma involves multiple steps, from identifying an issue or enhancement to having your changes merged into the main repository. The project accepts various types of contributions, including new detection rules, fixes for existing rules, and improvements to the codebase.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    G --> H["Automated Tests Run"]
    H --> I["Review Process"]
    I --> J["Address Feedback"]
    J --> K["Merge into Main"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md](), [CONTRIBUTING.md]()

## Reporting Issues

### False Positive Reports

If you identify a false positive in an existing rule but don't have time to fix it yourself, you can report it using the False Positive Report template.

Key information to include:
- Rule UUID
- Example event log showing the false positive
- Additional context explaining why this is a false positive

```mermaid
flowchart LR
    A["Identify False Positive"] --> B["Create Issue with Template"]
    B --> C["Provide Rule UUID"]
    C --> D["Include Example Event Log"]
    D --> E["Add Description"]
    E --> F["Issue Triaged by Maintainers"]
```

Sources: [.github/ISSUE_TEMPLATE/false_positive_report.yml]()

### Rule Proposals

If you have an idea for a new detection rule, you can propose it using the Rule Proposal template.

Key information to include:
- Description of the detection idea
- Public references or example event logs if available
- Any additional context that might help in rule development

Sources: [.github/ISSUE_TEMPLATE/rule_proposal.md]()

## Contributing Rules and Code

### Setting Up Your Environment

1. Fork the [SigmaHQ/sigma](https://github.com/SigmaHQ/sigma) repository to your GitHub account
2. Clone your fork to your local machine:
   ```bash
   git clone https://github.com/YOUR-USERNAME/sigma.git
   ```
3. Create a new branch for your changes:
   ```bash
   git checkout -b your-feature-branch
   ```

### Rule Creation Guidelines

When creating or modifying Sigma rules, follow these best practices:

1. **Follow the SigmaHQ Conventions**: Adhere to the [SigmaHQ conventions](https://github.com/SigmaHQ/sigma-specification/blob/main/sigmahq/) for rule structure and content.

2. **Include Proper Metadata**:
   - Unique ID (UUID)
   - Descriptive title
   - Status (experimental, test, stable)
   - Clear description
   - Author information
   - Creation date and modification dates
   - Appropriate tags (MITRE ATT&CK techniques)

3. **Detection Logic**:
   - Make rules as precise as possible
   - Document any potential false positives
   - Set appropriate rule level (informational, low, medium, high, critical)

4. **References**:
   - Include links to related information, documentation, or threat reports
   - Ensure references are valid and preferably archived

5. **Tags**:
   - Use MITRE ATT&CK tactics and techniques where applicable
   - Include other relevant categorization tags

Example rule structure:

```yaml
title: Detection Rule Title
id: uuid-goes-here
status: experimental
description: Clear description of what the rule detects
references:
    - https://example.com/reference
author: Your Name
date: YYYY/MM/DD
modified: YYYY/MM/DD
tags:
    - attack.tactic
    - attack.technique
logsource:
    product: windows
    service: security
detection:
    selection:
        EventID: 4688
        CommandLine|contains: 'suspicious-command'
    condition: selection
falsepositives:
    - Known false positives
level: medium
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml](), [rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml](), [rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml]()

### Testing Your Contributions

Before submitting a pull request, test your changes:

1. Run rule validation tests:
   ```bash
   python tests/test_rules.py
   python tests/test_logsource.py
   ```

2. Check for common issues:
   - YAML syntax errors
   - Duplicate rule IDs
   - Missing required fields
   - Inconsistent formatting

3. Verify that references are valid and consider archiving them using the reference archiver tool:
   ```bash
   python tests/reference-archiver.py
   ```

Sources: [tests/reference-archiver.py](), [CONTRIBUTING.md]()

## Pull Request Process

### Creating a Pull Request

1. Commit your changes to your feature branch:
   ```bash
   git add .
   git commit -m "Your commit message"
   ```

2. Push your changes to your fork:
   ```bash
   git push origin your-feature-branch
   ```

3. Create a new pull request against the upstream repository:
   - Go to your fork on GitHub
   - Click "New Pull Request"
   - Select your feature branch
   - Fill out the PR template

### PR Template Requirements

The pull request template requires specific information:

1. **Summary of the Pull Request**: A clear description of the changes made

2. **Changelog**: Entries for each modified file with appropriate prefixes:
   - `new:` for new rules
   - `update:` for updated rules
   - `fix:` for rule fixes
   - `remove:` for removed rules
   - `chore:` for non-detection related changes

3. **Example Log Event**: For false positive fixes

4. **Fixed Issues**: Links to related issues

```mermaid
flowchart TD
    A["Create Pull Request"] --> B["Fill PR Template"]
    B --> C["Add Summary"]
    B --> D["Add Changelog Entries"]
    B --> E["Add Examples (if applicable)"]
    B --> F["Link Fixed Issues (if applicable)"]
    G["Automated Tests Run"] --> H["GitHub Actions Validate PR"]
    H --> I["Maintainer Review"]
    I -- "Changes Requested" --> J["Address Feedback"]
    J --> I
    I -- "Approved" --> K["PR Merged"]
    K --> L["Included in Next Release"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md](), [.github/workflows/greetings.yml]()

## Review Process

After submitting a PR:

1. **Automated Tests**: GitHub Actions will run tests to validate your changes.

2. **Maintainer Review**: Maintainers will review your contribution and may suggest changes.

3. **Addressing Feedback**: Make any requested changes to address the feedback.

4. **Merge**: Once approved, your contribution will be merged into the main branch.

5. **Release**: Your changes will be included in the next Sigma release.

```mermaid
flowchart LR
    A["PR Submitted"] --> B["Automated Tests"]
    B -- "Pass" --> C["Manual Review"]
    B -- "Fail" --> D["Fix Issues"]
    D --> B
    C -- "Approved" --> E["Merged"]
    C -- "Changes Requested" --> F["Address Feedback"]
    F --> C
    E --> G["Included in Next Release"]
```

## Release Process

Sigma releases are created when maintainers tag the repository with a release tag (format: `r<ISO date>`). The release process:

1. Generates a changelog from commit messages
2. Creates different rule packages based on status, level, and type
3. Publishes the release with assets

The release packages include:
- Core rules (tested, high-level rules)
- Core+ (including medium-level rules)
- Core++ (including experimental rules)
- Emerging threats addon
- All rules package

Sources: [.github/workflows/release.yml](), [tests/sigma-package-release.py](), [Releases.md]()

## Best Practices

1. **Rule Quality**: Focus on creating high-quality, precise detection rules with minimal false positives.

2. **Documentation**: Thoroughly document your rules, including clear descriptions and references.

3. **Testing**: Test rules thoroughly before submission.

4. **Communication**: Respond to feedback on your PR in a timely manner.

5. **Changelog**: Ensure your changelog entries are clear and follow the required format.

Sources: [CONTRIBUTING.md](), [.github/PULL_REQUEST_TEMPLATE.md]()

## Additional Resources

- [Sigma Specification](https://github.com/SigmaHQ/sigma-specification)
- [SigmaHQ Conventions](https://github.com/SigmaHQ/sigma-specification/blob/main/sigmahq/)
- [VsCode Sigma Extension](https://marketplace.visualstudio.com/items?itemName=humpalum.sigma) (recommended for rule development)

By following these guidelines, you'll help maintain the quality and effectiveness of the Sigma project while making valuable contributions to the security community.

Sources: [CONTRIBUTING.md]()

---

