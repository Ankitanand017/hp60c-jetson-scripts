#!/bin/bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
echo "[HP60C] Starting depth colorizer (JET colormap)..."
python3 ~/Desktop/ankit/object_detection/depth_colorizer_node.py
