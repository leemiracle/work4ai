<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · extra page Deduplication Operators · fetched 2026-11-28 -->

# Deduplication Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [data_juicer/ops/deduplicator/__init__.py](data_juicer/ops/deduplicator/__init__.py)
- [data_juicer/ops/deduplicator/document_line_deduplicator.py](data_juicer/ops/deduplicator/document_line_deduplicator.py)
- [data_juicer/ops/deduplicator/document_minhash_deduplicator.py](data_juicer/ops/deduplicator/document_minhash_deduplicator.py)
- [data_juicer/ops/deduplicator/document_simhash_deduplicator.py](data_juicer/ops/deduplicator/document_simhash_deduplicator.py)
- [data_juicer/ops/deduplicator/image_deduplicator.py](data_juicer/ops/deduplicator/image_deduplicator.py)
- [data_juicer/ops/deduplicator/minhash.cpp](data_juicer/ops/deduplicator/minhash.cpp)
- [data_juicer/ops/deduplicator/tokenize.pyx](data_juicer/ops/deduplicator/tokenize.pyx)
- [data_juicer/ops/deduplicator/video_deduplicator.py](data_juicer/ops/deduplicator/video_deduplicator.py)
- [data_juicer/ops/mapper/chinese_convert_mapper.py](data_juicer/ops/mapper/chinese_convert_mapper.py)
- [data_juicer/ops/mapper/nlpaug_en_mapper.py](data_juicer/ops/mapper/nlpaug_en_mapper.py)
- [data_juicer/ops/mapper/nlpcda_zh_mapper.py](data_juicer/ops/mapper/nlpcda_zh_mapper.py)
- [hatch_build.py](hatch_build.py)
- [tests/format/test_empty_formatter.py](tests/format/test_empty_formatter.py)
- [tests/ops/deduplicator/test_document_deduplicator.py](tests/ops/deduplicator/test_document_deduplicator.py)
- [tests/ops/deduplicator/test_document_line_deduplicator.py](tests/ops/deduplicator/test_document_line_deduplicator.py)
- [tests/ops/deduplicator/test_document_minhash_deduplicator.py](tests/ops/deduplicator/test_document_minhash_deduplicator.py)
- [tests/ops/deduplicator/test_document_simhash_deduplicator.py](tests/ops/deduplicator/test_document_simhash_deduplicator.py)
- [tests/ops/deduplicator/test_image_deduplicator.py](tests/ops/deduplicator/test_image_deduplicator.py)
- [tests/ops/deduplicator/test_ray_bts_minhash_deduplicator.py](tests/ops/deduplicator/test_ray_bts_minhash_deduplicator.py)
- [tests/ops/deduplicator/test_video_deduplicator.py](tests/ops/deduplicator/test_video_deduplicator.py)
- [tests/ops/filter/test_alphanumeric_filter.py](tests/ops/filter/test_alphanumeric_filter.py)
- [tests/ops/filter/test_character_repetition_filter.py](tests/ops/filter/test_character_repetition_filter.py)
- [tests/ops/filter/test_suffix_filter.py](tests/ops/filter/test_suffix_filter.py)
- [tests/ops/filter/test_word_repetition_filter.py](tests/ops/filter/test_word_repetition_filter.py)
- [tests/ops/mapper/test_nlpaug_en_mapper.py](tests/ops/mapper/test_nlpaug_en_mapper.py)
- [tests/ops/mapper/test_nlpcda_zh_mapper.py](tests/ops/mapper/test_nlpcda_zh_mapper.py)

</details>



This page provides a detailed technical overview of the deduplication operators available in Data-Juicer. Deduplication is a crucial step in data preprocessing to remove redundant or near-duplicate samples, which can improve model training efficiency and performance. This section covers document-level deduplicators using MinHash and SimHash, as well as image and video deduplicators. It also explains how hash keys are managed within the system.

## Document Deduplication

Data-Juicer offers several operators for document-level deduplication, primarily leveraging MinHash and SimHash algorithms for efficient near-duplicate detection.

### MinHash Deduplication

The `DocumentMinhashDeduplicator` operator identifies and removes near-duplicate documents based on MinHash Locality-Sensitive Hashing (LSH). This method is particularly effective for large text datasets where exact matching is too restrictive.

#### Implementation Details

The `DocumentMinhashDeduplicator` class [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:100-453]() inherits from `Deduplicator` [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:21](). It computes MinHash signatures for each document and then uses LSH to group documents with similar signatures.

