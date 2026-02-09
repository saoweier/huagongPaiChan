# -*- coding: utf-8 -*-
from unittest import result
from xml.dom.minidom import getDOMImplementation
from flask import Flask, request, jsonify, session
import json
from dbutils.pooled_db import PooledDB
from flask_cors import CORS
import pymysql
# import Data_Config
# import config
# import haoshuyuwendu
import requests
import json
import random
# from modbus_tk import modbus_tcp
# import modbus_tk.defines as cst
from werkzeug.security import generate_password_hash,check_password_hash
from DBconnect import MSSQL
import jrjpc_test
from datetime import datetime, timedelta
from collections import defaultdict
import time
import redis
from apscheduler.schedulers.background import BackgroundScheduler
# import ipset
import os
import secrets

app = Flask(__name__)
app.debug = True
app.secret_key = secrets.token_hex(32)  # 设置一个随机的密钥用于会话加密
app.config['SESSION_TYPE'] = 'filesystem'  # 使用文件系统存储会话
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=1)  # 设置会话过期时间为1天
app.debug = True
CORS(app)  # 允许跨域请求

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Origin, Content-Type, Accept, Authorization'
    return response
 
# 创建权限表
def create_permission_tables():
    try:
        ms = MSSQL("JRJPC")
        # 创建权限表
        create_sql = """
            IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[permissions]') AND type in (N'U'))
            BEGIN
            CREATE TABLE [dbo].[permissions] (
                id INT IDENTITY(1,1) PRIMARY KEY,
                name VARCHAR(50) NOT NULL UNIQUE,
                description VARCHAR(255),
                created_Time datetime DEFAULT getdate()
            )
            END

            IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[user_permissions]') AND type in (N'U'))
            BEGIN
            CREATE TABLE [dbo].[user_permissions] (
                id INT IDENTITY(1,1) PRIMARY KEY,
                user_id INT NOT NULL,
                permission_id INT NOT NULL,
                created_Time datetime DEFAULT getdate(),
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (permission_id) REFERENCES permissions(id),
                CONSTRAINT unique_user_permission UNIQUE (user_id, permission_id)
            )
            END

        """
        ms.ExecNonQuery(create_sql, "utf8")
        
        # 插入基础权限
        base_permissions = [
            ('view_overview', '查看产线总览'),
            ('manage_users', '管理用户'),
            ('view_report_jrjxh', '查看浸润剂消耗报表'),
            ('view_report_lw', '查看炉位数据报表'),
            ('view_report_jrjpx', '查看浸润剂排产报表'),
            ('view_report_jrjconfig', '查看浸润剂配置报表'),
            ('view_report_dvcchange', '查看低位槽更换报表'),
            ('view_report_hbweight', '查看合并配置重量报表'),
            ('edit_all_columns', '编辑所有列'),
            ('edit_some_columns', '编辑部分列')
        ]

        for perm_name, description in base_permissions:
            insert_sql = f"""
                IF NOT EXISTS (SELECT * FROM permissions WHERE name = '{perm_name}')
                BEGIN
                    INSERT INTO permissions (name, description) VALUES ('{perm_name}', '{description}')
                END
            """
            ms.ExecNonQuery(insert_sql, "utf8")
    except Exception as e:
        print("创建权限表失败:", e)

# 检查用户表结构
def check_user_table():
    try:
        ms = MSSQL("JRJPC")
        # 检查users表是否存在
        ms.ExecNonQuery("""
            IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[users]') AND type in (N'U'))
            BEGIN
            CREATE TABLE [dbo].[users] (
                id INT IDENTITY(1,1) PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password_hash VARCHAR(255),
                created_Time datetime DEFAULT getdate()
            )
            END
        """, "utf8")
        
        # 检查admin用户是否存在
        admin_user = ms.ExecQuery("SELECT id, password_hash FROM [dbo].[users] WHERE username = 'admin'", "utf8")
        
        if not admin_user:
            # print("创建admin用户")
            # 创建admin用户，密码为123456
            hashed_password = generate_password_hash('123456')
            admin_id = ms.ExecInsertAndGetId(f"""
                INSERT INTO [dbo].[users] (username, password_hash)
                VALUES ('admin', '{hashed_password}')
            """, "utf8")
            
            # 为admin用户添加所有权限
            permIDS = ms.ExecQuery("SELECT id FROM [dbo].[permissions]", "utf8")
            permission_ids = [row[0] for row in permIDS]
            
            insertSQL = ''
            for perm_id in permission_ids:
                insertSQL += """
                    INSERT INTO [dbo].[user_permissions] (user_id, permission_id)
                    VALUES (%s, %s)
                """, (admin_id, perm_id)
            ms.ExecNonQuery(insertSQL, "utf8")
        else:
            # print("admin用户已存在, ID:", admin_user[0])
            admin_id = admin_user[0][0]
            
            # 检查admin是否有所有权限
            sql = f"""
                SELECT COUNT(*) FROM [dbo].[permissions] p
                LEFT JOIN [dbo].[user_permissions] up ON p.id = up.permission_id AND up.user_id = {admin_id}
                WHERE up.permission_id IS NULL
            """
            missing_perms_count = ms.ExecQuery(sql, "utf8")
            
            if missing_perms_count:
                print(f"admin用户缺少{missing_perms_count}个权限，正在添加...")
                miss_perms = ms.ExecQuery(f"""
                    SELECT p.id FROM [dbo].[permissions] p
                    LEFT JOIN [dbo].[user_permissions] up ON p.id = up.permission_id AND up.user_id = {admin_id}
                    WHERE up.permission_id IS NULL
                """, "utf8")
                missing_perm_ids = [row[0] for row in miss_perms]
                
                for perm_id in missing_perm_ids:
                    ms.ExecNonQuery(f"""
                        INSERT INTO [dbo].[user_permissions] (user_id, permission_id)
                        VALUES ({admin_id}, {perm_id})
                    """, "utf8")
                print("权限添加完成")
            else:
                print("admin用户已拥有所有权限")
            

        print("用户表检查完成")
    except Exception as e:
        print("检查用户表失败:", e)



 
# 登录接口
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    ms = MSSQL("JRJPC")
    username = data.get('username')
    password = data.get('password')
    print(f"username :{username}")
    print(f"password :{password}")
    if not username or not password:
        return jsonify({"success": False, "message": "用户名和密码不能为空"}), 400

    sql = f"SELECT id, password_hash FROM [dbo].[users] WHERE username = '{username}'"
    user = ms.ExecQuery(sql, "utf8")
    
    if not user:
        return jsonify({"success": False, "message": "用户不存在"}), 404

    user_id, password_hash = user[0]
    
    # 验证密码
    if password_hash and not check_password_hash(password_hash, password):
        # if password != '123456': # 允许使用默认密码123456
        return jsonify({"success": False, "message": "密码错误"}), 401
    
    # 获取用户权限
    permission_sql = f"""
    SELECT p.name 
    FROM [dbo].[permissions] p 
    JOIN [dbo].[user_permissions] up ON p.id = up.permission_id 
    WHERE up.user_id = {user_id}
    """
    permissions = ms.ExecQuery(permission_sql, "utf8")
    user_permissions = [perm[0] for perm in permissions]    
    
    # 生成会话ID
    session_id = secrets.token_hex(16)
    
    # 存储用户信息到会话
    session[session_id] = {
        'user_id': user_id,
        'username': username,
        'permissions': user_permissions
    }
    
    # 返回给前端
    return jsonify({
        "success": True, 
        "session_id": session_id,
        "user": {
            "id": user_id, 
            "username": username, 
            "permissions": user_permissions
        }
    }), 200

# 验证会话接口
@app.route('/api/verify-session', methods=['POST'])
def verify_session():
    data = request.get_json()
    session_id = data.get('session_id')
    
    if not session_id or session_id not in session:
        return jsonify({"success": False, "message": "无效的会话"}), 401
        
    user_data = session[session_id]
    return jsonify({
        "success": True,
        "user": user_data
    }), 200

# 登出接口
@app.route('/api/logout', methods=['POST'])
def logout():
    data = request.get_json()
    session_id = data.get('session_id')
    
    if session_id and session_id in session:
        session.pop(session_id)
        
    return jsonify({"success": True, "message": "登出成功"}), 200

# 创建重置密码接口
@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    ms = MSSQL("JRJPC")
    data = request.get_json()
    # print(data)
    username = data.get('username')
    new_password = data.get('newPassword')
    # print(username)
    # print(new_password)
    if not username or not new_password:
        return jsonify({"success": False, "message": "用户名和新密码不能为空"}), 400

    sql = f"SELECT id FROM [dbo].[users] WHERE username = '{username}'"
    user = ms.ExecQuery(sql, "utf8")
    
    if not user:
        return jsonify({"success": False, "message": "用户不存在"}), 404
    
    user_id = user[0][0]

    # 更新密码为新密码，假设我们使用的是hash来存储密码
    new_password_hash = generate_password_hash(new_password)  
    try:  
        update_sql = f"""
            UPDATE [dbo].[users] SET password_hash = '{new_password_hash}' WHERE id = {user_id}
        """
        ms.ExecNonQuery(update_sql, "utf8")
        return jsonify({"success": True, "message": "密码重置成功"}), 200
    except Exception as e:
        print(f"密码重置失败: {e}")
        return jsonify({"success": False, "message": "密码重置失败"}), 500


# 获取用户列表的 API
@app.route('/api/users', methods=['GET'])
def get_users():
    ms = MSSQL("JRJPC")
    sql = "SELECT id, username FROM [dbo].[users]"
    users = ms.ExecQuery(sql, "utf8")
    # print(users) # ((1, 'admin'), (2, 'user1'))
    user_list = []
    for user in users:
        user_id = user[0]
        permission_sql = f"""
        SELECT p.name 
        FROM [dbo].[permissions] p 
        JOIN [dbo].[user_permissions] up ON p.id = up.permission_id 
        WHERE up.user_id = {user_id}
        """
        permissions = ms.ExecQuery(permission_sql, "utf8") 
        # print(permissions)
        user_permissions = [perm[0] for perm in permissions]
        
        user_list.append({
            "id": user_id,
            "username": user[1],
            "permissions": user_permissions
        })
    
    return jsonify({"users": user_list}), 200


# 修改用户权限的 API
@app.route('/api/users/<int:user_id>/permissions', methods=['POST'])
def update_permissions(user_id):
    ms = MSSQL("JRJPC")
    data = request.get_json()
    permissions = data.get('permissions', [])

    # 删除用户的现有权限
    ms.ExecNonQuery(f"DELETE FROM [dbo].[user_permissions] WHERE user_id = {user_id}", "utf8")
    try:
        # 插入新的权限
        for perm_name in permissions:
            # 检查权限是否存在
            perm_result = ms.ExecQuery(f"SELECT id,name FROM [dbo].[permissions] WHERE name = '{perm_name}'", "utf8")
            
            if perm_result:
                # 权限存在，直接使用
                perm_id = perm_result[0][0]
            else:
                # 权限不存在，先创建
                perm_id = ms.ExecInsertAndGetId(f"INSERT INTO [dbo].[permissions] (name) VALUES ('{perm_name}') ", "utf8")
            
            # 插入用户权限关联
            ms.ExecNonQuery(f"INSERT INTO [dbo].[user_permissions] (user_id, permission_id) VALUES ({user_id}, {perm_id})", "utf8")
    except Exception as e:
        print("Error: 更新权限失败", e)
        return jsonify({"success": False, "error": str(e)}), 500

    return jsonify({"success": True}), 200


