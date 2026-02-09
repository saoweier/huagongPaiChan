#coding=utf8
# sqlserver的连接

from unittest import result
import pymssql
import re


class MSSQL:
    def __init__(self, flag):
        if flag == "HG":
            self.host = "127.0.0.1"
            self.user = "sa"
            self.pwd = "!Q@W3e4r"
            self.db = "215"
        elif flag == "JRJPC":
            self.host = "127.0.0.1"
            self.user = "sa"
            self.pwd = "!Q@W3e4r"
            self.db = "JRJ_PC"


    def __GetConnect(self,charset):
        """
        得到连接信息
        返回: conn.cursor()
        """
        try:
            self.conn = pymssql.connect(
                host=self.host,
                port='1433',
                user=self.user,
                password=self.pwd,
                database=self.db,
                charset=charset,
                login_timeout=10,
                timeout=30
            )
            cur = self.conn.cursor()

        except pymssql.OperationalError as e:
            print(f"数据库连接失败(OperationalError) [{self.db}]: {e}")
            print(f"连接参数: host={self.host}, port=1433, user={self.user}, database={self.db}, charset={charset}")
            return False
        except Exception as e:
            print(f"没有获取到数据库游标,连接数据库失败 [{self.db}]: {e}")
            print(f"连接参数: host={self.host}, port=1433, user={self.user}, database={self.db}, charset={charset}")
            return False

        return cur
        

    def ExecQuery(self,sql,charset):
        """
        执行查询语句
        返回的是一个包含tuple的list，list的元素是记录行，tuple的元素是每行记录的字段

        """
        cur = self.__GetConnect(charset)
        if cur:
            # sql = re.sub(r'\sfrom\s', ' from [LSHG].[JRJ_PC].', sql, flags=re.IGNORECASE)  # 动态替换 SQL
            # print(sql)
            cur.execute(sql)
            # print(cur)
            resList = cur.fetchall()

            #查询完毕后必须关闭连接
            self.conn.close()
            return resList
        return []

    def ExecNonQuery(self,sql,charset):
        """
        执行非查询语句

        调用示例：
            cur = self.__GetConnect()
            cur.execute(sql)
            self.conn.commit()
            self.conn.close()
        """
        cur = self.__GetConnect(charset)
        if cur:
            # sql = sql.replace("[dbo].", "[LSHG].[JRJ_PC].[dbo].")  # 动态替换 SQL
            cur.execute(sql)
            self.conn.commit()
            self.conn.close()
        return []
    

    def ExecInsertAndGetId(self, sql, charset):
        """
        执行插入语句并返回插入行的ID
        返回: 插入的ID (int) 或 None（如果失败）
        """
        cur = self.__GetConnect(charset)
        if not cur:
            return None
        try:
            # 执行插入
            cur.execute(sql, charset)
            # 获取插入的ID
            cur.execute("SELECT SCOPE_IDENTITY() AS id")
            inserted_id = cur.fetchone()[0]
            self.conn.commit()
            return int(inserted_id) if inserted_id else None
        except Exception as e:
            print(f"插入失败: {e}")
            self.conn.rollback()
            return None
        finally:
            self.conn.close()

if __name__ == '__main__':
    ms = MSSQL("HG")
    sql = "SELECT TOP 1 * FROM [dbo].[dvc_level]"
    result = ms.ExecQuery(sql,"utf8")
    print(result)