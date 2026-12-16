<!-- source: DeepWiki mcp.deepwiki.com · repo user1342/Awesome-Android-Reverse-Engineering · page 4 Repository Automation · fetched 2026-11-16 -->

# Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/py_repo_tools/generate_index_file.py](.github/py_repo_tools/generate_index_file.py)
- [.github/py_repo_tools/replace_code_of_conduct_info.py](.github/py_repo_tools/replace_code_of_conduct_info.py)
- [.github/py_repo_tools/replace_repo_links.py](.github/py_repo_tools/replace_repo_links.py)
- [.github/py_repo_tools/replace_security_policy_email.py](.github/py_repo_tools/replace_security_policy_email.py)
- [.github/py_repo_tools/repo_config.json](.github/py_repo_tools/repo_config.json)
- [.github/py_repo_tools/shell_scripts/github_downloader.sh](.github/py_repo_tools/shell_scripts/github_downloader.sh)
- [.github/workflows/Repo-Generator.yaml](.github/workflows/Repo-Generator.yaml)

</details>



This page covers the GitHub Actions workflow and the Python/shell maintenance scripts that automate repository upkeep tasks for this project. These components live entirely under `.github/` and operate on repository content files such as `README.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `assets/`. For information about the content of those files themselves, see [Overview](#1) and [Contributing](#3).

---

## Overview

The automation layer consists of one GitHub Actions workflow (`Repo-Generator.yaml`) that acts as a dispatcher, and a small collection of independent scripts under `.github/py_repo_tools/`. Each task is opt-in: a maintainer manually triggers the workflow from the GitHub UI and selects which tasks to run via boolean inputs. No task runs automatically on push or schedule.

All committed changes produced by the workflow are pushed back to the repository under the `github-actions[bot]` identity.

---

## Workflow Entry Point

**File:** [.github/workflows/Repo-Generator.yaml:1-137]()

The workflow is named `Repo Generator` and is triggered exclusively by `workflow_dispatch` — meaning it must be started manually from the GitHub Actions UI. It defines a single job, `Repo_Builder` (display name: `Repo Template Builder`), running on `ubuntu-20.04`.

### Inputs

All inputs are declared at [.github/workflows/Repo-Generator.yaml:5-38]().

| Input name | Type | Default | Purpose |
|---|---|---|---|
| `Replace_Links_In_Markdown` | boolean | false | Run `replace_repo_links.py` on `README.md` |
| `Update_Code_Of_Conduct_EMAIL` | boolean | false | Run `replace_code_of_conduct_info.py` on `CODE_OF_CONDUCT.md` |
| `Update_Security_Policy_EMAIL` | boolean | false | Run `replace_security_policy_email.py` on `SECURITY.md` |
| `Compress_Images` | boolean | false | Run `optimize-images` on `assets/` |
| `Generate_Table_Of_Contents` | boolean | false | Run `npx markdown-toc-gen` on `README.md` |
| `Generate_Metrics_File` | boolean | false | Run `lowlighter/metrics@v3.24` action |
| `Generate_Index_File` | boolean | false | Run `generate_index_file.py` to produce `index.html` |
| `Download_Files_Or_Folder` | string | `''` | Run `github_downloader.sh` with the given GitHub URL |

### Final Step: Commit and Push

Regardless of which tasks ran, the final step [.github/workflows/Repo-Generator.yaml:130-136]() always runs:

```
git config --global user.name "github-actions[bot]"
git add -A
git commit -m "Updated Content"
git push
```

This means triggering the workflow with no tasks selected will produce an empty commit.

---

## Workflow Dispatch and Task Flow

**Workflow dispatch and task routing diagram:**

```mermaid
flowchart TD
    MAINTAINER["Maintainer\n(GitHub Actions UI)"]
    MAINTAINER -->|"workflow_dispatch"| WF["Repo_Builder job\n(ubuntu-20.04)"]

    WF --> C1{"Replace_Links_In_Markdown?"}
    WF --> C2{"Generate_Metrics_File?"}
    WF --> C3{"Generate_Table_Of_Contents?"}
    WF --> C4{"Generate_Index_File?"}
    WF --> C5{"Compress_Images?"}
    WF --> C6{"Update_Code_Of_Conduct_EMAIL?"}
    WF --> C7{"Update_Security_Policy_EMAIL?"}
    WF --> C8{"Download_Files_Or_Folder != ''?"}

    C1 -->|"yes"| S1["replace_repo_links.py"]
    C2 -->|"yes"| S2["lowlighter/metrics@v3.24"]
    C3 -->|"yes"| S3["npx markdown-toc-gen update README.md"]
    C4 -->|"yes"| S4["generate_index_file.py"]
    C5 -->|"yes"| S5["optimize-images ./"]
    C6 -->|"yes"| S6["replace_code_of_conduct_info.py"]
    C7 -->|"yes"| S7["replace_security_policy_email.py"]
    C8 -->|"yes"| S8["github_downloader.sh"]

    S1 & S2 & S3 & S4 & S5 & S6 & S7 & S8 --> COMMIT["git add -A\ngit commit\ngit push"]
