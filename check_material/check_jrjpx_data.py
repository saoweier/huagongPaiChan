"""
查看 jrj_px 表中 2025-12-27 及之后的数据分布
"""
from DBconnect import MSSQL

ms = MSSQL("JRJPC")

sql = """
    SELECT date, COUNT(*) as cnt
    FROM jrj_px
    WHERE date >= '2025-12-27'
    GROUP BY date
    ORDER BY date
"""

res = ms.ExecQuery(sql, "utf8")
print('当前jrj_px表中2025-12-27及之后的数据:')
total = 0
for row in res:
    print(f'{row[0]}: {row[1]}条')
    total += row[1]
print(f'\n总计: {total}条')
