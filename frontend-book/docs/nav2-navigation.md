---
id: nav2-navigation
title: Nav2 Navigation Concepts
sidebar_label: Nav2 Navigation Concepts
---

# Nav2 Navigation Concepts

Navigation2 (Nav2) is the next-generation navigation stack for ROS 2, designed to provide reliable and efficient path planning and navigation capabilities for mobile robots. It builds upon the lessons learned from ROS 1's navigation stack with improved architecture, performance, and features.

## Introduction to Nav2

Nav2 is a comprehensive navigation system that provides:
- **Global Path Planning**: Computing optimal paths from start to goal
- **Local Path Planning**: Real-time obstacle avoidance and trajectory generation
- **Map Management**: Handling static and costmaps for navigation
- **Behavior Trees**: Flexible and configurable navigation behaviors
- **Lifecycle Management**: Proper component state management
- **Plugin Architecture**: Extensible framework for custom components

### Key Features

- **Behavior Tree Architecture**: Uses behavior trees for flexible navigation logic
- **Lifecycle Nodes**: Proper component lifecycle management
- **Improved Performance**: Optimized algorithms and data structures
- **Better Recovery**: Enhanced recovery behaviors for challenging situations
- **Extensible Framework**: Plugin-based architecture for customization
- **Simulation Support**: Integrated with Gazebo and Isaac Sim

## Nav2 Architecture

### Core Components

The Nav2 stack consists of several key components that work together:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Navigation    │    │   Planner       │    │   Controller    │
│   Server        │◄───┤   Server        │◄───┤   Server        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Recovery      │    │   BT Navigator  │    │   Velocity      │
│   Server        │    │                 │    │   Smoother      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Map Server    │    │   Behavior      │    │   Waypoint      │
│                 │    │   Server        │    │   Follower      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Navigation Server

The Navigation Server is the main entry point that coordinates all navigation activities:

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionServer

class NavigationServer(Node):
    def __init__(self):
        super().__init__('navigation_server')

        # Action server for navigation
        self.navigation_action_server = ActionServer(
            self,
            NavigateToPose,
            'navigate_to_pose',
            self.execute_navigate_to_pose
        )

    def execute_navigate_to_pose(self, goal_handle):
        """Execute navigation to a specific pose"""
        goal = goal_handle.request.pose

        # Plan path to goal
        path = self.plan_path_to_pose(goal)

        if not path:
            goal_handle.abort()
            return NavigateToPose.Result()

        # Follow the path
        result = self.follow_path(path)

        if result.success:
            goal_handle.succeed()
        else:
            goal_handle.abort()

        return result

def main(args=None):
    rclpy.init(args=args)
    nav_server = NavigationServer()
    rclpy.spin(nav_server)
    nav_server.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Behavior Trees in Nav2

### Behavior Tree Fundamentals

Behavior trees provide a flexible way to define navigation logic:

```xml
<!-- Example Nav2 Behavior Tree -->
<root main_tree_to_execute="MainTree">
    <BehaviorTree ID="MainTree">
        <PipelineSequence name="NavigateWithReplanning">
            <RateController hz="1.0">
                <ComputePathToPose goal="{goal}" path="{path}" planner_id="GridBased"/>
            </RateController>
            <FollowPath path="{path}" controller_id="FollowPath"/>
        </PipelineSequence>
    </BehaviorTree>
</root>
```

### Behavior Tree Nodes

Nav2 provides various behavior tree nodes:

- **PipelineSequence**: Executes children in sequence until one fails
- **ReactiveSequence**: Continuously re-evaluates conditions
- **RateController**: Limits execution frequency
- **DistanceController**: Triggers based on distance traveled
- **TimeController**: Triggers based on elapsed time

### Custom Behavior Trees

```xml
<!-- Custom behavior tree with recovery behaviors -->
<root main_tree_to_execute="MainTree">
    <BehaviorTree ID="MainTree">
        <ReactiveFallback name="NavigateWithRecovery">
            <PipelineSequence name="Navigate">
                <RateController hz="1.0">
                    <ComputePathToPose goal="{goal}" path="{path}" planner_id="GridBased"/>
                </RateController>
                <FollowPath path="{path}" controller_id="FollowPath"/>
            </PipelineSequence>
            <ReactiveSequence name="Recovery">
                <ClearEntireCostmap name="ClearGlobalCostmap" service_name="global_costmap/clear_entirely_global_costmap"/>
                <ClearEntireCostmap name="ClearLocalCostmap" service_name="local_costmap/clear_entirely_local_costmap"/>
                <Spin spin_dist="1.57"/>
                <Wait wait_duration="5"/>
            </ReactiveSequence>
        </ReactiveFallback>
    </BehaviorTree>
</root>
```