# 修改用户密码的 API
@app.route('/api/users/<int:user_id>/password', methods=['POST'])
def update_password(user_id):
    ms = MSSQL("JRJPC")
    data = request.get_json()
    new_password = data.get('password')

    if not new_password:
        return jsonify({"success": False, "message": "密码不能为空"}), 400

    hashed_password = generate_password_hash(new_password)
    
    update_sql = f"UPDATE [dbo].[users] SET password_hash = '{hashed_password}' WHERE id = {user_id}"
    try:
        ms.ExecNonQuery(update_sql, "utf8")
    except Exception as e:
        print("Error: 密码修改失败\n", e)
        return jsonify({"success": False, "error": str(e)}), 500

    return jsonify({"success": True}), 200


#  创建用户接口
@app.route('/api/users', methods=['POST'])
def create_user():
    ms = MSSQL("JRJPC")
    data = request.get_json()
    username = data.get('username')
    password = data.get('password') or '123456'
    permissions = data.get('permissions', [])

    if not username:
        return jsonify({"success": False, "message": "用户名不能为空"}), 400

    # 检查用户名是否存在
    existing_user = ms.ExecQuery(f"SELECT id FROM [dbo].[users] WHERE username = '{username}'", "utf8")
    if existing_user:
        return jsonify({"success": False, "message": "用户名已存在"}), 409

    hashed_password = generate_password_hash(password)
    
    # 确保用户至少拥有基本权限
    basic_permissions = ['view_main']
    for perm in basic_permissions:
        if perm not in permissions:
            permissions.append(perm)
    
    try:
        # 插入新用户
        insert_user_sql = f"INSERT INTO [dbo].[users] (username, password_hash) VALUES ('{username}', '{hashed_password}')"
        user_id = ms.ExecInsertAndGetId(insert_user_sql, "utf8")
        
        print(f"创建用户 {username} (ID: {user_id}) 成功")

        # 插入用户权限
        for perm_name in permissions:
            try:
                # 检查权限是否存在
                perm_sql = f"SELECT id FROM [dbo].[permissions] WHERE name = '{perm_name}'"
                perm_result = ms.ExecQuery(perm_sql, "utf8")
                
                if perm_result:
                    perm_id = perm_result[0][0]
                    insert_permission_sql = f"INSERT INTO [dbo].[user_permissions] (user_id, permission_id) VALUES ({user_id}, {perm_id})"
                    ms.ExecNonQuery(insert_permission_sql, "utf8")
                    print(f"  为用户 {username} 添加权限: {perm_name}")
                else:
                    # 权限不存在，创建新权限
                    create_perm_sql = f"INSERT INTO [dbo].[permissions] (name, description) VALUES ('{perm_name}', '用户自定义权限')"
                    perm_id = ms.ExecInsertAndGetId(create_perm_sql, "utf8")
                    
                    # 添加新创建的权限
                    insert_permission_sql = f"INSERT INTO [dbo].[user_permissions] (user_id, permission_id) VALUES ({user_id}, {perm_id})"
                    ms.ExecNonQuery(insert_permission_sql, "utf8")
                    print(f"  为用户 {username} 创建并添加新权限: {perm_name}")
            except Exception as e:
                print(f"  添加权限 {perm_name} 时出错: {e}")

    except Exception as e:
        print(f"创建用户错误: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

    return jsonify({"success": True, "message": "用户创建成功"}), 201

#  查询储罐更换记录
@app.route('/api/query-dvc-change', methods=['POST'])
def query_dvc_change():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d')
    date = date.strftime('%Y-%m-%d')

    ms = MSSQL("JRJPC")
    sql = f'''
        select 
            *
        from 
            [dbo].[dvc_change]
        where 
            date = '{date}' 
    '''
    
    res = ms.ExecQuery(sql,"utf8")
    result = [{'ID':r[0],'date':r[1],'source_dvc':r[2],'target_dvc':r[3],'jrj_name':r[4],'jrj_line':r[5],'changeTime':r[6].strftime('%Y-%m-%d %H:%M:%S')} for r in res]
    return jsonify({'success':200,'data':result})

#  更新储罐更换记录
@app.route('/api/update-dvc-change', methods=['POST'])
def update_dvc_change():
    data = request.get_json()
    row = data['row']
    
    ms = MSSQL("JRJPC")
    if (row['ID']):
        sql = f'''
            update 
                [dbo].[dvc_change]
            set 
                source_dvc = '{row['source_dvc']}',
                target_dvc = '{row['target_dvc']}',
                jrj_name = '{row['jrj_name']}',
                line = '{row['jrj_line']}',
                changeTime = '{row['changeTime']}',
                updateUser = '{row['username']}',
                updateTime = getdate()
            where 
                ID = '{row['ID']}'
        '''
    else:
        sql = f'''insert into 
                    [dbo].[dvc_change] (source_dvc, date, target_dvc, jrj_name, line, changeTime, updateUser, updateTime)
                Values
                    ('{row['source_dvc']}', '{row['date']}', '{row['target_dvc']}', '{row['jrj_name']}', '{row['jrj_line']}', '{row['changeTime']}', '{row['username']}',getdate())
            '''
    # print(sql)
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  删除储罐更换记录
@app.route('/api/delete-dvc-change', methods=['POST'])
def delete_dvc_change():
    data = request.get_json()
    row = data['row']
    
    ms = MSSQL("JRJPC")
    sql = f'''
        delete from 
            [dbo].[dvc_change]
        where 
            ID = {row['ID']}

        update
            [dbo].[dvc_change_history]
        set
            username = '{row['username']}'
        where
            ID = {row['ID']} and operationType = 'DELETE'
    '''
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  查询尚未完成加料的储槽
@app.route('/api/get-dvc', methods=['POST'])
def get_dvc():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date = date.strftime('%Y-%m-%d')
    line = data['line']

    ms = MSSQL("JRJPC")
    sql = f'''
        select 
            ID, t1.date, t1.dvc, t1.dvc_name, feed_weight_day, feed_weight_night, balance_weight_night, used_weight_day, used_weight_night, used_weight,
            lw_yestday, lw_today, pzxs, suggest_weight, suggest_config_weight, lw_change, ls_weight, xhsd, beizhu, cx, hg_confirmed,
            isnull(t2.JiaoLiao_Weight,0) completedFeedWeight,(suggest_config_weight-isnull(t2.JiaoLiao_Weight,0)) remainingFeedWeight,xxh_number,isNew,changeLwTime
        from [dbo].[dvc_jrj_xh_day] t1
        left join (
            select 
                temp1.date,
                case when temp1.xishi_id is null then temp1.dvc else temp2.dvc end dvc,
                case when temp1.xishi_id is null then temp1.jrj_name else temp2.dvc_name end dvc_name,
                case when temp1.xishi_id is null then temp1.JiaoLiao_Weight else temp2.dvc_weight end JiaoLiao_Weight
                --*
            from
                (select t1.*,xishi_id from [dbo].[jrj_px] t1 left join (select * from [dbo].[hb_data] where date = '{data['date']}')t2 
                on t1.dvc = t2.dvc where status = 1 and t1.date = '{data['date']}') temp1
            left join
            (select * from [dbo].[hebing_weight] where date = '{data['date']}') temp2 on temp1.xishi_id = temp2.xishi_id
        ) t2
        on t1.dvc = t2.dvc and t1.dvc_name = t2.dvc_name
        where t1.date = '{date}'
        and cx = {line}
        and ((suggest_config_weight-isnull(t2.JiaoLiao_Weight,0)) >0 or suggest_config_weight = 0 or len(t1.dvc_name) = 0)

    '''
    # print(sql)
    res = ms.ExecQuery(sql,"utf8")
    result = [{'ID':r[0],'date':r[1],'dvc':r[2],'dvc_name':r[3],'feed_weight_day':r[4],'feed_weight_night':r[5],'balance_weight_night':r[6],
        'used_weight_day':r[7],'used_weight_night':r[8],'used_weight':r[9],'lw_yestday':r[10],'lw_today':r[11],'pzxs':r[12],'suggest_weight':r[13],
        'suggest_config_weight':r[14],'lw_change':r[15],'ls_weight':r[16],'xhsd':r[17],'beizhu':r[18],'cx':r[19],'hg_confirmed':r[20],
        'completedFeedWeight':r[21],'remainingFeedWeight':r[22],'xxh_number':r[23],'isNew':r[24],'changeLwTime':r[25],} for r in res]
    return jsonify({'success':200,'data':result})

#  查询临时修改炉位数据
@app.route('/api/get-interim-data', methods=['POST'])
def get_interim_data():
    data = request.get_json()
    gongduan = data['gongduan']

    ms = MSSQL("JRJPC")
    if gongduan == 'ls':
        sql = f'''
            select * from [dbo].[lw_interim_change] where date = '{data['date']}' and cx = '{data['line']}'
        '''
    elif gongduan == 'hg':
        sql = f'''
            select * from [dbo].[lw_interim_change] where date = '{data['date']}' and status = 0
        '''
    
    res = ms.ExecQuery(sql,"utf8")
    result = [{'ID':r[0],'date':r[1],'cx':r[2],'dvc':r[3],'dvc_name':r[4],'lw_yestday':r[5],'lw_change':r[6],
        'lw_today':r[7],'suggest_weight':r[8],'ls_weight':r[9],'completed_weight':r[10],'beizhu':r[11],'status':r[12],
        'suggest_config_weight':r[16],'xxh_number':r[17],'isNew':r[18],'changeLwTime':r[19],'xhsd':r[20],
        'balance_weight_tomorrow':r[21],'available_time_tomorrow':r[22],'used_weight_night':r[23],} for r in res]
    return jsonify({'success':200,'data':result})

#  更新临时炉位状态
@app.route('/api/update-lwchange-status', methods=['POST'])
def update_lwchange_status():
    data = request.get_json()
    change_data = data['changeData']
    date1 = data['date']
    date2 = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date2 = date2.strftime('%Y-%m-%d')

    updateSql = ''   
    ms = MSSQL("JRJPC")


    if change_data:
        sql = f'''
        select 
            t1.ID,t1.date,t1.cx,t1.dvc,t1.dvc_name,lw_after as lw_today,(t1.lw_change+t2.lw_change) as lw_change,
            t2.suggest_weight,t2.ls_weight,
            case when len(replace(t1.beizhu,' ','')) = 0 then t2.beizhu else concat(t1.beizhu,';',t2.beizhu) end beizhu,
            case when (t1.lw_yestday=0 or t1.used_weight_night=0) then 0 else 
                case when t2.lw_after=0 then round(balance_weight_night/(t1.used_weight_night/12/t1.lw_yestday),2) else round(balance_weight_night/(t1.used_weight_night/12/t1.lw_yestday*t2.lw_after),2) end
            end available_time ,
            (t1.xxh_number+t2.xxh_change) as xxh_change,
            t2.xhsd,
            t2.balance_weight_tomorrow,
            t2.available_time_tomorrow
        from [dbo].[dvc_jrj_xh_day] t1
        left join(
        select * from [dbo].[lw_interim_change] where date = '{date1}' and status = 0) t2 on t1.dvc = t2.dvc and t1.dvc_name = t2.dvc_name
        where t1.date = '{date2}'
        and t2.dvc is not null
        '''
        # print(sql)
        res = ms.ExecQuery(sql,"utf8")
        # print(res)
        for (iID,date,cx,dvc,dvc_name,lw_today,lw_change,suggest_weight,ls_weight,beizhu,available_time,xxh_change,xhsd,balance_weight_tomorrow,available_time_tomorrow) in res:
            updateSql += f'''
            update 
                [dbo].[dvc_jrj_xh_day]
            set
                lw_today = '{lw_today}',
                lw_change = '{lw_change}',
                suggest_weight = '{suggest_weight}',
                ls_weight = '{ls_weight}',
                suggest_config_weight = '{ls_weight}',
                beizhu = '{beizhu}',
                available_time = '{available_time}',
                xxh_number = '{xxh_change}',
                xhsd = '{xhsd}',
                balance_weight_tomorrow = '{balance_weight_tomorrow}',
                available_time_tomorrow = '{available_time_tomorrow}',
                updateUser = '{data['localUsername']}'
            where ID = {iID}
            '''
        

        for row in change_data:
            if (row['ID']):
                updateSql += f'''
                update 
                    [dbo].[lw_interim_change]
                set 
                    status = 1
                where 
                    ID = '{row['ID']}'
                '''
        
        # print(updateSql)
        ms.ExecNonQuery(updateSql,"utf8")

    
    return jsonify({'success':200})


#  更新临时炉位增减数据
@app.route('/api/update-lw-change', methods=['POST'])
def update_lw_change():
    data = request.get_json()
    change_data = data['row']
    updateSql = ''
    insertSql = ''
    deleteSql = ''
    
    ms = MSSQL("JRJPC")
    if change_data:
        for row in change_data:
            # print(row)
            if (row['ID']):
                updateSql += f'''
                update 
                    [dbo].[lw_interim_change]
                set 
                    dvc = ISNULL('{row['dvc']}',''),
                    dvc_name = ISNULL('{row['dvc_name']}',''),
                    lw_before = ISNULL('{row['lw_yestday']}',0),
                    lw_change = ISNULL('{row['lw_change']}',0),
                    lw_after = ISNULL('{row['lw_today']}',0),
                    suggest_weight = ISNULL('{row['suggest_weight']}',0),
                    ls_weight = ISNULL('{row['ls_weight']}',0),
                    completed_weight = ISNULL('{row['completed_weight']}',0),
                    updateTime = getdate(),
                    username = ISNULL('{row['username']}',''),
                    beizhu = ISNULL('{row['beizhu']}',''),
                    xxh_change = ISNULL('{row['xxh_number']}',0),
                    isNew = ISNULL('{row['isNew']}',0),
                    changeLwTime = ISNULL('{row['changeLwTime']}',''),
                    before_weight = ISNULL('{row['suggest_config_weight']}',0),
                    xhsd = ISNULL('{row['xhsd']}',0),
                    balance_weight_tomorrow = ISNULL('{row['balance_weight_tomorrow']}',0),
                    available_time_tomorrow = ISNULL('{row['available_time_tomorrow']}',0),
                    used_weight_night = '{row['used_weight_night']}'
                where 
                    ID = '{row['ID']}'
                '''
            else:
                insertSql += f'''
                insert into [dbo].[lw_interim_change]
                    (date, cx, dvc, dvc_name, lw_before, lw_change, lw_after, suggest_weight, ls_weight, completed_weight, beizhu, status, createTime, 
                    updateTime, username,before_weight, xxh_change, isNew,changeLwTime,xhsd,balance_weight_tomorrow,available_time_tomorrow,used_weight_night)
                Values
                    ('{row['date']}','{row['cx']}','{row['dvc']}','{row['dvc_name']}','{row['lw_yestday']}','{row['lw_change']}','{row['lw_today']}','{row['suggest_weight']}',
                    '{row['ls_weight']}','{row['completed_weight']}','{row['beizhu']}',0,getdate(),getdate(),'{row['username']}','{row['suggest_config_weight']}',
                    '{row['xxh_number']}','{row['isNew']}','{row['changeLwTime']}','{row['xhsd']}','{row['balance_weight_tomorrow']}','{row['available_time_tomorrow']}',
                    '{row['used_weight_night']}')
                '''
        
        # print(updateSql,insertSql)
        if (updateSql != '' and insertSql != ''):
            ms.ExecNonQuery(updateSql,"utf8")
            ms.ExecNonQuery(insertSql,"utf8")
        elif updateSql:
            ms.ExecNonQuery(updateSql,"utf8")
        elif insertSql:
            ms.ExecNonQuery(insertSql,"utf8")

    if data['deletedID']:
        for deletedID in data['deletedID']:
            deleteSql += f'''
                delete from [dbo].[lw_interim_change] where ID = {deletedID[0]}
            '''
        # print(deleteSql)
        ms.ExecNonQuery(deleteSql,"utf8")

    
    return jsonify({'success':200})

#  查询询炉位数据
@app.route('/api/query-lw-data', methods=['POST'])
def query_lw_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date = date.strftime('%Y-%m-%d')
    line = data['line']

    date1 = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=2)
    date1 = date1.strftime('%Y-%m-%d')

    ms = MSSQL("JRJPC")
    sql = f'''
        select t1.*,t2.suggest_config_weight as yest_weight
        from
            (select 
                *,round(case when used_weight_night/12 = 0 then 0 else balance_weight_night/(used_weight_night/12) end,2) today_finish_time
            from 
                [dbo].[dvc_jrj_xh_day]
            where 
                date = '{date}' 
                and cx = {line}) t1
        left join
            (select dvc,dvc_name,suggest_config_weight from [dbo].[dvc_jrj_xh_day] where date = '{date1}' and cx = {line}) t2
        on
            t1.dvc = t2.dvc and t1.dvc_name = t2.dvc_name
        order by dvc
    '''

    res = ms.ExecQuery(sql,"utf8")
    result = [{'ID':r[0],'date':r[1],'cx':r[2],'dvc':r[3],'dvc_name':r[4],'starting_weight_day':r[5],'feed_weight_day':r[6],'balance_weight_day':r[7],'used_weight_day':r[8],
    'starting_weight_night':r[9],'feed_weight_night':r[10],'balance_weight_night':r[11],'used_weight_night':r[12],'lw_yestday':r[13],'lw_today':r[14],'pzxs':r[15],
    'used_weight':r[16],'suggest_weight':r[17],'suggest_config_weight':r[18],'available_time':r[19],'lw_change':r[22],'ls_weight':r[23],'xhsd':r[24],
    'balance_weight_tomorrow':r[25],'available_time_tomorrow':r[26],'beizhu':r[27],'hg_confirmed':r[28],'ls_confirmed':r[29],'xxh_number':r[30],
    'isNew':r[31],'changeLwTime':r[32],'createTime':r[33],'updateTime':r[21],'today_finish_time':r[34],'yest_weight':r[35]} for r in res]
    return jsonify({'success':200,'data':result})

