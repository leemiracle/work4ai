<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · extra page Review Publication and Verification · fetched 2026-11-19 -->

# Review Publication and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adversarial-review/SKILL.md](.agents/skills/adversarial-review/SKILL.md)
- [.github/agentic/flows/agentic_artifacts.py](.github/agentic/flows/agentic_artifacts.py)
- [.github/agentic/flows/agentic_backlog.py](.github/agentic/flows/agentic_backlog.py)
- [.github/agentic/flows/agentic_existing_review.py](.github/agentic/flows/agentic_existing_review.py)
- [.github/agentic/flows/agentic_mutation_models.py](.github/agentic/flows/agentic_mutation_models.py)
- [.github/agentic/flows/agentic_pr_verification.py](.github/agentic/flows/agentic_pr_verification.py)
- [.github/agentic/flows/agentic_reproduction_evidence.py](.github/agentic/flows/agentic_reproduction_evidence.py)
- [.github/agentic/flows/agentic_review_delivery.py](.github/agentic/flows/agentic_review_delivery.py)
- [.github/agentic/flows/agentic_review_feedback.py](.github/agentic/flows/agentic_review_feedback.py)
- [.github/agentic/flows/agentic_review_publication.py](.github/agentic/flows/agentic_review_publication.py)
- [.github/agentic/flows/agentic_stack_context.py](.github/agentic/flows/agentic_stack_context.py)
- [.github/agentic/flows/agentic_triage_nodes.py](.github/agentic/flows/agentic_triage_nodes.py)
- [.github/agentic/flows/agentic_verification_inputs.py](.github/agentic/flows/agentic_verification_inputs.py)
- [.github/agentic/tests/test_agentic_events.py](.github/agentic/tests/test_agentic_events.py)
- [.github/agentic/tests/test_agentic_existing_review.py](.github/agentic/tests/test_agentic_existing_review.py)
- [.github/agentic/tests/test_agentic_pr_verification.py](.github/agentic/tests/test_agentic_pr_verification.py)
- [.github/agentic/tests/test_agentic_public_output_reporting.py](.github/agentic/tests/test_agentic_public_output_reporting.py)
- [.github/agentic/tests/test_agentic_review_deduplication.py](.github/agentic/tests/test_agentic_review_deduplication.py)
- [.github/agentic/tests/test_agentic_review_publication.py](.github/agentic/tests/test_agentic_review_publication.py)
- [.github/agentic/tests/test_agentic_skills.py](.github/agentic/tests/test_agentic_skills.py)
- [.github/agentic/tests/test_agentic_stack_context.py](.github/agentic/tests/test_agentic_stack_context.py)
- [.github/agentic/workflows/stack-skills.json](.github/agentic/workflows/stack-skills.json)

</details>



## Purpose and Scope
This page details the implementation of the review publication, feedback deduplication, existing-review detection, and PR verification subsystems located within `.github/agentic/`. These components form the automated triage layer that evaluates pull request contributions, protects against input mutations during test execution, and publishes structured adversarial reviews back to GitHub repositories under strict validation guarantees.

---

## 1. Adversarial Review Model & Decision Architecture
The adversarial review framework evaluates whether a pull request solves a reported issue without introducing regressions or altering unintended code boundaries. The core publication helpers in `.github/agentic/flows/agentic_review_publication.py` consume triage outcomes and format reviews for GitHub consumption.

The function `format_review()` constructs the Markdown wrapper containing version markers, baseline/head identifiers, an overview summary, and a collapsible check details block [.github/agentic/flows/agentic_review_publication.py:57-75](). The companion function `review_body()` validates that the underlying assessment contains a decision of type `review_existing` and extracts the retained public-feedback entry matching the target PR number before appending cryptographic feedback metadata [.github/agentic/flows/agentic_review_publication.py:78-94]().

```mermaid
graph TD
    A["ResultDict"] -->|"review_body()"| B["PublicReviewValidation"]
    B -->|get_candidates| C["PublicReviewModel"]
    C -->|summary & evidence| D["format_review()"]
    D -->|Markdown Output| E["attach_feedback()"]
    E --> F["FinalReviewBody"]

    subgraph "Code Entity Space"
      B["flows.agentic_review_publication.review_body"]
      C["flows.agentic_stack_plans.PublicReview"]
      D["flows.agentic_review_publication.format_review"]
      E["flows.agentic_review_feedback.attach_feedback"]
    end
```
*Sources: [.github/agentic/flows/agentic_review_publication.py:28-95]()*

