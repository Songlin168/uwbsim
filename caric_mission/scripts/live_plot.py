# Authors: Songlin Ma, Thien-Minh Nguyen, Dean Connor, Cuebong Wong, Allahyar Montazeri
# Emails:	{s.ma7, a.montazeri}@lancaster.ac.uk
# School of Engineering, Lancaster University

#!/usr/bin/env python3
import rospy
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import math
import tf
from rotors_comm.msg import PPComTopology  # ROS message
import os

# Globals
latest_range_value = None
latest_los_status = None
latest_gt_distance = None
latest_rssd_value = None

time_data_range = []
time_data_rssd = []
range_data = []
gt_data = []
rssd_data = []

# Override color with dark yellow
dark_yellow = "#CCAA00"
dark_orange = "#CC5C00"

# --- Save to CSV ---
file_path = os.path.expanduser("/home/uwbsim_ws/src/caric_mission/data/hangar/sim_values.csv")
header = "Dist,powerDiff,Label\n"
# LOS mapping
LOS_MAP = {
    1: ("LOS", "green"),
    2: ("SNLOS", dark_yellow),
    3: ("HNLOS-diffraction", dark_orange),
    4: ("HNLOS-Reflection", "red")
}

# Create a TF broadcaster
br = tf.TransformBroadcaster()

def is_valid_quaternion(q):
    norm = math.sqrt(q.x*q.x + q.y*q.y + q.z*q.z + q.w*q.w)
    return norm > 0.1

def callback(msg):
    global latest_range_value, latest_los_status, latest_gt_distance, latest_rssd_value
    if len(msg.range) >= 3:
        latest_range_value = msg.range[2]
    if len(msg.loscheck) >= 3:
        latest_los_status = msg.loscheck[2]
    if len(msg.rssd) >= 3:
        latest_rssd_value = msg.rssd[2]


    # Map your values to the columns (others are placeholders)
    row = f"{latest_range_value},{latest_rssd_value},{latest_los_status}\n"

    # If file doesn't exist, write header first
    if not os.path.isfile(file_path):
        with open(file_path, "w") as f:
            f.write(header)
            f.write(row)
    else:
        # Append new row
        with open(file_path, "a") as f:
            f.write(row)

    if len(msg.node_odom) >= 3:
        jurong_pos = msg.node_odom[1].pose.pose.position
        nanyang_pose = msg.node_odom[2].pose.pose
        nanyang_pos = nanyang_pose.position
        q = nanyang_pose.orientation

        if is_valid_quaternion(q):
            br.sendTransform(
                (nanyang_pos.x, nanyang_pos.y, nanyang_pos.z),
                (q.x, q.y, q.z, q.w),
                rospy.Time.now(),
                "nanyang/base_link",
                "world"
            )

        dx = jurong_pos.x - nanyang_pos.x
        dy = jurong_pos.y - nanyang_pos.y
        dz = jurong_pos.z - nanyang_pos.z
        latest_gt_distance = math.sqrt(dx**2 + dy**2 + dz**2)

def animate(i):
    global latest_range_value, latest_los_status, latest_gt_distance, latest_rssd_value

    # --- Top subplot: Distance ---
    if latest_range_value is not None and latest_gt_distance is not None:
        current_time = rospy.get_time()
        time_data_range.append(current_time)
        range_data.append(latest_range_value)
        gt_data.append(latest_gt_distance)

        if len(time_data_range) > 50:
            time_data_range.pop(0)
            range_data.pop(0)
            gt_data.pop(0)

        ax[0].clear()
        ax[0].plot(time_data_range, range_data, marker='o', color='blue', label='UWB range')
        ax[0].plot(time_data_range, gt_data, marker='x', color='red', label='GT distance')
        ax[0].set_title("UWB Range vs Ground Truth Distance")
        ax[0].set_ylabel("Distance (m)")
        ax[0].legend(loc='upper right')
        ax[0].set_ylim(2, 15)

        if latest_los_status in LOS_MAP:
            text, color = LOS_MAP[latest_los_status]
            ax[0].text(0.5, 0.8, f"Status: {text}",
                       color=color, fontsize=14,
                       ha='center', va='center', transform=ax[0].transAxes,
                       bbox=dict(facecolor='white', alpha=0.6, edgecolor=color))

    # --- Bottom subplot: RSS ---
    if latest_rssd_value is not None:
        current_time = rospy.get_time()
        time_data_rssd.append(current_time)
        rssd_data.append(latest_rssd_value)

        if len(time_data_rssd) > 50:
            time_data_rssd.pop(0)
            rssd_data.pop(0)

        ax[1].clear()
        ax[1].plot(time_data_rssd, rssd_data, marker='o', color='red', label='RSS Difference')
        ax[1].set_title("The Difference of UWB Received Signal Strength (rx-fp)")
        ax[1].set_xlabel("Time (s)")   # only bottom has x-label
        ax[1].set_ylabel("Received Signal Strength (dBm)")
        ax[1].legend(loc='upper right')
        ax[1].set_ylim(3, 17)

        if latest_los_status in LOS_MAP:
            text, color = LOS_MAP[latest_los_status]
            ax[1].text(0.5, 0.8, f"Status: {text}",
                       color=color, fontsize=14,
                       ha='center', va='center', transform=ax[1].transAxes,
                       bbox=dict(facecolor='white', alpha=0.6, edgecolor=color))

    # --- Sync X-axis (scrolling window of last 50 points) ---
    if time_data_range or time_data_rssd:
        t_min = min(time_data_range[-50:] + time_data_rssd[-50:])
        t_max = max(time_data_range[-50:] + time_data_rssd[-50:])
        ax[0].set_xlim(t_min, t_max)
        ax[1].set_xlim(t_min, t_max)

def listener():
    rospy.init_node('ppcom_plot_node', anonymous=True)
    rospy.Subscriber("/ppcom_topology", PPComTopology, callback)
    ani = animation.FuncAnimation(fig, animate, interval=500)
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    # 2 rows, 1 column, share the x-axis
    fig, ax = plt.subplots(2, 1, figsize=(8, 8), sharex=True)
    listener()