## Path Planning

### Global Path Planners

Nav2 supports various global path planning algorithms:

#### A* Planner

```cpp
// A* planner implementation
#include <nav2_core/global_planner.hpp>
#include <nav2_costmap_2d/costmap_2d_ros.hpp>

class AStarPlanner : public nav2_core::GlobalPlanner
{
public:
    void configure(
        const rclcpp_lifecycle::LifecycleNode::SharedPtr & node,
        std::string name,
        const std::shared_ptr<tf2_ros::Buffer> & tf,
        std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros) override
    {
        node_ = node;
        name_ = name;
        tf_ = tf;
        costmap_ = costmap_ros->getCostmap();
        global_frame_ = costmap_ros->getGlobalFrameID();
    }

    void cleanup() override {}

    void activate() override {}

    void deactivate() override {}

    nav2_msgs::msg::Path createPlan(
        const geometry_msgs::msg::PoseStamped & start,
        const geometry_msgs::msg::PoseStamped & goal) override
    {
        nav2_msgs::msg::Path path;

        // Implement A* algorithm
        std::vector<geometry_msgs::msg::PoseStamped> poses;

        // ... A* path planning logic ...

        path.poses = poses;
        path.header.frame_id = global_frame_;
        path.header.stamp = node_->now();

        return path;
    }

private:
    rclcpp_lifecycle::LifecycleNode::SharedPtr node_;
    std::string name_;
    std::shared_ptr<tf2_ros::Buffer> tf_;
    nav2_costmap_2d::Costmap2D * costmap_;
    std::string global_frame_;
};
```

#### Dijkstra Planner

```cpp
// Dijkstra planner implementation
class DijkstraPlanner : public nav2_core::GlobalPlanner
{
public:
    nav2_msgs::msg::Path createPlan(
        const geometry_msgs::msg::PoseStamped & start,
        const geometry_msgs::msg::PoseStamped & goal) override
    {
        nav2_msgs::msg::Path path;

        // Implement Dijkstra's algorithm
        // ... Dijkstra path planning logic ...

        return path;
    }
};
```

### Local Path Planners

Local planners handle real-time obstacle avoidance:

#### Trajectory Rollout

```cpp
// Local trajectory planner
#include <nav2_core/controller.hpp>

class TrajectoryPlanner : public nav2_core::Controller
{
public:
    void configure(
        const rclcpp_lifecycle::LifecycleNode::SharedPtr & node,
        std::string name,
        const std::shared_ptr<tf2_ros::Buffer> & tf,
        std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros) override
    {
        // Configuration logic
    }

    void setPlan(const nav_msgs::msg::Path & path) override
    {
        global_plan_ = path;
    }

    geometry_msgs::msg::TwistStamped computeVelocityCommands(
        const geometry_msgs::msg::PoseStamped & pose,
        const geometry_msgs::msg::Twist & velocity) override
    {
        geometry_msgs::msg::TwistStamped cmd_vel;

        // Generate trajectory candidates
        std::vector<Trajectory> trajectories = generateTrajectories(
            pose.pose, velocity
        );

        // Score trajectories based on costmap
        Trajectory best_trajectory = scoreTrajectories(trajectories);

        // Convert to velocity command
        cmd_vel.twist = best_trajectory.velocity;
        cmd_vel.header.stamp = node_->now();

        return cmd_vel;
    }

private:
    nav_msgs::msg::Path global_plan_;

    std::vector<Trajectory> generateTrajectories(
        const geometry_msgs::msg::Pose & pose,
        const geometry_msgs::msg::Twist & vel)
    {
        // Generate possible trajectories
        std::vector<Trajectory> trajectories;

        // ... trajectory generation logic ...

        return trajectories;
    }

    Trajectory scoreTrajectories(const std::vector<Trajectory> & trajectories)
    {
        // Score trajectories based on costmap values
        // ... scoring logic ...

        return best_trajectory;
    }
};
```

## Costmap Management

### Static and Local Costmaps

