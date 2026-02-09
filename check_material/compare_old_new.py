"""
对比 jrj_px_old（旧算法）和 jrj_px（新算法）的数据
"""
from DBconnect import MSSQL

date = '2025-12-27'

ms = MSSQL("JRJPC")

# 获取新算法数据（从 jrj_px 表）
new_sql = f"""
    SELECT
        JLnumber, dvc, jrj_name, JiaoLiao_Weight, PZG,
        CAST(StartTime AS NVARCHAR(MAX)) as StartTime,
        CAST(EndTime AS NVARCHAR(MAX)) as EndTime
    FROM
        jrj_px
    WHERE
        date = '{date}'
    ORDER BY
        JLnumber
"""

new_res = ms.ExecQuery(new_sql, "utf8")
print("=" * 120)
print(f"新算法数据 - {date}")
print("=" * 120)
print(f"{'序号':<6} {'低位槽':<10} {'品种名称':<20} {'配置重量':<12} {'配制罐':<8} {'开始时间':<22} {'结束时间':<22}")
print("-" * 120)
for row in new_res:
    print(f"{row[0]:<6} {row[1]:<10} {row[2]:<20} {row[3]:<12.2f} {row[4]:<8} {row[5]:<22} {row[6]:<22}")
print(f"\n新算法总条数: {len(new_res)}")

# 获取旧算法数据（从 jrj_px_old 表）
old_sql = f"""
    SELECT
        JLnumber, dvc, jrj_name, JiaoLiao_Weight, PZG,
        CAST(StartTime AS NVARCHAR(MAX)) as StartTime,
        CAST(EndTime AS NVARCHAR(MAX)) as EndTime
    FROM
        jrj_px_old
    WHERE
        date = '{date}'
    ORDER BY
        JLnumber
"""

old_res = ms.ExecQuery(old_sql, "utf8")
print("\n" + "=" * 120)
print(f"旧算法数据 - {date}")
print("=" * 120)
print(f"{'序号':<6} {'低位槽':<10} {'品种名称':<20} {'配置重量':<12} {'配制罐':<8} {'开始时间':<22} {'结束时间':<22}")
print("-" * 120)
for row in old_res:
    print(f"{row[0]:<6} {row[1]:<10} {row[2]:<20} {row[3]:<12.2f} {row[4]:<8} {row[5]:<22} {row[6]:<22}")

# 统计对比
print("\n" + "=" * 120)
print("统计对比")
print("=" * 120)

# 统计新算法
new_stat_sql = f"""
    SELECT
        COUNT(*) as total_count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight,
        COUNT(DISTINCT dvc) as unique_dvc_count,
        COUNT(DISTINCT jrj_name) as unique_variety_count
    FROM
        jrj_px
    WHERE
        date = '{date}'
"""

new_stat = ms.ExecQuery(new_stat_sql, "utf8")[0]

# 统计旧算法
old_stat_sql = f"""
    SELECT
        COUNT(*) as total_count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight,
        COUNT(DISTINCT dvc) as unique_dvc_count,
        COUNT(DISTINCT jrj_name) as unique_variety_count
    FROM
        jrj_px_old
    WHERE
        date = '{date}'
"""

old_stat = ms.ExecQuery(old_stat_sql, "utf8")[0]

print(f"{'指标':<30} {'旧算法':<15} {'新算法':<15} {'差异':<15}")
print("-" * 120)
print(f"{'总条数':<30} {old_stat[0]:<15} {new_stat[0]:<15} {new_stat[0] - old_stat[0]:<15}")
print(f"{'总重量':<30} {old_stat[1]:<15.2f} {new_stat[1]:<15.2f} {new_stat[1] - old_stat[1]:<15.2f}")

# 按品种对比
print("\n按品种对比")
print("=" * 120)

# 按品种对比 - 新算法
new_variety_sql = f"""
    SELECT
        jrj_name,
        COUNT(*) as count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM
        jrj_px
    WHERE
        date = '{date}'
    GROUP BY
        jrj_name
    ORDER BY
        jrj_name
"""

new_varieties = ms.ExecQuery(new_variety_sql, "utf8")
new_variety_dict = {row[0]: {'count': row[1], 'weight': row[2]} for row in new_varieties}

# 按品种对比 - 旧算法
old_variety_sql = f"""
    SELECT
        jrj_name,
        COUNT(*) as count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM
    jrj_px_old
    WHERE
        date = '{date}'
    GROUP BY
        jrj_name
    ORDER BY
    jrj_name
"""

old_varieties = ms.ExecQuery(old_variety_sql, "utf8")
old_variety_dict = {row[0]: {'count': row[1], 'weight': row[2]} for row in old_varieties}

all_varieties = sorted(set(new_variety_dict.keys()) | set(old_variety_dict.keys()))

print(f"{'品种名称':<25} {'旧算法条数':<12} {'新算法条数':<12} {'条数差异':<12} {'旧算法重量':<15} {'新算法重量':<15} {'重量差异':<15}")
print("-" * 120)

for variety in all_varieties:
    old_data = old_variety_dict.get(variety, {'count': 0, 'weight': 0})
    new_data = new_variety_dict.get(variety, {'count': 0, 'weight': 0})

    count_diff = new_data['count'] - old_data['count']
    weight_diff = new_data['weight'] - old_data['weight']

    print(f"{variety:<25} {old_data['count']:<12} {new_data['count']:<12} {count_diff:<12} "
          f"{old_data['weight']:<15.2f} {new_data['weight']:<15.2f} {weight_diff:<15.2f}")

