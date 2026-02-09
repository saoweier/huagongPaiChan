"""
检查hebing_weight表数据
"""
from DBconnect import MSSQL
from datetime import datetime

mssql = MSSQL("JRJPC")
date = '2025-12-27'

# 查询hebing_weight表
hb_sql = f"""
    SELECT dvc, dvc_name, dvc_weight FROM hebing_weight
    WHERE date = '{date}'
    ORDER BY dvc, dvc_name
"""

hb_res = mssql.ExecQuery(hb_sql, "utf8")
print("=" * 120)
print(f"hebing_weight表数据 - {date}")
print("=" * 120)
print(f"共 {len(hb_res)} 条记录")
for row in hb_res:
    print(f"{row[0]} {row[1]} {row[2]:.2f}kg")

# 查询dvc_jrj_xh_day表，重点关注dvc08和dvc11
xh_sql = f"""
    SELECT dvc, dvc_name, suggest_config_weight, balance_weight_night, xhsd
    FROM dvc_jrj_xh_day
    WHERE DATE = '{date}'
    AND dvc in ('dvc08', 'dvc11', 'dvc16', 'dvc18')
    ORDER BY dvc, dvc_name
"""

xh_res = mssql.ExecQuery(xh_sql, "utf8")
print("\n" + "=" * 120)
print("dvc_jrj_xh_day表数据（重点低位槽）")
print("=" * 120)
for row in xh_res:
    print(f"{row[0]} {row[1]} 建议配置:{row[2]:.2f}kg 残余:{row[3]:.2f}kg 消耗:{row[4]:.2f}kg/h")
