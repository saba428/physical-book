---
id: capstone-project
title: Capstone Project - The Autonomous Humanoid
sidebar_label: Capstone Project
sidebar_position: 13
---

# Capstone Project: The Autonomous Humanoid

This final project brings together everything you've learned to create a fully autonomous humanoid robot that can receive voice commands, plan paths, navigate obstacles, identify objects, and manipulate them.

## Project Overview

Build an autonomous humanoid robot system that:
1. Receives a voice command (e.g., "Go to the kitchen and bring me the red cup")
2. Plans a path to the destination
3. Navigates while avoiding obstacles
4. Identifies the target object using computer vision
5. Manipulates (picks up) the object
6. Returns to the user

## System Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     AUTONOMOUS HUMANOID SYSTEM                    │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │   Whisper   │───▶│  LLM Brain  │───▶│   Task      │          │
│  │   (Voice)   │    │   (GPT-4)   │    │   Planner   │          │
│  └─────────────┘    └─────────────┘    └──────┬──────┘          │
│                                                │                  │
│  ┌─────────────┐    ┌─────────────┐    ┌──────▼──────┐          │
│  │   Camera    │───▶│   Object    │───▶│   Action    │          │
│  │   (RGB-D)   │    │   Detection │    │   Executor  │          │
│  └─────────────┘    └─────────────┘    └──────┬──────┘          │
│                                                │                  │
│  ┌─────────────┐    ┌─────────────┐    ┌──────▼──────┐          │
│  │   LiDAR     │───▶│   Nav2      │───▶│   Motion    │          │
│  │             │    │   Stack     │    │   Control   │          │
│  └─────────────┘    └─────────────┘    └─────────────┘          │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

## Prerequisites

Before starting, ensure you have completed:
- Module 1: ROS 2 Fundamentals
- Module 2: Digital Twin (Gazebo/Unity)
- Module 3: NVIDIA Isaac
- Module 4: Voice-to-Action and Cognitive Planning

## Project Setup

### Directory Structure

```
capstone_humanoid/
├── src/
│   ├── voice_interface/
│   │   ├── voice_command_node.py
│   │   └── speech_synthesis_node.py
│   ├── cognitive_brain/
│   │   ├── llm_planner_node.py
│   │   └── task_manager_node.py
│   ├── perception/
│   │   ├── object_detection_node.py
│   │   └── scene_understanding_node.py
│   ├── navigation/
│   │   ├── path_planner_node.py
│   │   └── obstacle_avoidance_node.py
│   └── manipulation/
│       ├── arm_controller_node.py
│       └── gripper_node.py
├── config/
│   ├── robot_params.yaml
│   └── navigation_params.yaml
├── launch/
│   └── autonomous_humanoid.launch.py
└── worlds/
    └── home_environment.world
```

### Package Setup

```bash
# Create workspace
mkdir -p ~/capstone_ws/src
cd ~/capstone_ws/src

# Create package
ros2 pkg create --build-type ament_python capstone_humanoid

# Install dependencies
pip install openai whisper opencv-python ultralytics
```

## Part 1: Voice Interface

### Voice Command Node

```python
# src/voice_interface/voice_command_node.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import whisper
import sounddevice as sd
import numpy as np

class VoiceCommandNode(Node):
    def __init__(self):
        super().__init__('voice_command_node')

        # Publishers
        self.command_pub = self.create_publisher(String, 'voice_commands', 10)
        self.status_pub = self.create_publisher(String, 'system_status', 10)

        # Load Whisper
        self.get_logger().info('Loading Whisper model...')
        self.model = whisper.load_model("base")

        # Audio settings
        self.sample_rate = 16000
        self.duration = 5

        # Wake word
        self.wake_word = "robot"
        self.listening = False

        # Timer for continuous listening
        self.timer = self.create_timer(0.5, self.listen_loop)

        self.get_logger().info('Voice Command Node ready')
        self.publish_status('Ready for voice commands')

    def publish_status(self, status):
        msg = String()
        msg.data = status
        self.status_pub.publish(msg)

    def record_audio(self, duration):
        audio = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype=np.float32
        )
        sd.wait()
        return audio.flatten()

    def listen_loop(self):
        if not self.listening:
            # Listen for wake word
            audio = self.record_audio(2)
            result = self.model.transcribe(audio)
            text = result["text"].lower()

            if self.wake_word in text:
                self.listening = True
                self.publish_status('Listening...')
                self.get_logger().info('Wake word detected!')
        else:
            # Listen for command
            audio = self.record_audio(self.duration)
            result = self.model.transcribe(audio)
            command = result["text"].strip()

            if command:
                self.get_logger().info(f'Command: {command}')
                msg = String()
                msg.data = command
                self.command_pub.publish(msg)
                self.publish_status(f'Processing: {command}')

            self.listening = False

def main(args=None):
    rclpy.init(args=args)
    node = VoiceCommandNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

## Part 2: Cognitive Brain (LLM Planner)

### Task Manager Node

```python
# src/cognitive_brain/task_manager_node.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped
from openai import OpenAI
import json