**Key Parameters:**
*   `tokenization`: Specifies the tokenization method (`space`, `punctuation`, `character`, `sentencepiece`). For `sentencepiece`, a `tokenizer_model` path is required [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:119-141]().
*   `window_size`: The size of shingles used for MinHash computation [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:120]().
*   `lowercase`: Whether to convert text to lowercase before tokenization [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:121]().
*   `ignore_pattern`: A regex pattern to ignore specific substrings during MinHash computation [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:122]().
*   `num_permutations`: The number of permutations used in MinHash, influencing the accuracy of similarity estimation [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:123-124]().
*   `jaccard_threshold`: The minimum Jaccard similarity for two documents to be considered near-duplicates [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:147-151]().
*   `num_bands`, `num_rows_per_band`: Parameters for LSH. If not specified, they are optimally computed [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:152-158]().

#### Data Flow

1.  **Initialization**: The operator is initialized with configuration parameters. If `num_bands` and `num_rows_per_band` are not provided, the `optimal_param` function [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:48-97]() is used to calculate them based on `jaccard_threshold` and `num_permutations`.
2.  **Hash Computation (`compute_hash`)**: For each sample, the text content is tokenized based on the specified `tokenization` method. Shingles are generated from these tokens. The MinHash signature is then computed for these shingles. The resulting MinHash signature is stored in the sample under `HashKeys.minhash` [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:200-201]().
3.  **Deduplication (`process`)**:
    *   The MinHash signatures of all documents are collected.
    *   These signatures are then processed by the LSH algorithm to identify candidate pairs of near-duplicate documents.
    *   A Union-Find data structure [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:22]() is used to cluster documents that are identified as near-duplicates.
    *   Only one representative from each cluster is retained in the final dataset.
    *   If `show_num` is greater than 0, a specified number of duplicate pairs are sampled and returned for tracing [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:360-361]().

#### MinHash Deduplication Process
```mermaid
graph TD
    A[Input Dataset] --> B{DocumentMinhashDeduplicator.compute_hash};
    B --> C{Tokenization};
    C --> D{Shingling};
    D --> E{MinHash Signature Generation};
    E -- Store as HashKeys.minhash --> F[Dataset with MinHash Signatures];
    F --> G{DocumentMinhashDeduplicator.process};
    G --> H{LSH Banding and Hashing};
    H --> I{Candidate Pair Generation};
    I --> J{Union-Find Clustering};
    J --> K[Deduplicated Dataset];
    K --> L{Sample Duplicate Pairs (if show_num > 0)};
    L --> M[Output Deduplicated Dataset and Sampled Duplicates];
```
Sources: [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:100-453]()

The `DocumentMinhashDeduplicatorWithUid` is a variant that also handles unique identifiers during deduplication.

Sources: [data_juicer/ops/deduplicator/__init__.py:5-6]()

### SimHash Deduplication

The `DocumentSimhashDeduplicator` operator performs document-level deduplication using the SimHash algorithm. SimHash is particularly useful for detecting near-duplicates by comparing Hamming distances between hash values.

#### Implementation Details

The `DocumentSimhashDeduplicator` class [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:25-238]() also inherits from `Deduplicator`. It computes SimHash values for each document, which are then used to find documents within a specified Hamming distance.

**Key Parameters:**
*   `tokenization`: Method for tokenizing text (`space`, `punctuation`, `character`) [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:54-61]().
*   `window_size`: The size of shingles for SimHash computation [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:62]().
*   `lowercase`: Whether to convert text to lowercase [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:63]().
*   `ignore_pattern`: A regex pattern to ignore specific substrings [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:64-66]().
*   `num_blocks`: The number of blocks used in SimHash, affecting the sensitivity to changes [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:67]().
*   `hamming_distance`: The maximum Hamming distance for two documents to be considered near-duplicates [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:68-72](). This value must be less than `num_blocks` [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:71]().

#### Data Flow

1.  **Initialization**: The operator is initialized with the specified parameters. It also compiles the `ignore_pattern` if provided [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:80-81]().
2.  **Hash Computation (`compute_hash`)**:
    *   The text is preprocessed (lowercased, `ignore_pattern` applied) [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:109-112]().
    *   Tokens are generated based on the `tokenization` method and shingled [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:115-131]().
    *   The SimHash value is computed from these tokens using `simhash.compute` [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:134]().
    *   The SimHash value is stored in the sample under `HashKeys.simhash` [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:134]().
