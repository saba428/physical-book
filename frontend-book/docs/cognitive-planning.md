---
id: cognitive-planning
title: Cognitive Planning with LLMs
sidebar_label: Cognitive Planning (LLMs)
sidebar_position: 12
---

# Cognitive Planning: Using LLMs to Translate Natural Language to ROS 2 Actions

This chapter covers how to use Large Language Models (LLMs) like GPT-4 to translate natural language commands into sequences of ROS 2 actions, enabling robots to understand and execute complex instructions.

## Introduction to Cognitive Planning

Cognitive planning bridges the gap between human intent expressed in natural language and the precise actions a robot needs to execute. Instead of programming every possible command, we use LLMs to interpret requests and generate action sequences.

### The Challenge

When a human says "Clean the room", the robot needs to:
1. Understand what "cleaning" means
2. Identify objects to clean/organize
3. Plan a sequence of actions
4. Execute those actions in the correct order
5. Handle unexpected situations

### LLMs as Cognitive Planners

LLMs can serve as the "cognitive brain" that:
- Interprets natural language intent
- Breaks down complex tasks into subtasks
- Generates structured action plans
- Adapts to context and constraints

## Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Voice Input   │────▶│   LLM Planner   │────▶│  Action Parser  │
│   (Whisper)     │     │   (GPT-4)       │     │                 │
└─────────────────┘     └─────────────────┘     └────────┬────────┘
                                                         │
                                                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Robot State    │◀────│  ROS 2 Action   │◀────│  Action Queue   │
│  Feedback       │     │  Executor       │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Setting Up the Environment

### Installation

```bash
# Install OpenAI Python package
pip install openai

# Install LangChain for advanced LLM workflows
pip install langchain langchain-openai

# Install ROS 2 action packages
sudo apt install ros-humble-action-tutorials-interfaces
```

### API Configuration

```python
import os
from openai import OpenAI

# Set up OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
```

## Basic LLM Integration

### Simple Command Translation

```python
from openai import OpenAI

class CommandTranslator:
    def __init__(self):
        self.client = OpenAI()
        self.system_prompt = """
        You are a robot action planner. Given a natural language command,
        output a JSON list of robot actions. Each action should have:
        - action_type: move, rotate, pick, place, navigate, speak
        - parameters: relevant parameters for the action

        Available actions:
        - move: {direction: forward/backward, distance: meters}
        - rotate: {direction: left/right, angle: degrees}
        - pick: {object: object_name}
        - place: {location: location_name}
        - navigate: {destination: location_name}
        - speak: {message: text_to_speak}

        Only output valid JSON, no explanation.
        """

    def translate(self, command):
        """Translate natural language to robot actions"""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": command}
            ],
            temperature=0.1
        )

        return response.choices[0].message.content

# Example usage
translator = CommandTranslator()
actions = translator.translate("Go to the kitchen and pick up the red cup")
print(actions)
# Output: [
#   {"action_type": "navigate", "parameters": {"destination": "kitchen"}},
#   {"action_type": "pick", "parameters": {"object": "red cup"}}
# ]
```

### Context-Aware Planning

```python
class ContextAwarePlanner:
    def __init__(self):
        self.client = OpenAI()
        self.robot_state = {
            "location": "living room",
            "holding": None,
            "battery": 80,
            "available_objects": ["red cup", "blue ball", "book"]
        }

    def get_system_prompt(self):
        return f"""
        You are a robot action planner. Current robot state:
        - Location: {self.robot_state['location']}
        - Currently holding: {self.robot_state['holding']}
        - Battery level: {self.robot_state['battery']}%
        - Visible objects: {', '.join(self.robot_state['available_objects'])}

        Generate a sequence of actions considering:
        1. Current location (don't navigate if already there)
        2. What the robot is holding
        3. Battery constraints (warn if battery < 20%)
        4. Available objects (only pick objects that exist)

        Output JSON array of actions.
        """

    def plan(self, command):
        """Generate context-aware action plan"""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": command}
            ],
            temperature=0.1
        )

        return response.choices[0].message.content
```

## ROS 2 Integration

### LLM Planner Node

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist, PoseStamped
from openai import OpenAI
import json

