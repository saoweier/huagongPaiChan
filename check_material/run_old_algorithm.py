"""
运行旧算法 jrjpc_test_old 生成数据到 jrj_px_old 表
"""
import sys
from datetime import datetime
import jrjpc_test_old

def run_old_algorithm(date):
    """
    运行旧算法生成数据
    """
    print(f"正在运行旧算法生成 {date} 的数据...")
    try:
        jrjpc_test_old.main(date)
        print(f"OK {date} 完成")
        return True
    except Exception as e:
        print(f"FAIL {date} 失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    date = '2025-12-27'
    success = run_old_algorithm(date)
    sys.exit(0 if success else 1)
