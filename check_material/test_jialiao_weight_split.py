"""
测试jialiao_weight_split函数的正确性
"""
import math

def round_to_nearest_500(n):
    """
    规整到最近的500的倍数
    """
    remainder_500 = n % 500
    if remainder_500 == 0:
        return int(n)

    rounded_down = int(n - remainder_500)
    rounded_up = int(n - remainder_500 + 500)

    if n - rounded_down <= rounded_up - n:
        return rounded_down
    else:
        return rounded_up

def round_up_to_500_1000(n):
    """
    向上规整到500或1000的倍数
    """
    remainder_500 = n % 500
    if remainder_500 == 0:
        return int(n)
    else:
        rounded_up = int(n - remainder_500 + 500)
        return rounded_up

def test_jialiao_weight_split(jialiao_weight, current_weight, jialiao_time, xhsd, max_jialiao_weight):
    """
    测试加料重量拆分
    """
    split_times = math.ceil(jialiao_weight / max_jialiao_weight)
    min_weight = 500
    print(f"总重量: {jialiao_weight}kg, 当前重量: {current_weight}kg, 消耗速度: {xhsd}kg/h, 配置时间: {jialiao_time}h, 最大加料量: {max_jialiao_weight}kg")
    print(f"拆分次数: {split_times}")

    if split_times > 1:
        if split_times * max_jialiao_weight == jialiao_weight:
            result = [jialiao_weight/split_times for i in range(split_times)]
            print(f"方案1 (整除): {result}")
        elif split_times == 2:
            min_jialiao_weight = (current_weight - jialiao_time * xhsd) * 3
            print(f"  min_jialiao_weight = ({current_weight} - {jialiao_time}*{xhsd}) * 3 = {min_jialiao_weight}")
            if min_jialiao_weight > 0 and current_weight > 0:
                firstFeedWeight = round_up_to_500_1000(min_jialiao_weight)
                remaining_weight = jialiao_weight - firstFeedWeight
                secondFeedWeight = round_to_nearest_500(remaining_weight)
                result = [firstFeedWeight, secondFeedWeight]
                print(f"方案2 (新算法, split_times=2): {result}")
            else:
                firstFeedWeight = max_jialiao_weight
                secondFeedWeight = jialiao_weight - max_jialiao_weight
                result = [firstFeedWeight, secondFeedWeight]
                print(f"方案2 (旧算法, split_times=2): {result}")
        elif split_times > 2:
            if (split_times == 3):
                min_jialiao_weight = (current_weight - jialiao_time*xhsd) * 3
                print(f"  min_jialiao_weight = ({current_weight} - {jialiao_time}*{xhsd}) * 3 = {min_jialiao_weight}")
                if min_jialiao_weight > 0 and current_weight > 0:
                    firstFeedWeight = round_up_to_500_1000(min_jialiao_weight)
                    remaining_weight = jialiao_weight - firstFeedWeight
                    each_remaining = remaining_weight / (split_times - 1)
                    secondFeedWeight = round_to_nearest_500(each_remaining)
                    lastFeedWeight = jialiao_weight - firstFeedWeight - secondFeedWeight
                    result = [firstFeedWeight, secondFeedWeight, lastFeedWeight]
                    print(f"方案3 (新算法, split_times=3): {result}")
                else:
                    firstAndSecond = jialiao_weight - max_jialiao_weight
                    firstFeedWeight = max_jialiao_weight
                    secondFeedWeight = firstAndSecond - max_jialiao_weight
                    lastFeedWeight = max_jialiao_weight
                    if secondFeedWeight < min_weight:
                        secondFeedWeight = min_weight
                        firstFeedWeight = firstAndSecond - secondFeedWeight
                    result = [firstFeedWeight, secondFeedWeight, lastFeedWeight]
                    print(f"方案3 (旧算法, split_times=3): {result}")
            elif (split_times == 4):
                min_jialiao_weight = (current_weight - jialiao_time*xhsd) * 3
                if min_jialiao_weight > 0 and current_weight > 0:
                    firstFeedWeight = round_up_to_500_1000(min_jialiao_weight)
                    remaining_weight = jialiao_weight - firstFeedWeight
                    each_remaining = remaining_weight / (split_times - 1)
                    secondFeedWeight = round_to_nearest_500(each_remaining)
                    thirdFeedWeight = round_to_nearest_500(each_remaining)
                    lastFeedWeight = jialiao_weight - firstFeedWeight - secondFeedWeight - thirdFeedWeight
                    result = [firstFeedWeight, secondFeedWeight, thirdFeedWeight, lastFeedWeight]
                    print(f"方案4 (新算法, split_times=4): {result}")
                else:
                    firstFeedWeight = max_jialiao_weight
                    thirdFeedWeight = max_jialiao_weight
                    lastFeedWeight = max_jialiao_weight
                    secondFeedWeight = jialiao_weight - firstFeedWeight - thirdFeedWeight - lastFeedWeight
                    if secondFeedWeight < min_weight:
                        secondFeedWeight = min_weight
                        lastFeedWeight = jialiao_weight - firstFeedWeight - thirdFeedWeight - secondFeedWeight
                    result = [firstFeedWeight, secondFeedWeight, thirdFeedWeight, lastFeedWeight]
                    print(f"方案4 (旧算法, split_times=4): {result}")

    else:
        result = [jialiao_weight]
        print(f"方案 (split_times=1): {result}")

    return result

# 测试用户提供的案例：低位槽8号的524(3.2) on 2025-12-27
print("=" * 80)
print("测试案例1: 低位槽8号的524(3.2) - 总10000kg")
print("=" * 80)
result = test_jialiao_weight_split(
    jialiao_weight=10000,
    current_weight=1595,
    jialiao_time=2,
    xhsd=359.67,
    max_jialiao_weight=4000
)
print(f"预期结果: [3000, 3500, 3500]")
print(f"实际结果: {result}")
print(f"是否符合预期: {result == [3000, 3500, 3500]}")

print("\n" + "=" * 80)
print("测试案例2: 低位槽8号的524(3.2) - 总10500kg")
print("=" * 80)
result = test_jialiao_weight_split(
    jialiao_weight=10500,
    current_weight=1595,
    jialiao_time=2,
    xhsd=359.67,
    max_jialiao_weight=4000
)
print(f"预期结果: [3000, 3500, 4000] (总和10500)")
print(f"实际结果: {result}")

print("\n" + "=" * 80)
print("测试案例3: split_times=2")
print("=" * 80)
result = test_jialiao_weight_split(
    jialiao_weight=6000,
    current_weight=1500,
    jialiao_time=2,
    xhsd=300,
    max_jialiao_weight=4000
)
