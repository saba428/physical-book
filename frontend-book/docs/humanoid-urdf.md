---
id: humanoid-urdf
title: Humanoid Modeling with URDF
sidebar_label: Humanoid Modeling with URDF
---

# Humanoid Modeling with URDF

This chapter covers how to model humanoid robots using URDF (Unified Robot Description Format), including understanding links, joints, and frames, and representing humanoid structures.

## Introduction to URDF

URDF (Unified Robot Description Format) is an XML-based format used in ROS to describe robot models. It defines the physical and visual properties of a robot, including its links, joints, and other components.

### URDF Structure

A basic URDF file consists of:
- `<robot>`: Root element containing the entire robot description
- `<link>`: Rigid bodies of the robot
- `<joint>`: Connections between links
- `<material>`: Visual properties
- `<gazebo>`: Simulation-specific properties

## Links

Links represent rigid bodies in a robot. Each link has physical and visual properties:

### Link Properties

```xml
<link name="link_name">
  <!-- Inertial properties for physics simulation -->
  <inertial>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <mass value="1.0"/>
    <inertia ixx="1.0" ixy="0.0" ixz="0.0" iyy="1.0" iyz="0.0" izz="1.0"/>
  </inertial>

  <!-- Visual properties for display -->
  <visual>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <geometry>
      <box size="1 1 1"/>
    </geometry>
    <material name="blue">
      <color rgba="0 0 1 1"/>
    </material>
  </visual>

  <!-- Collision properties for physics -->
  <collision>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <geometry>
      <box size="1 1 1"/>
    </geometry>
  </collision>
</link>
```

### Common Geometry Types

- `<box size="x y z"/>`: Box geometry
- `<cylinder radius="r" length="l"/>`: Cylinder geometry
- `<sphere radius="r"/>`: Sphere geometry
- `<mesh filename="path/to/mesh.stl"/>`: Mesh geometry

## Joints

Joints connect links and define how they can move relative to each other:

### Joint Types

- **revolute**: Rotational joint with limits
- **continuous**: Rotational joint without limits
- **prismatic**: Linear sliding joint
- **fixed**: No movement (rigid connection)
- **floating**: 6 DOF joint (for simulation)
- **planar**: Movement on a plane

### Joint Definition

```xml
<joint name="joint_name" type="revolute">
  <parent link="parent_link"/>
  <child link="child_link"/>
  <origin xyz="0 0 0" rpy="0 0 0"/>
  <axis xyz="0 0 1"/>
  <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
</joint>
```

## Frames

Frames in URDF define coordinate systems attached to links. They are crucial for:

- Transformations between different parts of the robot
- Sensor positioning
- End-effector location
- Robot-world relationships

### TF (Transform) Tree

URDF automatically creates a transform tree based on the joint connections. Each link has its own coordinate frame.

## Humanoid Robot Structure

### Basic Humanoid Skeleton

A typical humanoid robot has the following structure:

```
base_link
├── torso
│   ├── head
│   │   ├── camera
│   │   └── lidar
│   ├── upper_left_arm
│   │   ├── lower_left_arm
│   │   └── left_hand
│   ├── upper_right_arm
│   │   ├── lower_right_arm
│   │   └── right_hand
│   ├── upper_left_leg
│   │   ├── lower_left_leg
│   │   └── left_foot
│   └── upper_right_leg
│       ├── lower_right_leg
│       └── right_foot
```

### Complete Humanoid URDF Example

