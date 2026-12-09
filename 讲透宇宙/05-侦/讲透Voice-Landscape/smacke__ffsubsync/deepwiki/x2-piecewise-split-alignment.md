<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · extra page Piecewise Split Alignment · fetched 2026-12-09 -->

# Piecewise Split Alignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ffsubsync/split_aligner.py](ffsubsync/split_aligner.py)
- [tests/test_split_aligner.py](tests/test_split_aligner.py)

</details>



This page details the "alass-style" piecewise split alignment implemented in `ffsubsync`. Unlike the default `FFTAligner` which applies a single global offset, split alignment allows different parts of the subtitle file to have different offsets. This is crucial for handling scenarios like commercial breaks, inserted/removed scenes, or concatenated video files where a single offset is insufficient. The core idea is to find an optimal set of offsets for each subtitle cue by maximizing a score function that balances the alignment quality of individual cues with a penalty for introducing "splits" (changes in offset between consecutive cues).

## Core Concept: Dynamic Programming with Split Penalty

The piecewise split alignment algorithm, inspired by `alass`, aims to maximize the following objective function:

`sum_i rating(cue_i @ offset_i) - split_penalty * (number of splits)`

Here, `rating(cue_i @ offset_i)` quantifies how well subtitle cue `i` aligns with the reference speech signal when shifted by `offset_i`. A "split" occurs when `offset_i` differs from `offset_{i-1}`. The `split_penalty` is a configurable cost, in *overlap samples*, charged for each such split.

*   **Large `split_penalty`**: Encourages fewer splits, eventually collapsing to a single global offset, similar to the default `FFTAligner` behavior.
*   **Small `split_penalty`**: Allows for more frequent offset changes, adapting to localized timing discrepancies.

This maximization problem is solved using dynamic programming, resulting in a piecewise-constant offset function. The overall complexity of the dynamic programming approach is `O(n_cues * n_offsets)`, where `n_cues` is the number of subtitle cues and `n_offsets` is the number of candidate offsets considered. The implementation leverages NumPy for vectorization, ensuring efficiency [ffsubsync/split_aligner.py:40-42]().

Sources:
* ffsubsync/split_aligner.py

## Rating Mechanism

The `rating` of a cue `[start, end]` at offset `o` against the reference speech signal is primarily based on the overlap length. Given a prefix sum of the reference speech, this overlap can be computed in `O(1)` time [ffsubsync/split_aligner.py:20-22]().

`rating(cue, o) = ref_cumsum[end + o] - ref_cumsum[start + o]`

Two key refinements enhance the accuracy and precision of this rating:

### 1. Length / Edge Penalty ("Standard Scoring")

Pure overlap can be ambiguous. For instance, if a short cue is entirely contained within a long reference speech block, pure overlap doesn't help localize the cue precisely or prefer a same-length block. To address this, `ffsubsync` introduces a length/edge penalty [ffsubsync/split_aligner.py:26-32](). This penalty subtracts a fraction of the reference speech found in a "guard band" just *outside* the cue's edges. This mechanism rewards cues whose boundaries align well with speech boundaries, favoring reference blocks of similar duration over longer ones. This refinement requires two additional prefix-sum lookups per cue and remains `O(1)`.

The guard band's length is typically the cue's own duration, but it's clamped by `_MAX_GUARD_SAMPLES` (200 samples, or 2 seconds at 100Hz) to prevent very long cues from penalizing good placements due to distant dialogue [ffsubsync/split_aligner.py:57-61]().

Sources:
* ffsubsync/split_aligner.py

### 2. Sub-sample (Piecewise-Linear) Offsets

The reference speech signal is a 0/1 step function. Its prefix sum can be accurately recovered at fractional positions using linear interpolation [ffsubsync/split_aligner.py:34-38](). This allows evaluating the rating on an offset grid finer than one sample, yielding sub-`1/sample_rate` offset precision. The `offset_step_samples` parameter controls the spacing of this candidate offset grid; values less than 1 provide sub-sample precision.

Sources:
* ffsubsync/split_aligner.py

## Implementation Details

