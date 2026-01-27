# Authors:	Songlin Ma, Thien-Minh Nguyen, Dean Connor, Cuebong Wong, Allahyar Montazeri
# Emails:	{s.ma7, a.montazeri}@lancaster.ac.uk
# School of Engineering, Lancaster University

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial.distance import euclidean
import rosbag
import re
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
# Rosbags (MULTIPLE)
bag_paths = [
    os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A05X_S_2025-06-18-13-42-41.bag'),
    # os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A10X_S_2025-06-18-13-51-45.bag'),
    # os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A15X_S_2025-06-17-15-48-24.bag'),
    os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A05X_I_LOS0Y_2025-06-18-13-44-42.bag'),
    # os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A10X_I_LOS0Y_2025-06-18-13-56-17.bag'),
    # os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A15X_I_LOS0Y_2025-06-18-12-39-40.bag'),
]

pattern = r'nooploop_(HNLOS|LOS|SNLOS)_([ASWPN])(\d+)X_([A-Z]+|-)'


# Interpolation helper
def interp(df, t):
    return np.vstack([
        np.interp(t, df['time'], df['x']),
        np.interp(t, df['time'], df['y']),
        np.interp(t, df['time'], df['z'])
    ]).T


# Models
def Dist_los(b_l, sigma, gt_distance):
    noise = np.random.normal(0, sigma, gt_distance.shape)
    return gt_distance + b_l + noise

def Dist_hnlos_ref(c, b_l, sigma, gt_distance):
    noise = np.random.normal(0, sigma, gt_distance.shape)
    return c * gt_distance + b_l + noise

def Dist_hnlos_dif_single(a, t, p_dif, b_l, sigma):
    noise = np.random.normal(0, sigma)
    return np.linalg.norm(a - p_dif[:2]) + np.linalg.norm(t - p_dif[:2]) + b_l + noise

def line_segment_intersection_2d(p1, p2, p3, p4):
    x1, y1 = p1; x2, y2 = p2
    x3, y3 = p3; x4, y4 = p4
    denom = (x1-x2)*(y3-y4)-(y1-y2)*(x3-x4)
    if abs(denom) < 1e-8:
        return None
    px = ((x1*y2-y1*x2)*(x3-x4)-(x1-x2)*(x3*y4-y3*x4))/denom
    py = ((x1*y2-y1*x2)*(y3-y4)-(y1-y2)*(x3*y4-y3*x4))/denom
    inter = np.array([px, py])
    if np.all(np.minimum(p1,p2)-1e-8 <= inter) and np.all(inter <= np.maximum(p1,p2)+1e-8):
        return inter
    return None

def Dist_hnlos(p_a, p_t, p_dif, threshold,
               c, b_l, sigma_l, sigma_r, sigma_d, gt_distance):

    p_dif = np.array(p_dif)
    p_dif_xy = p_dif[:, :2]
    results = []

    for i, (a, t) in enumerate(zip(p_a, p_t)):
        inter = line_segment_intersection_2d(
            p_dif_xy[0], p_dif_xy[1], a, t)

        if inter is None:
            results.append(Dist_los(b_l, sigma_l, gt_distance)[i])
            continue

        d_inter = np.linalg.norm(p_dif_xy - inter, axis=1)
        if np.min(d_inter) > threshold:
            results.append(Dist_hnlos_ref(c, b_l, sigma_r, gt_distance)[i])
            continue

        idx = np.argmin(np.linalg.norm(p_dif_xy - t, axis=1))
        results.append(
            Dist_hnlos_dif_single(a, t, p_dif[idx], b_l, sigma_d)
        )

    return np.array(results)


# Parameters
bias_los = -0.19
sigma_los = 0.02
sigma_dif = 0.125
sigma_ref = 1.0
c_ref = 3

Th_candidates = np.arange(0.0, 1.75/2 + 0.001, 0.01)

total_sq_error = np.zeros(len(Th_candidates))
total_count = np.zeros(len(Th_candidates))


