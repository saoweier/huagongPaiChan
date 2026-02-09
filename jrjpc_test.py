import heapq
from dataclasses import dataclass
from sys import thread_info
from typing import List, Optional, Dict, Set, Tuple, Any
from DBconnect import MSSQL
from datetime import datetime,timedelta
import math
from copy import deepcopy
from collections import defaultdict
from collections import defaultdict
import copy
import re

@dataclass
class Bucket:
    id: int
    jrj_name: str   #浸润剂品种
    jialiao_weight: float  # 剩余需要加料的重量（kg）
    available_time: Any  # 可用时间，类型可能是float或str
    jialiao_time: float  # 加料所需时间（小时）
    xhsd: float  # 每小时消耗速度（kg/h）
    max_jialiao_weight: float  # 单次最大加料量（kg）
    current_weight: float  # 当前重量（kg）
    line: int
    yxj: int    # 优先级
    xishi: bool    #加料完成状态
    color: str  # 品种颜色

def get_xjy(bucket: Bucket):
    """
    检查新旧油比是否满足加料条件（大于等于3）
    """
    # if bucket.jialiao_weight > bucket.max_jialiao_weight:
    #     jialiao_weight_split(bucket)
    jialiao_weight = bucket.jialiao_weight[bucket.jialiao_split_times]
    
    # 新旧油比 = 新油(jialiao_weight) / 旧油(current_weight)
    if bucket.current_weight <= 0:  # 如果当前重量为0或负数，认为满足条件（紧急情况）
        return 3
    elif bucket.current_weight-bucket.jialiao_time*bucket.xhsd > 0:
        return round((jialiao_weight / (bucket.current_weight-bucket.jialiao_time*bucket.xhsd)),2)
    elif bucket.current_weight-bucket.jialiao_time*bucket.xhsd <= 0:
        return round((jialiao_weight / 1),2)
    
def round_to_00_50(n):
    remainder = n % 100
    if remainder < 50:
        if remainder == 0:
            return n
        else:
            return n - remainder + 100
    else:
        return n - remainder + 100

def round_to_nearest_500(n):
    """
    规整到最近的500的倍数
    规则：找到最接近n的500的倍数
    例如：
    - 3750 → 4000 (4000比3500更接近3750，或者取中间值则选择更大的)
    - 3500 → 3500 (已经是500的倍数)
    - 3673.98 → 4000
    """
    remainder_500 = n % 500
    if remainder_500 == 0:
        return int(n)

    # 向下取整到上一个500的倍数
    rounded_down = int(n - remainder_500)
    # 向上取整到下一个500的倍数
    rounded_up = int(n - remainder_500 + 500)

    # 选择更接近原始值的（如果距离相等，选择较大的）
    if n - rounded_down <= rounded_up - n:
        return rounded_down
    else:
        return rounded_up

def round_up_to_500_1000(n):
    """
    向上规整到500或1000的倍数
    规则：
    1. 找到大于等于n的最小500的倍数
    2. 如果该倍数也是100的倍数，则优先选择
    3. 选择最接近原始值的

    例如：
    - 3673.98 → 4000 (500的倍数中大于等于3673.98且最接近的)
    - 3500 → 3500 (已经是500的倍数)
    - 3501 → 4000 (下一个500的倍数)
    """
    # 计算n相对于500的余数
    remainder_500 = n % 500

    if remainder_500 == 0:
        return int(n)
    else:
        # 向上取整到下一个500的倍数
        rounded_up = int(n - remainder_500 + 500)
        return rounded_up

def jialiao_weight_split1(bucket: Bucket, current_time=0):
    """
    加料重量拆分成多次加料
    """
    # 计算需要拆分的次数
    split_times = math.ceil(bucket.jialiao_weight / bucket.max_jialiao_weight)
    min_weight = 500

    if split_times > 1:
        if split_times*bucket.max_jialiao_weight == bucket.jialiao_weight:
            bucket.jialiao_weight = [bucket.jialiao_weight/split_times for i in range(split_times)]
            return bucket
        elif split_times == 2:
            firstFeedWeight = bucket.max_jialiao_weight
            secondFeedWeight = bucket.jialiao_weight - bucket.max_jialiao_weight
            if secondFeedWeight < min_weight:
                min_jialiao_weiht = (bucket.current_weight-bucket.jialiao_time*bucket.xhsd) * 3
                min_jialiao_weiht = round_to_00_50(min_jialiao_weiht)
                if (bucket.jialiao_weight - min_jialiao_weiht >= min_weight and min_jialiao_weiht <= bucket.max_jialiao_weight):
                    firstFeedWeight = min_jialiao_weiht
                    secondFeedWeight = bucket.jialiao_weight - min_jialiao_weiht
                elif (bucket.jialiao_weight - min_jialiao_weiht < min_weight):
                    if (bucket.available_time <= 3):
                        firstFeedWeight = min_jialiao_weiht
                        secondFeedWeight = bucket.jialiao_weight - min_jialiao_weiht
                    else:
                        secondFeedWeight = min_weight
                        firstFeedWeight = bucket.jialiao_weight - secondFeedWeight
            bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight]
            return bucket
        elif split_times > 2:
            if (split_times == 3):
                # 第1次新旧油需要满足3：1，第2次不需要，第3次需要
                firstAndSecond = bucket.jialiao_weight - bucket.max_jialiao_weight #第一次和第二次的加料重量总和
                afterWeight = bucket.current_weight - bucket.jialiao_time*bucket.xhsd*2 + firstAndSecond   #前两次加料的后的重量(不计算中间的消耗)
                # wait_time = (afterWeight - bucket.max_jialiao_weight/3)/bucket.xhsd - bucket.jialiao_time   #前两次加完料后到满足第三次加料的所需时间
                # print(wait_time)

                firstFeedWeight = bucket.max_jialiao_weight
                secondFeedWeight = firstAndSecond - bucket.max_jialiao_weight
                lastFeedWeight = bucket.max_jialiao_weight
                # 如果第二次加料重量过小，适当增加重量，方便配置
                if secondFeedWeight < min_weight:
                    secondFeedWeight = min_weight
                    firstFeedWeight = firstAndSecond - secondFeedWeight
                bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight, lastFeedWeight]
            elif (split_times == 4):
                firstFeedWeight = bucket.max_jialiao_weight
                thirdFeedWeight = bucket.max_jialiao_weight
                lastFeedWeight = bucket.max_jialiao_weight
                secondFeedWeight = bucket.jialiao_weight - firstFeedWeight - thirdFeedWeight - lastFeedWeight
                if secondFeedWeight < min_weight:
                    secondFeedWeight = min_weight
                    lastFeedWeight = bucket.jialiao_weight - firstFeedWeight - thirdFeedWeight - secondFeedWeight
                bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight, thirdFeedWeight, lastFeedWeight]

            return bucket



            
    else:
        bucket.jialiao_weight = [bucket.jialiao_weight]
        return bucket

