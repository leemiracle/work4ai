<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-code · extra page Git Backend & Diff Parsing · fetched 2026-11-13 -->

# Git Backend & Diff Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mods/diff/hooks/backend/backend-of.ts](mods/diff/hooks/backend/backend-of.ts)
- [mods/diff/hooks/backend/installed-backend-probes.ts](mods/diff/hooks/backend/installed-backend-probes.ts)
- [mods/diff/hooks/backend/types/backend-host/backend-host.ts](mods/diff/hooks/backend/types/backend-host/backend-host.ts)
- [mods/diff/hooks/backend/types/backend-probe/backend-probe.ts](mods/diff/hooks/backend/types/backend-probe/backend-probe.ts)
- [mods/diff/hooks/backend/types/backend-words/backend-words.ts](mods/diff/hooks/backend/types/backend-words/backend-words.ts)
- [mods/diff/hooks/backend/types/backend/backend.ts](mods/diff/hooks/backend/types/backend/backend.ts)
- [mods/diff/hooks/git/argv/diff-leading-args.ts](mods/diff/hooks/git/argv/diff-leading-args.ts)
- [mods/diff/hooks/git/argv/hunks-args/hunks-args.ts](mods/diff/hooks/git/argv/hunks-args/hunks-args.ts)
- [mods/diff/hooks/git/argv/hunks-args/index.ts](mods/diff/hooks/git/argv/hunks-args/index.ts)
- [mods/diff/hooks/git/argv/index.ts](mods/diff/hooks/git/argv/index.ts)
- [mods/diff/hooks/git/fetch-diff/fetch-diff.ts](mods/diff/hooks/git/fetch-diff/fetch-diff.ts)
- [mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts](mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts)
- [mods/diff/hooks/git/fetch-hunks/index.ts](mods/diff/hooks/git/fetch-hunks/index.ts)
- [mods/diff/hooks/git/fetch-hunks/is-last-of-diff/index.ts](mods/diff/hooks/git/fetch-hunks/is-last-of-diff/index.ts)
- [mods/diff/hooks/git/fetch-hunks/is-last-of-diff/is-last-of-diff.ts](mods/diff/hooks/git/fetch-hunks/is-last-of-diff/is-last-of-diff.ts)
- [mods/diff/hooks/git/fetch-hunks/with-closing-line/index.ts](mods/diff/hooks/git/fetch-hunks/with-closing-line/index.ts)
- [mods/diff/hooks/git/fetch-hunks/with-closing-line/with-closing-line.ts](mods/diff/hooks/git/fetch-hunks/with-closing-line/with-closing-line.ts)
- [mods/diff/hooks/git/git-backend-of.ts](mods/diff/hooks/git/git-backend-of.ts)
- [mods/diff/hooks/git/git-words/git-words.ts](mods/diff/hooks/git/git-words/git-words.ts)
- [mods/diff/hooks/git/index.ts](mods/diff/hooks/git/index.ts)
- [mods/diff/hooks/git/parse/index.ts](mods/diff/hooks/git/parse/index.ts)
- [mods/diff/hooks/git/parse/is-body-line/is-body-line.ts](mods/diff/hooks/git/parse/is-body-line/is-body-line.ts)
- [mods/diff/hooks/git/parse/is-whole-listing/is-whole-listing.ts](mods/diff/hooks/git/parse/is-whole-listing/is-whole-listing.ts)
- [mods/diff/hooks/git/parse/parse-file-diff.ts](mods/diff/hooks/git/parse/parse-file-diff.ts)
- [mods/diff/hooks/git/probes/datings-of/datings-of.ts](mods/diff/hooks/git/probes/datings-of/datings-of.ts)
- [mods/diff/hooks/git/probes/index.ts](mods/diff/hooks/git/probes/index.ts)
- [mods/diff/hooks/git/probes/is-transient.ts](mods/diff/hooks/git/probes/is-transient.ts)
- [mods/diff/hooks/git/probes/rebase-marks/index.ts](mods/diff/hooks/git/probes/rebase-marks/index.ts)
- [mods/diff/hooks/git/probes/rebase-marks/rebase-marks.ts](mods/diff/hooks/git/probes/rebase-marks/rebase-marks.ts)
- [mods/diff/hooks/git/probes/stats-of.ts](mods/diff/hooks/git/probes/stats-of.ts)
- [mods/diff/hooks/git/probes/tag-pre-session.ts](mods/diff/hooks/git/probes/tag-pre-session.ts)
- [mods/diff/hooks/git/probes/transient-state-files/transient-state-files.ts](mods/diff/hooks/git/probes/transient-state-files/transient-state-files.ts)
- [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts](mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts)
- [mods/diff/hooks/git/tiers/with-untracked/merged-with-untracked/merged-with-untracked.ts](mods/diff/hooks/git/tiers/with-untracked/merged-with-untracked/merged-with-untracked.ts)
- [mods/diff/hooks/git/types/diff-data/diff-data.ts](mods/diff/hooks/git/types/diff-data/diff-data.ts)
- [mods/diff/hooks/git/types/git-deps/git-deps.ts](mods/diff/hooks/git/types/git-deps/git-deps.ts)
- [mods/diff/hooks/index.ts](mods/diff/hooks/index.ts)
- [mods/diff/hooks/limits/sizes/max-files-for-details.ts](mods/diff/hooks/limits/sizes/max-files-for-details.ts)
- [mods/diff/hooks/limits/timing/index.ts](mods/diff/hooks/limits/timing/index.ts)
- [mods/diff/hooks/limits/timing/slow-refresh-rest-max-ms.ts](mods/diff/hooks/limits/timing/slow-refresh-rest-max-ms.ts)
- [mods/diff/hooks/limits/timing/timed-out-rest-max-ms.ts](mods/diff/hooks/limits/timing/timed-out-rest-max-ms.ts)
- [mods/diff/hooks/limits/timing/timed-out-rest-ms.ts](mods/diff/hooks/limits/timing/timed-out-rest-ms.ts)
- [mods/diff/hooks/names/texts/untracked-withheld-text-of.ts](mods/diff/hooks/names/texts/untracked-withheld-text-of.ts)
- [mods/diff/hooks/pane-state/empty-state-of.ts](mods/diff/hooks/pane-state/empty-state-of.ts)
- [mods/diff/hooks/pane-state/mode-label-of/mode-label-of.ts](mods/diff/hooks/pane-state/mode-label-of/mode-label-of.ts)
- [mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts](mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts)
- [mods/diff/hooks/views/index.ts](mods/diff/hooks/views/index.ts)
- [mods/diff/hooks/views/inset-of/index.ts](mods/diff/hooks/views/inset-of/index.ts)
- [mods/diff/tests/fixtures/fetch-diff/apply-mailing.ts](mods/diff/tests/fixtures/fetch-diff/apply-mailing.ts)
- [mods/diff/tests/fixtures/fetch-diff/apply-rebasing.ts](mods/diff/tests/fixtures/fetch-diff/apply-rebasing.ts)
- [mods/diff/tests/fixtures/fetch-diff/index.ts](mods/diff/tests/fixtures/fetch-diff/index.ts)
- [mods/diff/tests/fixtures/fetch-diff/mailing.ts](mods/diff/tests/fixtures/fetch-diff/mailing.ts)
- [mods/diff/tests/fixtures/fetch-diff/rebase-applying.ts](mods/diff/tests/fixtures/fetch-diff/rebase-applying.ts)
- [mods/diff/tests/fixtures/fetch-diff/rebase-head-left.ts](mods/diff/tests/fixtures/fetch-diff/rebase-head-left.ts)
- [mods/diff/tests/git.test.ts](mods/diff/tests/git.test.ts)
- [mods/diff/tests/git/fetch-diff.test.ts](mods/diff/tests/git/fetch-diff.test.ts)