#  更新炉位数据
@app.route('/api/update-lw-data', methods=['POST'])
def update_lw_data():
    data = request.get_json()
    # print(data)
    row = data['row'][0]
    # print(row)
    
    
    ms = MSSQL("JRJPC")
    if (row['ID']):
        sql = f'''
        update 
            [dbo].[dvc_jrj_xh_day]
        set 
            dvc_name = ISNULL('{row['dvc_name']}',''),
            lw_today = ISNULL('{row['lw_today']}',0),
            suggest_weight = ISNULL('{row['suggest_weight']}',0),
            pzxs = (select top 1 pzxs from  [dbo].[dvc_jrj_pzsj] where sname = '{row['dvc_name']}'),
            lw_change = ISNULL('{row['lw_change']}',0),
            ls_weight = ISNULL('{row['ls_weight']}',0),
            suggest_config_weight = ISNULL('{row['ls_weight']}',0),
            updateUser = ISNULL('{row['username']}',''),
            updateTime = getdate(),
            xhsd = ISNULL('{row['xhsd']}',''),
            beizhu = ISNULL('{row['beizhu']}',''),
            xxh_number = ISNULL('{row['xxh_number']}',0),
            isNew = ISNULL('{row['isNew']}',0),
            changeLwTime = ISNULL('{row['changeLwTime']}',''),
            balance_weight_tomorrow = ISNULL('{row['balance_weight_tomorrow']}',''),
            available_time_tomorrow = ISNULL('{row['available_time_tomorrow']}','')
        where 
            ID = '{row['ID']}'
        '''
        
    # print(sql)
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  删除浸润剂配置数据
@app.route('/api/delete-lw-data', methods=['POST'])
def delete_lw_data():
    data = request.get_json()
    row = data['row']
    
    ms = MSSQL("JRJPC")
    sql = f'''
        delete from 
            [dbo].[jrjpx_lslw]
        where 
            ID = {row['ID']}

        update
            [dbo].[jrjpx_lslw_history]
        set
            username = '{row['username']}'
        where
            ID = {row['ID']} and operationType = 'DELETE'
    '''
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  查询浸润剂余量和消耗
@app.route('/api/query-jrjxh-data', methods=['POST'])
def query_jrjxh_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date = date.strftime('%Y-%m-%d')
    line = data['line']

    ms = MSSQL("JRJPC")
    sql = f'''
        SELECT * FROM [dbo].[dvc_jrj_xh_day] where date = '{date}' and cx = '{line}' order by dvc
        
    '''
    
    res = ms.ExecQuery(sql,"utf8")
    result = [{'ID':r[0],'date':r[1],'cx':r[2],'dvc':r[3],'dvc_name':r[4],'starting_weight_day':r[5],'feed_weight_day':r[6],
    'balance_weight_day':r[7],'used_weight_day':r[8],'starting_weight_night':r[9],'feed_weight_night':r[10],
    'balance_weight_night':r[11],'used_weight_night':r[12],'lw_yestday':r[13],'lw_today':r[14],'pzxs':r[15],
    'used_weight':r[16],'suggest_weight':r[17],'suggest_config_weight':r[18],'available_time':r[19],'lw_change':r[22],'ls_weight':r[23],'xhsd':r[24],
    'balance_weight_tomorrow':r[25],'available_time_tomorrow':r[26],'beizhu':r[27],'hg_confirmed':r[28],'ls_confirmed':r[29],'xxh_number':r[30],
    'isNew':r[31],'changeLwTime':r[32],} for r in res]


    return jsonify({'success':200,'data':result})