def jialiao_weight_split(bucket: Bucket, current_time):
    """
    加料重量拆分成多次加料
    优化策略：
    1. 第1次：满足3:1比例（新旧油比 >= 3）
    2. 第2次/3次：尽量使用max_jialiao_weight，减少配置次数
    """
    # 计算需要拆分的次数
    split_times = math.ceil(bucket.jialiao_weight / bucket.max_jialiao_weight)
    min_weight = 500

    if split_times > 1:
        if split_times*bucket.max_jialiao_weight == bucket.jialiao_weight:
            bucket.jialiao_weight = [bucket.jialiao_weight/split_times for i in range(split_times)]
            return bucket
        elif split_times == 2:
            # 尝试使用max_jialiao_weight作为第2次加料
            firstFeedWeight = bucket.jialiao_weight - bucket.max_jialiao_weight

            # 检查是否满足3:1比例
            min_jialiao_weight = (bucket.current_weight - bucket.jialiao_time*bucket.xhsd) * 3
            if min_jialiao_weight > 0 and bucket.current_weight > 0 and firstFeedWeight < min_jialiao_weight:
                # 如果不满足3:1，使用最小加料量
                firstFeedWeight = round_up_to_500_1000(min_jialiao_weight)
                if firstFeedWeight > bucket.max_jialiao_weight:
                    # 如果最小加料量超过最大值，使用最大值
                    firstFeedWeight = bucket.max_jialiao_weight

            # 确保第1次加料重量 >= min_weight
            if firstFeedWeight < min_weight:
                firstFeedWeight = min_weight

            # 计算第2次加料重量
            secondFeedWeight = bucket.jialiao_weight - firstFeedWeight

            # 向上取整到500/1000
            firstFeedWeight = round_up_to_500_1000(firstFeedWeight)
            secondFeedWeight = round_up_to_500_1000(secondFeedWeight)

            bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight]
            return bucket
        elif split_times > 2:
            if (split_times == 3):
                # 第1次：计算最小加料量（满足3:1比例）
                min_jialiao_weight = (bucket.current_weight - bucket.jialiao_time*bucket.xhsd) * 3

                if min_jialiao_weight > 0 and bucket.current_weight > 0:
                    # 使用最小加料量作为第1次
                    firstFeedWeight = round_up_to_500_1000(min_jialiao_weight)

                    # 如果最小加料量超过最大值，使用最大值
                    if firstFeedWeight > bucket.max_jialiao_weight:
                        firstFeedWeight = bucket.max_jialiao_weight

                    # 计算剩余重量
                    remaining_weight = bucket.jialiao_weight - firstFeedWeight

                    # 第2次/3次：尽量使用max_jialiao_weight，但确保不超过最大值
                    # 第2次使用最大值，第3次使用剩余重量
                    secondFeedWeight = bucket.max_jialiao_weight
                    lastFeedWeight = remaining_weight - secondFeedWeight

                    # 如果第3次超过最大值，调整第2次和第3次
                    if lastFeedWeight > bucket.max_jialiao_weight:
                        # 第2次和第3次都使用最大值
                        secondFeedWeight = bucket.max_jialiao_weight
                        lastFeedWeight = bucket.max_jialiao_weight

                    # 确保满足最小重量
                    if secondFeedWeight < min_weight:
                        secondFeedWeight = min_weight
                        lastFeedWeight = remaining_weight - secondFeedWeight
                    if lastFeedWeight < min_weight:
                        lastFeedWeight = min_weight

                    bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight, lastFeedWeight]
                else:
                    # 如果current_weight <= 0或xhsd = 0，使用默认策略
                    firstAndSecond = bucket.jialiao_weight - bucket.max_jialiao_weight
                    firstFeedWeight = bucket.max_jialiao_weight
                    secondFeedWeight = firstAndSecond - bucket.max_jialiao_weight
                    lastFeedWeight = bucket.max_jialiao_weight

                    if secondFeedWeight < min_weight:
                        secondFeedWeight = min_weight
                        firstFeedWeight = firstAndSecond - secondFeedWeight

                    bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight, lastFeedWeight]

            elif (split_times == 4):
                # 第1次：计算最小加料量（满足3:1比例）
                min_jialiao_weight = (bucket.current_weight - bucket.jialiao_time*bucket.xhsd) * 3

                if min_jialiao_weight > 0 and bucket.current_weight > 0:
                    # 使用最小加料量作为第1次
                    firstFeedWeight = round_up_to_500_1000(min_jialiao_weight)

                    # 如果最小加料量超过最大值，使用最大值
                    if firstFeedWeight > bucket.max_jialiao_weight:
                        firstFeedWeight = bucket.max_jialiao_weight

                    # 计算剩余重量
                    remaining_weight = bucket.jialiao_weight - firstFeedWeight

                    # 第2次/3次/4次：尽量使用max_jialiao_weight
                    if remaining_weight > 3 * bucket.max_jialiao_weight:
                        # 剩余重量足够三次最大加料
                        secondFeedWeight = bucket.max_jialiao_weight
                        thirdFeedWeight = bucket.max_jialiao_weight
                        lastFeedWeight = remaining_weight - secondFeedWeight - thirdFeedWeight
                    else:
                        # 剩余重量不足，平均分配
                        each_remaining = remaining_weight / 3
                        secondFeedWeight = round_to_nearest_500(each_remaining)
                        thirdFeedWeight = round_to_nearest_500(each_remaining)
                        lastFeedWeight = round_to_nearest_500(each_remaining)

                    # 确保满足最小重量
                    if secondFeedWeight < min_weight:
                        secondFeedWeight = min_weight
                    if thirdFeedWeight < min_weight:
                        thirdFeedWeight = min_weight
                    if lastFeedWeight < min_weight:
                        lastFeedWeight = min_weight

                    bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight, thirdFeedWeight, lastFeedWeight]
                else:
                    # 如果current_weight <= 0或xhsd = 0，使用默认策略
                    firstFeedWeight = bucket.max_jialiao_weight
                    thirdFeedWeight = bucket.max_jialiao_weight
                    lastFeedWeight = bucket.max_jialiao_weight
                    secondFeedWeight = bucket.jialiao_weight - firstFeedWeight - thirdFeedWeight - lastFeedWeight
                    if secondFeedWeight < min_weight:
                        secondFeedWeight = min_weight
                        lastFeedWeight = bucket.jialiao_weight - firstFeedWeight - thirdFeedWeight - secondFeedWeight
                    bucket.jialiao_weight = [firstFeedWeight, secondFeedWeight, thirdFeedWeight, lastFeedWeight]

            return bucket

    else:
        bucket.jialiao_weight = [bucket.jialiao_weight]
        return bucket
    
    
