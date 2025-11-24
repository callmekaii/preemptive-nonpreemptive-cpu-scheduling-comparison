import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------
# Helper: Compute Metrics
# ---------------------------------------------------------
def compute_metrics(processes):
    for p in processes:
        p["TAT"] = p["CT"] - p["AT"]
        p["WT"] = p["TAT"] - p["BT"]
    return processes


# ---------------------------------------------------------
# 1. FCFS (Non-Preemptive)
# ---------------------------------------------------------
def fcfs(process_list):
    plist = sorted(process_list, key=lambda x: x["AT"])
    time = 0
    gantt = []
    context_switch = 0

    for p in plist:
        if time < p["AT"]:
            time = p["AT"]

        p["ST"] = time
        time += p["BT"]
        p["CT"] = time
        p["RT"] = p["ST"] - p["AT"]

        gantt.append((p["PID"], p["ST"], p["CT"]))
        context_switch += 1

    return compute_metrics(plist), gantt, context_switch


# ---------------------------------------------------------
# 2. SJF Non-Preemptive
# ---------------------------------------------------------
def sjf(process_list):
    plist = [{**p} for p in process_list]
    done = []
    time = 0
    gantt = []
    context_switch = 0

    while plist:
        ready = [p for p in plist if p["AT"] <= time]
        if not ready:
            time += 1
            continue

        p = min(ready, key=lambda x: x["BT"])
        plist.remove(p)

        p["ST"] = time
        p["RT"] = p["ST"] - p["AT"]
        time += p["BT"]
        p["CT"] = time

        done.append(p)
        gantt.append((p["PID"], p["ST"], p["CT"]))
        context_switch += 1

    return compute_metrics(done), gantt, context_switch


# ---------------------------------------------------------
# 3. Priority Preemptive
# ---------------------------------------------------------
def priority_preemptive(process_list):
    plist = [{**p, "RBT": p["BT"]} for p in process_list]
    time = 0
    finished = 0
    n = len(plist)
    gantt = []
    context_switch = 0
    prev_pid = None

    while finished < n:
        ready = [p for p in plist if p["AT"] <= time and p["RBT"] > 0]

        if not ready:
            time += 1
            continue

        p = min(ready, key=lambda x: x["P"])
        
        if p["PID"] != prev_pid:
            context_switch += 1
            gantt.append((p["PID"], time))

        if "ST" not in p:
            p["ST"] = time
            p["RT"] = p["ST"] - p["AT"]
        
        p["RBT"] -= 1
        time += 1
        prev_pid = p["PID"]

        if p["RBT"] == 0:
            p["CT"] = time
            finished += 1
            gantt[-1] = (gantt[-1][0], gantt[-1][1], time)

    return compute_metrics(plist), gantt, context_switch


# ---------------------------------------------------------
# 4. SRTF (Preemptive)
# ---------------------------------------------------------
def srtf(process_list):
    plist = [{**p, "RBT": p["BT"]} for p in process_list]
    n = len(plist)
    finished = 0
    time = 0
    gantt = []
    prev_pid = None
    context_switch = 0
    
    while finished < n:
        ready = [p for p in plist if p["AT"] <= time and p["RBT"] > 0]

        if not ready:
            time += 1
            continue
        
        p = min(ready, key=lambda x: x["RBT"])

        if p["PID"] != prev_pid:
            context_switch += 1
            gantt.append((p["PID"], time))

        if "ST" not in p:
            p["ST"] = time
            p["RT"] = p["ST"] - p["AT"]

        p["RBT"] -= 1
        time += 1
        prev_pid = p["PID"]

        if p["RBT"] == 0:
            p["CT"] = time
            finished += 1
            gantt[-1] = (gantt[-1][0], gantt[-1][1], time)

    return compute_metrics(plist), gantt, context_switch


# ---------------------------------------------------------
# Gantt Chart Plotter
# ---------------------------------------------------------
def plot_gantt(gantt, title):
    fig, ax = plt.subplots(figsize=(10, 2))

    # Convert mixed 2/3-length tuples into consistent (pid, start, end)
    clean = []
    for entry in gantt:
        if len(entry) == 3:
            pid, start, end = entry
        elif len(entry) == 2:
            # 2-length tuple = (pid, start)
            # End time must be taken from the next entry's start or +1 fallback
            pid, start = entry
            # Find next start
            next_start = None
            idx = gantt.index(entry)
            if idx + 1 < len(gantt) and len(gantt[idx + 1]) >= 2:
                next_start = gantt[idx + 1][1]
            end = next_start if next_start is not None else start + 1
        clean.append((pid, start, end))

    # Plot
    for pid, start, end in clean:
        ax.barh("CPU", end - start, left=start)
        ax.text((start + end) / 2, "CPU", pid, ha='center', va='center')

    ax.set_title(title)
    ax.set_xlabel("Time")
    plt.show()



# ---------------------------------------------------------
# Example Input (your sample table)
# ---------------------------------------------------------
processes = [
    {"PID": "P1", "AT": 0, "BT": 7, "P": 2},
    {"PID": "P2", "AT": 2, "BT": 4, "P": 1},
    {"PID": "P3", "AT": 4, "BT": 1, "P": 3},
    {"PID": "P4", "AT": 5, "BT": 4, "P": 2},
]

# RUN EXAMPLE
# fcfs_res, fcfs_g, cs = fcfs(processes)
# print(pd.DataFrame(fcfs_res))
# plot_gantt(fcfs_g, "FCFS Gantt Chart")


print("\n==================== FCFS ====================")
fcfs_res, fcfs_g, fcfs_cs = fcfs(processes)
print(pd.DataFrame(fcfs_res))
print("Context Switches:", fcfs_cs)
plot_gantt(fcfs_g, "FCFS Gantt Chart")

print("\n==================== SJF (Non-Preemptive) ====================")
sjf_res, sjf_g, sjf_cs = sjf(processes)
print(pd.DataFrame(sjf_res))
print("Context Switches:", sjf_cs)
plot_gantt(sjf_g, "SJF (Non-Preemptive) Gantt Chart")

print("\n==================== SRTF (Preemptive) ====================")
srtf_res, srtf_g, srtf_cs = srtf(processes)
print(pd.DataFrame(srtf_res))
print("Context Switches:", srtf_cs)
plot_gantt(srtf_g, "SRTF Gantt Chart")

print("\n==================== Priority (Preemptive) ====================")
prio_res, prio_g, prio_cs = priority_preemptive(processes)
print(pd.DataFrame(prio_res))
print("Context Switches:", prio_cs)
plot_gantt(prio_g, "Priority (Preemptive) Gantt Chart")