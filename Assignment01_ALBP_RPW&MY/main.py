import rpw_method as rpw
import moodieyoung_method as my
import utils

#1. 任务载入--任务编号：任务时间 (time), 紧前任务 (predecessors)
tasks_data = {
    1: {"time": 29, "predecessors": []},
    2: {"time": 3, "predecessors": [1]},
    3: {"time": 5, "predecessors": [2]},
    4: {"time": 22, "predecessors": [3]},
    5: {"time": 6, "predecessors": [1]},
    6: {"time": 14, "predecessors": [5]},
    7: {"time": 2, "predecessors": [1, 6]},
    8: {"time": 5, "predecessors": [6]},
    9: {"time": 22, "predecessors": [8]},
    10: {"time": 30, "predecessors": [1]},
    11: {"time": 27, "predecessors": [4]},
    12: {"time": 29, "predecessors": [1]},
    13: {"time": 23, "predecessors": [9]},
    14: {"time": 2, "predecessors": [7, 10]},
    15: {"time": 19, "predecessors": [14]},
    16: {"time": 29, "predecessors": [15]},
    17: {"time": 2, "predecessors": []},
    18: {"time": 2, "predecessors": [7, 12]},
    19: {"time": 19, "predecessors": [18]},
    20: {"time": 32, "predecessors": [17, 19]},
    21: {"time": 6, "predecessors": [16, 20]},
    22: {"time": 10, "predecessors": [21]},
    23: {"time": 16, "predecessors": [22]},
    24: {"time": 23, "predecessors": [23]},
    25: {"time": 5, "predecessors": [21]},
    26: {"time": 5, "predecessors": [25]},
    27: {"time": 5, "predecessors": [24, 26]},
    28: {"time": 40, "predecessors": [11, 13, 27]},
    29: {"time": 2, "predecessors": [28]},
    30: {"time": 5, "predecessors": [21]},
    31: {"time": 5, "predecessors": [30]},
    32: {"time": 1, "predecessors": [21, 31]},
    33: {"time": 40, "predecessors": [11, 13, 27, 32]},
    34: {"time": 2, "predecessors": [27]},
    35: {"time": 5, "predecessors": [33]}
}

CYCLE_TIME = 53

# rpw方法
rpw_result = rpw.solve_rpw(tasks_data, CYCLE_TIME)
# MoodieYoung方法--flag表明选择任务的类型 max/min/random 最大/最小/随机 工位时间 默认为 max
flag = 'max'
my_result, iterations = my.solve_moodie_young(tasks_data, CYCLE_TIME, flag)

# 可视化
# rpw.rpw_visualize_stations(rpw_result, tasks_data, CYCLE_TIME)
# my.my_visualize_stations(my_result, tasks_data, CYCLE_TIME, flag)

# ===评估===
# 评估 RPW 法
rpw_le, rpw_si, rpw_times = utils.calculate_metrics(rpw_result, tasks_data, CYCLE_TIME)
print(f"[分级位置权值法 RPW]")
print(f"工位数量: {len(rpw_result)}")
print(f"各工位时间: {rpw_times}")
print(f"平衡率 (LE): {rpw_le:.2f}%")
print(f"平滑指数 (SI): {rpw_si:.2f}\n")

# 评估 莫迪-杨法 默认max方法
my_le, my_si, my_times = utils.calculate_metrics(my_result, tasks_data, CYCLE_TIME)
print(f"[莫迪-杨法 Moodie-Young_max]")
print(f"工位数量: {len(my_result)}")
print(f"各工位时间: {my_times}")
print(f"平衡率 (LE): {my_le:.2f}%")
print(f"平滑指数 (SI): {my_si:.2f}\n")

# 莫迪-杨 三种工位排序规则对比
utils.run_exploration_experiment(tasks_data, CYCLE_TIME)
# 莫迪-杨 三种工位选择规则对比
utils.run_tt_exploration_experiment(tasks_data, CYCLE_TIME)