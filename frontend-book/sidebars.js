// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    {
      type: 'doc',
      id: 'intro',
      label: 'Introduction',
    },
    {
      type: 'category',
      label: 'Module 1: The Robotic Nervous System (ROS 2)',
      collapsed: false,
      items: [
        {
          type: 'doc',
          id: 'ros2-fundamentals',
          label: 'ROS 2 Nodes, Topics & Services',
        },
        {
          type: 'doc',
          id: 'python-ros2-agents',
          label: 'Python Agents with rclpy',
        },
        {
          type: 'doc',
          id: 'humanoid-urdf',
          label: 'Humanoid Modeling with URDF',
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 2: The Digital Twin (Gazebo & Unity)',
      collapsed: false,
      items: [
        {
          type: 'doc',
          id: 'gazebo-physics-simulation',
          label: 'Physics Simulation in Gazebo',
        },
        {
          type: 'doc',
          id: 'unity-robot-interaction',
          label: 'Human-Robot Interaction in Unity',
        },
        {
          type: 'doc',
          id: 'sensor-simulation',
          label: 'Simulating Sensors (LiDAR, Cameras, IMUs)',
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 3: The AI-Robot Brain (NVIDIA Isaac)',
      collapsed: false,
      items: [
        {
          type: 'doc',
          id: 'isaac-sim-basics',
          label: 'Isaac Sim: Photorealistic Simulation',
        },
        {
          type: 'doc',
          id: 'isaac-ros-vslam',
          label: 'Isaac ROS: Visual SLAM',
        },
        {
          type: 'doc',
          id: 'nav2-navigation',
          label: 'Nav2: Path Planning for Humanoids',
        },
      ],
    },
    {
      type: 'category',
      label: 'Module 4: Vision-Language-Action (VLA)',
      collapsed: false,
      items: [
        {
          type: 'doc',
          id: 'voice-to-action',
          label: 'Voice-to-Action (OpenAI Whisper)',
        },
        {
          type: 'doc',
          id: 'cognitive-planning',
          label: 'Cognitive Planning with LLMs',
        },
        {
          type: 'doc',
          id: 'capstone-project',
          label: 'Capstone Project: Autonomous Humanoid',
        },
      ],
    },
  ],
};

module.exports = sidebars;