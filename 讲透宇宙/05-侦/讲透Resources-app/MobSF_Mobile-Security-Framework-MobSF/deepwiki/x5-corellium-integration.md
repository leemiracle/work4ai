<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Corellium Integration · fetched 2026-11-16 -->

# Corellium Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/tools/apk_patcher.py](mobsf/DynamicAnalyzer/tools/apk_patcher.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](mobsf/DynamicAnalyzer/views/ios/corellium_apis.py)
- [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py](mobsf/DynamicAnalyzer/views/ios/corellium_instance.py)
- [mobsf/DynamicAnalyzer/views/ios/report.py](mobsf/DynamicAnalyzer/views/ios/report.py)
- [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py](mobsf/MobSF/views/api/api_ios_dynamic_analysis.py)
- [mobsf/MobSF/views/api/api_static_analysis.py](mobsf/MobSF/views/api/api_static_analysis.py)
- [mobsf/MobSF/views/apk_downloader.py](mobsf/MobSF/views/apk_downloader.py)
- [mobsf/StaticAnalyzer/tests.py](mobsf/StaticAnalyzer/tests.py)
- [mobsf/StaticAnalyzer/views/android/views/source_tree.py](mobsf/StaticAnalyzer/views/android/views/source_tree.py)
- [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html](mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html)
- [mobsf/templates/general/apidocs.html](mobsf/templates/general/apidocs.html)
- [mobsf/templates/static_analysis/source_tree.html](mobsf/templates/static_analysis/source_tree.html)

</details>



## Overview

This page documents the four Corellium API client classes defined in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py]() that MobSF uses to communicate with the Corellium platform for iOS dynamic analysis. These classes cover:

- **`CorelliumAPI`** — project-level operations and instance creation
- **`CorelliumModelsAPI`** — querying supported device models and iOS versions
- **`CorelliumInstanceAPI`** — VM lifecycle, screenshots, network capture, and device input
- **`CorelliumAgentAPI`** — application install, run, stop, remove, and list

For the overall iOS dynamic analysis flow (including Frida instrumentation and report generation), see page 3.2. For Android dynamic analysis, see page 3.1.

## Prerequisites

Before using the Corellium integration, you need:

1. A Corellium account with API access
2. API key for authentication with appropriate project permissions
3. MobSF properly configured with Corellium settings
4. Network connectivity to Corellium API endpoint

### Configuration

The Corellium integration is configured through Django settings that can be set via environment variables:

| Setting | Environment Variable | Description | Default |
|---------|---------------------|-------------|---------|
| `CORELLIUM_API_DOMAIN` | `MOBSF_CORELLIUM_API_DOMAIN` | Corellium API domain URL | `https://app.corellium.com` |
| `CORELLIUM_API_KEY` | `MOBSF_CORELLIUM_API_KEY` | Your Corellium API key | None (required) |

The configuration is loaded in `CorelliumInit.__init__()` which sets up the API endpoint, authentication headers, and proxy settings:

```python
self.api = f'{CORELLIUM_API_DOMAIN}/api/v1'
self.api_key = CORELLIUM_API_KEY
self.headers = {
    'Accept': 'application/json',
    'Content-Type': 'application/json',
    'Authorization': f'Bearer {self.api_key}',
}
```

All API classes inherit from `CorelliumInit` to ensure consistent authentication and proxy handling.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-46]()

## Module-Level Constants

All four API classes share the following module-level constants defined at the top of [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-33]():

| Constant | Value | Description |
|----------|-------|-------------|
| `SUCCESS_RESP` | `(200, 204)` | HTTP status codes treated as success |
| `ERROR_RESP` | `(400, 403, 404, 409)` | HTTP status codes treated as client errors |
| `OK` | `'ok'` | String returned by methods on success |
| `CORELLIUM_DEFAULT` | `'https://app.corellium.com'` | Default API domain |
| `TIMEOUT` | `20` | Request timeout in seconds (applied to all `requests` calls) |

`CORELLIUM_API_DOMAIN` and `CORELLIUM_API_KEY` are resolved from Django settings (backed by environment variables `MOBSF_CORELLIUM_API_DOMAIN` and `MOBSF_CORELLIUM_API_KEY`).

