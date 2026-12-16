<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page code-review Plugin · fetched 2026-11-22 -->

# code-review Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-review/.claude-plugin/plugin.json](plugins/code-review/.claude-plugin/plugin.json)
- [plugins/code-review/README.md](plugins/code-review/README.md)
- [plugins/code-review/commands/code-review.md](plugins/code-review/commands/code-review.md)
- [plugins/example-plugin/.claude-plugin/plugin.json](plugins/example-plugin/.claude-plugin/plugin.json)

</details>



## Overview and Purpose

The `code-review` plugin provides the `/code-review` command for reviewing pull requests with multiple specialized agents. Its workflow checks whether a review should proceed, gathers relevant `CLAUDE.md` files, summarizes the pull request, and runs parallel reviews for guideline compliance and bugs. Findings are validated before they are reported; the README describes an 80-point confidence threshold for filtering findings. [plugins/code-review/README.md:1-8]()[plugins/code-review/README.md:15-25]()[plugins/code-review/README.md:78-83]()[plugins/code-review/commands/code-review.md:15-58]()

The command can report findings in the terminal or, with `--comment`, post a summary or inline comments to the pull request. It uses GitHub CLI (`gh`) for pull request interaction and an inline-comment tool for issue comments. [plugins/code-review/README.md:27-34]()[plugins/code-review/commands/code-review.md:60-78]()[plugins/code-review/commands/code-review.md:89-109]()

Sources: [plugins/code-review/README.md:1-8](), [plugins/code-review/README.md:15-34](), [plugins/code-review/README.md:78-83](), [plugins/code-review/commands/code-review.md:15-78](), [plugins/code-review/commands/code-review.md:89-109]()

## Architecture and Data Flow

The plugin’s implementation is centered on a Markdown command definition rather than separate review-agent files in the provided contents. The command directs Claude to launch agents and subagents for eligibility checks, guideline discovery, change summarization, independent reviews, and finding validation. [plugins/code-review/commands/code-review.md:1-5]()[plugins/code-review/commands/code-review.md:13-58]()

### Review Workflow: Natural Language to Code Entity Space

The diagram maps the user-facing `/code-review` request to the command file and the named tools and agent roles in its instructions. The `haiku`, `sonnet`, and `Opus` labels describe the model choices specified by the command; the agents are launched as workflow steps rather than defined as plugin files in the provided contents. [plugins/code-review/commands/code-review.md:7-40]()

```mermaid
flowchart TD
    User["User requests /code-review"] --> Cmd["commands/code-review.md"]
    Cmd --> Eligibility["haiku agent: PR eligibility"]
    Eligibility -->|"Proceed"| Guidelines["haiku agent: find CLAUDE.md paths"]
    Guidelines --> Summary["sonnet agent: summarize PR"]
    Summary --> Reviews["Launch four parallel review agents"]
    Reviews --> Compliance["Agents 1 and 2: CLAUDE.md compliance"]
    Reviews --> DiffBug["Agent 3: Opus bug review of diff"]
    Reviews --> ChangedCode["Agent 4: Opus review of introduced code"]
    Compliance --> Findings["Candidate issues"]
    DiffBug --> Findings
    ChangedCode --> Findings
    Findings --> Validation["Per-issue validation subagents"]
    Validation --> Filter["Discard unvalidated findings"]
    Filter --> Output["Terminal summary"]
    Output --> CommentCheck{"--comment provided?"}
    CommentCheck -->|"No"| Stop["Stop"]
    CommentCheck -->|"Yes, no issues"| SummaryComment["gh pr comment"]
    CommentCheck -->|"Yes, issues"| Inline["mcp__github_inline_comment__create_inline_comment"]
```

Sources: [plugins/code-review/commands/code-review.md:7-78]()

### Entry Points and Tool Permissions: Natural Language to Code Entity Space

The command’s YAML frontmatter defines its description, invocation setting, and allowed tool patterns. The body specifies when to use `gh` and when to invoke `mcp__github_inline_comment__create_inline_comment`; it explicitly directs the workflow to use the GitHub CLI rather than web fetch. [plugins/code-review/commands/code-review.md:1-5]()[plugins/code-review/commands/code-review.md:72-78]()[plugins/code-review/commands/code-review.md:89-109]()

```mermaid
flowchart LR
    User["/code-review [--comment]"] --> Command["commands/code-review.md"]
    Command --> Allowed["allowed-tools frontmatter"]
    Allowed --> GHView["gh pr view"]
    Allowed --> GHDiff["gh pr diff"]
    Allowed --> GHComment["gh pr comment"]
    Allowed --> InlineTool["mcp__github_inline_comment__create_inline_comment"]
    GHView --> Review["PR metadata and eligibility"]
    GHDiff --> Review
    Review --> Output["Terminal findings"]
    Output -->|"--comment and findings"| InlineTool
    Output -->|"--comment and no findings"| GHComment
```

