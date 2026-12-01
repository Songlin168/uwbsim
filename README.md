# Multi-robot Simulator with a UWB Plugin

This repository provides a **multi-robot simulation platform with a UWB plugin**, along with **experiment data and downstream analysis scripts** used in the corresponding paper:

**Songlin Ma, Thien-Minh Nguyen, Dean Connor, Cuebong Wong, Allahyar Montazeri** 'Relative Distance Estimation by Developing Ultra-Wideband Sensing Observation Model for Multi-Robot Systems'  *Robotics and Autonomous Systems*, 2026.

If you use this package for your scientific activities, a citation is appreciated.

The simulator supports multi-UAV missions with LiDAR and UWB-based experiments.

---

## System Requirements

- Ubuntu 20.04  
- ROS Noetic  
- Gazebo (installed via ROS)  

---

## Install ROS Noetic

Follow the official ROS installation guide:

[ROS Noetic Installation](http://wiki.ros.org/noetic/Installation/Ubuntu)

After installation, source ROS:

```bash
source /opt/ros/noetic/setup.bash
```

---

## Install Required Dependencies

Install core ROS tools and required packages:

```bash
sudo apt-get install python3-wstool python3-catkin-tools python3-empy \
                     protobuf-compiler libgoogle-glog-dev \
                     ros-$ROS_DISTRO-control-toolbox \
                     ros-$ROS_DISTRO-octomap-msgs \
                     ros-$ROS_DISTRO-octomap-ros \
                     ros-$ROS_DISTRO-mavros \
                     ros-$ROS_DISTRO-mavros-msgs \
                     ros-$ROS_DISTRO-rviz-visual-tools \
                     ros-$ROS_DISTRO-gazebo-plugins \
                     python-is-python3
```

Install Gazebo-related packages:

```bash
sudo apt-get install ros-noetic-gazebo*
```

---

## Create the Workspace

```bash
mkdir -p ~/uwbsim_ws
cd ~/uwbsim_ws
```

---

## Download the Packages

Clone the repository into the workspace:

```bash
git clone https://github.com/Songlin168/uwbsim src
```

This repository contains **six main directories**:

- **`caric_mission`**  
  Multi-robot simulation evironment (developed from CARIC simulation platform [https://ntu-aris.github.io/caric](https://ntu-aris.github.io/caric))

- **`rotors_simulator`**  
  UAV dynamics and physical simulation

- **`velodyne_simulator`**  
  Velodyne LiDAR simulator (modified from [lmark1/velodyne_simulator](https://github.com/lmark1/velodyne_simulator))

- **`unicon`**  
  Trajectory tracking and control

- **`traj_gennav`**  
  Generates trajectories from fixed setpoints  

- **`uwbtest_logs`**  
  ROS bags, experimental data, calibration and evaluation scripts, and an illustrative classification example. See uwbtest_logs/ReadMe.md.

---

## Build the Workspace

```bash
cd ~/uwbsim_ws
catkin build
```

---

## Run the Demo

Open a new terminal and source the workspace:

```bash
source ~/uwbsim_ws/devel/setup.bash
```

Launch the demo mission:

```bash
roscd caric_mission/scripts
bash launch_demo_paths.sh
```

This will start the multi-robot simulation with predefined trajectories and simulated UWB sensor.

## Docker Image

To facilitate easy reproduction of the simulation environment and experiments, we provide a pre-built Docker image.

### Pull the Docker Image

```bash
docker pull m451864293/uwbsim:v2.1
```

### GUI Support (X11)

To enable GUI-based visualization (e.g., RViz, Gazebo), please ensure that your host system is running **Ubuntu with the Xorg display server** (Wayland is not supported).

Open a terminal on the host machine and allow local Docker containers to access the X server:

```bash
xhost +local:docker
```


### Run the Container

Open a terminal on the host machine and run:

```bash
docker run -it \
  --gpus all \
  -e NVIDIA_VISIBLE_DEVICES=all \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  --name uwb_sim_v2.1 \
  docker.io/m451864293/uwbsim:v2.1
```


This video shows a preview of the demo:

[![Demo Video](https://img.youtube.com/vi/_gSlo4HYmmQ/0.jpg)](https://www.youtube.com/watch?v=_gSlo4HYmmQ)


---