</details>



This page details the implementation of the Git backend within the `diff` mod, focusing on how it interacts with Git, parses diff output, and manages file state. It covers the core components responsible for executing Git commands, handling baselines, identifying untracked files, tracking `HEAD` movement via `headKeyOf`, and extracting diff hunks for display.

## `gitBackendOf` and `GitDeps`

The `gitBackendOf` function [mods/diff/hooks/git/git-backend-of.ts:23-81]() is the entry point for initializing the Git backend. It takes a `Backend.BackendHost` [mods/diff/hooks/backend/types/backend-host/backend-host.ts:12-23]() as input, which provides methods for running processes (`host.run`), querying file modification times (`host.mtimeOf`), listing directory entries (`host.entryKindsOf`), and accessing session start time.

The primary responsibility of `gitBackendOf` is to establish a "pinned" Git execution environment. Once the repository's top-level directory is identified using `git rev-parse --show-toplevel` [mods/diff/hooks/git/git-backend-of.ts:43](), all subsequent Git commands are executed with `--git-dir` and `--work-tree` arguments pointing to this top-level directory, with `cwd` set to the repository root [mods/diff/hooks/git/git-backend-of.ts:30-36]().

The `GitDeps` type [mods/diff/hooks/git/types/git-deps/git-deps.ts:10-55]() encapsulates all necessary dependencies for Git operations within the `diff` mod:
*   `run`: A `GitRun` function executing Git commands pinned to the repository [mods/diff/hooks/git/types/git-deps/git-deps.ts:14-14]()
*   `repository`: A `Repository` object containing directory configurations [mods/diff/hooks/git/types/git-deps/git-deps.ts:19-19]()
*   `mtimeOf`: Resolves a path's modification time in epoch milliseconds [mods/diff/hooks/git/types/git-deps/git-deps.ts:25-25]()
*   `entryKindsOf`: Lists directory entries with their respective entry kinds [mods/diff/hooks/git/types/git-deps/git-deps.ts:31-31]()
*   `sessionStartMs`: The timestamp when the session started [mods/diff/hooks/git/types/git-deps/git-deps.ts:33-33]()
*   `baseline`: A `ReadonlySet<string>` of paths dirty when the backend first fetched [mods/diff/hooks/git/types/git-deps/git-deps.ts:42-42]()
*   `cutBases`: A `Set<string>` tracking bases whose listing exceeded host caps [mods/diff/hooks/git/types/git-deps/git-deps.ts:49-49]()
*   `onBranchBase`: Telemetry callback when branch mode resolves its base [mods/diff/hooks/git/types/git-deps/git-deps.ts:54-54]()

