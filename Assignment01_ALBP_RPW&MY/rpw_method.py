# 1.rpw方法
def solve_rpw(tasks_data, cycle_time):
    successors = {i: [] for i in tasks_data}
    for task, info in tasks_data.items():
        for p in info['predecessors']:
            successors[p].append(task)
            
    def get_all_successors(node):
        all_succ = set()
        def dfs(curr):
            for succ in successors[curr]:
                if succ not in all_succ:
                    all_succ.add(succ)
                    dfs(succ)
        dfs(node)
        return all_succ

    pw_dict = {}
    for task in tasks_data:
        all_succ = get_all_successors(task)
        # PW = 自身时间 + 所有后继任务的时间之和
        pw = tasks_data[task]['time'] + sum(tasks_data[s]['time'] for s in all_succ)
        pw_dict[task] = pw
        
    # 降序
    sorted_tasks = sorted(pw_dict.keys(), key=lambda x: pw_dict[x], reverse=True)
    
    # 分配
    stations = []  # 存放每个工位的任务列表
    assigned = set()
    
    while len(assigned) < len(tasks_data):
        current_station = []
        current_time = 0
        
        task_added = True
        while task_added:
            task_added = False
            for task in sorted_tasks:
                if task in assigned:
                    continue
                # 检查紧前任务是否都已分配
                pre_assigned = all(p in assigned for p in tasks_data[task]['predecessors'])
                # 检查时间
                time_fits = (current_time + tasks_data[task]['time']) <= cycle_time
                
                if pre_assigned and time_fits:
                    current_station.append(task)
                    assigned.add(task)
                    current_time += tasks_data[task]['time']
                    task_added = True
                    # 重新从头遍历以保证优先级
                    break 
                    
        stations.append(current_station)
        
    return stations


import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  
plt.rcParams['axes.unicode_minus'] = False

def rpw_visualize_stations(stations, tasks_data, cycle_time):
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
    ax.set_title("RPW - 工位分配详情图", fontsize=16, pad=20)

    ax.axvline(x=cycle_time, color='red', linestyle='--', linewidth=2, 
               label=f'节拍限制 (CT = {cycle_time})')
    
    ax.set_xlim(0, cycle_time + 8)
    
    # 添加图例和网格辅助线
    ax.legend(loc='upper right', fontsize=11)
    ax.xaxis.grid(True, linestyle=':', alpha=0.7)
    
    # 优化边距
    plt.tight_layout()
    
    plt.savefig("RPW_工位分配图.png", dpi=300, bbox_inches='tight')
    print("图表已成功保存为：RPW_工位分配图.png")
    
    # plt.show()