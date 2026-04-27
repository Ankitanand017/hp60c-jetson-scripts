# HP60C Drone 3D Mapping System — Pseudo Code

---

## System Overview

| Component | File | Runs On | Role |
|-----------|------|---------|------|
| Master Launcher | `run_all.sh` | Jetson | Starts all nodes in order |
| Stream Server | `stream_server.py` | Jetson | Bridges ROS2 → Laptop over WiFi |
| Obstacle Node | `obstacle_node.py` | Jetson | Detects obstacles from depth + detection |
| Laptop GUI | `drone_gui.py` | Laptop (Windows) | Ground control, live video, 3D view |

---

## 1. `run_all.sh` — Master Launcher

| Step | Action | Delay |
|------|--------|-------|
| 1 | Load ROS2 environment, set ROS_DOMAIN_ID = 42 | — |
| 2 | Open terminal → launch HP60C camera | Wait 7s |
| 3 | Open terminal → start Depth Colorizer node | Wait 2s |
| 4 | Open terminal → start Object Detection node | Wait 2s |
| 5 | Open terminal → start Obstacle Node | Wait 2s |
| 6 | Open terminal → start RTAB-Map 3D Mapping | Wait 4s |
| 7 | Open terminal → start Stream Server (WiFi bridge) | — |
| 8 | Print Jetson IP → "Open laptop GUI and connect" | — |

```
BEGIN
  Load ROS2 + workspace environment
  Set ROS_DOMAIN_ID = 42

  Launch Camera      → wait 7s
  Launch Colorizer   → wait 2s
  Launch Detection   → wait 2s
  Launch Obstacle    → wait 2s
  Launch RTAB-Map    → wait 4s
  Launch Stream Server

  Print Jetson IP address
END
```

---

## 2. `stream_server.py` — WiFi Bridge (Jetson → Laptop)

| Channel | Port | Data Type | Topics |
|---------|------|-----------|--------|
| MJPEG HTTP | 8080 | JPEG video stream | /rgb, /depth, /detection |
| WebSocket | 8765 | Binary / JSON | obstacles, live cloud, map cloud, status |
| REST API | 8080 | JSON | /api/status, /api/start, /api/stop |

```
BEGIN
  Start Flask server   → port 8080 (video streams + REST API)
  Start WebSocket server → port 8765 (real-time data)
  Start ROS2 node

  SUBSCRIBE:
    /rgb        → encode JPEG → serve at GET /rgb
    /depth      → encode JPEG → serve at GET /depth
    /detection  → encode JPEG → serve at GET /detection
    /obstacles  → JSON → push to WebSocket (type 0x01)
    /live_cloud → downsample → compress → push to WebSocket (type 0x02)
    /cloud_map  → downsample → compress → push every 2s (type 0x03)

  REST API:
    GET  /api/status        → return CPU, RAM, Temp, active nodes
    POST /api/start/<node>  → launch ROS2 node as subprocess
    POST /api/stop/<node>   → kill ROS2 node process
    POST /api/restart/<node>

  Spin ROS2 node (main thread)
END
```

---

## 3. `obstacle_node.py` — Obstacle Detection

| Input | Source | Output |
|-------|--------|--------|
| Depth image (mm) | `/depth0/image_raw` | `/obstacles` (JSON) |
| Object detections | `/object_detection/detections` | Embedded in obstacles JSON |

| Zone | Warning Threshold | Critical Threshold |
|------|------------------|--------------------|
| Object (detected) | < 1.5 m | < 0.8 m |
| Grid proximity scan | < 1.2 m | < 0.8 m |

```
BEGIN
  Subscribe to /depth_image and /object_detections

  ON depth frame received:
    Convert depth: mm → meters

    FOR each detected object:
      Crop depth to bounding box
      Median depth of valid pixels (0.1m – 15m) = distance
      Direction = LEFT / CENTER / RIGHT (based on bbox X position)
      IF distance < 1.5m → WARNING = true
      IF distance < 0.8m → CRITICAL = true
      Append to obstacles list

    FOR each cell in 3×5 grid (full frame scan):
      5th percentile depth = closest point in cell
      IF distance < 1.2m → append proximity warning

    Publish obstacles list as JSON on /obstacles
END
```

---

## 4. `drone_gui.py` — Laptop Ground Control

| Panel | Location | Content |
|-------|----------|---------|
| RGB + Detection | Top-Left | Live camera with object bounding boxes |
| Depth Feed | Top-Center | Colorized depth visualization |
| Live 3D Cloud | Top-Right | Real-time point cloud (OpenGL) |
| 3D Map | Bottom-Left | Accumulated RTAB-Map + Save button |
| Obstacles | Bottom-Center | Distances, directions, warnings |
| Telemetry HUD | Bottom-Right | Battery, altitude, speed, GPS |

| Control | Action |
|---------|--------|
| Connect button | Link to Jetson via IP, start all streams |
| Start/Stop buttons | Toggle individual ROS2 nodes remotely |
| Live stats bar | CPU%, RAM%, Temperature (updates every 2s) |
| SSH Terminal (Ctrl+T) | Floating terminal — run commands on Jetson |
| Save .ply | Download point cloud map to local folder |

```
BEGIN
  Show GUI window

  TOP BAR:
    Enter Jetson IP, SSH credentials → click Connect

  ON Connect:
    Start MJPEG threads  → pull RGB, Depth, Detection video
    Connect WebSocket    → receive obstacles + 3D cloud data
    Connect MAVLink      → receive drone telemetry (optional)
    Start status timer   → poll /api/status every 2s

  DISPLAY 6 PANELS (live update):
    RGB + Detection  → draw bounding boxes on camera feed
    Depth feed       → colorized depth map
    Live 3D cloud    → OpenGL real-time point cloud
    3D Map           → accumulated map + Save .ply button
    Obstacles        → list with distance, direction, warning level
    Telemetry HUD    → battery, altitude, speed, GPS

  CONTROL BAR:
    Buttons → Start/Stop each node remotely via REST API
    Stats   → CPU%, RAM%, Temp (live)

  SSH TERMINAL (Ctrl+T):
    Floating window → type shell commands on Jetson directly

  ON Save .ply:
    Download point cloud → save to local folder
END
```

---

## Data Flow Summary

```
HP60C Camera (Jetson)
       ↓
   ROS2 Topics
       ↓
 Stream Server ──── WiFi ────► Laptop GUI
  (port 8080/8765)               ↓
       ↑                  6 Live Panels
 Obstacle Node         (Video / 3D / Obstacles
 RTAB-Map               / Telemetry / Map)
```
