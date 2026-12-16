<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 5 Features and Commands · fetched 2026-11-19 -->

# Features and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/COMMANDS.md](doc/COMMANDS.md)
- [main.py](main.py)
- [src/Osintgram.py](src/Osintgram.py)

</details>



This page provides a comprehensive guide to the command-line features and commands available in Osintgram. Osintgram is an OSINT (Open Source Intelligence) tool designed to collect and analyze data from Instagram profiles through a command-line interface. For information about installation and setup, see [Installation and Setup](#2).

## Overview of Features

Osintgram offers a wide range of features for Instagram reconnaissance, organized into several functional categories:

```mermaid
flowchart TD
    User["User"] --> CLI["Osintgram CLI"]
    
    CLI --> UserInfo["User Information<br>Commands"]
    CLI --> SocialAnalysis["Social Network<br>Analysis Commands"]
    CLI --> MediaAnalysis["Media Analysis<br>Commands"]
    CLI --> UserInteractions["User Interaction<br>Commands"]
    CLI --> LocationData["Location Data<br>Commands"]
    CLI --> ConfigSettings["Configuration<br>Settings"]
    
    UserInfo --> InfoFeatures["- Basic account info<br>- Profile picture"]
    SocialAnalysis --> SocialFeatures["- Followers/Followings<br>- Emails/Phone numbers"]
    MediaAnalysis --> MediaFeatures["- Download photos/stories<br>- Analyze captions/hashtags"]
    UserInteractions --> InteractionFeatures["- Comments analysis<br>- Tagged users"]
    LocationData --> LocationFeatures["- Location extraction<br>- GPS data"]
    ConfigSettings --> ConfigFeatures["- File output<br>- JSON export"]
```

Sources: [main.py:30-80](), [src/Osintgram.py:22-1667]()

## Command Categories

Osintgram's commands are organized into functional categories based on the type of information they retrieve or the actions they perform.

### User Information Commands

These commands provide basic information about the target Instagram account:

| Command | Description |
|---------|-------------|
| `info` | Displays comprehensive profile information including ID, full name, biography, follower count, etc. |
| `propic` | Downloads the target's profile picture in high resolution |

Sources: [src/Osintgram.py:510-586](), [src/Osintgram.py:917-944]()

### Social Network Analysis Commands

These commands allow analysis of the target's social connections:

| Command | Description |
|---------|-------------|
| `followers` | Lists users who follow the target |
| `followings` | Lists users whom the target follows |
| `fwersemail` | Extracts email addresses of the target's followers |
| `fwingsemail` | Extracts email addresses of users the target follows |
| `fwersnumber` | Extracts phone numbers of the target's followers |
| `fwingsnumber` | Extracts phone numbers of users the target follows |

Sources: [src/Osintgram.py:314-443](), [src/Osintgram.py:1173-1596]()

### Media Analysis Commands

These commands retrieve and analyze the target's media content:

| Command | Description |
|---------|-------------|
| `photos` | Downloads photos from the target's profile |
| `stories` | Downloads the target's Instagram stories |
| `captions` | Extracts photo captions from the target's posts |
| `hashtags` | Lists hashtags used by the target |
| `mediatype` | Analyzes media types (photos vs. videos) posted by the target |
| `photodes` | Gets descriptions of target's photos |

Sources: [src/Osintgram.py:181-236](), [src/Osintgram.py:445-508](), [src/Osintgram.py:623-669](), [src/Osintgram.py:797-845](), [src/Osintgram.py:847-915](), [src/Osintgram.py:946-973]()

### User Interaction Commands

These commands analyze interactions between the target and other users:

| Command | Description |
|---------|-------------|
| `wcommented` | Lists users who commented on the target's posts |
| `wtagged` | Lists users who tagged the target in their posts |
| `tagged` | Lists users tagged by the target in their posts |
| `comments` | Shows the total number of comments on the target's posts |
| `commentdata` | Gets comprehensive data about comments on target's posts |
| `likes` | Shows the total number of likes on the target's posts |

Sources: [src/Osintgram.py:239-271](), [src/Osintgram.py:272-312](), [src/Osintgram.py:590-621](), [src/Osintgram.py:671-727](), [src/Osintgram.py:729-795](), [src/Osintgram.py:975-1046](), [src/Osintgram.py:1598-1656]()

### Location Data Commands

These commands extract location information from the target's posts:

| Command | Description |
|---------|-------------|
| `addrs` | Extracts location data (GPS coordinates and addresses) from the target's posts |

Sources: [src/Osintgram.py:114-179]()

### Configuration Commands

These commands control the tool's behavior and output preferences:

| Command | Description |
|---------|-------------|
| `FILE=y/n` | Enables/disables saving results to text files |
| `JSON=y/n` | Enables/disables exporting results to JSON files |
| `target` | Changes the current target Instagram account |
| `cache` | Clears the tool's cache and cookies |
| `list` or `help` | Displays a list of available commands |
| `exit` or `quit` | Exits the application |

Sources: [main.py:19-27](), [main.py:125-153](), [src/Osintgram.py:108-112](), [src/Osintgram.py:1074-1096](), [src/Osintgram.py:1658-1666]()

## Command Execution Flow

When you execute a command in Osintgram, it follows this general workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main.py (CLI)"
    participant OG as "Osintgram Class"
    participant Instagram as "Instagram API"
    participant Output as "Output System"
    
    User->>CLI: Enters command
    CLI->>OG: Calls corresponding method
    OG->>Instagram: Makes API request(s)
    Instagram-->>OG: Returns data
    OG->>OG: Processes data
    
    alt Output to console
        OG->>Output: Formats for console display
        Output-->>User: Displays results
    end
    
    alt FILE=y enabled
        OG->>Output: Creates TXT file
        Output-->>User: Saves to output directory
    end
    
    alt JSON=y enabled
        OG->>Output: Creates JSON file
        Output-->>User: Saves to output directory
    end
```

Sources: [main.py:168-201](), [src/Osintgram.py:22-113]()

## Detailed Command Usage

### User Information Commands

#### `info`

Retrieves and displays comprehensive information about the target Instagram account. This includes:
- User ID
- Full name
- Biography
- Follower count
- Following count
- Business account status
- Verification status
- Contact information (email, phone number)
- Profile picture URL
- Location information (if available)

The information is displayed in the console and can be saved to a file or exported as JSON based on your configuration settings.

```
Run a command: info
[ID] 12345678
[FULL NAME] John Doe
[BIOGRAPHY] This is my biography
[FOLLOWED] 1000
[FOLLOW] 500
[BUSINESS ACCOUNT] False
[VERIFIED ACCOUNT] False
[HD PROFILE PIC] https://instagram.com/profile_pic.jpg
```

Sources: [src/Osintgram.py:510-586]()

#### `propic`

Downloads the target's profile picture in high resolution to the output directory. The file is saved as `<target_username>_propic.jpg`.

```
Run a command: propic
Target propic saved in output folder
```

Sources: [src/Osintgram.py:917-944]()

### Social Network Analysis Commands

#### `followers`

Retrieves a list of the target's followers, including their user ID, username, and full name. The results are displayed in a table format.

```
Run a command: followers
Searching for target followers...
Catched 100 followers

+----------+------------+------------+
| ID       | Username   | Full Name  |
+----------+------------+------------+
| 12345678 | user1      | User One   |
| 23456789 | user2      | User Two   |
+----------+------------+------------+
```

Sources: [src/Osintgram.py:314-378]()

#### `followings`

Retrieves a list of accounts the target is following, including their user ID, username, and full name. The results are displayed in a table format.

```
Run a command: followings
Searching for target followings...
Catched 100 followings

+----------+------------+------------+
| ID       | Username   | Full Name  |
+----------+------------+------------+
| 12345678 | user1      | User One   |
| 23456789 | user2      | User Two   |
+----------+------------+------------+
```

Sources: [src/Osintgram.py:380-443]()

#### `fwersemail` and `fwingsemail`

These commands extract email addresses from the target's followers (`fwersemail`) or accounts the target follows (`fwingsemail`). You can choose to retrieve all email addresses or specify a specific number.

```
Run a command: fwersemail
Searching for emails of target followers... this can take a few minutes
Do you want to get all emails? y/n: y

+----------+------------+------------+-------------------+
| ID       | Username   | Full Name  | Email             |
+----------+------------+------------+-------------------+
| 12345678 | user1      | User One   | user1@example.com |
| 23456789 | user2      | User Two   | user2@example.com |
+----------+------------+------------+-------------------+
```

Sources: [src/Osintgram.py:1173-1277](), [src/Osintgram.py:1279-1383]()

#### `fwersnumber` and `fwingsnumber`

These commands extract phone numbers from the target's followers (`fwersnumber`) or accounts the target follows (`fwingsnumber`). You can choose to retrieve all phone numbers or specify a specific number.

```
Run a command: fwingsnumber
Searching for phone numbers of users followed by target... this can take a few minutes
Do you want to get all phone numbers? y/n: n
How many phone numbers do you want to get? 5

+----------+------------+------------+---------------+
| ID       | Username   | Full Name  | Phone         |
+----------+------------+------------+---------------+
| 12345678 | user1      | User One   | +1234567890   |
| 23456789 | user2      | User Two   | +2345678901   |
+----------+------------+------------+---------------+
```

Sources: [src/Osintgram.py:1385-1489](), [src/Osintgram.py:1491-1596]()

### Media Analysis Commands

#### `photos`

Downloads the target's photos to the output directory. You can choose to download all photos or specify a number of the most recent ones.

```
Run a command: photos
How many photos you want to download (default all): 10
Downloaded 10 photos
Woohoo! We downloaded 10 photos (saved in output folder)
```

Sources: [src/Osintgram.py:847-915]()

#### `stories`

Downloads the target's current Instagram stories to the output directory. Both photos and videos are downloaded.

```
Run a command: stories
Searching for target stories...
3 target stories saved in output folder
```

Sources: [src/Osintgram.py:946-973]()

#### `captions`

Extracts and displays all captions used by the target in their posts.

```
Run a command: captions
Searching for target captions...
Found 50
Woohoo! We found 50 captions

This is my first post!
Enjoying a day at the beach #summer
...
```

Sources: [src/Osintgram.py:181-236]()

#### `hashtags`

Retrieves all hashtags used by the target in their posts and presents them in order of frequency.

```
Run a command: hashtags
Searching for target hashtags...
10. #instagram
8. #photo
5. #love
...
```

Sources: [src/Osintgram.py:445-508]()

#### `mediatype`

Analyzes the types of media (photos vs. videos) posted by the target and shows the count of each.

```
Run a command: mediatype
Searching for target captions...
Checked 100 posts
Woohoo! We found 80 photos and 20 video posted by target
```

Sources: [src/Osintgram.py:623-669]()

#### `photodes`

Retrieves descriptions of the target's photos as provided by Instagram's accessibility features.

```
Run a command: photodes
Woohoo! We found 20 descriptions

+-------+--------------------------------------+
| Photo | Description                          |
+-------+--------------------------------------+
| 1     | Image may contain: person, smiling   |
| 2     | Image may contain: beach, ocean      |
+-------+--------------------------------------+
```

Sources: [src/Osintgram.py:797-845]()

### User Interaction Commands

#### `wcommented`

Identifies users who have commented on the target's posts and sorts them by comment frequency.

```
Run a command: wcommented
Searching for users who commented...

+----------+----------+------------+------------+
| Comments | ID       | Username   | Full Name  |
+----------+----------+------------+------------+
| 15       | 12345678 | user1      | User One   |
| 10       | 23456789 | user2      | User Two   |
+----------+----------+------------+------------+
```

Sources: [src/Osintgram.py:671-727]()

#### `wtagged`

Lists users who have tagged the target in their posts, sorted by frequency.

```
Run a command: wtagged
Searching for users who tagged target...
Woohoo! We found 10 photos

+-------+----------+------------+------------+
| Photos | ID       | Username   | Full Name  |
+-------+----------+------------+------------+
| 5     | 12345678 | user1      | User One   |
| 3     | 23456789 | user2      | User Two   |
+-------+----------+------------+------------+
```

Sources: [src/Osintgram.py:729-795]()

#### `tagged`

Retrieves a list of users who have been tagged by the target in their posts.

```
Run a command: tagged
Searching for users tagged by target...
Woohoo! We found 15 (25) users

+-------+------------+------------+----------+
| Posts | Full Name  | Username   | ID       |
+-------+------------+------------+----------+
| 5     | User One   | user1      | 12345678 |
| 3     | User Two   | user2      | 23456789 |
+-------+------------+------------+----------+
```

Sources: [src/Osintgram.py:975-1046]()

#### `comments`

Shows the total number of comments received on all of the target's posts.

```
Run a command: comments
Searching for target total comments...
500 comments in 100 posts
```

Sources: [src/Osintgram.py:239-271]()

#### `commentdata`

Retrieves detailed information about all comments on the target's posts, including the comment text, the commenter's username, and the post ID.

```
Run a command: commentdata
Retrieving all comments, this may take a moment...

+----------+----------+------------+------------------+
| POST ID  | ID       | Username   | Comment          |
+----------+----------+------------+------------------+
| 12345678 | 98765432 | user1      | Great photo!     |
| 12345678 | 87654321 | user2      | Love it!         |
+----------+----------+------------+------------------+
```

Sources: [src/Osintgram.py:272-312]()

#### `likes`

Shows the total number of likes received on all of the target's posts.

```
Run a command: likes
Searching for target total likes...
1500 likes in 100 posts
```

Sources: [src/Osintgram.py:590-621]()

### Location Data Commands

#### `addrs`

Extracts location data from the target's posts, including GPS coordinates and addresses, along with the timestamp of each post.

```
Run a command: addrs
Searching for target localizations...
Woohoo! We found 10 addresses

+------+----------------------------------------+---------------------+
| Post | Address                                | time                |
+------+----------------------------------------+---------------------+
| 1    | 123 Main St, New York, NY 10001, USA   | 2023-01-15 12:30:45 |
| 2    | 456 Park Ave, Los Angeles, CA 90001    | 2023-01-10 09:15:30 |
+------+----------------------------------------+---------------------+
```

Sources: [src/Osintgram.py:114-179]()

### Configuration Commands

#### `FILE=y/n`

Controls whether command output is saved to text files in the output directory. With `FILE=y`, all command results are saved to files named `<target_username>_<command>.txt`.

```
Run a command: FILE=y
Write to file: enabled
```

Sources: [src/Osintgram.py:1074-1084]()

#### `JSON=y/n`

Controls whether command output is exported to JSON files in the output directory. With `JSON=y`, all command results are exported to files named `<target_username>_<command>.json`.

```
Run a command: JSON=y
Export to JSON: enabled
```

Sources: [src/Osintgram.py:1086-1096]()

#### `target`

Changes the current target Instagram account.

```
Run a command: target
Insert new target username: new_target
```

Sources: [src/Osintgram.py:108-112]()

#### `cache`

Clears the tool's cache and cookies.

```
Run a command: cache
Cache Cleared.
```

Sources: [src/Osintgram.py:1658-1666]()

## Output System Architecture

Osintgram provides multiple ways to review and store the retrieved data:

```mermaid
flowchart TD
    Command["Command Execution"] --> Processing["Data Processing"]
    Processing --> OutputFormats["Output Formats"]
    
    OutputFormats --> Console["Console Display<br>Default for all commands"]
    OutputFormats --> TextFile["Text Files<br>Enabled with FILE=y"]
    OutputFormats --> JSONFile["JSON Files<br>Enabled with JSON=y"]
    OutputFormats --> MediaDownload["Media Downloads<br>photos, stories, propic"]
    
    Console --> PrettyTable["PrettyTable<br>Formatted tables"]
    Console --> ColoredOutput["Colored Output<br>Enhanced readability"]
    
    TextFile --> OutputDir["Output Directory<br>/output/<target>/"]
    JSONFile --> OutputDir
    MediaDownload --> OutputDir
    
    subgraph "Output Configuration"
    FILE["FILE=y/n command"]
    JSON["JSON=y/n command"]
    end
    
    FILE --> TextFile
    JSON --> JSONFile
```

Sources: [src/Osintgram.py:32-35](), [src/Osintgram.py:1074-1096]()

## Private Profile Handling

Many commands will not work if the target account is private and you are not following them. Osintgram detects this situation and provides an option to send a follow request:

```
Impossible to execute command: user has private profile
Do you want send a follow request? [Y/N]:
```

If you select 'Y', a follow request will be sent to the target. The command can be executed after the target accepts the follow request.

Sources: [src/Osintgram.py:1162-1171]()

## Command Line Arguments

In addition to the interactive shell, Osintgram supports several command-line arguments for more flexible usage:

| Argument | Description |
|----------|-------------|
| `id` | Target Instagram username (required) |
| `-C`, `--cookies` | Clear previous cookies |
| `-j`, `--json` | Save command output as JSON files |
| `-f`, `--file` | Save output to text files |
| `-c`, `--command` | Run in single command mode and execute the provided command |
| `-o`, `--output` | Specify the directory where to store photos and other outputs |

Example usage:
```
python3 main.py username -f -j -c info
```
This command will retrieve information about the user "username", save the output to both text and JSON files, and then exit.

Sources: [main.py:108-121]()

## Command Reference Table

Below is a comprehensive reference table of all available commands in Osintgram:

| Command | Category | Description | Private Profile Compatible |
|---------|----------|-------------|---------------------------|
| `info` | User Information | Get target profile information | Yes |
| `propic` | User Information | Download target profile picture | Yes |
| `followers` | Social Network | Get target followers | No |
| `followings` | Social Network | Get users followed by target | No |
| `fwersemail` | Social Network | Get email of target followers | No |
| `fwingsemail` | Social Network | Get email of users followed by target | No |
| `fwersnumber` | Social Network | Get phone number of target followers | No |
| `fwingsnumber` | Social Network | Get phone number of users followed by target | No |
| `photos` | Media | Download target's photos | No |
| `stories` | Media | Download target's stories | No |
| `captions` | Media | Get target's photo captions | No |
| `hashtags` | Media | Get hashtags used by target | No |
| `mediatype` | Media | Get target's posts type (photo or video) | No |
| `photodes` | Media | Get target's photos descriptions | No |
| `wcommented` | User Interaction | Get users who commented on target's photos | No |
| `wtagged` | User Interaction | Get users who tagged target | No |
| `tagged` | User Interaction | Get users tagged by target | No |
| `comments` | User Interaction | Get total comments on target's posts | No |
| `commentdata` | User Interaction | Get detailed comment data | No |
| `likes` | User Interaction | Get total likes on target's posts | No |
| `addrs` | Location | Get addresses from target's posts | No |
| `FILE=y/n` | Configuration | Enable/disable saving to text files | Yes |
| `JSON=y/n` | Configuration | Enable/disable exporting to JSON | Yes |
| `target` | Configuration | Change target Instagram account | Yes |
| `cache` | Configuration | Clear the tool's cache | Yes |
| `list`/`help` | Configuration | Show available commands | Yes |
| `exit`/`quit` | Configuration | Exit the application | Yes |

Sources: [main.py:125-153](), [doc/COMMANDS.md:1-127]()

---