class LLMPlannerNode(Node):
    def __init__(self):
        super().__init__('llm_planner_node')

        # OpenAI client
        self.client = OpenAI()

        # Subscribers
        self.command_sub = self.create_subscription(
            String,
            'voice_commands',
            self.command_callback,
            10
        )

        # Publishers
        self.action_pub = self.create_publisher(String, 'planned_actions', 10)
        self.vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.goal_pub = self.create_publisher(PoseStamped, 'goal_pose', 10)

        self.get_logger().info('LLM Planner Node initialized')

    def get_system_prompt(self):
        return """
        You are a humanoid robot action planner. Convert natural language
        commands into executable robot actions.

        Output format (JSON array):
        [
          {"action": "action_name", "params": {...}},
          ...
        ]

        Available actions:
        - move_forward: {"distance": meters}
        - move_backward: {"distance": meters}
        - turn_left: {"angle": degrees}
        - turn_right: {"angle": degrees}
        - navigate_to: {"x": float, "y": float}
        - pick_object: {"object_name": string}
        - place_object: {"location": string}
        - say: {"message": string}
        - wait: {"duration": seconds}

        Be precise and only output valid JSON.
        """

    def command_callback(self, msg):
        """Process voice command through LLM"""
        command = msg.data
        self.get_logger().info(f'Received command: {command}')

        try:
            # Get action plan from LLM
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": self.get_system_prompt()},
                    {"role": "user", "content": command}
                ],
                temperature=0.1
            )

            plan_text = response.choices[0].message.content
            self.get_logger().info(f'Generated plan: {plan_text}')

            # Parse and execute actions
            actions = json.loads(plan_text)
            self.execute_plan(actions)

        except Exception as e:
            self.get_logger().error(f'Planning error: {str(e)}')

    def execute_plan(self, actions):
        """Execute the planned actions"""
        for action in actions:
            action_name = action.get('action')
            params = action.get('params', {})

            self.get_logger().info(f'Executing: {action_name}')

            if action_name == 'move_forward':
                twist = Twist()
                twist.linear.x = 0.5
                self.vel_pub.publish(twist)
            elif action_name == 'turn_left':
                twist = Twist()
                twist.angular.z = 0.5
                self.vel_pub.publish(twist)
            elif action_name == 'navigate_to':
                goal = PoseStamped()
                goal.header.frame_id = 'map'
                goal.pose.position.x = float(params.get('x', 0))
                goal.pose.position.y = float(params.get('y', 0))
                goal.pose.orientation.w = 1.0
                self.goal_pub.publish(goal)

def main(args=None):
    rclpy.init(args=args)
    node = LLMPlannerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Advanced Planning Techniques

### Chain-of-Thought Planning

```python
class ChainOfThoughtPlanner:
    def __init__(self):
        self.client = OpenAI()

    def plan_with_reasoning(self, command):
        """Generate plan with explicit reasoning"""
        prompt = f"""
        Command: {command}

        Think step by step:
        1. What is the user asking for?
        2. What are the prerequisites?
        3. What actions are needed?
        4. What is the optimal order?

        After reasoning, output the final plan as JSON array.
        """

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2
        )

        return response.choices[0].message.content
```

### Hierarchical Task Decomposition

```python
class HierarchicalPlanner:
    def __init__(self):
        self.client = OpenAI()

    def decompose_task(self, high_level_task):
        """Decompose high-level task into subtasks"""
        prompt = f"""
        Task: {high_level_task}

        Break this into smaller subtasks:
        {{
          "main_task": "description",
          "subtasks": [
            {{"name": "subtask1", "actions": [...]}},
            {{"name": "subtask2", "actions": [...]}}
          ]
        }}
        """

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )

        return json.loads(response.choices[0].message.content)
```

## Safety and Validation

### Plan Validator

```python
class PlanValidator:
    def __init__(self):
        self.valid_actions = [
            'move_forward', 'move_backward', 'turn_left', 'turn_right',
            'navigate_to', 'pick_object', 'place_object', 'say', 'wait'
        ]

    def validate_plan(self, plan):
        """Validate generated plan"""
        errors = []

        for i, action in enumerate(plan):
            if action.get('action') not in self.valid_actions:
                errors.append(f"Step {i}: Unknown action")

        return len(errors) == 0, errors
```

## Exercises

### Exercise 1: Simple Command Translation
Create a system that translates commands like "turn around" into robot actions.

### Exercise 2: Context-Aware Planning
Implement a planner that considers robot's current state when generating plans.

### Exercise 3: Multi-Step Task Planning
Build a system that plans complex tasks like "set the table for dinner".

## Summary

Cognitive planning with LLMs enables robots to understand complex natural language commands and convert them into executable action sequences. By combining GPT-4's reasoning with ROS 2's action system, we create robots that truly understand human intent.
