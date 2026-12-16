<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 7 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/plans/2026-03-25-browser-cli-unification-implementation.md](docs/superpowers/plans/2026-03-25-browser-cli-unification-implementation.md)
- [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md](docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md)
- [sau_cli.py](sau_cli.py)
- [tests/test_douyin_declaration.py](tests/test_douyin_declaration.py)
- [tests/test_sau_browser_cli.py](tests/test_sau_browser_cli.py)
- [tests/test_tencent_verification_dialog.py](tests/test_tencent_verification_dialog.py)
- [uploader/tencent_uploader/main.py](uploader/tencent_uploader/main.py)

</details>



## Purpose and Scope

The Command Line Interface (`sau_cli.py`) serves as the unified entry point for programmatic interaction with the social-auto-upload system. It provides a standardized contract for authenticating accounts (`login`), validating credentials (`check`), and publishing content (`upload-video`, `upload-note`) across all supported browser-based platforms (Douyin, Kuaishou, Xiaohongshu, Tencent, etc.) and API-integrated tools like Bilibili.

The CLI is designed to be used by developers, automated scripts, and AI agents. For details on how AI agents utilize this interface, see [AI Agent Integration and Skills System](#1.2).

**Sources:** [sau_cli.py:1-70](), [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md:7-30]()

---

## CLI Architecture and Dispatching

The CLI operates as a thin orchestration layer that maps command-line arguments to specific `UploadRequest` dataclasses and routes them to the appropriate platform logic via a central `dispatch()` function.

### System Routing Flow

```mermaid
graph TD
    subgraph "CLI Entry"
        Main["main()<br/>sau_cli.py"]
        Parser["argparse.ArgumentParser<br/>sau_cli.py:300"]
    end

    subgraph "Routing Layer"
        Dispatch["dispatch()<br/>sau_cli.py:465"]
        ResolveAcc["resolve_account_file()<br/>sau_cli.py:267"]
    end

    subgraph "Request Objects"
        DYReq["DouyinVideoUploadRequest<br/>sau_cli.py:74"]
        XHSReq["XiaohongshuNoteUploadRequest<br/>sau_cli.py:150"]
        BiliReq["BilibiliVideoUploadRequest<br/>sau_cli.py:163"]
    end

    subgraph "Platform Implementation"
        DYUploader["DouYinVideo.upload()<br/>uploader/douyin_uploader/main.py"]
        XHSUploader["XiaoHongShuNote.upload()<br/>uploader/xiaohongshu_uploader/main.py"]
        BiliCLI["run_biliup_command()<br/>uploader/bilibili_uploader/runtime.py"]
    end

    Main --> Parser
    Parser --> Dispatch
    Dispatch --> ResolveAcc
    Dispatch --> DYReq
    Dispatch --> XHSReq
    Dispatch --> BiliReq
    
    DYReq --> DYUploader
    XHSReq --> XHSUploader
    BiliReq --> BiliCLI
```

**Sources:** [sau_cli.py:74-258](), [sau_cli.py:267-270](), [sau_cli.py:465-500]()

---

## Upload Request Dataclasses

To ensure type safety and consistent parameter passing between the CLI and the platform-specific uploaders, the system uses platform-specific `UploadRequest` dataclasses. These classes standardize fields like `title`, `tags`, and `publish_date` while allowing for platform-specific extensions (e.g., `tid` for Bilibili or `product_link` for Douyin).

For a complete reference of all request objects and their validation rules, see [Platform Request Objects and Dispatch](#7.1).

### Common Request Fields
| Field | Type | Description |
|-------|------|-------------|
| `account_name` | `str` | User-defined account identifier used to locate cookies. |
| `title` | `str` | The title of the post (mandatory). |
| `tags` | `list[str]` | List of hashtags/tags. |
| `publish_date` | `datetime \| int` | Scheduled time or `0` for immediate publishing. |
| `headless` | `bool` | Whether to run the browser in the background. |

**Sources:** [sau_cli.py:74-91](), [sau_cli.py:163-172](), [sau_cli.py:246-257]()

---

## Argument Parsing and Resolution

The CLI uses a hierarchical argument structure where the first positional argument is the `platform`, followed by the `action`.

### Key Resolution Logic
- **Account Files:** The `resolve_account_file()` function constructs the path to the cookie JSON in the `cookies/` directory based on the platform and account name [sau_cli.py:267-270]().
- **Tag Parsing:** Input strings (e.g., `"tag1,tag2"`) are split into lists during the dispatch phase.
- **Schedule Resolution:** Human-readable date strings are converted to `datetime` objects using the `SCHEDULE_FORMAT` (`%Y-%m-%d %H:%M`) [sau_cli.py:70]().
- **Terminal Detection:** `has_interactive_terminal()` determines if the script is running in a shell that can display QR codes [sau_cli.py:259-260]().

**Sources:** [sau_cli.py:70](), [sau_cli.py:259-270]()

---

## Unified Upload Model

Following the browser CLI unification refactor, all browser platforms follow a strict semantic model for content:
1. **Video Upload:** Uses `title` + `description` + `tags`.
2. **Note (Image) Upload:** Uses `title` + `note` + `tags`.

This prevents the historical ambiguity where "description" and "note" were used interchangeably across platforms like Douyin and Kuaishou.

### Entity Mapping Diagram

```mermaid
classDiagram
    class CLI_Contract {
        +String platform
        +String account
        +String action
    }
    class VideoModel {
        +String title
        +String description
        +List tags
    }
    class NoteModel {
        +String title
        +String note
        +List tags
    }
    
    CLI_Contract --> VideoModel : action == upload-video
    CLI_Contract --> NoteModel : action == upload-note
    
    VideoModel ..> DouYinVideo : maps to
    VideoModel ..> KSVideo : maps to
    NoteModel ..> XiaoHongShuNote : maps to
```

**Sources:** [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md:98-158](), [sau_cli.py:74-161]()

---

## Bilibili CLI Integration

Unlike browser-based platforms that use Playwright automation, Bilibili integration is handled via the `biliup` binary. The CLI routes Bilibili requests to `run_biliup_command`, which manages binary lifecycle and command execution.

For details on how the Bilibili CLI handles category TIDs and binary updates, see [Bilibili CLI and biliup Integration](#7.2).

**Sources:** [sau_cli.py:22](), [uploader/bilibili_uploader/runtime.py:1-50]()

---

## Usage Examples

### Account Login
Initiates a headed browser session for QR code scanning.
```bash
python sau_cli.py douyin login --account my_account
```

### Video Upload (Scheduled)
Uploads a video with a specific description and schedule.
```bash
python sau_cli.py douyin upload-video \
  --account my_account \
  --file ./video.mp4 \
  --title "My Title" \
  --desc "Detailed description" \
  --tags "tag1,tag2" \
  --schedule "2026-04-01 10:00"
```

### Note Upload (Immediate)
Uploads multiple images as a "Note" or "图文".
```bash
python sau_cli.py xiaohongshu upload-note \
  --account my_xhs \
  --images ./img1.jpg ./img2.jpg \
  --title "Travel Vlog" \
  --note "Check out these photos!"
```

**Sources:** [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md:100-140](), [tests/test_sau_browser_cli.py:23-40]()

---

