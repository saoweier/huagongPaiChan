"""
分析为什么old.csv是22条，但jrj_px_old表有66条
以及新算法为什么是23条
"""
from DBconnect import MSSQL

mssql = MSSQL("JRJPC")
date = '2025-12-27'

print("=" * 120)
print(f"分析日期: {date}")
print("=" * 120)

# 1. 查询jrj_px_old表中的重复记录
old_dup_sql = f"""
    SELECT dvc, COUNT(*) as count
    FROM jrj_px_old
    WHERE date = '{date}'
    GROUP BY dvc
    HAVING COUNT(*) > 1
    ORDER BY count DESC
"""

old_dup_res = mssql.ExecQuery(old_dup_sql, "utf8")
print("\n1. jrj_px_old表中的重复低位槽：")
print(f"{'低位槽':<10} {'记录数':<10}")
print("-" * 120)
for row in old_dup_res:
    print(f"{row[0]} {row[1]}")

# 2. 查询jrj_px_old表，按低位槽分组统计
old_group_sql = f"""
    SELECT dvc, COUNT(*) as count, SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM jrj_px_old
    WHERE date = '{date}'
    GROUP BY dvc
    ORDER BY dvc
"""

old_group_res = mssql.ExecQuery(old_group_sql, "utf8")
print("\n2. jrj_px_old表按低位槽统计：")
print(f"{'低位槽':<10} {'记录数':<10} {'总重量':<12}")
print("-" * 120)
for row in old_group_res:
    print(f"{row[0]} {row[1]} {row[2]:.2f}kg")

# 3. 查询jrj_px表
new_group_sql = f"""
    SELECT dvc, COUNT(*) as count, SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM jrj_px
    WHERE date = '{date}'
    GROUP BY dvc
    ORDER BY dvc
"""

new_group_res = mssql.ExecQuery(new_group_sql, "utf8")
print("\n3. jrj_px表按低位槽统计：")
print(f"{'低位槽':<10} {'记录数':<10} {'总重量':<12}")
print("-" * 120)
for row in new_group_res:
    print(f"{row[0]} {row[1]} {row[2]:.2f}kg")

# 4. 详细对比dvc08和dvc11
print("\n4. 详细对比dvc08和dvc11：")
print("=" * 120)

# 查询jrj_px_old表中dvc08的详细配置
old_dvc08_sql = f"""
    SELECT JLnumber, JiaoLiao_Weight, PZG, StartTime, EndTime, XJY
    FROM jrj_px_old
    WHERE date = '{date}' AND dvc = 'dvc08'
    ORDER BY JLnumber
"""

old_dvc08_res = mssql.ExecQuery(old_dvc08_sql, "utf8")
print("\n旧算法 dvc08的配置：")
print(f"{'序号':<6} {'配置重量':<12} {'配制罐':<6} {'开始时间':<20} {'结束时间':<20} {'新旧油比':<8}")
print("-" * 120)
for row in old_dvc08_res:
    print(f"{row[0]:<6} {row[1]:.2f}kg {row[2]} {row[3]} {row[4]} {row[5]:.2f}")

# 查询jrj_px表中dvc08的详细配置
new_dvc08_sql = f"""
    SELECT JLnumber, JiaoLiao_Weight, PZG, StartTime, EndTime, XJY
    FROM jrj_px
    WHERE date = '{date}' AND dvc = 'dvc08'
    ORDER BY JLnumber
"""

new_dvc08_res = mssql.ExecQuery(new_dvc08_sql, "utf8")
print("\n新算法 dvc08的配置：")
print(f"{'序号':<6} {'配置重量':<12} {'配制罐':<6} {'开始时间':<20} {'结束时间':<20} {'新旧油比':<8}")
print("-" * 120)
for row in new_dvc08_res:
    print(f"{row[0]:<6} {row[1]:.2f}kg {row[2]} {row[3]} {row[4]} {row[5]:.2f}")

# 查询jrj_px_old表中dvc11的详细配置
old_dvc11_sql = f"""
    SELECT JLnumber, JiaoLiao_Weight, PZG, StartTime, EndTime, XJY
    FROM jrj_px_old
    WHERE date = '{date}' AND dvc = 'dvc11'
    ORDER BY JLnumber
"""

old_dvc11_res = mssql.ExecQuery(old_dvc11_sql, "utf8")
print("\n旧算法 dvc11的配置：")
print(f"{'序号':<6} {'配置重量':<12} {'配制罐':<6} {'开始时间':<20} {'结束时间':<20} {'新旧油比':<8}")
print("-" * 120)
for row in old_dvc11_res:
    print(f"{row[0]:<6} {row[1]:.2f}kg {row[2]} {row[3]} {row[4]} {row[5]:.2f}")

# 查询jrj_px表中dvc11的详细配置
new_dvc11_sql = f"""
    SELECT JLnumber, JiaoLiao_Weight, PZG, StartTime, EndTime, XJY
    FROM jrj_px
    WHERE date = '{date}' AND dvc = 'dvc11'
    ORDER BY JLnumber
"""

new_dvc11_res = mssql.ExecQuery(new_dvc11_sql, "utf8")
print("\n新算法 dvc11的配置：")
print(f"{'序号':<6} {'配置重量':<12} {'配制罐':<6} {'开始时间':<20} {'结束时间':<20} {'新旧油比':<8}")
print("-" * 120)
for row in new_dvc11_res:
    print(f"{row[0]:<6} {row[1]:.2f}kg {row[2]} {row[3]} {row[4]} {row[5]:.2f}")

# 5. 分析差异
print("\n" + "=" * 120)
print("\n差异分析总结：")
print("=" * 120)
print(f"旧算法总记录数: {sum(r[1] for r in old_group_res)}")
print(f"新算法总记录数: {sum(r[1] for r in new_group_res)}")
print(f"记录数差异: {sum(r[1] for r in new_group_res)} - {sum(r[1] for r in old_group_res)}")

print(f"\n旧算法dvc08记录数: {[r[1] for r in old_group_res if r[0] == 'dvc08'][0]}")
print(f"新算法dvc08记录数: {[r[1] for r in new_group_res if r[0] == 'dvc08'][0]}")

print(f"\n旧算法dvc11记录数: {[r[1] for r in old_group_res if r[0] == 'dvc11'][0]}")
print(f"新算法dvc11记录数: {[r[1] for r in new_group_res if r[0] == 'dvc11'][0]}")
