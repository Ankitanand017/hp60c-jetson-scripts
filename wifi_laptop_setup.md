# WiFi Streaming — Jetson → Laptop

## How it works
ROS2 uses DDS multicast. Both devices on the same WiFi with the same
`ROS_DOMAIN_ID` automatically discover each other — no extra software needed.

## Jetson setup (already in run_*.sh scripts)
```bash
export ROS_DOMAIN_ID=42
```

## Laptop setup (run on your laptop)
```bash
# Install ROS2 Humble on laptop first, then:
export ROS_DOMAIN_ID=42
source /opt/ros/humble/setup.bash

# Verify Jetson topics are visible
ros2 topic list

# View RGB feed
ros2 run rqt_image_view rqt_image_view /ascamera_hp60c/camera_publisher/rgb0/image

# View detection feed
ros2 run rqt_image_view rqt_image_view /object_detection/image

# Open full RViz on laptop
ros2 run rviz2 rviz2 -d ~/Desktop/ankit/rviz/hp60c.rviz
```

## If topics are not visible on laptop
DDS multicast can be blocked by WiFi routers. Fix with:
```bash
# On BOTH Jetson and laptop:
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
sudo apt install ros-humble-rmw-cyclonedds-cpp  # if not installed
```

Or use FastDDS with unicast — add to both machines:
```xml
<!-- ~/fastdds_unicast.xml -->
<?xml version="1.0" encoding="UTF-8"?>
<profiles xmlns="http://www.eprosima.com/XMLSchemas/fastRTPS_Profiles">
  <transport_descriptors>
    <transport_descriptor>
      <transport_id>UDPv4Transport</transport_id>
      <type>UDPv4</type>
    </transport_descriptor>
  </transport_descriptors>
  <participant profile_name="unicast_connection" is_default_profile="true">
    <rtps>
      <userTransports>
        <transport_id>UDPv4Transport</transport_id>
      </userTransports>
      <useBuiltinTransports>false</useBuiltinTransports>
      <defaultUnicastLocatorList>
        <locator>
          <udpv4>
            <address>JETSON_IP_HERE</address>
          </udpv4>
        </locator>
      </defaultUnicastLocatorList>
    </rtps>
  </participant>
</profiles>
```
```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=~/fastdds_unicast.xml
```

## Check Jetson IP
```bash
hostname -I
```
