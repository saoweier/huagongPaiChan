"""
分析old.csv和new.csv的差异
找出为什么优化后多了一条配置
"""
import pandas as pd
import sys

# 读取CSV文件
old_df = pd.read_csv('old.csv', encoding='gbk')
new_df = pd.read_csv('new.csv', encoding='gbk')

# 打印列名以调试
print("旧文件列名:", old_df.columns.tolist())
print("新文件列名:", new_df.columns.tolist())

# 过滤空行 - 使用列索引而不是列名
old_df = old_df[old_df.iloc[:, 1].notna()]
new_df = new_df[new_df.iloc[:, 1].notna()]

print("=" * 120)
print("优化前数据统计 (old.csv)")
print("=" * 120)
print(f"总条数: {len(old_df)}")
print(f"涉及低位槽数量: {old_df['低位槽'].nunique()}")
print(f"涉及品种数量: {old_df['品种名称'].nunique()}")
print(f"总配置重量: {old_df['配置重量'].sum():.2f}kg")

print("\n" + "=" * 120)
print("优化后数据统计 (new.csv)")
print("=" * 120)
print(f"总条数: {len(new_df)}")
print(f"涉及低位槽数量: {new_df['低位槽'].nunique()}")
print(f"涉及品种数量: {new_df['品种名称'].nunique()}")
print(f"总配置重量: {new_df['配置重量'].sum():.2f}kg")

print("\n" + "=" * 120)
print("差异分析")
print("=" * 120)
print(f"条数差异: {len(new_df) - len(old_df)} 条")
print(f"重量差异: {new_df['配置重量'].sum() - old_df['配置重量'].sum():.2f}kg")

# 按低位槽统计
print("\n" + "=" * 120)
print("按低位槽对比")
print("=" * 120)
print(f"{'低位槽':<10} {'旧算法条数':<15} {'新算法条数':<15} {'条数差异':<10} {'旧算法总重':<15} {'新算法总重':<15} {'重量差异':<15}")
print("-" * 120)

all_tanks = sorted(set(old_df['低位槽'].unique()) | set(new_df['低位槽'].unique()))

for tank in all_tanks:
    old_tank = old_df[old_df['低位槽'] == tank]
    new_tank = new_df[new_df['低位槽'] == tank]

    old_count = len(old_tank)
    new_count = len(new_tank)
    old_weight = old_tank['配置重量'].sum() if len(old_tank) > 0 else 0
    new_weight = new_tank['配置重量'].sum() if len(new_tank) > 0 else 0

    count_diff = new_count - old_count
    weight_diff = new_weight - old_weight

    print(f"{tank:<10} {old_count:<15} {new_count:<15} {count_diff:<10} {old_weight:<15.2f} {new_weight:<15.2f} {weight_diff:<15.2f}")

# 找出多出的配置
if len(new_df) > len(old_df):
    print("\n" + "=" * 120)
    print("详细分析：找出多出的配置")
    print("=" * 120)

    # 逐条对比
    old_records = []
    for _, row in old_df.iterrows():
        old_records.append({
            'tank': row['低位槽'],
            'start_time': row['开始时间'],
            'end_time': row['结束时间'],
            'weight': row['配置重量'],
            'pzg': row['配制罐']
        })

    new_records = []
    for _, row in new_df.iterrows():
        new_records.append({
            'tank': row['低位槽'],
            'start_time': row['开始时间'],
            'end_time': row['结束时间'],
            'weight': row['配置重量'],
            'pzg': row['配制罐']
        })

    print(f"{'低位槽':<10} {'开始时间':<20} {'结束时间':<20} {'配置重量':<10} {'配制罐':<10} {'来源'}")
    print("-" * 120)

    # 找出新算法多出的记录
    for record in new_records:
        match_found = False
        for old_record in old_records:
            if (record['tank'] == old_record['tank'] and
                record['start_time'] == old_record['start_time'] and
                record['end_time'] == old_record['end_time'] and
                abs(record['weight'] - old_record['weight']) < 0.1 and
                record['pzg'] == old_record['pzg']):
                match_found = True
                break

        if not match_found:
            print(f"{record['tank']:<10} {record['start_time']:<20} {record['end_time']:<20} {record['weight']:<10.2f} {record['pzg']:<10} NEW算法多出")

# 分析具体的低位槽配置差异
print("\n" + "=" * 120)
print("具体低位槽配置对比（详细的配置序列）")
print("=" * 120)

for tank in ['08', '11', '18']:
    print(f"\n低位槽 {tank}:")
    print("-" * 120)
    old_tank = old_df[old_df['低位槽'] == tank].sort_values('开始时间')
    new_tank = new_df[new_df['低位槽'] == tank].sort_values('开始时间')

    print(f"{'序号':<6} {'开始时间':<20} {'结束时间':<20} {'配置重量':<10} {'配制罐':<10}")
    print("-" * 120)

    print("旧算法：")
    for i, row in old_tank.iterrows():
        print(f"{row['序号']:<6} {row['开始时间']:<20} {row['结束时间']:<20} {row['配置重量']:<10.2f} {row['配制罐']:<10}")

    print("\n新算法：")
    for i, row in new_tank.iterrows():
        print(f"{row['序号']:<6} {row['开始时间']:<20} {row['结束时间']:<20} {row['配置重量']:<10.2f} {row['配制罐']:<10}")
