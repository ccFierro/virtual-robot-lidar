# virtual-robot-lidar

Módulo educativo ROS 2 Jazzy 0.2.0. Ubuntu Server 24.04 ARM64 y Python 3.12. Requiere servidor `ros2-virtual-lab` con protocolo V2; V0.1 permanece disponible para el cliente antiguo.

## 1. Objetivo del paquete

Convierte el LiDAR crudo a /scan, con sector y filtrado opcional; conserva infinitos sin retorno.

## 2. Función dentro del robot

Los rayos fuera de sector se marcan inf; el array conserva 360 índices y los timestamps del origen. max_hz nunca interpola datos.

## 3. Diagrama de comunicación

```text
Connection /hw/lidar_raw → LiDAR → /scan
```

## 4. Dependencias y requisitos previos

Requiere Connection para datos; sensor_msgs. No depende de Motors ni Teleop. Clone primero las dependencias de la sección 4. En la Raspberry cargue solo `/opt/ros/jazzy/setup.bash` antes de compilar. No cargue simultáneamente el workspace V0.1.

## 5. Tópicos publicados

/scan — sensor_msgs/msg/LaserScan, best effort; metros y radianes, stamp de simulación.

## 6. Tópicos suscritos

/hw/lidar_raw — sensor_msgs/msg/LaserScan, best effort.

## 7. Parámetros

frame_id, filter_min_m, filter_max_m, angle_min_rad, angle_max_rad, max_hz, enable_filter. Los valores iniciales están en `config/` cuando corresponde. La configuración física integrada reside en `virtual-robot-description/config/robot.yaml`.

## 8. Descarga mediante git clone

En una terminal **Linux de la Raspberry**:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws
git clone https://github.com/ccFierro/virtual-robot-lidar.git src/virtual-robot-lidar
```

Para Bringup revise la matriz de dependencias de la guía general antes de compilar.

## 9. Instalación de dependencias mediante rosdep

Desde `~/ros2_ws`:

```bash
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -y
rosdep check --from-paths src --ignore-src
```

No continúe si `rosdep check` informa una dependencia sin resolver.

## 10. Compilación mediante colcon

Desde `~/ros2_ws`:

```bash
colcon build --symlink-install --packages-select virtual_robot_lidar
```

## 11. Carga del workspace

En **cada nueva terminal Linux**:

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
```

No se añade `~/ros2_ws/install/setup.bash` a `.bashrc`: el docente ejecuta `source` conscientemente.

## 12. Ejecución

Con el entorno anterior cargado y desde `~/ros2_ws`:

```bash
ros2 launch virtual_robot_lidar lidar.launch.py
```

Los nodos que aportan datos deben permanecer activos en otras terminales.

## 13. Comprobación de funcionamiento

En otra terminal Linux, tras cargar el entorno:

```bash
ros2 topic echo --once /scan
ros2 topic hz /scan
ros2 topic info /scan -v
```

## 14. Comandos de diagnóstico

Desde `~/ros2_ws`:

```bash
ros2 node list
ros2 topic list
ros2 pkg prefix virtual_robot_lidar
```

Compruebe también el estado del servidor Windows y `bash ~/ros2-virtual-lab/scripts/check_connection.sh 192.168.1.130 8765` si conserva el repositorio principal en la Raspberry.

## 15. Ejercicio breve de configuración

Active enable_filter y reduzca angle_max_rad a 1.57; compare los infinitos de /scan.

## 16. Errores frecuentes

Si echo no recibe /scan, compruebe /hw/lidar_raw. Para best effort use ros2 topic echo --qos-reliability best_effort. Si `ros2 pkg prefix` no encuentra el paquete, vuelva a compilar y a ejecutar `source ~/ros2_ws/install/setup.bash`. No use `set -u` mientras carga los setup de ROS 2 Jazzy.
