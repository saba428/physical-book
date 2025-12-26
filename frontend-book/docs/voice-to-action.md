---
id: voice-to-action
title: Voice-to-Action with OpenAI Whisper
sidebar_label: Voice-to-Action (Whisper)
sidebar_position: 11
---

# Voice-to-Action: Using OpenAI Whisper for Voice Commands

This chapter covers how to use OpenAI Whisper for voice recognition in robotics applications, enabling natural voice commands to control humanoid robots.

## Introduction to Voice-to-Action

Voice-to-Action is a paradigm where spoken commands are converted into robot actions. This creates a natural interface for human-robot interaction, allowing operators to control robots using everyday language.

### Why Voice Control for Robots?

- **Natural Interaction**: Humans naturally communicate through speech
- **Hands-Free Operation**: Operators can control robots while performing other tasks
- **Accessibility**: Makes robotics accessible to non-technical users
- **Efficiency**: Faster than typing commands or using interfaces

## OpenAI Whisper Overview

Whisper is OpenAI's automatic speech recognition (ASR) system trained on 680,000 hours of multilingual data. It provides:

- **Multilingual Support**: Recognizes 99+ languages
- **Robustness**: Works well with accents, background noise, and technical language
- **Open Source**: Available for local deployment
- **Multiple Model Sizes**: From tiny (39M params) to large (1.5B params)

### Model Selection Guide

| Model | Parameters | English-only | Multilingual | Speed | Accuracy |
|-------|------------|--------------|--------------|-------|----------|
| tiny | 39M | tiny.en | tiny | Fastest | Basic |
| base | 74M | base.en | base | Fast | Good |
| small | 244M | small.en | small | Medium | Better |
| medium | 769M | medium.en | medium | Slow | Great |
| large | 1550M | N/A | large | Slowest | Best |

## Installation and Setup

### Installing Whisper

```bash
# Install OpenAI Whisper
pip install openai-whisper

# Or install from source for latest features
pip install git+https://github.com/openai/whisper.git

# Install FFmpeg (required for audio processing)
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Windows (using chocolatey)
choco install ffmpeg
```

### Installing ROS 2 Audio Packages

```bash
# Install audio common packages
sudo apt install ros-humble-audio-common

# Install additional dependencies
pip install sounddevice numpy scipy
```

## Basic Whisper Usage

### Simple Transcription

```python
import whisper

# Load the model
model = whisper.load_model("base")

# Transcribe audio file
result = model.transcribe("audio.wav")
print(result["text"])
```

### Real-time Audio Capture

```python
import sounddevice as sd
import numpy as np
import whisper

class AudioCapture:
    def __init__(self, sample_rate=16000, duration=5):
        self.sample_rate = sample_rate
        self.duration = duration
        self.model = whisper.load_model("base")

    def record_audio(self):
        """Record audio from microphone"""
        print("Recording...")
        audio = sd.rec(
            int(self.duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()
        print("Recording complete")
        return audio.flatten()

    def transcribe(self, audio):
        """Transcribe audio to text"""
        result = self.model.transcribe(audio)
        return result["text"]

    def listen_and_transcribe(self):
        """Record and transcribe in one step"""
        audio = self.record_audio()
        text = self.transcribe(audio)
        return text
```

## ROS 2 Voice Command Node

### Voice Command Publisher

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import sounddevice as sd
import numpy as np
import whisper