If `gitBackendOf` cannot locate a valid Git working tree, it returns `null` [mods/diff/hooks/git/git-backend-of.ts:45-47]().

```mermaid
graph TD
    BackendHost["BackendHost"] -->|host.run / host.mtimeOf| gitBackendOf["gitBackendOf()"]
    gitBackendOf -->|Probes.repositoryOf| RepoCheck{"Repository Found?"}
    RepoCheck -- No --> NullReturn["Return null"]
    RepoCheck -- Yes --> InitDeps["Construct GitDeps & Pinned Run"]
    InitDeps --> GitDepsStruct["GitDeps"]
    
    subgraph "GitDeps Fields"
        Run["run: GitRun"]
        Repo["repository: Repository"]
        Mtime["mtimeOf: Function"]
        Entries["entryKindsOf: Function"]
        Start["sessionStartMs: number"]
        Base["baseline: ReadonlySet<string>"]
    end
    
    InitDeps --> Run
    InitDeps --> Repo
    InitDeps --> Mtime
    InitDeps --> Entries
    InitDeps --> Start
    InitDeps --> Base
```
**Diagram: Git Backend Initialization Flow (Code Entity Space)**
Sources: [mods/diff/hooks/backend/types/backend-host/backend-host.ts:12-23](), [mods/diff/hooks/git/git-backend-of.ts:23-81](), [mods/diff/hooks/git/types/git-deps/git-deps.ts:10-55]()

Sources: [mods/diff/hooks/backend/types/backend-host/backend-host.ts:12-23](), [mods/diff/hooks/git/git-backend-of.ts:23-81](), [mods/diff/hooks/git/types/git-deps/git-deps.ts:10-55]()

## Pinned Git Execution & DIFF_LEADING_ARGS

All Git commands executed by the `diff` mod are pinned to the repository root. The `runOf` closure in `gitBackendOf` intercepts invocation arguments and prepends pinned lead arguments [mods/diff/hooks/git/git-backend-of.ts:26-41](). 

Child processes run with environment settings defined in `Argv.GIT_CHILD_ENV`, incorporating `LC_ALL=C` to maintain consistent output across localizations. When fetching file hunks or individual diffs, the leading configuration specified in `DIFF_LEADING_ARGS` is applied [mods/diff/hooks/git/argv/diff-leading-args.ts:9-20]() to ensure root-relative paths, disable external diff and textconv drivers, ignore dirty submodules, and enforce raw-blob behaviors.

Sources: [mods/diff/hooks/git/git-backend-of.ts:26-41](), [mods/diff/hooks/git/argv/diff-leading-args.ts:9-20]()

## Baselines and Dirty-Path Probes

The `baseline` isolates pre-session modifications from edits made during the session [mods/diff/hooks/git/types/git-deps/git-deps.ts:42-42](). It is populated lazily on the initial `fetchDiff` call via `Probes.dirtyPathsOf(run)` [mods/diff/hooks/git/git-backend-of.ts:69-73]().

`dirtyPathsOf` executes `git status --porcelain -z --untracked-files=all --no-renames --ignore-submodules=dirty` [mods/diff/hooks/git/probes/dirty-paths-of/dirty-paths-of.ts:20-27](). The `-z` flag ensures null-terminated stream parsing. Once captured, the resulting `ReadonlySet<string>` is stored and referenced by downstream probes to determine whether a file existed in a modified state prior to session launch.

```mermaid
graph TD
    FetchDiff["fetchDiff()"] --> CheckBaseline{"baseline initialized?"}
    CheckBaseline -- No --> RunDirty["Probes.dirtyPathsOf(run)"]
    RunDirty --> GitStatus["git status --porcelain -z"]
    GitStatus --> ParseOutput["Parse null-terminated entries"]
    ParseOutput --> SetBaseline["Store ReadonlySet in baseline"]
    CheckBaseline -- Yes --> UseCached["Reuse cached baseline"]
```
**Diagram: Baseline Loading Pipeline**
Sources: [mods/diff/hooks/git/git-backend-of.ts:69-73](), [mods/diff/hooks/git/probes/dirty-paths-of/dirty-paths-of.ts:20-27]()

