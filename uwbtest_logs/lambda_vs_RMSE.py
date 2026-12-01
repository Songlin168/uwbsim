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

np.random.seed(25)

script_dir = os.path.dirname(os.path.abspath(__file__))
# Rosbags (MULTIPLE)
bag_paths = [
    os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A05X_S_2025-06-18-13-42-41.bag'),
    os.path.join(script_dir, 'rosbags', 'nooploop', 'nooploop_HNLOS_A10X_S_2025-06-18-13-51-45.bag'),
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
bias_los = -0.18
sigma_los = 0.06
sigma_dif = 0.18
sigma_ref = 1.07
Th = 0.52


c_ref_candidates = np.arange(-5.0+3, 5.0+3, 0.01)

total_sq_error = np.zeros(len(c_ref_candidates))
total_count = np.zeros(len(c_ref_candidates))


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
    for k, c_ref in enumerate(c_ref_candidates):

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
best_c_ref = c_ref_candidates[best_idx]

print("Global optimal c_ref =", round(best_c_ref, 3), "m")
print("Minimum RMSE =", round(rmse_all[best_idx], 4), "m")



# Plot RMSE vs c_ref for each bag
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
    for c_ref in c_ref_candidates:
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
    plt.plot(c_ref_candidates, rmse_bag, label=f'Bag {cond_number}X_{mode}')

# plt.axvline(best_c_ref, color='k', linestyle='--', label=f'Global best_lambda={best_c_ref:.2f} m')
plt.axvline(3, color='k', linestyle='-', label=f'Lambda=3 in Plugin')
plt.xlabel('Lambda')
plt.ylabel('RMSE [m]')
plt.title('RMSE vs Lambda for each rosbag')
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()