class TaskManagerNode(Node):
    def __init__(self):
        super().__init__('task_manager_node')

        self.client = OpenAI()

        # Subscribers
        self.command_sub = self.create_subscription(
            String, 'voice_commands', self.command_callback, 10)

        # Publishers
        self.nav_goal_pub = self.create_publisher(PoseStamped, 'goal_pose', 10)
        self.object_target_pub = self.create_publisher(String, 'target_object', 10)
        self.arm_command_pub = self.create_publisher(String, 'arm_command', 10)
        self.status_pub = self.create_publisher(String, 'system_status', 10)

        # Known locations
        self.locations = {
            'kitchen': {'x': 5.0, 'y': 2.0, 'theta': 0.0},
            'living room': {'x': 0.0, 'y': 0.0, 'theta': 0.0},
            'bedroom': {'x': -3.0, 'y': 4.0, 'theta': 1.57},
            'bathroom': {'x': 2.0, 'y': -2.0, 'theta': 3.14},
        }

        # Task queue
        self.task_queue = []
        self.current_task = None

        self.get_logger().info('Task Manager ready')

    def get_system_prompt(self):
        return """
        You are an autonomous humanoid robot task planner.

        Available locations: kitchen, living room, bedroom, bathroom
        Available actions:
        - navigate: {"location": "location_name"}
        - find_object: {"object": "object_name"}
        - pick_object: {"object": "object_name"}
        - place_object: {"location": "location_name"}
        - return_home: {}
        - speak: {"message": "text"}

        Given a command, output a JSON array of tasks to complete it.
        Consider: navigation first, then perception, then manipulation.
        """

    def command_callback(self, msg):
        command = msg.data
        self.get_logger().info(f'Processing: {command}')

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self.get_system_prompt()},
                    {"role": "user", "content": command}
                ],
                temperature=0.1
            )

            plan = json.loads(response.choices[0].message.content)
            self.get_logger().info(f'Plan: {plan}')

            self.task_queue = plan
            self.execute_next_task()

        except Exception as e:
            self.get_logger().error(f'Planning error: {e}')

    def execute_next_task(self):
        if not self.task_queue:
            self.publish_status('All tasks completed!')
            return

        task = self.task_queue.pop(0)
        self.current_task = task
        action = task.get('action')
        params = task.get('params', {})

        self.get_logger().info(f'Executing: {action}')

        if action == 'navigate':
            self.navigate_to(params.get('location'))
        elif action == 'find_object':
            self.find_object(params.get('object'))
        elif action == 'pick_object':
            self.pick_object(params.get('object'))
        elif action == 'speak':
            self.speak(params.get('message'))

    def navigate_to(self, location):
        if location in self.locations:
            coords = self.locations[location]

            goal = PoseStamped()
            goal.header.frame_id = 'map'
            goal.header.stamp = self.get_clock().now().to_msg()
            goal.pose.position.x = coords['x']
            goal.pose.position.y = coords['y']
            goal.pose.orientation.w = 1.0

            self.nav_goal_pub.publish(goal)
            self.publish_status(f'Navigating to {location}')

    def find_object(self, object_name):
        msg = String()
        msg.data = object_name
        self.object_target_pub.publish(msg)
        self.publish_status(f'Looking for {object_name}')

    def pick_object(self, object_name):
        msg = String()
        msg.data = f'pick:{object_name}'
        self.arm_command_pub.publish(msg)
        self.publish_status(f'Picking up {object_name}')

    def speak(self, message):
        self.get_logger().info(f'Robot says: {message}')
        self.publish_status(f'Speaking: {message}')

    def publish_status(self, status):
        msg = String()
        msg.data = status
        self.status_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = TaskManagerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

## Part 3: Object Detection

### Object Detection Node

