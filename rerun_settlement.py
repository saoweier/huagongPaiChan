"""
重新结算脚本
删除 [JRJ_PC].[dbo].[jrj_px] 表中 date > '2025-12-26' 的数据，并重新结算填充
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from datetime import datetime, timedelta
from DBconnect import MSSQL
from jrjpc_test import main

def delete_future_data():
    """
    删除 date > '2025-12-26' 的所有数据
    """
    mssql = MSSQL("JRJPC")
    delete_sql = """
        DELETE FROM jrj_px WHERE date > '2025-12-26'
    """
    print("执行SQL删除...")
    mssql.ExecNonQuery(delete_sql, "utf8")
    print("已删除所有 date > '2025-12-26' 的数据")

def rerun_settlement():
    """
    重新结算 2025-12-27 及之后的所有数据
    """
    start_date = datetime.strptime('2025-12-27', '%Y-%m-%d')
    today = datetime.now()

    current_date = start_date
    date_list = []
    while current_date <= today:
        date_list.append(current_date.strftime('%Y-%m-%d'))
        current_date += timedelta(days=1)

    print(f"\n需要重新结算的日期范围: {date_list[0]} ~ {date_list[-1]}")
    print(f"共 {len(date_list)} 天")
    print("=" * 50)

    success_count = 0
    fail_count = 0

    for date in date_list:
        print(f"\n正在结算 {date} ...")
        try:
            main(date)
            print(f"✓ {date} 完成")
            success_count += 1
        except Exception as e:
            print(f"✗ {date} 失败: {e}")
            fail_count += 1
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 50)
    print(f"结算完成！成功: {success_count} 天，失败: {fail_count} 天")

if __name__ == "__main__":
    print("=" * 50)
    print("步骤1: 删除 date > '2025-12-26' 的数据")
    print("=" * 50)
    delete_future_data()

    print("\n" + "=" * 50)
    print("步骤2: 重新结算 2025-12-27 ~ 今天 的数据")
    print("=" * 50)
    rerun_settlement()
