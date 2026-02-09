"""
备份数据库中 jrj_px 表中 date >= '2025-12-27' 的数据到 jrj_px_backup 表
"""
from DBconnect import MSSQL

def backup_jrjpx_data():
    """
    备份 jrj_px 表数据到 jrj_px_backup 表
    """
    ms = MSSQL("JRJPC")

    # 创建备份表（如果不存在）
    create_backup_table_sql = """
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[jrj_px_backup]') AND type in (N'U'))
        BEGIN
            SELECT dvc, date, StartTime, EndTime, PZG, JiaoLiao_Weight, JiaoLiao_Time, StartWeight, XJY, Status, updateUser, updateTime, jrj_name, plTime, JLnumber, available_time, Hebing_flag, pzcs, from_dvc, from_jrj, raw_weight, converted_weight, color INTO jrj_px_backup FROM jrj_px WHERE 1=0
        END
    """
    ms.ExecNonQuery(create_backup_table_sql, "utf8")

    # 删除备份表中 2025-12-27 及之后的数据
    delete_backup_sql = """
        DELETE FROM jrj_px_backup WHERE date >= '2025-12-27'
    """
    ms.ExecNonQuery(delete_backup_sql, "utf8")

    # 插入数据到备份表（明确指定列名，不包含ID）
    insert_backup_sql = """
        INSERT INTO jrj_px_backup (dvc, date, StartTime, EndTime, PZG, JiaoLiao_Weight, JiaoLiao_Time, StartWeight, XJY, Status, updateUser, updateTime, jrj_name, plTime, JLnumber, available_time, Hebing_flag, pzcs, from_dvc, from_jrj, raw_weight, converted_weight, color)
        SELECT dvc, date, StartTime, EndTime, PZG, JiaoLiao_Weight, JiaoLiao_Time, StartWeight, XJY, Status, updateUser, updateTime, jrj_name, plTime, JLnumber, available_time, Hebing_flag, pzcs, from_dvc, from_jrj, raw_weight, converted_weight, color FROM jrj_px WHERE date >= '2025-12-27'
    """
    ms.ExecNonQuery(insert_backup_sql, "utf8")

    # 检查备份结果
    check_sql = """
        SELECT COUNT(*) FROM jrj_px_backup WHERE date >= '2025-12-27'
    """
    res = ms.ExecQuery(check_sql, "utf8")
    count = res[0][0] if res and res[0] else 0

    return count

def main():
    print("=" * 50)
    print("备份 jrj_px 表数据")
    print("=" * 50)

    try:
        count = backup_jrjpx_data()
        print(f"OK 已备份 {count} 条记录到 jrj_px_backup 表")
        print("=" * 50)
        print("备份成功")
        return 0
    except Exception as e:
        print(f"FAIL 备份失败: {e}")
        print("=" * 50)
        print("备份失败")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
