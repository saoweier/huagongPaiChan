"""
修复 jrjpc_test.py 中的 jialiao_weight_split 函数

问题：
1. 新算法的 jialiao_weight_split 函数存在死代码（171-244行）
2. 分配逻辑不合理，导致产生更多条数（23条 vs 22条）
3. 不符合"不改变每日配置条数"原则

修复方案：
1. 将 jialiao_weight_split 恢复为 jialiao_weight_split1 的正确逻辑
2. 删除死代码（171-244行）
3. 确保第一次加料满足3:1比例
4. 确保后续加料尽量平均分配

期望结果：
- 3次加料：[4000, 2000, 4000]（旧算法）
- 而不是：5次加料 [2500, 3250, 3250, 3250]（新算法错误结果）
"""

import re

def fix_jialiao_weight_split():
    """
    修复 jrjpc_test.py 中的 jialiao_weight_split 函数
    """
    # 读取文件
    with open('jrjpc_test.py', 'r', encoding='utf-8') as f:
        content = f.read()

    # 找到 jialiao_weight_split 函数的位置
    # 从 "def jialiao_weight_split(bucket: Bucket, current_time):" 开始
    # 到下一个函数定义或文件结束

    # 目标：将 jialiao_weight_split 替换为正确的逻辑

    # 旧算法的正确逻辑（jrjpc_test_old.py 的 jialiao_weight_split1）
    correct_logic = '''def jialiao_weight_split(bucket: Bucket, current_time):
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

'''

    # 找到函数开始位置
    pattern = r'def jialiao_weight_split\(bucket: Bucket, current_time\):.*?(?=\n\ndef |\nif __name__|$)'
    matches = list(re.finditer(pattern, content, re.DOTALL))

    if not matches:
        print("❌ 未找到 jialiao_weight_split 函数")
        return False

    # 获取最后一个匹配（避免匹配到其他类似函数）
    match = matches[-1]
    start = match.start()
    end = match.end()

    # 替换函数
    new_content = content[:start] + correct_logic + content[end:]

    # 写回文件
    with open('jrjpc_test.py', 'w', encoding='utf-8') as f:
        f.write(new_content)

    print("✅ jialiao_weight_split 函数已修复")
    print(f"✅ 已替换 {end-start} 字节的代码")
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("开始修复 jrjpc_test.py 中的 jialiao_weight_split 函数")
    print("=" * 60)

    success = fix_jialiao_weight_split()

    if success:
        print("\n✅ 修复完成！")
        print("\n建议的后续步骤：")
        print("1. 运行 python jrjpc_test.py 验证修复效果")
        print("2. 对比新旧算法的输出结果")
        print("3. 确认记录数是否恢复为22条")
    else:
        print("\n❌ 修复失败，请检查文件内容")