#  更新浸润剂数据
@app.route('/api/update-jrjxh-data', methods=['POST'])
def update_jrjxh_data():
    data = request.get_json()
    row = data['row']
    # print(row)
    for key, value in row.items():
        if row[key] == None:
            row[key] = ''
            
    
    
    ms = MSSQL("JRJPC")
    sql = f'''
        update 
            [dbo].[dvc_jrj_xh_day]
        set 
            dvc_name = ISNULL('{row['dvc_name']}',''),
            starting_weight_day = ISNULL('{row['starting_weight_day']}',0),
            feed_weight_day = ISNULL('{row['feed_weight_day']}',0),
            balance_weight_day = ISNULL('{row['balance_weight_day']}',0),
            used_weight_day = ISNULL('{row['used_weight_day']}',0),
            starting_weight_night = ISNULL('{row['starting_weight_night']}',0),
            feed_weight_night = ISNULL('{row['feed_weight_night']}',0),
            balance_weight_night = ISNULL('{row['balance_weight_night']}',0),
            used_weight_night = ISNULL('{row['used_weight_night']}',0),
            lw_yestday = ISNULL('{row['lw_yestday']}',0),
            lw_today = ISNULL('{row['lw_today']}',0),
            ls_weight = ISNULL('{row['ls_weight']}',0),
            pzxs = ISNULL('{row['pzxs']}',0),
            used_weight = ISNULL('{row['used_weight']}',0),
            suggest_weight = ISNULL('{row['suggest_weight']}',0),
            suggest_config_weight = ISNULL('{row['suggest_config_weight']}',0),
            available_time = ISNULL('{row['available_time']}','0'),
            updateUser = ISNULL('{row['username']}',''),
            updateTime = getdate(),
            xhsd = ISNULL('{row['xhsd']}',0),
            balance_weight_tomorrow = ISNULL('{row['balance_weight_tomorrow']}',0),
            available_time_tomorrow = ISNULL('{row['available_time_tomorrow']}',0),
            beizhu = ISNULL('{row['beizhu']}','')
        where 
            ID = '{row['ID']}'
    '''
    # print(sql)
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  消耗数据确认
@app.route('/api/check-data', methods=['POST'])
def check_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date = date.strftime('%Y-%m-%d')
    line = data['line']
    
    ms = MSSQL("JRJPC")
    sql = f'''
        update 
            [dbo].[dvc_jrj_xh_day]
        set 
            hg_confirmed = 1
        where 
            date = '{date}'
            and cx = '{line}'
    '''
    # print(sql)
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  拉丝炉位数据确认
@app.route('/api/check-lw-data', methods=['POST'])
def check_lw_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date = date.strftime('%Y-%m-%d')
    line = data['line']
    
    ms = MSSQL("JRJPC")
    sql = f'''
        update 
            [dbo].[dvc_jrj_xh_day]
        set 
            ls_confirmed = 1
        where 
            date = '{date}'
            and cx = '{line}'
    '''
    # print(sql)
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  查询该浸润剂是否已经完成加料
@app.route('/api/query-linestatus', methods=['POST'])
def query_linestatus():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d')
    date = date.strftime('%Y-%m-%d')
    row = data['checkRow']

    ms = MSSQL("JRJPC")
    sql = f'''
        SELECT status FROM [dbo].[jrj_px] where date = '{date}' and dvc = '{row['dvc']}'
    '''
    
    res = ms.ExecQuery(sql,"utf8")
    for r in res:
        if r[0] == True:
            return jsonify({'success':200,'flag':False})
        else:
            continue
    # result = [{'ID':r[0],'date':r[1],'cx':r[2],'dvc':r[3],'dvc_name':r[4],'starting_weight_day':r[5],'feed_weight_day':r[6],
    # 'balance_weight_day':r[7],'used_weight_day':r[8],'starting_weight_night':r[9],'feed_weight_night':r[10],
    # 'balance_weight_night':r[11],'used_weight_night':r[12],'lw_yestday':r[13],'lw_today':r[14],'pzxs':r[15],
    # 'suggest_config_weight':r[16],'available_time':r[17],} for r in res]
    return jsonify({'success':200,'flag':True})

#生成排产数据
@app.route('/api/get_pc_data', methods=['POST'])
def get_pc_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d')
    date = date.strftime('%Y-%m-%d')

    ms = MSSQL("JRJPC")
    selectSql = f"""
        SELECT * FROM [dbo].[jrj_px] where date = '{date}'
    """
    res = ms.ExecQuery(selectSql,"utf8")
    try:
        if res:
            deleteSql = f"""
                delete from [dbo].[jrj_px] where date = '{date}' and Status = 0
            """
            ms.ExecNonQuery(deleteSql,"utf8")
            jrjpc_test.main(date)
            return jsonify({'success':200})
        else:
            jrjpc_test.main(date)
            return jsonify({'success':200})
    except Exception as e:
        return jsonify({'error':500,'error_info':e})

#  查询浸润剂余量和消耗
@app.route('/api/query-peizhi-data', methods=['POST'])
def query_peizhi_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d') - timedelta(days=1)
    date = date.strftime('%Y-%m-%d')

    ms = MSSQL("JRJPC")
    sql = f'''
        select * from
            (select * ,
            COUNT(*) OVER (PARTITION BY LEFT(dvc_name, CHARINDEX('(', dvc_name + '(') - 1)) AS cnt
            from [dbo].[dvc_jrj_xh_day]
        where 
            date = '{date}'
            --and len(dvc_name) > 0
        ) t1
        --where cnt >= 1
        order by dvc
    '''
    
    res = ms.ExecQuery(sql,"utf8")
    result = [{'ID':r[0],'date':r[1],'cx':r[2],'dvc':r[3],'dvc_name':r[4],'starting_weight_day':r[5],'feed_weight_day':r[6],
    'balance_weight_day':r[7],'used_weight_day':r[8],'starting_weight_night':r[9],'feed_weight_night':r[10],
    'balance_weight_night':r[11],'used_weight_night':r[12],'lw_yestday':r[13],'lw_today':r[14],'pzxs':r[15],
    'used_weight':r[16],'suggest_weight':r[17],'suggest_config_weight':r[18],'available_time':r[19],'xhsd':r[24],} for r in res]
    return jsonify({'success':200,'data':result})
    
#  查询合并后重量数据
@app.route('/api/query-new-hebing-weight', methods=['POST'])
def query_new_hebing_weight():
    data = request.get_json()
    date = data['date']
    hebing_data = data['hebingData']
    if len(hebing_data) > 0 :
        xishi_id = hebing_data[0]['xishi_ID']
    
        ms = MSSQL("JRJPC")
        sql = f'''
            SELECT * FROM [dbo].[hb_data] where xishi_id = '{xishi_id}' and date = '{date}'
        '''
        # print(sql)
        
        res = ms.ExecQuery(sql,"utf8")
        # print(res)
        if res:
            result = [{'ID':r[0],'xishi_id':r[1],'date':r[2],'dvc':r[3],'dvc_name':r[4],'dvc_weight':r[5],'available_time':r[6]} for r in res]
            return jsonify({'success':200,'data':result})    
        else:
            return jsonify({'success':200,'data':None})   
    else:
        return jsonify({'success':200,'data':None})   

#  查询合并重量数据
@app.route('/api/query-hebing-weight', methods=['POST'])
def query_hebing_weight():
    data = request.get_json()
    date = data['date']
    dvc = data['dvc']

    ms = MSSQL("JRJPC")
    sql = f'''
        SELECT * FROM [dbo].[hebing_weight] where xishi_id in 
        (select distinct xishi_id from hebing_weight where date = '{date}' AND '{dvc}' IN (dvc))
    '''
    # print(sql)
    
    res = ms.ExecQuery(sql,"utf8")
    # print(res)
    if res:
        result = [{'ID':r[0],'xishi_ID':r[1],'dvc':r[2],'dvc_name':r[3],'dvc_weight':r[4],'date':r[5],'available_time':r[6]} for r in res]
        return jsonify({'success':200,'data':result})    
    else:
        return jsonify({'success':200,'data':None})    

#  更新浸润剂合并配置数据
@app.route('/api/update-hebing-data', methods=['POST'])
def update_hebing_data():
    ms = MSSQL("JRJPC")
    data = request.get_json()
    deletedIDs = data['deletedID']
    date = data['date'].replace("-","")
    deleteSql = ''
    updateSql = ''
    insertSql = ''

    if data['row']:
        # print(data['row'])
        # 检查是否所有 xishi_ID 都为空
        all_xishi_id_empty = all(item['xishi_ID'] == '' for item in data['row'])
        if all_xishi_id_empty:
            selectSql = f'''
                select distinct top 1 xishi_id from [dbo].[hebing_weight] where left(xishi_id,8) = '{date}' order by xishi_id desc
            '''
            res = ms.ExecQuery(selectSql,"utf8")
            if res:
                number = str(res[0][0])[-3:]
                number = str(int(number) + 1).zfill(3)
                xishi_id = date + '_' + number
            else:
                xishi_id = date + '_001'
        else:
            xishi_id = next(item['xishi_ID'] for item in data['row'] if item['xishi_ID'] != '')

        for row in data['row']:
            if (row['ID']):
                updateSql += f'''
                    update 
                        [dbo].[hebing_weight]
                    set 
                        xishi_id = '{xishi_id}',
                        dvc = '{row['dvc']}',
                        dvc_name = '{row['dvc_name']}',
                        dvc_weight = {row['dvc_weight']},
                        available_time = '{row['available_time']}'
                    where 
                        ID = {row['ID']}
                '''
            else:
                insertSql += f'''
                    insert into [dbo].[hebing_weight]
                        (xishi_id, date, dvc, dvc_name, dvc_weight, available_time)
                    values
                        ('{xishi_id}', '{row['date']}', '{row['dvc']}', '{row['dvc_name']}', '{row['dvc_weight']}', '{row['available_time']}')
                '''
            # print(sql)
        
        if (updateSql != '' and insertSql != ''):
            ms.ExecNonQuery(updateSql,"utf8")
            ms.ExecNonQuery(insertSql,"utf8")
        elif updateSql:
            ms.ExecNonQuery(updateSql,"utf8")
        elif insertSql:
            ms.ExecNonQuery(insertSql,"utf8")

    
    if deletedIDs:
        for deletedID in deletedIDs:
            deleteSql += f'''
                delete from [dbo].[hebing_weight] where ID = {deletedID[0]}
            '''
        ms.ExecNonQuery(deleteSql,"utf8")
    
    if data['del_xishi_id']:
        for del_xishi_id in data['del_xishi_id']:
            deleteSql += f'''
                delete from [dbo].[hb_data] where xishi_id = '{del_xishi_id[0]}'
            '''
        ms.ExecNonQuery(deleteSql,"utf8")

    if data['new_hebing_data']:
        for newData in data['new_hebing_data']:
            if newData['ID']:
                sql = f'''
                    update 
                        [dbo].[hb_data] 
                    set
                        date = '{newData['date']}',
                        xishi_id = '{xishi_id}',
                        dvc = '{newData['dvc']}',
                        dvc_name = '{newData['dvc_name']}',
                        dvc_weight = '{newData['dvc_weight']}',
                        available_time = '{newData['available_time']}'
                    where
                        ID = '{newData['ID']}'
                '''
            else:
                sql = f'''
                    insert into [dbo].[hb_data] 
                        (date,xishi_id,dvc,dvc_name,dvc_weight,available_time) 
                    values 
                        ('{newData['date']}', '{xishi_id}', '{newData['dvc']}', '{newData['dvc_name']}', '{newData['dvc_weight']}', '{newData['available_time']}')
                '''
        ms.ExecNonQuery(sql,"utf8")

    
    
    return jsonify({'success':200})

