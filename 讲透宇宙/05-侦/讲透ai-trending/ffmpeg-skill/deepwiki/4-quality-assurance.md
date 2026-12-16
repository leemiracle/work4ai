<!-- source: DeepWiki mcp.deepwiki.com · repo kajisho5/ffmpeg-skill · page 4 Quality Assurance · fetched 2026-12-01 -->

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/tasks.json](evals/tasks.json)
- [tests/release_check.sh](tests/release_check.sh)
- [tests/test_all.py](tests/test_all.py)

</details>



Quality assurance in `ffmpeg-skill` ensures robust operation across varying FFmpeg versions, operating systems, and agent interactions. Correctness is maintained via a multi-layered verification strategy combining synthetic media end-to-end tests, automated contract validation, performance benchmarks, continuous integration release checks, and agent task routing evaluations.

```mermaid
graph TD
    A["NaturalLanguageRequest"] -->| evaluated by | B["evals/tasks.json"]
    B -->| scored via | C["evals/run.py"]
    D["SyntheticMediaFixtures"] -->| verified in | E["tests/test_all.py"]
    F["ReleaseCheckScript"] -->| executes | G["tests/release_check.sh"]
    
    sub5["Code Entity Space"]
    E --> H["tests/test_all.py:FFmpegSkillTests"]
    G --> I["tests/release_check.sh:npm pack"]
    C --> J["evals/tasks.json:tasks"]
```
Sources: [tests/test_all.py:1-62](), [tests/release_check.sh:1-25](), [evals/tasks.json:1-34]()

---

## 4.1 Test Suite and Fixtures

The test suite validates both core script logic and FFmpeg integration. Using synthetic footage generated via filter graphs (`testsrc2`, `aevalsrc`), `tests/test_all.py` executes every tool in the toolkit and asserts precise output characteristics (such as duration, codec compliance, and stream layout) [tests/test_all.py:1-122](). Contract structures are verified via standalone validation scripts, and version output fixtures handle environment disparities.

For deep technical details, implementation specifics, and corpus management, see [Test Suite and Fixtures](#4.1).

```mermaid
graph TD
    A["SyntheticMediaGeneration"] -->| "lavfi/testsrc2" | B["tests/test_all.py"]
    B -->| "unittest framework" | C["FFmpegSkillTests"]
    D["ContractSchema"] -->| validated by | E["tests/test_contract.py"]
    
    subgraph "Code Space"
    C -->| invokes | F["scripts/probe.py"]
    C -->| invokes | G["scripts/cut.py"]
    E -->| reads | H["scripts/_contract.py"]
    end
```
Sources: [tests/test_all.py:44-122](), [tests/release_check.sh:85-88]()

---

## 4.2 Benchmarks and Release Checks

Performance regressions are tracked through dedicated benchmark scripts measuring processing speed and resource consumption for computationally intensive operations like silence removal, scene detection, and audio-video synchronization [tests/release_check.sh:8-10](). Before publishing or deployment, `tests/release_check.sh` packs the distribution tarball, validates installation paths, checks tool availability, and executes the complete test harness [tests/release_check.sh:1-95]().

For detailed benchmarks, script breakdowns, and CI workflow configurations, see [Benchmarks and Release Checks](#4.2).

```mermaid
graph TD
    A["ReleaseSmokeTest"] -->| "release_check.sh" | B["tests/release_check.sh:npm pack"]
    B -->| "extract TGZ" | C["bin/install.js"]
    C -->| "validate help" | D["scripts/*.py"]
    D -->| "verify MCP" | E["mcp/server.py"]
    E -->| "run tests" | F["tests/test_all.py"]
```
Sources: [tests/release_check.sh:1-95]()

---

## 4.3 Agent Evaluations (`evals/`)

Agent behavior and command routing are measured using a specialized evaluation framework defined in `evals/tasks.json` [evals/tasks.json:1-34](). This file specifies natural language user prompts alongside expected script selections and argument hints (e.g., handling vertical video conversion, HDR color spaces, or audio normalization) [evals/tasks.json:4-33](). The eval harness (`run.py`) processes transcripts and scores the agent's accuracy in choosing appropriate tools and flags.

For information on prompt sets, grading scripts, and evaluation results, see [Agent Evaluations (evals/)](#4.3).

```mermaid
graph TD
    A["NaturalLanguagePrompt"] -->| mapped in | B["evals/tasks.json"]
    B -->| evaluated by | C["evals/run.py"]
    C -->| checks | D["evals/contract/check.py"]
    
    subgraph "Agent Task Space"
    B -->| task_id:1 | E["fit.py"]
    B -->| task_id:5 | F["sync.py"]
    B -->| task_id:7 | G["loudness.py"]
    end
```
Sources: [evals/tasks.json:1-34](), [tests/release_check.sh:88-88]()

---

