<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/huggingface_hub · extra page Spaces Management · fetched 2026-11-22 -->

# Spaces Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/guides/manage-spaces.md](docs/source/en/guides/manage-spaces.md)
- [docs/source/en/package_reference/space_runtime.md](docs/source/en/package_reference/space_runtime.md)
- [src/huggingface_hub/_space_api.py](src/huggingface_hub/_space_api.py)
- [src/huggingface_hub/cli/spaces.py](src/huggingface_hub/cli/spaces.py)

</details>



This page details the implementation of the Hugging Face Hub Spaces runtime API, covering hardware, secrets, and variables management, and the corresponding `hf spaces` command-line interface (CLI). It explains the underlying data structures, key functions, and how users can interact with their Spaces programmatically and via the CLI.

## Space Runtime API

The `huggingface_hub` library provides a comprehensive API for managing Hugging Face Spaces. This includes fetching runtime information, managing hardware, secrets, and environment variables, and controlling the Space's state (e.g., pause, restart).

### Data Structures

Several key dataclasses define the structure of Space-related information:

*   `SpaceStage`: An enumeration representing the current stage of a Space, such as `BUILDING`, `RUNNING`, `RUNTIME_ERROR`, or `PAUSED` [src/huggingface_hub/_space_api.py:22-47](). `INTERMEDIATE_SPACE_STAGES` and `TERMINAL_SPACE_STAGES` tuples categorize these stages [src/huggingface_hub/_space_api.py:49-65]().
*   `SpaceHardware`: An enumeration of available hardware options for Spaces, including various CPU and GPU configurations like `CPU_BASIC`, `ZERO_A10G`, `T4_SMALL`, and `A100X8` [src/huggingface_hub/_space_api.py:68-108]().
*   `SpaceStorage`: An enumeration of persistent storage options for Spaces, such as `SMALL`, `MEDIUM`, and `LARGE` [src/huggingface_hub/_space_api.py:110-125]().
*   `Volume`: A dataclass describing a volume to mount in a Space or Job container, specifying its type (`"bucket"`, `"model"`, `"dataset"`, `"space"`), source, mount path, revision, read-only status, and subfolder path [src/huggingface_hub/_space_api.py:128-153](). It includes methods to serialize to a dictionary for the Hub API (`to_dict`) and to an HF mount URI (`to_uri`) [src/huggingface_hub/_space_api.py:164-185]().
*   `SpaceHotReloading`: A dataclass containing information about the hot-reloading status of a Space, including its overall status and replica statuses [src/huggingface_hub/_space_api.py:188-198]().
*   `SpaceRuntime`: Contains information about the current runtime of a Space, including its `stage`, `hardware`, `requested_hardware`, `storage`, `sleep_time`, `hot_reloading`, and `volumes` [src/huggingface_hub/_space_api.py:201-211, src/huggingface_hub/_space_api.py:213-230]().
*   `SpaceSecret`: Represents a Space secret, storing its `key`, `description`, and `updated_at` timestamp [src/huggingface_hub/_space_api.py:233-237]().
*   `SpaceVariable`: Represents a Space environment variable, storing its `key`, `value`, `description`, and `updated_at` timestamp [src/huggingface_hub/_space_api.py:240-245]().
*   `SpaceTemplate`: Describes a Space template, including its `name`, `repo_id`, `sdk`, and whether it's `preferred_private` [src/huggingface_hub/_space_api.py:248-253]().
*   `ZeroGpuQuota`: Provides information about a user's ZeroGPU quota, including `total_seconds`, `used_seconds`, `remaining_seconds`, and `reset_date` [src/huggingface_hub/_space_api.py:256-261]().

### Core API Methods

The `HfApi` class provides the primary interface for managing Spaces. Key methods include:

