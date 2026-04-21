# 3D Mapping with RTAB-Map

## What it does
RTAB-Map builds a **persistent 3D map** of the environment using the HP60C's
RGB + depth streams. Move the camera around a room and it stitches a full 3D map.

## Install (one time)
```bash
sudo apt install ros-humble-rtabmap-ros
```

## Run 3D mapping
```bash
bash ~/Desktop/ankit/run_3d_mapping.sh
```
This opens: camera + RTAB-Map + its own 3D viewer.

**Move the camera slowly** — 2–3 cm/s. Fast movement causes tracking failure.

## What you see
- **RTAB-Map viewer**: live 3D point cloud map building in real time
- Green path = camera trajectory
- Colored points = mapped 3D scene

## Map is saved automatically to
```
~/.ros/rtabmap.db
```

## Reload a saved map (localization mode)
```bash
source /opt/ros/humble/setup.bash
source /home/ankit/hp60c_ws/install/setup.bash
export ROS_DOMAIN_ID=42
ros2 launch ~/Desktop/ankit/launch/rtabmap_3d_mapping.launch.py localization:=true
```

## View map in RViz2
Add these displays:
| Display type | Topic |
|---|---|
| PointCloud2 | `/rtabmap/cloud_map` |
| OccupancyGrid | `/rtabmap/grid_map` |
| Path | `/rtabmap/mapPath` |
| Marker | `/rtabmap/landmarks` |

## Tip: combine detection + mapping
Run in separate terminals simultaneously:
```
Terminal 1: bash run_camera.sh
Terminal 2: python3 object_detection/yolov8_detection_node.py
Terminal 3: ros2 launch launch/rtabmap_3d_mapping.launch.py
```