Sources: [mods/diff/hooks/git/git-backend-of.ts:69-73](), [mods/diff/hooks/git/types/git-deps/git-deps.ts:42-42]()

## Untracked File Tiers

Untracked files require specialized processing because `git diff` does not output line changes for them. The `untrackedRowsOf` helper categorizes untracked paths using a `DatingContext`:
*   **Probing Limits**: Capped at `Limits.MAX_UNTRACKED_PROBES` to restrict filesystem overhead [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts:25-25]().
*   **Pre-Session Evaluation**: Uses timestamp probes to distinguish files created before versus during the active session [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts:28-34]().
*   **Path Safety**: Validates paths against `SAFE_PATHSPEC_PATTERN` (`/^[\p{L}\p{N}._/@+-]+$/u`) to prevent quote injection when passed to external shell commands [mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts:8-8]().

Sources: [mods/diff/hooks/git/probes/untracked-rows-of/untracked-rows-of.ts:20-59](), [mods/diff/hooks/views/detail/placeholder-of/safe-pathspec-pattern/safe-pathspec-pattern.ts:8-8]()

## numstat, statsOf, and File-Diff Parsing

The `statsOf` function coordinates overall repository stats retrieval using `git diff <base> --shortstat` and `git diff <base> --numstat -z` [mods/diff/hooks/git/probes/stats-of.ts:16-69]().
*   **Cut Bases Management**: If a numstat response exceeds host output capacities or limits, the base is recorded in `cutBases`, falling back to `--shortstat` [mods/diff/hooks/git/probes/stats-of.ts:24-36]().
*   **Size Caps**: Past `MAX_FILES_FOR_DETAILS` (`500` files), per-file rows are dropped, retaining only overall totals [mods/diff/hooks/git/probes/stats-of.ts:33-35](), [mods/diff/hooks/limits/sizes/max-files-for-details.ts:1-5]().
*   **File Parsing**: Individual diff lines are split and parsed into structured file metrics.

Sources: [mods/diff/hooks/git/probes/stats-of.ts:16-69](), [mods/diff/hooks/limits/sizes/max-files-for-details.ts:1-5]()

## Hunk Fetching

When file details are requested, `fetchHunks` invokes targeted repository reads via `fetchHunks(run, data, files)` [mods/diff/hooks/git/git-backend-of.ts:74-74](). 

It checks whether target files support body parsing (filtering out binary files, renames without content, or unsupported states), executes pinned queries with literal pathspecs, parses output streams, and appends closing formatters where required [mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts:21-51]().

Sources: [mods/diff/hooks/git/git-backend-of.ts:74-74](), [mods/diff/hooks/git/fetch-hunks/fetch-hunks.ts:21-51]()

## Dating Context & HEAD Key Resolution

The `DatingContext` type aggregates session parameters required for evaluating file modification timelines:
*   `deps`: Contains session start configuration and baseline settings.
*   `stamps`: A `StampProbe` instance querying filesystem timestamps across repository trees.

Additionally, `headKeyOf` computes a cache key representing `HEAD` state changes without spawning redundant processes [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:20-69](). It inspects `HEAD`, ref files, and packed refs directly via file stamps, falling back to `git rev-parse` only when symbolic references point outside safe refname grammars [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:48-68]().

```mermaid
graph TD
    HeadCall["headKeyOf()"] --> CheckHead["stampProbeOf(repository.gitDir)"]
    CheckHead --> KindCheck{"HEAD is file?"}
    KindCheck -- No --> ViaGit["rev-parse --verify HEAD via deps.run"]
    KindCheck -- Yes --> ReadHead["readFile(gitDir/HEAD)"]
    ReadHead --> SymbolicCheck{"Symbolic ref?"}
    SymbolicCheck -- No --> ReturnHash["Join head, HEAD stamp, packed-refs"]
    SymbolicCheck -- Yes --> SafeRefCheck{"isSafeRefName(ref)?"}
    SafeRefCheck -- No --> LoggedCheck["stampIfFile(logs/HEAD)"]
    SafeRefCheck -- Yes --> StampRef["stampIfFile(common, ref)"]
```
**Diagram: HEAD Key Resolution Flow (Code Entity Space)**
Sources: [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:20-69]()

Sources: [mods/diff/hooks/git/git-backend-of.ts:75-80](), [mods/diff/hooks/git/probes/head-key-of/head-key-of.ts:20-69]()

---