Methods return `OK` on success, an error message string on API-level failures (`ERROR_RESP` codes), or `False` on network/connection failures.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-33]()

## Architecture Overview

The Corellium integration is implemented across multiple modules that handle API communication, SSH connectivity, instance management, and dynamic analysis orchestration.

### Component Architecture

**Corellium API Classes and Their Callers**

```mermaid
flowchart TB
    subgraph "Views: corellium_instance.py"
        setup_environment["setup_environment()"]
        run_app_view["run_app()"]
        stop_app_view["stop_app()"]
        remove_app_view["remove_app()"]
        list_apps_view["list_apps()"]
        take_screenshot_view["take_screenshot()"]
        network_capture_view["network_capture()"]
        create_vm_instance["create_vm_instance()"]
        get_supported_models["get_supported_models()"]
        get_supported_os["get_supported_os()"]
    end

    subgraph "REST API: api_ios_dynamic_analysis.py"
        rest_endpoints["/api/v1/ios/*"]
    end

    subgraph "API Client Layer: corellium_apis.py"
        CorelliumInit["CorelliumInit\n(base class)"]
        CorelliumAPI["CorelliumAPI\nproject_id\nget_instances()\ncreate_ios_instance()"]
        CorelliumModelsAPI["CorelliumModelsAPI\nget_models()\nget_supported_os()"]
        CorelliumInstanceAPI["CorelliumInstanceAPI\ninstance_id\nstart_instance()\nstop_instance()\nscreenshot()\ndevice_input()"]
        CorelliumAgentAPI["CorelliumAgentAPI\ninstance_id\nupload_ipa()\ninstall_ipa()\nrun_app()\nlist_apps()"]
    end

    subgraph "Corellium REST API"
        CorelliumREST["/api/v1/*"]
        CorelliumAgent["/agent/v1/app/*"]
    end

    rest_endpoints --> setup_environment
    rest_endpoints --> run_app_view
    rest_endpoints --> list_apps_view
    rest_endpoints --> get_supported_models

    setup_environment --> CorelliumAgentAPI
    setup_environment --> CorelliumInstanceAPI
    run_app_view --> CorelliumAgentAPI
    stop_app_view --> CorelliumAgentAPI
    remove_app_view --> CorelliumAgentAPI
    list_apps_view --> CorelliumAgentAPI
    take_screenshot_view --> CorelliumInstanceAPI
    network_capture_view --> CorelliumInstanceAPI
    create_vm_instance --> CorelliumAPI
    get_supported_models --> CorelliumModelsAPI
    get_supported_os --> CorelliumModelsAPI

    CorelliumInit --> CorelliumAPI
    CorelliumInit --> CorelliumModelsAPI
    CorelliumInit --> CorelliumInstanceAPI
    CorelliumInit --> CorelliumAgentAPI

    CorelliumAPI --> CorelliumREST
    CorelliumModelsAPI --> CorelliumREST
    CorelliumInstanceAPI --> CorelliumREST
    CorelliumAgentAPI --> CorelliumAgent
```

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:1-644](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:1-400](), [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404]()

### Class Hierarchy

**Corellium API Classes**
```mermaid
classDiagram
    class CorelliumInit {
        +str api
        +str api_key
        +dict headers
        +dict proxies
        +bool verify
        +__init__()
    }
    
    class CorelliumAPI {
        +str project_id
        +__init__(project_id)
        +bool api_ready()
        +bool api_auth()
        +bool get_projects()
        +dict get_authorized_keys()
        +str add_authorized_key(key)
        +str delete_authorized_key(key_id)
        +list get_instances()
        +str create_ios_instance(name, flavor, version)
    }
    
    class CorelliumModelsAPI {
        +__init__()
        +list get_models()
        +list get_supported_os(model)
    }
    
    class CorelliumInstanceAPI {
        +str instance_id
        +__init__(instance_id)
        +str start_instance()
        +str stop_instance()
        +str unpause_instance()
        +str reboot_instance()
        +str remove_instance()
        +dict poll_instance()
        +bytes screenshot()
        +str start_network_capture()
        +str stop_network_capture()
        +bytes download_network_capture()
        +str console_log()
        +str get_ssh_connection_string()
        +str device_input(event, x, y, max_x, max_y)
    }
    
    class CorelliumAgentAPI {
        +str instance_id
        +__init__(instance_id)
        +bool agent_ready()
        +str unlock_device()
        +str upload_ipa(ipa_file)
        +str install_ipa()
        +str run_app(bundle_id)
        +str stop_app(bundle_id)
        +str remove_app(bundle_id)
        +dict list_apps()
        +dict get_icons(bundleids)
    }
    
    CorelliumInit <|-- CorelliumAPI
    CorelliumInit <|-- CorelliumModelsAPI
    CorelliumInit <|-- CorelliumInstanceAPI
    CorelliumInit <|-- CorelliumAgentAPI
```