*   `list_spaces`: Lists Spaces on the Hub, with options for filtering, searching, sorting, and expanding properties [src/huggingface_hub/hf_api.py:4000-4001]().
*   `get_space_runtime`: Fetches the current runtime information for a given Space [src/huggingface_hub/hf_api.py:4020-4021]().
*   `fetch_space_logs`: Retrieves build or run logs for a Space [src/huggingface_hub/hf_api.py:4040-4041]().
*   `add_space_secret`: Adds a new secret to a Space [src/huggingface_hub/hf_api.py:4060-4061]().
*   `get_space_secrets`: Retrieves the list of secrets for a Space [src/huggingface_hub/hf_api.py:4080-4081]().
*   `delete_space_secret`: Deletes a secret from a Space [src/huggingface_hub/hf_api.py:4100-4101]().
*   `add_space_variable`: Adds a new environment variable to a Space [src/huggingface_hub/hf_api.py:4120-4121]().
*   `get_space_variables`: Retrieves the list of environment variables for a Space [src/huggingface_hub/hf_api.py:4140-4141]().
*   `delete_space_variable`: Deletes an environment variable from a Space [src/huggingface_hub/hf_api.py:4160-4161]().
*   `request_space_hardware`: Changes the hardware configuration of a Space [src/huggingface_hub/hf_api.py:4180-4181]().
*   `pause_space`: Pauses a running Space [src/huggingface_hub/hf_api.py:4200-4201]().
*   `restart_space`: Restarts a Space [src/huggingface_hub/hf_api.py:4220-4221]().
*   `set_space_sleep_time`: Configures the sleep time for a Space [src/huggingface_hub/hf_api.py:4240-4241]().
*   `wait_for_space`: Waits until a Space reaches a desired stage [src/huggingface_hub/hf_api.py:4260-4261]().
*   `get_zero_gpu_quota`: Fetches the ZeroGPU quota information for the authenticated user [src/huggingface_hub/hf_api.py:4280-4281]().
*   `list_space_templates`: Lists available Space templates [src/huggingface_hub/hf_api.py:4300-4301]().
*   `create_hot_reloading_session`: Creates a hot-reloading session for a Space [src/huggingface_hub/hf_api.py:4320-4321]().
*   `cancel_hot_reloading_session`: Cancels an active hot-reloading session [src/huggingface_hub/hf_api.py:4340-4341]().
*   `get_hot_reloading_events`: Retrieves hot-reloading events for a Space [src/huggingface_hub/hf_api.py:4360-4361]().

### Space Management Workflow

The typical workflow for managing a Space involves:

1.  **Creation**: A Space can be created using `HfApi.create_repo` with `repo_type="space"`. It can be initialized from a template using the `space_template` argument [docs/source/en/guides/manage-spaces.md:53-72]().
2.  **Configuration**:
    *   **Secrets**: Add sensitive information using `HfApi.add_space_secret` [docs/source/en/guides/manage-spaces.md:119]().
    *   **Variables**: Set environment variables using `HfApi.add_space_variable` [docs/source/en/guides/manage-spaces.md:120]().
    *   **Hardware**: Change the compute resources with `HfApi.request_space_hardware` [docs/source/en/guides/manage-spaces.md:168-169]().
    *   **Volumes**: Attach persistent storage using `HfApi.add_space_volume` [src/huggingface_hub/hf_api.py:4380-4381]().
3.  **Deployment**: Upload code to the Space using `HfApi.upload_folder` or `HfApi.upload_file` [docs/source/en/guides/manage-spaces.md:104-107]().
4.  **Monitoring**: Check the Space's status with `HfApi.get_space_runtime` and view logs with `HfApi.fetch_space_logs`.
5.  **Control**: Pause, restart, or set sleep times using `HfApi.pause_space`, `HfApi.restart_space`, and `HfApi.set_space_sleep_time`.
6.  **Deletion**: Remove secrets, variables, or the entire Space using `HfApi.delete_space_secret`, `HfApi.delete_space_variable`, and `HfApi.delete_repo`.

