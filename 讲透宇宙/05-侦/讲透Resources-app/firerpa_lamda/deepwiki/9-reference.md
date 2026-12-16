<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 9 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/client.py](lamda/client.py)
- [lamda/const.py](lamda/const.py)
- [properties.local.example](properties.local.example)

</details>



This page provides a comprehensive reference for constants, configuration options, and key data types used in the LAMDA framework. It serves as a technical reference for developers working with LAMDA, listing important values, options, and their meanings.

For information about the LAMDA client API, see [Client API](#3.1). For information about specific components like UI Automation or Network Features, see [Core Components](#3).

## Configuration Options

LAMDA supports extensive configuration through a `properties.local` file on the device. This section documents the available configuration options.

### Server Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `port` | Integer | 65000 | The port on which LAMDA server listens |
| `brandname` | String | FIRERPA | Brand name displayed on remote desktop (max 10 chars) |
| `cert` | Base64 String | - | Base64-encoded certificate for securing connections |
| `ssl-web-credential` | String | - | Remote desktop login password (6-32 chars) |
| `disable-client-api` | Boolean | false | Disable Python client API if set to true |
| `enhanced-stealth-mode` | Boolean | false | Enhanced protection from detection |
| `touch.backend` | String | - | Set to "system" to fix touch issues on remote desktop |
| `intercept-intent` | Boolean | false | Enable or disable intent interception |
| `logfile` | String | - | Path to log file location |
| `allow_origin` | String | - | Cross-origin resource sharing header value |

Sources: [properties.local.example:14-61]()

### Network Configuration

#### OpenVPN Configuration

| Option | Type | Description |
|--------|------|-------------|
| `openvpn.proto` | String | Protocol type (udp/tcp) |
| `openvpn.cipher` | String | Encryption cipher |
| `openvpn.host` | String | VPN server host address |
| `openvpn.port` | Integer | VPN server port |
| `openvpn.ca` | Base64 String | CA certificate |
| `openvpn.cert` | Base64 String | Client certificate |
| `openvpn.key` | Base64 String | Client key |
| `openvpn.tls_encryption` | String | TLS encryption mode |
| `openvpn.tls_key_direction` | String | TLS key direction |
| `openvpn.tls_key` | String | TLS key |
| `openvpn.global` | Boolean | Whether to enable global VPN |
| `openvpn.enable` | Boolean | Whether to enable OpenVPN service |

Sources: [properties.local.example:62-80]()

#### Proxy Configuration

| Option | Type | Description |
|--------|------|-------------|
| `gproxy.enable` | Boolean | Whether to enable the proxy service |
| `gproxy.type` | String | Proxy type (http-connect/socks5) |
| `gproxy.host` | String | Proxy server address |
| `gproxy.port` | Integer | Proxy server port |
| `gproxy.login` | String | Proxy authentication username |
| `gproxy.password` | String | Proxy authentication password |

Sources: [properties.local.example:82-97]()

#### Bridge Proxy Service

| Option | Type | Description |
|--------|------|-------------|
| `tunnel2.enable` | Boolean | Whether to enable bridge proxy service |
| `tunnel2.login` | String | Username for bridge proxy authentication |
| `tunnel2.password` | String | Password for bridge proxy authentication |
| `tunnel2.iface` | String | Outbound interface (rmnet/wlan) |

Sources: [properties.local.example:139-151]()

### Service Configuration

#### Scheduled Tasks

| Option | Type | Description |
|--------|------|-------------|
| `cron.enable` | Boolean | Whether to enable crontab service |

Sources: [properties.local.example:99-102]()

#### SSH Service

| Option | Type | Description |
|--------|------|-------------|
| `sshd.enable` | Boolean | Whether to enable SSH service |

Sources: [properties.local.example:104-107]()

#### Port Forwarding

| Option | Type | Description |
|--------|------|-------------|
| `fwd.enable` | Boolean | Whether to enable port forwarding |
| `fwd.rport` | Integer | Port to forward (0 = random) |
| `fwd.host` | String | FRP server address |
| `fwd.port` | Integer | FRP server port |
| `fwd.protocol` | String | FRP protocol |
| `fwd.token` | String | FRP authentication token |

Sources: [properties.local.example:109-122]()

#### ADB Service

| Option | Type | Description |
|--------|------|-------------|
| `adb.enable` | Boolean | Whether to enable ADB service |
| `adb.directory` | String | Default working directory for built-in ADB |
| `adb.privileged` | Boolean | Whether ADB has root privileges |

Sources: [properties.local.example:124-137]()

#### mDNS Broadcast

| Option | Type | Description |
|--------|------|-------------|
| `mdns.enable` | Boolean | Whether to enable mDNS broadcast |
| `mdns.meta` | Boolean | Whether to add TXT metadata for mDNS |
| `mdns.name` | String | Broadcast domain name |
| `mdns.service` | String | Broadcast service name |

Sources: [properties.local.example:153-164]()

## Constants Reference

### System Configuration Diagram

```mermaid
graph TD
    subgraph "Configuration Categories"
        Server["Server Configuration"]
        Network["Network Configuration"]
        Services["Service Configuration"]
    end

    subgraph "Network Configuration"
        OpenVPN["OpenVPN Settings"]
        Proxy["Proxy Settings"]
        Bridge["Bridge Proxy"]
    end

    subgraph "Service Configuration"
        ADB["ADB Service"]
        SSH["SSH Service"]
        Port["Port Forwarding"]
        MDNS["mDNS Broadcast"]
        Cron["Scheduled Tasks"]
    end

    Server --> |"port, cert, etc."| ConfigFile["properties.local"]
    Network --> |"Connection Settings"| ConfigFile
    Services --> |"Service Enablement"| ConfigFile
    
    OpenVPN --> Network
    Proxy --> Network
    Bridge --> Network
    
    ADB --> Services
    SSH --> Services
    Port --> Services
    MDNS --> Services
    Cron --> Services
```

Sources: [properties.local.example]()

### Android Permissions

LAMDA provides constants for Android permissions that can be used when working with applications.

```mermaid
classDiagram
    class "Android Permissions" {
        PERMISSION_READ_SMS
        PERMISSION_READ_CALENDAR
        PERMISSION_CAMERA
        PERMISSION_RECORD_AUDIO
        PERMISSION_ACCESS_FINE_LOCATION
        PERMISSION_READ_CONTACTS
        PERMISSION_WRITE_EXTERNAL_STORAGE
        ... 
    }
    
    class "Permission Categories" {
        Storage
        Location
        Camera
        Microphone
        Contacts
        Calendar
        Phone
        SMS
    }
    
    "Android Permissions" --> "Permission Categories" : grouped by

    class "ApplicationOpStub" {
        grant(permission, mode)
        revoke(permission)
        is_permission_granted(permission)
    }
    
    "ApplicationOpStub" --> "Android Permissions" : uses
```

Here are the Android permission constants defined in LAMDA:

| Permission Constant | Value |
|---------------------|-------|
| `PERMISSION_READ_SMS` | android.permission.READ_SMS |
| `PERMISSION_READ_CALENDAR` | android.permission.READ_CALENDAR |
| `PERMISSION_READ_CALL_LOG` | android.permission.READ_CALL_LOG |
| `PERMISSION_ACCESS_FINE_LOCATION` | android.permission.ACCESS_FINE_LOCATION |
| `PERMISSION_CAMERA` | android.permission.CAMERA |
| `PERMISSION_RECORD_AUDIO` | android.permission.RECORD_AUDIO |
| `PERMISSION_READ_CONTACTS` | android.permission.READ_CONTACTS |
| `PERMISSION_WRITE_EXTERNAL_STORAGE` | android.permission.WRITE_EXTERNAL_STORAGE |

Sources: [lamda/const.py:6-36]()

### Activity Flags

Activity flags control how Android activities are started. LAMDA provides constants for these flags:

| Flag Constant | Value (Hex) |
|---------------|-------------|
| `FLAG_ACTIVITY_NEW_TASK` | 0x10000000 |
| `FLAG_ACTIVITY_CLEAR_TOP` | 0x04000000 |
| `FLAG_ACTIVITY_SINGLE_TOP` | 0x20000000 |
| `FLAG_ACTIVITY_CLEAR_TASK` | 0x00008000 |
| `FLAG_ACTIVITY_NO_HISTORY` | 0x40000000 |
| `FLAG_ACTIVITY_NO_ANIMATION` | 0x00010000 |
| `FLAG_ACTIVITY_REORDER_TO_FRONT` | 0x00020000 |

Sources: [lamda/const.py:38-62]()

## Client API Constants and Types

LAMDA provides a rich API for interacting with Android devices. These constants and types are used throughout the client API.

### Core Enumeration Types

```mermaid
graph TD
    subgraph "Core Enum Types"
        Corner["Corner"]
        Direction["Direction"]
        GproxyType["GproxyType"]
        GrantType["GrantType"]
        Group["Group"]
        OcrEngine["OcrEngine"]
        Key["Key/Keys"]
        KeyCode["KeyCode/KeyCodes"]
        MetaKeyCode["MetaKeyCode/MetaKeyCodes"]
        OpenVPNAuth["OpenVPNAuth"]
        OpenVPNEncryption["OpenVPNEncryption"]
        OpenVPNKeyDirection["OpenVPNKeyDirection"]
        OpenVPNCipher["OpenVPNCipher"]
        OpenVPNProto["OpenVPNProto"]
        ToastDuration["ToastDuration"]
        Orientation["Orientation"]
    end

    subgraph "Profile Types"
        OpenVPNProfile["OpenVPNProfile"]
        GproxyProfile["GproxyProfile"]
    end

    subgraph "UI Interaction Types"
        TouchMove["TouchMove"]
        TouchWait["TouchWait"]
        TouchDown["TouchDown"]
        TouchUp["TouchUp"]
        TouchSequence["TouchSequence"]
        TouchAction["TouchAction"]
    end

    subgraph "UI Selection Types"
        Selector["Selector"]
        Bound["Bound"]
        Point["Point"]
    end

    TouchMove --> TouchAction
    TouchWait --> TouchAction
    TouchDown --> TouchAction
    TouchUp --> TouchAction
    TouchAction --> TouchSequence
    
    Bound --> Point : contains
    Selector --> Bound : has
```

Sources: [lamda/client.py:198-236]()

### Type Descriptions

#### Core Types

| Type | Description |
|------|-------------|
| `Corner` | Specifies corners of UI elements (e.g., COR_CENTER, COR_TOP_LEFT) |
| `Direction` | Direction for swipe operations (e.g., DIR_UP, DIR_DOWN) |
| `GproxyType` | Type of global proxy (e.g., GPROXY_HTTP, GPROXY_SOCKS5) |
| `GrantType` | Permission grant types (e.g., GRANT_ALLOW, GRANT_DENY) |
| `Group` | System settings groups (e.g., GROUP_SYSTEM, GROUP_GLOBAL) |
| `Key` | Physical hardware keys (e.g., KEY_HOME, KEY_BACK) |
| `KeyCode` | Virtual key codes (e.g., KEYCODE_ENTER, KEYCODE_BACK) |
| `MetaKeyCode` | Meta keys for key combinations (e.g., META_SHIFT_LEFT_ON) |
| `ToastDuration` | Duration for toast messages (e.g., TD_SHORT, TD_LONG) |
| `Orientation` | Screen orientation (e.g., ORIEN_LANDSCAPE, ORIEN_PORTRAIT) |

Sources: [lamda/client.py:198-221]()

#### Network Types

| Type | Description |
|------|-------------|
| `OpenVPNAuth` | Authentication modes for OpenVPN |
| `OpenVPNEncryption` | Encryption modes for OpenVPN |
| `OpenVPNKeyDirection` | Key directions for OpenVPN TLS |
| `OpenVPNCipher` | Cipher types for OpenVPN |
| `OpenVPNProto` | Transport protocols for OpenVPN |
| `OpenVPNProfile` | Configuration for OpenVPN connection |
| `GproxyProfile` | Configuration for global proxy |

Sources: [lamda/client.py:215-225]()

#### UI Interaction Types

| Type | Description |
|------|-------------|
| `TouchMove` | Represents move gesture in touch sequence |
| `TouchWait` | Represents pause in touch sequence |
| `TouchDown` | Represents finger down in touch sequence |
| `TouchUp` | Represents finger up in touch sequence |
| `TouchAction` | Container for different touch actions |
| `TouchSequence` | Complete sequence of touch actions |
| `TouchBuilder` | Helper for building touch sequences |
| `Point` | X,Y coordinates on screen |
| `Bound` | Rectangle bounds with top, left, bottom, right |
| `Selector` | Selects UI elements by various criteria |

Sources: [lamda/client.py:227-296]()

### Service and Operation Stubs

```mermaid
graph LR
    subgraph "Device Class"
        device["Device"]
    end

    subgraph "Service Stubs"
        ui["UiAutomatorStub"]
        app["ApplicationStub"]
        file["FileStub"]
        util["UtilStub"]
        debug["DebugStub"]
        proxy["ProxyStub"]
        shell["ShellStub"]
        status["StatusStub"]
        settings["SettingsStub"]
        policy["SelinuxPolicyStub"]
        lock["LockStub"]
        wifi["WifiStub"]
        storage["StorageStub"]
    end

    subgraph "Operation Stubs"
        uiObj["ObjectUiAutomatorOpStub"]
        appObj["ApplicationOpStub"]
        storageObj["StorageOpStub"]
    end

    device --> ui
    device --> app
    device --> file
    device --> util
    device --> debug
    device --> proxy
    device --> shell
    device --> status
    device --> settings
    device --> policy
    device --> lock
    device --> wifi
    device --> storage
    
    ui --> uiObj : creates
    app --> appObj : creates
    storage --> storageObj : creates
```

Sources: [lamda/client.py:412-1910]()

## RPC Interface Types

The LAMDA system uses gRPC for client-server communication. Here are the key RPC services and their corresponding client stubs:

| Service Stub | Description |
|--------------|-------------|
| `UiAutomatorStub` | UI automation operations |
| `ApplicationStub` | Application management |
| `FileStub` | File operations |
| `UtilStub` | Utility operations |
| `DebugStub` | Debugging features |
| `ProxyStub` | Network proxy management |
| `ShellStub` | Shell command execution |
| `StatusStub` | System status information |
| `SettingsStub` | System settings management |
| `SelinuxPolicyStub` | SELinux policy management |
| `LockStub` | Device locking mechanisms |
| `WifiStub` | WiFi configuration |
| `StorageStub` | Storage operations |

Sources: [lamda/client.py:780-1438]()

## Selector Reference

The `Selector` type is a key mechanism for identifying UI elements in LAMDA. It supports the following attributes:

| Attribute | Description |
|-----------|-------------|
| `text` | Element text |
| `resourceId` | Element resource ID |
| `description` | Element content description |
| `packageName` | Element package name |
| `className` | Element class name |
| `textContains` | Element text contains substring |
| `descriptionContains` | Element description contains substring |
| `textStartsWith` | Element text starts with substring |
| `descriptionStartsWith` | Element description starts with substring |
| `textMatches` | Element text matches regex |
| `descriptionMatches` | Element description matches regex |
| `resourceIdMatches` | Element resource ID matches regex |
| `packageNameMatches` | Element package name matches regex |
| `classNameMatches` | Element class name matches regex |
| `checkable` | Element is checkable |
| `clickable` | Element is clickable |
| `focusable` | Element is focusable |
| `scrollable` | Element is scrollable |
| `longClickable` | Element is long-clickable |
| `enabled` | Element is enabled |
| `checked` | Element is checked |
| `focused` | Element is focused |
| `selected` | Element is selected |
| `index` | Element index |
| `instance` | Element instance number |

Sources: [lamda/client.py:517-566]()

## Touch Interaction Reference

For recording and replaying touch interactions, LAMDA provides the `TouchSequence` and related types. Here's how they relate:

```mermaid
graph TD
    subgraph "Touch Sequence Components"
        TouchSequence["TouchSequence"]
        TouchAction["TouchAction"]
        TouchDown["TouchDown"]
        TouchUp["TouchUp"]
        TouchMove["TouchMove"]
        TouchWait["TouchWait"]
    end

    subgraph "Touch Sequence Methods"
        appendAction["appendAction"]
        appendDown["appendDown"]
        appendMove["appendMove"]
        appendWait["appendWait"]
        appendUp["appendUp"]
        save["save"]
        load["load"]
    end

    subgraph "Touch Builder"
        TouchBuilder["TouchBuilder"]
        down["down"]
        move["move"]
        up["up"]
        wait["wait"]
        build["build"]
    end

    TouchSequence --> appendAction
    TouchSequence --> appendDown
    TouchSequence --> appendMove
    TouchSequence --> appendWait
    TouchSequence --> appendUp
    TouchSequence --> save
    TouchSequence --> load
    
    TouchAction --> TouchDown
    TouchAction --> TouchUp
    TouchAction --> TouchMove
    TouchAction --> TouchWait
    
    TouchSequence --> TouchAction : contains
    
    TouchBuilder --> down
    TouchBuilder --> move
    TouchBuilder --> up
    TouchBuilder --> wait
    TouchBuilder --> build : creates TouchSequence
```

Sources: [lamda/client.py:227-353]()

## Cryptography Support

LAMDA provides cryptography support for sensitive operations:

| Class | Description |
|-------|-------------|
| `BaseCryptor` | Base class for cryptographic operations |
| `FernetCryptor` | Implementation using Fernet symmetric encryption |

Sources: [lamda/client.py:306-326]()

## Runtime Permission Constants

LAMDA defines constants for Android runtime permissions to be used with application permission management:

| Group | Examples |
|-------|----------|
| **Location** | `PERMISSION_ACCESS_FINE_LOCATION`, `PERMISSION_ACCESS_COARSE_LOCATION` |
| **Storage** | `PERMISSION_READ_EXTERNAL_STORAGE`, `PERMISSION_WRITE_EXTERNAL_STORAGE` |
| **Camera/Media** | `PERMISSION_CAMERA`, `PERMISSION_RECORD_AUDIO` |
| **Contacts** | `PERMISSION_READ_CONTACTS`, `PERMISSION_WRITE_CONTACTS` |
| **Phone** | `PERMISSION_CALL_PHONE`, `PERMISSION_READ_PHONE_STATE` |
| **SMS** | `PERMISSION_READ_SMS`, `PERMISSION_SEND_SMS` |
| **Calendar** | `PERMISSION_READ_CALENDAR`, `PERMISSION_WRITE_CALENDAR` |
| **Sensors** | `PERMISSION_BODY_SENSORS`, `PERMISSION_ACTIVITY_RECOGNITION` |

Sources: [lamda/const.py:6-36]()

## Activity Flag Constants

Constants for controlling Android activity launching behavior:

| Category | Examples |
|----------|----------|
| **Task Management** | `FLAG_ACTIVITY_NEW_TASK`, `FLAG_ACTIVITY_CLEAR_TASK` |
| **History Control** | `FLAG_ACTIVITY_NO_HISTORY`, `FLAG_ACTIVITY_CLEAR_TOP` |
| **Visual Effects** | `FLAG_ACTIVITY_NO_ANIMATION` |
| **Navigation** | `FLAG_ACTIVITY_REORDER_TO_FRONT`, `FLAG_ACTIVITY_SINGLE_TOP` |

Sources: [lamda/const.py:38-62]()

## Extension Points

LAMDA provides extension points for custom functionality:

| Extension Type | Description |
|----------------|-------------|
| `CustomOcrBackend` | Interface for custom OCR implementations |
| `BaseCryptor` | Interface for custom cryptography implementations |

Sources: [lamda/client.py:299-310]()

## Client Interceptors

LAMDA uses interceptors to modify client-server communication behavior:

| Interceptor | Purpose |
|-------------|---------|
| `ClientLoggingInterceptor` | Logs RPC calls and parameters |
| `ClientSessionMetadataInterceptor` | Adds session metadata to RPC calls |
| `GrpcRemoteExceptionInterceptor` | Converts remote exceptions to local ones |

Sources: [lamda/client.py:356-408]()