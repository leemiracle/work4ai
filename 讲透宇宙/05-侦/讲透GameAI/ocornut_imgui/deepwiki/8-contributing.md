<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 8 Contributing · fetched 2026-11-12 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .github/ISSUE_TEMPLATE/issue_template.yml
- .github/pull_request_template.md
- docs/CONTRIBUTING.md

</details>



This page provides an overview of Dear ImGui's contribution ecosystem, community norms, and the pathways for participating in the project. It covers the high-level structure of how contributions flow through the repository, the roles of Issues vs Discussions, and the expectations around code ownership and quality standards.

For detailed coding standards, commit conventions, and best practices, see [Contribution Guidelines](#8.1). For the specific mechanics of filing issues and submitting pull requests, see [Issue and PR Process](#8.2).

## Scope and Philosophy

Dear ImGui is an open-source project that relies on community contributions while maintaining a high bar for code quality and maintainability. The project emphasizes that **pull requests are requests for the maintainer to review code and take over its long-term maintenance**. This philosophy shapes all contribution processes—PRs must be crafted both for end-users and to ease the maintainer's burden of understanding and accepting changes.

The project uses GitHub Issues as a centralized, cross-referenced knowledge database rather than a simple bug tracker. Questions, feature discussions, and bug reports are all welcome as issues, provided they meet basic quality standards.
Sources: [docs/CONTRIBUTING.md:1-82]()

---

## Contribution Pathways

### Diagram: Contribution Flow

```mermaid
flowchart TD
    Start["Contributor has idea/bug/question"]
    
    subgraph "Entry Decision"
        CheckType{"Can you BUILD/LINK<br/>Dear ImGui?"}
        Discussion["GitHub Discussions<br/>github.com/ocornut/imgui/discussions"]
        Issue["GitHub Issues<br/>github.com/ocornut/imgui/issues"]
    end
    
    subgraph "Issue Lifecycle"
        CreateIssue["Create Issue<br/>(use issue_template.yml)"]
        FillTemplate["Fill Required Fields:<br/>- Version/Branch<br/>- Backend (imgui_impl_*.cpp)<br/>- Compiler/OS<br/>- MCVE code"]
        Review["Maintainer/Community Review"]
        Triage["Triage:<br/>- Label assignment<br/>- Similar issue linking<br/>- Clarification requests"]
        Resolution{"Resolution"}
        Close["Close (fixed/wontfix/duplicate)"]
        ToPR["Convert to PR"]
    end
    
    subgraph "PR Lifecycle"
        CreatePR["Create Pull Request<br/>(use pull_request_template.md)"]
        PRChecks["PR Requirements:<br/>- Dedicated branch<br/>- Code style compliance<br/>- Context/screenshots<br/>- Test coverage"]
        CodeReview["Code Review"]
        Iterate["Address Feedback<br/>(commits pushed to same branch)"]
        Merge["Merge to master/docking"]
        CherryPick["Cherry-pick commits<br/>(if needed)"]
    end
    
    subgraph "Copyright Transfer"
        CLA["Implicit CLA:<br/>- Code becomes project property<br/>- Transferable rights granted<br/>- Copyright assigned to maintainer"]
    end
    
    Start --> CheckType
    CheckType -->|"No (first-time user)"| Discussion
    CheckType -->|"Yes (working Dear ImGui)"| Issue
    
    Issue --> CreateIssue
    CreateIssue --> FillTemplate
    FillTemplate --> Review
    Review --> Triage
    Triage --> Resolution
    Resolution -->|"Needs code change"| ToPR
    Resolution -->|"Answered/Fixed"| Close
    
    ToPR --> CreatePR
    CreatePR --> PRChecks
    PRChecks --> CodeReview
    CodeReview --> Iterate
    Iterate --> CodeReview
    CodeReview -->|"Approved"| CLA
    CLA --> Merge
    Merge --> CherryPick
    CherryPick --> Close
```

Sources: [docs/CONTRIBUTING.md:26-82](), [.github/pull_request_template.md:1-11]()

---

## Issues vs Discussions

The project distinguishes between **GitHub Issues** and **GitHub Discussions** based on whether Dear ImGui is functioning in your application:

| Situation | Use | Rationale |
|-----------|-----|-----------|
| Cannot BUILD or LINK examples | Discussions | First-time setup problems |
| Cannot BUILD/LINK/RUN Dear ImGui in custom app | Discussions | Integration issues |
| Cannot LOAD a font | Discussions | Basic configuration |
| Dear ImGui shows successfully + previous experience | Issues | All other questions, bugs, features |

This separation keeps Issues focused on substantive technical content that builds the project's knowledge base, while Discussions handle basic troubleshooting that doesn't need long-term archival.
Sources: [docs/CONTRIBUTING.md:26-38](), [.github/ISSUE_TEMPLATE/issue_template.yml:6-12]()

---

## Issue Quality Standards

### Diagram: Issue Template Structure

```mermaid
flowchart TB
    subgraph "Prerequisites (issue_template.yml)"
        ReadFAQ["Read FAQ.md"]
        ReadContrib["Read CONTRIBUTING.md"]
        SearchExisting["Search existing issues/PRs<br/>(include closed)"]
        Prerequisites["All prerequisites completed"]
    end
    
    subgraph "Required Fields"
        Version["specs_version:<br/>Version 1.XX, Branch: master/docking"]
        Backend["specs_backend:<br/>imgui_impl_XXX.cpp + imgui_impl_XXX.cpp"]
        CompilerOS["specs_compiler_os:<br/>OS + compiler version"]
        Details["issue_description:<br/>- Goals/expectations<br/>- What you tried<br/>- XY Problem awareness"]
    end
    
    subgraph "Recommended Content"
        Screenshots["screenshots:<br/>Visual context (drag files)"]
        MCVE["repro_code:<br/>Minimal Complete Verifiable Example<br/>(paste into main.cpp or imgui_demo.cpp)"]
        Callstack["Debugger callstack<br/>(for crashes/asserts)"]
        ConfigInfo["Full config from<br/>Demo->Tools->About Dear ImGui"]
    end
    
    subgraph "Validation"
        Asserts["IM_ASSERT() enabled?<br/>Test with IM_ASSERT(false)"]
        ProofRead["Proofread before posting<br/>(edits don't notify watchers)"]
    end
    
    ReadFAQ --> Prerequisites
    ReadContrib --> Prerequisites
    SearchExisting --> Prerequisites
    
    Prerequisites --> Version
    Prerequisites --> Backend
    Prerequisites --> CompilerOS
    Prerequisites --> Details
    
    Version --> Screenshots
    Backend --> MCVE
    CompilerOS --> Callstack
    Details --> ConfigInfo
    
    Screenshots --> Asserts
    MCVE --> ProofRead
    Callstack --> ProofRead
    ConfigInfo --> ProofRead
```

The issue template enforces minimum information requirements to prevent incomplete or ambiguous reports. The `issue_template.yml` defines required fields that cannot be bypassed, while `config.yml` disables blank issues entirely.

**Key expectations:**
- **MCVE (Minimal Complete Verifiable Example)**: Code that demonstrates the problem and can be pasted into [examples/../main.cpp]() or [imgui_demo.cpp](). Often creating the MCVE reveals the solution.
- **Visual context**: Screenshots or GIFs uploaded directly to GitHub (not 3rd party hosting).
- **Debugger callstacks**: For crashes/asserts, never just state "it crashes" without diagnostic information.
- **IM_ASSERT() validation**: Verify asserts are enabled by testing `IM_ASSERT(false);` in `main()`.

The guidelines acknowledge that experienced users and community members may not need to fulfill every requirement to the letter, but new or anonymous accounts receive higher scrutiny.
Sources: [docs/CONTRIBUTING.md:39-65](), [.github/ISSUE_TEMPLATE/issue_template.yml:1-93]()

---

## Pull Request Standards

### Diagram: PR Review Lifecycle

```mermaid
stateDiagram-v2
    [*] --> BranchCreation: Developer creates feature/fix
    
    BranchCreation --> LocalDev: git checkout -b my-feature-branch
    LocalDev --> CodeStyle: Implement changes
    
    state CodeStyle {
        [*] --> Style4Spaces: 4 spaces (no tabs)
        Style4Spaces --> NamingConv: local_variable, FunctionName(), MemberName
        NamingConv --> Comments: // Text Comment, //CodeComment();
        Comments --> CppStyle: C-style casts, minimal C++11
        CppStyle --> [*]
    }
    
    CodeStyle --> PRCreation: git push origin my-feature-branch
    PRCreation --> TemplateCheck: Create PR (use pull_request_template.md)
    
    state TemplateCheck {
        [*] --> ReadContrib: Read CONTRIBUTING.md
        ReadContrib --> TestSuite: Run imgui_test_suite
        TestSuite --> ClearTemplate: Clear template before submit
        ClearTemplate --> [*]
    }
    
    TemplateCheck --> PRDescribe: PR opened
    
    state PRDescribe {
        [*] --> Context: Describe usage context
        Context --> Screenshots: Attach screenshots/GIF
        Screenshots --> CompilerLog: Include logs (if fixing warnings)
        CompilerLog --> [*]
    }
    
    PRDescribe --> ReviewProcess
    
    state ReviewProcess {
        [*] --> MaintainerReview
        MaintainerReview --> FeedbackGiven
        FeedbackGiven --> CommitsPushed: Push to same branch
        CommitsPushed --> MaintainerReview
        MaintainerReview --> Approved: Code accepted
    }
    
    ReviewProcess --> CopyrightTransfer
    
    state CopyrightTransfer {
        [*] --> CodeOwnership: Code becomes project property
        CodeOwnership --> TransferableRights: All rights transferred to maintainer
        TransferableRights --> NoModifyCopyright: Do not modify copyright statements
        NoModifyCopyright --> [*]
    }
    
    CopyrightTransfer --> Merge
    Merge --> [*]: PR merged, branch can be deleted
    
    ReviewProcess --> Unmerged: PR not mergeable but useful
    Unmerged --> LongTerm: PR demonstrates need/solution
    LongTerm --> [*]: Informs future work
```

### Branch Discipline

The template at [.github/pull_request_template.md:5]() emphasizes: **Make sure you're using a special branch just for this pull request**. In Git, 1 PR = 1 branch. Updates to the branch automatically update the PR, allowing iterative feedback. Maintainers can cherry-pick individual commits if needed.

### Code Style Requirements

From [docs/CONTRIBUTING.md:73]():
- **Indentation**: 4 spaces, no tabs
- **Naming**: `local_variable`, `FunctionName()`, `MemberName`
- **Comments**: `// Text Comment`, `//CodeComment();`
- **C++ usage**: C-style casts, minimal C++11 features
- **Consistency**: Examples under `examples/` may mimic ecosystem styles (e.g., DirectX samples use Microsoft conventions)

### Testing Expectations

The PR template at [.github/pull_request_template.md:7]() encourages contributors to run the `imgui_test_suite` or add new tests. This external test engine validates expected behaviors across configurations. For more on CI/CD integration, see [CI/CD Pipeline](#7.2).
Sources: [docs/CONTRIBUTING.md:66-75](), [.github/pull_request_template.md:1-11]()

---

## Copyright and Contributor License Agreement

### Implicit CLA Structure

Dear ImGui does not require signing a separate CLA document. Instead, submitting code constitutes an **implicit agreement** with the following terms:

| Right Transferred | Explanation |
|------------------|-------------|
| **Code ownership** | Submitted code becomes part of the repository under the [Dear ImGui license](https://github.com/ocornut/imgui/blob/master/LICENSE.txt) |
| **Work certification** | You certify the code is your work and you can give it to the project |
| **Transferable rights** | All transferable rights granted to maintainer (re-licensing, modification, distribution) |
| **Copyright assignment** | Copyright is assigned to the project maintainer |
| **No copyright edits** | Contributors must not modify copyright statements in files |

This model simplifies the contribution process while ensuring the maintainer retains full control over the codebase's future. The maintainer can re-license, modify, or distribute the code in any form without seeking additional permissions.
Sources: [docs/CONTRIBUTING.md:76-82]()

---

## Attention Economy and Maintainer Time

The contributing guidelines emphasize a critical reality: **"OPEN-SOURCE SOFTWARE LIVES OR DIES BY THE AMOUNT OF ENERGY MAINTAINERS CAN SPARE."** From [docs/CONTRIBUTING.md:45]():

> **WE HAVE LOTS OF STUFF TO DO. THIS IS AN ATTENTION ECONOMY AND MANY LAZY OR MINOR ISSUES ARE HOGGING OUR ATTENTION AND DRAINING ENERGY, TAKING US AWAY FROM MORE IMPORTANT WORK.**

This philosophy underlies all contribution standards:
- Issues ignoring guidelines may be closed prematurely
- Exceptionally entitled, impolite, or lazy requests may lead to bans
- High-quality submissions from experienced users receive priority
- Anonymous accounts created recently receive extra scrutiny (due to abuse)

The project explicitly rejects help from users involved in "cheating schemes (e.g. DLL injection) for competitive online multiplayer games" and will block such accounts regardless of question content.

### Help Vampire Prevention

The guidelines reference [Help Vampires](https://slash7.com/2006/12/22/vampires/) at [docs/CONTRIBUTING.md:24]() and encourage users to:
- Read [How To Ask Good Questions](https://bit.ly/3nwRnx1)
- Search existing resources (Wiki, FAQ, issues, web)
- Use debuggers to locate crash/assert sites
- Try `ImGui::ShowDemoWindow()` to explore functionality
- Use IDE/GitHub search functions before asking
Sources: [docs/CONTRIBUTING.md:11-65]()

---

## Integration with Test Infrastructure

Contributors submitting changes that affect core functionality should run the `imgui_test_suite` (external test engine) to validate behavioral correctness. The suite is referenced in:
- [.github/pull_request_template.md:7](): "Consider running the imgui_test_suite or adding new tests"

The CI system automatically builds and tests multiple configurations (see [CI/CD Pipeline](#7.2)), but local testing catches issues earlier. Test coverage expectations vary by change type:
- **Bug fixes**: Should include regression test if feasible
- **New features**: Should demonstrate functionality in examples or demo
- **Backend changes**: Should work with existing example applications
Sources: [.github/pull_request_template.md:7]()

---

## Summary Table: Contribution Types and Requirements

| Type | Entry Point | Required Info | Testing | Merge Criteria |
|------|-------------|---------------|---------|----------------|
| **Question (first-time)** | Discussions | Build environment, error logs | N/A | Resolution posted |
| **Bug Report** | Issues | Version, backends, MCVE, callstack | Reproducible locally | Fix + regression test |
| **Feature Request** | Issues | Usage context, goals, mockups | N/A | Maintainer acceptance |
| **Bug Fix PR** | Pull Request | Branch, context, test coverage | imgui_test_suite | Code review + style |
| **Feature PR** | Pull Request | Branch, context, screenshots, rationale | Examples/demo integration | Maintainer acceptance + style |
| **Backend PR** | Pull Request | Platform/renderer details, compatibility | Example builds | Works with existing examples |

Sources: [docs/CONTRIBUTING.md:1-82](), [.github/pull_request_template.md:1-11](), [.github/ISSUE_TEMPLATE/issue_template.yml:1-93]()

---

