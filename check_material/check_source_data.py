"""
检查hebing_weight表数据
"""
from DBconnect import MSSQL
from datetime import datetime

mssql = MSSQL("JRJPC")
date = '2025-12-27'

# 查询hebing_weight表
hb_sql = f"""
    SELECT * FROM hebing_weight
    WHERE date = '{date}'
    ORDER BY dvc, dvc_name
"""

hb_res = mssql.ExecQuery(hb_sql, "utf8")
print("=" * 120)
print(f"hebing_weight表数据 - {date}")
print("=" * 120)
print(f"共 {len(hb_res)} 条记录")
for row in hb_res:
    print(f"{row[0] if len(row) > 0 else 'N/A'} {row[1] if len(row) > 1 else 'N/A'} {row[2]:.2f}kg")

# 查询dvc_jrj_pzsj表
pz_sql = f"""
    SELECT DISTINCT
        dvc as 低位槽,
        sname as 品种名称,
        color as 颜色
    FROM dvc_jrj_pzsj
    ORDER BY dvc, sname
"""

pz_res = mssql.ExecQuery(pz_sql, "utf8")
print("\n" + "=" * 120)
print("dvc_jrj_pzsj表数据（低位槽和品种颜色）")
print("=" * 120)
for row in pz_res:
    print(f"{row[0]}号 {row[1]} {row[2] if len(row) > 2 else 'N/A'}")

# 查询dvc_jrj_xh_day表，重点关注dvc08和dvc11
xh_sql = f"""
    SELECT
        t1.dvc as dvc,
        t1.dvc_name as dvc_name,
        t1.suggest_config_weight,
        isnull(t3.dvc_weight, 0) as dvc_weight,
        t1.suggest_config_weight - isnull(t3.dvc_weight, 0),
        t1.balance_weight_night,
        t1.xhsd
    FROM dvc_jrj_xh_day t1
    LEFT JOIN (select * from hebing_weight where date = '{date}') t3
        ON t1.dvc = t3.dvc AND t1.dvc_name = t3.dvc_name
    WHERE t1.DATE = '{date}'
    AND t1.dvc in ('dvc08', 'dvc11', 'dvc16', 'dvc18')
    ORDER BY t1.dvc, t1.dvc_name
"""

xh_res = mssql.ExecQuery(xh_sql, "utf8")
print("\n" + "=" * 120)
print("dvc_jrj_xh_day表数据（重点低位槽）")
print("=" * 120)
for row in xh_res:
    print(f"{row[0]} {row[1]} 建议配置:{row[2]:.2f}kg 合并重量:{row[3]:.2f}kg 实际配置:{row[4]:.2f}kg 残余:{row[5]:.2f}kg 消耗:{row[6]:.2f}kg/h")
