import copy
import random
random.seed(2453294) # 专属随机种子

def check_precedence(stations, tasks_data):
    """
    辅助函数：验证当前的工位分配是否满足所有紧前任务约束。
    原理：遍历分配结果，记录每个任务所在的工位索引。
    对于任何一个任务，其所有紧前任务所在的工位索引必须 <= 该任务的工位索引。
    """
    task_station_map = {}
    for i, station in enumerate(stations):
        for task in station:
            task_station_map[task] = i
            
    for task, info in tasks_data.items():
        if task not in task_station_map:
            continue # 如果有的任务还没分配，跳过
            
        current_idx = task_station_map[task]
        for pred in info['predecessors']:
            if pred in task_station_map:
                # 如果紧前任务的工位排在当前任务后面，说明违反了拓扑关系
                if task_station_map[pred] > current_idx:
                    return False
    return True

def moodie_young_choice(tasks_data, feasible, flag = 'max'):
    if flag == 'max':
        return max(feasible, key=lambda x: tasks_data[x]['time'])
    elif flag == 'min':
        return min(feasible, key=lambda x: tasks_data[x]['time'])
    else:
        return random.choice(feasible)
    
def solve_moodie_young(tasks_data, cycle_time, flag, tt_rule='default'):
    stations = []
    assigned = set()
    unassigned = set(tasks_data.keys())
    
    # Phrase 1 分配工位
    while unassigned:
        current_station = []
        current_time = 0
        
        while True:
            # 1. 找出所有候选任务 (尚未分配，且紧前任务都已分配)
            available = [t for t in unassigned if all(p in assigned for p in tasks_data[t]['predecessors'])]
            
            # 2. 过滤出能塞进当前工位的任务
            feasible = [t for t in available if current_time + tasks_data[t]['time'] <= cycle_time]
            
            if not feasible:
                break # 开新工位
                
            # 3. 根据规则：优先选择任务时间最大的
            # 作业第4问探索不同规则时，修改此处的 max 为 min 或 random.choice）!!!
            best_task = moodie_young_choice(tasks_data, feasible, flag)
            
            current_station.append(best_task)
            assigned.add(best_task)
            unassigned.remove(best_task)
            current_time += tasks_data[best_task]['time']
            
        stations.append(current_station)
        
    print(f"MY_Phase 1 初始分配完成，工位数量: {len(stations)}")

    # Phrase 2 优化策略
    improved = True
    iteration_count = 0
    
    while improved:
        improved = False
        iteration_count += 1
        
        station_times = [sum(tasks_data[t]['time'] for t in s) for s in stations]
        
        # 规则定义：
        # 1. 默认规则：最大配最小
        if tt_rule == 'default':
            max_idx = station_times.index(max(station_times))
            min_idx = station_times.index(min(station_times))

        # 2. 随机规则：随机抽两个
        elif tt_rule == 'random':
            import random
            idx1, idx2 = random.sample(range(len(stations)), 2)
            max_idx = idx1 if station_times[idx1] > station_times[idx2] else idx2
            min_idx = idx2 if station_times[idx1] > station_times[idx2] else idx1
            
        # 3. 相邻规则：遍历所有相邻对
        elif tt_rule == 'adjacent':
            max_diff = -1
            best_pair = (0, 1) 
            
            # 遍历寻找极差最大的相邻对
            for i in range(len(stations) - 1):
                diff = abs(station_times[i] - station_times[i+1])
                if diff > max_diff:
                    max_diff = diff
                    best_pair = (i, i+1)
            
            # 赋值给 max_idx 和 min_idx
            idx1, idx2 = best_pair
            max_idx = idx1 if station_times[idx1] > station_times[idx2] else idx2
            min_idx = idx2 if station_times[idx1] > station_times[idx2] else idx1
        
        max_time = station_times[max_idx]
        min_time = station_times[min_idx]
        
        if max_idx == min_idx:
            break # 极差为0
            
        # 策略 A: Transfer (转移) - 从最长工位移一个任务到最短工位
        transfer_done = False
        for task in list(stations[max_idx]):
            t_time = tasks_data[task]['time']
            
            # 转移的条件：转移后，不仅要填补最短工位，且不能让最短工位的新时间超过原来的最大时间
            if 0 < t_time < (max_time - min_time):
                # 深拷贝一份状态进行模拟
                temp_stations = copy.deepcopy(stations)
                temp_stations[max_idx].remove(task)
                temp_stations[min_idx].append(task)
                
                # 检查优先关系是否合法
                if check_precedence(temp_stations, tasks_data):
                    stations = temp_stations
                    improved = True
                    transfer_done = True
                    break # 成功转移一次后，重新计算各工位时间
                    
        if transfer_done:
            continue 

        # 策略 B: Trade (交换) - 最长工位和最短工位各出一个任务互换
        trade_done = False
        for t_max in list(stations[max_idx]):
            for t_min in list(stations[min_idx]):
                time_max = tasks_data[t_max]['time']
                time_min = tasks_data[t_min]['time']
                diff = time_max - time_min
                
                # 交换的条件：t_max 必须大于 t_min，且差值不能大于原先的极差
                if 0 < diff < (max_time - min_time):
                    temp_stations = copy.deepcopy(stations)
                    temp_stations[max_idx].remove(t_max)
                    temp_stations[max_idx].append(t_min)
                    temp_stations[min_idx].remove(t_min)
                    temp_stations[min_idx].append(t_max)
                    
                    if check_precedence(temp_stations, tasks_data):
                        stations = temp_stations
                        improved = True
                        trade_done = True
                        break
            if trade_done:
                break
                
    print(f"MY_Phase 2 T&T 优化完成，共迭代 {iteration_count} 次。")
    return stations, iteration_count

