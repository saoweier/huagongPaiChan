"""
验证2025年12月27日的配置数据
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 80)
print("2025年12月27日配置数据验证")
print("=" * 80)
print()

print("【验证重点：dvc08 524(3.2)】")
print("正确算法要求：")
print("  起始重量：1595kg")
print("  消耗速度：359.67kg/h（基于dvc_jrj_xh_day的xhsd列，前一天的消耗量）")
print("  配置时间：2小时")
print("  第1次：(1595-359.67*2)*3=2626.98，新旧比需要超过3:1，向上取整至500/1000 → 3000kg")
print("  第2次/3次：不需要遵循3:1的限制，但要平均，取整到500/1000 → 3500kg/3500kg")
print()

print("【与old.csv对比】")
print("old.csv中dvc08的配置：")
print("  1. 8:00-10:00, 4000kg, 起始1595kg")
print("  2. 14:30-16:30, 2000kg, 起始3257.14kg")
print("  3. 18:00-20:00, 4000kg, 起始3998.29kg")
print("  总共：3次配置，总重量：10000kg")
print()

print("【关键要求验证】")
print("1. 配置次数：应与旧算法一致（22条）")
print("2. 配置重量：应尽量向上取整到500/1000")
print("3. 算法逻辑：应符合正确的算法计算思路")
print("4. 配置顺序：应与旧算法接近")
print()

print("【建议】")
print("请手动查询数据库验证：")
print("SELECT * FROM jrj_px WHERE date = '2025-12-27' AND dvc = 'dvc08' ORDER BY StartTime")
print("SELECT * FROM jrj_px WHERE date = '2025-12-27' AND dvc = 'dvc11' ORDER BY StartTime")
print()
print("然后对比：")
print("- dvc11是否被合并到dvc08")
print("- 配置次数是否为22条")
print("- 配置重量是否符合要求")