#  查询化工拉丝确认人
@app.route('/api/get-hgls-rylxb', methods=['POST'])
def query_hglsry_data():
    data = request.get_json()
    date = data['date']
    line = data['line']

    ms = MSSQL("JRJPC")
    sql = f'''
        SELECT 
            *
        FROM 
            [dbo].[hgls_rylxb] 
        where 
            date = '{date}'
            and line = '{line}'
    '''
    
    res = ms.ExecQuery(sql,"utf8")
    # print(res)
    result = [{'ID':r[0],'date':r[1],'line':r[2],'gd':r[3],'name':r[4]} for r in res]
    return jsonify({'success':200,'data':result})

# 更新化工拉丝确认人
@app.route('/api/update-hglsry', methods=['POST'])
def update_hglsry_data():
    data = request.get_json()
    # print(data)
    date = data['date']
    line = data['line']
    id = data['selectedID']
    gd = data['gongduan']
    selectedRY = data['selectedRY']

    ms = MSSQL("JRJPC")
    if id:
        sql = f'''
            update 
                [dbo].[hgls_rylxb] 
            set 
                date = '{date}',
                line = '{line}',
                gd = '{gd}',
                name = '{selectedRY}'
            where
                ID = {id}
        '''
    else:
        sql = f'''
            insert into  [dbo].[hgls_rylxb] 
                (date,line,gd,name)
            values
                ('{date}','{line}','{gd}','{selectedRY}')
        '''
    
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  查询浸润剂排产顺序
@app.route('/api/query-jrjpx-data', methods=['POST'])
def query_jrjpx_data():
    data = request.get_json()
    date = datetime.strptime(data['date'], '%Y-%m-%d')
    date = date.strftime('%Y-%m-%d')

    ms = MSSQL("JRJPC")
    sql = f'''
        SELECT
            t1.ID, t1.dvc, t1.date, t1.StartTime, t1.EndTime, t1.PZG, t1.JiaoLiao_Weight, t1.JiaoLiao_Time,
            t1.StartWeight, t1.XJY, t1.Status, t1.jrj_name, t1.plTime, t1.JLnumber, t1.available_time,
            t1.Hebing_flag, t1.pzcs, t1.from_dvc, t1.from_jrj, t1.raw_weight, t1.converted_weight,
            ISNULL(t2.color, '') as color
        FROM
            [dbo].[jrj_px] t1
        LEFT JOIN
            [dbo].[dvc_jrj_pzsj] t2 ON t1.jrj_name = t2.sname
        where
            t1.date = '{date}'
        order by
            t1.StartTime ASC
    '''

    res = ms.ExecQuery(sql, "utf8")

    def decode_gbk(text):
        if isinstance(text, str):
            try:
                return text.encode('latin-1').decode('gbk')
            except:
                return text
        return text

    result = [{'ID':r[0],'dvc':r[1],'date':r[2],'startTime':r[3].strftime('%Y-%m-%d %H:%M:%S'),'endTime':r[4].strftime('%Y-%m-%d %H:%M:%S'),'pzg':r[5],'jiaoliao_weight':r[6],
    'jiaoliao_time':r[7],'start_weight':r[8],'xjy':r[9],'status':r[10],'jrj_name':decode_gbk(r[11]),'plTime':r[12].strftime('%Y-%m-%d %H:%M:%S'),'JLnumber':r[13],'available_time':r[14],
    'Hebing_flag':r[15],'pzcs':r[16],'from_dvc':r[17],'from_jrj':decode_gbk(r[18]),'raw_weight':r[19],'converted_weight':r[20],'color':decode_gbk(r[21])} for r in res]
    return jsonify({'success':200,'data':result})

#  删除浸润剂排产数据
@app.route('/api/delete-jrjpx-data', methods=['POST'])
def delete_jrjpx_data():
    data = request.get_json()
    row = data['row']
    
    ms = MSSQL("JRJPC")
    sql = f'''
        delete from 
            [dbo].[jrj_px]
        where 
            ID = {row['ID']}

        update
            [dbo].[jrj_px_history]
        set
            username = '{row['username']}'
        where
            ID = {row['ID']} and operationType = 'DELETE'
    '''
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  更新浸润剂排产数据
@app.route('/api/update-jrjpx-data', methods=['POST'])
def update_jrjpx_data():
    data = request.get_json()
    row = data['row']
    # print(row)
    if row['status']:
        row['status'] = 1
    else:
        row['status'] = 0
    
    ms = MSSQL("JRJPC")
    if (row['ID']):
        sql = f'''
            update 
                [dbo].[jrj_px]
            set 
                dvc = '{row['dvc']}',
                StartTime = '{row['startTime']}',
                EndTime = '{row['endTime']}',
                PZG = {row['pzg']},
                JiaoLiao_Weight = {row['jiaoliao_weight']},
                JiaoLiao_Time = {row['jiaoliao_time']},
                StartWeight = {row['start_weight']},
                XJY = {row['xjy']},
                Status = {row['status']},
                updateUser = '{row['username']}',
                updateTime = getdate(),
                jrj_name = '{row['jrj_name']}'
            where 
                ID = {row['ID']}
        '''
    else:
        sql = f'''
            insert into [dbo].[jrj_px]
                (dvc, StartTime, EndTime, PZG, JiaoLiao_Weight, JiaoLiao_Time, StartWeight, XJY, Status, updateUser, updateTime)
            values
                ('{row['dvc']}','{row['startTime']}','{row['endTime']}',{row['pzg']},{row['jiaoliao_weight']},{row['jiaoliao_time']},
                {row['start_weight']},{row['xjy']},{row['status']},'{row['username']}',getdate())
        '''
    # print(sql)
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

#  删除浸润剂配置数据
@app.route('/api/delete-jrj-config', methods=['POST'])
def delete_jrj_config():
    data = request.get_json()
    row = data['row']
    
    ms = MSSQL("JRJPC")
    sql = f'''
        delete from 
            [dbo].[dvc_jrj_pzsj]
        where 
            ID = {row['ID']}

        update
            [dbo].[jrj_config_history]
        set
            username = '{row['username']}'
        where
            ID = {row['ID']} and operationType = 'DELETE'
    '''
    ms.ExecNonQuery(sql,"utf8")
    return jsonify({'success':200})

# 浸润剂配置时间和优先级表 - 查询接口
@app.route('/api/query-jrj-lbgg', methods=['POST'])
def query_jrj_lbgg():
    try:
        # 建立数据库连接
        ms = MSSQL("JRJPC")
        
        # 查询dvc_jrj_pzsj表数据
        sql = """
            SELECT *
            FROM [dbo].[t_jrj_lbgg] order by JRJPZ
        """
        
        # 获取所有记录
        rows = ms.ExecQuery(sql,"utf8")
        
        # 处理查询结果
        result = []
        for row in rows:
            result.append({
                'ID': row[0],
                'JRJPZ': row[1],
                'LBGG': row[2],
                'DSXH': row[3],
                'XHSD': row[4],
                'createTime': row[5],
                'updateTime': row[6],
                'updateUser': row[7]
            })
        
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        print(f"查询浸润剂配置时间和优先级数据失败: {e}")
        return jsonify({
            'success': False,
            'message': '查询数据失败',
            'error': str(e)
        }), 500

# 浸润剂配置时间和优先级表 - 查询接口
@app.route('/api/query-jrj-config', methods=['POST'])
def query_jrj_config():
    try:
        # 建立数据库连接
        ms = MSSQL("JRJPC")
        
        # 查询dvc_jrj_pzsj表数据
        sql = """
            SELECT *
            FROM [dbo].[dvc_jrj_pzsj] order by id
        """
        
        # 获取所有记录
        rows = ms.ExecQuery(sql,"utf8")
        
        # 处理查询结果
        result = []
        for row in rows:
            result.append({
                'ID': row[0],
                'snumber': row[1],
                'dvc_name': row[2],
                'config_time': row[3],
                'pzxs': row[4],
                'priority': row[5],
                'xhsd': row[8],
                'lsll': row[9],
                'dsxh': row[10],
                'kjl': row[11]
            })
        
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        print(f"查询浸润剂配置时间和优先级数据失败: {e}")
        return jsonify({
            'success': False,
            'message': '查询数据失败',
            'error': str(e)
        }), 500

# 浸润剂配置时间和优先级表 - 更新接口
@app.route('/api/update-jrj-config', methods=['POST'])
def update_jrj_config():
    try:
        # 从请求中获取数据
        data = request.json
        row = data.get('row')
        
        if not row:
            return jsonify({
                'success': False,
                'message': '更新失败，数据不完整'
            }), 400
        
        # 建立数据库连接
        ms = MSSQL("JRJPC")
        for key, value in row.items():
            if row[key] == None:
                row[key] = ''
        
        
        if (row['ID']):
            # 执行更新操作
            sql = f"""
                UPDATE 
                    [dbo].[dvc_jrj_pzsj] 
                SET 
                    snumber = '{row['snumber']}', 
                    sname = '{row['dvc_name']}', 
                    fpzsj = '{row['config_time']}',
                    pzxs = '{row['pzxs']}', 
                    updateUser = '{row['username']}', 
                    updateTime = getdate(),
                    xhsd = '{row['xhsd']}',
                    lsll = '{row['lsll']}',
                    dsxh = '{row['dsxh']}',
                    kjl = '{row['kjl']}'
                WHERE 
                    ID = {row['ID']}
            """
        else:
            sql = f"""
                INSERT INTO [dbo].[dvc_jrj_pzsj]
                    (snumber, sname, fpzsj, pzxs, updateUser, updateTime, xhsd, lsll, dsxh, kjl)
                VALUES
                    ('{row['snumber']}', '{row['dvc_name']}', '{row['config_time']}', '{row['pzxs']}', '{row['username']}', getdate(), '{row['xhsd']}',
                    '{row['lsll']}', '{row['dsxh']}', '{row['kjl']}')
            """
        
        # print(sql)
        ms.ExecNonQuery(sql,"utf8")

        return jsonify({
            'success': 200,
            'message': '更新成功'
        })
    except Exception as e:
        print(f"更新浸润剂配置时间和优先级数据失败: {e}")
        return jsonify({
            'success': False,
            'message': '更新失败',
            'error': str(e)
        }), 500

#  查询询炉位数据
@app.route('/api/query-jrjxh-week', methods=['POST'])
def query_jrjxh_week():
    data = request.get_json()
    date = datetime.now()
    date = date.strftime('%Y-%m-%d')
    # date = '2025-05-23'

    ms = MSSQL("JRJPC")
    sql = f'''
        select 
            date,dvc_name,isnull(sum(used_weight),0) weight, isnull(sum(feed_weight_day) + sum(feed_weight_night),0) feed_weight, isnull(sum(lw_today),0) lw
        from 
            [dbo].[dvc_jrj_xh_day] 
        where 
            LEN(dvc_name) >= 1 and date < '{date}' and dateadd(day,7,date) >= '{date}' 
        group by 
            date,dvc_name 
        order by 
            dvc_name,date
    '''
    
    res = ms.ExecQuery(sql,"utf8")

    data = defaultdict(list)
    dates = set()

    for row in res:
        # date = datetime.strptime(row[0], '%Y-%m-%d').date()
        date = row[0]
        dvc_name = row[1]
        weight = float(row[2])
        feed_weight = float(row[3])
        lw = float(row[4])
        data[dvc_name].append((date, weight, feed_weight, lw))
        dates.add(date)

    date_range = sorted(dates)
    if not date_range:
        return jsonify({'error':'not found','data':{}})

    # 初始化结果字典
    result_dict = {i:{dvc_name: [0] * len(date_range) for dvc_name in data} for i in range(3)}
    date_list = list(date_range)

    # 填充 weight
    for dvc_name, entries in data.items():
        for date, weight, feed_weight, lw in entries:
            date_idx = date_range.index(date)
            result_dict[0][dvc_name][date_idx] = weight
            result_dict[1][dvc_name][date_idx] = feed_weight
            result_dict[2][dvc_name][date_idx] = lw

    return jsonify({'success':200,'data':result_dict,'date':date_list})

