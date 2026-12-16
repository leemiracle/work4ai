<!-- source: DeepWiki mcp.deepwiki.com · repo jtoy/awesome-tensorflow · page 8 Contributing to Awesome TensorFlow · fetched 2026-11-19 -->

# Contributing to Awesome TensorFlow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contributing.md](contributing.md)

</details>



## Purpose and Scope

This page documents the contribution process for the Awesome TensorFlow curated list. It explains how to submit new resources, the quality standards that submissions must meet, how deprecated resources are handled, and the legal framework governing contributions. This page covers the mechanics of contributing to the list itself.

For information about the overall structure and organization of the curated list, see [Overview (1)](#1). For details about specific resource categories, see [Learning Resources (2)](#2), [Models and Projects (3)](#3), [Libraries and Frameworks (4)](#4), [Development Tools (5)](#5), [Reference Materials (6)](#6), and [Community and Support (7)](#7).

---

## Overview of the Contribution System

The Awesome TensorFlow repository operates as a **community-curated index** maintained through a structured pull request workflow. The repository maintainer (@jtoy) reviews all submissions against a set of quality criteria before merging changes into the primary documentation artifact: `README.md`.

The contribution system serves three primary functions:

1. **Resource Discovery and Validation** - Community members identify new TensorFlow resources and propose them for inclusion
2. **Quality Control** - Submissions are validated against formatting standards, usefulness criteria, and duplicate detection
3. **Deprecation Management** - Inactive or unmaintained resources are marked as deprecated rather than removed

The system is designed to be accessible to contributors with varying levels of GitHub experience, from direct file editing to pull request submission.

---

## Contribution Guidelines

### Submission Requirements

All contributions must adhere to the guidelines specified in [contributing.md:14-27](). The key requirements are:

| Requirement | Details |
|---|---|
| **Uniqueness** | Search previous suggestions to avoid duplicates [contributing.md:16]() |
| **Usefulness** | Resource must have sufficient content and clear description [contributing.md:17]() |
| **Individual PRs** | Submit one suggestion per pull request [contributing.md:18]() |
| **Title Casing** | Use AP style title capitalization [contributing.md:19]() |
| **Format** | Use `[Resource Name](url)` format [contributing.md:20]() |
| **Placement** | Add to bottom of relevant category [contributing.md:21]() |
| **Categories** | New categories welcome if justified [contributing.md:22]() |
| **Spelling/Grammar** | Proofread all text [contributing.md:23]() |
| **Whitespace** | Remove trailing whitespace [contributing.md:24]() |
| **Commit Message** | Include useful title and repository link [contributing.md:25-26]() |

### Resource Format

Resources in the curated list follow a consistent markdown format:

```markdown
* [Resource Name](https://github.com/owner/repo) - Brief description of what this resource provides
```

Examples from the current list [README.md:34-52]():

```markdown
* [TensorFlow Examples](https://github.com/aymericdamien/TensorFlow-Examples) - TensorFlow tutorials and code examples for beginners
* [Effective Tensorflow](https://github.com/vahidk/EffectiveTensorflow) - TensorFlow howtos and best practices. Covers the basics as well as advanced topics.
```

The description should be concise (one line) and clearly communicate the resource's purpose and audience.

---

## Submission Process

### Step-by-Step Workflow

The contribution process follows these stages:

```mermaid
graph LR
    A["Identify New<br/>TensorFlow Resource"] --> B["Check for<br/>Duplicates"]
    B --> C["Verify Resource<br/>Quality"]
    C --> D["Format According<br/>to Guidelines"]
    D --> E["Submit Pull<br/>Request"]
    E --> F["Maintainer<br/>Review"]
    F --> G{Approved?}
    G -->|No| H["Request Changes<br/>or Close PR"]
    H --> I["Update PR or<br/>Resubmit"]
    I --> F
    G -->|Yes| J["Merge to<br/>README.md"]
    J --> K["Resource Live<br/>on GitHub"]
```

**Sources:** [contributing.md:34-45](), [README.md:260-268]()

### GitHub Web Editor Method

For contributors without local Git setup, GitHub provides a web-based editing interface [contributing.md:40-45]():

1. Navigate to the repository's `README.md` file on GitHub
2. Click the edit icon (pencil) to enter edit mode
3. Locate the appropriate category section
4. Add your resource entry at the bottom of that category
5. Write a descriptive commit message including the repository link
6. Click "Propose file change" to create a pull request

This method is suitable for simple additions and requires only a GitHub account.

### Local Git Method

For more complex contributions (new categories, reorganization), use standard Git workflow:

```bash
git clone https://github.com/jtoy/awesome-tensorflow.git
cd awesome-tensorflow
git checkout -b add-resource-name
# Edit README.md
git add README.md
git commit -m "Add [Resource Name]: Brief description"
git push origin add-resource-name
# Create pull request on GitHub
```

---

## Quality Control Process

### Maintainer Review Criteria

When a pull request is submitted, the repository maintainer performs multi-stage validation [README.md:263-268]():

#### 1. Duplicate Detection
- Check if the resource already exists in the list
- Verify the resource is not a fork or variant of an existing entry
- Ensure the URL is unique

#### 2. Usefulness Assessment
- Confirm the resource has sufficient content and documentation
- Verify the resource is relevant to the TensorFlow ecosystem
- Check that the description accurately represents the resource
- Ensure the resource provides value beyond existing entries

#### 3. Maintenance Status Verification
- Confirm the resource is actively maintained or recently updated
- Check for explicit deprecation notices from the resource author
- Verify the resource is not a duplicate of a deprecated entry

#### 4. Category Verification
- Confirm the resource is placed in the most appropriate category
- Evaluate if new categories are needed
- Check for consistency with similar resources

### Deprecation Criteria

Resources are marked as deprecated (rather than removed) when they meet any of these conditions [README.md:265-266]():

| Condition | Details |
|---|---|
| **Explicit Deprecation** | Repository owner states "this library is not maintained" |
| **Inactivity Period** | No commits for 2-3 years |

Deprecated resources remain in the list with a deprecation notice, preserving historical context while signaling to users that the resource may not be suitable for new projects.

---

## Category Organization

### Current Categories

The curated list organizes resources into 10 primary categories [README.md:16-25]():

| Category | Purpose | Typical Entry Count |
|---|---|---|
| **Tutorials** | Step-by-step learning resources | ~27 entries |
| **Models/Projects** | Concrete implementations and examples | ~93 entries |
| **Powered by TensorFlow** | Applications built with TensorFlow | ~5 entries |
| **Libraries** | High-level APIs and frameworks | ~33 entries |
| **Tools/Utilities** | Development and deployment tools | ~7 entries |
| **Videos** | Video lectures and demonstrations | ~22 entries |
| **Papers** | Academic publications | ~13 entries |
| **Blog posts** | Articles and announcements | ~24 entries |
| **Community** | Support platforms and forums | ~6 entries |
| **Books** | Published books and guides | ~19 entries |

### Adding New Categories

New categories are welcome if they represent a distinct group of resources [contributing.md:22](). When proposing a new category:

1. Identify at least 3-5 resources that would belong in the category
2. Choose a clear, descriptive category name
3. Explain the rationale in your pull request
4. Update the Table of Contents in `README.md` [README.md:13-27]()
5. Place the new category in a logical position within the document

---

## Code of Conduct

All contributors must abide by the project's Contributor Code of Conduct [contributing.md:3](). The code of conduct establishes expectations for respectful and inclusive participation in the project.

---

## License and Attribution

### CC0 1.0 Universal License

The Awesome TensorFlow repository is released under the CC0 1.0 Universal (Public Domain) license. This means:

- **No Rights Reserved**: The work is dedicated to the public domain
- **No Attribution Required**: Users are not required to credit the original authors
- **Unrestricted Use**: The work can be used for any purpose, commercial or non-commercial
- **No Warranties**: The work is provided "as-is" without warranties or conditions

By contributing to this repository, you agree that your contributions are also released under the CC0 1.0 Universal license.

### Attribution and Credits

While not legally required, the project acknowledges sources and inspirations [README.md:273-276]():

- Some Python library entries were adapted from [awesome-python](https://github.com/vinta/awesome-python)
- Go references were sourced from the [Go Wiki Projects page](https://code.google.com/p/go-wiki/wiki/Projects#Machine_Learning)

Contributors are encouraged to note the sources of resources they add, particularly if they are based on other curated lists or collections.

---

## Contribution Workflow Diagram

The following diagram illustrates how contributions flow through the system from discovery to publication:

```mermaid
graph TB
    subgraph "Community" ["Community Discovery Phase"]
        DISCOVER["Discover New<br/>TensorFlow Resource"]
        VALIDATE["Validate Against<br/>Guidelines"]
        FORMAT["Format Entry:<br/>[Name](url) - Description"]
    end
    
    subgraph "GitHub" ["GitHub Submission Phase"]
        FORK["Fork Repository<br/>or Edit Online"]
        EDIT["Edit README.md<br/>Add to Category"]
        COMMIT["Commit with<br/>Repository Link"]
        PR["Create Pull<br/>Request"]
    end
    
    subgraph "Review" ["Maintainer Review Phase"]
        DUPLICATE["Check for<br/>Duplicates"]
        USEFUL["Assess<br/>Usefulness"]
        MAINTAIN["Verify<br/>Maintenance Status"]
        CATEGORY["Verify<br/>Category Placement"]
        DECISION{Approve?}
    end
    
    subgraph "Outcome" ["Outcome Phase"]
        MERGE["Merge to<br/>README.md"]
        REQUEST["Request<br/>Changes"]
        CLOSE["Close<br/>PR"]
    end
    
    DISCOVER --> VALIDATE
    VALIDATE --> FORMAT
    FORMAT --> FORK
    FORK --> EDIT
    EDIT --> COMMIT
    COMMIT --> PR
    PR --> DUPLICATE
    DUPLICATE --> USEFUL
    USEFUL --> MAINTAIN
    MAINTAIN --> CATEGORY
    CATEGORY --> DECISION
    DECISION -->|Pass All Checks| MERGE
    DECISION -->|Issues Found| REQUEST
    REQUEST --> PR
    DECISION -->|Rejected| CLOSE
    MERGE --> LIVE["Resource Live<br/>in README.md"]
```

**Sources:** [contributing.md:14-27](), [README.md:260-268]()

---

## Common Contribution Scenarios

### Scenario 1: Adding a Tutorial

**Situation**: You discover a high-quality TensorFlow tutorial not in the list.

**Steps**:
1. Verify it's not already listed in the Tutorials section [README.md:32-52]()
2. Check the tutorial has clear documentation and code examples
3. Format as: `* [Tutorial Name](url) - Brief description of what it teaches`
4. Add to the bottom of the Tutorials section
5. Submit pull request with commit message: "Add [Tutorial Name]: [Brief description]"

**Example**:
```markdown
* [TensorFlow Fundamentals](https://github.com/example/tf-fundamentals) - Comprehensive guide to TensorFlow basics with Jupyter notebooks
```

### Scenario 2: Adding a Model Implementation

**Situation**: You implement a novel architecture in TensorFlow and want to share it.

**Steps**:
1. Ensure your repository has clear documentation and usage examples
2. Determine the appropriate subcategory (Computer Vision, NLP, RL, etc.)
3. Add to the Models/Projects section [README.md:56-117]()
4. Format: `* [Model Name](url) - Description of architecture and application`
5. Submit pull request

**Example**:
```markdown
* [Vision Transformer TF](https://github.com/example/vit-tensorflow) - TensorFlow implementation of Vision Transformer for image classification
```

### Scenario 3: Proposing a New Category

**Situation**: You notice several resources that don't fit existing categories.

**Steps**:
1. Identify 3-5 resources that would belong in the new category
2. Choose a descriptive category name
3. Create a new section in `README.md` with appropriate heading level
4. Add the category to the Table of Contents [README.md:13-27]()
5. Submit pull request explaining the rationale

**Example PR Description**:
```
Add new "Mobile Deployment" category

This new category groups resources specifically for deploying TensorFlow models 
to mobile and edge devices. Currently includes TensorFlow Lite, TensorFlow Mobile, 
and related optimization tools.
```

### Scenario 4: Reporting a Deprecated Resource

**Situation**: You notice a repository hasn't been updated in 3+ years.

**Steps**:
1. Verify the repository has no commits in the last 2-3 years
2. Check if the author has posted deprecation notices
3. Create an issue or pull request noting the deprecation
4. Provide evidence (last commit date, deprecation notice link)
5. Suggest removal or deprecation marking

**Example Issue**:
```
Repository [Old TensorFlow Wrapper] has not been updated since 2019.
Last commit: January 2019
Recommend marking as deprecated per guidelines in README.md line 265-266.
```

---

## Troubleshooting Common Issues

### Pull Request Rejected for Duplicates

**Problem**: Your PR was closed because the resource already exists.

**Solution**:
- Search the README.md for similar resources
- Check if the resource is listed under a different name
- Verify the URL is not already present
- If you believe it's a different resource, explain the distinction in a new PR

### Formatting Issues

**Problem**: Your PR was requested to be updated due to formatting.

**Common Issues**:
- Incorrect title casing (use AP style [contributing.md:19]())
- Missing or incorrect URL format
- Description too long or unclear
- Trailing whitespace in the file

**Solution**:
- Review the formatting guidelines [contributing.md:14-27]()
- Use the GitHub web editor to make corrections
- Follow the exact format: `* [Title](url) - Description`

### Resource Marked as Unmaintained

**Problem**: Your resource was rejected because it appears unmaintained.

**Solution**:
- Ensure your repository has recent commits (within last 2-3 years)
- Add clear documentation and usage examples
- Include a README with setup instructions
- Respond to issues and pull requests
- Resubmit once the repository shows active maintenance

---

## Resources for Contributors

| Resource | Purpose |
|---|---|
| [GitHub Flavored Markdown](https://help.github.com/articles/github-flavored-markdown/) | Markdown syntax reference for formatting |
| [Title Case Converter](http://titlecapitalization.com) | Tool for AP style title capitalization |
| [How to Write a Git Commit Message](https://chris.beams.io/posts/git-commit/) | Best practices for commit messages |
| [GitHub Pull Request Help](https://help.github.com/articles/using-pull-requests/) | Guide to creating and managing PRs |

---

## Summary

Contributing to Awesome TensorFlow is a straightforward process designed to be accessible to contributors of all experience levels:

1. **Identify** a new TensorFlow resource
2. **Validate** it meets quality standards
3. **Format** according to guidelines
4. **Submit** via pull request (web editor or Git)
5. **Respond** to maintainer feedback if needed
6. **Merge** once approved

The system maintains quality through duplicate detection, usefulness assessment, and maintenance status verification. Resources are deprecated rather than removed, preserving historical context. All contributions are released under the CC0 1.0 Universal license, dedicating them to the public domain.

**Sources:** [contributing.md:1-52](), [README.md:256-276]()

---

