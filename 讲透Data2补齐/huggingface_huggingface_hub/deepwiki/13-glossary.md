<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · page 13 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/buckets.md](docs/source/en/guides/buckets.md)
- [src/huggingface_hub/__init__.py](src/huggingface_hub/__init__.py)
- [src/huggingface_hub/_buckets.py](src/huggingface_hub/_buckets.py)
- [src/huggingface_hub/_snapshot_download.py](src/huggingface_hub/_snapshot_download.py)
- [src/huggingface_hub/cli/_cp.py](src/huggingface_hub/cli/_cp.py)
- [src/huggingface_hub/cli/buckets.py](src/huggingface_hub/cli/buckets.py)
- [src/huggingface_hub/constants.py](src/huggingface_hub/constants.py)
- [src/huggingface_hub/file_download.py](src/huggingface_hub/file_download.py)
- [src/huggingface_hub/hf_api.py](src/huggingface_hub/hf_api.py)
- [src/huggingface_hub/inference/_providers/__init__.py](src/huggingface_hub/inference/_providers/__init__.py)
- [src/huggingface_hub/inference/_providers/_common.py](src/huggingface_hub/inference/_providers/_common.py)
- [src/huggingface_hub/inference/_providers/deepinfra.py](src/huggingface_hub/inference/_providers/deepinfra.py)
- [src/huggingface_hub/inference/_providers/fal_ai.py](src/huggingface_hub/inference/_providers/fal_ai.py)
- [src/huggingface_hub/inference/_providers/hf_inference.py](src/huggingface_hub/inference/_providers/hf_inference.py)
- [src/huggingface_hub/inference/_providers/novita.py](src/huggingface_hub/inference/_providers/novita.py)
- [src/huggingface_hub/inference/_providers/replicate.py](src/huggingface_hub/inference/_providers/replicate.py)
- [src/huggingface_hub/inference/_providers/together.py](src/huggingface_hub/inference/_providers/together.py)
- [src/huggingface_hub/utils/_xet.py](src/huggingface_hub/utils/_xet.py)
- [tests/test_buckets.py](tests/test_buckets.py)
- [tests/test_buckets_cli.py](tests/test_buckets_cli.py)
- [tests/test_copy_files.py](tests/test_copy_files.py)
- [tests/test_file_download.py](tests/test_file_download.py)
- [tests/test_hf_api.py](tests/test_hf_api.py)
- [tests/test_inference_providers.py](tests/test_inference_providers.py)
- [tests/test_snapshot_download.py](tests/test_snapshot_download.py)
- [tests/test_xet_download.py](tests/test_xet_download.py)
- [tests/test_xet_upload.py](tests/test_xet_upload.py)
- [tests/test_xet_utils.py](tests/test_xet_utils.py)
- [tests/testing_utils.py](tests/testing_utils.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and abbreviations used within the `huggingface_hub` library. It aims to clarify concepts related to repository management, file handling, caching, and the inference client, with pointers to relevant code for deeper understanding.

## repo_type

`repo_type` is a string literal used to categorize repositories on the Hugging Face Hub. It can be `"model"`, `"dataset"`, or `"space"`. This categorization helps in routing requests to the correct API endpoints and applying specific logic based on the type of content stored.

**Possible values:**
*   `"model"`: For model repositories.
*   `"dataset"`: For dataset repositories.
*   `"space"`: For Space repositories (interactive demos).
*   `"kernel"`: For kernel repositories (used internally for some compute environments).

The `REPO_TYPES` constant defines the allowed values [src/huggingface_hub/constants.py:119-119](). The `REPO_TYPES_URL_PREFIXES` dictionary maps these types to their respective URL prefixes [src/huggingface_hub/constants.py:123-127]().

**Usage Example:**
When calling `HfApi.create_repo()` or `snapshot_download()`, `repo_type` is an argument to specify the type of repository being interacted with.

Sources:
*   [src/huggingface_hub/constants.py:119-127]()
*   [src/huggingface_hub/hf_api.py:160-160]()
*   [src/huggingface_hub/_snapshot_download.py:163-164]()

## revision

A `revision` refers to a specific point in the version history of a repository. It can be a branch name (e.g., `"main"`, `"dev"`), a tag (e.g., `"v1.0.0"`), or a full Git commit hash (e.g., `"a1b2c3d4e5f6..."`). When interacting with repository files, specifying a revision ensures that a consistent version of the files is accessed.

The `DEFAULT_REVISION` is `"main"` [src/huggingface_hub/constants.py:60-60](). The `REGEX_COMMIT_OID` is used to identify commit hashes [src/huggingface_hub/constants.py:61-61]().

The `ResolvedRevision` class [src/huggingface_hub/_revision.py](), imported in `hf_api.py` [src/huggingface_hub/hf_api.py:66-66]() and `file_download.py` [src/huggingface_hub/file_download.py:20-20](), encapsulates a resolved revision, often including the full commit hash.

**Usage Example:**
When downloading a file using `hf_hub_download()`, the `revision` argument specifies which version of the file to retrieve [src/huggingface_hub/file_download.py:154-154]().

Sources:
*   [src/huggingface_hub/constants.py:60-61]()
*   [src/huggingface_hub/hf_api.py:66-66]()
*   [src/huggingface_hub/file_download.py:20-20]()
*   [src/huggingface_hub/file_download.py:154-154]()
*   [src/huggingface_hub/_snapshot_download.py:166-167]()
*   [tests/test_hf_api.py:137-137]()
*   [tests/test_snapshot_download.py:111-111]()

## LFS (Large File Storage)

LFS refers to Git Large File Storage, an open-source Git extension for versioning large files. Instead of storing large files directly in the Git repository, LFS stores pointers to the files in Git, while the actual file content is stored on a remote LFS server.

The `huggingface_hub` library integrates with LFS to handle large files on the Hub. When a file is identified as an LFS file, its metadata (like `oid` and `size`) is stored in the `lfs` field of `RepoFile` objects [tests/test_snapshot_download.py:34-34](). The actual content is downloaded separately.

Sources:
*   [tests/test_snapshot_download.py:34-34]()

## Xet

Xet is a specialized storage backend used by Hugging Face for efficient handling of very large files and datasets, particularly those with many small changes or large numbers of files. It's designed to be more performant than Git LFS for certain use cases.

The `huggingface_hub` library provides integration with Xet, allowing users to upload and download files stored using this technology. The `XetFileData` dataclass [src/huggingface_hub/file_download.py:178-178]() holds Xet-specific information for a file. The `is_xet_available()` utility function checks if the `hf_xet` package is installed [src/huggingface_hub/utils/_runtime.py]().

When Xet is enabled, the library can leverage its capabilities for faster transfers. The `snapshot_download` function, for instance, can skip per-file HEAD calls for Xet files because their metadata is rebuilt from the tree listing [tests/test_snapshot_download.py:148-154]().

Sources:
*   [src/huggingface_hub/file_download.py:178-178]()
*   [src/huggingface_hub/utils/_runtime.py]()
*   [tests/test_snapshot_download.py:148-154]()
*   [tests/test_file_download.py:74-74]()

## blobs/snapshots/refs

These terms relate to how files and repository states are managed and cached locally by `huggingface_hub`.

*   **Blobs**: In Git terminology, a "blob" refers to the content of a file. In the context of the Hub's cache, "blobs" are the actual file contents stored in the cache.
*   **Snapshots**: A "snapshot" represents the state of a repository at a particular `revision`. When `snapshot_download()` is called, it downloads all files for a given revision and stores them in a snapshot folder within the cache. This folder's name typically includes the commit hash of the revision [tests/test_snapshot_download.py:125-125]().
*   **Refs**: "Refs" (references) are symbolic names that point to specific commits, such as branch names (`main`, `dev`) or tags (`v1.0.0`). The cache stores information about which commit hash a particular ref resolves to.

The `_tree_cache` module [src/huggingface_hub/_tree_cache.py]() is responsible for managing the cached repository tree information, including snapshots. The `read_tree_cache()` function [src/huggingface_hub/_tree_cache.py:10-10]() is used to retrieve cached tree entries.

Sources:
*   [src/huggingface_hub/_tree_cache.py:10-10]()
*   [tests/test_snapshot_download.py:125-125]()

## CardData (ModelCardData, DatasetCardData, SpaceCardData)

`CardData` refers to dataclasses that represent the structured metadata found in `README.md` files (also known as "Repo Cards") on the Hugging Face Hub. These dataclasses provide a programmatic way to access and manipulate the metadata for models, datasets, and Spaces.

*   `ModelCardData` [src/huggingface_hub/repocard_data.py]() is used for model repositories.
*   `DatasetCardData` [src/huggingface_hub/repocard_data.py]() is used for dataset repositories.
*   `SpaceCardData` [src/huggingface_hub/repocard_data.py]() is used for Space repositories.

These dataclasses are imported and used by `HfApi` [src/huggingface_hub/hf_api.py:101-101]() to parse and serialize repository card metadata. They allow for validation and structured access to fields like `license`, `tags`, `model-index`, and `eval_results`.

Sources:
*   [src/huggingface_hub/hf_api.py:101-101]()
*   [src/huggingface_hub/repocard_data.py]()
*   [tests/test_hf_api.py:77-77]()

## model-index

The `model-index` is a specific section within a repository's `README.md` (Model Card) that provides structured information about the model's capabilities, evaluation results, and other key characteristics. It's typically represented as a YAML list of entries.

The `EvalResultEntry` dataclass [src/huggingface_hub/_eval_results.py]() and related functions like `parse_eval_result_entries()` [src/huggingface_hub/_eval_results.py]() are used to parse and manage the data within the `model-index` section. This allows for standardized reporting and comparison of model performance.

The `ExpandModelProperty_T` type includes `"model-index"` as a property that can be expanded when fetching model information [src/huggingface_hub/hf_api.py:178-178]().

Sources:
*   [src/huggingface_hub/hf_api.py:178-178]()
*   [src/huggingface_hub/_eval_results.py]()
*   [tests/test_hf_api.py:119-119]()

## provider helper

A `provider helper` (specifically `TaskProviderHelper`) is a class within the `inference` module that encapsulates the logic for interacting with a specific third-party inference provider (e.g., Cohere, DeepInfra, Replicate) for a given task. Each provider helper knows how to format requests, handle authentication, and parse responses for its respective provider and task.

The `TaskProviderHelper` class [src/huggingface_hub/inference/_providers/_common.py]() serves as the base for all provider-specific implementations. The `get_provider_helper()` function [src/huggingface_hub/inference/_providers/__init__.py]() is used to retrieve the appropriate helper based on the provider name and task.

**Diagram: Provider Helper Architecture**
```mermaid
graph TD
    A[InferenceClient] --> B{get_provider_helper(provider, task)}
    B --> C{Provider Registry (PROVIDERS)}
    C --> D[TaskProviderHelper (e.g., HFInferenceTask)]
    D -- "Formats requests" --> E[Third-Party Inference API]
    E -- "Returns responses" --> D
    D -- "Parses responses" --> A
```

Sources:
*   [src/huggingface_hub/inference/_providers/_common.py]()
*   [src/huggingface_hub/inference/_providers/__init__.py]()
*   [tests/test_inference_providers.py:11-11]()

## auto router

The `auto router` is a mechanism within the `inference` client that automatically selects the best available inference provider for a given task and model, based on factors like availability, cost, and performance. It abstracts away the complexity of choosing and configuring individual providers.

The `AutoRouterConversationalTask` class [src/huggingface_hub/inference/_providers/_common.py]() is an example of an auto-router implementation for conversational tasks. When `provider="auto"` is specified, the inference client uses this routing logic to determine which provider to use.

**Diagram: Auto Router Decision Flow**
```mermaid
graph TD
    A[InferenceClient Request] --> B{provider="auto"?}
    B -- Yes --> C[AutoRouterConversationalTask]
    C -- "Evaluates providers" --> D{Provider Selection Logic}
    D -- "Selects best provider" --> E[Specific TaskProviderHelper]
    B -- No --> E
    E --> F[Inference API Call]
```

Sources:
*   [src/huggingface_hub/inference/_providers/_common.py]()
*   [src/huggingface_hub/inference/_providers/__init__.py:96-96]()

## bucket

A `bucket` on the Hugging Face Hub refers to an object storage service, similar to Amazon S3, but integrated directly into the Hub ecosystem. Buckets are used for storing arbitrary files, often large datasets or artifacts, that might not fit well within a Git repository. They are backed by Xet storage.

The `huggingface_hub` library provides a dedicated API for interacting with buckets through the `HfApi` class. Key operations include `create_bucket()`, `delete_bucket()`, `bucket_info()`, `list_bucket_tree()`, and `batch_bucket_files()` [src/huggingface_hub/hf_api.py:226-227]().

The `BucketInfo`, `BucketFile`, and `BucketFolder` dataclasses [src/huggingface_hub/_buckets.py]() represent the metadata of buckets, files, and folders within a bucket, respectively. The `hf buckets` CLI command [src/huggingface_hub/cli/buckets.py]() provides command-line access to bucket operations.

Sources:
*   [src/huggingface_hub/hf_api.py:226-227]()
*   [src/huggingface_hub/_buckets.py]()
*   [src/huggingface_hub/cli/buckets.py]()
*   [tests/test_buckets.py:36-36]()

## job flavor

A `job flavor` refers to a specific hardware configuration or environment profile available for running jobs (e.g., training jobs, inference jobs) on the Hugging Face Hub's compute infrastructure. Flavors define parameters like CPU/GPU type, memory, and storage.

The `JobHardware` dataclass [src/huggingface_hub/_jobs_api.py]() represents a job flavor, containing details such as `accelerator`, `cpu`, `memory`, and `storage`. When creating or updating a job, users can specify a desired `job_flavor` to allocate appropriate resources.

Sources:
*   [src/huggingface_hub/_jobs_api.py]()
*   [src/huggingface_hub/__init__.py:90-90]()

## UV script

A `UV script` refers to a Python script that is executed within a `uv` environment on the Hugging Face Hub's compute infrastructure. `uv` is a fast Python package installer and resolver, used to manage dependencies efficiently.

When a job is created with a `uv` image (e.g., `DEFAULT_UV_IMAGE` [src/huggingface_hub/_jobs_api.py:52-52]()), the `UV script` is the entry point for the job's execution. The `_create_job_spec()` function [src/huggingface_hub/_jobs_api.py:62-62]() is responsible for building the job specification, which includes the script to be run.

Sources:
*   [src/huggingface_hub/_jobs_api.py:52-52]()
*   [src/huggingface_hub/_jobs_api.py:62-62]()

## dircache

`dircache` is a caching mechanism used by `HfFileSystem` to store directory listings (the contents of folders) from the Hugging Face Hub. This cache helps to speed up operations like `ls` (listing directory contents) by avoiding repeated API calls for frequently accessed directories.

The `_tree_cache` module [src/huggingface_hub/_tree_cache.py]() is involved in managing this cache. When `HfFileSystem` lists a directory, it first checks the `dircache` for the entry. If not found or stale, it fetches the listing from the Hub and updates the cache.

Sources:
*   [src/huggingface_hub/_tree_cache.py]()

## live-follow

`live-follow` refers to a feature, particularly relevant for Hub buckets, where changes to remote files are reflected locally in near real-time. This is achieved through Server-Sent Events (SSE) which allow the client to receive updates from the server without constantly polling.

For buckets, `live-follow` can be used to invalidate local caches when remote files are modified, ensuring that local copies are always up-to-date. This is crucial for collaborative workflows or applications that require fresh data.

Sources:
*   [docs/source/en/guides/buckets.md]()

## lazy loading

`lazy loading` is an optimization technique used in the `huggingface_hub` library to defer the import of modules and functions until they are actually needed. This significantly reduces the initial startup time of the library, as not all components are loaded into memory at once.

The `__init__.py` file [src/huggingface_hub/__init__.py:16-40]() implements lazy loading using a vendored `lazy_loader` mechanism. It defines a `_SUBMOD_ATTRS` dictionary [src/huggingface_hub/__init__.py:54-54]() that maps submodules to the attributes (classes, functions) they expose. When an attribute is accessed for the first time, its corresponding module is dynamically imported.

**Diagram: Lazy Loading Mechanism**
```mermaid
graph TD
    A["from huggingface_hub import HfApi"] --> B{Is HfApi already loaded?}
    B -- No --> C["__init__.py: _SUBMOD_ATTRS lookup for HfApi"]
    C --> D["Dynamically import hf_api module"]
    D --> E["Attach HfApi to huggingface_hub namespace"]
    E --> F[HfApi is now available]
    B -- Yes --> F
```

Sources:
*   [src/huggingface_hub/__init__.py:16-40]()
*   [src/huggingface_hub/__init__.py:54-54]()