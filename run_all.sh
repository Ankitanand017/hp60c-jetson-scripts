#!/bin/bash
# Launches camera + depth colorizer + RViz2
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42

DIR="$(dirname "$(realpath "$0")")"

echo "Starting camera..."
gnome-terminal --title="HP60C Camera" -- bash -c "
  source /opt/ros/humble/setup.bash
  source /home/ankit/hp60c_ws/install/setup.bash
  export ROS_DOMAIN_ID=42
  ros2 launch ascamera hp60c.launch.py
  exec bash"

sleep 7

echo "Starting depth colorizer..."
gnome-terminal --title="Depth Colorizer" -- bash -c "
  source /opt/ros/humble/setup.bash
  source /home/ankit/hp60c_ws/install/setup.bash
  export ROS_DOMAIN_ID=42
  python3 $DIR/object_detection/depth_colorizer_node.py
  exec bash"

sleep 2

echo "Starting RViz2..."
gnome-terminal --title="RViz2" -- bash -c "
  source /opt/ros/humble/setup.bash
  source /home/ankit/hp60c_ws/install/setup.bash
  export ROS_DOMAIN_ID=42
  ros2 run rviz2 rviz2 -d $DIR/rviz/hp60c.rviz
  exec bash"

echo ""
echo "To add object detection:  bash ~/Desktop/ankit/run_detection.sh"
