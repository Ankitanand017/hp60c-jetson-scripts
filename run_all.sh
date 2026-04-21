#!/bin/bash
# Launches camera + detection + RViz2 in separate terminals
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42

DIR="$(dirname "$0")"

gnome-terminal --title="HP60C Camera"    -- bash -c "source $DIR/run_camera.sh; exec bash"
sleep 4
gnome-terminal --title="Object Detection" -- bash -c "source $DIR/run_detection.sh; exec bash"
sleep 2
gnome-terminal --title="RViz2"           -- bash -c "source $DIR/run_rviz.sh; exec bash"