```

Sources: [.github/workflows/Repo-Generator.yaml:1-137]()

---

## Configuration: `repo_config.json`

**File:** [.github/py_repo_tools/repo_config.json:1-1]()

This JSON file is the shared configuration source for the three text-replacement scripts. Its current content is:

```json
{"Text_To_Replace": "MarketingPipeline/Awesome-Repo-Template", "Text_To_Replace_With": "YOUR_GITHUB_USERNAME/Your-Repo-Name", "EMAIL" : "test@example.com"}
```

| Key | Used by |
|---|---|
| `Text_To_Replace` | `replace_repo_links.py` |
| `Text_To_Replace_With` | `replace_repo_links.py` |
| `EMAIL` | `replace_code_of_conduct_info.py`, `replace_security_policy_email.py` |

To customize the automation for a fork, a maintainer updates these values before triggering the relevant workflow tasks.

---

## Script Reference

### `replace_repo_links.py`

**File:** [.github/py_repo_tools/replace_repo_links.py:1-36]()

Opens `repo_config.json` and reads `Text_To_Replace` and `Text_To_Replace_With`. Performs a plain-string `str.replace()` on the full contents of `README.md` and writes the result back in place.

- **Reads:** `.github/py_repo_tools/repo_config.json`, `README.md`
- **Writes:** `README.md`

---

### `replace_code_of_conduct_info.py`

**File:** [.github/py_repo_tools/replace_code_of_conduct_info.py:1-35]()

Opens `repo_config.json` and reads `EMAIL`. Replaces the hardcoded placeholder string `"example@hello.com"` with the configured email address in `.github/CODE_OF_CONDUCT.md`.

- **Reads:** `.github/py_repo_tools/repo_config.json`, `.github/CODE_OF_CONDUCT.md`
- **Writes:** `.github/CODE_OF_CONDUCT.md`

---

### `replace_security_policy_email.py`

**File:** [.github/py_repo_tools/replace_security_policy_email.py:1-35]()

Identical logic to `replace_code_of_conduct_info.py`, but targets `.github/SECURITY.md`. Replaces `"example@hello.com"` with `config['EMAIL']`.

- **Reads:** `.github/py_repo_tools/repo_config.json`, `.github/SECURITY.md`
- **Writes:** `.github/SECURITY.md`

---

### `generate_index_file.py`

**File:** [.github/py_repo_tools/generate_index_file.py:1-79]()

Produces a GitHub Pages–compatible `index.html` by combining:

1. **GitHub Repository API call** — reads the `INPUT_STORE` environment variable (set by the workflow to `${{ github.event.repository.url }}`), fetches JSON from that URL, and extracts `description`, `name`, and `owner.login` [.github/py_repo_tools/generate_index_file.py:14-21]().
2. **README.md contents** — read verbatim from `README.md` [.github/py_repo_tools/generate_index_file.py:27-36]().

The script writes `index.html` with a full HTML `<head>` containing Open Graph, Twitter Card, and primary meta tags built from the API data, followed by a `<body>` that renders the README using the `markdown-tag-GitHub.js` library via a `<github-md>` element [.github/py_repo_tools/generate_index_file.py:43-77]().

- **Reads:** GitHub API (via `INPUT_STORE` env var), `README.md`
- **Writes:** `index.html`
- **Env var required:** `INPUT_STORE` (the repository API URL)

---

### `github_downloader.sh`

**File:** [.github/py_repo_tools/shell_scripts/github_downloader.sh:1-27]()

A shell script that uses `svn export` to download a specific file or folder from any public GitHub repository. It accepts a GitHub URL as its first argument (`$1`), parses the user, project, branch, and subdirectory path from the URL, and runs:

```
svn --force export <constructed-svn-url> ./
```

The branch segment defaults to `trunk` (SVN's equivalent of `master`) unless a different branch name is detected at position `SECT[3]` of the parsed URL [.github/py_repo_tools/shell_scripts/github_downloader.sh:16-18]().

- **Input:** A GitHub URL passed as a workflow input string
- **Writes:** Downloaded files/folders to the current working directory

---

## Data Flow Diagram

**Script-to-file data flow, keyed to source files:**

```mermaid
flowchart LR
    CFG[".github/py_repo_tools/repo_config.json"]

    CFG -->|"Text_To_Replace\nText_To_Replace_With"| RRL[".github/py_repo_tools/replace_repo_links.py"]
    CFG -->|"EMAIL"| RCC[".github/py_repo_tools/replace_code_of_conduct_info.py"]
    CFG -->|"EMAIL"| RSP[".github/py_repo_tools/replace_security_policy_email.py"]

    RRL -->|"reads + writes"| README["README.md"]
    RCC -->|"reads + writes"| COC[".github/CODE_OF_CONDUCT.md"]
    RSP -->|"reads + writes"| SEC[".github/SECURITY.md"]

    GHAPI["GitHub Repository API\n(INPUT_STORE env var)"] --> GIF[".github/py_repo_tools/generate_index_file.py"]
    README -->|"reads"| GIF
    GIF -->|"writes"| IDX["index.html"]

    GHURL["Download_Files_Or_Folder\n(workflow input string)"] --> DL[".github/py_repo_tools/shell_scripts/github_downloader.sh"]
    DL -->|"svn export"| CWD["Working directory\n(arbitrary files)"]
```

Sources: [.github/py_repo_tools/repo_config.json:1-1](), [.github/py_repo_tools/replace_repo_links.py:1-36](), [.github/py_repo_tools/replace_code_of_conduct_info.py:1-35](), [.github/py_repo_tools/replace_security_policy_email.py:1-35](), [.github/py_repo_tools/generate_index_file.py:1-79](), [.github/py_repo_tools/shell_scripts/github_downloader.sh:1-27]()

---

## External Actions and Tools

| Step | Tool / Action | Version | Purpose |
|---|---|---|---|
| Generate Metrics | `lowlighter/metrics` | `v3.24` | Produces `stargazers-metrics.svg` using `plugin_stargazers` and `plugin_contributors` |
| Generate ToC | `npx markdown-toc-gen` | latest | Updates the table of contents section in `README.md` |
| Compress Images | `optimize-images` (pip) | latest | Losslessly compresses all images under `./` |
| Checkout | `actions/checkout` | `v2` | Checks out repository before all steps |

The metrics step requires a repository secret named `METRICS_TOKEN` to authenticate with the GitHub API [.github/workflows/Repo-Generator.yaml:57-70]().

Sources: [.github/workflows/Repo-Generator.yaml:55-104]()