# 检查所有的桶，将不需要加料的桶剔除
def check_jiaoliao_dvc(buckets: List[Bucket]) -> List[dict]:
    need_jialiao_buckets = []
    # 检查需要加料的桶,剔除掉不需要加料的
    for bucket in buckets:
        if bucket.jialiao_weight > 0 and '手工罐' not in bucket.id:
            if bucket.xhsd == 0:
                bucket.current_weight = 0
                need_jialiao_buckets.append(bucket)
            else:
                need_jialiao_buckets.append(bucket)

    return need_jialiao_buckets

def get_jialiao_weight(jialiao_weight):
    """获取用于比较的 jialiao_weight 值（列表取第一个，浮点数直接返回）"""
    if isinstance(jialiao_weight, list) and jialiao_weight:
        return jialiao_weight[0]
    return jialiao_weight if isinstance(jialiao_weight, (int, float)) else 0

def assign_prep_tank(buckets, current_time,active_peizhi_tank):
    """
    分配配置罐，检查是否需要拆分加料量
    """
    # 配置轨道
    all_peizhi_tanks = [1,2,3,4]

    prep_jialiao_tank = []
    number101=0
    number102=0

    for bucket in buckets:

        if bucket.yxj <= 3:
            prep_jialiao_tank.append(bucket)
            if bucket == []:
                continue
            elif bucket.line == '101':
                number101 += 1
            else:
                number102 += 1

    if prep_jialiao_tank == [] and buckets != []:
        for bucket in buckets:
            prep_jialiao_tank.append(bucket)
            print(bucket.id, bucket.jrj_name, bucket.jialiao_weight, bucket.available_time, bucket.jialiao_time, bucket.xhsd, bucket.max_jialiao_weight, bucket.current_weight, bucket.line, bucket.yxj, bucket.xishi)

    tank_assignments = []  # 记录 jialiao_tank 和配制罐的分配
    prep_tank = [b for b in prep_jialiao_tank if b != []]

    sorted_buckets = sorted(prep_tank, key=lambda x: (x.yxj, x.available_time ,-x.xhsd))

    for jialiao_tank in sorted_buckets:
        skip = False
        for bb in tank_assignments:
            if jialiao_tank.id == bb['bucket'].id:
                skip = True
                break
        if skip:
            continue
        peizhi_tank = [tank for tank in all_peizhi_tanks if tank not in active_peizhi_tank] #当前可用配制罐
        jialiao_weight = jialiao_tank.jialiao_weight[jialiao_tank.jialiao_split_times]
        if peizhi_tank:

            if jialiao_tank.yxj <= 1:
                if jialiao_tank.line == '101':
                    result = any(x in peizhi_tank for x in [1,2])
                    if result:
                        available_tanks = [tank for tank in peizhi_tank if tank in [1, 2] and tank not in active_peizhi_tank]
                    else:
                        available_tanks = [tank for tank in peizhi_tank if tank not in active_peizhi_tank]
                    # print(available_tanks)

                    active_peizhi_tank.append(available_tanks[0])
                    jialiao_tank.jialiao_weight = jialiao_weight
                    tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                    # jialiao_tank.jialiao_split_times += 1
                    number101 -= 1
                else:
                    result = any(x in peizhi_tank for x in [3,4])
                    if result:
                        available_tanks = [tank for tank in peizhi_tank if tank in [3, 4] and tank not in active_peizhi_tank]
                    else:
                        available_tanks = [tank for tank in peizhi_tank if tank not in active_peizhi_tank]
                    # print(available_tanks)

                    active_peizhi_tank.append(available_tanks[0])
                    jialiao_tank.jialiao_weight = jialiao_weight
                    tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                    # jialiao_tank.jialiao_split_times += 1
                    number102 -= 1
            else:
                number_101_peizhi_tank,number_102_peizhi_tank = 0,0
                # 计算101，102可用配制罐数量
                for tank in peizhi_tank:
                    if tank < 3:
                        number_101_peizhi_tank += 1
                    else:
                        number_102_peizhi_tank += 1

                if jialiao_tank.line == '101':
                    result = any(x in peizhi_tank for x in [1,2])
                    if result:
                        available_tanks = [tank for tank in peizhi_tank if tank in [1, 2] and tank not in active_peizhi_tank]
                        active_peizhi_tank.append(available_tanks[0])
                        jialiao_tank.jialiao_weight = jialiao_weight
                        tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                        # jialiao_tank.jialiao_split_times += 1
                    else:
                        if number102 >= number_102_peizhi_tank: #102线满足加料条件的大于等于102线剩余配置罐数量的时候，101线的不抢占罐子
                            continue
                        else:
                            available_tanks = [tank for tank in peizhi_tank if tank not in active_peizhi_tank]
                            active_peizhi_tank.append(available_tanks[0])
                            jialiao_tank.jialiao_weight = jialiao_weight
                            tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                            # jialiao_tank.jialiao_split_times += 1
                    number101 -= 1
                else:
                    result = any(x in peizhi_tank for x in [3,4])
                    if result:
                        available_tanks = [tank for tank in peizhi_tank if tank in [3, 4] and tank not in active_peizhi_tank]
                        active_peizhi_tank.append(available_tanks[0])

                        jialiao_tank.jialiao_weight = jialiao_weight
                        tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                        # jialiao_tank.jialiao_split_times += 1
                    else:
                        if jialiao_tank.available_time < 4.5:
                            available_tanks = [tank for tank in peizhi_tank if tank not in active_peizhi_tank]
                            active_peizhi_tank.append(available_tanks[0])
                            jialiao_tank.jialiao_weight = jialiao_weight
                            tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                        elif number101 >= number_101_peizhi_tank: #101线满足加料条件的大于等于101线剩余配置罐数量的时候，102线的不抢占罐子
                            continue
                        else:
                            available_tanks = [tank for tank in peizhi_tank if tank not in active_peizhi_tank]
                            active_peizhi_tank.append(available_tanks[0])
                            jialiao_tank.jialiao_weight = jialiao_weight
                            tank_assignments.append({'peizhi_tank':available_tanks[0], 'bucket':jialiao_tank})
                            # jialiao_tank.jialiao_split_times += 1
                    number102 -= 1
        else:
            break


    # print(tank_assignments)
    return current_time, tank_assignments

