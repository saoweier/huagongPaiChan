# 排产算法差异分析报告

## 问题概述

新算法产生 **23条记录**，旧算法产生 **22条记录**（2025年12月27日）

### 加料分配差异示例
- **旧算法**（jrjpc_test_old.py）：3次加料 → [4000, 2000, 4000]
- **新算法**（jrjpc_test.py）：5次加料 → [2500, 3250, 3250, 3250] (不完整，实际应为4次)

### 期望的正确算法
基于起始重量 1224.66kg：
1. 第1次：基于1:3比例，计算得 3673.98kg，向上规整到500/1000 → **4000kg**
2. 第2/3次：尽量平均，取整到500/1000 → **3000kg/3000kg**

---

## 核心问题：jialiao_weight_split 函数逻辑冲突

### 问题定位

在 jrjpc_test.py 中，`jialiao_weight_split` 函数存在 **两套相互冲突的逻辑**：

1. **原有逻辑**（117-169行）：基于 split_times（拆分次数）的简化分配
2. **新增逻辑**（171-244行）：基于"不改变条数"原则的优化分配

这两套逻辑位于同一个函数中，但第169行有 `return bucket`，导致后续的新增逻辑 **永远不会被执行**！

### 详细代码结构

```python
def jialiao_weight_split(bucket: Bucket, current_time):
    # 计算需要拆分的次数
    split_times = math.ceil(bucket.jialiao_weight / bucket.max_jialiao_weight)

    if split_times > 1:
        # ... 原有逻辑 ...
        if split_times*bucket.max_jialiao_weight == bucket.jialiao_weight:
            # ...
            return bucket  # ← 这里返回，后续代码永远不会执行！
        elif split_times == 2:
            # ...
            return bucket  # ← 这里返回！
        elif split_times > 2:
            # ...
            return bucket  # ← 这里返回！
    else:
        bucket.jialiao_weight = [bucket.jialiao_weight]
        return bucket

    # 【以下代码永远不会被执行！】
    # 需要拆分
    final_weights = []

    # [优先级3] 第一次配置需要满足1:3
    min_jialiao_weight = (bucket.current_weight - bucket.jialiao_time * bucket.xhsd) * 3
    first_weight = round_to_special_values(min_jialiao_weight)  # ← 函数未定义！

    # ... 新增的优化逻辑 ...
```

---

## 旧算法（jrjpc_test_old.py）逻辑分析

### jialiao_weight_split1 函数（第55-118行）

这是实际使用的旧算法逻辑：

#### 关键特性：
1. **基于 split_times 的精确分配**
2. **第1次加料满足3:1比例**
3. **后续加料尽量平均分配**
4. **最小重量500kg**

#### 分配规则：

**情况1：拆分2次（split_times == 2）**
```python
elif split_times == 2:
    firstFeedWeight = bucket.max_jialiao_weight  # 第一次：最大加料量
    secondFeedWeight = bucket.jialiao_weight - bucket.max_jialiao_weight

    # 如果第二次加料重量过小（<500kg）
    if secondFeedWeight < min_weight:
        # 计算满足3:1比例的最小加料量
        min_jialiao_weiht = (bucket.current_weight-bucket.jialiao_time*bucket.xhsd) * 3
        min_jialiao_weiht = round_to_00_50(min_jialiao_weiht)

        # 如果调整后满足条件
        if (bucket.jialiao_weight - min_jialiao_weiht >= min_weight
            and min_jialiao_weiht <= bucket.max_jialiao_weight):
            firstFeedWeight = min_jialiao_weiht
            secondFeedWeight = bucket.jialiao_weight - min_jialiao_weiht
```

**情况2：拆分3次（split_times == 3）**
```python
elif (split_times == 3):
    # 第1次新旧油需要满足3：1，第2次不需要，第3次需要
    firstAndSecond = bucket.jialiao_weight - bucket.max_jialiao_weight
    afterWeight = bucket.current_weight - bucket.jialiao_time*bucket.xhsd*2 + firstAndSecond

    firstFeedWeight = bucket.max_jialiao_weight
    secondFeedWeight = firstAndSecond - bucket.max_jialiao_weight
    lastFeedWeight = bucket.max_jialiao_weight

    # 如果第二次加料重量过小，适当增加重量
    if secondFeedWeight < min_weight:
        secondFeedWeight = min_weight
        firstFeedWeight = firstAndSecond - secondFeedWeight
```

**情况3：拆分4次（split_times == 4）**
```python
elif (split_times == 4):
    firstFeedWeight = bucket.max_jialiao_weight
    thirdFeedWeight = bucket.max_jialiao_weight
    lastFeedWeight = bucket.max_jialiao_weight
    secondFeedWeight = bucket.jialiao_weight - firstFeedWeight - thirdFeedWeight - lastFeedWeight

    if secondFeedWeight < min_weight:
        secondFeedWeight = min_weight
        lastFeedWeight = bucket.jialiao_weight - firstFeedWeight - thirdFeedWeight - secondFeedWeight
```

