"""
验证脚本：检查算法改动是否满足以下条件：
1. 不影响每日配置总重量
2. 不改变每日配置条数

验证方法：
1. 备份表 jrj_px_backup 包含当前数据（可能是旧算法或混合数据）
2. 重新运行新算法生成数据到 jrj_px 表
3. 对比两个表的数据统计
"""
import sys
from datetime import datetime, timedelta
from DBconnect import MSSQL
import jrjpc_test

def get_daily_statistics(table_name, start_date, end_date):
    """
    获取每日统计数据：配置总重量和配置条数
    """
    mssql = MSSQL("JRJPC")
    sql = f"""
        SELECT
            date,
            COUNT(*) as total_count,
            SUM(CAST(JiaoLiao_Weight AS FLOAT)) as total_weight
        FROM
            [{table_name}]
        WHERE
            date >= '{start_date}' AND date <= '{end_date}'
        GROUP BY
            date
        ORDER BY
            date
    """
    res = mssql.ExecQuery(sql, "utf8")
    return {row[0]: {'count': row[1], 'weight': row[2]} for row in res}

def compare_statistics(backup_stats, new_stats):
    """
    对比备份数据和新生成数据的统计数据
    """
    print("\n" + "=" * 120)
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

    return all_passed

def delete_future_data(start_date):
    """
    删除 jrj_px 表中 date >= start_date 的数据
    """
    mssql = MSSQL("JRJPC")
    delete_sql = f"""
        DELETE FROM jrj_px WHERE date >= '{start_date}'
    """
    print(f"\n删除 jrj_px 表中 date >= {start_date} 的数据...")
    mssql.ExecNonQuery(delete_sql, "utf8")
    print("OK 数据删除完成")

def run_new_algorithm(start_date, end_date):
    """
    运行新算法生成数据
    """
    print("\n" + "=" * 80)
    print(f"运行新算法生成数据: {start_date} ~ {end_date}")
    print("=" * 80)

    # 先删除旧数据
    delete_future_data(start_date)

    current_date = datetime.strptime(start_date, '%Y-%m-%d')
    end_dt = datetime.strptime(end_date, '%Y-%m-%d')

    success_count = 0
    fail_count = 0

    while current_date <= end_dt:
        date_str = current_date.strftime('%Y-%m-%d')
        print(f"\n正在生成: {date_str}")
        try:
            jrjpc_test.main(date_str)
            print(f"OK {date_str} 完成")
            success_count += 1
        except Exception as e:
            print(f"FAIL {date_str} 失败: {e}")
            fail_count += 1
        current_date += timedelta(days=1)

    print(f"\n新算法运行完成: 成功 {success_count} 天，失败 {fail_count} 天")

def main():
    start_date = '2025-12-27'
    today = datetime.now()
    end_date = today.strftime('%Y-%m-%d')

    print("=" * 80)
    print("验证算法改动")
    print("=" * 80)
    print(f"日期范围: {start_date} ~ {end_date}")

    # 获取备份数据统计
    print("\n步骤1: 获取备份数据统计...")
    backup_stats = get_daily_statistics('jrj_px_backup', start_date, end_date)
    print(f"OK 获取到 {len(backup_stats)} 天的备份数据")

    # 运行新算法
    print("\n步骤2: 运行新算法生成数据...")
    run_new_algorithm(start_date, end_date)

    # 获取新生成数据的统计
    print("\n步骤3: 获取新数据统计...")
    new_stats = get_daily_statistics('jrj_px', start_date, end_date)
    print(f"OK 获取到 {len(new_stats)} 天的新数据")

    # 对比数据
    print("\n步骤4: 对比数据...")
    all_passed = compare_statistics(backup_stats, new_stats)

    # 输出最终结果
    print("\n" + "=" * 80)
    print("验证结果")
    print("=" * 80)
    if all_passed:
        print("OK 所有验证通过：重量分配优化不影响每日配置总重量和不改变每日配置条数")
    else:
        print("FAIL 验证失败：重量分配优化影响了每日配置总重量或改变了每日配置条数")
    print("=" * 80)

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
