import numpy as np
import statistics
import sys
sys.path.append("D:\\Disk_Scheduling_Simulator")
import SchedulingAlgo as SA

def calculate_features(requests, head, disk_size=200, direction='right'):

    # CALCULATING COMMON FEATURES
    len_requests = len(requests)
    min_request = min(requests)
    max_request = max(requests)
    request_range = max_request - min_request
    avg_request = np.mean(requests)
    std_request = np.std(requests)
    
    #CALCULAIING DENSITY
    if request_range != 0:
        request_density = len_requests / request_range
    else:
        request_density = len_requests
    
    # CALCULATING THE CATEGORY OF REQS
    if requests == sorted(requests):
        pattern_type = "ascending"
    elif requests == sorted(requests, reverse=True):
        pattern_type = "descending"
    else:
        pattern_type = "random"
    
    # CHECKING IF SEQUENTIAL REQS
    sorted_reqs = sorted(requests)
    differences = []
    for i in range(len(sorted_reqs) - 1):
        diff = abs(sorted_reqs[i + 1] - sorted_reqs[i])
        differences.append(diff)
    
    if len(differences) > 0:
        average_gap = np.mean(differences)
        if request_range > 0 and average_gap < request_range * 0.1:
            is_sequential = 1
        else:
            is_sequential = 0
    else:
        is_sequential = 0
    
    # CALCULATING SKEWINESS IN REQS
    try:
        mean_val = statistics.mean(requests)
        median_val = statistics.median(requests)
        std_val = statistics.pstdev(requests)
        
        #  if skewness > 0 : Positively skewed (right-skewed) and if skowwnes < 0 : Negatively skewed (left-skewed)
        if std_val != 0:
            skewness = (mean_val - median_val) / std_val
        else:
            skewness = 0
    except statistics.StatisticsError:
        skewness = 0
    
    # COUNTING CLUSTERS
    cluster_count = 1
    if len(differences) > 0:
        mean_gap = np.mean(differences)
        large_gaps = 0
        
        for g in differences:
            if g > 1.5 * mean_gap:
                large_gaps = large_gaps + 1
        
        cluster_count = large_gaps + 1
    
    #DATASET STORAGE
    features = {
        "Head_Start": head,
        "Disk_Size": disk_size,
        "Direction": direction,
        "len_Requests": len_requests,
        "Min_Request": min_request,
        "Max_Request": max_request,
        "Requests_Range": request_range,
        "Avg_Request_Position": round(avg_request, 4),
        "Std_Request_Spread": round(std_request, 4),
        "Request_Density": round(request_density, 6),
        "Is_Sequential": is_sequential,
        "Pattern_Type": pattern_type,
        "Cluster_Count": cluster_count,
        "Skewness": round(skewness, 4)
    }
    
    return features

def calculate_fairness_score(sequence, head, seek_time):
    # calc waiting times
    current = head
    total = 0
    waits = []
    for req in sequence:
        total += abs(req - current)
        waits.append(total)
        current = req

    # clac fairness index
    w = np.array(waits)
    fairness = (np.sum(w)**2) / (len(w) * np.sum(w**2))
    
    #calc weighted score
    weighted_score = 0.85 * (1 / seek_time) + 0.15 * fairness
    
    return fairness, weighted_score


def Best_Algo (requests, head, direction, disk_size=200):

    num_requests = len(requests)

    fcfs_seq, fcfs_seek = SA.fcfs(head, requests)
    sstf_seq, sstf_seek = SA.sstf(head, requests)
    look_seq, look_seek = SA.look(head, requests, direction)
    c_look_seq, c_look_seek = SA.c_look(head, requests, direction)
    scan_seq, scan_seek = SA.scan(head, requests, disk_size, direction)
    c_scan_seq, c_scan_seek = SA.c_scan(head, requests, disk_size, direction)

    fcfs_weighted_score = calculate_fairness_score(fcfs_seq, head, fcfs_seek)
    sstf_weighted_score = calculate_fairness_score(sstf_seq, head, sstf_seek)
    look_weighted_score = calculate_fairness_score(look_seq, head, look_seek)
    c_look_weighted_score = calculate_fairness_score(c_look_seq, head, c_look_seek)
    scan_weighted_score = calculate_fairness_score(scan_seq, head, scan_seek)
    c_scan_weighted_score = calculate_fairness_score(c_scan_seq, head, c_scan_seek)

    weighted_score = [
        ("FCFS", fcfs_weighted_score),
        ("SSTF", sstf_weighted_score),
        ("LOOK", look_weighted_score),
        ("C_LOOK", c_look_weighted_score),
        ("SCAN", scan_weighted_score),
        ("C_SCAN", c_scan_weighted_score)
    ]

    max_ws = None
    best_algo = "UNKNOWN"
    for name, val in weighted_score:
        if max_ws is None:
            max_ws = val
            best_algo = name
        else:
            if val > max_ws:
                max_ws = val
                best_algo = name

    # result = {}
    # result["Best_Algorithm"] = best_algo
    return {"Best Algorithm" : best_algo}


def combine_features_and_seeks(requests, head, direction='right', disk_size=200):

    if len(requests) == 0:
        raise ValueError("Request list is empty. Please provide at least one disk request.")

    features = calculate_features(requests, head, disk_size)

    best = Best_Algo(requests, head, direction, disk_size)

    end_features = {}

    for key in features:
        end_features[key] = features[key]

    for key in best:
        end_features[key] = best[key]

    return end_features