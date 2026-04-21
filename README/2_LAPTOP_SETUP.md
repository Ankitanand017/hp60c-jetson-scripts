# Laptop Setup — View HP60C Feeds Over WiFi

## Requirements
- Laptop and Jetson on the **same WiFi network**
- ROS2 Humble installed on laptop
- `ROS_DOMAIN_ID=42` set on both machines

---

## Step 1: Install ROS2 Humble on laptop (if not done)
```bash
# Ubuntu 22.04
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
  http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
  | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
sudo apt update && sudo apt install -y ros-humble-desktop
```

## Step 2: Set same domain ID on laptop
```bash
echo "export ROS_DOMAIN_ID=42" >> ~/.bashrc
source ~/.bashrc
source /opt/ros/humble/setup.bash
```

## Step 3: Check Jetson IP
Run on Jetson:
```bash
hostname -I
# e.g. 192.168.1.105
```

## Step 4: Verify laptop sees Jetson topics
```bash
# On laptop — Jetson must already be running camera + detection
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=42
ros2 topic list
```
You should see all `/ascamera_hp60c/...` and `/object_detection/image` topics.

---

## View feeds on laptop

### RGB image
```bash
ros2 run rqt_image_view rqt_image_view
# Then select: /ascamera_hp60c/camera_publisher/rgb0/image
```

### Object detection output
```bash
ros2 run rqt_image_view rqt_image_view
# Then select: /object_detection/image
```

### All feeds in RViz2 (copy rviz config from Jetson first)
```bash
scp ankit@JETSON_IP:~/Desktop/ankit/rviz/hp60c.rviz ~/hp60c.rviz
ros2 run rviz2 rviz2 -d ~/hp60c.rviz
```

### View point cloud
```bash
ros2 run rviz2 rviz2
# Add > PointCloud2 > Topic: /ascamera_hp60c/camera_publisher/depth0/points
```

---

## If topics are NOT visible on laptop
WiFi routers often block DDS multicast. Fix with CycloneDDS:

```bash
# On BOTH Jetson and laptop:
sudo apt install -y ros-humble-rmw-cyclonedds-cpp
echo "export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp" >> ~/.bashrc
source ~/.bashrc
```

Then on BOTH machines create `/etc/cyclone_dds.xml`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<CycloneDDS>
  <Domain>
    <General>
      <NetworkInterfaceAddress>auto</NetworkInterfaceAddress>
      <AllowMulticast>true</AllowMulticast>
    </General>
  </Domain>
</CycloneDDS>
```
```bash
echo "export CYCLONEDDS_URI=file:///etc/cyclone_dds.xml" >> ~/.bashrc
source ~/.bashrc
```

---

## Bandwidth tip
Point cloud is heavy. If WiFi is slow, disable it in RViz or reduce camera FPS:
- Edit `/home/ankit/hp60c_ws/src/ascamera/launch/hp60c.launch.py`
- Change `{'fps': 25}` to `{'fps': 10}`
- Rebuild: `cd /home/ankit/hp60c_ws && bash build.sh`
