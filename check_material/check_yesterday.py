"""
查询dvc_jrj_xh_day表，看看前一天的数据
"""
from DBconnect import MSSQL
from datetime import datetime, timedelta

mssql = MSSQL("JRJPC")
date = '2025-12-27'

# 计算12月26日
yesterday = (datetime.strptime(date, '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')

# 查询dvc_jrj_xh_day表
xh_sql = f"""
    SELECT DATE, dvc, dvc_name, suggest_config_weight, balance_weight_night, xhsd
    FROM dvc_jrj_xh_day
    WHERE DATE = '{yesterday}'
    AND dvc_name = '524(3.2)'
    AND dvc in ('dvc08', 'dvc11')
    ORDER BY dvc, dvc_name
"""

xh_res = mssql.ExecQuery(xh_sql, "utf8")
print("=" * 120)
print(f"dvc_jrj_xh_day表数据 - {yesterday}")
print("=" * 120)
for row in xh_res:
    print(f"{row[0]} {row[1]} {row[2]} 建议配置:{row[3]:.2f}kg 残余:{row[4]:.2f}kg 消耗:{row[5]:.2f}kg/h")