print("=" * 120)
print(f"{'总条数':<30} {old_stat[0]:<15} {new_stat[0]:<15} {new_stat[0]: - old_stat[0]:<15}")
print(f"{'总重量':<30} {old_stat[1]:<15.2f} {new_stat[1]:<15.2f} {new_stat[1] - old_stat[1]:<15.2f}")
print(f"{'唯一低位槽数':<30} {old_stat[2]:<15} {new_stat[2]:<15} {old_stat[2] - old_stat[2]:<15}")
print(f"{'唯一品种数':<30} {old_stat[3]:<15} {new_stat[3]:<15} {new_stat[3]:<15} {new_stat[3]:<15}")
print("=" * 120)

print(f"旧算法数据 - {date}")
print("=" * 120)
print(f"{'序号':<6} {'低位槽':<10} {'品种名称':<20} {'配置重量':<12} {'配制罐':<8} {'开始时间':<22} {'结束时间':<22}")
print("-" * 120)
for row in old_res:
    print(f"{row[0]:<6} {row[1]:<10} {row[2]:<20} {row[3]:<12.2f} {row[4]:<8} {row[5]:<22} {row[6]:<22}")

print(f"\n旧算法总条数: {len(old_res)}")

# 获取新算法数据
new_sql = f"""
    SELECT
        JLnumber, dvc, jrj_name, JiaoLiao_Weight, PZG, color,
        CAST(StartTime AS NVARCHAR(MAX)) as StartTime,
        CAST(EndTime AS NVARCHAR(MAX)) as EndTime
    FROM
        jrj_px
    WHERE
        date = '{date}'
    ORDER BY
        JLnumber
"""

new_res = ms.ExecQuery(new_sql, "utf8")
print("\n" + "=" * 120)
print(f"新算法数据 - {date}")
print("=" * 120)
print(f"{'序号':<6} {'低位槽':<10} {'品种名称':<20} {'配置重量':<12} {'配制罐':<8} {'颜色':<10} {'开始时间':<22} {'结束时间':<22}")
print("-" * 120)
for row in new_res:
    print(f"{row[0]:<6} {row[1]:<10} {row[2]:<20} {row[3]:<12.2f} {row[4]:<8} {row[5]:<10} {row[6]:<22} {row[7]:<22}")

print(f"\n新算法总条数: {len(new_res)}")

# 统计对比
print("\n" + "=" * 120)
print("统计对比")
print("=" * 120)

# 统计旧算法
old_stat_sql = f"""
    SELECT
        COUNT(*) as total_count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight,
        COUNT(DISTINCT dvc) as unique_dvc_count,
        COUNT(DISTINCT jrj_name) as unique_variety_count
    FROM
        jrj_px_old
    WHERE
        date = '{date}'
"""

old_stat = ms.ExecQuery(old_stat_sql, "utf8")[0]

# 统计新算法
new_stat_sql = f"""
    SELECT
        COUNT(*) as total_count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight,
        COUNT(DISTINCT dvc) as unique_dvc_count,
        COUNT(DISTINCT jrj_name) as unique_variety_count
    FROM
        jrj_px
    WHERE
        date = '{date}'
"""

new_stat = ms.ExecQuery(new_stat_sql, "utf8")[0]

print(f"{'指标':<30} {'旧算法':<15} {'新算法':<15} {'差异':<15}")
print("-" * 120)
print(f"{'总条数':<30} {old_stat[0]:<15} {new_stat[0]:<15} {new_stat[0] - old_stat[0]:<15}")
print(f"{'总重量':<30} {old_stat[1]:<15.2f} {new_stat[1]:<15.2f} {new_stat[1] - old_stat[1]:<15.2f}")
print(f"{'唯一低位槽数':<30} {old_stat[2]:<15} {new_stat[2]:<15} {new_stat[2] - old_stat[2]:<15}")
print(f"{'唯一品种数':<30} {old_stat[3]:<15} {new_stat[3]:<15} {new_stat[3] - old_stat[3]:<15}")
print("=" * 120)

# 按品种对比
old_variety_sql = f"""
    SELECT
        jrj_name,
        COUNT(*) as count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM
        jrj_px_old
    WHERE
        date = '{date}'
    GROUP BY
        jrj_name
    ORDER BY
        jrj_name
"""

new_variety_sql = f"""
    SELECT
        jrj_name,
        COUNT(*) as count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM
        jrj_px
    WHERE
        date = '{date}'
    GROUP BY
        jrj_name
    ORDER BY
        jrj_name
"""

old_varieties = ms.ExecQuery(old_variety_sql, "utf8")
new_varieties = ms.ExecQuery(new_variety_sql, "utf8")

old_variety_dict = {row[0]: {'count': row[1], 'weight': row[2]} for row in old_varieties}
new_variety_dict = {row[0]: {'count': row[1], 'weight': row[2]} for row in new_varieties}

all_varieties = sorted(set(old_variety_dict.keys()) | set(new_variety_dict.keys()))

print("\n按品种对比")
print("=" * 120)
print(f"{'品种名称':<25} {'旧算法条数':<12} {'新算法条数':<12} {'条数差异':<12} {'旧算法重量':<15} {'新算法重量':<15} {'重量差异':<15}")
print("-" * 120)

for variety in all_varieties:
    old_data = old_variety_dict.get(variety, {'count': 0, 'weight': 0})
    new_data = new_variety_dict.get(variety, {'count': 0, 'weight': 0})

    count_diff = new_data['count'] - old_data['count']
    weight_diff = new_data['weight'] - old_data['weight']

    print(f"{variety:<25} {old_data['count']:<12} {new_data['count']:<12} {count_diff:<12} "
          f"{old_data['weight']:<15.2f} {new_data['weight']:<15.2f} {weight_diff:<15.2f}")

print("=" * 120)
