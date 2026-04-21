# Jetson Setup — HP60C Camera + Object Detection

## One-time setup (already done)

### 1. Install dependencies
```bash
sudo apt-get install -y python3-colcon-common-extensions
```

### 2. USB udev rules (plug-and-play after this)
```bash
cd /home/ankit/hp60c_ws/src/ascamera/scripts
chmod +x create_udev_rules.sh && sudo ./create_udev_rules.sh
```

### 3. Build workspace
```bash
cd /home/ankit/hp60c_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install --packages-skip ros2_orbslam yahboomcar_slam yahboomcar_kcftracker
```

### 4. Model (already downloaded)
- Location: `/home/ankit/hp60c_ws/src/yahboomcar_visual/detection/frozen_inference_graph.pb`
- Symlinked to: `~/Desktop/ankit/object_detection/models/`

---

## Every time you boot — run in order

### Terminal 1: Start camera
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
ros2 launch ascamera hp60c.launch.py
```

### Terminal 2: Start object detection
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
ros2 run yahboomcar_visual object_detection_node
```
> A window titled **"HP60C Object Detection"** will open with bounding boxes.

### Terminal 3: Start RViz2 (RGB + Depth + 3D point cloud + detection)
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
ros2 run rviz2 rviz2 -d ~/Desktop/ankit/rviz/hp60c.rviz
```

### OR — launch everything at once
```bash
bash ~/Desktop/ankit/run_all.sh
```

---

## Verify it's working
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42

# List all active topics
ros2 topic list

# Check detection output FPS
ros2 topic hz /object_detection/image

# Check camera RGB FPS
ros2 topic hz /ascamera_hp60c/camera_publisher/rgb0/image
```

### Expected topics when everything is running
```
/ascamera_hp60c/camera_publisher/depth0/camera_info
/ascamera_hp60c/camera_publisher/depth0/image_raw
/ascamera_hp60c/camera_publisher/depth0/points
/ascamera_hp60c/camera_publisher/rgb0/camera_info
/ascamera_hp60c/camera_publisher/rgb0/image
/object_detection/image
```

---

## Key file locations
| What | Path |
|---|---|
| Camera driver source | `/home/ankit/hp60c_ws/src/ascamera/` |
| Camera launch file | `/home/ankit/hp60c_ws/src/ascamera/launch/hp60c.launch.py` |
| Detection node | `/home/ankit/hp60c_ws/src/yahboomcar_visual/yahboomcar_visual/object_detection_node.py` |
| Detection node (copy) | `~/Desktop/ankit/object_detection/object_detection_node.py` |
| Model weights | `/home/ankit/hp60c_ws/src/yahboomcar_visual/detection/frozen_inference_graph.pb` |
| RViz config | `~/Desktop/ankit/rviz/hp60c.rviz` |
| Full launch | `~/Desktop/ankit/launch/hp60c_full.launch.py` |