All four API classes inherit from `CorelliumInit` to share authentication headers and proxy configuration. Classes are instantiated with a `project_id` (for `CorelliumAPI`) or `instance_id` (for `CorelliumInstanceAPI` and `CorelliumAgentAPI`) to scope their operations. `CorelliumModelsAPI` takes no additional arguments.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-644]()

## API Classes

All classes are defined in [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py](). The inheritance chain means every subclass automatically gets the API base URL, Authorization header, and proxy settings from `CorelliumInit`.

### CorelliumInit

Base initialization class providing shared configuration:

| Property | Type | Description |
|----------|------|-------------|
| `api` | str | API base URL (`{CORELLIUM_API_DOMAIN}/api/v1`) |
| `api_key` | str | Bearer token from `CORELLIUM_API_KEY` setting |
| `headers` | dict | JSON content-type and Authorization header |
| `proxies` | dict | Upstream proxy configuration via `upstream_proxy()` |
| `verify` | bool | SSL verification flag |

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-46]()

### CorelliumAPI - Project Operations

Manages project-level resources and instances:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `api_ready()` | `GET /ready` | Checks API availability |
| `api_auth()` | `GET /projects` | Validates API key authentication |
| `get_projects()` | `GET /projects?ids_only=true` | Retrieves project IDs |
| `get_authorized_keys()` | `GET /projects/{project_id}/keys` | Lists SSH public keys |
| `add_authorized_key(key)` | `POST /projects/{project_id}/keys` | Adds SSH public key with label `MobSF SSH Key - {hostname}` |
| `delete_authorized_key(key_id)` | `DELETE /projects/{project_id}/keys/{key_id}` | Removes SSH key |
| `get_instances()` | `GET /instances` | Lists iOS instances with `type='ios'` and `'jailbroken' in patches` |
| `create_ios_instance(name, flavor, version)` | `POST /instances` | Creates jailbroken iOS instance |

Returns `OK` constant (`'ok'`) on success or error message string on failure.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:48-186]()

### CorelliumModelsAPI - Device Models

Queries available device models and iOS versions:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `get_models()` | `GET /models` | Returns list of all device models with type and flavor |
| `get_supported_os(model)` | `GET /models/{model}/software` | Returns supported iOS versions for model |

Used by the VM creation UI to populate device and iOS version dropdowns.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:188-223]()

### CorelliumInstanceAPI - Instance Control

Manages individual instance lifecycle and monitoring:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `start_instance()` | `POST /instances/{instance_id}/start` | Starts instance with `paused=False` |
| `stop_instance()` | `POST /instances/{instance_id}/stop` | Soft stops instance |
| `unpause_instance()` | `POST /instances/{instance_id}/unpause` | Unpauses instance |
| `reboot_instance()` | `POST /instances/{instance_id}/reboot` | Reboots instance |
| `remove_instance()` | `DELETE /instances/{instance_id}` | Destroys instance |
| `poll_instance()` | `GET /instances/{instance_id}` | Gets instance status |
| `screenshot()` | `GET /instances/{instance_id}/screenshot.png?scale=1` | Captures screen (returns bytes) |
| `start_network_capture()` | `POST /instances/{instance_id}/sslsplit/enable` | Enables SSL/TLS interception |
| `stop_network_capture()` | `POST /instances/{instance_id}/sslsplit/disable` | Disables network monitoring |
| `download_network_capture()` | `GET /instances/{instance_id}/networkMonitor.pcap` | Downloads PCAP file |
| `console_log()` | `GET /instances/{instance_id}/consoleLog` | Retrieves iOS console logs |
| `get_ssh_connection_string()` | `GET /instances/{instance_id}/quickConnectCommand` | Gets SSH connection command |
| `device_input(event, x, y, max_x, max_y)` | `POST /instances/{instance_id}/input` | Sends touch/button/text input |