```mermaid
graph TD
    A[Start] --> B{Create Space};
    B -- "HfApi.create_repo(repo_type='space')" --> C[Space Created];
    C --> D{Configure Space};
    D -- "HfApi.add_space_secret" --> D;
    D -- "HfApi.add_space_variable" --> D;
    D -- "HfApi.request_space_hardware" --> D;
    D -- "HfApi.add_space_volume" --> D;
    D --> E[Upload Code];
    E -- "HfApi.upload_folder / upload_file" --> F[Space Running];
    F --> G{Monitor Space};
    G -- "HfApi.get_space_runtime" --> G;
    G -- "HfApi.fetch_space_logs" --> G;
    F --> H{Control Space};
    H -- "HfApi.pause_space" --> H;
    H -- "HfApi.restart_space" --> H;
    H -- "HfApi.set_space_sleep_time" --> H;
    H --> I[End];
    D --> I;
    F --> I;
    G --> I;
```
**Diagram 1: Space Management Workflow**

Sources:
[src/huggingface_hub/hf_api.py:4000-4001]()
[src/huggingface_hub/hf_api.py:4020-4021]()
[src/huggingface_hub/hf_api.py:4040-4041]()
[src/huggingface_hub/hf_api.py:4060-4061]()
[src/huggingface_hub/hf_api.py:4080-4081]()
[src/huggingface_hub/hf_api.py:4100-4101]()
[src/huggingface_hub/hf_api.py:4120-4121]()
[src/huggingface_hub/hf_api.py:4140-4141]()
[src/huggingface_hub/hf_api.py:4160-4161]()
[src/huggingface_hub/hf_api.py:4180-4181]()
[src/huggingface_hub/hf_api.py:4200-4201]()
[src/huggingface_hub/hf_api.py:4220-4221]()
[src/huggingface_hub/hf_api.py:4240-4241]()
[src/huggingface_hub/hf_api.py:4260-4261]()
[src/huggingface_hub/hf_api.py:4280-4281]()
[src/huggingface_hub/hf_api.py:4300-4301]()
[src/huggingface_hub/hf_api.py:4320-4321]()
[src/huggingface_hub/hf_api.py:4340-4341]()
[src/huggingface_hub/hf_api.py:4360-4361]()
[src/huggingface_hub/hf_api.py:4380-4381]()
[docs/source/en/guides/manage-spaces.md:53-72]()
[docs/source/en/guides/manage-spaces.md:104-107]()
[docs/source/en/guides/manage-spaces.md:119]()
[docs/source/en/guides/manage-spaces.md:120]()
[docs/source/en/guides/manage-spaces.md:168-169]()

## `hf spaces` CLI Commands

The `huggingface_hub` CLI provides a `hf spaces` command group for interacting with Spaces. This group is built using `typer_factory` [src/huggingface_hub/cli/spaces.py:88-92]() and includes sub-groups for `volumes`, `secrets`, `variables`, and `zero-gpu` [src/huggingface_hub/cli/spaces.py:93-96]().

### `hf spaces ls`

The `hf spaces ls` command is used to list Spaces on the Hub or files within a specific Space repository [src/huggingface_hub/cli/spaces.py:99-142]().

*   **Listing Spaces**: When called without a `repo_id`, it lists Spaces based on optional filters like `search`, `author`, `filter`, `sort`, and `limit` [src/huggingface_hub/cli/spaces.py:175-185](). The results are formatted as a table [src/huggingface_hub/cli/spaces.py:187]().
*   **Listing Files**: When a `repo_id` is provided, it lists files within that Space, supporting options like `human_readable`, `as_tree`, `recursive`, and `revision` [src/huggingface_hub/cli/spaces.py:157-164](). This functionality is delegated to `list_repo_files_cmd` [src/huggingface_hub/cli/spaces.py:157-164]().

### `hf spaces create`

This command allows creating a new Space on the Hugging Face Hub. It supports specifying the `repo_id`, `sdk`, `private` status, and optionally initializing with `secrets`, `variables`, `hardware`, `storage`, and `volumes` [src/huggingface_hub/cli/spaces.py:191-240](). It leverages `HfApi.create_repo` internally [src/huggingface_hub/cli/spaces.py:242]().