#  找到下一次需要加料的桶
def find_next_jialiao_buckets(buckets, current_time, active_peizhi_tank):
    # 找到下一次需要加料的桶
    for b in buckets:
        time = round(b.current_weight/b.xhsd,2) if b.xhsd != 0 else 0
        b.available_time = time
        xjy = get_xjy(b)

        if b.xhsd == 0:
            b.yxj = 0
        elif time <= 2.5:
            b.yxj = 1
        elif time <= 5 and (xjy >= 3):
            b.yxj = 2
        elif (xjy >= 3):
            b.yxj = 3
        else:
            b.yxj = 4

        if b.jialiao_split_times % 2 == 1:
            if b.yxj > 3:
                b.yxj = 3

    # print(wait_jialiao_buckets)
    sorted_buckets = sorted(buckets, key=lambda x: (x.yxj, x.available_time, -sum(x.jialiao_weight)))
    current_time, peizhi_buckets = assign_prep_tank(sorted_buckets, current_time, active_peizhi_tank)
    
    return current_time, peizhi_buckets

def find_next_time_point(buckets):
    min_time = 0
    jialiao_time = 0  # 初始化jialiao_time
    for b in buckets:
        if b.jialiao_weight > b.max_jialiao_weight:
            b = jialiao_weight_split(b, 0)
            if b:
                jialiao_weight = get_jialiao_weight(b.jialiao_weight)
            else:
                continue
        else:
            jialiao_weight = b.jialiao_weight

        time = (b.current_weight - (jialiao_weight/3)) / b.xhsd
        if min_time > time:
            min_time = time
            jialiao_time = b.jialiao_time
        elif min_time == 0:
            min_time = time
            jialiao_time = b.jialiao_time

    min_time -= jialiao_time
    min_time = 0 if min_time < 0 else min_time
    return round(min_time,1)
    