Sources: [plugins/code-review/commands/code-review.md:1-5](), [plugins/code-review/commands/code-review.md:60-78](), [plugins/code-review/commands/code-review.md:89-109]()

## Specialized Review Agents

The command launches four independent review agents after the PR has passed the initial eligibility check, relevant guideline paths have been gathered, and a summary has been produced. Agents 1 and 2 check compliance with applicable `CLAUDE.md` guidance. Agent 3 reviews the diff for obvious bugs without reading extra context, while Agent 4 examines problems in introduced code, including security issues or incorrect logic. [plugins/code-review/commands/code-review.md:15-40]()

| Agent or phase | Model or role specified | Responsibility |
|---|---|---|
| Eligibility check | `haiku` agent | Stop if the PR is closed, draft, does not need review, or already has a Claude comment. [plugins/code-review/commands/code-review.md:15-23]() |
| Guideline discovery | `haiku` agent | Return paths for the root `CLAUDE.md`, if present, and guideline files in directories containing changed files. [plugins/code-review/commands/code-review.md:25-27]() |
| Change summary | `sonnet` agent | View the PR and summarize its changes. [plugins/code-review/commands/code-review.md:29-29]() |
| Agents 1 and 2 | `sonnet` compliance agents | Audit changes against applicable `CLAUDE.md` files. [plugins/code-review/commands/code-review.md:31-35]() |
| Agent 3 | `Opus` bug agent | Scan the diff for significant, obvious bugs, without relying on context outside the diff. [plugins/code-review/commands/code-review.md:36-37]() |
| Agent 4 | `Opus` bug agent | Look for issues in changed code, including security issues and incorrect logic. [plugins/code-review/commands/code-review.md:39-40]() |
| Validation subagents | `Opus` for bugs; `sonnet` for guideline violations | Independently validate candidate issues before they are included. [plugins/code-review/commands/code-review.md:56-58]() |

For compliance checks, the command restricts the applicable guidance to `CLAUDE.md` files whose paths are ancestors of, or otherwise share a path with, the reviewed file. It also instructs agents to receive the PR title and description to help them assess author intent. [plugins/code-review/commands/code-review.md:33-35]()[plugins/code-review/commands/code-review.md:54-56]()

The review is explicitly high-signal: agents should flag compile or parse failures, definite incorrect results, and clear, unambiguous guideline violations. They should not report style concerns, subjective suggestions, or potential issues that depend on specific inputs or state. Candidate findings are validated by per-issue subagents; findings not validated in that step are filtered out. [plugins/code-review/commands/code-review.md:42-58]()

Sources: [plugins/code-review/commands/code-review.md:15-58]()

### Confidence-Based Filtering

The README describes scoring issues from 0 to 100 and filtering out issues below 80. It characterizes scores from 75 as highly confident and 100 as certain. The command adds a validation stage: for each candidate bug or logic issue, an `Opus` subagent checks whether the issue is real; for a `CLAUDE.md` violation, a `sonnet` subagent checks whether the rule applies and is actually violated. Findings not validated are excluded. [plugins/code-review/README.md:21-25]()[plugins/code-review/README.md:78-83]()[plugins/code-review/commands/code-review.md:56-58]()

| README confidence score | Description in README |
|---:|---|
| 0 | Not confident; false positive. [plugins/code-review/README.md:78-80]() |
| 25 | Somewhat confident; might be real. [plugins/code-review/README.md:80-81]() |
| 50 | Moderately confident; real but minor. [plugins/code-review/README.md:81-82]() |
| 75 | Highly confident; real and important. [plugins/code-review/README.md:82-83]() |
| 100 | Absolutely certain; definitely real. [plugins/code-review/README.md:82-83]() |

The README’s documented cutoff is 80. The command text specifies validation and filtering but does not name a numeric threshold, so the numeric cutoff is documented here as README behavior rather than as a command-level setting. [plugins/code-review/README.md:21-25]()[plugins/code-review/commands/code-review.md:56-58]()

The command also lists findings that should not be flagged: pre-existing issues, code that is correct despite appearing buggy, pedantic nitpicks, issues a linter would catch, general quality concerns unless required by `CLAUDE.md`, and issues silenced in code. [plugins/code-review/commands/code-review.md:80-87]()

Sources: [plugins/code-review/README.md:21-25](), [plugins/code-review/README.md:78-91](), [plugins/code-review/commands/code-review.md:42-58](), [plugins/code-review/commands/code-review.md:80-87]()

## Implementation Details

### Plugin Manifest

