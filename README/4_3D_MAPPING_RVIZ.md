# 3D Mapping + RViz2 Guide

## What the HP60C gives you
The camera publishes a live 3D point cloud from the depth sensor.
No extra software needed — it's ready the moment the camera starts.

## Point cloud topic
```
/ascamera_hp60c/camera_publisher/depth0/points   (sensor_msgs/PointCloud2)
```

## Open RViz2 with pre-configured layout
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
ros2 run rviz2 rviz2 -d ~/Desktop/ankit/rviz/hp60c.rviz
```

## RViz2 panels configured
| Panel name | Topic | Shows |
|---|---|---|
| PointCloud2 (3D Map) | `/depth0/points` | Live 3D point cloud of the scene |
| RGB Image | `/rgb0/image` | Color camera feed |
| Depth Image | `/depth0/image_raw` | Grayscale depth map |
| Object Detection | `/object_detection/image` | Detection with bounding boxes |

## Navigating the 3D view
- **Left click + drag** — rotate
- **Middle click + drag** — pan
- **Scroll wheel** — zoom
- **R** — reset view to origin

## Fixed frame
The coordinate frame is: `ascamera_hp60c_camera_link_0`
All 3D data is referenced to this frame.

---

## OctoMap (persistent 3D voxel map) — optional
If you want a persistent occupancy map (not just live point cloud):

### Install
```bash
sudo apt install -y ros-humble-octomap ros-humble-octomap-server
```

### Run
```bash
# Terminal 1: camera
bash ~/Desktop/ankit/run_camera.sh

# Terminal 2: octomap server
source /opt/ros/humble/setup.bash
ros2 run octomap_server octomap_server_node \
  --ros-args \
  -p frame_id:=ascamera_hp60c_camera_link_0 \
  -p resolution:=0.05 \
  -r cloud_in:=/ascamera_hp60c/camera_publisher/depth0/points

# Terminal 3: RViz2
# Add display: OccupancyGrid, topic: /projected_map
```

---

## Depth image explained
- Pixel value = distance in millimeters (uint16)
- White = far, Black = close (in default colormap)
- Invalid/no-return pixels = 0

## Camera intrinsics (from ascam.yaml)
```
fx = 608.40  fy = 611.21   (focal length in pixels)
cx = 328.30  cy = 226.46   (optical center)
Image size: 640 × 480
```
