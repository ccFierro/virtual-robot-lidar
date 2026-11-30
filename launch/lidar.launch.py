from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    config = Path(get_package_share_directory("virtual_robot_lidar")) / "config/lidar.yaml"
    return LaunchDescription([Node(package="virtual_robot_lidar", executable="lidar",
                                   name="virtual_robot_lidar", parameters=[str(config),
                                   {"use_sim_time": True}])])