3.  **Deduplication (`process`)**:
    *   The `simhash.find_all` function is used to efficiently find all pairs of SimHash values within the specified `hamming_distance` [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:152-156]().
    *   A graph is constructed where nodes are SimHash values and edges connect similar hashes [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:159-164]().
    *   A breadth-first search (BFS) or similar graph traversal is used to identify connected components, forming clusters of near-duplicate documents [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:171-200]().
    *   Only the first sample from each cluster is kept, effectively deduplicating the dataset [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:202-203]().

#### SimHash Deduplication Process
```mermaid
graph TD
    A[Input Dataset] --> B{DocumentSimhashDeduplicator.compute_hash};
    B --> C{Text Preprocessing};
    C --> D{Tokenization and Shingling};
    D --> E{SimHash Value Computation};
    E -- Store as HashKeys.simhash --> F[Dataset with SimHash Values];
    F --> G{DocumentSimhashDeduplicator.process};
    G --> H{Find All Matches (simhash.find_all)};
    H --> I{Construct Similarity Graph};
    I --> J{Clustering (BFS/DFS)};
    J --> K[Deduplicated Dataset];
```
Sources: [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:25-238]()

## Image and Video Deduplication

Data-Juicer also provides specialized deduplication operators for multimodal data, specifically for images and videos. These operators can optionally consider associated text content during deduplication.

### Image Deduplication

The `ImageDeduplicator` operator identifies and removes duplicate images. It supports various hashing methods for images and can combine image hashing with text hashing for multimodal deduplication.

#### Implementation Details

The `ImageDeduplicator` class [data_juicer/ops/deduplicator/image_deduplicator.py:34-141]() inherits from `Deduplicator`. It uses the `imagededup` library for image hashing.

**Key Parameters:**
*   `method`: The image hashing method to use (`phash`, `dhash`, `whash`, `ahash`) [data_juicer/ops/deduplicator/image_deduplicator.py:49-50]().
*   `consider_text`: A boolean flag indicating whether to also consider the text content for deduplication. If `True`, it initializes a `DocumentDeduplicator` internally [data_juicer/ops/deduplicator/image_deduplicator.py:50-51, data_juicer/ops/deduplicator/image_deduplicator.py:64-66]().

#### Data Flow

1.  **Initialization**: The operator initializes an image hasher based on the specified `method` [data_juicer/ops/deduplicator/image_deduplicator.py:62](). If `consider_text` is `True`, a `DocumentDeduplicator` instance is also created [data_juicer/ops/deduplicator/image_deduplicator.py:64-66]().
2.  **Hash Computation (`compute_hash`)**:
    *   If `consider_text` is `True`, the text hash is computed first using the internal `DocumentDeduplicator` [data_juicer/ops/deduplicator/image_deduplicator.py:70-71]().
    *   Images are loaded from the sample using `load_data_with_context` [data_juicer/ops/deduplicator/image_deduplicator.py:81-84]().
    *   For each loaded image, its hash is computed using the selected image hashing method (e.g., `self.hasher.encode_image`) [data_juicer/ops/deduplicator/image_deduplicator.py:88-89]().
    *   The image hash (and text hash if `consider_text` is `True`) is stored in the sample under `HashKeys.imagehash` [data_juicer/ops/deduplicator/image_deduplicator.py:74, data_juicer/ops/deduplicator/image_deduplicator.py:89]().
3.  **Deduplication (`process`)**:
    *   The operator iterates through the dataset, collecting all image hashes (and text hashes if `consider_text` is `True`).
    *   A set of unique hashes is maintained. For each sample, if its hash (or combined hash) is already in the set, it's considered a duplicate and filtered out [data_juicer/ops/deduplicator/image_deduplicator.py:120-134]().
    *   If `show_num` is greater than 0, duplicate pairs are sampled and returned [data_juicer/ops/deduplicator/image_deduplicator.py:106-118]().

#### Image Deduplication Process
```mermaid
graph TD
    A[Input Dataset] --> B{ImageDeduplicator.compute_hash};
    B -- If consider_text --> C{DocumentDeduplicator.compute_hash (for text)};
    B --> D{Load Images};
    D --> E{Image Hashing (phash, dhash, etc.)};
    E -- Store as HashKeys.imagehash --> F[Dataset with Image/Text Hashes];
    F --> G{ImageDeduplicator.process};
    G --> H{Collect Hashes};
    H --> I{Filter Duplicates based on Hash Set};
    I --> J[Deduplicated Dataset];
```
Sources: [data_juicer/ops/deduplicator/image_deduplicator.py:34-141]()

### Video Deduplication

The `VideoDeduplicator` operator is designed to remove duplicate video samples. It computes an MD5 hash of the video content and can optionally consider associated text.

#### Implementation Details

