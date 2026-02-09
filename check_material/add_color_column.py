"""
数据库升级脚本：在 jrj_px 表中添加 color 字段
"""
from DBconnect import MSSQL

def add_color_column_to_jrj_px():
    """
    在 jrj_px 表中添加 color 字段（如果不存在）
    """
    ms = MSSQL("JRJPC")

    # 检查 color 字段是否已存在
    check_sql = """
        SELECT COUNT(*)
        FROM sys.columns
        WHERE object_id = OBJECT_ID('jrj_px')
        AND name = 'color'
    """

    try:
        res = ms.ExecQuery(check_sql, "utf8")
        if res and res[0][0] > 0:
            print("color 字段已存在于 jrj_px 表中")
            return True
    except Exception as e:
        print(f"检查 color 字段失败: {e}")
        return False

    # 添加 color 字段
    add_column_sql = """
        ALTER TABLE jrj_px
        ADD color NVARCHAR(50) NULL
    """

    try:
        ms.ExecNonQuery(add_column_sql, "utf8")
        print("OK color 字段已添加到 jrj_px 表")
        return True
    except Exception as e:
        print(f"FAIL 添加 color 字段失败: {e}")
        return False

def main():
    print("=" * 50)
    print("数据库升级：添加 color 字段到 jrj_px 表")
    print("=" * 50)

    success = add_color_column_to_jrj_px()

    print("=" * 50)
    if success:
        print("数据库升级成功")
    else:
        print("数据库升级失败")
    print("=" * 50)

    return 0 if success else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