The core logic for piecewise split alignment resides in the `ffsubsync.split_aligner` module.

### `compute_split_offsets` Function

The primary function is `compute_split_offsets` [ffsubsync/split_aligner.py:88-126](). This function takes the reference speech signal, subtitle cues, and various parameters to calculate the optimal offset for each cue.

```mermaid
graph TD
    A[Input: reference, cues, sample_rate, start_seconds, split_penalty, max_offset_samples, length_penalty, offset_step_samples] --> B{n == 0?};
    B -- Yes --> C[Return empty list or ([], 0.0)];
    B -- No --> D[Call _cue_sample_bounds to get starts, ends, is_speech arrays];
    D --> E[Calculate guards based on cue durations and _MAX_GUARD_SAMPLES];
    E --> F[Determine offset grid: offsets array based on max_offset_samples and offset_step_samples];
    F --> G[Compute padded prefix sum of reference speech (cumsum)];
    G --> H[Initialize DP table: scores and backpointers];
    H --> I{Iterate through cues (i from 0 to n-1)};
    I --> J[Calculate ratings for cue_i across all candidate offsets];
    J --> K[Apply length_penalty if specified];
    K --> L[Update DP table for cue_i considering previous cue's scores and split_penalty];
    I -- End Loop --> M[Backtrack through DP table to find optimal offsets];
    M --> N[Convert offsets from samples to seconds];
    N --> O[Log segments if log_segments is True];
    O --> P[Return list of offsets (and score if return_score is True)];

    subgraph "Helper Functions"
        D -- Calls --> Q[_cue_sample_bounds];
        Q -- Uses --> R[_is_metadata];
        G -- Uses --> S[_interp];
    end
```
Title: `compute_split_offsets` Data Flow
Sources:
* ffsubsync/split_aligner.py

#### `_cue_sample_bounds`

This helper function [ffsubsync/split_aligner.py:64-86]() processes the `GenericSubtitle` objects to extract their start and end times in samples, relative to `start_seconds`. It also determines if a cue represents speech using `_is_metadata` [ffsubsync/split_aligner.py:84](). Non-dialogue cues (e.g., blank lines, bracketed sound cues) are marked as non-speech, meaning they contribute no rating to the alignment and are effectively "carried" by the offset of an adjacent speech cue.

#### `_is_metadata`

This function, imported from `ffsubsync.speech_transformers` [ffsubsync/split_aligner.py:51](), checks if a subtitle's content is considered metadata (e.g., `[MUSIC]`, `(Laughter)`). Such cues are ignored for speech detection and alignment purposes.

#### Prefix Sum and Interpolation

The `reference` speech signal (a binary array indicating speech presence) is converted into a prefix sum (`cumsum`) [ffsubsync/split_aligner.py:146](). This allows for `O(1)` calculation of overlap. The `cumsum` array is padded at both ends to handle lookups that extend beyond the original reference boundaries due to shifting or guard bands [ffsubsync/split_aligner.py:147-148]().

The `_interp` function [ffsubsync/split_aligner.py:151]() performs linear interpolation on this prefix sum. This is crucial for achieving sub-sample precision when `offset_step_samples` is less than 1.0.

### Key Parameters

*   `reference`: The binary speech signal (1.0 for speech, 0.0 otherwise) at `sample_rate` Hz.
*   `cues`: A list of `GenericSubtitle` objects to be aligned.
*   `split_penalty`: The cost (in overlap samples) for each offset change between consecutive cues. A higher value discourages splits.
*   `max_offset_samples`: The maximum allowed offset in either direction (positive or negative), defining the search window.
*   `length_penalty`: A weighting factor for the edge/length term in the rating calculation. A value of 0.0 means pure overlap scoring.
*   `offset_step_samples`: The granularity of the offset search grid. Values less than 1.0 enable sub-sample precision.
*   `return_score`: If `True`, the function also returns the total maximized objective score, useful for comparing alignments across different framerate scales.

## Example Usage and Behavior

The `tests/test_split_aligner.py` file provides several test cases demonstrating the behavior of the `compute_split_offsets` function.

### Recovering Mid-File Breaks

