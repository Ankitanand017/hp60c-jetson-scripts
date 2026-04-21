#!/usr/bin/env python3
"""
Converts raw 16-bit depth image to colorful JET colormap image.
Run this alongside the camera, then view /depth/colorized in RViz2.

  source ~/Desktop/ankit/setup_env.sh
  python3 ~/Desktop/ankit/object_detection/depth_colorizer_node.py
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2 as cv
import numpy as np


class DepthColorizer(Node):
    def __init__(self):
        super().__init__('depth_colorizer')
        self.bridge = CvBridge()
        self._pub = self.create_publisher(Image, '/depth/colorized', 10)
        self.create_subscription(
            Image,
            '/ascamera_hp60c/camera_publisher/depth0/image_raw',
            self._on_depth, 10
        )
        self.get_logger().info('Depth colorizer ready → /depth/colorized')

    def _on_depth(self, msg):
        depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')

        # Normalize to 0-255 ignoring zeros (invalid pixels)
        valid = depth[depth > 0]
        if valid.size == 0:
            return
        d_min, d_max = valid.min(), valid.max()
        if d_max == d_min:
            return

        norm = np.zeros_like(depth, dtype=np.uint8)
        mask = depth > 0
        norm[mask] = ((depth[mask] - d_min) / (d_max - d_min) * 255).astype(np.uint8)

        # Apply JET colormap — blue=far, red=close
        colored = cv.applyColorMap(norm, cv.COLORMAP_JET)
        colored[~mask] = 0  # keep invalid pixels black

        out = self.bridge.cv2_to_imgmsg(colored, 'bgr8')
        out.header = msg.header
        self._pub.publish(out)


def main():
    rclpy.init()
    node = DepthColorizer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
