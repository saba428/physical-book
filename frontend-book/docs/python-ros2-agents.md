---
id: python-ros2-agents
title: Python Agents with ROS 2
sidebar_label: Python Agents with ROS 2
---

# Python Agents with ROS 2

This chapter covers how to connect AI agents written in Python to ROS 2 using rclpy, and how to connect AI logic to robot controllers.

## Introduction to rclpy

rclpy is the Python client library for ROS 2. It provides Python APIs that are conceptually similar to rclcpp (the C++ client library) and enables Python developers to create ROS 2 nodes, publish and subscribe to topics, and provide and use services.

### Installing rclpy

rclpy is part of the ROS 2 Python client libraries. Make sure you have a proper ROS 2 installation with Python support.

```bash
# Source your ROS 2 installation
source /opt/ros/humble/setup.bash  # Replace 'humble' with your ROS 2 distribution
```

## Basic rclpy Concepts

### Node Creation

Creating a node in rclpy follows a similar pattern to other ROS 2 client libraries:

```python
import rclpy
from rclpy.node import Node

class PythonAgentNode(Node):
    def __init__(self):
        super().__init__('python_agent_node')
        self.get_logger().info('Python Agent Node initialized')
```

### Publisher Example

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello World: %d' % self.i
        self.publisher.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1
```

### Subscriber Example

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__('minimal_subscriber')
        self.subscription = self.create_subscription(
            String,
            'topic',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info('I heard: "%s"' % msg.data)
```

## Connecting AI Logic to Robot Controllers

### Action Servers and Clients

For more complex interactions with robot controllers, ROS 2 provides Action Servers and Clients, which are suitable for long-running tasks:

```python
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from example_interfaces.action import Fibonacci

class FibonacciActionServer(Node):
    def __init__(self):
        super().__init__('fibonacci_action_server')
        self._action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci',
            self.execute_callback)

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')

        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return Fibonacci.Result()

            feedback_msg.sequence.append(
                feedback_msg.sequence[i] + feedback_msg.sequence[i-1])

            goal_handle.publish_feedback(feedback_msg)

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        return result
```

## AI Agent Integration Patterns

### Pattern 1: Decision-Making Agent

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class DecisionMakingAgent(Node):
    def __init__(self):
        super().__init__('decision_making_agent')

        # Subscribe to sensor data
        self.subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.scan_callback,
            10)

        # Publisher for robot commands
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)

        self.obstacle_threshold = 1.0  # meters

    def scan_callback(self, msg):
        # Simple obstacle avoidance logic
        min_distance = min(msg.ranges)

        cmd = Twist()
        if min_distance < self.obstacle_threshold:
            # Obstacle detected, turn
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5
        else:
            # Clear path, move forward
            cmd.linear.x = 0.5
            cmd.angular.z = 0.0

        self.publisher.publish(cmd)
```

### Pattern 2: Learning Agent

```python
import rclpy
from rclpy.node import Node
import numpy as np

class LearningAgent(Node):
    def __init__(self):
        super().__init__('learning_agent')

        # Initialize Q-table for simple reinforcement learning
        self.q_table = np.zeros((10, 4))  # 10 states, 4 actions
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.exploration_rate = 0.1

    def update_q_table(self, state, action, reward, next_state):
        """Update Q-table using Q-learning algorithm"""
        current_q = self.q_table[state, action]
        max_next_q = np.max(self.q_table[next_state])

        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )

        self.q_table[state, action] = new_q
```

## Practical Examples

### Example 1: Path Planning Agent

```python
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid, Path
from geometry_msgs.msg import PoseStamped

class PathPlanningAgent(Node):
    def __init__(self):
        super().__init__('path_planning_agent')

        self.map_sub = self.create_subscription(
            OccupancyGrid,
            'map',
            self.map_callback,
            10)

        self.path_pub = self.create_publisher(
            Path,
            'global_plan',
            10)

        self.map_data = None

    def map_callback(self, msg):
        self.map_data = msg
        # Process map data and plan path
        # Publish path to global_plan topic
```

### Example 2: Perception Agent

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
import cv2
from cv_bridge import CvBridge

class PerceptionAgent(Node):
    def __init__(self):
        super().__init__('perception_agent')

        self.bridge = CvBridge()
        self.image_sub = self.create_subscription(
            Image,
            'camera/image_raw',
            self.image_callback,
            10)

        self.object_pub = self.create_publisher(
            String,
            'detected_objects',
            10)

    def image_callback(self, data):
        cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")

        # Process image to detect objects
        # Publish detected objects
        detected_objects = self.detect_objects(cv_image)

        msg = String()
        msg.data = str(detected_objects)
        self.object_pub.publish(msg)
```

## Troubleshooting Tips

### Common Issues

1. **Node not connecting to ROS 2 network**:
   - Make sure ROS_DOMAIN_ID is consistent across all nodes
   - Check that RMW implementation is the same across nodes

2. **Import errors with rclpy**:
   - Ensure ROS 2 environment is sourced
   - Check Python path includes ROS 2 packages

3. **Permission errors**:
   - Run with appropriate permissions
   - Check ROS 2 installation permissions

### Debugging Strategies

1. **Use ROS 2 command line tools**:
   ```bash
   ros2 node list
   ros2 topic list
   ros2 service list
   ```

2. **Check logging output**:
   - Use appropriate log levels
   - Check timestamps for sequence of events

3. **Monitor network traffic**:
   - Use tools like Wireshark to monitor DDS traffic
   - Check for network configuration issues

## Exercises

### Exercise 1: Basic Agent
Create a simple Python agent that subscribes to a sensor topic and publishes commands to control a robot's movement.

### Exercise 2: Decision Agent
Implement an agent that makes decisions based on sensor input using a simple rule-based system.

### Exercise 3: Communication Agent
Create an agent that coordinates with other agents using services or actions.

## Summary

Python agents with ROS 2 provide a powerful way to integrate AI logic with robot controllers. The rclpy library enables Python developers to create sophisticated robotic applications by connecting AI algorithms to robot hardware through ROS 2's communication infrastructure.