Costmaps represent obstacles and navigation costs:

```yaml
# Example costmap configuration
global_costmap:
  global_frame: map
  robot_base_frame: base_link
  update_frequency: 1.0
  publish_frequency: 1.0
  static_map: true
  rolling_window: false
  resolution: 0.05
  inflation_radius: 0.55
  plugins:
    - {name: static_layer, type: "nav2_costmap_2d::StaticLayer"}
    - {name: obstacle_layer, type: "nav2_costmap_2d::ObstacleLayer"}
    - {name: inflation_layer, type: "nav2_costmap_2d::InflationLayer"}

local_costmap:
  global_frame: odom
  robot_base_frame: base_link
  update_frequency: 5.0
  publish_frequency: 2.0
  static_map: false
  rolling_window: true
  width: 3
  height: 3
  resolution: 0.05
  inflation_radius: 0.35
  plugins:
    - {name: obstacle_layer, type: "nav2_costmap_2d::ObstacleLayer"}
    - {name: voxel_layer, type: "nav2_costmap_2d::VoxelLayer"}
    - {name: inflation_layer, type: "nav2_costmap_2d::InflationLayer"}
```

### Costmap Layers

```cpp
// Custom costmap layer example
#include <nav2_costmap_2d/costmap_layer.hpp>

class CustomLayer : public nav2_costmap_2d::CostmapLayer
{
public:
    void onInitialize() override
    {
        // Initialize custom layer
        current_ = true;
        first_time_ = true;
    }

    void updateBounds(
        double robot_x, double robot_y, double robot_yaw,
        double * min_x, double * min_y, double * max_x, double * max_y) override
    {
        // Update bounds based on custom logic
        *min_x = std::min(*min_x, custom_min_x_);
        *min_y = std::min(*min_y, custom_min_y_);
        *max_x = std::max(*max_x, custom_max_x_);
        *max_y = std::max(*max_y, custom_max_y_);
    }

    void updateCosts(
        nav2_costmap_2d::Costmap2D & master_grid,
        int min_i, int min_j, int max_i, int max_j) override
    {
        // Update costs in master grid
        for (int j = min_j; j < max_j; j++) {
            for (int i = min_i; i < max_i; i++) {
                int index = getIndex(i, j);
                unsigned char old_cost = master_grid.getCost(i, j);
                unsigned char new_cost = getCustomCost(i, j);

                if (old_cost == nav2_costmap_2d::FREE_SPACE) {
                    master_grid.setCost(i, j, new_cost);
                }
            }
        }
    }

private:
    double custom_min_x_, custom_min_y_, custom_max_x_, custom_max_y_;
    bool first_time_;
};
```

## Recovery Behaviors

### Built-in Recovery Behaviors

Nav2 provides several recovery behaviors:

#### Spin Recovery

```cpp
// Spin recovery behavior
class Spin : public nav2_behavior_tree::BTActionNode<nav2_msgs::action::Spin>
{
public:
    Spin(
        const std::string & xml_tag_name,
        const std::string & action_name,
        const BT::NodeConfiguration & conf)
    : nav2_behavior_tree::BTActionNode<nav2_msgs::action::Spin>(
        xml_tag_name, action_name, conf)
    {
    }

    void on_tick() override
    {
        // Get spin parameters from blackboard
        double spin_dist = 0.0;
        getInput("spin_dist", spin_dist);

        // Create spin goal
        goal_.target_yaw = spin_dist;
    }

    BT::NodeStatus on_success() override
    {
        return BT::NodeStatus::SUCCESS;
    }
};
```

#### BackUp Recovery

```cpp
// BackUp recovery behavior
class BackUp : public nav2_behavior_tree::BTActionNode<nav2_msgs::action::BackUp>
{
public:
    BackUp(
        const std::string & xml_tag_name,
        const std::string & action_name,
        const BT::NodeConfiguration & conf)
    : nav2_behavior_tree::BTActionNode<nav2_msgs::action::BackUp>(
        xml_tag_name, action_name, conf)
    {
    }

    void on_tick() override
    {
        // Get backup parameters
        double backup_dist = 0.0;
        double backup_speed = 0.0;

        getInput("backup_dist", backup_dist);
        getInput("backup_speed", backup_speed);

        // Create backup goal
        goal_.target.x = backup_dist;
        goal_.target.y = 0.0;
        goal_.target.z = 0.0;
        goal_.speed = backup_speed;
    }
};
```

