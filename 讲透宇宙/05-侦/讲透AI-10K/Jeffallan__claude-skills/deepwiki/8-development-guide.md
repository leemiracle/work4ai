<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This guide covers the local development workflow for contributors to the claude-skills repository. It explains how to set up a local development environment, test changes without releasing new versions, validate modifications, and release new versions.

For information about creating or modifying skills, see [Creating and Modifying Skills](#2.4). For CI/CD pipeline details, see [CI/CD Pipeline](#7.4).

---

## Development Workflow Overview

Claude Code loads plugins from a cache directory, not from your source code. Understanding the three-directory model is essential for effective local development:

```mermaid
graph TB
    subgraph "Developer Machine"
        WC["Working Copy<br/>(e.g., ~/projects/claude-skills/)<br/>Your Git Clone"]
        
        subgraph "Claude Plugin System"
            MARKET["Marketplace Clone<br/>~/.claude/plugins/marketplaces/<br/>jeffallan/claude-skills/<br/>(Managed by Claude Code)"]
            
            CACHE["Plugin Cache<br/>~/.claude/plugins/cache/<br/>jeffallan/claude-skills/<br/>fullstack-dev-skills/0.4.2/<br/>(Loaded by CLI)"]
        end
        
        CLI["Claude Code CLI<br/>Session Start:<br/>Loads from Cache"]
    end
    
    WC -->|"make dev-link<br/>(symlink)"| CACHE
    CACHE -.->|"make dev-unlink<br/>(restore)"| CACHE
    MARKET -->|"Initial Install:<br/>Copy Snapshot"| CACHE
    CACHE -->|"Read at<br/>Session Start"| CLI
    
    style CACHE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WC fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Key Insight:** Changes to your working copy or the marketplace clone have no effect until the cache is updated. The symlink development setup bypasses this by replacing the cache with a symlink to your working copy.

**Sources:** [docs/local_skill_development.md:18-29]()

---

## Local Development Setup

### Prerequisites

Before setting up local development:

1. Clone the repository to your working directory
2. Install the plugin via Claude Code marketplace
3. Identify the cache path for symlinking

### Directory Identification

Find your plugin's cache path:

```bash
cat ~/.claude/plugins/installed_plugins.json | grep installPath
```

This returns:
```
"installPath": "/home/user/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2"
```

**Sources:** [docs/local_skill_development.md:36-50]()

### Symlink Setup with Makefile

The repository includes Makefile targets that automate the symlink workflow:

```bash
# Link your working copy to the plugin cache
make dev-link

# Restore the released version
make dev-unlink
```

**Restart Claude Code after running either command.** Plugins load at session start; there is no hot-reload.

**Sources:** [docs/local_skill_development.md:6-14]()

### Manual Symlink Setup

If the Makefile is unavailable, manually create the symlink:

```mermaid
graph LR
    subgraph "Manual Setup Steps"
        S1["1. Backup Cache<br/>mv cache/plugin/version<br/>cache/plugin/version.bak"]
        S2["2. Create Symlink<br/>ln -s /path/to/working/copy<br/>cache/plugin/version"]
        S3["3. Verify<br/>ls -la cache/plugin/"]
        S4["4. Restart<br/>Claude Code"]
        
        S1 --> S2
        S2 --> S3
        S3 --> S4
    end
    
    style S2 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Example:**

```bash
# Step 1: Back up cached version
mv ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2 \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2.bak

# Step 2: Create symlink to working copy
ln -s ~/projects/claude-skills \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2

# Step 3: Verify
ls -la ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/
# Should show: 0.4.2 -> /home/user/projects/claude-skills
```

**Sources:** [docs/local_skill_development.md:52-76]()

### Verification

After symlinking, verify the setup:

```bash
# Check symlink exists
ls -la ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/

# Start Claude Code and test a skill
claude
```

Ask Claude to use a skill you're developing to verify it's loading from your working copy.

**Sources:** [docs/local_skill_development.md:73-76]()

---

## Development Cycle

The local development workflow follows an edit-restart-test cycle:

```mermaid
graph TB
    EDIT["Edit Files in Working Copy<br/>skills/*/SKILL.md<br/>skills/*/references/*.md<br/>commands/*.md"]
    
    RESTART["Restart Claude Code<br/>Exit current session<br/>Start new session"]
    
    TEST["Test Changes<br/>Invoke skill or command<br/>Verify behavior"]
    
    VALIDATE["Run Validation<br/>python scripts/validate-skills.py<br/>python scripts/validate-markdown.py"]
    
    DECISION{"Changes<br/>Working?"}
    
    COMMIT["Commit Changes<br/>Follow contribution guidelines"]
    
    EDIT --> RESTART
    RESTART --> TEST
    TEST --> DECISION
    DECISION -->|"No"| EDIT
    DECISION -->|"Yes"| VALIDATE
    VALIDATE --> COMMIT
    
    style RESTART fill:#fff4e1,stroke:#333,stroke-width:2px
    style VALIDATE fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [docs/local_skill_development.md:79-87]()

### Edit Phase

Make changes to skills, commands, or reference files in your working copy:

| File Type | Location | Purpose |
|-----------|----------|---------|
| Skill Core | `skills/*/SKILL.md` | 80-100 line skill definition |
| Reference Files | `skills/*/references/*.md` | Deep technical content (100-600 lines) |
| Workflow Commands | `commands/*.md` | Project workflow command definitions |
| Documentation | `docs/*.md`, `README.md` | Repository documentation |

**Sources:** [CLAUDE.md:89-107]()

### Restart Requirement

**Critical:** Claude Code loads plugins at session start. Changes are not hot-reloaded. You must:

1. Exit the current Claude Code session completely
2. Start a new session
3. Test your changes

**Sources:** [docs/local_skill_development.md:122-124]()

### Testing Changes

Invoke the skill or command you modified:

```bash
# Test a skill by using natural language that triggers it
"Implement user authentication in NestJS"

# Test a workflow command explicitly
/project:planning:create-epic-plan CC-123

# Test Common Ground
/common-ground
```

Verify the behavior matches your changes. Check that:
- Skill triggers activate correctly
- Reference files are loaded when relevant keywords appear
- Command execution follows updated logic
- Outputs are formatted as expected

**Sources:** [docs/local_skill_development.md:79-87]()

---

## Validation Before Commits

Run validation scripts before committing changes to catch errors early:

```mermaid
graph LR
    subgraph "Validation Pipeline"
        VS["validate-skills.py<br/>YAML, Cross-refs,<br/>Count Consistency"]
        VM["validate-markdown.py<br/>HTML in Tables,<br/>Code Blocks,<br/>Column Counts"]
        UD["update-docs.py --check<br/>Version Sync<br/>Verification"]
    end
    
    VS -->|"Exit 0"| VM
    VM -->|"Exit 0"| UD
    UD -->|"Exit 0"| PASS["Ready to Commit"]
    
    VS -.->|"Exit 1"| FAIL["Fix Errors"]
    VM -.->|"Exit 1"| FAIL
    UD -.->|"Exit 1"| FAIL
    
    style PASS fill:#e1ffe1,stroke:#333,stroke-width:2px
    style FAIL fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [CLAUDE.md:215-264]()

### Skill Validation

The `validate-skills.py` script checks:

```bash
python scripts/validate-skills.py
```

**Validations:**
- **YAML frontmatter** - Parsing, required fields (`name`, `description`, `metadata.triggers`)
- **Name format** - Letters, numbers, hyphens only (no parentheses)
- **Description format** - Max 1024 chars, starts with "Use when"
- **Cross-references** - `related-skills` are bidirectional and exist
- **Reference files** - Directory exists, contains markdown files
- **Count consistency** - Skill/reference counts match `version.json`

**Options:**

| Flag | Purpose |
|------|---------|
| `--check yaml` | YAML checks only |
| `--check references` | Reference checks only |
| `--check crossrefs` | Cross-reference validation |
| `--skill react-expert` | Single skill validation |
| `--format json` | JSON output for CI |

**Exit codes:** 0 = success (warnings OK), 1 = errors found

**Sources:** [CLAUDE.md:215-241]()

### Markdown Validation

The `validate-markdown.py` script catches parsing errors:

```bash
python scripts/validate-markdown.py
```

**Validations:**
- **HTML comments in tables** - Comments between table rows break parsing
- **Unclosed code blocks** - All ``` fences are properly closed
- **Missing table separators** - Tables require `|---|` row after header
- **Column count consistency** - All table rows have same column count

**Options:**

| Flag | Purpose |
|------|---------|
| `--check` | CI mode (exit code only) |
| `--path FILE` | Single file validation |
| `--format json` | JSON output for CI |

**Exit codes:** 0 = no issues, 1 = issues found

**Sources:** [CLAUDE.md:242-264]()

### Example Validation Errors

**YAML Frontmatter Error:**
```
ERROR: skills/react-expert/SKILL.md
  - Missing required field: metadata.triggers
  - Invalid name format: 'React Expert (Advanced)' contains parentheses
```

**Cross-Reference Error:**
```
WARNING: skills/react-expert/SKILL.md
  - Related skill 'fullstack-guardian' does not list 'react-expert' in its related-skills
  - Cross-reference is not bidirectional
```

**Markdown Error:**
```
ERROR: skills/nestjs-expert/references/authentication.md
  - Line 42: HTML comment found between table rows (breaks parsing)
  - Line 156: Unclosed code block (missing closing ```)
```

**Sources:** [CLAUDE.md:215-264]()

---

## Caveats and Issues

### Auto-Update Conflicts

Claude Code periodically checks for plugin updates. An auto-update may:
- Replace the symlink with a fresh cache copy
- Write updated files into the symlinked directory (your working copy)

**If your symlink stops working unexpectedly:**
1. Check if an auto-update ran
2. Re-create the symlink with `make dev-link`
3. Verify the symlink with `ls -la`

**Sources:** [docs/local_skill_development.md:105-112]()

### Working Copy vs Clean Cache

The cache normally contains a clean snapshot (no `.git/`, no uncommitted files). Your symlinked working copy includes:
- `.git/` directory
- IDE configuration files (`.vscode/`, `.idea/`)
- Uncommitted changes
- `node_modules/`, build artifacts

This is generally harmless—the plugin loader ignores unknown files—but be aware:
- New files that reference non-existent structures may cause confusion
- Uncommitted changes are live in Claude Code
- Test with committed state before creating pull requests

**Sources:** [docs/local_skill_development.md:114-122]()

### Testing Specific Branches

To test a specific branch or tag:

```bash
cd ~/projects/claude-skills
git checkout feature-branch

# Restart Claude Code—the symlink still points here,
# so it will load whatever is checked out
```

To compare against the released version, temporarily revert the symlink:

```bash
make dev-unlink
# Restart Claude Code—loads released version
make dev-link
# Restart Claude Code—loads working copy again
```

**Sources:** [docs/local_skill_development.md:127-138]()

---

## Release Process

The release process ensures version consistency across all artifacts and validates changes before deployment.

```mermaid
graph TB
    V["1. Update version.json<br/>Bump version field<br/>Counts auto-computed"]
    
    U["2. Run update-docs.py<br/>Sync to 7+ files:<br/>README, plugin.json,<br/>marketplace.json, etc."]
    
    C["3. Update CHANGELOG.md<br/>Add version entry<br/>with changes"]
    
    P["4. Generate Social Preview<br/>npm install puppeteer<br/>node assets/capture-screenshot.js"]
    
    VS["5. Validate Skills<br/>python scripts/validate-skills.py"]
    
    VM["6. Validate Markdown<br/>python scripts/validate-markdown.py"]
    
    VD["7. Verify Documentation<br/>python scripts/update-docs.py --check"]
    
    G["8. Grep Old Versions<br/>Check no stale references"]
    
    T["9. Tag and Push<br/>git tag vX.Y.Z<br/>git push --tags"]
    
    CI["10. CI/CD Pipeline<br/>release.yml triggers<br/>Validates + Deploys"]
    
    V --> U
    U --> C
    C --> P
    P --> VS
    VS --> VM
    VM --> VD
    VD --> G
    G --> T
    T --> CI
    
    style V fill:#e1f5ff,stroke:#333,stroke-width:2px
    style VS fill:#ffe1e1,stroke:#333,stroke-width:2px
    style VM fill:#ffe1e1,stroke:#333,stroke-width:2px
    style CI fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [CLAUDE.md:130-274]()

### Step 1: Update version.json

The `version.json` file is the single source of truth for version and counts:

```json
{
  "version": "0.4.2",
  "skillCount": 65,
  "workflowCount": 9,
  "referenceFileCount": 355
}
```

**To release a new version:**
1. Edit `version.json` and update the `version` field only
2. Do not manually update counts—they are auto-computed

**Sources:** [CLAUDE.md:135-146]()

### Step 2: Synchronize Documentation

Run `update-docs.py` to compute counts and synchronize to all files:

```bash
python scripts/update-docs.py
```

This script:
- Computes counts from the filesystem (skills, references, workflows)
- Updates `version.json` with computed counts
- Synchronizes version and counts to 7+ files:
  - `README.md`
  - `plugin.json`
  - `marketplace.json`
  - `QUICKSTART.md`
  - `ROADMAP.md`
  - `social-preview.html`
  - `site/src/content/docs/index.mdx`

**Options:**

| Flag | Purpose |
|------|---------|
| `--check` | Verify files are in sync (CI mode) |
| `--dry-run` | Preview changes without writing |

**Sources:** [CLAUDE.md:147-166]()

### Step 3: Update CHANGELOG.md

Add a new version entry at the top following [Keep a Changelog](https://keepachangelog.com) format:

```markdown
## [0.4.2] - 2024-01-15

### Added
- New skill: secure-code-guardian
- Workflow command: /project:discovery:synthesize-discovery

### Changed
- Updated react-expert with React 19 patterns
- Improved nestjs-expert authentication reference

### Fixed
- Fixed cross-reference validation in validate-skills.py
```

Add version comparison link at bottom:
```markdown
[0.4.2]: https://github.com/jeffallan/claude-skills/compare/v0.4.1...v0.4.2
```

**Sources:** [CLAUDE.md:168-189]()

### Step 4: Generate Social Preview

Regenerate the social preview image with updated counts:

```bash
npm install --no-save puppeteer
node ./assets/capture-screenshot.js
```

This creates `assets/social-preview.png` from `assets/social-preview.html` with dynamic content injection.

**Sources:** [CLAUDE.md:206-214]()

### Step 5-7: Validation Suite

Run all validation scripts:

```bash
# Validate skills
python scripts/validate-skills.py

# Validate markdown
python scripts/validate-markdown.py

# Verify documentation sync
python scripts/update-docs.py --check
```

All scripts must exit with code 0 before proceeding.

**Sources:** [CLAUDE.md:215-264]()

### Step 8: Final Verification

Check for stale version references:

```bash
grep -r "0.4.1" --include="*.md" --include="*.json" --include="*.html" \
  | grep -v CHANGELOG.md
```

This should return no results (except historical changelog entries).

**Sources:** [CLAUDE.md:266-274]()

### Step 9: Tag and Push

Create and push the version tag:

```bash
git add -A
git commit -m "Release v0.4.2"
git tag v0.4.2
git push origin main
git push --tags
```

**Sources:** [CLAUDE.md:130-274]()

### Step 10: CI/CD Pipeline

Pushing a tag matching `v*` triggers the release workflow:

```mermaid
graph TB
    TAG["Tag Push: v*"]
    
    EXTRACT["Extract Version + Changelog<br/>release.yml workflow"]
    
    VALIDATE["Reusable Validation Gate<br/>validate.yml:<br/>- validate-skills.py<br/>- validate-markdown.py<br/>- update-docs.py --check"]
    
    BUILD["Build Documentation Site<br/>npm run build<br/>Astro + Starlight"]
    
    DEPLOY["Deploy to GitHub Pages<br/>jeffallan.github.io/<br/>claude-skills/"]
    
    RELEASE["Create GitHub Release<br/>Version + Changelog<br/>+ Documentation Link"]
    
    TAG --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE -->|"Exit 0"| BUILD
    VALIDATE -.->|"Exit 1"| FAIL["Pipeline Fails<br/>Fix Issues"]
    BUILD --> DEPLOY
    DEPLOY --> RELEASE
    
    style VALIDATE fill:#fff4e1,stroke:#333,stroke-width:2px
    style FAIL fill:#ffe1e1,stroke:#333,stroke-width:2px
    style RELEASE fill:#e1ffe1,stroke:#333,stroke-width:2px
```

The `release.yml` workflow:
1. Extracts version from tag
2. Runs `validate.yml` as a reusable workflow (quality gate)
3. Builds the Astro documentation site
4. Deploys to GitHub Pages
5. Creates a GitHub Release with changelog

**If validation fails, the pipeline stops before deployment.**

**Sources:** [CLAUDE.md:130-274]()

---

## Quick Reference

### Makefile Targets

| Target | Purpose |
|--------|---------|
| `make dev-link` | Symlink working copy to plugin cache |
| `make dev-unlink` | Restore released version |

### Validation Scripts

| Script | Purpose | Exit Codes |
|--------|---------|------------|
| `python scripts/validate-skills.py` | YAML, cross-refs, counts | 0=pass, 1=fail |
| `python scripts/validate-markdown.py` | HTML, code blocks, tables | 0=pass, 1=fail |
| `python scripts/update-docs.py` | Sync version/counts | Normal mode: updates files |
| `python scripts/update-docs.py --check` | Verify sync | 0=synced, 1=out of sync |
| `python scripts/update-docs.py --dry-run` | Preview changes | Shows diffs without writing |

### Key Files

| File | Purpose |
|------|---------|
| `version.json` | Single source of truth for version and counts |
| `plugin.json` | Plugin marketplace metadata |
| `marketplace.json` | Marketplace layer metadata |
| `CHANGELOG.md` | Version history and changes |
| `assets/social-preview.html` | Template for social preview image |
| `.github/workflows/release.yml` | Tag-triggered release pipeline |
| `.github/workflows/validate.yml` | Reusable validation workflow |

### Directory Structure

| Directory | Purpose |
|-----------|---------|
| `~/.claude/plugins/marketplaces/jeffallan/claude-skills/` | Git clone managed by Claude Code |
| `~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2/` | Installed snapshot loaded by CLI |
| Your working copy | Where you develop (separate git clone) |

**Sources:** [docs/local_skill_development.md:22-27](), [CLAUDE.md:130-274]()

---

## Contribution Checklist

Before submitting a pull request:

- [ ] Symlinked working copy with `make dev-link`
- [ ] Tested changes with Claude Code restart
- [ ] Validated skills: `python scripts/validate-skills.py`
- [ ] Validated markdown: `python scripts/validate-markdown.py`
- [ ] No stale references: `grep -r "OLD_VERSION"`
- [ ] Committed with descriptive message
- [ ] Unlinked if needed: `make dev-unlink`

For release contributors:

- [ ] Updated `version.json` (version field only)
- [ ] Ran `python scripts/update-docs.py`
- [ ] Updated `CHANGELOG.md`
- [ ] Generated social preview
- [ ] All validation scripts pass
- [ ] Tagged with `git tag vX.Y.Z`
- [ ] Pushed tag to trigger CI/CD

**Sources:** [CLAUDE.md:130-274](), [docs/local_skill_development.md:1-161]()

---