# MULTI-BAG GRID SEARCH
for bag_path in bag_paths:

    print(f"\nProcessing {bag_path}")

    match = re.search(pattern, bag_path)
    if not match:
        raise RuntimeError("Bag filename pattern not matched")

    propagation = match.group(1)
    cond_number = match.group(3)
    mode = match.group(4)

    # Read rosbag
    uav_data, ugv_data, linktrack_data = [], [], []

    with rosbag.Bag(bag_path, 'r') as bag:
        for topic, msg, t in bag.read_messages():
            ts = t.to_sec()
            if topic == '/vicon/uav/uav':
                uav_data.append({'time': ts,
                                 'x': msg.transform.translation.x,
                                 'y': msg.transform.translation.y,
                                 'z': msg.transform.translation.z})
            elif topic == '/vicon/ugv/ugv':
                ugv_data.append({'time': ts,
                                 'x': msg.transform.translation.x,
                                 'y': msg.transform.translation.y,
                                 'z': msg.transform.translation.z})
            elif topic == '/nlink_linktrack_nodeframe3':
                if msg.nodes:
                    linktrack_data.append({'time': ts,
                                           'dis': msg.nodes[0].dis})

    uav_df = pd.DataFrame(uav_data)
    ugv_df = pd.DataFrame(ugv_data)
    link_df = pd.DataFrame(linktrack_data)

    common_time = link_df['time'].to_numpy()
    uav_sync = interp(uav_df, common_time)
    ugv_sync = interp(ugv_df, common_time)

    gt_distance = np.linalg.norm(uav_sync - ugv_sync, axis=1)
    uwb_distance = link_df['dis'].to_numpy()

    # Geometry
    wall_x = int(cond_number) * 0.1
    p_top = [wall_x, 1, 0.287]
    p_mid = [wall_x, 0, 0.287]
    p_lower = [wall_x, -0.8, 0.287]
    p_bottom = [wall_x, -1.75, 0.287]

    if mode == 'I':
        p_dif_gt = np.array([p_mid, p_bottom])
    elif mode == 'S':
        p_dif_gt = np.array([p_top, p_lower])
    else:
        raise RuntimeError("Mode not defined")

    p_a = uav_sync[:, :2]
    p_t = ugv_sync[:, :2]

    #  Grid search
    for k, Th in enumerate(Th_candidates):

        d_model = Dist_hnlos(
            p_a, p_t, p_dif_gt,
            Th, c_ref, bias_los,
            sigma_los, sigma_ref, sigma_dif,
            gt_distance
        )

        err = d_model - uwb_distance
        total_sq_error[k] += np.sum(err ** 2)
        total_count[k] += len(err)


# Global optimum
rmse_all = np.sqrt(total_sq_error / total_count)
best_idx = np.argmin(rmse_all)
best_Th = Th_candidates[best_idx]

print("Global optimal Th_dif =", round(best_Th, 3), "m")
print("Minimum RMSE =", round(rmse_all[best_idx], 4), "m")



# Plot RMSE vs Th for each bag
plt.figure(figsize=(8,5))

for bag_path in bag_paths:

    match = re.search(pattern, bag_path)
    if not match:
        raise RuntimeError("Bag filename pattern not matched")

    cond_number = match.group(3)
    mode = match.group(4)

    # Read rosbag
    uav_data, ugv_data, linktrack_data = [], [], []

    with rosbag.Bag(bag_path, 'r') as bag:
        for topic, msg, t in bag.read_messages():
            ts = t.to_sec()
            if topic == '/vicon/uav/uav':
                uav_data.append({'time': ts,
                                 'x': msg.transform.translation.x,
                                 'y': msg.transform.translation.y,
                                 'z': msg.transform.translation.z})
            elif topic == '/vicon/ugv/ugv':
                ugv_data.append({'time': ts,
                                 'x': msg.transform.translation.x,
                                 'y': msg.transform.translation.y,
                                 'z': msg.transform.translation.z})
            elif topic == '/nlink_linktrack_nodeframe3':
                if msg.nodes:
                    linktrack_data.append({'time': ts,
                                           'dis': msg.nodes[0].dis})

    uav_df = pd.DataFrame(uav_data)
    ugv_df = pd.DataFrame(ugv_data)
    link_df = pd.DataFrame(linktrack_data)

    common_time = link_df['time'].to_numpy()
    uav_sync = interp(uav_df, common_time)
    ugv_sync = interp(ugv_df, common_time)

    gt_distance = np.linalg.norm(uav_sync - ugv_sync, axis=1)
    uwb_distance = link_df['dis'].to_numpy()

    wall_x = int(cond_number) * 0.1
    p_top = [wall_x, 1, 0.287]
    p_mid = [wall_x, 0, 0.287]
    p_lower = [wall_x, -0.8, 0.287]
    p_bottom = [wall_x, -1.75, 0.287]

    if mode == 'I':
        p_dif_gt = np.array([p_mid, p_bottom])
    elif mode == 'S':
        p_dif_gt = np.array([p_top, p_lower])
    else:
        raise RuntimeError("Mode not defined")

    p_a = uav_sync[:, :2]
    p_t = ugv_sync[:, :2]

    # Compute RMSE for this bag 
    rmse_bag = []
    for Th in Th_candidates:
        d_model = Dist_hnlos(
            p_a, p_t, p_dif_gt,
            Th, c_ref, bias_los,
            sigma_los, sigma_ref, sigma_dif,
            gt_distance
        )
        rmse = np.sqrt(np.mean((d_model - uwb_distance)**2))
        rmse_bag.append(rmse)

    rmse_bag = np.array(rmse_bag)

    # Plot
    plt.plot(Th_candidates, rmse_bag, label=f'Bag {cond_number}X_{mode}')

