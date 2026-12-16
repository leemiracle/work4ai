<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/rhasspy · page 8 Tutorials · fetched 2026-11-25 -->

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/about.md](docs/about.md)
- [docs/hardware.md](docs/hardware.md)
- [docs/img/multiple-instances/udpmultisink.png](docs/img/multiple-instances/udpmultisink.png)
- [docs/img/multiple-instances/udpmultisink.svg](docs/img/multiple-instances/udpmultisink.svg)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [docs/reference.md](docs/reference.md)
- [docs/speech-to-text.md](docs/speech-to-text.md)
- [docs/text-to-speech.md](docs/text-to-speech.md)
- [docs/training.md](docs/training.md)
- [docs/tutorials.md](docs/tutorials.md)
- [requirements.txt](requirements.txt)

</details>



This page provides practical, hands-on tutorials for setting up and using Rhasspy voice assistant in various configurations. From basic setup for beginners to advanced multi-device deployments, these tutorials will help you get the most out of your offline voice assistant.

For information about installation methods, see [Installation](#3). For details about the individual components that make up Rhasspy, see [Core Components](#4).

## Getting Started Guide

This guide will help you set up Rhasspy immediately after installation. It assumes you have already installed Rhasspy using one of the supported installation methods.

### Initial Service Setup

When you first start Rhasspy and visit the web interface, you'll see the Test Page with a service bar. By default, Rhasspy does not start any services automatically.

**Rhasspy Voice Processing Pipeline**

```mermaid
graph LR
    User((User)) -- "Voice Command" --> WW["Wake Word Detection"]
    WW -- "Audio Stream" --> ASR["Speech to Text"]
    ASR -- "Transcribed Text" --> NLU["Intent Recognition"]
    NLU -- "Intent + Slots" --> DM["Dialogue Manager"]
    DM -- "Response Text" --> TTS["Text to Speech"]
    TTS -- "Audio Response" --> User
```

To get started, go to the Settings page and enable the following services:

1. Audio Recording (PyAudio)
2. Speech to Text (Pocketsphinx)
3. Intent Recognition (Fsticuffs)
4. Text to Speech (Espeak)
5. Audio Playing (aplay)
6. Dialogue Management (Rhasspy)

After clicking "Save Settings", Rhasspy will restart. You will likely see a notification that Rhasspy needs to download profile files. Click "Download" and wait for the process to complete.

### Testing Your Microphone

Once the required files are downloaded:

1. Expand the "Audio Recording" section in Settings
2. Select your microphone from the dropdown list
3. Use the "Test" button to verify your microphone is working

### Training for Voice Commands

Rhasspy needs to know what voice commands to recognize:

1. Go to the "Sentences" page
2. Review the default voice commands or add your own
3. Click "Save Sentences" to train Rhasspy

### Testing Voice Commands

To verify your setup is working:

1. Go to the "Testing" page
2. Click the "Wake Up" button
3. When prompted, speak a voice command like "turn on the living room lamp"
4. Rhasspy should display the recognized intent and slots

### Integration with Node-RED

You can connect Rhasspy to Node-RED using websockets to process intents:

**Rhasspy to Node-RED Integration Flow**

```mermaid
sequenceDiagram
    User->>Rhasspy: "Turn on the light"
    Rhasspy->>Rhasspy: Process voice command
    Rhasspy->>Node-RED: Send intent JSON via websocket
    Node-RED->>Smart Device: Send control command
    Smart Device->>Node-RED: Return status
    Node-RED->>Rhasspy: Send response text
    Rhasspy->>User: Speak response
```

To set up this integration:

1. In Node-RED, create a new flow with a websocket input node
2. Configure it to connect to `ws://localhost:12101/api/events/intent`
3. Add a debug node to view incoming intents
4. Deploy your flow and test by speaking commands to Rhasspy

### Creating a Simple Skill

You can create a basic Python skill to handle Rhasspy intents:

```python
import json
import paho.mqtt.client as mqtt

def on_connect(client, userdata, flags, rc):
    client.subscribe("hermes/intent/#")
    client.subscribe("hermes/nlu/intentNotRecognized")

def on_message(client, userdata, msg):
    payload = json.loads(msg.payload)
    if msg.topic == "hermes/nlu/intentNotRecognized":
        sentence = "I didn't understand that command"
    else:
        # Process the recognized intent
        intent_name = payload["intent"]["intentName"]
        print(f"Recognized intent: {intent_name}")
        sentence = payload["input"]
    
    site_id = payload["siteId"]
    client.publish("hermes/tts/say", json.dumps({"text": sentence, "siteId": site_id}))

# Set up MQTT client
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883)
client.loop_forever()
```

Sources: docs/tutorials.md:9-293, README.md:63-76

## From Scratch on a Raspberry Pi

This guide walks you through setting up Rhasspy on a Raspberry Pi from a clean installation.

### Hardware Requirements

To run Rhasspy effectively on a Raspberry Pi, you'll need:

- Raspberry Pi 3B+ or 4 (recommended)
- 32 GB SD card
- Good power supply
- Microphone (PlayStation Eye, ReSpeaker, etc.)
- Speaker (3.5mm or USB)

### Setting Up the Raspberry Pi OS

1. Download Raspberry Pi OS Lite
2. Use Raspberry Pi Imager to flash the OS to your SD card
3. Before ejecting, enable SSH by creating an empty file named `ssh` in the boot partition
4. Create `wpa_supplicant.conf` in the boot partition for WiFi connectivity:

```
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1
country=US

network={
 ssid="YourWiFiName"
 psk="YourWiFiPassword"
}
```

5. Insert the SD card into your Pi and power it on
6. Find your Pi's IP address and connect via SSH: `ssh pi@<IP_ADDRESS>` (default password: `raspberry`)

### Installing Microphone Drivers

For ReSpeaker microphone arrays:

```bash
sudo apt-get update
sudo apt-get install --yes git
git clone https://github.com/respeaker/seeed-voicecard
cd seeed-voicecard
sudo ./install.sh
sudo reboot
```

Verify your microphone is detected:

```bash
arecord -L
```

### Installing Rhasspy via Docker

1. Install Docker:

```bash
curl -sSL https://get.docker.com | sh
sudo usermod -aG docker pi
sudo reboot
```

2. Pull and run the Rhasspy Docker image:

```bash
docker pull rhasspy/rhasspy

docker run -d \
   -p 12101:12101 \
   --name rhasspy \
   --restart unless-stopped \
   -v "$HOME/.config/rhasspy/profiles:/profiles" \
   -v "/etc/localtime:/etc/localtime:ro" \
   --device /dev/snd:/dev/snd \
   rhasspy/rhasspy \
   --user-profiles /profiles \
   --profile en
```

3. Access the Rhasspy web interface at `http://<PI_IP_ADDRESS>:12101`

Continue with the [Getting Started Guide](#getting-started-guide) to configure Rhasspy.

Sources: docs/tutorials.md:296-528, docs/installation.md:3-33

## Server with Satellites

This tutorial explains how to set up a distributed Rhasspy system with a central server handling processing and satellite devices for audio input/output.

### Architecture Overview

In this architecture:

- **Base Station (Server)**: Handles resource-intensive processing (speech-to-text, intent recognition, text-to-speech)
- **Satellites**: Handle wake word detection, audio input, and audio output

**Multi-Site Architecture**

```mermaid
graph TD
    subgraph "Central Server"
        MQTT["MQTT Broker"]
        DM["Dialogue Manager"]
        ASR["Speech to Text"]
        NLU["Intent Recognition"]
        TTS["Text to Speech"]
    end
    
    subgraph "Satellite 1"
        S1_WW["Wake Word Detection"]
        S1_Audio["Audio Input/Output"]
        S1_WW -- "Wake Word Detected" --> MQTT
        MQTT -- "Audio Stream Request" --> S1_Audio
        S1_Audio -- "Audio Stream" --> MQTT
        MQTT -- "Audio Response" --> S1_Audio
    end
    
    subgraph "Satellite 2"
        S2_WW["Wake Word Detection"]
        S2_Audio["Audio Input/Output"]
        S2_WW -- "Wake Word Detected" --> MQTT
        MQTT -- "Audio Stream Request" --> S2_Audio
        S2_Audio -- "Audio Stream" --> MQTT
        MQTT -- "Audio Response" --> S2_Audio
    end
    
    MQTT <--> DM
    MQTT <--> ASR
    MQTT <--> NLU
    MQTT <--> TTS
```

You can implement this setup using either HTTP or MQTT communication.

### HTTP-Based Setup

With this method, satellites communicate with the base station through HTTP API calls.

#### Base Station Configuration

1. Install Rhasspy on a device with good processing power
2. Configure these services in Settings:
   - Speech to Text (Kaldi, DeepSpeech, or Pocketsphinx)
   - Intent Recognition (Fsticuffs)
   - Text to Speech (any option)
3. Disable wake word, audio input, and audio output services

#### Satellite Configuration

1. Install Rhasspy on each satellite device
2. Enable:
   - Wake Word Detection (Porcupine, Snowboy, etc.)
   - Audio Recording (PyAudio)
   - Audio Playing (aplay)
   - Dialogue Management (Rhasspy)
3. For Speech to Text, select "Remote HTTP" and point to:
   ```
   URL: http://<BASE_STATION_IP>:12101/api/speech-to-text
   ```
4. For Intent Recognition, select "Remote HTTP" and point to:
   ```
   URL: http://<BASE_STATION_IP>:12101/api/text-to-intent
   ```
5. For Text to Speech, select "Remote HTTP" and point to:
   ```
   URL: http://<BASE_STATION_IP>:12101/api/text-to-speech
   ```

### MQTT-Based Setup

This approach uses a shared MQTT broker for communication between base and satellites.

1. Install Mosquitto MQTT broker:
   ```bash
   sudo apt-get install mosquitto
   sudo bash -c 'echo "allow_anonymous true" >> /etc/mosquitto/mosquitto.conf'
   sudo bash -c 'echo "listener 1883" >> /etc/mosquitto/mosquitto.conf'
   sudo systemctl restart mosquitto
   ```

2. Base Station Configuration:
   - Set MQTT to "External" with the broker's IP address
   - Configure Speech-to-Text, Intent Recognition, and Text-to-Speech
   - Set a unique Site ID (e.g., "base")

3. Satellite Configuration:
   - Set MQTT to "External" with the same broker address
   - Configure Wake Word Detection, Audio Input, and Audio Output
   - Set a unique Site ID for each satellite (e.g., "kitchen", "bedroom")

The satellites will send wake word detections and audio streams to the broker, while the base station processes this input and sends responses back to the appropriate satellite.

Sources: docs/tutorials.md:531-954, docs/reference.md:42-319

## Custom Wake Words with Raven

This tutorial explains how to create custom wake words using Rhasspy's Raven wake word system.

### Raven Overview

Raven is Rhasspy's built-in wake word system that allows you to create custom wake words without requiring an internet connection or third-party services.

**Custom Wake Word Creation Process**

```mermaid
flowchart TD
    A["Record Wake Word Samples"] --> B["Process Audio Files"]
    B --> C["Train Wake Word Model"]
    C --> D["Test Wake Word"]
    D -->|"Needs Improvement"| A
    D -->|"Satisfactory"| E["Deploy to Rhasspy"]
```

### Recording Wake Word Samples

1. Choose a 2-3 syllable phrase that's distinctive and easy to pronounce
2. Create directories for your samples:
   ```bash
   mkdir -p ~/wake-word-samples/positive
   mkdir -p ~/wake-word-samples/negative
   ```

3. Record at least 3 positive samples (speaking your wake word):
   ```bash
   arecord -r 16000 -f S16_LE -c 1 ~/wake-word-samples/positive/sample1.wav
   ```

4. Optionally record negative samples (background noise):
   ```bash
   arecord -r 16000 -f S16_LE -c 1 ~/wake-word-samples/negative/sample1.wav
   ```

### Training Your Wake Word Model

1. In Rhasspy's web interface, go to Settings
2. Select "Raven" for Wake Word
3. Click "Save Settings" to apply the change
4. Go to the "Wake" tab
5. Click "Train" and select your sample directories
6. Set initial sensitivity parameters:
   - Minimum confidence: 0.5
   - Average threshold: 0.5

### Testing and Tuning

1. After training completes, Rhasspy will use your new wake word
2. Test by saying your wake word phrase several times
3. Monitor detection reliability
4. Adjust sensitivity if needed:
   - If you get false activations, increase the minimum confidence
   - If Rhasspy doesn't detect your wake word, decrease the minimum confidence

### Tips for Better Results

- Record samples in the same environment where you'll use Rhasspy
- Include samples with different speaking styles, volumes, and distances
- Record more samples (10+ for best results) if detection is inconsistent
- Include samples from all people who will use the system
- If background noise causes false activations, add those sounds as negative samples

Once properly configured, your custom wake word will reliably activate Rhasspy while minimizing false activations.

Sources: docs/reference.md:16, docs/tutorials.md:6

## Multiple Instances of Rhasspy

This tutorial explains how to run multiple instances of Rhasspy on the same or different devices.

### Use Cases

Running multiple Rhasspy instances is useful for:
- Supporting different languages in different rooms
- Creating personalized voice assistants for different users
- Testing new configurations without disrupting an existing setup
- Development and debugging

### Multiple Instances on a Single Device

You can run multiple Rhasspy instances on the same device by using different ports.

**Multiple Instances Configuration**

```mermaid
graph TB
    subgraph "Single Device"
        R1["Rhasspy Instance 1<br>Port: 12101<br>Profile: en"]
        R2["Rhasspy Instance 2<br>Port: 12102<br>Profile: de"]
        
        MIC["Microphone"] --> AUDIO["Audio System"]
        AUDIO --> R1
        AUDIO --> R2
    end
    
    U1((User 1)) --> R1
    U2((User 2)) --> R2
```

#### Docker Setup

1. Start the first instance (default port 12101):
   ```bash
   docker run -d \
      -p 12101:12101 \
      --name rhasspy1 \
      -v "$HOME/.config/rhasspy/profiles1:/profiles" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile en
   ```

2. Start the second instance (port 12102):
   ```bash
   docker run -d \
      -p 12102:12101 \
      --name rhasspy2 \
      -v "$HOME/.config/rhasspy/profiles2:/profiles" \
      --device /dev/snd:/dev/snd \
      rhasspy/rhasspy \
      --user-profiles /profiles \
      --profile de
   ```

3. Access each instance at their respective URLs:
   - First instance: http://localhost:12101
   - Second instance: http://localhost:12102

#### Audio Sharing

For multiple instances to share the same audio hardware, you'll need to configure PulseAudio:

1. Create two virtual audio sinks:
   ```bash
   pactl load-module module-null-sink sink_name=rhasspy1
   pactl load-module module-null-sink sink_name=rhasspy2
   ```

2. Create UDP streaming modules:
   ```bash
   pactl load-module module-simple-protocol-sink sink_name=udp1 format=s16le channels=1 rate=16000 sink=rhasspy1
   pactl load-module module-simple-protocol-sink sink_name=udp2 format=s16le channels=1 rate=16000 sink=rhasspy2
   ```

3. Configure each Rhasspy instance to use its corresponding audio sink

### Multiple Instances on Different Devices

To run Rhasspy across multiple devices, use the [Server with Satellites](#server-with-satellites) approach with these key differences:

1. Ensure each instance has a unique Site ID
2. Configure a shared MQTT broker accessible to all devices
3. Make sure all devices can reach each other on the network

This approach allows you to create a distributed voice assistant system throughout your home with each device potentially serving a different purpose or supporting a different language.

Sources: docs/tutorials.md:7, docs/img/multiple-instances/udpmultisink.svg

---