### `hf spaces delete`

Deletes a Space from the Hub using `HfApi.delete_repo` [src/huggingface_hub/cli/spaces.py:259-260]().

### `hf spaces duplicate`

Duplicates an existing Space to a new `repo_id`. It can also override `private` status, `secrets`, `variables`, `hardware`, `storage`, and `volumes` for the new Space [src/huggingface_hub/cli/spaces.py:263-312](). This uses `HfApi.duplicate_repo` [src/huggingface_hub/cli/spaces.py:314]().

### `hf spaces info`

Retrieves detailed information about a Space, including its runtime status, hardware, storage, and volumes. It uses `HfApi.get_space_details` and `HfApi.get_space_runtime` [src/huggingface_hub/cli/spaces.py:317-349]().

### `hf spaces logs`

Fetches and displays logs for a Space. Users can specify `follow` to stream logs, `type` (build or runtime), and `limit` [src/huggingface_hub/cli/spaces.py:352-400](). It calls `HfApi.fetch_space_logs` [src/huggingface_hub/cli/spaces.py:402]().

### `hf spaces status`

Checks the current status of a Space, including its stage, hardware, and sleep time [src/huggingface_hub/cli/spaces.py:405-429](). It uses `HfApi.get_space_runtime` [src/huggingface_hub/cli/spaces.py:431]().

### `hf spaces restart`

Restarts a Space using `HfApi.restart_space` [src/huggingface_hub/cli/spaces.py:432-447]().

### `hf spaces pause`

Pauses a Space using `HfApi.pause_space` [src/huggingface_hub/cli/spaces.py:450-465]().

### `hf spaces resume`

Resumes a paused Space. This is effectively a restart, so it calls `HfApi.restart_space` [src/huggingface_hub/cli/spaces.py:468-483]().

### `hf spaces hardware`

Manages the hardware configuration of a Space.
*   `hf spaces hardware get`: Displays the current hardware [src/huggingface_hub/cli/spaces.py:486-501]().
*   `hf spaces hardware set`: Sets new hardware for the Space using `HfApi.request_space_hardware` [src/huggingface_hub/cli/spaces.py:504-529]().
*   `hf spaces hardware list`: Lists available hardware options [src/huggingface_hub/cli/spaces.py:532-547]().

### `hf spaces sleep-time`

Manages the sleep time configuration for a Space.
*   `hf spaces sleep-time get`: Displays the current sleep time [src/huggingface_hub/cli/spaces.py:550-565]().
*   `hf spaces sleep-time set`: Sets the sleep time using `HfApi.set_space_sleep_time` [src/huggingface_hub/cli/spaces.py:568-593]().

### `hf spaces secrets`

Manages secrets for a Space.
*   `hf spaces secrets add`: Adds a secret using `HfApi.add_space_secret` [src/huggingface_hub/cli/spaces.py:600-629]().
*   `hf spaces secrets get`: Lists secrets using `HfApi.get_space_secrets` [src/huggingface_hub/cli/spaces.py:632-647]().
*   `hf spaces secrets delete`: Deletes a secret using `HfApi.delete_space_secret` [src/huggingface_hub/cli/spaces.py:650-665]().

### `hf spaces variables`

Manages environment variables for a Space.
*   `hf spaces variables add`: Adds a variable using `HfApi.add_space_variable` [src/huggingface_hub/cli/spaces.py:672-701]().
*   `hf spaces variables get`: Lists variables using `HfApi.get_space_variables` [src/huggingface_hub/cli/spaces.py:704-719]().
*   `hf spaces variables delete`: Deletes a variable using `HfApi.delete_space_variable` [src/huggingface_hub/cli/spaces.py:722-737]().

### `hf spaces volumes`

