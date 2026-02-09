"""
直接查询数据库分析新旧算法的配置差异
"""
from DBconnect import MSSQL
from datetime import datetime

mssql = MSSQL("JRJPC")
date = '2025-12-27'

print("=" * 120)
print(f"分析日期: {date}")
print("=" * 120)

# 查询旧算法数据（jrj_px_old表）
old_sql = f"""
    SELECT
        JLnumber as 序号,
        dvc as 低位槽,
        jrj_name as 品种名称,
        JiaoLiao_Weight as 配置重量,
        PZG as 配制罐,
        CAST(StartTime AS NVARCHAR(MAX)) as 开始时间,
        CAST(EndTime AS NVARCHAR(MAX)) as 结束时间,
        StartWeight as 配置时残余重量,
        XJY as 新旧油比,
        available_time as 剩余可用时间
    FROM jrj_px_old
    WHERE date = '{date}'
    ORDER BY JLnumber
"""

old_res = mssql.ExecQuery(old_sql, "utf8")
print(f"\n旧算法 (jrj_px_old) - {len(old_res)} 条配置")
print("-" * 120)

# 按低位槽统计旧算法
old_tank_stats = {}
for row in old_res:
    tank = row[1]
    if tank not in old_tank_stats:
        old_tank_stats[tank] = {'count': 0, 'weight': 0, 'details': []}
    old_tank_stats[tank]['count'] += 1
    old_tank_stats[tank]['weight'] += row[3]
    old_tank_stats[tank]['details'].append({
        'jlnumber': row[0],
        'weight': row[3],
        'start': row[5],
        'end': row[6],
        'pzg': row[4],
        'start_weight': row[7]
    })

for tank in sorted(old_tank_stats.keys()):
    stats = old_tank_stats[tank]
    print(f"\n{tank}号低位槽 - {stats['count']}次配置, 总重量:{stats['weight']:.2f}kg")
    for detail in stats['details']:
        print(f"  {detail['jlnumber']:>3}. {detail['weight']:>7.2f}kg {detail['start']} - {detail['end']} (罐{detail['pzg']}, 初始{detail['start_weight']:.2f}kg)")

print("\n" + "=" * 120)
print("\n旧算法统计摘要:")
print(f"总配置条数: {len(old_res)}")
print(f"总配置重量: {sum(r[3] for r in old_res):.2f}kg")
print(f"涉及低位槽数量: {len(old_tank_stats)}")

# 查询新算法数据（jrj_px表）
new_sql = f"""
    SELECT
        JLnumber as 序号,
        dvc as 低位槽,
        jrj_name as 品种名称,
        JiaoLiao_Weight as 配置重量,
        PZG as 配制罐,
        CAST(StartTime AS NVARCHAR(MAX)) as 开始时间,
        CAST(EndTime AS NVARCHAR(MAX)) as 结束时间,
        StartWeight as 配置时残余重量,
        XJY as 新旧油比,
        available_time as 剩余可用时间
    FROM jrj_px
    WHERE date = '{date}'
    ORDER BY JLnumber
"""

new_res = mssql.ExecQuery(new_sql, "utf8")
print("\n" + "=" * 120)
print(f"\n新算法 (jrj_px) - {len(new_res)} 条配置")
print("-" * 120)

# 按低位槽统计新算法
new_tank_stats = {}
for row in new_res:
    tank = row[1]
    if tank not in new_tank_stats:
        new_tank_stats[tank] = {'count': 0, 'weight': 0, 'details': []}
    new_tank_stats[tank]['count'] += 1
    new_tank_stats[tank]['weight'] += row[3]
    new_tank_stats[tank]['details'].append({
        'jlnumber': row[0],
        'weight': row[3],
        'start': row[5],
        'end': row[6],
        'pzg': row[4],
        'start_weight': row[7]
    })

for tank in sorted(new_tank_stats.keys()):
    stats = new_tank_stats[tank]
    print(f"\n{tank}号低位槽 - {stats['count']}次配置, 总重量:{stats['weight']:.2f}kg")
    for detail in stats['details']:
        print(f"  {detail['jlnumber']:>3}. {detail['weight']:>7.2f}kg {detail['start']} - {detail['end']} (罐{detail['pzg']}, 初始{detail['start_weight']:.2f}kg)")

print("\n" + "=" * 120)
print("\n新算法统计摘要:")
print(f"总配置条数: {len(new_res)}")
print(f"总配置重量: {sum(r[3] for r in new_res):.2f}kg")
print(f"涉及低位槽数量: {len(new_tank_stats)}")

# 对比分析
print("\n" + "=" * 120)
print("\n新旧算法对比分析:")
print("=" * 120)
print(f"条数差异: {len(new_res)} - {len(old_res)} = {len(new_res) - len(old_res)}")
print(f"重量差异: {sum(r[3] for r in new_res):.2f} - {sum(r[3] for r in old_res):.2f} = {sum(r[3] for r in new_res) - sum(r[3] for r in old_res):.2f}kg")

# 找出差异的低位槽
all_tanks = sorted(set(old_tank_stats.keys()) | set(new_tank_stats.keys()))
print("\n" + "=" * 120)
print("\n按低位槽详细对比:")
print("=" * 120)
print(f"{'低位槽':<8} {'旧条数':<8} {'新条数':<8} {'旧总重':<12} {'新总重':<12} {'条数差异':<10} {'重量差异':<12}")
print("-" * 120)

for tank in all_tanks:
    old_stats = old_tank_stats.get(tank, {'count': 0, 'weight': 0, 'details': []})
    new_stats = new_tank_stats.get(tank, {'count': 0, 'weight': 0, 'details': []})

    count_diff = new_stats['count'] - old_stats['count']
    weight_diff = new_stats['weight'] - old_stats['weight']

    print(f"{tank:<8} {old_stats['count']:<8} {new_stats['count']:<8} {old_stats['weight']:<12.2f} {new_stats['weight']:<12.2f} {count_diff:<10} {weight_diff:<12.2f}")

    if count_diff != 0:
        print(f"\n  低位槽{tank}的配置次数有变化！")
        print(f"  旧算法配置:")
        for d in old_stats['details']:
            print(f"    {d['weight']:.2f}kg {d['start']} - {d['end']} (罐{d['pzg']})")
        print(f"  新算法配置:")
        for d in new_stats['details']:
            print(f"    {d['weight']:.2f}kg {d['start']} - {d['end']} (罐{d['pzg']})")

# 找出多出的配置
if len(new_res) > len(old_res):
    print("\n" + "=" * 120)
    print("\n分析多出的配置:")
    print("=" * 120)

    # 转换为字典便于查找
    old_dict = {}
    for row in old_res:
        key = f"{row[1]}_{row[5]}_{row[6]}_{row[3]}"
        old_dict[key] = row

    print("新算法多出的配置:")
    for row in new_res:
        key = f"{row[1]}_{row[5]}_{row[6]}_{row[3]}"
        if key not in old_dict:
            print(f"  {row[1]}号低位槽 {row[3]:.2f}kg {row[5]} - {row[6]} (罐{row[4]}, 序号{row[0]})")
