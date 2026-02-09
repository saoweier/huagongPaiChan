"""
创建 jrj_px_old 表用于存储旧算法生成的数据
"""
from DBconnect import MSSQL

def create_old_table():
    """
    创建 jrj_px_old 表（结构与 jrj_px 相同）
    """
    ms = MSSQL("JRJPC")

    # 删除旧表（如果存在）
    drop_sql = """
        IF OBJECT_ID('jrj_px_old', 'U') IS NOT NULL
            DROP TABLE jrj_px_old
    """
    ms.ExecNonQuery(drop_sql, "utf8")

    # 创建新表（从 jrj_px 复制结构）
    create_sql = """
        SELECT dvc, date, StartTime, EndTime, PZG, JiaoLiao_Weight, JiaoLiao_Time, StartWeight, XJY, Status,
               updateUser, updateTime, jrj_name, plTime, JLnumber, available_time, Hebing_flag, pzcs,
               from_dvc, from_jrj, raw_weight, converted_weight, color
        INTO jrj_px_old
        FROM jrj_px
        WHERE 1=0
    """
    ms.ExecNonQuery(create_sql, "utf8")

    print("OK jrj_px_old 表创建成功")

if __name__ == "__main__":
    create_old_table()