The `device_input()` method supports events: `'text'`, `'home'`, `'enter'`, `'backspace'`, `'left'`, `'right'`, `'swipe_up'`, `'swipe_down'`, `'swipe_left'`, `'swipe_right'`, and coordinate-based touch.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:225-498]()

### CorelliumAgentAPI - Application Management

Interacts with Corellium Agent for app operations:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `agent_ready()` | `GET /instances/{instance_id}/agent/v1/app/ready` | Checks if agent is ready |
| `unlock_device()` | `POST /instances/{instance_id}/agent/v1/system/unlock` | Unlocks iOS device |
| `upload_ipa(ipa_file)` | `PUT /instances/{instance_id}/agent/v1/file/device/%2Ftmp%2Fapp.ipa` | Uploads IPA to `/tmp/app.ipa` |
| `install_ipa()` | `POST /instances/{instance_id}/agent/v1/app/install` | Installs IPA from `/tmp/app.ipa` |
| `run_app(bundle_id)` | `POST /instances/{instance_id}/agent/v1/app/apps/{bundle_id}/run` | Launches application |
| `stop_app(bundle_id)` | `POST /instances/{instance_id}/agent/v1/app/apps/{bundle_id}/kill` | Terminates application |
| `remove_app(bundle_id)` | `POST /instances/{instance_id}/agent/v1/app/apps/{bundle_id}/uninstall` | Uninstalls application |
| `list_apps()` | `GET /instances/{instance_id}/agent/v1/app/apps` | Lists installed apps |
| `get_icons(bundleids)` | `GET /instances/{instance_id}/agent/v1/app/icons?{bundleids}` | Retrieves app icons as base64 |

Returns `OK` on success or error dict `{'error': message}` on failure.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:500-644]()

## IPA Installation Flow

The `setup_environment()` view function in [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]() is the primary consumer of both `CorelliumAgentAPI` and `CorelliumInstanceAPI`. It handles two installation paths:

**IPA Installation via CorelliumAgentAPI and AppSync Fallback**

```mermaid
flowchart TD
    A["setup_environment()\ncorellium_instance.py:410"] --> B["CorelliumAgentAPI.agent_ready()"]
    B -->|"ready=True"| C["CorelliumAgentAPI.unlock_device()"]
    C --> D["CorelliumAgentAPI.upload_ipa(ipa_path)\nPUT to /tmp/app.ipa"]
    D --> E["CorelliumAgentAPI.install_ipa()\nPOST /agent/v1/app/install"]
    E -->|"OK"| F["Return: Testing Environment is Ready!"]
    E -->|"Please re-sign."| G["CorelliumInstanceAPI.get_ssh_connection_string()"]
    G --> H["appsync_ipa_install(ssh_string)\ncorellium_instance.py:383"]
    H --> I["check_appsync(target)\nverify ai.akemi.appinst installed"]
    I -->|"not installed"| J["apt install ai.akemi.appinst\nlaunchctl reboot userspace\nsleep 15s"]
    J --> K["appinst /tmp/app.ipa via SSH"]
    I -->|"installed"| K
    K -->|"Successfully installed"| F
    K -->|"failure"| L["Return error message"]
```

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:359-459]()

## SSH Integration

MobSF uses SSH for direct access to the iOS VM when operations beyond the Corellium Agent API are needed. The SSH module at [mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py]() provides four key functions:

| Function | Parameters | Returns | Description |
|----------|------------|---------|-------------|
| `ssh_jump_host(ssh_string)` | SSH connection string from `get_ssh_connection_string()` | `(target, jumpbox)` Paramiko clients | Parses SSH command; handles jump host proxy format |
| `ssh_execute_cmd(target, cmd)` | Paramiko SSH client, command string | stdout string | Executes command and returns output |
| `ssh_file_upload(target, src, dst)` | SSH client, source file, dest path | None | Uploads file via SFTP |
| `ssh_file_download(target, src, dst)` | SSH client, source path, dest file | None | Downloads file via SFTP |