# 查询计算吨丝消耗
@app.route('/api/query-dsxhjrj-list', methods=['POST'])
def query_dsxh_jrjlist():
    data = request.get_json()
    startTime = data['startDate']
    endTime = data['endDate']

    ms = MSSQL("JRJPC")


    selectSql = f'''
        select 
            dvc_name
        from
            dvc_jrj_xh_day
        where 
            date >= '{startTime}'
            and date <= '{endTime}'
            and dvc_name is not null
            and LTRIM(RTRIM(dvc_name)) <> ''
        group by 
            dvc_name
    '''
    jrj_list = ms.ExecQuery(selectSql, "utf8")
    jrj_list = sorted(jrj_list, key=lambda x: (x[0])) # 按照date,bb,JRJPZ排序

    result_data = []
    for row in jrj_list:
        result_data.append({
            'dvc_name': row[0]
        })

    return jsonify({'success':200,'data':result_data})

# 查询计算吨丝消耗
@app.route('/api/query-dsxh', methods=['POST'])
def query_dsxh():
    data = request.get_json()
    startTime = data['startDate']
    endTime = data['endDate']
    bz = data['bz']
    jrj = data['jrj']
    ms = MSSQL("JRJPC")
    fliter_str = ""
    select_str = "concat(min(t1.date),' ~ ',max(t1.date)) date,t1.bb,t1.JRJPZ,sum(t1.LSCL) LSCL,sum(t2.used_weight) used_weight, sum(t2.used_weight)/sum(t1.LSCL) * 1000 dsxh"
    group_str = "group by bb,JRJPZ"
    if (bz and jrj):
        fliter_str = f"and bb = '{bz}' and JRJPZ = '{jrj}'"
        select_str = f"concat(min(t1.date),' ~ ',max(t1.date)) date,t1.bb,t1.JRJPZ,sum(t1.LSCL) LSCL,sum(t2.used_weight) used_weight, sum(t2.used_weight)/sum(t1.LSCL) * 1000 dsxh"
        group_str = f"group by bb,JRJPZ"
    elif (bz):
        fliter_str = f"and bb = '{bz}'"
        select_str = f"concat(min(t1.date),' ~ ',max(t1.date)) date,t1.bb,t1.JRJPZ,sum(t1.LSCL) LSCL,sum(t2.used_weight) used_weight, sum(t2.used_weight)/sum(t1.LSCL) * 1000 dsxh"
        group_str = f"group by bb,JRJPZ"
    elif (jrj):
        fliter_str = f"and JRJPZ = '{jrj}'"
        select_str = f"concat(min(t1.date),' ~ ',max(t1.date)) date,t1.bb,t1.JRJPZ,sum(t1.LSCL) LSCL,sum(t2.used_weight) used_weight, sum(t2.used_weight)/sum(t1.LSCL) * 1000 dsxh"
        group_str = f"group by bb,JRJPZ"


    select_jrjxh = f'''
        select {select_str} from(
            select 
                convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21) date,
                case when datepart(HOUR,STARTTIME) >= 8 and datepart(HOUR,STARTTIME) < 20 then 'D' else 'N' end bz,
                case DATEDIFF(HOUR, '2025-06-06 08:00:00', max(STARTTIME))/12 % 6 
                when 0 then N'丙' 
                when 1 then N'甲' 
                when 2 then N'乙'
                when 3 then N'丙' 
                when 4 then N'甲' 
                when 5 then N'乙' end bb,
                JRJPZ,
                sum(LSCL) LSCL
            from
                [dbo].[LW_LSCL_JRJ]
            where 
                convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21) >= '{startTime}'
                and convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21) <= '{endTime}'
            group by
                JRJPZ,
                convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21),
                case when datepart(HOUR,STARTTIME) >= 8 and datepart(HOUR,STARTTIME) < 20 then 'D' else 'N' end
        ) t1
        left join 
        (
            select 
                date,
                dvc_name,
                'D' bz,
                sum(used_weight_day) used_weight
            from
                dvc_jrj_xh_day
            where 
                date >= '{startTime}'
                and date <= '{endTime}'
                and dvc_name is not null
                and LTRIM(RTRIM(dvc_name)) <> ''
            group by 
                date,dvc_name

            union all
                select 
                    date,
                    dvc_name,
                    'N' bz,
                    sum(used_weight_night) used_weight_night
                from
                    dvc_jrj_xh_day
                where 
                    date >= '{startTime}'
                    and date <= '{endTime}'
                    and dvc_name is not null
                    and LTRIM(RTRIM(dvc_name)) <> ''
                group by 
                    date,dvc_name
        ) t2 on t1.date = t2.date and t1.bz = t2.bz and t1.jrjpz = t2.dvc_name
        where
            1=1
            {fliter_str}
        {group_str}
    '''
    jrjxh_data = ms.ExecQuery(select_jrjxh, "utf8")

    
    result_data = []
    for data in jrjxh_data:
        result_dict = {}
        if (bz and jrj):
            result_dict['date'] = data[0]
            result_dict['class'] = data[1]
            result_dict['jrj'] = data[2]
            result_dict['lscl'] = data[3]
            result_dict['jrjxh'] = data[4]
            result_dict['dsxh'] = data[5]
            result_data.append(result_dict)
        elif bz:
            result_dict['date'] = data[0]
            result_dict['class'] = data[1]
            result_dict['jrj'] = data[2]
            result_dict['lscl'] = data[3]
            result_dict['jrjxh'] = data[4]
            result_dict['dsxh'] = data[5]
            result_data.append(result_dict)
        elif jrj:
            result_dict['date'] = data[0]
            result_dict['class'] = data[1]
            result_dict['jrj'] = data[2]
            result_dict['lscl'] = data[3]
            result_dict['jrjxh'] = data[4]
            result_dict['dsxh'] = data[5]
            result_data.append(result_dict)
        else:
            result_dict['date'] = data[0]
            result_dict['class'] = data[1]
            result_dict['jrj'] = data[2]
            result_dict['lscl'] = data[3]
            result_dict['jrjxh'] = data[4]
            result_dict['dsxh'] = data[5]
            result_data.append(result_dict)


    return jsonify({'success':200,'data':result_data})

# 查询计算吨丝消耗
@app.route('/api/query-dsxh1', methods=['POST'])
def query_dsxh1():
    data = request.get_json()
    startTime = data['startDate']
    endTime = data['endDate']
    bz = data['bz']
    jrj = data['jrj']
    ms = MSSQL("JRJPC")
    fliter_str = ""
    select_str = "*"
    group_str = ""
    if (bz and jrj):
        fliter_str = f"and bb = '{bz}' and JRJPZ = '{jrj}'"
        select_str = f"concat(min(date),' ~ ',max(date)) date,bb,JRJPZ,SUM(LSCL)"
        group_str = f"group by bb,JRJPZ"
    elif (bz):
        fliter_str = f"and bb = '{bz}'"
        select_str = f"concat(min(date),' ~ ',max(date)) date,bb,JRJPZ,SUM(LSCL)"
        group_str = f"group by bb,JRJPZ"
    elif (jrj):
        fliter_str = f"and JRJPZ = '{jrj}'"
        select_str = f"concat(min(date),' ~ ',max(date)) date,bb,JRJPZ,SUM(LSCL)"
        group_str = f"group by bb,JRJPZ"


    select_lscl = f'''
        select {select_str} from (
            select 
                convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21) date,
                case when datepart(HOUR,STARTTIME) >= 8 and datepart(HOUR,STARTTIME) < 20 then 'D' else 'N' end bz,
                case DATEDIFF(HOUR, '2025-06-06 08:00:00', max(STARTTIME))/12 % 6 
                when 0 then N'丙' 
                when 1 then N'甲' 
                when 2 then N'乙'
                when 3 then N'丙' 
                when 4 then N'甲' 
                when 5 then N'乙' end bb,
                JRJPZ,
                sum(LSCL) LSCL
            from
                [dbo].[LW_LSCL_JRJ]
            where 
                convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21) >= '{startTime}'
                and convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21) <= '{endTime}'
            group by
                JRJPZ,
                convert(nvarchar(10),dateadd(hour,-9,(ENDTIME)),21),
                case when datepart(HOUR,STARTTIME) >= 8 and datepart(HOUR,STARTTIME) < 20 then 'D' else 'N' end
            ) t1
        where
            1 = 1
            {fliter_str}
        {group_str}
    '''
    jrj_lscl = ms.ExecQuery(select_lscl, "utf8")
    jrj_lscl = sorted(jrj_lscl, key=lambda x: (x[0],x[1],x[3])) # 按照date,bb,JRJPZ排序

    select_jrjxh = f'''
        select 
            date,
            dvc_name,
            sum(used_weight_day) used_weight_day,
            sum(used_weight_night) used_weight_night,
            sum(used_weight) used_weight
        from
            dvc_jrj_xh_day
        where 
            date >= '{startTime}'
            and date <= '{endTime}'
            and dvc_name is not null
            and LTRIM(RTRIM(dvc_name)) <> ''
        group by 
            date,dvc_name
    '''
    jrjxh_data = ms.ExecQuery(select_jrjxh, "utf8")
    jrjxh_data = sorted(jrjxh_data, key=lambda x: (x[0],x[1]))

    
    result_data = []
    for date_cl,bz_cl,bb_cl,jrjpz_cl,lscl in jrj_lscl:
        result_dict = {}
        for index,(date_xh,jrjpz_xh,xh_day,xh_night,xh_all) in enumerate(jrjxh_data):
            if (date_cl == date_xh and jrjpz_cl == jrjpz_xh):
                if bz_cl == 'D':
                    lscl = 0 if lscl is None else lscl
                    xh_day = 0 if xh_day is None else xh_day
                    
                    result_dict['date'] = date_cl
                    result_dict['shift'] = '白班'
                    result_dict['class'] = bb_cl
                    result_dict['jrj'] = jrjpz_cl
                    result_dict['lscl'] = round(lscl,2)
                    result_dict['jrjxh'] = round(xh_day,2)
                    result_dict['dsxh'] = round(xh_day / lscl * 1000,2)
                else:
                    lscl = 0 if lscl is None else lscl
                    xh_night = 0 if xh_night is None else xh_night

                    result_dict['date'] = date_cl
                    result_dict['shift'] = '晚班'
                    result_dict['class'] = bb_cl
                    result_dict['jrj'] = jrjpz_cl
                    result_dict['lscl'] = round(lscl,2)
                    result_dict['jrjxh'] = round(xh_night,2)
                    result_dict['dsxh'] = round(xh_night / lscl * 1000,2)

                result_data.append(result_dict)
                # jrjxh_data.pop(index)
                break

    return jsonify({'success':200,'data':result_data})

