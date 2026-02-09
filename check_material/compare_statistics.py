"""
对比 jrj_px_backup 和 jrj_px 表的数据统计
"""
from DBconnect import MSSQL

start_date = '2025-12-27'
end_date = '2026-02-04'

ms = MSSQL("JRJPC")

# 获取备份表数据
backup_sql = f"""
    SELECT
        date,
        COUNT(*) as total_count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM
        jrj_px_backup
    WHERE
        date >= '{start_date}' AND date <= '{end_date}'
    GROUP BY
        date
    ORDER BY
        date
"""

backup_res = ms.ExecQuery(backup_sql, "utf8")
backup_stats = {row[0]: {'count': row[1], 'weight': row[2]} for row in backup_res}

# 获取新表数据
new_sql = f"""
    SELECT
        date,
        COUNT(*) as total_count,
        SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
    FROM
        jrj_px
    WHERE
        date >= '{start_date}' AND date <= '{end_date}'
    GROUP BY
        date
    ORDER BY
        date
"""

new_res = ms.ExecQuery(new_sql, "utf8")
new_stats = {row[0]: {'count': row[1], 'weight': row[2]} for row in new_res}

# 对比数据
print("=" * 120)
print("数据对比结果")
print("=" * 120)
print(f"{'日期':<15} {'备份条数':<12} {'新条数':<12} {'条数差异':<10} {'备份重量':<15} {'新重量':<15} {'重量差异':<15} {'是否一致'}")
print("-" * 120)

all_dates = sorted(set(backup_stats.keys()) | set(new_stats.keys()))

total_count_diff = 0
total_weight_diff = 0
all_passed = True

for date in all_dates:
    backup_data = backup_stats.get(date, {'count': 0, 'weight': 0})
    new_data = new_stats.get(date, {'count': 0, 'weight': 0})

    count_diff = new_data['count'] - backup_data['count']
    weight_diff = new_data['weight'] - backup_data['weight']

    total_count_diff += abs(count_diff)
    total_weight_diff += abs(weight_diff)

    # 允许的误差范围：重量允许 0.1kg 的误差
    count_passed = count_diff == 0
    weight_passed = abs(weight_diff) < 0.1
    passed = count_passed and weight_passed

    status = 'OK' if passed else 'FAIL'
    print(f"{date:<15} {backup_data['count']:<12} {new_data['count']:<12} {count_diff:<10} "
          f"{backup_data['weight']:<15.2f} {new_data['weight']:<15.2f} {weight_diff:<15.2f} {status}")

    if not passed:
        all_passed = False

print("-" * 120)
print(f"{'累计差异':<15} {'':<12} {'':<12} {total_count_diff:<10} {'':<15} {'':<15} {total_weight_diff:<15.2f}")
print("=" * 120)

# 输出最终结果
print("\n" + "=" * 80)
print("验证结果")
print("=" * 80)
if all_passed:
    print("OK 所有验证通过：重量分配优化不影响每日配置总重量和不改变每日配置条数")
else:
    print("FAIL 验证失败：重量分配优化影响了每日配置总重量或改变了每日配置条数")
print("=" * 80)