## Isaac Sim Integration

### Nav2 with Isaac Sim

Nav2 integrates seamlessly with Isaac Sim for simulation-based navigation testing:

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
import numpy as np

class IsaacSimNav2Bridge(Node):
    def __init__(self):
        super().__init__('isaac_sim_nav2_bridge')

        # Publishers for Isaac Sim
        self.cmd_vel_pub = self.create_publisher(
            Twist, '/diffdrive_base_controller/cmd_vel_unstamped', 10
        )

        # Subscribers from Isaac Sim
        self.odom_sub = self.create_subscription(
            Odometry, '/diffdrive_base_controller/odom', self.odom_callback, 10
        )

        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10
        )

    def odom_callback(self, msg):
        # Publish odometry to Nav2
        # Convert Isaac Sim odometry to Nav2 format
        pass

    def scan_callback(self, msg):
        # Process LIDAR data for Nav2 costmaps
        # Convert Isaac Sim scan to Nav2 format
        pass

    def cmd_vel_callback(self, msg):
        # Forward Nav2 commands to Isaac Sim
        self.cmd_vel_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    bridge = IsaacSimNav2Bridge()

    # Subscribe to Nav2 velocity commands
    nav_cmd_sub = bridge.create_subscription(
        Twist, '/cmd_vel', bridge.cmd_vel_callback, 10
    )

    rclpy.spin(bridge)
    bridge.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Isaac ROS Navigation Integration

```yaml
# Isaac ROS Nav2 integration configuration
isaac_ros_nav2:
  ros__parameters:
    # Navigation parameters
    planner_frequency: 1.0
    controller_frequency: 20.0
    recovery_enabled: true
    max_planning_retries: 5

    # Isaac-specific parameters
    use_gpu_costmap: true
    gpu_costmap_resolution: 0.05
    gpu_costmap_width: 100
    gpu_costmap_height: 100

    # Performance parameters
    use_gpu_planner: true
    use_gpu_controller: true
    max_robot_velocity: [1.0, 0.0, 1.0]  # [x, y, theta]
```

## Performance Optimization

### Navigation Performance Metrics

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from std_msgs.msg import Float32

class NavigationPerformanceMonitor(Node):
    def __init__(self):
        super().__init__('navigation_performance_monitor')

        self.action_client = ActionClient(
            self, NavigateToPose, 'navigate_to_pose'
        )

        self.performance_pub = self.create_publisher(
            Float32, 'navigation_performance', 10
        )

        self.start_time = None
        self.path_length = 0.0

    def execute_navigation(self, goal_pose):
        """Execute navigation and monitor performance"""
        self.start_time = self.get_clock().now()

        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = goal_pose

        future = self.action_client.send_goal_async(goal_msg)
        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        """Handle navigation result and calculate performance"""
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal rejected')
            return

        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)

    def result_callback(self, future):
        """Calculate and publish performance metrics"""
        result = future.result().result

        end_time = self.get_clock().now()
        duration = (end_time - self.start_time).nanoseconds / 1e9  # seconds

        # Calculate performance metrics
        success_rate = 1.0 if result.result == result.result.SUCCEEDED else 0.0
        efficiency = self.path_length / duration if duration > 0 else 0.0

        # Publish performance score
        perf_msg = Float32()
        perf_msg.data = success_rate * efficiency
        self.performance_pub.publish(perf_msg)
```

### GPU-Accelerated Navigation

```cpp
// GPU-accelerated path planning
#include <cuda_runtime.h>

class GpuPathPlanner
{
public:
    GpuPathPlanner(int width, int height) : width_(width), height_(height)
    {
        // Allocate GPU memory for costmap
        cudaMalloc(&gpu_costmap_, width_ * height_ * sizeof(unsigned char));
        cudaMalloc(&gpu_path_, width_ * height_ * sizeof(int));

        // Create CUDA streams
        cudaStreamCreate(&planning_stream_);
    }

