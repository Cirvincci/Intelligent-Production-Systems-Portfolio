import math
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import moodieyoung_method as my

def calculate_metrics(stations, tasks_data, cycle_time):
    """
    计算装配线的平衡率和平滑指数
    param stations: 工位分配结果列表 (List of Lists)
    param tasks_data: 包含任务时间的字典
    param cycle_time: 节拍时间
    return: 平衡率 (float), 平滑指数 (float), 各工位时间列表 (list)
    """
    k_stations = len(stations)
    total_task_time = sum(info['time'] for info in tasks_data.values())
    station_times = [sum(tasks_data[task]['time'] for task in station) for station in stations]
    t_max = max(station_times)
    
    # 平衡率
    line_efficiency = (total_task_time / (k_stations * cycle_time)) * 100
    
    # 平滑指数
    smoothing_index = math.sqrt(sum((t_max - t_k)**2 for t_k in station_times))
    
    return line_efficiency, smoothing_index, station_times

def run_exploration_experiment(tasks_data, cycle_time):
    # 定义要探索的规则
    rules = ['max', 'min', 'random']
    rule_names = ['时间最大优先 (默认)', '时间最小优先', '随机分配']
    
    results = []
    
    # 遍历每种规则进行测试
    for rule, name in zip(rules, rule_names):
        stations, iterations = my.solve_moodie_young(tasks_data, cycle_time, flag=rule)

        le, si, times = calculate_metrics(stations, tasks_data, cycle_time)
        
        results.append({
            '分配规则 (Phase 1)': name,
            '工位数量 (个)': len(stations),
            '平衡率 LE (%)': round(le, 2),
            '平滑指数 SI': round(si, 2)
        })

    df_results = pd.DataFrame(results)
    print("\n================ 莫迪-杨法 探索性实验结果 ================")
    print(df_results.to_markdown(index=False))
    
    df_results.to_excel("Moodie_Young_探索实验结果.xlsx", index=False)
    print("数据表已保存为：Moodie_Young_探索实验结果.xlsx")

    # 制作对比柱状图 (使用 Matplotlib)

    fig, ax1 = plt.subplots(figsize=(10, 6))

    x = np.arange(len(rule_names))
    width = 0.35 

    # 画第一组柱子：工位数量 (主 Y 轴)
    color1 = '#1f77b4'
    bars1 = ax1.bar(x - width/2, df_results['工位数量 (个)'], width, label='工位数量', color=color1)
    ax1.set_ylabel('工位数量 (个)', color=color1, fontsize=12, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color1)
    ax1.set_ylim(0, max(df_results['工位数量 (个)']) + 3) # 留出空间写数字

    # 画第二组柱子：平滑指数 (次 Y 轴)
    ax2 = ax1.twinx()  # 共享 X 轴
    color2 = '#ff7f0e'
    bars2 = ax2.bar(x + width/2, df_results['平滑指数 SI'], width, label='平滑指数 (SI)', color=color2)
    ax2.set_ylabel('平滑指数 (越低越好)', color=color2, fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=color2)
    ax2.set_ylim(0, max(df_results['平滑指数 SI']) * 1.3)

    # 在柱子上添加具体数值标签
    for bar in bars1:
        ax1.annotate(f'{bar.get_height()}',
                     xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                     xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', color=color1, fontweight='bold')
    for bar in bars2:
        ax2.annotate(f'{bar.get_height()}',
                     xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                     xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', color=color2, fontweight='bold')

    # 设置图表标题和 X 轴标签
    ax1.set_xticks(x)
    ax1.set_xticklabels(rule_names, fontsize=11)
    plt.title('莫迪-杨法：不同初始排序规则对工位数量与平滑指数的影响', fontsize=14, pad=15)

    # 合并图例
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

    plt.tight_layout()
    plt.savefig("排序规则_探索实验对比图.png", dpi=300)
    print("图表已保存为：排序规则_探索实验对比图.png")
    
    
def run_tt_exploration_experiment(tasks_data, cycle_time):
    # 定义要探索的 T&T 规则
    tt_rules = ['default', 'random', 'adjacent']
    rule_names = ['默认规则\n(最大配最小)', '随机配对规则\n(Random)', '相邻工位规则\n(Adjacent)']
    
    si_results = []
    iter_results = []
    
    # 遍历每种规则进行测试 (这里假设 Phase 1 固定使用 'max' 规则)
    for rule in tt_rules:
        # 运行算法 (注意：这里需要接收两个返回值)
        stations, iterations = my.solve_moodie_young(tasks_data, cycle_time, flag='max', tt_rule=rule)
        
        # 计算指标
        _, si, _ = calculate_metrics(stations, tasks_data, cycle_time)
        
        si_results.append(si)
        iter_results.append(iterations)

    # ==========================================
    # 制作精美的双指标柱状图
    # ==========================================
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei']  
    plt.rcParams['axes.unicode_minus'] = False

    x = np.arange(len(rule_names))
    width = 0.35  # 柱子宽度

    # 1. 绘制平滑指数 SI (主 Y 轴，越低越好)
    color_si = '#2ca02c' # 绿色
    bars_si = ax1.bar(x - width/2, si_results, width, label='平滑指数 (SI)', color=color_si, alpha=0.8)
    ax1.set_ylabel('平滑指数 (越低代表越平衡)', color=color_si, fontsize=12, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=color_si)
    ax1.set_ylim(0, max(si_results) * 1.3)

    # 2. 绘制迭代次数 (次 Y 轴)
    ax2 = ax1.twinx() 
    color_iter = '#9467bd' # 紫色
    bars_iter = ax2.bar(x + width/2, iter_results, width, label='收敛迭代次数', color=color_iter, alpha=0.8)
    ax2.set_ylabel('迭代次数 (次)', color=color_iter, fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor=color_iter)
    ax2.set_ylim(0, max(iter_results) * 1.3)

    # 3. 为柱子添加具体数值标签
    for bar in bars_si:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                 f'{bar.get_height():.2f}', ha='center', va='bottom', color=color_si, fontweight='bold')
                 
    for bar in bars_iter:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, 
                 f'{int(bar.get_height())}', ha='center', va='bottom', color=color_iter, fontweight='bold')

    # 4. 图表排版与美化
    ax1.set_xticks(x)
    ax1.set_xticklabels(rule_names, fontsize=11)
    plt.title('Trade & Transfer 阶段：不同工位选择规则的性能对比', fontsize=15, pad=20)
    
    # 合并图例
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', bbox_to_anchor=(0, 1))
    
    # 添加网格线辅助阅读
    ax1.yaxis.grid(True, linestyle='--', alpha=0.3)

    plt.tight_layout()
    # 保存高清大图用于报告
    plt.savefig("TT规则_探索实验对比图.png", dpi=300, bbox_inches='tight')
    print("图表已成功保存为：TT规则_探索实验对比图.png")
    
    plt.show()