The plugin manifest is `plugins/code-review/.claude-plugin/plugin.json`. It names the plugin `code-review`, describes automated PR review using multiple specialized agents and confidence-based scoring, sets version `1.0.1`, and identifies Anthropic as the author. [plugins/code-review/.claude-plugin/plugin.json:1-9]()

Sources: [plugins/code-review/.claude-plugin/plugin.json:1-9]()

### Command Definition

The user-facing command is defined in `plugins/code-review/commands/code-review.md`. Its frontmatter sets the description to “Code review a pull request,” allows selected `gh` commands and the GitHub inline-comment tool, and sets `disable-model-invocation` to `false`. The command body provides the orchestration instructions, including the sequence of checks, agent roles, finding validation, and output behavior. [plugins/code-review/commands/code-review.md:1-5]()[plugins/code-review/commands/code-review.md:7-109]()

Sources: [plugins/code-review/commands/code-review.md:1-5](), [plugins/code-review/commands/code-review.md:7-109]()

### Pull Request Eligibility and Review Preparation

The first agent checks whether the PR is closed, draft, trivial or otherwise not in need of review, or already has a Claude comment. If any condition applies, the command says to stop. The instructions explicitly note that Claude-generated PRs should still be reviewed. [plugins/code-review/commands/code-review.md:15-23]()

If review proceeds, a second agent returns paths—not contents—for relevant `CLAUDE.md` files: the root file if it exists and files in directories containing PR-modified files. A third agent summarizes the PR. The README’s feature list also describes review as focused on changes rather than pre-existing issues. [plugins/code-review/commands/code-review.md:25-29]()[plugins/code-review/README.md:50-57]()

Sources: [plugins/code-review/commands/code-review.md:15-29](), [plugins/code-review/README.md:50-57]()

### Finding Validation and Output

After the parallel review, the command launches validation subagents for candidate issues from the two bug agents. It directs those subagents to receive the PR title, description, and issue details; it specifies `Opus` for bugs and logic issues and `sonnet` for guideline violations. Only validated findings are retained. [plugins/code-review/commands/code-review.md:56-58]()

The command always asks for a terminal summary. Without `--comment`, the workflow stops after that output and must not post GitHub comments. With `--comment`, it posts a summary via `gh pr comment` if there are no findings; if there are findings, it proceeds to post one inline comment per unique issue using `mcp__github_inline_comment__create_inline_comment`. [plugins/code-review/commands/code-review.md:60-78]()

For inline comments, the command asks for a brief issue description and permits a committable suggestion only for a small, self-contained fix that fully resolves the issue. Larger or multi-location fixes should be described without a suggestion block. It also requires a full commit SHA and line-range link format for code references. [plugins/code-review/commands/code-review.md:72-78]()[plugins/code-review/commands/code-review.md:93-109]()

Sources: [plugins/code-review/commands/code-review.md:56-78](), [plugins/code-review/commands/code-review.md:93-109]()

### GitHub CLI Integration and Requirements

The command’s allowed tools include selected `gh` operations for viewing PRs, retrieving diffs, and posting PR comments, as well as issue-related commands and the inline-comment tool. Its instructions say to use `gh` to interact with GitHub and not to use web fetch. [plugins/code-review/commands/code-review.md:1-5]()[plugins/code-review/commands/code-review.md:89-92]()

The README lists a Git repository with GitHub integration and an installed, authenticated GitHub CLI as requirements. It states that `CLAUDE.md` files are optional but recommended for guideline checking. [plugins/code-review/README.md:143-147]()

Sources: [plugins/code-review/commands/code-review.md:1-5](), [plugins/code-review/commands/code-review.md:89-92](), [plugins/code-review/README.md:143-147]()

### Usage

The command accepts an optional `--comment` argument. By default, it outputs findings to the terminal; with the flag, it can post a PR comment. [plugins/code-review/README.md:27-34]()[plugins/code-review/commands/code-review.md:60-78]()

| Invocation | Behavior |
|---|---|
| `/code-review` | Run the review and report its summary to the terminal; do not post GitHub comments. [plugins/code-review/README.md:27-34]()[plugins/code-review/commands/code-review.md:60-65]() |
| `/code-review --comment` | Run the review and post a no-issues summary or inline comments for findings. [plugins/code-review/README.md:27-34]()[plugins/code-review/commands/code-review.md:66-78]() |

Sources: [plugins/code-review/README.md:27-34](), [plugins/code-review/commands/code-review.md:60-78]()

## Workflow Integration

The README describes using `/code-review` on a PR branch to review locally, apply any needed fixes, and optionally rerun with `--comment` to post feedback. It also describes using the command with `--comment` as part of a PR-triggered CI/CD workflow. [plugins/code-review/README.md:118-141]()

Sources: [plugins/code-review/README.md:118-141]()

---