---

## 2. Review Feedback Parsing, Fingerprinting, and Deduplication
To prevent duplicate or redundant comments across identical review states, FastMCP embeds a JSON metadata block inside hidden HTML comments in published reviews. This subsystem is implemented in `.github/agentic/flows/agentic_review_feedback.py`.

Key functions include:
- `normalized()`: Normalizes line endings (`\r\n` to `\n`) across multi-platform execution environments [.github/agentic/flows/agentic_review_feedback.py:17-18]().
- `feedback_key()`: Extracts deterministic fields (outcome and sorted finding identifiers) from a `ReviewFeedback` model [.github/agentic/flows/agentic_review_feedback.py:21-28]().
- `fingerprint()`: Computes an SHA-256 hash over the normalized body content and feedback key [..github/agentic/flows/agentic_review_feedback.py:31-33]().
- `attach_feedback()`: Injects the `<!-- fastmcp-triage-feedback:v1 ... -->` marker containing the payload and body checksum into the review body [..github/agentic/flows/agentic_review_feedback.py:36-49]().
- `read_feedback()`: Parses existing bot comments, validates markers, verifies checksum bindings, and returns structured feedback keys or `None` if tampered or malformed [.github/agentic/flows/agentic_review_feedback.py:52-73]().

```mermaid
graph TD
    A["ReviewBodyAndFeedback"] -->|normalized()| B["NormalizedText"]
    B -->|fingerprint()| C["SHA256Checksum"]
    C -->|attach_feedback()| D["CommentWithFeedbackMarker"]
    D -->|read_feedback()| E["ParsedFeedbackKey"]

    subgraph "Code Entity Space"
      B["flows.agentic_review_feedback.normalized"]
      C["flows.agentic_review_feedback.fingerprint"]
      D["flows.agentic_review_feedback.attach_feedback"]
      E["flows.agentic_review_feedback.read_feedback"]
    end
```
*Sources: [.github/agentic/flows/agentic_review_feedback.py:1-73]()*

---

## 3. Existing-Review Detection and Selection Logic
When evaluating backlog items or pull request batches, FastMCP filters and orchestrates contribution verification through `.github/agentic/flows/agentic_existing_review.py`.

The module provides functions to inspect artifacts, compute verification specs, and verify execution outputs:
- `verification_result()`: Reads Prefect flow run artifacts of type `fastmcp-contribution-verification` and validates input specs against hash digests [..github/agentic/flows/agentic_existing_review.py:24-51]().
- `summary()`: Aggregates execution stages (base, head, adjacent, probe bases/heads) into a standardized status summary with truncated output tails and failure counts [..github/agentic/flows/agentic_existing_review.py:54-89]().
- `unadmitted_selection()`: Identifies pull request numbers that were selected during assessment but not admitted by the deterministic route [..github/agentic/flows/agentic_existing_review.py:92-95]().
- `verification_specs()`: Validates that selected contributions target the correct release branch, restricts evaluation to a maximum of three PRs per batch, and generates immutable `VerificationSpec` models [.github/agentic/flows/agentic_existing_review.py:98-129]().

```mermaid
graph TD
    A["GroupAndItemData"] -->|unadmitted_selection()| B["AdmittedVsUnadmitted"]
    B -->|verification_specs()| C["ListVerificationSpec"]
    C -->|start_verification()| D["PrefectFlowRun"]
    D -->|verification_result()| E["VerificationArtifactDict"]
    E -->|summary()| F["AggregatedSummaryDict"]

    subgraph "Code Entity Space"
      B["flows.agentic_existing_review.unadmitted_selection"]
      C["flows.agentic_existing_review.verification_specs"]
      D["flows.agentic_existing_review.start_verification"]
      E["flows.agentic_existing_review.verification_result"]
      F["flows.agentic_existing_review.summary"]
    end
```
*Sources: [.github/agentic/flows/agentic_existing_review.py:24-129]()*

