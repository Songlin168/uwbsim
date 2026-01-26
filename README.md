# UWB Simulator Package

This repository provides a **multi-robot simulation platform with a UWB plugin**, along with **experiment data and downstream analysis scripts** used in the corresponding paper.

The simulator is built on **ROS Noetic** and **Gazebo**, and supports multi-UAV missions with UWB-based experiments.

---

## System Requirements

- Ubuntu 20.04  
- ROS Noetic  
- Gazebo (installed via ROS)  
- `catkin_tools`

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
                     ros-$ROS_DISTRO-gtsam \
                     python-is-python3
```

Install Gazebo-related packages:

```bash
sudo apt-get install ros-noetic-gazebo*
sudo apt-get install ros-noetic-octomap-rviz-plugins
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

This repository contains **six ROS packages**:

- **`caric_mission`**  
  Multi-robot simulation evironment

- **`rotors_simulator`**  
  UAV dynamics and physical process simulation

- **`velodyne_simulator`**  
  Velodyne LiDAR simulator (modified from [lmark1/velodyne_simulator](https://github.com/lmark1/velodyne_simulator))

- **`unicon`**  
  Converts trajectory setpoints into rotor speed commands

- **`traj_gennav`**  
  Generates trajectories from fixed setpoints  
  *(demo only; intended to be replaced by user-defined inspection algorithms)*

- **`uwbtest_logs`**  
  Rosbags, experiment data, analysis scripts, and downstream tests used in the paper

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

---

## Note

This repository is related with the scientific work:

**Songlin Ma, Thien-Minh Nguyen, Dean Connor, Cuebong Wong, Allahyar Montazeri** *Development and  Experimental Analysis of Ultra-Wideband Observation Model for Safety Critical Robotic Applications*  2026.

If you use this cpackage for your scientific activities, a citation is appreciated.


