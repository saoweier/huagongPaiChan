"""
分析新旧算法的差异
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 80)
print("对比分析新旧算法的差异")
print("=" * 80)

print("\n【dvc08 524(3.2)】")
print("旧算法：")
print("  1. 8:00-10:00, 4000kg, 起始1595kg")
print("  2. 14:30-16:30, 2000kg, 起始3257.14kg")
print("  3. 18:00-20:00, 4000kg, 起始3998.29kg")
print("新算法：")
print("  1. 8:00-10:00, 3000kg, 起始1595kg")
print("  2. 14:00-16:00, 3000kg, 起始2436.98kg")
print("  3. 18:00-20:00, 3000kg, 起始3998.3kg")

print("\n【dvc11 524(3.2)】")
print("旧算法：")
print("  1. 10:00-12:00, 4000kg, 起始1155.84kg")
print("  2. 16:00-18:00, 4000kg, 起始2905.36kg")
print("新算法：")
print("  1. 10:00-12:00, 3500kg, 起始1155.84kg")
print("  2. 16:00-18:00, 2500kg, 起始2405.36kg")
print("  3. 18:00-20:00, 3000kg, 起始4155.2kg")

print("\n【dvc16 386T(8.0)】")
print("旧算法：")
print("  1. 8:00-10:00, 4000kg, 起始1228kg")
print("  2. 16:00-18:00, 1000kg, 起始3694.56kg")
print("新算法：")
print("  1. 10:00-12:00, 3000kg, 起始844.64kg")
print("  2. 16:00-18:00, 2000kg, 起始3017.99kg")

print("\n" + "=" * 80)
print("问题分析")
print("=" * 80)

print("\n1. 配置重量计算问题")
print("   - 用户要求的正确算法：")
print("     第1次：(1595 - 359.67*2)*3 = 2626.98 → 3000kg")
print("     第2次/3次：平均分配 → 3500kg/3500kg")
print("   - 但实际数据中的消耗速度是：")
print("     dvc08: 347.67 kg/h")
print("     dvc11: 369.25 kg/h")

print("\n2. 新旧算法的主要差异：")
print("   - 旧算法：第2次/3次尽量使用max_jialiao_weight（4000kg）")
print("   - 新算法：第2次/3次平均分配剩余重量")
print("   - 这导致dvc11从2次配置变为3次配置")

print("\n3. 配置次数差异：")
print("   - 旧算法：22条记录")
print("   - 新算法：23条记录（dvc11从2次变为3次）")

print("\n4. 建议的修复方向：")
print("   - 检查jialiao_weight_split函数中split_times>1的处理逻辑")
print("   - 确保第2次/3次的配置重量尽量接近旧算法")
print("   - 可以考虑使用max_jialiao_weight而不是平均分配")