# 查询小循环浸润剂消耗
@app.route('/api/query-xxh-jrjxh', methods=['POST'])
def query_xxh_jrjxh():
    data = request.get_json()
    startTime = data['startDate']
    endTime = data['endDate']
    ms = MSSQL("JRJPC")

    xxh_jrjxh = f'''
        select distinct 
            ID,
            replace(left(XXH_JLPC,10),'_','-') date,
            substring(XXH_JLPC,12,1) bb,
            substring(XXH_JLPC,14,4) xxh,
            XXH_JLPC,
            startTime,
            startYW,
            endTime,
            endYW,
            JRJPZ,
            lead(startYW) over (partition by left(XXH_JLPC,10),substring(XXH_JLPC,12,1),substring(XXH_JLPC,14,4) order by xxh_jlpc) next_startYW,
            endYW - lead(startYW) over (partition by left(XXH_JLPC,10),substring(XXH_JLPC,12,1),substring(XXH_JLPC,14,4) order by xxh_jlpc) YW_DIFF,
            (25*25*3.14)*((endYW - lead(startYW) over (partition by left(XXH_JLPC,10),substring(XXH_JLPC,12,1),substring(XXH_JLPC,14,4) order by xxh_jlpc) )/10)/1000 xh_weight
        into #aa
        from t_xxh_jl_record  
        where replace(left(XXH_JLPC,10),'_','-') >= '{startTime}' AND replace(left(XXH_JLPC,10),'_','-') <= '{endTime}'
        order by xxh_jlpc

        --select * from #aa order by XXH_JLPC

        select 
            date,
            bb,
            JRJPZ,
            round(sum(xh_weight),2) weight
        into
            #bb
        from
            #aa
        where
            next_startYW is not null
			and JRJPZ is not null
            and LTRIM(RTRIM(JRJPZ)) <> ''
        group by
            date,bb,JRJPZ
        order by
            date,bb,JRJPZ
        --select sum(xh_weight) from #aa group by date,bb

        select
			case when t1.date is not null then t1.date else t2.date end date,
			case when t1.jrjpz is not null then t1.jrjpz else t2.dvc_name end jrjpz,
            [D] as xh_day,
            [W] as xh_night,
            [D]+[W] as xh_all,
			used_weight_day,
			used_weight_night,
			used_weight
        from
            #bb
        pivot(
            max(weight) for bb in([D],[W])
        )as t1
		full outer join
		(
			select 
				date, 
				dvc_name, 
				[白] as used_weight_day,
				[晚] as used_weight_night,
				[白]+[晚] as used_weight
			from 
				(
					select date2 date,bb,dvc_name,sum(xh) xh from t_dvc_sjxh
					where 
						date2 >= '{startTime}'
						and date2 <= '{endTime}'
						and dvc_name is not null
						and LTRIM(RTRIM(dvc_name)) <> ''
					group by date2,bb,dvc_name)tt
			pivot(
				max(xh) for bb in ([白],[晚])
			) as t1
		)t2
		on t1.date = t2.date and t1.jrjpz = t2.dvc_name
        order by 
            date,jrjpz


        drop table #aa
        drop table #bb
    '''
    xxh_data = ms.ExecQuery(xxh_jrjxh, "utf8")

    # result_data = [{'date':r[0],'jrj':r[1],'jrjxh_d':r[2],'jrjxh_n':r[3]} for r in xxh_data]

    result_data = []
    for (date,jrjpz,xh_day_xxh,xh_night_xxh,xh_all_xxh,xh_day_dvc,xh_night_dvc,xh_all_dvc) in xxh_data:
        result_dict = {}
        result_dict['date'] = date
        result_dict['jrj'] = jrjpz
        result_dict['jrjxh_d_xxh'] = xh_day_xxh
        result_dict['jrjxh_d_dvc'] = xh_day_dvc
        result_dict['jrjxh_n_xxh'] = xh_night_xxh
        result_dict['jrjxh_n_dvc'] = xh_night_dvc
        result_dict['jrjxh_a_xxh'] = xh_all_xxh
        result_dict['jrjxh_a_dvc'] = xh_all_dvc

        result_data.append(result_dict)

    
    # print(result_data)
    return jsonify({'success':200,'data':result_data})

# 为所有用户添加基本权限
def ensure_basic_permissions_for_all_users():
    try:
        ms = MSSQL("JRJPC")
        # 获取所有用户
        users_sql = "SELECT id, username FROM [dbo].[users]"
        users = ms.ExecQuery(users_sql, "utf8")
        
        # 获取基本权限IDs
        basic_perms = ['view_main']
        basic_perm_ids = []
        

        # 确保基本权限存在
        for perm_name in basic_perms:
            perm_sql = f"SELECT id FROM [dbo].[permissions] WHERE name = '{perm_name}'"
            perm_result = ms.ExecQuery(perm_sql, "utf8")
            
            if perm_result:
                perm_id = perm_result[0][0]
                basic_perm_ids.append(perm_id)
            else:
                # 创建权限
                perm_id = ms.ExecInsertAndGetId(f"INSERT INTO [dbo].[permissions] (name, description) VALUES ('{perm_name}', '查看首页')", "utf8")
                basic_perm_ids.append(perm_id)
        
        # 为每个用户添加基本权限
        for user in users:
            user_id = user[0]
            username = user[1]
            
            print(f"为用户 {username} 添加基本权限")
            
            # 为用户添加每个基本权限
            for perm_id in basic_perm_ids:
                try:
                    # 检查权限是否已存在 - 不再使用id列
                    check_sql = f"SELECT user_id FROM [dbo].[user_permissions] WHERE user_id = {user_id} AND permission_id = {perm_id}"
                    existing = ms.ExecQuery(check_sql, "utf8")
                    
                    if not existing:
                        print(f"  添加权限 ID: {perm_id} 到用户 {username}")
                        ms.ExecNonQuery(f"INSERT INTO [dbo].[user_permissions] (user_id, permission_id) VALUES ({user_id}, {perm_id})", "utf8")
                    else:
                        print(f"  用户 {username} 已有权限 ID: {perm_id}")
                except Exception as e:
                    print(f"  处理用户 {username} 权限时出错: {e}")
        
        print("成功为所有用户添加基本权限")
        return True
    except Exception as e:
        print(f"添加基本权限时出错: {e}")
        return False


# API路由 - 为所有用户添加基本权限
@app.route('/api/ensure-basic-permissions', methods=['GET'])
def api_ensure_basic_permissions():
    success = ensure_basic_permissions_for_all_users()
    if success:
        return jsonify({"success": True, "message": "成功为所有用户添加基本权限"}), 200
    else:
        return jsonify({"success": False, "message": "添加基本权限时出错"}), 500

def create_variety_raw_material_tables():
    """
    创建品种-原料相关数据表，如果表不存在则创建
    """
    try:
        ms = MSSQL("JRJPC")

        # 创建 variety_raw_material 表
        create_variety_raw_material_sql = """
            IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[variety_raw_material]') AND type in (N'U'))
            BEGIN
            CREATE TABLE [dbo].[variety_raw_material] (
                id INT IDENTITY(1,1) PRIMARY KEY,
                o_rcpid VARCHAR(50) NOT NULL,
                o_rmname VARCHAR(255),
                sync_date datetime DEFAULT getdate()
            )
            END
        """
        ms.ExecNonQuery(create_variety_raw_material_sql, "utf8")
        print("variety_raw_material 表检查完成")

        # 创建 colorant 表
        create_colorant_sql = """
            IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[colorant]') AND type in (N'U'))
            BEGIN
            CREATE TABLE [dbo].[colorant] (
                id INT IDENTITY(1,1) PRIMARY KEY,
                raw_material VARCHAR(255) NOT NULL UNIQUE,
                color VARCHAR(50),
                status INT DEFAULT 1,
                create_time datetime DEFAULT getdate(),
                update_time datetime DEFAULT getdate()
            )
            END
        """
        ms.ExecNonQuery(create_colorant_sql, "utf8")
        print("colorant 表检查完成")

        # 创建 variety_colorant 表
        create_variety_colorant_sql = """
            IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[variety_colorant]') AND type in (N'U'))
            BEGIN
            CREATE TABLE [dbo].[variety_colorant] (
                id INT IDENTITY(1,1) PRIMARY KEY,
                o_rcpid VARCHAR(50) NOT NULL,
                raw_material VARCHAR(255),
                color VARCHAR(50),
                create_time datetime DEFAULT getdate(),
                update_time datetime DEFAULT getdate()
            )
            END
        """
        ms.ExecNonQuery(create_variety_colorant_sql, "utf8")
        print("variety_colorant 表检查完成")

        print("所有品种-原料相关表创建/检查完成")
        return True
    except Exception as e:
        print(f"创建数据表失败: {e}")
        return False


def init_database():
    """
    初始化数据库：创建表、检查用户、设置权限
    """
    print("正在初始化数据库...")
    create_variety_raw_material_tables()
    create_permission_tables()
    check_user_table()
    ensure_basic_permissions_for_all_users()
    print("数据库初始化完成")


# ========== 算法升级功能 - 着色剂维护和品种-原料关系同步 ==========

@app.route('/api/sync-variety-raw-material', methods=['POST'])
def sync_variety_raw_material():
    """
    每天7点执行:从[215]数据库同步品种-原料关系到本地
    """
    try:
        remote_mssql = MSSQL("HG")

        sql = """
        SELECT CAST([RCP] AS NVARCHAR(MAX)) as RCP, CAST([Rm_Name] AS NVARCHAR(MAX)) as Rm_Name
        FROM [215].[dbo].[NewOutput]
        GROUP BY [RCP], [Rm_Name]
        ORDER BY RCP desc
        """
        remote_data = remote_mssql.ExecQuery(sql, "utf8")

        local_mssql = MSSQL("JRJPC")

        delete_sql = "DELETE FROM variety_raw_material"
        local_mssql.ExecNonQuery(delete_sql, "utf8")

        sync_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        for row in remote_data:
            o_rcpid = row[0]
            o_rmname = row[1]
            local_mssql.ExecNonQuery(
                f"INSERT INTO variety_raw_material (o_rcpid, o_rmname, sync_date) VALUES (N'{o_rcpid}', N'{o_rmname}', '{sync_date}')",
                "utf8"
            )

        print(f"[{sync_date}] 品种-原料关系同步完成，共 {len(remote_data)} 条记录")
        return jsonify({'success': 200, 'message': f'同步成功，共 {len(remote_data)} 条记录'})

    except Exception as e:
        print(f"品种-原料关系同步失败: {e}")
        return jsonify({'success': 500, 'message': str(e)})

