---
id: ros2-fundamentals
title: ROS 2 Fundamentals
sidebar_label: ROS 2 Fundamentals
---

# ROS 2 Fundamentals

Welcome to the fundamentals of ROS 2 (Robot Operating System 2). This chapter will introduce you to the core concepts of ROS 2 and how it functions as a robotic nervous system.

## Introduction to ROS 2

ROS 2 is the next generation of the Robot Operating System, designed to provide a flexible framework for writing robot software. It addresses many of the limitations of ROS 1 and introduces new features that make it suitable for production systems.

### Key Features of ROS 2

- **Real-time support**: ROS 2 provides real-time capabilities for time-critical applications
- **Multi-robot systems**: Better support for coordinating multiple robots
- **Security**: Built-in security features for safe robot operations
- **Quality of Service (QoS)**: Configurable communication patterns
- **Cross-platform compatibility**: Runs on various operating systems

## Nodes

Nodes are the fundamental building blocks of ROS 2. A node is an executable that uses ROS 2 to communicate with other nodes. Each node runs a specific task and can publish or subscribe to topics, provide or use services, and more.

### Creating a Node

In ROS 2, nodes are typically created using client libraries such as `rclcpp` for C++ or `rclpy` for Python. Here's a basic example of a node in Python:

```python
import rclpy
from rclpy.node import Node

class MinimalNode(Node):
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

def main(args=None):
    rclpy.init(args=args)
    minimal_publisher = MinimalNode()
    rclpy.spin(minimal_publisher)
    minimal_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Topics

Topics are named buses over which nodes exchange messages. In ROS 2, topics follow a publish-subscribe communication pattern where publishers send messages to a topic and subscribers receive messages from a topic.

### Topic Communication

- **Publishers**: Nodes that send messages to a topic
- **Subscribers**: Nodes that receive messages from a topic
- **Messages**: Data structures that are passed between nodes

### Quality of Service (QoS)

ROS 2 introduces Quality of Service settings that allow you to configure how messages are delivered:

- **Reliability**: Whether messages are delivered reliably or best-effort
- **Durability**: Whether late-joining subscribers receive old messages
- **History**: How many messages to store for late joiners

## Services

Services provide a request-response communication pattern in ROS 2. A service client sends a request to a service server, which processes the request and returns a response.

### Service Architecture

- **Service Server**: Provides a service and processes requests
- **Service Client**: Calls a service and waits for a response
- **Service Definition**: Defines the request and response message types

Example service definition:

```python
# AddTwoInts.srv
int64 a
int64 b
---
int64 sum
```

## ROS 2 as a Robotic Nervous System

ROS 2 functions as the nervous system of a robot, coordinating different components and enabling them to work together seamlessly:

### Sensory System
- **Sensors**: Cameras, LIDAR, IMU, etc., act as sensory organs
- **Data Processing**: Sensor data is processed and interpreted
- **Perception**: Understanding the environment and robot state

### Motor System
- **Actuators**: Motors, servos, and other actuators as effectors
- **Control**: Commands sent to control robot movements
- **Feedback**: Information about actuator status and robot state

### Communication Network
- **Nodes**: Different software components as functional units
- **Topics/Services**: Communication channels as neural pathways
- **Parameters**: Configuration values as genetic information

## Exercises

### Exercise 1: Node Creation
Create a simple ROS 2 node that publishes a message to a topic every second.

### Exercise 2: Topic Communication
Create a publisher and subscriber pair that communicate over a custom topic.

### Exercise 3: Service Implementation
Implement a simple service that performs a mathematical operation.

## Summary

ROS 2 fundamentals form the backbone of robotic applications. Understanding nodes, topics, and services is crucial for building complex robotic systems. The architecture of ROS 2 as a nervous system provides a powerful framework for developing sophisticated robotic applications.