import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  
plt.rcParams['axes.unicode_minus'] = False

def my_visualize_stations(stations, tasks_data, cycle_time, flag):
    """
    绘制定制化装配线工位任务分配图
    任务编号在方块上方，时间在方块内，总时间在最右侧
    """

    fig, ax = plt.subplots(figsize=(14, 8))
    
    colors = plt.cm.tab20.colors + plt.cm.tab20b.colors
    
    y_labels = []
    
    for i, station in enumerate(stations):
        station_idx = len(stations) - i  # 倒序排列，工位1在上
        y_labels.append(f"工位 {i+1}")
        
        current_time = 0
    
        for j, task in enumerate(station):
            task_time = tasks_data[task]['time']
            ax.barh(station_idx, task_time, left=current_time, 
                    color=colors[task % len(colors)], edgecolor='black', height=0.45, alpha=0.85)
        
            text_x = current_time + task_time / 2
            
            # 1. 任务编号在方块上方 (通过 station_idx + 0.3 向上偏移)
            ax.text(text_x, station_idx + 0.28, f"T{task}", ha='center', va='bottom', 
                    color='black', fontweight='bold', fontsize=11)
            
            # 2. 任务时间在方块里面 (居中显示)
            font_s = 10 if task_time > 2 else 8
            ax.text(text_x, station_idx, f"{task_time}", ha='center', va='center', 
                    color='white', fontweight='bold', fontsize=font_s)
            
            current_time += task_time
            
        # 3. 在该工位最后一个方块的右侧边线外，写上总时间
        ax.text(current_time + 0.5, station_idx, f"总计: {current_time}", ha='left', va='center', 
                color='darkred', fontweight='bold', fontsize=12)
            
    # 设置 Y 轴标签
    ax.set_yticks(range(len(stations), 0, -1))
    ax.set_yticklabels(y_labels, fontsize=12)
    ax.set_xlabel("耗时 (单位时间)", fontsize=12)
    ax.set_title(f"Moodie-Young {flag} - 工位分配详情图", fontsize=16, pad=20)

    ax.axvline(x=cycle_time, color='red', linestyle='--', linewidth=2, 
               label=f'节拍限制 (CT = {cycle_time})')
    
    ax.set_xlim(0, cycle_time + 8)
    
    # 添加图例和网格辅助线
    ax.legend(loc='upper right', fontsize=11)
    ax.xaxis.grid(True, linestyle=':', alpha=0.7)
    
    # 优化边距
    plt.tight_layout()
    
    plt.savefig(f"MY_工位分配图_{flag}.png", dpi=300, bbox_inches='tight')
    print(f"图表已成功保存为：MY_工位分配图_{flag}.png")
    
    # plt.show()