def safe_val(val, default=0):
    """简化版本，处理常见空值"""
    if val is None:
        return default
    if isinstance(val, float) and val != val:  # NaN检查：NaN != NaN
        return default
    if val == 'NaN' or val == 'Nan':
        return default
    return val



# --------------------------------------------------------合并配置算法----------------------------------------
def bucket_snapshot(bucket, extra: dict):
    """
    记录被合并桶的完整信息 + 合并上下文
    """
    snap = {
        "id": bucket.id,
        "jrj_name": bucket.jrj_name,
        "jialiao_weight": bucket.jialiao_weight.copy(),
        "available_time": bucket.available_time,
        "jialiao_time": bucket.jialiao_time,
        "xhsd": bucket.xhsd,
        "max_jialiao_weight": bucket.max_jialiao_weight,
        "current_weight": bucket.current_weight,
        "line": bucket.line,
        "yxj": bucket.yxj,
        "xishi": bucket.xishi,
    }
    snap.update(extra)
    return snap

def parse_base_name(jrj_name: str) -> str:
    return jrj_name.split("(")[0]

def parse_solid(jrj_name: str):
    """
    - 字母+数字：取数字
    - 只有字母：返回 None（不参与合并）
    """
    m = re.search(r"\((.*?)\)", jrj_name)
    if not m:
        return None

    content = m.group(1)
    nums = re.findall(r"\d+\.?\d*", content)
    if not nums:
        return None

    return float(nums[0])

def calc_wait_time_for_3to1(bucket, add_weight):
    """
    首次加料：加料重量 : 当前余量 >= 3 : 1
    """
    if bucket.current_weight <= 0:
        return 0

    if add_weight / bucket.current_weight >= 3:
        return 0

    target = add_weight / 3
    delta = bucket.current_weight - target
    if delta <= 0:
        return 0

    return delta / bucket.xhsd - bucket.jialiao_time

def is_time_safe(bucket, wait_time):
    """
    不断料校验（最高优先级）
    """
    return wait_time < float(bucket.available_time)

def try_merge_once(main, sub, main_idx, sub_idx, merge_logs):
    main_solid = parse_solid(main.jrj_name)
    sub_solid = parse_solid(sub.jrj_name)

    if main_solid is None or sub_solid is None:
        return False

    # 只能低 → 高
    if sub_solid > main_solid:
        return False

    w_main = main.jialiao_weight[main_idx]
    w_sub = sub.jialiao_weight[sub_idx]

    if w_sub >= sub.max_jialiao_weight:
        return False

    converted_weight = round(w_sub * (sub_solid / main_solid), 0)
    merged_weight = w_main + converted_weight

    if merged_weight > main.max_jialiao_weight:
        return False

    # ===== 时间校验 =====
    wait_time = 0
    if main_idx == 0:
        wait_time += calc_wait_time_for_3to1(main, w_main)

    wait_time += main.jialiao_time

    if not is_time_safe(main, wait_time):
        return False

    # ===== 执行合并 =====
    main.jialiao_weight[main_idx] = merged_weight

    # ===== 日志升级 =====
    log_item = bucket_snapshot(
        sub,
        extra={
            "merge_to_times": main_idx + 1,
            "raw_weight": w_sub,
            "converted_weight": round(w_sub * (sub_solid / main_solid),0),
            "solid": sub_solid
        }
    )

    # 查找是否已有该主桶日志
    target_log = None
    for item in merge_logs:
        if main.id in item:
            target_log = item
            break

    if target_log is None:
        merge_logs.append({main.id: [log_item]})
    else:
        target_log[main.id].append(log_item)

    # 删除被合并的加料
    del sub.jialiao_weight[sub_idx]

    return True

def merge_same_product(buckets):
    """
    buckets: 同一 base_name 的 Bucket 列表
    """
    merge_logs = []

    # 只保留允许合并的
    valid = []
    for b in buckets:
        if b.xishi == "false" and parse_solid(b.jrj_name) is not None:
            valid.append(b)

    if len(valid) <= 1:
        return buckets, merge_logs

    # 固含量降序，第一位是主桶
    valid.sort(key=lambda b: parse_solid(b.jrj_name), reverse=True)

    main = valid[0]
    subs = valid[1:]

    before_times = sum(len(b.jialiao_weight) for b in valid)

    for sub in subs:
        sub_idx = 0
        while sub_idx < len(sub.jialiao_weight):
            merged = False
            for main_idx in range(len(main.jialiao_weight)):
                if try_merge_once(main, sub, main_idx, sub_idx, merge_logs):
                    merged = True
                    break
            if not merged:
                sub_idx += 1

    after_times = len(main.jialiao_weight) + sum(len(b.jialiao_weight) for b in subs)

    # 配置次数没减少，回退
    if after_times >= before_times:
        return buckets, []

    # 清理被完全合并的桶
    result = [main]
    for b in subs:
        if b.jialiao_weight:
            result.append(b)

    return result, merge_logs

def optimal_merge_schedule(all_buckets):
    grouped = defaultdict(list)

    for b in all_buckets:
        base = parse_base_name(b.jrj_name)
        grouped[base].append(copy.deepcopy(b))

    final_result = []
    all_merge_logs = []

    for base, group in grouped.items():
        merged, logs = merge_same_product(group)
        final_result.extend(merged)
        all_merge_logs.extend(logs)

    return final_result, all_merge_logs