The `test_recovers_mid_file_break` test [tests/test_split_aligner.py:44-57]() illustrates how the split aligner can correctly identify and apply different offsets to different parts of a subtitle file. In this scenario, the first half of the cues aligns at offset 0, while the second half requires a +6 second offset. The aligner correctly identifies a single split and applies the appropriate offsets.

```python
# Example from test_recovers_mid_file_break
reference = _reference(
    [(1.0, 1.4), (3.0, 3.9), (17.0, 17.6), (19.0, 20.0)], total_seconds=22
)
cues = [_cue(1.0, 1.4), _cue(3.0, 3.9), _cue(11.0, 11.6), _cue(13.0, 14.0)]
offsets = _align(reference, cues, split_penalty=0.5 * SAMPLE_RATE)
assert offsets == [0, 0, 6 * SAMPLE_RATE, 6 * SAMPLE_RATE]
```

### Collapsing to a Single Offset

When the `split_penalty` is very large, the algorithm effectively collapses to finding a single global offset, as shown in `test_collapses_to_single_offset` [tests/test_split_aligner.py:59-69](). This demonstrates that the split aligner can replicate the behavior of a global aligner under appropriate penalty settings.

```python
# Example from test_collapses_to_single_offset
reference = _reference(
    [(6.0, 6.4), (8.0, 8.9), (10.0, 10.6), (12.0, 13.0)], total_seconds=14
)
cues = [_cue(1.0, 1.4), _cue(3.0, 3.9), _cue(5.0, 5.6), _cue(7.0, 8.0)]
offsets = _align(reference, cues, split_penalty=1e9) # Large penalty
assert offsets == [5 * SAMPLE_RATE] * 4
```

### Length Penalty Effect

The `test_length_penalty_prefers_matching_block` test [tests/test_split_aligner.py:79-101]() highlights the importance of the `length_penalty`. Without it, a cue might align to a longer reference speech block that contains it, even if a perfectly matching block exists elsewhere. With the `length_penalty`, the aligner correctly prefers the reference block that closely matches the cue's duration.

```python
# Example from test_length_penalty_prefers_matching_block
reference = _reference([(3.0, 8.0), (10.0, 11.0)], total_seconds=13)
cues = [_cue(0.0, 1.0)]

# Without length_penalty, it aligns to the longer block at 3s
pure = _align(reference, cues, split_penalty=1e9, max_offset_seconds=12)
assert pure == [3 * SAMPLE_RATE]

# With length_penalty, it aligns to the matching block at 10s
penalized = compute_split_offsets(
    reference, cues, sample_rate=SAMPLE_RATE, start_seconds=0,
    split_penalty=1e9, length_penalty=0.25, max_offset_samples=12 * SAMPLE_RATE,
)
assert penalized == [10 * SAMPLE_RATE]
```

### Sub-sample Precision

`test_subsample_improves_fractional_offset` [tests/test_split_aligner.py:103-127]() demonstrates how `offset_step_samples < 1.0` allows for more precise alignment. When the ideal offset is not an integer number of samples, sub-sample search yields a higher score and a more accurate fractional offset compared to whole-sample search.

```python
# Example from test_subsample_improves_fractional_offset
reference = _reference([(5.0, 6.0)], total_seconds=13)
cues = [_cue(0.003, 1.007)]

# Whole-sample search
whole, whole_score = compute_split_offsets(
    reference, cues, sample_rate=SAMPLE_RATE, start_seconds=0,
    split_penalty=1e9, max_offset_samples=10 * SAMPLE_RATE, return_score=True,
)

# Sub-sample search
fine, fine_score = compute_split_offsets(
    reference, cues, sample_rate=SAMPLE_RATE, start_seconds=0,
    split_penalty=1e9, max_offset_samples=10 * SAMPLE_RATE,
    offset_step_samples=0.1, return_score=True,
)

assert fine_score > whole_score + 0.2 # Sub-sample score is significantly better
fine_seconds = fine[0] / float(SAMPLE_RATE)
assert 4.99 <= fine_seconds <= 5.0 # Offset is fractional
```

Sources:
* tests/test_split_aligner.py

---