```python
# src/perception/object_detection_node.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image
from geometry_msgs.msg import PointStamped
from cv_bridge import CvBridge
from ultralytics import YOLO
import cv2

class ObjectDetectionNode(Node):
    def __init__(self):
        super().__init__('object_detection_node')

        self.bridge = CvBridge()
        self.model = YOLO('yolov8n.pt')
        self.target_object = None

        # Subscribers
        self.image_sub = self.create_subscription(
            Image, 'camera/image_raw', self.image_callback, 10)
        self.target_sub = self.create_subscription(
            String, 'target_object', self.target_callback, 10)

        # Publishers
        self.object_pose_pub = self.create_publisher(
            PointStamped, 'detected_object_pose', 10)
        self.detection_pub = self.create_publisher(
            String, 'detection_result', 10)

        self.get_logger().info('Object Detection ready')

    def target_callback(self, msg):
        self.target_object = msg.data.lower()
        self.get_logger().info(f'Looking for: {self.target_object}')

    def image_callback(self, msg):
        if self.target_object is None:
            return

        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        results = self.model(cv_image)

        for result in results:
            for box in result.boxes:
                class_name = result.names[int(box.cls)].lower()

                if self.target_object in class_name:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    center_x = (x1 + x2) / 2
                    center_y = (y1 + y2) / 2

                    # Publish detection
                    pose = PointStamped()
                    pose.header.frame_id = 'camera_link'
                    pose.point.x = center_x
                    pose.point.y = center_y
                    self.object_pose_pub.publish(pose)

                    result_msg = String()
                    result_msg.data = f'Found {self.target_object}'
                    self.detection_pub.publish(result_msg)

                    self.get_logger().info(f'Found {self.target_object} at ({center_x}, {center_y})')
                    self.target_object = None
                    return

def main(args=None):
    rclpy.init(args=args)
    node = ObjectDetectionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

## Part 4: Navigation

### Path Planner Node

```python
# src/navigation/path_planner_node.py
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String

class PathPlannerNode(Node):
    def __init__(self):
        super().__init__('path_planner_node')

        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

        # Subscribers
        self.goal_sub = self.create_subscription(
            PoseStamped, 'goal_pose', self.goal_callback, 10)

        # Publishers
        self.status_pub = self.create_publisher(String, 'navigation_status', 10)

        self.get_logger().info('Path Planner ready')

    def goal_callback(self, msg):
        self.get_logger().info('Received navigation goal')

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = msg

        self.nav_client.wait_for_server()

        future = self.nav_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )
        future.add_done_callback(self.goal_response_callback)

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback
        distance = feedback.distance_remaining
        self.get_logger().info(f'Distance remaining: {distance:.2f}m')

    def goal_response_callback(self, future):
        goal_handle = future.result()

        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            return

        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)

    def result_callback(self, future):
        status_msg = String()
        status_msg.data = 'Navigation completed'
        self.status_pub.publish(status_msg)
        self.get_logger().info('Navigation completed!')

def main(args=None):
    rclpy.init(args=args)
    node = PathPlannerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
```

## Part 5: Launch File

### Complete System Launch

```python
# launch/autonomous_humanoid.launch.py
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Voice Interface
        Node(
            package='capstone_humanoid',
            executable='voice_command_node',
            name='voice_command',
            output='screen'
        ),

        # Cognitive Brain
        Node(
            package='capstone_humanoid',
            executable='task_manager_node',
            name='task_manager',
            output='screen'
        ),

        # Perception
        Node(
            package='capstone_humanoid',
            executable='object_detection_node',
            name='object_detection',
            output='screen'
        ),

        # Navigation
        Node(
            package='capstone_humanoid',
            executable='path_planner_node',
            name='path_planner',
            output='screen'
        ),
    ])
```

## Testing the System

### Step 1: Launch Simulation

```bash
# Terminal 1: Launch Gazebo
ros2 launch gazebo_ros gazebo.launch.py world:=home_environment.world

# Terminal 2: Launch robot
ros2 launch capstone_humanoid robot.launch.py
```

### Step 2: Launch Autonomous System

```bash
# Terminal 3: Launch all nodes
ros2 launch capstone_humanoid autonomous_humanoid.launch.py
```

### Step 3: Test Commands

Say "Robot" (wake word), then:
- "Go to the kitchen"
- "Find the red cup"
- "Pick up the cup and bring it to me"
- "Clean the living room"

## Evaluation Criteria

Your capstone project will be evaluated on:

| Criteria | Points |
|----------|--------|
| Voice command recognition accuracy | 20 |
| LLM task planning quality | 20 |
| Navigation success rate | 20 |
| Object detection accuracy | 20 |
| System integration | 10 |
| Code quality and documentation | 10 |
| **Total** | **100** |

## Extensions and Improvements

### Advanced Features to Add

1. **Multi-language support**: Add Urdu voice commands
2. **Learning from feedback**: Improve plans based on success/failure
3. **Multi-robot coordination**: Coordinate with other robots
4. **Human gesture recognition**: Understand pointing and gestures
5. **Emotional intelligence**: Respond to user emotions

## Summary

Congratulations on completing the Physical AI & Humanoid Robotics course! You have built an autonomous humanoid robot system that combines:

- Voice recognition (Whisper)
- Cognitive planning (LLMs)
- Computer vision (YOLO)
- Autonomous navigation (Nav2)
- ROS 2 integration

This foundation prepares you for the future of human-robot collaboration, where intelligent robots work alongside humans in everyday environments.
