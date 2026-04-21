#!/bin/bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
RVIZ_CONFIG="$(dirname "$0")/rviz/hp60c.rviz"
echo "[HP60C] Starting RViz2 — RGB + Depth + 3D Point Cloud + Detection..."
ros2 run rviz2 rviz2 -d "$RVIZ_CONFIG"