---

## 新算法（jrjpc_test.py）逻辑分析

### jialiao_weight_split 函数（第117-169行）

这是新算法实际使用的逻辑（旧函数的修改版本）：

### 主要差异：

1. **第1次加料计算方式改变**：
   - 旧：直接使用 `bucket.max_jialiao_weight`
   - 新：基于 `round_to_00_50((bucket.jialiao_weight - bucket.jialiao_weight%1000)/2)`

2. **最小加料量检查更严格**：
   ```python
   min_jialiao_weiht = (bucket.current_weight-bucket.jialiao_time*bucket.xhsd) * 3
   if min_jialiao_weiht > bucket.max_jialiao_weight:
       return []  # 返回空列表，导致该桶被跳过
   ```

3. **split_times > 2 的分配逻辑变化**：
   ```python
   elif split_times > 2:
       final_jialiao_weight=[]
       min_jialiao_weiht = (bucket.current_weight-bucket.jialiao_time*bucket.xhsd) * 3
       jialiao_weight = bucket.jialiao_weight - bucket.max_jialiao_weight*(split_times-1)

       # 问题：这里的逻辑可能导致第一次加料过小
       if jialiao_weight <= min_jialiao_weiht and min_jialiao_weiht <= bucket.max_jialiao_weight:
           jialiao_weight = round_to_00_50(min_jialiao_weiht)

       for i in range(split_times):
           if i == 0:
               final_jialiao_weight.append(jialiao_weight)
           elif i == 1:
               final_jialiao_weight.append(bucket.max_jialiao_weight-jialiao_weight)
           else:
               final_jialiao_weight.append(bucket.max_jialiao_weight)
   ```

---

## 根本原因分析

### 为什么新算法产生更多条数？

1. **min_jialiao_weiht 计算过于严格**
   - 当 `(bucket.current_weight - bucket.jialiao_time * bucket.xhsd) * 3` 超过 `bucket.max_jialiao_weight` 时
   - 函数返回 `[]`（空列表）
   - 在 `find_next_time_point` 函数中被跳过，导致加料分配推迟
   - 推迟后需要更多次小批量加料

2. **第一次加料重量分配不合理**
   - 新算法：`jialiao_weight = bucket.jialiao_weight - bucket.max_jialiao_weight*(split_times-1)`
   - 这可能导致第一次加料过小，不满足实际生产需求

3. **新增的优化逻辑未被执行**
   - 171-244行的新增代码永远不会执行
   - 这段代码本应实现"不改变每日配置条数"的优化
   - 但因为前面的 return 语句，这段代码成为死代码

---

## 对比表

| 特性 | 旧算法 (jrjpc_test_old.py) | 新算法 (jrjpc_test.py) |
|------|---------------------------|------------------------|
| 实际使用的函数 | `jialiao_weight_split1` | `jialiao_weight_split` |
| 第一次加料策略 | 最大加料量或满足3:1 | 基于总重量的50% |
| 最小重量检查 | 可用时间<3h时忽略 | 总是严格检查 |
| split_times > 2 | 明确的分配规则 | 复杂的计算，可能导致异常 |
| 死代码 | 无 | 171-244行 |
| 返回值 | 总是返回 bucket | 可能返回 `[]` |
| 记录数（测试） | 22条 | 23条 |

---

## 建议的修复方案

### 方案1：恢复旧逻辑（保守方案）
1. 将 `jialiao_weight_split` 恢复为 `jialiao_weight_split1` 的逻辑
2. 删除171-244行的死代码
3. 验证是否满足生产需求

### 方案2：修复新逻辑（激进方案）
1. 移除前面的 return 语句
2. 实现 `round_to_special_values` 函数（当前未定义）
3. 确保新增逻辑正确处理所有边界情况
4. 添加单元测试验证

### 方案3：混合方案（推荐）
1. 保留旧逻辑的核心算法
2. 添加新的优化逻辑作为可选开关
3. 逐步测试新逻辑的正确性

---

## 待验证问题

1. ✅ 新算法中的171-244行为什么是死代码？
2. ✅ `round_to_special_values` 函数在哪里定义？
3. ❓ 为什么旧算法产生22条，新算法产生23条？（需要具体数据）
4. ❓ 起始重量1224.66kg的示例，两个算法如何处理？
5. ❓ 是否存在其他未被发现的差异？

---

## 下一步行动

### Phase 2: Pattern Analysis
- [ ] 找到具体的测试数据（2025-12-27当天的记录）
- [ ] 对比每个桶的加料分配详情
- [ ] 找到产生第23条记录的原因

### Phase 3: Hypothesis and Testing
- [ ] 提出修复假设
- [ ] 最小化修改进行测试
- [ ] 验证修复效果