@app.route('/api/query-variety-raw-material', methods=['POST'])
def query_variety_raw_material():
    """
    查询品种-原料关系
    """
    data = request.get_json(silent=True) or {}
    o_rcpid = data.get('o_rcpid', '')

    mssql = MSSQL("JRJPC")
    if o_rcpid:
        sql = f"SELECT id, CAST(o_rcpid AS NVARCHAR(MAX)) as o_rcpid, CAST(o_rmname AS NVARCHAR(MAX)) as o_rmname, sync_date FROM variety_raw_material WHERE o_rcpid = '{o_rcpid}'"
    else:
        sql = "SELECT id, CAST(o_rcpid AS NVARCHAR(MAX)) as o_rcpid, CAST(o_rmname AS NVARCHAR(MAX)) as o_rmname, sync_date FROM variety_raw_material ORDER BY o_rcpid"

    res = mssql.ExecQuery(sql, "utf8")
    return jsonify({'success': 200, 'data': res})

@app.route('/api/query-variety-materials', methods=['POST'])
def query_variety_materials():
    """
    查询所有品种及其对应的原料列表（分组后）
    用于前端树形表格展示
    """
    try:
        mssql = MSSQL("JRJPC")
        
        # 查询品种及其原料列表，同时查询该品种当前设置的着色剂信息
        sql = """
            SELECT
                CAST(vrm.o_rcpid AS NVARCHAR(MAX)) as o_rcpid,
                CAST(vrm.o_rmname AS NVARCHAR(MAX)) as o_rmname,
                CAST(vc.raw_material AS NVARCHAR(MAX)) as colorant_raw,
                CAST(vc.color AS NVARCHAR(MAX)) as colorant_color,
                c.status AS colorant_status
            FROM variety_raw_material vrm
            LEFT JOIN variety_colorant vc ON vrm.o_rcpid = vc.o_rcpid
            LEFT JOIN colorant c ON vrm.o_rmname = c.raw_material
            ORDER BY vrm.o_rcpid, vrm.o_rmname
        """

        res = mssql.ExecQuery(sql, "utf8")

        # 按品种分组
        variety_dict = {}
        for row in res:
            o_rcpid = row[0]
            o_rmname = row[1]
            colorant_raw = row[2]
            colorant_color = row[3]
            colorant_status = row[4]
            
            if o_rcpid not in variety_dict:
                variety_dict[o_rcpid] = {
                    'o_rcpid': o_rcpid,
                    'materials': [],
                    'colorant_raw': colorant_raw,
                    'colorant_color': colorant_color
                }
            
            variety_dict[o_rcpid]['materials'].append({
                'o_rmname': o_rmname,
                'is_colorant': colorant_raw == o_rmname if colorant_raw else False,
                'colorant_status': colorant_status if colorant_status is not None else 0
            })
        
        # 转换为数组格式
        result = list(variety_dict.values())
        
        return jsonify({'success': 200, 'data': result})
    except Exception as e:
        print(f"查询品种及其原料列表失败: {e}")
        return jsonify({'success': 500, 'message': str(e)})

@app.route('/api/query-colorant', methods=['POST'])
def query_colorant():
    """
    查询着色剂信息
    """
    mssql = MSSQL("JRJPC")
    sql = "SELECT id, CAST(raw_material AS NVARCHAR(MAX)) as raw_material, CAST(color AS NVARCHAR(MAX)) as color, status, create_time, update_time FROM colorant WHERE status = 1 ORDER BY raw_material"
    res = mssql.ExecQuery(sql, "utf8")
    return jsonify({'success': 200, 'data': res})

@app.route('/api/set-colorant', methods=['POST'])
def set_colorant():
    """
    设置原料为着色剂并指定颜色
    如果原料已存在于colorant表则更新，否则新增
    """
    try:
        data = request.get_json(silent=True) or {}
        raw_material = data.get('raw_material')
        color = data.get('color')
        
        if not raw_material or not color:
            return jsonify({'success': 500, 'message': '原料名称和颜色不能为空'})
        
        mssql = MSSQL("JRJPC")
        
        # 检查原料是否已存在
        check_sql = f"SELECT id FROM colorant WHERE raw_material = '{raw_material}'"
        check_res = mssql.ExecQuery(check_sql, "utf8")
        
        if check_res:
            # 更新现有着色剂
            update_sql = f"""
                UPDATE colorant
                SET color = N'{color}', status = 1, update_time = GETDATE()
                WHERE raw_material = N'{raw_material}'
            """
            mssql.ExecNonQuery(update_sql, "utf8")
        else:
            # 新增着色剂
            insert_sql = f"""
                INSERT INTO colorant (raw_material, color, status, create_time, update_time)
                VALUES (N'{raw_material}', N'{color}', 1, GETDATE(), GETDATE())
            """
            mssql.ExecNonQuery(insert_sql, "utf8")
        
        return jsonify({'success': 200, 'message': '着色剂设置成功'})
    except Exception as e:
        print(f"设置着色剂失败: {e}")
        return jsonify({'success': 500, 'message': str(e)})

@app.route('/api/update-colorant', methods=['POST'])
def update_colorant():
    """
    新增/更新着色剂
    """
    data = request.get_json(silent=True) or {}
    raw_material = data.get('raw_material')
    color = data.get('color')
    action = data.get('action')

    mssql = MSSQL("JRJPC")

    if action == 'add':
        sql = f"INSERT INTO colorant (raw_material, color) VALUES (N'{raw_material}', N'{color}')"
    else:
        sql = f"UPDATE colorant SET color = N'{color}', update_time = GETDATE() WHERE raw_material = N'{raw_material}'"

    mssql.ExecNonQuery(sql, "utf8")
    return jsonify({'success': 200, 'message': '操作成功'})

@app.route('/api/query-variety-colorant', methods=['POST'])
def query_variety_colorant():
    """
    查询品种着色剂关联
    """
    data = request.get_json(silent=True) or {}
    o_rcpid = data.get('o_rcpid', '')

    mssql = MSSQL("JRJPC")
    if o_rcpid:
        sql = f"SELECT id, CAST(o_rcpid AS NVARCHAR(MAX)) as o_rcpid, CAST(raw_material AS NVARCHAR(MAX)) as raw_material, CAST(color AS NVARCHAR(MAX)) as color, create_time, update_time FROM variety_colorant WHERE o_rcpid = '{o_rcpid}'"
    else:
        sql = "SELECT id, CAST(o_rcpid AS NVARCHAR(MAX)) as o_rcpid, CAST(raw_material AS NVARCHAR(MAX)) as raw_material, CAST(color AS NVARCHAR(MAX)) as color, create_time, update_time FROM variety_colorant ORDER BY o_rcpid"

    res = mssql.ExecQuery(sql, "utf8")
    return jsonify({'success': 200, 'data': res})

@app.route('/api/update-variety-colorant', methods=['POST'])
def update_variety_colorant():
    """
    更新品种着色剂关联
    用户选择某个品种的某个原料作为着色剂，后端从colorant表获取颜色并更新variety_colorant表
    """
    try:
        data = request.get_json(silent=True) or {}
        o_rcpid = data.get('o_rcpid')
        raw_material = data.get('raw_material')

        if not o_rcpid or not raw_material:
            return jsonify({'success': 500, 'message': '品种和着色剂原料不能为空'})

        mssql = MSSQL("JRJPC")

        # 从colorant表查询原料的颜色
        color_sql = f"SELECT CAST(color AS NVARCHAR(MAX)) as color FROM colorant WHERE raw_material = N'{raw_material}' AND status = 1"
        color_res = mssql.ExecQuery(color_sql, "utf8")

        if not color_res:
            return jsonify({'success': 500, 'message': '该原料未设置为着色剂，请先设置着色剂颜色'})

        color = color_res[0][0]

        # 更新variety_colorant表（每个品种只能有一个着色剂）
        sql = f"""
        IF EXISTS (SELECT * FROM variety_colorant WHERE o_rcpid = N'{o_rcpid}')
            UPDATE variety_colorant SET raw_material = N'{raw_material}', color = N'{color}', update_time = GETDATE() WHERE o_rcpid = N'{o_rcpid}'
        ELSE
            INSERT INTO variety_colorant (o_rcpid, raw_material, color, create_time, update_time) VALUES (N'{o_rcpid}', N'{raw_material}', N'{color}', GETDATE(), GETDATE())
        """
        mssql.ExecNonQuery(sql, "utf8")

        # 同步更新dvc_jrj_pzsj表的color字段
        update_dvc_sql = f"""
        UPDATE [dbo].[dvc_jrj_pzsj]
        SET color = N'{color}'
        WHERE sname = N'{o_rcpid}'
        """
        mssql.ExecNonQuery(update_dvc_sql, "utf8")

        return jsonify({'success': 200, 'message': '品种着色剂设置成功'})
    except Exception as e:
        print(f"更新品种着色剂失败: {e}")
        return jsonify({'success': 500, 'message': str(e)})

@app.route('/api/clear-colorant-color', methods=['POST'])
def clear_colorant_color():
    """
    清除原料的着色剂颜色
    需要联动更新 colorant、variety_colorant、dvc_jrj_pzsj 三张表
    """
    try:
        data = request.get_json(silent=True) or {}
        raw_material = data.get('raw_material')

        if not raw_material:
            return jsonify({'success': 500, 'message': '原料名称不能为空'})

        mssql = MSSQL("JRJPC")

        # 1. 清除 colorant 表中的颜色（保留记录，将颜色设为空字符串，status设为0）
        clear_colorant_sql = f"""
            UPDATE colorant
            SET color = N'', status = 0, update_time = GETDATE()
            WHERE raw_material = N'{raw_material}'
        """
        mssql.ExecNonQuery(clear_colorant_sql, "utf8")

        # 2. 查找使用该原料作为着色剂的所有品种
        find_varieties_sql = f"""
            SELECT DISTINCT CAST(o_rcpid AS NVARCHAR(MAX)) as o_rcpid
            FROM variety_colorant
            WHERE raw_material = N'{raw_material}'
        """
        variety_res = mssql.ExecQuery(find_varieties_sql, "utf8")

        # 3. 清除 variety_colorant 表中该原料的记录
        clear_variety_sql = f"""
            UPDATE variety_colorant
            SET raw_material = N'', color = N'', update_time = GETDATE()
            WHERE raw_material = N'{raw_material}'
        """
        mssql.ExecNonQuery(clear_variety_sql, "utf8")

        # 4. 清除 dvc_jrj_pzsj 表中对应品种的颜色
        if variety_res:
            for row in variety_res:
                o_rcpid = row[0]
                clear_dvc_sql = f"""
                    UPDATE [dbo].[dvc_jrj_pzsj]
                    SET color = N''
                    WHERE sname = N'{o_rcpid}'
                """
                mssql.ExecNonQuery(clear_dvc_sql, "utf8")

        return jsonify({'success': 200, 'message': '颜色已清除'})
    except Exception as e:
        print(f"清除颜色失败: {e}")
        return jsonify({'success': 500, 'message': str(e)})

def setup_scheduler():
    """
    配置定时任务
    """
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        func=lambda: sync_variety_raw_material(),
        trigger='cron',
        hour=7,
        minute=0,
        id='sync_variety_raw_material'
    )

    scheduler.start()
    print("定时任务已启动 - 每天7点同步品种-原料关系")

if __name__ == '__main__':
    init_database()
    try:
        with app.app_context():
            print("执行首次同步...")
            sync_variety_raw_material()
    except Exception as e:
        print(f"首次同步失败: {e}")
    setup_scheduler()
    print("正在启动后端服务...")
    app.run(host='127.0.0.1',port=5000,debug=False)