The SSH connection string returned by `CorelliumInstanceAPI.get_ssh_connection_string()` is in the format `ssh -J user@jumphost:port root@target:port`, which `ssh_jump_host()` parses to support Corellium's proxy architecture.

### Network Monitoring

Corellium's built-in SSL/TLS interception is controlled through the `CorelliumInstanceAPI`:

| Method | Endpoint | Behavior |
|--------|----------|----------|
| `start_network_capture()` | `/instances/{id}/sslsplit/enable` | Enables man-in-the-middle SSL interception |
| `stop_network_capture()` | `/instances/{id}/sslsplit/disable` | Disables network monitoring |
| `download_network_capture()` | `/instances/{id}/networkMonitor.pcap` | Returns PCAP file as bytes |

The PCAP file contains decrypted HTTPS traffic, enabling analysis of encrypted API communications. The `network_capture()` view at [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:621-656]() manages capture state.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_ssh.py:1-210](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:359-403](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:337-380]()

## REST API Endpoints

MobSF exposes the Corellium integration through REST APIs at [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py]() for programmatic access. All endpoints require authentication via `Authorization` or `X-Mobsf-Api-Key` header.

### Instance Management APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/ios/corellium_supported_models` | POST | None | Returns list of supported Corellium device models |
| `/api/v1/ios/corellium_ios_versions` | POST | `model` | Returns supported iOS versions for device model |
| `/api/v1/ios/corellium_create_ios_instance` | POST | `name`, `project_id`, `flavor`, `version` | Creates new jailbroken iOS VM |
| `/api/v1/ios/corellium_start_instance` | POST | `instance_id` | Starts iOS VM instance |
| `/api/v1/ios/corellium_stop_instance` | POST | `instance_id` | Stops iOS VM instance |
| `/api/v1/ios/corellium_unpause_instance` | POST | `instance_id` | Unpauses iOS VM instance |
| `/api/v1/ios/corellium_reboot_instance` | POST | `instance_id` | Reboots iOS VM instance |
| `/api/v1/ios/corellium_destroy_instance` | POST | `instance_id` | Destroys iOS VM instance |
| `/api/v1/ios/corellium_list_apps` | POST | `instance_id` | Lists installed apps with icons |

### Dynamic Analysis APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/ios/dynamic_analysis` | POST | `instance_id`, `bundle_id`, `hash` | Entrypoint for iOS dynamic analysis |
| `/api/v1/ios/setup_environment` | POST | `instance_id`, `hash` | Uploads and installs IPA on instance |
| `/api/v1/ios/dynamic_analyzer` | POST | `instance_id`, `bundle_id` | Performs runtime analysis with Frida |
| `/api/v1/ios/run_app` | POST | `instance_id`, `bundle_id` | Launches application |
| `/api/v1/ios/stop_app` | POST | `instance_id`, `bundle_id` | Terminates application |
| `/api/v1/ios/remove_app` | POST | `instance_id`, `bundle_id` | Uninstalls application |

### Data Collection APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/ios/take_screenshot` | POST | `instance_id`, `save`, `checksum` | Captures and optionally saves screenshot |
| `/api/v1/ios/get_app_container_path` | POST | `bundle_id` | Returns app container directory path |
| `/api/v1/ios/network_capture` | POST | `instance_id`, `state` | Enables/disables network capture (`state='on'/'off'`) |
| `/api/v1/ios/live_pcap_download` | POST | `instance_id` | Downloads network capture PCAP file |
| `/api/v1/ios/ssh_execute` | POST | `instance_id`, `cmd` | Executes command via SSH |
| `/api/v1/ios/download_app_data` | POST | `instance_id`, `bundle_id` | Downloads app data directory |
| `/api/v1/ios/system_logs` | POST | `instance_id` | Retrieves iOS console logs |
| `/api/v1/ios/file_upload` | POST | `instance_id`, file | Uploads file to device |
| `/api/v1/ios/file_download` | POST | `instance_id`, `file` | Downloads file from device |
| `/api/v1/ios/instance_input` | POST | `instance_id`, event params | Sends touch/swipe/text input |