Manages volumes for a Space.
*   `hf spaces volumes add`: Adds a volume using `HfApi.add_space_volume` [src/huggingface_hub/cli/spaces.py:744-783]().
*   `hf spaces volumes get`: Lists volumes using `HfApi.get_space_volumes` [src/huggingface_hub/cli/spaces.py:786-801]().
*   `hf spaces volumes delete`: Deletes a volume using `HfApi.delete_space_volume` [src/huggingface_hub/cli/spaces.py:804-819]().

### `hf spaces zero-gpu`

Manages ZeroGPU usage.
*   `hf spaces zero-gpu quota`: Displays ZeroGPU quota information using `HfApi.get_zero_gpu_quota` [src/huggingface_hub/cli/spaces.py:826-841]().

### `hf spaces templates`

Lists available Space templates using `HfApi.list_space_templates` [src/huggingface_hub/cli/spaces.py:844-859]().

### `hf spaces hot-reloading`

Manages hot-reloading sessions for Gradio Spaces.
*   `hf spaces hot-reloading create`: Creates a hot-reloading session using `HfApi.create_hot_reloading_session` [src/huggingface_hub/cli/spaces.py:866-909]().
*   `hf spaces hot-reloading cancel`: Cancels a hot-reloading session using `HfApi.cancel_hot_reloading_session` [src/huggingface_hub/cli/spaces.py:912-937]().
*   `hf spaces hot-reloading events`: Streams hot-reloading events using `HfApi.get_hot_reloading_events` [src/huggingface_hub/cli/spaces.py:940-1000]().

### `hf spaces ssh`

Provides SSH access to a Space. This command handles setting up SSH keys, connecting to the Space, and executing commands. It uses `HfApi.get_space_ssh_info` to retrieve connection details and `exec_ssh` to establish the SSH connection [src/huggingface_hub/cli/spaces.py:1003-1121]().

```mermaid
graph TD
    subgraph "hf spaces CLI"
        A["hf spaces"] --> A1["ls (list)"]
        A --> A2["create"]
        A --> A3["delete"]
        A --> A4["duplicate"]
        A --> A5["info"]
        A --> A6["logs"]
        A --> A7["status"]
        A --> A8["restart"]
        A --> A9["pause"]
        A --> A10["resume"]
        A --> A11["templates"]
        A --> A12["ssh"]

        subgraph "hf spaces hardware"
            H1["get"]
            H2["set"]
            H3["list"]
        end
        A --> H1
        A --> H2
        A --> H3

        subgraph "hf spaces sleep-time"
            S1["get"]
            S2["set"]
        end
        A --> S1
        A --> S2

        subgraph "hf spaces secrets"
            Sec1["add"]
            Sec2["get"]
            Sec3["delete"]
        end
        A --> Sec1
        A --> Sec2
        A --> Sec3

        subgraph "hf spaces variables"
            V1["add"]
            V2["get"]
            V3["delete"]
        end
        A --> V1
        A --> V2
        A --> V3

        subgraph "hf spaces volumes"
            Vol1["add"]
            Vol2["get"]
            Vol3["delete"]
        end
        A --> Vol1
        A --> Vol2
        A --> Vol3

        subgraph "hf spaces zero-gpu"
            Z1["quota"]
        end
        A --> Z1

        subgraph "hf spaces hot-reloading"
            HR1["create"]
            HR2["cancel"]
            HR3["events"]
        end
        A --> HR1
        A --> HR2
        A --> HR3
    end

    A1 -- "HfApi.list_spaces / list_repo_files_cmd" --> B[Hugging Face Hub API]
    A2 -- "HfApi.create_repo" --> B
    A3 -- "HfApi.delete_repo" --> B
    A4 -- "HfApi.duplicate_repo" --> B
    A5 -- "HfApi.get_space_details / get_space_runtime" --> B
    A6 -- "HfApi.fetch_space_logs" --> B
    A7 -- "HfApi.get_space_runtime" --> B
    A8 -- "HfApi.restart_space" --> B
    A9 -- "HfApi.pause_space" --> B
    A10 -- "HfApi.restart_space" --> B
    A11 -- "HfApi.list_space_templates" --> B
    A12 -- "HfApi.get_space_ssh_info" --> B
    H1 -- "HfApi.get_space_runtime" --> B
    H2 -- "HfApi.request_space_hardware" --> B
    H3 -- "HfApi.list_hardware_flavors" --> B
    S1 -- "HfApi.get_space_runtime" --> B
    S2 -- "HfApi.set_space_sleep_time" --> B
    Sec1 -- "HfApi.add_space_secret" --> B
    Sec2 -- "HfApi.get_space_secrets" --> B
    Sec3 -- "HfApi.delete_space_secret" --> B
    V1 -- "HfApi.add_space_variable" --> B
    V2 -- "HfApi.get_space_variables" --> B
    V3 -- "HfApi.delete_space_variable" --> B
    Vol1 -- "HfApi.add_space_volume" --> B
    Vol2 -- "HfApi.get_space_volumes" --> B
    Vol3 -- "HfApi.delete_space_volume" --> B
    Z1 -- "HfApi.get_zero_gpu_quota" --> B
    HR1 -- "HfApi.create_hot_reloading_session" --> B
    HR2 -- "HfApi.cancel_hot_reloading_session" --> B
    HR3 -- "HfApi.get_hot_reloading_events" --> B
```
**Diagram 2: `hf spaces` CLI Command Structure and API Interactions**