class VoiceCommandNode(Node):
    def __init__(self):
        super().__init__('voice_command_node')

        # Publisher for voice commands
        self.command_publisher = self.create_publisher(
            String,
            'voice_commands',
            10
        )

        # Load Whisper model
        self.get_logger().info('Loading Whisper model...')
        self.model = whisper.load_model("base")
        self.get_logger().info('Model loaded successfully')

        # Audio settings
        self.sample_rate = 16000
        self.duration = 5  # seconds

        # Timer for continuous listening
        self.timer = self.create_timer(6.0, self.listen_callback)

    def record_audio(self):
        """Record audio from microphone"""
        self.get_logger().info('Listening...')
        audio = sd.rec(
            int(self.duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()
        return audio.flatten()

    def listen_callback(self):
        """Callback to record and publish voice commands"""
        try:
            # Record audio
            audio = self.record_audio()

            # Transcribe
            result = self.model.transcribe(audio)
            text = result["text"].strip()

            if text:
                self.get_logger().info(f'Recognized: {text}')

                # Publish command
                msg = String()
                msg.data = text
                self.command_publisher.publish(msg)

        except Exception as e:
            self.get_logger().error(f'Error: {str(e)}')

def main(args=None):
    rclpy.init(args=args)
    node = VoiceCommandNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Voice Command Subscriber (Action Executor)

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist

class VoiceActionNode(Node):
    def __init__(self):
        super().__init__('voice_action_node')

        # Subscribe to voice commands
        self.subscription = self.create_subscription(
            String,
            'voice_commands',
            self.command_callback,
            10
        )

        # Publisher for robot velocity
        self.vel_publisher = self.create_publisher(
            Twist,
            'cmd_vel',
            10
        )

        # Command mapping
        self.commands = {
            'forward': self.move_forward,
            'backward': self.move_backward,
            'left': self.turn_left,
            'right': self.turn_right,
            'stop': self.stop,
        }

    def command_callback(self, msg):
        """Process voice command and execute action"""
        command = msg.data.lower()
        self.get_logger().info(f'Received command: {command}')

        # Find matching command
        for key, action in self.commands.items():
            if key in command:
                action()
                return

        self.get_logger().warn(f'Unknown command: {command}')

    def move_forward(self):
        """Move robot forward"""
        twist = Twist()
        twist.linear.x = 0.5
        self.vel_publisher.publish(twist)
        self.get_logger().info('Moving forward')

    def move_backward(self):
        """Move robot backward"""
        twist = Twist()
        twist.linear.x = -0.5
        self.vel_publisher.publish(twist)
        self.get_logger().info('Moving backward')

    def turn_left(self):
        """Turn robot left"""
        twist = Twist()
        twist.angular.z = 0.5
        self.vel_publisher.publish(twist)
        self.get_logger().info('Turning left')

    def turn_right(self):
        """Turn robot right"""
        twist = Twist()
        twist.angular.z = -0.5
        self.vel_publisher.publish(twist)
        self.get_logger().info('Turning right')

    def stop(self):
        """Stop robot"""
        twist = Twist()
        self.vel_publisher.publish(twist)
        self.get_logger().info('Stopping')

def main(args=None):
    rclpy.init(args=args)
    node = VoiceActionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Advanced Voice Processing

### Noise Reduction

```python
import numpy as np
from scipy import signal

def reduce_noise(audio, sample_rate):
    """Apply noise reduction to audio"""
    # High-pass filter to remove low-frequency noise
    nyquist = sample_rate / 2
    cutoff = 100 / nyquist
    b, a = signal.butter(5, cutoff, btype='high')
    filtered = signal.filtfilt(b, a, audio)

    # Normalize audio
    normalized = filtered / np.max(np.abs(filtered))

    return normalized
```

### Wake Word Detection

```python
class WakeWordDetector:
    def __init__(self, wake_word="robot"):
        self.wake_word = wake_word.lower()
        self.model = whisper.load_model("tiny")  # Fast model for wake word

    def detect_wake_word(self, audio):
        """Check if wake word is in audio"""
        result = self.model.transcribe(audio)
        text = result["text"].lower()
        return self.wake_word in text

    def listen_for_wake_word(self, audio_capture):
        """Continuously listen for wake word"""
        while True:
            audio = audio_capture.record_audio()
            if self.detect_wake_word(audio):
                return True
```

### Command Intent Classification

```python
class IntentClassifier:
    def __init__(self):
        self.intents = {
            'movement': ['move', 'go', 'walk', 'run', 'forward', 'backward'],
            'rotation': ['turn', 'rotate', 'spin', 'left', 'right'],
            'manipulation': ['pick', 'grab', 'place', 'drop', 'hold'],
            'navigation': ['navigate', 'go to', 'find', 'locate'],
            'stop': ['stop', 'halt', 'freeze', 'wait'],
        }

    def classify(self, text):
        """Classify command intent"""
        text_lower = text.lower()

        for intent, keywords in self.intents.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return intent

        return 'unknown'

    def extract_parameters(self, text, intent):
        """Extract parameters from command"""
        params = {}

        if intent == 'movement':
            # Extract distance
            import re
            distance_match = re.search(r'(\d+)\s*(meters?|m)', text.lower())
            if distance_match:
                params['distance'] = float(distance_match.group(1))

        elif intent == 'rotation':
            # Extract angle
            angle_match = re.search(r'(\d+)\s*(degrees?|°)', text.lower())
            if angle_match:
                params['angle'] = float(angle_match.group(1))

        return params
```

## Integration with Robot Actions

### Complete Voice-to-Action Pipeline

```python
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import whisper
import sounddevice as sd
import numpy as np

class VoiceNavigationNode(Node):
    def __init__(self):
        super().__init__('voice_navigation_node')

        # Whisper model
        self.model = whisper.load_model("small")

        # Navigation action client
        self.nav_client = ActionClient(
            self,
            NavigateToPose,
            'navigate_to_pose'
        )

        # Predefined locations
        self.locations = {
            'kitchen': {'x': 5.0, 'y': 2.0},
            'bedroom': {'x': 10.0, 'y': 5.0},
            'living room': {'x': 0.0, 'y': 0.0},
            'bathroom': {'x': 3.0, 'y': 8.0},
        }

        # Audio settings
        self.sample_rate = 16000
        self.duration = 5

        # Start listening
        self.timer = self.create_timer(6.0, self.listen_callback)

    def listen_callback(self):
        """Listen and process voice command"""
        # Record audio
        audio = sd.rec(
            int(self.duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()

        # Transcribe
        result = self.model.transcribe(audio.flatten())
        text = result["text"].strip().lower()

        self.get_logger().info(f'Command: {text}')

        # Parse navigation command
        if 'go to' in text or 'navigate to' in text:
            for location, coords in self.locations.items():
                if location in text:
                    self.navigate_to(coords['x'], coords['y'])
                    return

    def navigate_to(self, x, y):
        """Send navigation goal"""
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y
        goal_msg.pose.pose.orientation.w = 1.0

        self.nav_client.wait_for_server()
        self.nav_client.send_goal_async(goal_msg)
        self.get_logger().info(f'Navigating to ({x}, {y})')

def main(args=None):
    rclpy.init(args=args)
    node = VoiceNavigationNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Best Practices

### Performance Optimization

1. **Model Selection**: Use smaller models for real-time applications
2. **Audio Preprocessing**: Apply noise reduction before transcription
3. **Caching**: Cache frequently used phrases
4. **GPU Acceleration**: Use CUDA for faster inference

### Error Handling

1. **Confidence Thresholds**: Only act on high-confidence transcriptions
2. **Confirmation**: Ask for confirmation for critical commands
3. **Fallback**: Provide alternative input methods

### Safety Considerations

1. **Emergency Stop**: Always have a voice-activated emergency stop
2. **Command Validation**: Validate commands before execution
3. **Rate Limiting**: Prevent command flooding

## Exercises

### Exercise 1: Basic Voice Control
Create a voice-controlled robot that responds to "forward", "backward", "left", "right", and "stop" commands.

### Exercise 2: Wake Word Implementation
Implement a wake word system where the robot only responds after hearing "Hey Robot".

### Exercise 3: Multi-Language Support
Extend the voice control system to support commands in multiple languages.

## Summary

Voice-to-Action using OpenAI Whisper provides a natural and intuitive way to control humanoid robots. By combining accurate speech recognition with ROS 2's action system, we can create robots that understand and respond to human voice commands, making human-robot interaction more natural and accessible.