### Frida and Reporting APIs

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/api/v1/frida/ios_instrument` | POST | `instance_id`, `bundle_id`, `hash`, hooks config | Instruments app with Frida |
| `/api/v1/dynamic/ios_report_json` | POST | `instance_id`, `bundle_id` | Generates JSON analysis report |

All APIs return JSON with `status` field (`'ok'` or `'failed'`) and `message` field containing result or error description.

Sources: [mobsf/MobSF/views/api/api_ios_dynamic_analysis.py:1-404](), [mobsf/templates/general/apidocs.html:72-101]()

## Web Interface

The Corellium integration includes a web UI at [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html]() for managing instances and analyzing apps.

### Instance Management UI

The dynamic analysis page displays:

- **Instance Table**: Lists all iOS instances with state (`on`, `off`, `paused`, `creating`, etc.), progress bars for restore operations, and action buttons
- **Action Buttons**: Start, Stop, Unpause, Reboot, Destroy (dynamically enabled based on instance state)
- **Create VM Modal**: Form to create new instances with device model and iOS version dropdowns populated from `get_supported_models()` and `get_supported_os()`
- **Instance Selector**: Dropdown of running instances for dynamic analysis

### Application Management UI

- **Apps in Device Table**: Dynamically populated by `list_apps()` showing installed apps with icons, bundle IDs, and action buttons
- **Apps Available Table**: Shows uploaded IPAs from MobSF database with "Upload & Install" button calling `setup_environment()`
- **View Report Button**: Links to dynamic analysis report if it exists

JavaScript AJAX calls at [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html:225-450]() handle:

- VM lifecycle operations (`start_vm()`, `stop_vm()`, `destroy_vm()`, etc.)
- Loading device models and iOS versions for VM creation
- Listing installed apps on instance selection change
- Installing IPAs with loader overlay during setup

The UI communicates with Django views which wrap the Corellium API classes.

Sources: [mobsf/templates/dynamic_analysis/ios/dynamic_analysis.html:1-463](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:1-796]()

## Error Handling

The Corellium integration implements comprehensive error handling across all API operations:

### API Response Codes

| Code | Constant | Meaning |
|------|----------|---------|
| 200, 204 | `SUCCESS_RESP` | Successful API operation |
| 400, 403, 404, 409 | `ERROR_RESP` | Client error responses |
| Other | - | Network or server errors |

Methods return:
- `OK` (`'ok'` string) for successful operations
- Error message string on failure
- `False` on network/connection errors
- Error dict `{'error': message}` for Agent API errors

### Common Error Scenarios

**Authentication Failures**
- `api_auth()` returns `False` if API key is invalid
- HTTP 401/403 responses indicate permission issues
- Empty `CORELLIUM_API_KEY` setting logged as error

**Instance Operations**
- State-dependent operations (e.g., start when already running) return error message from API response
- Timeout errors after 20 seconds (`TIMEOUT = 20`)
- Network unreachable logged as error

**App Installation**
- Re-sign errors trigger AppSync fallback at [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:441-447]()
- AppSync installation failures return stdout error message
- IPA upload failures return error from `upload_ipa()` response

**Agent Availability**
- `agent_ready()` checks if Corellium Agent is operational
- Returns `False` if agent not responding
- Setup operations wait for agent before proceeding

All API methods include try-except blocks with logging via Python's `logging` module for debugging.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:18-33](), [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:54-84](), [mobsf/DynamicAnalyzer/views/ios/corellium_instance.py:410-459]()

## Troubleshooting

### Common Issues

1. **API Authentication Failures**
   - Verify your API key is correctly configured
   - Ensure the Corellium API domain is accessible from your network

2. **Instance Creation Issues**
   - Check your Corellium account has available resources
   - Verify the selected device model and OS version are supported

3. **Network Connectivity Problems**
   - If using proxies, verify proxy settings in MobSF configuration
   - Check if upstream_proxy is correctly configured

4. **App Installation Failures**
   - Ensure the IPA file is valid and properly signed
   - Check the Corellium agent is running with `agent_ready()`

### Debug Logging

The Corellium integration includes extensive logging that can help diagnose issues:

- All API calls include error logging
- Network failures are captured and reported
- App installation and execution issues are logged with error details

Consult the MobSF logs for detailed error messages when troubleshooting Corellium integration issues.

Sources: [mobsf/DynamicAnalyzer/views/ios/corellium_apis.py:35-643]()

---