def get_merge_records_for_tank(tank, merge_logs):
    for log in merge_logs:
        if tank.id in log:
            return [log[tank.id],True]
    return [[],False]

# ------------------------------------------------------主程序--------------------------------------------

def main(date):
    mssql = MSSQL("JRJPC")
    # yestday = datetime.now() - timedelta(days=1) - timedelta(hours=8)
    # yestday = yestday.strftime( "%Y-%m-%d")
    yestday = datetime.strptime(date, '%Y-%m-%d')
    yestday = yestday - timedelta(days=1)
    yestday = yestday.strftime( "%Y-%m-%d")

    buckets = []
    sql = f"""
        SELECT DISTINCT
            isnull( t1.dvc, '' ) dvc,
            isnull( t1.dvc_name, '' ) dvc_name,
            isnull( suggest_config_weight - isnull(t3.dvc_weight,0), 0 ) suggest_config_weight,
            isnull( t1.available_time, 0 ) available_time,
            isnull( fpzsj, 0 ) fpzsj,
            isnull(
            CASE WHEN lw_yestday = 0 THEN 0 ELSE
                CASE WHEN lw_today = 0 THEN round( used_weight_night / 12 / lw_yestday, 2 ) ELSE round( used_weight_night / 12 / lw_yestday * lw_today, 2 ) END
            END,0 ) xhsd,
            t5.b_maxtol AS maxpzl,
            isnull( balance_weight_night, 0 ) balance_weight_night,
            isnull( cx, 101 ) cx ,
			'false' is_xishi,
            isnull(t2.color, '') color
        into #aa
        FROM
            [dvc_jrj_xh_day] t1
            LEFT JOIN [dvc_jrj_pzsj] t2 ON t2.sname = t1.dvc_name 
            LEFT JOIN (select * from [hebing_weight] where date = '{date}') t3 ON t1.dvc = t3.dvc and t1.dvc_name = t3.dvc_name
            LEFT JOIN (select * from [hb_data] where date = '{date}') t4 ON t1.dvc = t4.dvc and t1.dvc_name = t4.dvc_name
            LEFT JOIN (select * from [215].[dbo].[rcp_list] ) t5 ON t1.dvc_name = t5.rcp_name
        WHERE
            t1.DATE = '{yestday}' 
            AND t1.dvc_name <> ''
            --date = '2025-05-28' and dvc_name <> ''
        ORDER BY
            dvc
            
            
        select * from #aa
        UNION ALL (
            select DISTINCT
                t4.dvc,
                t4.dvc_name,
                t4.dvc_weight suggest_config_weight,
                t4.available_time,
                t2.fpzsj,
                isnull(
                CASE WHEN lw_yestday = 0 THEN 0 ELSE
                    CASE WHEN lw_today = 0 THEN round( used_weight_night / 12 / lw_yestday, 2 ) ELSE round( used_weight_night / 12 / lw_yestday * lw_today, 2 ) END
                END,0 ) xhsd,
                t5.b_maxtol AS maxpzl,
                isnull( t1.balance_weight_night, 0 ) balance_weight_night,
                t1.cx,
                'true' is_xishi,
                isnull(t2.color, '') color
            from 
                [dvc_jrj_xh_day] t1
            LEFT JOIN (select * from [hb_data] where date = '{date}') t4 ON t1.dvc = t4.dvc and t1.dvc_name = t4.dvc_name
            LEFT JOIN [dvc_jrj_pzsj] t2 ON t2.sname = t1.dvc_name 
            LEFT JOIN (select * from [215].[dbo].[rcp_list] ) t5 ON t1.dvc_name = t5.rcp_name
            WHERE
                t1.DATE = '{yestday}' 
                AND t4.dvc_name <> '' 
                and t4.dvc <> '')
                
                
        drop table #aa
    """
    # print(sql)
    res = mssql.ExecQuery(sql,"utf8")
    print(f"SQL查询返回 {len(res)} 条记录")


    for i in res:
        bucket = Bucket(
            id= safe_val(i[0], ''),
            jrj_name= safe_val(i[1],''),
            jialiao_weight= safe_val(i[2]),
            # available_time='/' if i[5]==0 else i[7]/i[5],
            available_time= safe_val(i[3]),
            jialiao_time=safe_val(i[4]),
            xhsd=safe_val(i[5]),
            max_jialiao_weight=safe_val(i[6],4000),
            current_weight=max(0.1, safe_val(i[7])),
            line=safe_val(i[8],'202'),
            yxj=0,
            xishi=safe_val(i[9],'false'),
            color=safe_val(i[10],'')
        )
        buckets.append(bucket)
        
        # print(bucket)
        print(f"桶 {bucket.id} 数据: 浸润剂品种={bucket.jrj_name},当前重量={bucket.current_weight:.2f}kg, "
              f"需加料重量={bucket.jialiao_weight:.2f}kg, "
              f"加料所需时间={bucket.jialiao_time:.2f}h, "
              f"消耗速度={bucket.xhsd:.2f}kg/h, "
              f"最大加料量={bucket.max_jialiao_weight:.2f}kg, "
              f"剩余使用时间={bucket.available_time}h, "
              f"新旧油比={bucket.jialiao_weight/bucket.current_weight:.2f}")

    try:
        # 检查需要加料的罐子和是否满足加料条件
        need_jialiao_buckets = check_jiaoliao_dvc(buckets)
        current_time = 0
        for b in need_jialiao_buckets:
            split_times = math.ceil(b.jialiao_weight / b.max_jialiao_weight)
            b.split_times = split_times
            b.jialiao_split_times = 0
            jialiao_weight_split(b, current_time)
            if(b.id <= 'dvc12'):
                b.line = '102'
            else:
                b.line = '101'
        insertsql = ''
        updateSql = ''
        JLnumber = 1
        result, merge_logs = optimal_merge_schedule(need_jialiao_buckets)
        merge_dvc = []
        for b in result:
            print(b.id, b.jrj_name, b.jialiao_weight)
            records = get_merge_records_for_tank(b, merge_logs)
            b.xishi = records[1]
            if b.xishi == True:
                b.merge_info = records[0]
                for record in b.merge_info:
                    merge_dvc.append(record['id'])
                    if len(record['jialiao_weight']) == 1: # 合并配置的只有1次，需要考虑被合并的残余重量，否则保持不变
                        if record['merge_to_times'] == 1:
                            continue
                        else:
                            value = b.jialiao_weight[0]
                            b.jialiao_weight[0] = b.jialiao_weight[record['merge_to_times']-1]
                            b.jialiao_weight[record['merge_to_times']-1] = value

                            record['merge_to_times'] = 1
                    
            
            for dvc in merge_dvc:
                if b.id == dvc:
                    b.split_times -= 1

        print("\n合并记录：")
        for log in merge_logs:
            print(log)

        need_jialiao_buckets = result

        while need_jialiao_buckets:
            # 新增：为每个罐维护自己的结束时间和状态
            tank_heap = []  # (结束时间, 罐对象, peizhi_tank)
            active_tanks = []  # 记录当前正在加料的罐
            active_peizhi_tank = []
            # 首次分配
            need_jialiao_buckets2 = deepcopy(need_jialiao_buckets)
            # 1. 获取 tank_heap 里的 (id, xishi) 集合
            tank_id_xishi_set = set((item[2].id, item[2].xishi) for item in tank_heap)
            # 2. 过滤 need_jialiao_buckets2
            need_jialiao_buckets2 = [b for b in need_jialiao_buckets2 if (b.id, b.xishi) not in tank_id_xishi_set]
            _, peizhi_buckets = find_next_jialiao_buckets(need_jialiao_buckets2, current_time, active_peizhi_tank)
            if peizhi_buckets == []:
                wait_time = find_next_time_point(need_jialiao_buckets)
                for b in need_jialiao_buckets:
                    b.current_weight = round((b.current_weight - b.xhsd * wait_time),2)
                    b.available_time = round(b.current_weight/b.xhsd,2) if b.xhsd != 0 else 0
                current_time += wait_time
                continue
            for item in peizhi_buckets:
                tank = item['bucket']
                peizhi_tank = item['peizhi_tank']
                end_time = current_time + tank.jialiao_time
                heapq.heappush(tank_heap, (end_time, tank.id, tank, peizhi_tank))
                active_tanks.append((tank, peizhi_tank))

            while tank_heap:
                for bb in tank_heap:
                    print(bb[0], bb[1], bb[2].id, bb[3])
                # 1. 取出最早结束时间
                end_time, _, tank, peizhi_tank = heapq.heappop(tank_heap)
                time_passed = end_time - current_time
                current_time = end_time

                # 2. 找出所有同一时刻结束的罐
                simultaneous = [(tank, peizhi_tank)]
                while tank_heap and tank_heap[0][0] == end_time:
                    _, _, t, pz = heapq.heappop(tank_heap)
                    simultaneous.append((t, pz))

                # 3. 其它罐消耗物料
                for t in need_jialiao_buckets:
                    if all(t.id != tk.id for tk, _ in simultaneous):
                        t.current_weight = round((t.current_weight - t.xhsd * time_passed), 2)
                        t.available_time = round(t.current_weight / t.xhsd, 2) if t.xhsd != 0 else 0

                # 4. 依次处理所有同时完成的罐
                for tank, peizhi_tank in simultaneous:
                    # 记录SQL
                    if tank.xhsd == 0:
                        xjy = 3
                    else:
                        xjy = round((tank.jialiao_weight / (tank.current_weight-tank.jialiao_time*tank.xhsd)),2)

                    startTime = date + ' 08:00:00'
                    startTime = datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S')
                    startTime = startTime + timedelta(hours=current_time - tank.jialiao_time)
                    endTime = startTime + timedelta(hours=tank.jialiao_time)
                    startTime = startTime.strftime("%Y-%m-%d %H:%M:%S")
                    endTime = endTime.strftime("%Y-%m-%d %H:%M:%S")
                    # print(tank)

                    if xjy >= 3 and (tank.current_weight + tank.jialiao_weight - (tank.xhsd * tank.jialiao_weight)) <= 5500: #满足正常排料条件的
                        plTime = endTime
                        
                    elif tank.jialiao_split_times != 0 and (tank.current_weight + tank.jialiao_weight - (tank.xhsd * tank.jialiao_weight)) <= 5500: #不是第一次加料，并且可以加料的
                        plTime = endTime
                    else: #奇数次加料，且不满足新旧油比3:1的，等待至满足后排料
                        wait_time = (tank.current_weight - (5500 - tank.jialiao_weight)) / tank.xhsd
                        if (wait_time + current_time) >= 12: # 晚班才能排料，需要满足3：1
                            dvc_weight = tank.current_weight - (wait_time*tank.xhsd)
                            xjy = round(tank.jialiao_weight / dvc_weight,2)
                            if (xjy >= 3):
                                JLendTime = datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S')
                                plTime = JLendTime + timedelta(hours=wait_time)
                                # print(plTime)
                                plTime = plTime.strftime("%Y-%m-%d %H:%M:%S")
                                # print(plTime)
                                xjy = xjy
                            else:
                                wait_xjy_time = (dvc_weight - (tank.jialiao_weight/3)) / tank.xhsd
                                wait_time += wait_xjy_time
                                JLendTime = datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S')
                                plTime = JLendTime + timedelta(hours=wait_time)
                                # print(plTime)
                                plTime = plTime.strftime("%Y-%m-%d %H:%M:%S")
                                # print(plTime)
                                xjy = round((tank.jialiao_weight / (tank.current_weight-(wait_time*tank.xhsd))),2)
                        else: # 白班就能排下去，不用满足3：1
                            JLendTime = datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S')
                            plTime = JLendTime + timedelta(hours=wait_time)
                            # print(plTime)
                            plTime = plTime.strftime("%Y-%m-%d %H:%M:%S")
                            # print(plTime)
                            xjy = round((tank.jialiao_weight / (tank.current_weight-(wait_time*tank.xhsd))),2)


                    insertsql += f"""
                                    insert into jrj_px
                                        (JLnumber, dvc, date, StartTime, EndTime, PZG, JiaoLiao_Weight, JiaoLiao_Time, StartWeight, XJY, Status,
                                        updateUser, updateTime, jrj_name, plTime, available_time,pzcs, color)
                                    VALUES
                                        ({JLnumber}, '{tank.id}', '{date}', '{startTime}', '{endTime}', '{peizhi_tank}', '{tank.jialiao_weight}',
                                        '{tank.jialiao_time}', '{tank.current_weight}', '{xjy}', 0, 'system', getdate(), '{tank.jrj_name}','{plTime}',
                                        '{tank.available_time}','{tank.jialiao_split_times+1}/{tank.split_times}', '{tank.color}')
                                """
                    JLnumber += 1
                    # px_id = mssql.ExecInsertAndGetId(insertsql,"utf8")
                    print(datetime.now(),f"低位槽：{tank.id}，浸润剂名称：{tank.jrj_name}，配置起止时间：{startTime}-{endTime},排料时间：{plTime}，配制罐：{peizhi_tank}，配置重量：{tank.jialiao_weight}，配置时残余重量：{tank.current_weight}，新旧油比：{xjy}，配置时剩余可用时间：{tank.available_time}，配置次数：{tank.jialiao_split_times+1}/{tank.split_times}")
                    if tank.xishi:
                        for merge in tank.merge_info:
                            updateSql += f"""
                                            update jrj_px set 
                                                from_dvc = '{merge['id']}',
                                                from_jrj = '{merge['jrj_name']}',
                                                raw_weight = '{merge['raw_weight']}',
                                                converted_weight = '{merge['converted_weight']}',
                                                Hebing_flag = '{tank.xishi}'
                                            where 
                                                date = '{date}' and
                                                StartTime = '{startTime}' and
                                                EndTime = '{endTime}' and
                                                dvc = '{tank.id}' and
                                                {tank.jialiao_split_times+1} = {merge['merge_to_times']}
                                        """
                            # mssql.ExecNonQuery(updateSql,"utf8")
                            # print(datetime.now(),"合并数据更新成功")

                    # 更新该罐状态
                    for b in need_jialiao_buckets:
                        if b.id == tank.id:
                            b.jialiao_weight[b.jialiao_split_times] = b.jialiao_weight[b.jialiao_split_times] - tank.jialiao_weight
                            b.current_weight = b.current_weight + tank.jialiao_weight - tank.xhsd * time_passed
                            b.available_time = round(b.current_weight / b.xhsd, 2) if b.xhsd != 0 else 0
                            b.jialiao_split_times += 1


                    # 移除已完成的罐
                    need_jialiao_buckets = [b for b in need_jialiao_buckets if b.jialiao_split_times != b.split_times]
                    active_tanks = [(t, pz) for t, pz in active_tanks if t.id != tank.id]
                # 正在使用的轨道
                active_peizhi_tank = []
                for tt in active_tanks:
                    active_peizhi_tank.append(tt[1])

                need_jialiao_buckets2 = deepcopy(need_jialiao_buckets)
                # 1. 获取 tank_heap 里的 (id, xishi) 集合
                tank_id_xishi_set = set((item[2].id, item[2].xishi) for item in tank_heap)
                # 2. 过滤 need_jialiao_buckets2
                need_jialiao_buckets2 = [b for b in need_jialiao_buckets2 if (b.id, b.xishi) not in tank_id_xishi_set]
                _, peizhi_buckets = find_next_jialiao_buckets(need_jialiao_buckets2, current_time, active_peizhi_tank)
                for item in peizhi_buckets:
                    tank = item['bucket']
                    peizhi_tank = item['peizhi_tank']
                    end_time = current_time + tank.jialiao_time
                    heapq.heappush(tank_heap, (end_time, tank.id, tank, peizhi_tank))
                    active_tanks.append((tank, peizhi_tank))


        # print(insertsql)
        mssql.ExecNonQuery(insertsql, "utf8")
        # print(updateSql)
        mssql.ExecNonQuery(updateSql, "utf8")

    except Exception as e:
        import traceback
        print("Error:", e)
        traceback.print_exc()
        

if __name__ == "__main__":
    main('2025-12-27')