The `VideoDeduplicator` class [data_juicer/ops/deduplicator/video_deduplicator.py:15-123]() inherits from `Deduplicator`. It uses `hashlib.md5` to compute a hash of the video's byte stream.

**Key Parameters:**
*   `consider_text`: A boolean flag to include text content in the deduplication logic. If `True`, it initializes a `DocumentDeduplicator` [data_juicer/ops/deduplicator/video_deduplicator.py:28-30]().

#### Data Flow

1.  **Initialization**: Similar to `ImageDeduplicator`, it can initialize an internal `DocumentDeduplicator` if `consider_text` is `True` [data_juicer/ops/deduplicator/video_deduplicator.py:38-40]().
2.  **Hash Computation (`compute_hash`)**:
    *   If `consider_text` is `True`, the text hash is computed first [data_juicer/ops/deduplicator/video_deduplicator.py:44-45]().
    *   Videos are loaded using `load_data_with_context` [data_juicer/ops/deduplicator/video_deduplicator.py:57-58]().
    *   An MD5 hash is computed by iterating through the video packets (specifically video streams) and updating the hash object [data_juicer/ops/deduplicator/video_deduplicator.py:61-66]().
    *   The computed MD5 hash is stored in the sample under `HashKeys.videohash` [data_juicer/ops/deduplicator/video_deduplicator.py:71]().
3.  **Deduplication (`process`)**:
    *   The process is analogous to `ImageDeduplicator`. It collects video hashes (and text hashes if `consider_text` is `True`).
    *   A set of unique hashes is used to filter out duplicate samples [data_juicer/ops/deduplicator/video_deduplicator.py:102-116]().
    *   Duplicate pairs can be sampled if `show_num` is specified [data_juicer/ops/deduplicator/video_deduplicator.py:88-100]().

#### Video Deduplication Process
```mermaid
graph TD
    A[Input Dataset] --> B{VideoDeduplicator.compute_hash};
    B -- If consider_text --> C{DocumentDeduplicator.compute_hash (for text)};
    B --> D{Load Videos};
    D --> E{MD5 Hash Computation (from video streams)};
    E -- Store as HashKeys.videohash --> F[Dataset with Video/Text Hashes];
    F --> G{VideoDeduplicator.process};
    G --> H{Collect Hashes};
    H --> I{Filter Duplicates based on Hash Set};
    I --> J[Deduplicated Dataset];
```
Sources: [data_juicer/ops/deduplicator/video_deduplicator.py:15-123]()

## Hash Key Management

Data-Juicer uses a consistent system for managing hash keys, defined in `data_juicer.utils.constant.HashKeys`. These keys are used to store computed hash values within the dataset samples, allowing deduplication operators to access and compare them efficiently.

The following hash keys are commonly used by deduplication operators:

*   `HashKeys.minhash`: Stores MinHash signatures for document deduplication [data_juicer/ops/deduplicator/document_minhash_deduplicator.py:200]().
*   `HashKeys.simhash`: Stores SimHash values for document deduplication [data_juicer/ops/deduplicator/document_simhash_deduplicator.py:104]().
*   `HashKeys.imagehash`: Stores image hash values (e.g., phash, dhash) for image deduplication [data_juicer/ops/deduplicator/image_deduplicator.py:74]().
*   `HashKeys.videohash`: Stores video hash values (e.g., MD5) for video deduplication [data_juicer/ops/deduplicator/video_deduplicator.py:48]().
*   `HashKeys.hash`: A general hash key, often used when `consider_text` is enabled in multimodal deduplicators to store the text hash [data_juicer/ops/deduplicator/image_deduplicator.py:110]().

These keys ensure that hash values are consistently named and accessible across different operators and processing stages.

Sources: [data_juicer/utils/constant.HashKeys]()

## Distributed Deduplication with Ray

For large-scale datasets, Data-Juicer provides Ray-based distributed deduplication operators. These operators leverage Ray's distributed computing capabilities to handle massive amounts of data efficiently.

Examples include:
*   `RayBTSMinhashDeduplicator`: A Ray-enabled MinHash deduplicator.
*   `RayBTSMinhashDeduplicatorWithUid`: A variant that handles unique identifiers in a distributed setting.
*   `RayBTSMinhashCppDeduplicator`: A C++ optimized version of the distributed MinHash deduplicator for enhanced performance.

These Ray-based operators are typically used in a distributed execution environment and are designed to scale with the dataset size and available computational resources.

Sources: [data_juicer/ops/deduplicator/__init__.py:10-13](), [tests/ops/deduplicator/test_ray_bts_minhash_deduplicator.py:7-13]()

---

