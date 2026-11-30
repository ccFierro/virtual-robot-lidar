"""Filtra datos del LiDAR sin depender del control del robot."""
from __future__ import annotations

import math

from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
import rclpy
from sensor_msgs.msg import LaserScan


def filter_scan(message: LaserScan, frame_id: str, minimum: float, maximum: float,
                angle_min: float, angle_max: float, enabled: bool) -> LaserScan:
    result = LaserScan()
    result.header = message.header
    result.header.frame_id = frame_id
    result.angle_min, result.angle_max = message.angle_min, message.angle_max
    result.angle_increment = message.angle_increment
    result.time_increment, result.scan_time = message.time_increment, message.scan_time
    result.range_min = max(message.range_min, minimum) if enabled else message.range_min
    result.range_max = min(message.range_max, maximum) if enabled else message.range_max
    result.ranges = []
    for index, value in enumerate(message.ranges):
        angle = message.angle_min + index * message.angle_increment
        if angle < angle_min or angle > angle_max or (enabled and math.isfinite(value)
                and not minimum <= value <= maximum):
            result.ranges.append(math.inf)
        else:
            result.ranges.append(value)
    return result


class Lidar(Node):
    def __init__(self):
        super().__init__("virtual_robot_lidar")
        for name, value in (("frame_id", "laser_link"), ("filter_min_m", 0.05),
                            ("filter_max_m", 6.0), ("angle_min_rad", -math.pi),
                            ("angle_max_rad", math.pi), ("max_hz", 5.0),
                            ("enable_filter", False)):
            self.declare_parameter(name, value)
        if not 0 < float(self.param("max_hz")) <= 50 or not (
            0 <= float(self.param("filter_min_m")) <= float(self.param("filter_max_m"))
        ) or float(self.param("angle_min_rad")) > float(self.param("angle_max_rad")):
            raise ValueError("Parámetros de filtro o frecuencia LiDAR inválidos")
        self.last_stamp = None
        self.publisher = self.create_publisher(LaserScan, "/scan", qos_profile_sensor_data)
        self.create_subscription(LaserScan, "/hw/lidar_raw", self.on_scan, qos_profile_sensor_data)

    def param(self, name):
        return self.get_parameter(name).value

    def on_scan(self, message):
        seconds = message.header.stamp.sec + message.header.stamp.nanosec / 1e9
        if self.last_stamp is not None and seconds >= self.last_stamp and (
            seconds - self.last_stamp < 1 / float(self.param("max_hz")) - 1e-9
        ):
            return
        self.last_stamp = seconds
        self.publisher.publish(filter_scan(
            message, self.param("frame_id"), float(self.param("filter_min_m")),
            float(self.param("filter_max_m")), float(self.param("angle_min_rad")),
            float(self.param("angle_max_rad")), bool(self.param("enable_filter"))))


def main():
    rclpy.init()
    node = Lidar()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