plt.axvline(best_Th, color='k', linestyle='--', label=f'Global best_Th={best_Th:.2f} m')
plt.axvline(0.76, color='k', linestyle='-', label=f'Th=0.76 m in Plugin')
plt.xlabel('Diffraction threshold Th [m]')
plt.ylabel('RMSE [m]')
plt.title('RMSE vs Th for each rosbag')
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()



# Plot best_Th result for EACH bag
for bag_path in bag_paths:

    print(f"\nPlotting result for {bag_path}")

    match = re.search(pattern, bag_path)
    if not match:
        raise RuntimeError("Bag filename pattern not matched")

    propagation = match.group(1)
    cond_number = match.group(3)
    mode = match.group(4)

    if mode == 'I':
        Mode = "I_LOS0Y"
    else:
        Mode = mode

    # Read rosbag 
    uav_data, ugv_data, linktrack_data = [], [], []

    with rosbag.Bag(bag_path, 'r') as bag:
        for topic, msg, t in bag.read_messages():
            ts = t.to_sec()
            if topic == '/vicon/uav/uav':
                uav_data.append({'time': ts,
                                 'x': msg.transform.translation.x,
                                 'y': msg.transform.translation.y,
                                 'z': msg.transform.translation.z})
            elif topic == '/vicon/ugv/ugv':
                ugv_data.append({'time': ts,
                                 'x': msg.transform.translation.x,
                                 'y': msg.transform.translation.y,
                                 'z': msg.transform.translation.z})
            elif topic == '/nlink_linktrack_nodeframe3':
                if msg.nodes:
                    linktrack_data.append({'time': ts,
                                           'dis': msg.nodes[0].dis})

    uav_df = pd.DataFrame(uav_data)
    ugv_df = pd.DataFrame(ugv_data)
    link_df = pd.DataFrame(linktrack_data)

    common_time = link_df['time'].to_numpy()
    uav_sync = interp(uav_df, common_time)
    ugv_sync = interp(ugv_df, common_time)

    gt_distance = np.linalg.norm(uav_sync - ugv_sync, axis=1)
    uwb_distance = link_df['dis'].to_numpy()

    # Geometry 
    wall_x = int(cond_number) * 0.1
    p_top = [wall_x, 1, 0.287]
    p_mid = [wall_x, 0, 0.287]
    p_lower = [wall_x, -0.8, 0.287]
    p_bottom = [wall_x, -1.75, 0.287]

    if mode == 'I':
        p_dif_gt = np.array([p_mid, p_bottom])
    elif mode == 'S':
        p_dif_gt = np.array([p_top, p_lower])
    else:
        raise RuntimeError("Mode not defined")

    p_a = uav_sync[:, :2]
    p_t = ugv_sync[:, :2]

    # Model with GLOBAL best_Th 
    d_model_best = Dist_hnlos(
        p_a, p_t, p_dif_gt,
        best_Th, c_ref, bias_los,
        sigma_los, sigma_ref, sigma_dif,
        gt_distance
    )

    # Plot 
    plt.figure()
    plt.plot(common_time - common_time[0],
             gt_distance,
             label='Ground Truth')

    plt.plot(common_time - common_time[0],
             uwb_distance,
             '.',
             label='UWB Measured')

    plt.plot(common_time - common_time[0],
             d_model_best,
             '.',
             label=f'UWB Model (Th_dif={best_Th:.2f} m)')

    plt.xlabel('Time [s]')
    plt.ylabel('Distance [m]')
    plt.title(f'nooploop_{propagation}_A{cond_number}X_{Mode}')
    plt.legend()
    plt.grid()
    plt.tight_layout()
    plt.show()

