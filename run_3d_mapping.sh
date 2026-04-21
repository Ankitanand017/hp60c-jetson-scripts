#!/bin/bash
# Start HP60C camera + RTAB-Map 3D mapping
# Move the camera slowly around the room to build the 3D map
# The map is saved to ~/.ros/rtabmap.db

source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42

echo "[3D Mapping] Starting camera..."
gnome-terminal --title="Camera" -- bash -c "
  source /opt/ros/humble/setup.bash
  source /home/ankit/hp60c_ws/install/setup.bash
  export ROS_DOMAIN_ID=42
  ros2 launch ascamera hp60c.launch.py; exec bash"

sleep 6

echo "[3D Mapping] Starting RTAB-Map..."
gnome-terminal --title="RTAB-Map 3D" -- bash -c "
  source /opt/ros/humble/setup.bash
  source /home/ankit/hp60c_ws/install/setup.bash
  export ROS_DOMAIN_ID=42
  ros2 launch $(dirname "$0")/launch/rtabmap_3d_mapping.launch.py; exec bash"

echo ""
echo "Move the camera slowly to build the 3D map."
echo "Map saved to: ~/.ros/rtabmap.db"
echo "Re-open saved map: ros2 launch ... localization:=true"
