<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · page 4 Release Engineering · fetched 2026-12-07 -->

# Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gemini-release.yml](.github/workflows/gemini-release.yml)
- [.gitignore](.gitignore)
- [scripts/bump.sh](scripts/bump.sh)
- [scripts/package-gemini.sh](scripts/package-gemini.sh)

</details>



The release engineering subsystem handles repository version synchronization across multiple host configuration manifests and automates release asset distribution. It ensures that version updates propagate uniformly to all host-specific JSON declarations and packages verified release archives for distribution channels.

For details on the specific child topics, see:
- [Version Bumping](#4.1)
- [Gemini Packaging and CI](#4.2)

```mermaid
graph TD
    subgraph "Version Synchronization"
        A["scripts/bump.sh"] --> B["plugins/obsidian/plugin.json"]
        A --> C["plugins/obsidian/.claude-plugin/plugin.json"]
        A --> D["plugins/obsidian/.cursor-plugin/plugin.json"]
        A --> E["plugins/obsidian/.antigravity-plugin/plugin.json"]
        A --> F["plugins/obsidian/gemini-extension.json"]
        A --> G[".claude-plugin/marketplace.json"]
    end
    subgraph "Packaging and CI Pipeline"
        H[".github/workflows/gemini-release.yml"] --> I["scripts/package-gemini.sh"]
        I --> J["dist/obsidian-gemini.tar.gz"]
    end
```
Sources: [scripts/bump.sh:1-41](), [scripts/package-gemini.sh:1-19](), [.github/workflows/gemini-release.yml:1-34]()

## 4.1. Version Bumping

Version increments are managed centrally by `scripts/bump.sh` [scripts/bump.sh:1-41](). This script reads the current version from the primary host manifest file, computes the next semantic version value based on argument inputs (`major`, `minor`, `patch`, or an explicit version string), and executes a Perl-based in-place substitution pipeline across all tracked plugin and marketplace manifests [scripts/bump.sh:20-39]().

Keeping multiple host manifests synchronized prevents version drift between platforms like Claude Code, Cursor, Antigravity, and Gemini. For a deep dive into argument parsing modes, manifest synchronization lists, and stream editing patterns, see [Version Bumping](#4.1).

Sources: [scripts/bump.sh:1-41]()

## 4.2. Gemini Packaging and CI

Distribution for Gemini-compatible execution environments relies on automated GitHub Actions pipelines and local staging scripts [scripts/package-gemini.sh:1-20] [.github/workflows/gemini-release.yml:1-34](). The workflow validates that the release tag matches `plugins/obsidian/gemini-extension.json` [.github/workflows/gemini-release.yml:18-26](), invokes `scripts/package-gemini.sh` to stage configuration files, dereferences symlinks recursively [scripts/package-gemini.sh:12-14](), and builds a compressed archive (`dist/obsidian-gemini.tar.gz`) which is uploaded to GitHub Releases [.github/workflows/gemini-release.yml:28-34]().

Build outputs are excluded from version control via `.gitignore` [.gitignore:1](). For comprehensive documentation on archive structure constraints, staging mechanics, and workflow permission structures, see [Gemini Packaging and CI](#4.2).

Sources: [.github/workflows/gemini-release.yml:1-34](), [scripts/package-gemini.sh:1-19](), [.gitignore:1]()

---