    bool planPathOnGpu(
        const std::vector<unsigned char>& costmap,
        const geometry_msgs::msg::Point& start,
        const geometry_msgs::msg::Point& goal,
        std::vector<geometry_msgs::msg::Point>& path)
    {
        // Copy costmap to GPU
        cudaMemcpyAsync(gpu_costmap_, costmap.data(),
                       costmap.size(), cudaMemcpyHostToDevice,
                       planning_stream_);

        // Launch GPU path planning kernel
        dim3 blockSize(16, 16);
        dim3 gridSize((width_ + blockSize.x - 1) / blockSize.x,
                     (height_ + blockSize.y - 1) / blockSize.y);

        gpuPathPlanningKernel<<<gridSize, blockSize, 0, planning_stream_>>>(
            gpu_costmap_, gpu_path_, width_, height_,
            start.x, start.y, goal.x, goal.y
        );

        // Copy result back
        std::vector<int> gpu_result(width_ * height_);
        cudaMemcpyAsync(gpu_result.data(), gpu_path_,
                       width_ * height_ * sizeof(int),
                       cudaMemcpyDeviceToHost, planning_stream_);

        cudaStreamSynchronize(planning_stream_);

        // Convert GPU result to path
        convertToPath(gpu_result, path);

        return true;
    }

private:
    unsigned char* gpu_costmap_;
    int* gpu_path_;
    int width_, height_;
    cudaStream_t planning_stream_;
};

// CUDA kernel for path planning
__global__ void gpuPathPlanningKernel(
    unsigned char* costmap, int* path, int width, int height,
    float start_x, float start_y, float goal_x, float goal_y)
{
    int x = blockIdx.x * blockDim.x + threadIdx.x;
    int y = blockIdx.y * blockDim.y + threadIdx.y;

    if (x < width && y < height) {
        int idx = y * width + x;

        // GPU-accelerated path planning logic
        // ... A* or Dijkstra implementation on GPU ...
    }
}
```

## Navigation Safety and Reliability

### Safety Considerations

```python
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool

class NavigationSafetyMonitor(Node):
    def __init__(self):
        super().__init__('navigation_safety_monitor')

        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10
        )

        self.cmd_vel_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10
        )

        self.emergency_stop_pub = self.create_publisher(
            Bool, '/emergency_stop', 10
        )

        self.safety_distance = 0.5  # meters
        self.is_safe = True

    def scan_callback(self, msg):
        """Monitor scan data for safety"""
        min_distance = min([r for r in msg.ranges if not np.isnan(r)])

        if min_distance < self.safety_distance:
            self.trigger_emergency_stop()
        else:
            self.is_safe = True

    def cmd_vel_callback(self, msg):
        """Monitor velocity commands for safety"""
        if not self.is_safe:
            # Override with stop command
            stop_cmd = Twist()
            self.emergency_stop_pub.publish(Bool(data=True))

    def trigger_emergency_stop(self):
        """Trigger emergency stop"""
        self.is_safe = False
        self.emergency_stop_pub.publish(Bool(data=True))
        self.get_logger().warn('Emergency stop triggered - obstacle too close!')
```

## Best Practices

### Navigation System Design

1. **Parameter Tuning**: Carefully tune navigation parameters for your robot and environment
2. **Costmap Configuration**: Properly configure costmap layers and inflation
3. **Recovery Behaviors**: Implement appropriate recovery behaviors for your use case
4. **Safety Margins**: Set appropriate safety margins in costmaps
5. **Performance Monitoring**: Continuously monitor navigation performance

### Integration Considerations

1. **Coordinate Frames**: Ensure proper TF tree setup for navigation
2. **Sensor Fusion**: Integrate multiple sensors for robust navigation
3. **Localization**: Ensure accurate localization for reliable navigation
4. **Map Quality**: Use high-quality maps for better navigation performance
5. **Simulation Testing**: Test navigation behaviors in simulation before deployment

## Exercises

### Exercise 1: Basic Navigation Setup
Configure and run Nav2 with a simple robot in simulation.

### Exercise 2: Custom Behavior Tree
Create a custom behavior tree with specific navigation logic.

### Exercise 3: Performance Optimization
Optimize navigation parameters for your specific robot and environment.

## Summary

Nav2 provides a comprehensive and flexible navigation framework for ROS 2 robots. Its behavior tree architecture allows for complex navigation logic while its plugin-based design enables customization for specific applications. When integrated with Isaac Sim and Isaac ROS, Nav2 provides a complete solution for developing, testing, and deploying navigation systems for humanoid and other mobile robots. Understanding Nav2 concepts is crucial for implementing reliable and efficient autonomous navigation capabilities in robotics applications.