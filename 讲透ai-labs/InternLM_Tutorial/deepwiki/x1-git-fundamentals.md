<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Git Fundamentals · fetched 2026-11-19 -->

# Git Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/git/readme.md](docs/L0/git/readme.md)
- [docs/L0/git/task.md](docs/L0/git/task.md)

</details>



## Purpose and Scope

This document covers the fundamental concepts of Git version control, its core functionality, and practical workflows for the InternLM Tutorial repository. It provides essential knowledge required to complete the L0 Git challenge tasks. For information about Python environment setup, see [Python Environment Setup](#2.1.3), and for InternStudio environment details, see [Linux and InternStudio Environment](#2.1.2).

Sources: [docs/L0/git/readme.md:1-4]()

## What is Git?

Git is an open-source distributed version control system designed to handle projects of all sizes with speed and efficiency. It was created to address common collaboration challenges in software development:

- Traditional methods like file compression and sharing via email, cloud storage, or messaging apps suffer from:
  - Low efficiency due to manual transfer processes
  - Inability to track history and changes
  - Limited support for collaborative development

Git solves these problems by providing:
- Multi-user simultaneous development support
- Network-based synchronization of project progress
- Differential, incremental code updates to reduce bandwidth usage
- Historical tracking for easy version management and rollback

Sources: [docs/L0/git/readme.md:31-49]()

## Git Core Concepts

### Basic Structure

```mermaid
flowchart LR
    WD["Working Directory"] --"git add"--> SA["Staging Area"]
    SA --"git commit"--> LR["Local Repository"]
    LR --"git push"--> RR["Remote Repository"]
    RR --"git pull"--> WD
    RR --"git fetch"--> LR
```

Git divides your project environment into three main areas:

| Area | Description |
|------|-------------|
| Working Directory | The folder where you edit and work on your files |
| Staging Area | A temporary area where changes are prepared for commitment |
| Repository | The .git directory that stores your project history and metadata |

Sources: [docs/L0/git/readme.md:55-64]()

### File Status Types

```mermaid
stateDiagram-v2
    [*] --> "Untracked"
    "Untracked" --> "Staged": git add
    "Staged" --> "Unmodified": git commit
    "Unmodified" --> "Modified": edit file
    "Modified" --> "Staged": git add
    "Unmodified" --> "Untracked": git rm
```

Files in your Git repository can have the following states:

| Status | Description |
|--------|-------------|
| Untracked | New files not yet tracked by Git |
| Unmodified | Files tracked by Git with no changes since last commit |
| Modified | Files tracked by Git with changes since last commit |
| Staged | Files ready to be included in the next commit |

Sources: [docs/L0/git/readme.md:66-77]()

### Branches

Branches are a core feature of Git that allow for parallel development work. They enable:

- Creating separate lines of development
- Working on features without affecting the main codebase
- Experimental changes that can be easily merged or discarded
- Collaborative workflows among team members

Sources: [docs/L0/git/readme.md:80-83]()

## Git Core Functionality

Git provides several key capabilities that make it essential for modern software development:

### Code History Tracking

Git records every code commit, allowing users to review project history and understand development details at each stage.

### Team Collaboration

Git supports multiple people working on the same project simultaneously through branching, merging, and version control features that ensure efficient integration of code.

### Change Review

Git enables developers to review specific code changes, tracking who made what modifications and when, which is critical for code review and quality control.

Sources: [docs/L0/git/readme.md:87-98]()

### Implementation Mechanisms

| Feature | Description |
|---------|-------------|
| Distributed Architecture | Unlike centralized systems, Git stores a complete copy of the code repository on each developer's machine, including full history, enhancing data security and access efficiency |
| Branch Management | Git provides flexible branch management, allowing seamless switching between development lines and independent feature development |
| Snapshot System | Git stores snapshots of the entire project rather than just differences, linking to previous file snapshots when files haven't changed |

Sources: [docs/L0/git/readme.md:100-107]()

## Git Platforms

Several platforms provide Git repository hosting services with additional features:

```mermaid
graph TD
    Git["Git Version Control"] --> GH["GitHub"]
    Git --> GL["GitLab"]
    Git --> GE["Gitee"]
    
    subgraph "Platform Features"
        GH --> GH_F["Code Hosting<br/>Project Management<br/>Open Source Community"]
        GL --> GL_F["Self-hosted Option<br/>DevOps Toolchain<br/>CI/CD"]
        GE --> GE_F["Domestic Platform<br/>Fast Access in China<br/>Chinese UI"]
    end
```

### GitHub
The world's largest code hosting platform with a rich ecosystem of open-source projects and developer communities. It provides version control, project management, and collaborative development features.

### GitLab
A self-hosted or cloud-based platform offering a complete DevOps toolchain, including code hosting, continuous integration/deployment (CI/CD), and issue tracking.

### Gitee
A domestic Chinese code hosting platform providing code hosting, project management, and collaborative development features, with faster access speeds for users in China.

Sources: [docs/L0/git/readme.md:108-120]()

## Setting Up Git

### Installation

Different operating systems have different installation methods:

#### Windows
1. Download and install from [Git's official website](https://git-scm.com/download/win)
2. Follow the installation wizard (default settings are usually sufficient)
3. Verify installation by running `git --version` in Command Prompt

#### Linux
Run the following commands in terminal:
```bash
sudo apt-get install git
sudo apt-get update
sudo apt-get upgrade
```
Verify with `git --version`

Sources: [docs/L0/git/readme.md:123-137]()

### Configuration

Git configuration can be applied at global (all repositories) or local (specific repository) levels:

#### Global Configuration
```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

#### Local Repository Configuration
```bash
git config --local user.name "Your Name"
git config --local user.email "your.email@example.com"
```

#### Verifying Configuration
Check your settings with:
```bash
git config --global --list  # Global settings
git config --local --list   # Repository-specific settings
git config user.name        # Check specific setting
git config user.email
```

#### Credential Storage
To avoid repeatedly entering credentials:
```bash
git config --global credential.helper store
```
Note: This stores credentials in plaintext, so consider security implications.

Sources: [docs/L0/git/readme.md:139-193]()

## Common Git Operations

### Git Four-Step Workflow

```mermaid
flowchart LR
    A["Add<br/>(git add)"] --> C["Commit<br/>(git commit)"]
    C --> P1["Pull<br/>(git pull)"]
    P1 --> P2["Push<br/>(git push)"]
```

The core Git workflow consists of four essential commands:

1. **Add** (`git add <file>` or `git add .`)
   - Adds modified files to the staging area
   - Prepares files for commitment
   - Allows selective inclusion of changes

2. **Commit** (`git commit -m 'message'`)
   - Records staged changes to the local repository
   - Creates a snapshot with a descriptive message
   - Documents the purpose of changes

3. **Pull** (`git pull`)
   - Fetches changes from the remote repository
   - Merges them into your current branch
   - Ensures you're working with the latest code

4. **Push** (`git push`)
   - Sends your committed changes to the remote repository
   - Makes your work available to team members
   - Shares your contributions with the project

Sources: [docs/L0/git/readme.md:207-231]()

### Common Git Commands

The following tables list frequently used Git commands:

#### Basic Commands

| Command | Description |
|---------|-------------|
| `git config` | Configure user information and preferences |
| `git init` | Initialize a new Git repository |
| `git clone` | Clone a remote repository to local machine |
| `git status` | Show repository status and changed files |
| `git add` | Add file changes to the staging area |
| `git commit` | Commit staged changes to repository |
| `git branch` | List, create, or delete branches |
| `git checkout` | Switch branches or restore files |
| `git merge` | Merge two or more development histories |
| `git pull` | Fetch and merge changes from remote |
| `git push` | Update remote repository with local changes |
| `git remote` | Manage tracked remote repositories |
| `git fetch` | Download data from remote without merging |

#### Advanced Commands

| Command | Description |
|---------|-------------|
| `git stash` | Temporarily save changes to switch branches |
| `git cherry-pick` | Apply a specific commit to the current branch |
| `git rebase` | Move commits from one branch to another |
| `git reset` | Reset HEAD to a specific state |
| `git revert` | Create a new commit that undoes previous changes |
| `git mv` | Move or rename files while updating Git index |
| `git rm` | Remove files from working directory and index |

Each command has specific options and parameters. For detailed usage information, use the help option: `git command -h` (e.g., `git pull -h`).

Sources: [docs/L0/git/readme.md:234-333]()

## InternLM Tutorial Git Workflow

```mermaid
flowchart TD
    A["Fork Repository<br/>on GitHub"] --> B["Clone to<br/>Local Machine"]
    B --> C["Create New<br/>Branch"]
    C --> D["Make Changes"]
    D --> E["Add and Commit<br/>Changes"]
    E --> F["Push to<br/>Your Fork"]
    F --> G["Create<br/>Pull Request"]
    G --> H["Pull Request<br/>Reviewed"]
    H --> I["Merged to<br/>Main Repository"]
```

### Repository Structure

The InternLM Tutorial repository is organized with a specific branch structure:

- `main` - Main development branch
- `camp4` - Branch for the 4th InternLM Camp
- `class` - Branch for class-related materials and submissions

For the Git challenge, you'll be working with the `class` branch and creating your own feature branch.

Sources: [docs/L0/git/readme.md:337-353](), [docs/L0/git/task.md:4-17]()

### Step-by-Step Task Workflow

1. **Fork the Repository**
   - Go to the [InternLM Tutorial repository](https://github.com/InternLM/Tutorial)
   - Click "Fork" to create a copy under your account
   - Ensure you uncheck "Copy the main branch only" to get all branches

2. **Clone Your Fork**
   ```bash
   git clone https://github.com/YOUR-USERNAME/Tutorial.git
   cd Tutorial/
   git branch -a
   git checkout -b class origin/class
   ```

3. **Create Your Feature Branch**
   ```bash
   git checkout -b class_YOUR-UID
   ```
   Replace "YOUR-UID" with your registration ID

4. **Create Self-Introduction File**
   - Create a new file in the `icamp4` directory
   - Name it `YOUR-UID.md` (replace with your actual UID)
   - Add your self-introduction using the template format

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "add git_YOUR-UID_introduction"
   ```

6. **Push to Your Fork**
   ```bash
   git push origin class_YOUR-UID
   ```

7. **Create a Pull Request**
   - Go to your fork on GitHub
   - Click "Compare & pull request"
   - Set title to "add git_YOUR-UID_introduction"
   - Submit the pull request to the original repository's `class` branch

Sources: [docs/L0/git/readme.md:389-603]()

## Challenge Tasks

The InternLM Camp Git challenge consists of two required tasks:

### Task 1: Self-Introduction

Submit a self-introduction following these guidelines:
- File should be named `<id>.md`, where `<id>` is your registration UID
- Place the file in the `./icamp4/` directory
- Include a section stating "【大家可以叫我】" (what others can call you)
- Submit via Pull Request to the `class` branch of the repository

### Task 2: Personal Project

Create and maintain a public LLM-related project or notes repository:
- Submit the GitHub repository link with your assignment
- You may use alternative platforms like Gitee if preferred
- Include a hyperlink to the [GitHub repository](https://github.com/InternLM/Tutorial) in your project description
- Optionally register your project for the 4th InternLM Camp project evaluation to unlock additional computing resources

Sources: [docs/L0/git/task.md:1-34]()

## Submission Requirements

Compile all challenge materials into a document and submit via the provided questionnaire link. After instructor review, you'll receive 50 computational points as a reward. If you've applied for the project, contact the InternLM assistant (WeChat ID: InternLM) to apply for additional team project computational resources.

Sources: [docs/L0/git/task.md:30-34]()

---

