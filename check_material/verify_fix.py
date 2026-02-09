"""
验证排产算法修复效果的脚本

测试目标：
1. 验证 jrjpc_test.py 能否正常运行
2. 对比新旧算法的记录数
3. 检查加料分配是否符合预期
"""

import sys
import subprocess
from datetime import datetime

def run_algorithm(script_name, date):
    """
    运行指定的算法脚本

    Args:
        script_name: 脚本名称（'jrjpc_test.py' 或 'jrjpc_test_old.py'）
        date: 测试日期

    Returns:
        tuple: (success, output, error)
    """
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )

        if result.returncode == 0:
            return True, result.stdout, None
        else:
            return False, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, None, "脚本运行超时（5分钟）"
    except Exception as e:
        return False, None, str(e)

def analyze_output(output):
    """
    分析算法输出，提取关键信息

    Args:
        output: 算法输出文本

    Returns:
        dict: 包含分析结果的字典
    """
    result = {
        'total_buckets': 0,
        'total_records': 0,
        'bucket_details': []
    }

    lines = output.split('\n')

    # 提取桶数量
    for line in lines:
        if 'SQL查询返回' in line:
            try:
                result['total_buckets'] = int(line.split('SQL查询返回')[1].split('条记录')[0].strip())
            except:
                pass

        # 提取配置记录
        if '低位槽：' in line and '配置重量：' in line:
            try:
                parts = line.split('配置重量：')
                if len(parts) > 1:
                    weight_str = parts[1].split(',')[0].strip()
                    weight = float(weight_str)

                    # 提取低位槽ID
                    dvc = line.split('低位槽：')[1].split('，')[0].strip()

                    result['bucket_details'].append({
                        'dvc': dvc,
                        'weight': weight
                    })
                    result['total_records'] += 1
            except:
                pass

    return result

def compare_algorithms(date):
    """
    对比新旧算法的结果

    Args:
        date: 测试日期
    """
    print("=" * 80)
    print(f"开始验证排产算法修复效果（日期：{date}）")
    print("=" * 80)
    print()

    # 运行旧算法
    print("【步骤1】运行旧算法（jrjpc_test_old.py）...")
    success_old, output_old, error_old = run_algorithm('jrjpc_test_old.py', date)

    if not success_old:
        print(f"❌ 旧算法运行失败：{error_old}")
        return False

    print("✅ 旧算法运行成功")
    analysis_old = analyze_output(output_old)
    print(f"   - 桶数量：{analysis_old['total_buckets']}")
    print(f"   - 配置记录数：{analysis_old['total_records']}")
    print()

    # 运行新算法
    print("【步骤2】运行新算法（jrjpc_test.py）...")
    success_new, output_new, error_new = run_algorithm('jrjpc_test.py', date)

    if not success_new:
        print(f"❌ 新算法运行失败：{error_new}")
        return False

    print("✅ 新算法运行成功")
    analysis_new = analyze_output(output_new)
    print(f"   - 桶数量：{analysis_new['total_buckets']}")
    print(f"   - 配置记录数：{analysis_new['total_records']}")
    print()

    # 对比结果
    print("【步骤3】对比新旧算法结果...")
    print()

    if analysis_old['total_records'] == analysis_new['total_records']:
        print(f"✅ 记录数一致：{analysis_old['total_records']} 条")
    else:
        print(f"❌ 记录数不一致：")
        print(f"   旧算法：{analysis_old['total_records']} 条")
        print(f"   新算法：{analysis_new['total_records']} 条")
        print(f"   差异：{analysis_new['total_records'] - analysis_old['total_records']} 条")

    print()

    # 详细对比每个桶的加料分配
    print("【步骤4】详细对比加料分配...")
    print()

    # 按低位槽分组统计
    old_buckets = {}
    for detail in analysis_old['bucket_details']:
        dvc = detail['dvc']
        if dvc not in old_buckets:
            old_buckets[dvc] = []
        old_buckets[dvc].append(detail['weight'])

    new_buckets = {}
    for detail in analysis_new['bucket_details']:
        dvc = detail['dvc']
        if dvc not in new_buckets:
            new_buckets[dvc] = []
        new_buckets[dvc].append(detail['weight'])

    # 找出所有桶
    all_buckets = set(old_buckets.keys()) | set(new_buckets.keys())
    sorted_buckets = sorted(all_buckets)

    has_difference = False
    for dvc in sorted_buckets:
        old_weights = old_buckets.get(dvc, [])
        new_weights = new_buckets.get(dvc, [])

        if old_weights == new_weights:
            print(f"✅ {dvc:8s} : 加料分配一致 {old_weights}")
        else:
            print(f"❌ {dvc:8s} : 加料分配不一致")
            print(f"   旧算法：{old_weights}")
            print(f"   新算法：{new_weights}")
            has_difference = True

    print()
    print("=" * 80)

    if not has_difference and analysis_old['total_records'] == analysis_new['total_records']:
        print("✅ 验证通过！新旧算法结果一致")
        print("=" * 80)
        return True
    else:
        print("❌ 验证失败！新旧算法结果不一致")
        print("=" * 80)
        return False

if __name__ == "__main__":
    # 使用2025-12-27作为测试日期（问题发生日期）
    test_date = '2025-12-27'

    success = compare_algorithms(test_date)

    sys.exit(0 if success else 1)