Sources:
[src/huggingface_hub/cli/spaces.py:88-96]()
[src/huggingface_hub/cli/spaces.py:99-142]()
[src/huggingface_hub/cli/spaces.py:157-164]()
[src/huggingface_hub/cli/spaces.py:175-185]()
[src/huggingface_hub/cli/spaces.py:187]()
[src/huggingface_hub/cli/spaces.py:191-240]()
[src/huggingface_hub/cli/spaces.py:242]()
[src/huggingface_hub/cli/spaces.py:259-260]()
[src/huggingface_hub/cli/spaces.py:263-312]()
[src/huggingface_hub/cli/spaces.py:314]()
[src/huggingface_hub/cli/spaces.py:317-349]()
[src/huggingface_hub/cli/spaces.py:352-400]()
[src/huggingface_hub/cli/spaces.py:402]()
[src/huggingface_hub/cli/spaces.py:405-429]()
[src/huggingface_hub/cli/spaces.py:431]()
[src/huggingface_hub/cli/spaces.py:432-447]()
[src/huggingface_hub/cli/spaces.py:450-465]()
[src/huggingface_hub/cli/spaces.py:468-483]()
[src/huggingface_hub/cli/spaces.py:486-501]()
[src/huggingface_hub/cli/spaces.py:504-529]()
[src/huggingface_hub/cli/spaces.py:532-547]()
[src/huggingface_hub/cli/spaces.py:550-565]()
[src/huggingface_hub/cli/spaces.py:568-593]()
[src/huggingface_hub/cli/spaces.py:600-629]()
[src/huggingface_hub/cli/spaces.py:632-647]()
[src/huggingface_hub/cli/spaces.py:650-665]()
[src/huggingface_hub/cli/spaces.py:672-701]()
[src/huggingface_hub/cli/spaces.py:704-719]()
[src/huggingface_hub/cli/spaces.py:722-737]()
[src/huggingface_hub/cli/spaces.py:744-783]()
[src/huggingface_hub/cli/spaces.py:786-801]()
[src/huggingface_hub/cli/spaces.py:804-819]()
[src/huggingface_hub/cli/spaces.py:826-841]()
[src/huggingface_hub/cli/spaces.py:844-859]()
[src/huggingface_hub/cli/spaces.py:866-909]()
[src/huggingface_hub/cli/spaces.py:912-937]()
[src/huggingface_hub/cli/spaces.py:940-1000]()
[src/huggingface_hub/cli/spaces.py:1003-1121]()

---