```xml
<?xml version="1.0"?>
<robot name="simple_humanoid">
  <!-- Base link -->
  <link name="base_link">
    <inertial>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <mass value="10.0"/>
      <inertia ixx="1.0" ixy="0.0" ixz="0.0" iyy="1.0" iyz="0.0" izz="1.0"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <geometry>
        <box size="0.5 0.5 1.0"/>
      </geometry>
      <material name="grey">
        <color rgba="0.5 0.5 0.5 1.0"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 0.5" rpy="0 0 0"/>
      <geometry>
        <box size="0.5 0.5 1.0"/>
      </geometry>
    </collision>
  </link>

  <!-- Torso -->
  <joint name="torso_joint" type="fixed">
    <parent link="base_link"/>
    <child link="torso"/>
    <origin xyz="0 0 1.0" rpy="0 0 0"/>
  </joint>

  <link name="torso">
    <inertial>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <mass value="5.0"/>
      <inertia ixx="0.5" ixy="0.0" ixz="0.0" iyy="0.5" iyz="0.0" izz="0.5"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.3 0.8"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <box size="0.3 0.3 0.8"/>
      </geometry>
    </collision>
  </link>

  <!-- Head -->
  <joint name="head_joint" type="revolute">
    <parent link="torso"/>
    <child link="head"/>
    <origin xyz="0 0 0.4" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-0.5" upper="0.5" effort="10" velocity="1"/>
  </joint>

  <link name="head">
    <inertial>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <mass value="2.0"/>
      <inertia ixx="0.1" ixy="0.0" ixz="0.0" iyy="0.1" iyz="0.0" izz="0.1"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
      <material name="white">
        <color rgba="1 1 1 1"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 0" rpy="0 0 0"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
    </collision>
  </link>

  <!-- Left Arm -->
  <joint name="left_shoulder_joint" type="revolute">
    <parent link="torso"/>
    <child link="upper_left_arm"/>
    <origin xyz="0.2 0 0.2" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="10" velocity="1"/>
  </joint>

  <link name="upper_left_arm">
    <inertial>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <mass value="1.0"/>
      <inertia ixx="0.05" ixy="0.0" ixz="0.0" iyy="0.05" iyz="0.0" izz="0.01"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
      <material name="red">
        <color rgba="1 0 0 1"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 -0.15" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.05" length="0.3"/>
      </geometry>
    </collision>
  </link>

  <joint name="left_elbow_joint" type="revolute">
    <parent link="upper_left_arm"/>
    <child link="lower_left_arm"/>
    <origin xyz="0 0 -0.3" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="10" velocity="1"/>
  </joint>

  <link name="lower_left_arm">
    <inertial>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <mass value="0.8"/>
      <inertia ixx="0.03" ixy="0.0" ixz="0.0" iyy="0.03" iyz="0.0" izz="0.01"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.04" length="0.2"/>
      </geometry>
      <material name="red">
        <color rgba="1 0 0 1"/>
      </material>
    </visual>
    <collision>
      <origin xyz="0 0 -0.1" rpy="0 0 0"/>
      <geometry>
        <cylinder radius="0.04" length="0.2"/>
      </geometry>
    </collision>
  </link>
</robot>
```

## URDF Best Practices

### 1. Proper Inertial Properties

Accurate inertial properties are crucial for physics simulation:

```xml
<inertial>
  <origin xyz="0 0 0" rpy="0 0 0"/>
  <mass value="1.0"/>
  <inertia ixx="0.083" ixy="0" ixz="0" iyy="0.083" iyz="0" izz="0.083"/>
</inertial>
```

### 2. Joint Limits

Always specify appropriate joint limits:

```xml
<limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
```

### 3. Fixed Joints for Rigid Connections

Use fixed joints for parts that don't move relative to each other:

```xml
<joint name="sensor_mount" type="fixed">
  <parent link="head"/>
  <child link="camera_link"/>
  <origin xyz="0.05 0 0" rpy="0 0 0"/>
</joint>
```

## Validation and Testing

### URDF Validation Tools

1. **Check XML syntax**: Use XML validators
2. **URDF parsers**: Use ROS tools to validate structure
3. **Simulation**: Test in Gazebo or RViz

### Common Validation Commands

```bash
# Check URDF syntax
check_urdf my_robot.urdf

# Visualize URDF
urdf_to_graphiz my_robot.urdf
```

## Exercises

### Exercise 1: Simple Link
Create a URDF file with a single link representing a cube.

### Exercise 2: Joint Connection
Create a URDF with two links connected by a revolute joint.

### Exercise 3: Humanoid Arm
Create a simple humanoid arm with shoulder, elbow, and wrist joints.

### Exercise 4: Complete Humanoid
Extend the example to include the complete humanoid structure with legs.

## Advanced Topics

### Xacro for Complex Models

Xacro (XML Macros) allows for more complex URDF models:

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="humanoid_with_xacro">
  <xacro:property name="M_PI" value="3.14159"/>

  <xacro:macro name="simple_link" params="name xyz_length">
    <link name="${name}">
      <visual>
        <geometry>
          <box size="${xyz_length}"/>
        </geometry>
      </visual>
    </link>
  </xacro:macro>

  <xacro:simple_link name="test_link" xyz_length="0.1 0.1 0.1"/>
</robot>
```

### Sensor Integration

Add sensors to your humanoid model:

```xml
<joint name="camera_joint" type="fixed">
  <parent link="head"/>
  <child link="camera_link"/>
  <origin xyz="0.05 0 0" rpy="0 0 0"/>
</joint>

<link name="camera_link">
  <visual>
    <geometry>
      <box size="0.02 0.05 0.02"/>
    </geometry>
  </visual>
</link>

<gazebo reference="camera_link">
  <sensor type="camera" name="camera1">
    <pose>0 0 0 0 0 0</pose>
    <visualize>true</visualize>
    <update_rate>30.0</update_rate>
    <camera name="head_camera">
      <horizontal_fov>1.3962634</horizontal_fov>
      <image>
        <width>800</width>
        <height>800</height>
        <format>R8G8B8</format>
      </image>
      <clip>
        <near>0.02</near>
        <far>300</far>
      </clip>
    </camera>
  </sensor>
</gazebo>
```

## Summary

URDF is fundamental for representing humanoid robots in ROS. Understanding links, joints, and frames is crucial for creating accurate robot models. Properly structured URDF files enable simulation, visualization, and control of humanoid robots. Following best practices ensures reliable performance in both simulation and real-world applications.