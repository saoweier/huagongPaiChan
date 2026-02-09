# -*- coding: utf-8 -*-
"""
数据库初始化脚本 - 算法升级改动
创建新表结构以支持着色剂维护和品种-原料关系同步
"""
from DBconnect import MSSQL

def init_database_tables():
    """
    初始化算法升级所需的数据库表
    """
    print("开始创建数据库表...")

    try:
        # 连接到本地数据库
        ms = MSSQL("JRJPC")

        # ========== 1. 品种-原料关系表 ==========
        create_variety_raw_material = """
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[variety_raw_material]') AND type in (N'U'))
        BEGIN
        CREATE TABLE [dbo].[variety_raw_material] (
            id INT IDENTITY(1,1) PRIMARY KEY,
            o_rcpid VARCHAR(50) NOT NULL,
            o_rmname VARCHAR(50) NOT NULL,
            sync_date DATETIME NOT NULL,
            last_updated DATETIME DEFAULT GETDATE()
        )
        PRINT '品种-原料关系表创建成功'
        END
        ELSE
        BEGIN
        PRINT '品种-原料关系表已存在'
        END
        """

        ms.ExecNonQuery(create_variety_raw_material, "utf8")

        # ========== 2. 着色剂信息表 ==========
        create_colorant = """
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[colorant]') AND type in (N'U'))
        BEGIN
        CREATE TABLE [dbo].[colorant] (
            id INT IDENTITY(1,1) PRIMARY KEY,
            raw_material VARCHAR(50) NOT NULL,
            color VARCHAR(20) NOT NULL,
            status INT DEFAULT 1,
            created_by VARCHAR(50) DEFAULT 'system',
            create_time DATETIME DEFAULT GETDATE(),
            updated_by VARCHAR(50) DEFAULT 'system',
            update_time DATETIME DEFAULT GETDATE()
        )
        PRINT '着色剂信息表创建成功'
        END
        ELSE
        BEGIN
        PRINT '着色剂信息表已存在'
        END
        """

        ms.ExecNonQuery(create_colorant, "utf8")

        # ========== 3. 品种着色剂关联表 ==========
        create_variety_colorant = """
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[variety_colorant]') AND type in (N'U'))
        BEGIN
        CREATE TABLE [dbo].[variety_colorant] (
            id INT IDENTITY(1,1) PRIMARY KEY,
            o_rcpid VARCHAR(50) NOT NULL,
            raw_material VARCHAR(50) NOT NULL,
            color VARCHAR(20) NOT NULL,
            status INT DEFAULT 1,
            create_time DATETIME DEFAULT GETDATE(),
            update_time DATETIME DEFAULT GETDATE()
        )
        PRINT '品种着色剂关联表创建成功'
        END
        ELSE
        BEGIN
        PRINT '品种着色剂关联表已存在'
        END
        """

        ms.ExecNonQuery(create_variety_colorant, "utf8")

        # ========== 4. 配制罐-颜色映射表 ==========
        create_tank_color_mapping = """
        IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[tank_color_mapping]') AND type in (N'U'))
        BEGIN
        CREATE TABLE [dbo].[tank_color_mapping] (
            id INT IDENTITY(1,1) PRIMARY KEY,
            tank_id INT NOT NULL,
            color VARCHAR(20) NOT NULL,
            create_time DATETIME DEFAULT GETDATE(),
            update_time DATETIME DEFAULT GETDATE(),
            UNIQUE(tank_id)
        )
        PRINT '配制罐-颜色映射表创建成功'
        END
        ELSE
        BEGIN
        PRINT '配制罐-颜色映射表已存在'
        END
        """

        ms.ExecNonQuery(create_tank_color_mapping, "utf8")

        # ========== 5. 为rcp_list表添加min_config_weight字段 ==========
        # alter_rcp_list = """
        # IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID(N'[dbo].[rcp_list]') AND name = 'min_config_weight')
        # BEGIN
        # ALTER TABLE rcp_list ADD min_config_weight DECIMAL(10,2) DEFAULT 1500;
        # PRINT 'rcp_list表添加min_config_weight字段成功'
        # END
        # ELSE
        # BEGIN
        # PRINT 'rcp_list表的min_config_weight字段已存在'
        # END
        # """

        # ms.ExecNonQuery(alter_rcp_list, "utf8")

        # ========== 6. 为dvc_jrj_pzsj表添加color列 ==========
        alter_dvc_jrj_pzsj = """
        IF NOT EXISTS (SELECT * FROM sys.columns WHERE object_id = OBJECT_ID(N'[dbo].[dvc_jrj_pzsj]') AND name = 'color')
        BEGIN
        ALTER TABLE dvc_jrj_pzsj ADD color VARCHAR(20);
        PRINT 'dvc_jrj_pzsj表添加color字段成功'
        END
        ELSE
        BEGIN
        PRINT 'dvc_jrj_pzsj表的color字段已存在'
        END
        """

        ms.ExecNonQuery(alter_dvc_jrj_pzsj, "utf8")

        # ========== 7. 创建索引 ==========
        create_indexes = """
        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_variety_raw_material' AND object_id = OBJECT_ID('[dbo].[variety_raw_material]'))
        BEGIN
        CREATE INDEX idx_variety_raw_material ON variety_raw_material(o_rcpid, o_rmname);
        PRINT '索引 idx_variety_raw_material 创建成功'
        END

        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_colorant_raw' AND object_id = OBJECT_ID('[dbo].[colorant]'))
        BEGIN
        CREATE INDEX idx_colorant_raw ON colorant(raw_material);
        PRINT '索引 idx_colorant_raw 创建成功'
        END

        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_variety_colorant' AND object_id = OBJECT_ID('[dbo].[variety_colorant]'))
        BEGIN
        CREATE INDEX idx_variety_colorant ON variety_colorant(o_rcpid);
        PRINT '索引 idx_variety_colorant 创建成功'
        END

        IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'idx_tank_color_mapping' AND object_id = OBJECT_ID('[dbo].[tank_color_mapping]'))
        BEGIN
        CREATE INDEX idx_tank_color_mapping ON tank_color_mapping(tank_id);
        PRINT '索引 idx_tank_color_mapping 创建成功'
        END
        """

        ms.ExecNonQuery(create_indexes, "utf8")

        # ========== 7. 插入管理着色剂权限 ==========
        insert_permission = """
        IF NOT EXISTS (SELECT * FROM permissions WHERE name = 'manage_colorant')
        BEGIN
        INSERT INTO permissions (name, description) VALUES ('manage_colorant', '管理着色剂');
        PRINT '权限 manage_colorant 插入成功'
        END
        ELSE
        BEGIN
        PRINT '权限 manage_colorant 已存在'
        END
        """

        ms.ExecNonQuery(insert_permission, "utf8")

        print("\n========== 数据库初始化完成 ==========")
        print("创建的表:")
        print("  1. variety_raw_material - 品种-原料关系表")
        print("  2. colorant - 着色剂信息表")
        print("  3. variety_colorant - 品种着色剂关联表")
        print("  4. tank_color_mapping - 配制罐-颜色映射表")
        print("\n修改的表:")
        print("  1. dvc_jrj_pzsj - 添加color字段")
        print("\n创建的索引:")
        print("  1. idx_variety_raw_material")
        print("  2. idx_colorant_raw")
        print("  3. idx_variety_colorant")
        print("  4. idx_tank_color_mapping")
        print("\n插入的权限:")
        print("  1. manage_colorant - 管理着色剂")

    except Exception as e:
        print(f"数据库初始化失败: {e}")
        raise

if __name__ == '__main__':
    init_database_tables()
