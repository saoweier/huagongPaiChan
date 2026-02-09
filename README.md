# 浸润剂排产系统

一个用于浸润剂生产自动排产的前后端分离系统，支持工业数据采集、排产算法、数据可视化和权限管理。

## 目录

- [项目简介](#项目简介)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [启动逻辑](#启动逻辑)
  - [前端启动](#前端启动)
  - [后端启动](#后端启动)
- [核心算法](#核心算法)
- [模块关系](#模块关系)
  - [前端模块](#前端模块)
  - [后端模块](#后端模块)
- [API 接口](#api-接口)
- [权限系统](#权限系统)
- [架构图](#架构图)

## 项目简介

本系统是一个工业级浸润剂自动排产软件，主要功能包括：

- **数据采集**: 通过 OPC UA 协议从工业设备实时采集炉位数据、浸润剂品种等
- **自动排产**: 基于消耗量、时间窗口等约束条件自动生成浸润剂排产计划
- **数据管理**: 低位槽管理、炉位数据录入、浸润剂配置管理
- **数据报表**: 吨丝消耗、浸润剂消耗日报/周报、小循环消耗等报表
- **权限管理**: 基于 RBAC 的用户权限控制系统

## 技术栈

### 前端
- **框架**: Vue 3.4.31
- **构建工具**: Vite 5.3.1
- **UI 组件库**: Element Plus 2.7.6
- **路由**: Vue Router 4.4.0
- **状态管理**: Vuex 4.0.2
- **HTTP 客户端**: Axios 1.7.2
- **图表库**: ECharts 5.5.1

### 后端
- **Web 框架**: Flask + Flask-CORS
- **数据库**: SQL Server (pymssql)
- **工业通信**: OPC UA (python-opcua)
- **任务调度**: APScheduler
- **安全**: Werkzeug 密码哈希
- **缓存**: Redis

### 数据库
- **HG 数据库**: 10.241.41.4\wincc, 数据库名: 215
- **JRJPC 数据库**: 10.241.41.3\wincc, 数据库名: JRJ_PC

### 工业设备
- **OPC UA 服务器**: opc.tcp://10.241.41.3:49320

## 项目结构

```
scale-vue-app/
├── index.html              # HTML 入口文件
├── package.json            # 前端依赖配置
├── vite.config.js          # Vite 构建配置
├── .env                    # 环境变量
├── public/                 # 静态资源
├── src/                    # 前端源代码
│   ├── main.js             # 前端入口文件
│   ├── App.vue             # 根组件
│   ├── axios.js            # HTTP 客户端配置
│   ├── router/             # 路由配置
│   ├── store/              # Vuex 状态管理
│   ├── components/         # 公共组件
│   ├── views/              # 页面组件
│   └── assets/             # 资源文件
├── backend.py              # Flask 后端主程序
├── DBconnect.py            # SQL Server 数据库连接类
├── getLwNum.py             # OPC UA 数据获取脚本
├── OpcUaClientProxy.py     # OPC UA 客户端代理类
└── opcua_addrs.py          # OPC UA 地址配置
```

## 启动逻辑

### 前端启动

#### 入口文件
`src/main.js` - Vue 应用初始化入口

#### 依赖安装
```bash
npm install
```

#### 启动命令
```bash
npm run dev      # 开发模式，端口 5173
npm run build    # 生产构建
npm run preview  # 预览生产构建
```

#### 环境配置
`.env` 文件配置：
```
VITE_API_BASE_URL=http://localhost
```

#### Vite 配置
`vite.config.js` 配置：
- API 代理转发到后端 (http://localhost:5000)
- 路径别名 `@` 指向 `src` 目录

#### 启动流程
1. 执行 `npm run dev`
2. Vite 开发服务器启动（端口 5173）
3. 前端通过 Axios 发送 HTTP 请求
4. Vite 代理转发到后端 Flask 服务器（端口 5000）

### 后端启动

#### 入口文件
`backend.py` - Flask 应用主程序

#### 依赖安装
```bash
pip install flask flask-cors pymssql python-opcua apscheduler redis werkzeug
```

#### 启动命令
```bash
python backend.py  # 启动 Flask 服务器，端口 5000
```

#### 启动配置
```python
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
```

#### 数据库配置
`DBconnect.py` 中配置了两个数据库连接：
- HG 数据库: 主数据库，存储历史数据
- JRJPC 数据库: 排产数据库，存储排产计划

#### 启动流程
1. 执行 `python backend.py`
2. Flask 服务器启动（端口 5000）
3. 初始化数据库连接
4. 启动定时任务（获取 OPC UA 数据）
5. 监听 API 请求

## 核心算法

### 排产算法位置

排产算法的调用位于 `backend.py:962-986` 行：

```python
@app.route('/api/get_pc_data', methods=['POST'])
def get_pc_data():
    date = datetime.strptime(data['date'], '%Y-%m-%d')
    date = date.strftime('%Y-%m-%d')
    
    ms = MSSQL("JRJPC")
    selectSql = f"SELECT * FROM [dbo].[jrj_px] where date = '{date}'"
    res = ms.ExecQuery(selectSql,"utf8")
    
    try:
        if res:
            deleteSql = f"delete from [dbo].[jrj_px] where date = '{date}' and Status = 0"
            ms.ExecNonQuery(deleteSql,"utf8")
            jrjpc_test.main(date)  # 调用排产算法
            return jsonify({'success':200})
        else:
            jrjpc_test.main(date)  # 调用排产算法
            return jsonify({'success':200})
```

### 主要算法模型

排产算法涉及以下优化问题：

1. **浸润剂配置优化**
   - 基于消耗量和可用时间计算最优配置
   - 考虑低位槽容量和配制罐限制

2. **时间窗口规划**
   - StartTime/EndTime 时间约束
   - 排料时间窗口管理

3. **资源分配**
   - 低位槽与浸润剂品种的匹配
   - 配制罐的合理分配

4. **合并配置策略**
   - 支持多个低位槽合并配置以提高效率
   - 基于重量优化的合并策略

5. **优先级排序**
   - 基于可用时间和消耗量的排产优先级
   - 紧急订单优先处理

### 关键数据表

- `jrj_px`: 浸润剂排产主表，存储排产计划
- `dvc_jrj_xh_day`: 低位槽浸润剂消耗日表
- `jrj_lw_day`: 浸润剂炉位数据日表
- `hebing_weight`: 合并配置重量配置表

### 算法调用流程

```
前端: POST /api/get_pc_data {date}
  ↓
后端: 查询数据库是否已有排产计划
  ↓
后端: 删除未执行的旧计划 (Status = 0)
  ↓
后端: 调用 jrjpc_test.main(date) 生成新计划
  ↓
后端: 返回成功响应
  ↓
前端: 调用 /api/query-jrjpx-data 获取排产结果
```

**注意**: `jrjpc_test` 模块为外部算法模块，需要单独配置或安装。

## 模块关系

### 前端模块

| 模块 | 功能 | 主要页面 |
|------|------|----------|
| **认证模块** | 用户登录、会话管理、权限验证 | LoginPage.vue |
| **首页模块** | 数据总览、可视化图表展示 | HomePage.vue |
| **排产管理** | 浸润剂排产计划生成与编辑 | JRJPX.vue, JRJConfig.vue |
| **数据录入** | 炉位数据管理、低位槽更换记录 | LW.vue, DVC_CHANGE.vue |
| **合并配置** | 合并配置重量管理 | Hebing_weight.vue |
| **数据报表** | 消耗数据查询与统计分析 | DSXH.vue, jrjxh_day.vue, XXH_XHDB.vue |
| **用户管理** | 用户增删改查、权限分配 | UserManagement.vue, CreateUser.vue, ChangePassword.vue |

#### 前端核心文件

- **src/main.js**: 应用入口，初始化 Vue 实例
- **src/App.vue**: 根组件
- **src/router/index.js**: 路由配置，包含权限守卫
- **src/store/index.js**: Vuex 状态管理，存储用户信息和权限
- **src/axios.js**: Axios 配置，统一处理 HTTP 请求和拦截器

### 后端模块

后端提供 43 个 API 接口，分为 8 个主要模块：

#### 1. 认证与权限管理
```
/api/login                    # 用户登录
/api/verify-session           # 会话验证
/api/logout                   # 登出
/api/reset-password           # 重置密码
/api/users                    # 用户管理
/api/users/<id>/permissions   # 用户权限分配
/api/ensure-basic-permissions # 确保基本权限
```

#### 2. 低位槽管理
```
/api/query-dvc-change         # 查询低位槽更换
/api/update-dvc-change        # 更新低位槽更换
/api/delete-dvc-change        # 删除低位槽更换
/api/get-dvc                  # 获取低位槽数据
```

#### 3. 炉位数据管理
```
/api/query-lw-data            # 查询炉位数据
/api/update-lw-data           # 更新炉位数据
/api/delete-lw-data           # 删除炉位数据
/api/query-linestatus         # 查询产线状态
```

#### 4. 浸润剂排产
```
/api/get_pc_data              # 生成排产数据（核心算法）
/api/query-jrjpx-data         # 查询排产数据
/api/update-jrjpx-data        # 更新排产数据
/api/delete-jrjpx-data        # 删除排产数据
```

#### 5. 浸润剂配置
```
/api/query-peizhi-data        # 查询配置数据
/api/query-jrj-config         # 查询浸润剂配置
/api/update-jrj-config        # 更新浸润剂配置
/api/delete-jrj-config        # 删除浸润剂配置
```

#### 6. 合并配置
```
/api/query-hebing-weight      # 查询合并重量
/api/query-new-hebing-weight  # 查询新合并重量
/api/update-hebing-data       # 更新合并数据
```

#### 7. 数据报表
```
/api/query-jrjxh-data         # 查询浸润剂消耗
/api/query-jrjxh-week         # 查询浸润剂消耗周报
/api/query-dsxh               # 查询吨丝消耗
/api/query-xxh-jrjxh          # 查询小循环浸润剂消耗
```

#### 8. 产线管理
```
/api/get-hgls-rylxb           # 获取产线人力类型
/api/update-hglsry            # 更新产线人力
```

#### 后端核心文件

- **backend.py**: Flask 主程序，包含所有 API 路由和业务逻辑
- **DBconnect.py**: SQL Server 数据库连接封装类
- **getLwNum.py**: OPC UA 数据获取脚本，定时从工业设备读取数据
- **OpcUaClientProxy.py**: OPC UA 客户端代理类
- **opcua_addrs.py**: OPC UA 地址配置文件

## API 接口

### 请求/响应格式

**通用请求格式**:
```json
{
  "date": "2026-02-05",
  "session_id": "xxx"
}
```

**通用响应格式**:
```json
{
  "success": 200,
  "message": "操作成功",
  "data": { ... }
}
```

### 认证流程

```
1. 登录请求
   POST /api/login
   Body: { username, password }

2. 后端验证
   - 查询数据库验证用户
   - 使用 werkzeug.security.check_password_hash 验证密码
   - 生成随机 session_id
   - 将 session_id 写入 Redis（有效期 7 天）
   - 返回 session_id 和用户权限

3. 前端存储
   - 存储到 Vuex store
   - 存储到 localStorage

4. 后续请求
   - 每个请求携带 session_id
   - 后端从 Redis 验证会话有效性
```

### 排产流程

```
1. 生成排产计划
   POST /api/get_pc_data
   Body: { date, session_id }

2. 后端处理
   - 检查该日期是否已有排产计划
   - 如果有，删除未执行的旧计划
   - 调用 jrjpc_test.main(date) 生成新计划
   - 将计划写入数据库

3. 查询排产结果
   POST /api/query-jrjpx-data
   Body: { date, session_id }

4. 前端展示
   - 使用 Element Plus Table 展示排产计划
   - 支持在线编辑
   - 支持导出 Excel
```

### 数据同步流程

```
工业设备 (OPC UA)
  ↓
getLwNum.py 定时读取（APScheduler）
  ↓
写入 SQL Server 数据库
  ↓
Flask 后端查询数据库
  ↓
前端通过 Axios 获取数据
  ↓
ECharts 可视化展示
```

## 权限系统

### 权限类型

| 权限标识 | 描述 |
|---------|------|
| `view_main` | 查看首页 |
| `manage_users` | 管理用户 |
| `view_report_jrjxh` | 查看浸润剂消耗报表 |
| `view_report_lw` | 查看炉位数据报表 |
| `view_report_jrjpx` | 查看浸润剂排产报表 |
| `view_report_jrjconfig` | 查看浸润剂配置报表 |
| `view_report_dvcchange` | 查看低位槽更换报表 |
| `view_report_hbweight` | 查看合并配置重量报表 |
| `view_report_dsxh` | 查看吨丝消耗报表 |
| `view_report_xxhjrjxh` | 查看小循环浸润剂消耗 |
| `edit_all_columns` | 编辑所有列 |
| `edit_some_columns` | 编辑部分列 |
| `role_admin` | 管理员角色（拥有所有权限） |

### 权限验证机制

#### 前端路由守卫
在 `src/router/index.js` 中实现路由守卫，验证用户是否有访问权限：

```javascript
router.beforeEach((to, from, next) => {
  const session_id = localStorage.getItem('session_id')
  const userPermissions = store.state.permissions

  if (to.meta.permission) {
    if (userPermissions.includes(to.meta.permission)) {
      next()
    } else {
      next('/login')
    }
  } else {
    next()
  }
})
```

#### 后端 API 验证
每个 API 接口都验证 session_id 的有效性：

```python
def verify_session(request):
    session_id = request.json.get('session_id')
    if not redis.exists(session_id):
        return False
    return True
```

### 权限管理流程

1. **创建用户**: 分配用户名、密码和初始权限
2. **权限分配**: 管理员可为用户分配不同权限
3. **权限验证**:
   - 前端路由层验证
   - 前端按钮/操作层验证
   - 后端 API 层验证
4. **动态权限**: 根据权限动态显示/隐藏菜单和按钮

## 架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        客户端浏览器                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Vue 3 + Vite 前端应用                    │  │
│  │  ┌─────────┐  ┌──────────┐  ┌──────────────┐        │  │
│  │  │ 路由管理 │  │ Vuex Store │  │  Axios HTTP  │        │  │
│  │  └────┬────┘  └────┬─────┘  └──────┬───────┘        │  │
│  │       │            │                │                │  │
│  │  ┌────▼────────────▼────────────────▼──────────┐    │  │
│  │  │           页面组件层                            │    │  │
│  │  │ 登录页│首页│排产│配置│报表│用户管理              │  │
│  │  └──────────────────────────────────────────────┘    │  │
│  └──────────────────────┬───────────────────────────────┘  │
└─────────────────────────┼─────────────────────────────────┘
                          │ HTTP (端口 5173)
                          ↓
┌─────────────────────────────────────────────────────────────┐
│                    Vite 开发服务器                          │
│                    (代理转发到后端)                          │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP (端口 5000)
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   Flask 后端服务器                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              API 路由层 (43个接口)                     │  │
│  └──────────────────────┬───────────────────────────────┘  │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │              业务逻辑层                                │  │
│  │  认证 │ 排产算法 │ 数据处理 │ 权限管理                  │  │
│  └──────────────────────┬───────────────────────────────┘  │
└──────────────────────────┼─────────────────────────────────┘
         ┌────────────────┼────────────────┐
         │                │                │
         ↓                ↓                ↓
┌────────────────┐ ┌──────────────┐ ┌─────────────────┐
│ SQL Server DB  │ │ Redis 缓存   │ │ OPC UA 服务器   │
│                │ │              │ │                 │
│ - 用户表       │ │ - 会话缓存   │ │ - 炉位数据      │
│ - 权限表       │ │ (7天过期)    │ │ - 浸润剂品种    │
│ - 排产表       │ │              │ │ - 低位槽数据    │
│ - 消耗数据表   │ │              │ │                 │
└────────────────┘ └──────────────┘ └─────────────────┘
```

## 系统特点

1. **前后端分离**: Vue 3 + Flask，职责清晰，易于维护
2. **实时数据**: 通过 OPC UA 协议与工业设备实时对接
3. **自动排产**: 智能排产算法，自动生成生产计划
4. **权限管理**: 完善的 RBAC 权限系统，多维度权限控制
5. **数据可视化**: 使用 ECharts 展示多维数据，直观易懂
6. **模块化设计**: 功能模块清晰，易于扩展
7. **工业级**: 支持工业协议 OPC UA，适用于生产环境

## 注意事项

- `jrjpc_test` 排产算法模块为外部依赖，需要单独配置
- 数据库连接信息请根据实际环境修改
- OPC UA 服务器地址请根据实际设备配置
- Redis 服务器请确保正常运行
- 生产环境部署时请关闭 debug 模式

## 许可证

本项目仅供内部使用。