---

## 4. PR Verification Inputs and Mutation Models
To guarantee test isolation and prevent test pollution or unauthorized environmental mutations during contribution verification, FastMCP implements input snapshotting and mutation rejection in `.github/agentic/flows/agentic_verification_inputs.py`.

- `manifest()`: Recursively walks a repository directory, recording directory modes, symlink destinations, and SHA-256 file digests while ignoring `.git` and `.venv` internals when specified [.github/agentic/flows/agentic_verification_inputs.py:10-44]().
- `VerificationInputs`: A dataclass that seals the source tree manifest, virtual environment (`.venv`), and git metadata prior to command execution [..github/agentic/flows/agentic_verification_inputs.py:47-63]().
- `changes()`: Compares initial manifests against post-execution manifests to detect uncommitted file additions, modifications, or deletions [.github/agentic/flows/agentic_verification_inputs.py:64-89]().
- `reject_mutations()`: Intercepts verification results if environmental changes are detected, overriding the status to `input_mutation` and discarding potentially corrupted test transitions [.github/agentic/flows/agentic_verification_inputs.py:92-102]().

```mermaid
graph TD
    A["RepositoryPath"] -->|manifest()| B["SourceManifestDict"]
    B -->|VerificationInputs()| C["SealedInputsObject"]
    C -->|changes()| D["ListModifiedFiles"]
    D -->|reject_mutations()| E["MutatedResultOrOriginal"]

    subgraph "Code Entity Space"
      B["flows.agentic_verification_inputs.manifest"]
      C["flows.agentic_verification_inputs.VerificationInputs"]
      D["flows.agentic_verification_inputs.changes"]
      E["flows.agentic_verification_inputs.reject_mutations"]
    end
```
*Sources: [.github/agentic/flows/agentic_verification_inputs.py:10-102]()*

---

## 5. GitHub Review Delivery and State Reconciliation
Publishing reviews back to GitHub pull requests requires synchronized handling of concurrency, state drift, and token authorization. This is coordinated by `.github/agentic/flows/agentic_review_delivery.py` and `.github/agentic/flows/agentic_review_publication.py`.

The Prefect task `deliver_reviews()` validates run IDs, checks ownership/expiration constraints, verifies PR open states, and invokes posting routines inside a scoped GitHub installation client context [..github/agentic/flows/agentic_review_delivery.py:37-163](). 

The underlying `post_review()` function in `.github/agentic/flows/agentic_review_publication.py` implements the following sequence:
1. Validates that immutable head and base SHAs are 40-character hex strings and that the review body does not exceed 50 KB [..github/agentic/flows/agentic_review_publication.py:108-117]().
2. Asserts via `current()` that the target PR is open, not draft (unless permitted), not merged, and lacks a `HOLD` label [..github/agentic/flows/agentic_review_publication.py:119-135]().
3. Inspects existing bot reviews to detect semantic equivalence; if the latest feedback matches unchanged outcomes, it returns an `unchanged_feedback` status receipt without re-posting [..github/agentic/flows/agentic_review_publication.py:139-179]().
4. Executes the caller-supplied `guard()` check before submitting the review via GitHub API requests to guarantee that evidence remains fresh [..github/agentic/flows/agentic_review_publication.py:164-188]().

```mermaid
graph TD
    A["DeliverReviewsTask"] -->|deliver_reviews()| B["CheckPRStateAndEvidence"]
    B -->|post_review()| C["FetchExistingBotReviews"]
    C -->|matches latest?| D{"Unchanged Feedback?"}
    D -->|Yes| E["Return Unchanged Receipt"]
    D -->|No| F["Execute Guard & Post to GitHub API"]

    subgraph "Code Entity Space"
      B["flows.agentic_review_delivery.deliver_reviews"]
      C["flows.agentic_review_publication.post_review"]
      E["flows.agentic_review_publication.post_review"]
      F["flows.agentic_review_publication.post_review"]
    end
```
*Sources: [.github/agentic/flows/agentic_review_delivery.py:37-163](), [.github/agentic/flows/agentic_review_publication.py:97-188]()*

---

