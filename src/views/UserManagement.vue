<template>
    <div class="home-page">
        <NavBar />
        <div class="content">
            <h1>用户权限管理系统</h1>
            
            <el-tabs v-model="activeTab" type="card">
                <el-tab-pane label="用户管理" name="users">
                    <div class="tab-content">
                        <el-row :gutter="20" class="action-row">
                            <el-col :span="6">
                                <el-input 
                                    v-model="searchKeyword" 
                                    placeholder="搜索用户名" 
                                    prefix-icon="el-icon-search"
                                    clearable
                                ></el-input>
                            </el-col>
                            <el-col :span="6">
                                <el-button 
                                    type="primary" 
                                    @click="goToCreateUser"
                                >新增用户</el-button>
                            </el-col>
                        </el-row>
                        
                        <el-table 
                            :data="filteredUsers" 
                            style="width: 100%" 
                            border
                            stripe
                            highlight-current-row
                            header-cell-class-name="table-header" 
                        >
                            <el-table-column prop="username" label="用户名" width="180"></el-table-column>
                            <el-table-column label="用户类型" width="120">
                                <template v-slot="scope">
                                    <el-tag
                                        :type="getUserType(scope.row.permissions).type"
                                    >
                                        {{ getUserType(scope.row.permissions).label }}
                                    </el-tag>
                                </template>
                            </el-table-column>
                            <el-table-column label="操作" width="250">
                                <template v-slot="scope">
                                    <el-button 
                                        type="primary" 
                                        size="small"
                                        @click="openPermissionDialog(scope.row)"
                                    >权限配置</el-button>
                                    <el-button 
                                        type="danger" 
                                        size="small"
                                        @click="openPasswordDialog(scope.row)"
                                    >修改密码</el-button>
                                </template>
                            </el-table-column>
                        </el-table>
                    </div>
                </el-tab-pane>
                
                <el-tab-pane label="权限组管理" name="role-groups">
                    <div class="tab-content">
                        <el-alert
                            title="权限组可以便捷地将多个权限打包分配给用户，提高权限管理效率"
                            type="info"
                            :closable="false"
                            class="info-alert"
                        ></el-alert>
                        
                        <el-divider></el-divider>
                        
                        <el-row :gutter="20">
                            <el-col :span="8">
                                <el-card class="role-card">
                                    <div slot="header">
                                        <span>管理员</span>
                                    </div>
                                    <div class="role-content">
                                        <p>管理员拥有系统的全部权限，包括用户管理和所有页面的访问与编辑权限。</p>
                                        <div class="permissions-list">
                                            <el-tag size="small" v-for="perm in adminPermissions" :key="perm">{{ getPermissionLabel(perm) }}</el-tag>
                                        </div>
                                    </div>
                                </el-card>
                            </el-col>
                            
                            <el-col :span="8">
                                <el-card class="role-card">
                                    <div slot="header">
                                        <span>操作员</span>
                                    </div>
                                    <div class="role-content">
                                        <p>操作员可以查看大部分页面，但只能编辑部分数据。</p>
                                        <div class="permissions-list">
                                            <el-tag size="small" type="success" v-for="perm in operatorPermissions" :key="perm">{{ getPermissionLabel(perm) }}</el-tag>
                                        </div>
                                    </div>
                                </el-card>
                            </el-col>
                            
                            <el-col :span="8">
                                <el-card class="role-card">
                                    <div slot="header">
                                        <span>访客</span>
                                    </div>
                                    <div class="role-content">
                                        <p>访客只有查看权限，不能编辑任何数据。</p>
                                        <div class="permissions-list">
                                            <el-tag size="small" type="info" v-for="perm in viewerPermissions" :key="perm">{{ getPermissionLabel(perm) }}</el-tag>
                                        </div>
                                    </div>
                                </el-card>
                            </el-col>
                        </el-row>
                    </div>
                </el-tab-pane>
            </el-tabs>
            
            <!-- 权限配置弹窗 -->
            <el-dialog
                title="用户权限配置"
                v-model="permissionDialogVisible"
                :visible.sync="permissionDialogVisible"
                width="60%"
                class="permission-dialog"
            >
                <div v-if="currentUser">
                    <h3>为用户 "{{ currentUser.username }}" 配置权限</h3>
                    
                    <el-divider content-position="left">快速设置</el-divider>
                    <el-row :gutter="20" class="quick-assign">
                        <el-col :span="24">
                            <el-radio-group v-model="selectedRoleGroup" @change="applyRolePermissions">
                                <el-radio-button label="admin">管理员</el-radio-button>
                                <el-radio-button label="operator">操作员</el-radio-button>
                                <el-radio-button label="viewer">访客</el-radio-button>
                            </el-radio-group>
                        </el-col>
                    </el-row>
                    
                    <el-divider content-position="left">页面访问权限</el-divider>
                    <el-checkbox-group v-model="tempUserPermissions.pages">
                        <el-row :gutter="20">
                            <el-col :span="6" v-for="perm in pagePermissions" :key="perm.value">
                                <el-checkbox :label="perm.value" :disabled="isPermissionDisabled(perm.value, 'page')">{{ perm.label }}</el-checkbox>
                            </el-col>
                        </el-row>
                    </el-checkbox-group>
                    
                    <el-divider content-position="left">报表访问权限</el-divider>
                    <el-checkbox-group v-model="tempUserPermissions.reports">
                        <el-row :gutter="20">
                            <el-col :span="6" v-for="perm in reportPermissions" :key="perm.value">
                                <el-checkbox :label="perm.value" :disabled="isPermissionDisabled(perm.value, 'report')">{{ perm.label }}</el-checkbox>
                            </el-col>
                        </el-row>
                    </el-checkbox-group>
                    
                    <el-divider content-position="left">操作权限</el-divider>
                    <el-checkbox-group v-model="tempUserPermissions.actions">
                        <el-row :gutter="20">
                            <el-col :span="6" v-for="perm in actionPermissions" :key="perm.value">
                                <el-checkbox :label="perm.value" :disabled="isPermissionDisabled(perm.value, 'action')">{{ perm.label }}</el-checkbox>
                            </el-col>
                        </el-row>
                    </el-checkbox-group>
                    
                    <el-divider content-position="left">报表列编辑权限</el-divider>
                    <el-collapse accordion style="margin-left: 5%">
                        <el-collapse-item v-if="tempUserPermissions.reports.includes('view_report_jrjxh')" style="width: 1000px;" title="浸润剂结余和消耗表格" name="jrjxh-report" :disabled="this.selectedRoleGroup === 'viewer'">
                            <el-checkbox-group v-model="tempUserPermissions.columns.jrjxh">
                                <el-row :gutter="20">
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_jrj_name" :disabled="isPermissionDisabled('edit_jrjxh_jrj_name', 'column')">浸润剂品种</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_day_data" :disabled="isPermissionDisabled('edit_jrjxh_day_data', 'column')">白班数据</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_night_data" :disabled="isPermissionDisabled('edit_jrjxh_night_data', 'column')">晚班数据</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_lw_today" :disabled="isPermissionDisabled('edit_jrjxh_lw_today', 'column')">今日炉位数量</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_jrj_pzxs" :disabled="isPermissionDisabled('edit_jrjxh_jrj_pzxs', 'column')">配置系数</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_suggest_config" :disabled="isPermissionDisabled('edit_jrjxh_suggest_config', 'column')">实际配置重量</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjxh_available_time" :disabled="isPermissionDisabled('edit_jrjxh_available_time', 'column')">剩余可用时间</el-checkbox>
                                    </el-col>
                                </el-row>
                            </el-checkbox-group>
                        </el-collapse-item>
                        <el-collapse-item v-if="tempUserPermissions.reports.includes('view_report_jrjconfig')" style="width: 1000px;" title="浸润剂配置时间和优先级表格" name="jrjconfig-report" :disabled="this.selectedRoleGroup === 'viewer'">
                            <el-checkbox-group v-model="tempUserPermissions.columns.jrjconfig">
                                <el-row :gutter="20">
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjconfig_number" :disabled="isPermissionDisabled('edit_jrjconfig_number', 'column')">浸润剂编号</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjconfig_jrj_name" :disabled="isPermissionDisabled('edit_jrjconfig_jrj_name', 'column')">浸润剂品种</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjconfig_jrj_pzsj" :disabled="isPermissionDisabled('edit_jrjconfig_jrj_pzsj', 'column')">配置时间</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjconfig_jrj_pzxs" :disabled="isPermissionDisabled('edit_jrjconfig_jrj_pzxs', 'column')">配置系数</el-checkbox>
                                    </el-col>
                                    <!-- <el-col :span="8">
                                        <el-checkbox label="edit_jrjconfig_jrj_yxj" :disabled="isPermissionDisabled('edit_jrjconfig_jrj_yxj', 'column')">优先级</el-checkbox>
                                    </el-col> -->
                                </el-row>
                            </el-checkbox-group>
                        </el-collapse-item>
                        <el-collapse-item v-if="tempUserPermissions.reports.includes('view_report_lw')" style="width: 1000px;" title="炉位数据表格" name="jrjlw-report" :disabled="this.selectedRoleGroup === 'viewer'">
                            <el-checkbox-group v-model="tempUserPermissions.columns.jrjlw">
                                <el-row :gutter="20">
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjlw_jrj_name" :disabled="isPermissionDisabled('edit_jrjlw_jrj_name', 'column')">浸润剂品种</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjlw_lw_today" :disabled="isPermissionDisabled('edit_jrjlw_lw_today', 'column')">今日炉位数量</el-checkbox>
                                    </el-col>
                                </el-row>
                            </el-checkbox-group>
                        </el-collapse-item>
                        <el-collapse-item v-if="tempUserPermissions.reports.includes('view_report_dvcchange')" style="width: 1000px;" title="低位槽储槽更换表" name="dvcChange-report" :disabled="this.selectedRoleGroup === 'viewer'">
                            <el-checkbox-group v-model="tempUserPermissions.columns.dvcChange">
                                <el-row :gutter="20">
                                    <el-col :span="8">
                                        <el-checkbox label="edit_dvcChange_source_dvc" :disabled="isPermissionDisabled('edit_dvcChange_source_dvc', 'column')">原储罐</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_dvcChange_target_dvc" :disabled="isPermissionDisabled('edit_dvcChange_target_dvc', 'column')">目标储罐</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_dvcChange_jrj_name" :disabled="isPermissionDisabled('edit_dvcChange_jrj_name', 'column')">浸润剂品种</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_dvcChange_jrj_line" :disabled="isPermissionDisabled('edit_dvcChange_jrj_line', 'column')">产线</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_dvcChange_change_time" :disabled="isPermissionDisabled('edit_dvcChange_change_time', 'column')">更改时间</el-checkbox>
                                    </el-col>
                                </el-row>
                            </el-checkbox-group>
                        </el-collapse-item>
                        <el-collapse-item v-if="tempUserPermissions.reports.includes('view_report_jrjpx')" style="width: 1000px;" title="浸润剂排产顺序指导表格" name="jrjpx-report" :disabled="this.selectedRoleGroup === 'viewer'">
                            <el-checkbox-group v-model="tempUserPermissions.columns.jrjpx">
                                <el-row :gutter="20">
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_dvc_number" :disabled="isPermissionDisabled('edit_jrjpx_dvc_number', 'column')">低位槽编号</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_pzg_number" :disabled="isPermissionDisabled('edit_jrjpx_pzg_number', 'column')">配制罐编号</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_jiaoliao_weight" :disabled="isPermissionDisabled('edit_jrjpx_jiaoliao_weight', 'column')">配置重量</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_jiaoliao_start" :disabled="isPermissionDisabled('edit_jrjpx_jiaoliao_start', 'column')">配置开始时间</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_jiaoliao_end" :disabled="isPermissionDisabled('edit_jrjpx_jiaoliao_end', 'column')">配置结束时间</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_jiaoliao_time" :disabled="isPermissionDisabled('edit_jrjpx_jiaoliao_time', 'column')">配料持续时间</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_start_weight" :disabled="isPermissionDisabled('edit_jrjpx_start_weight', 'column')">配置起始重量</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_jrj_xjy" :disabled="isPermissionDisabled('edit_jrjpx_jrj_xjy', 'column')">新旧油</el-checkbox>
                                    </el-col>
                                    <el-col :span="8">
                                        <el-checkbox label="edit_jrjpx_jiaoliao_status" :disabled="isPermissionDisabled('edit_jrjpx_jiaoliao_status', 'column')">加料完成状态</el-checkbox>
                                    </el-col>
                                </el-row>
                            </el-checkbox-group>
                        </el-collapse-item>
                        <el-collapse-item v-if="tempUserPermissions.reports.includes('view_report_hbweight')" style="width: 1000px;" title="合并配置重量表格" name="hbweight-report" :disabled="this.selectedRoleGroup === 'viewer'">
                            <el-checkbox-group v-model="tempUserPermissions.columns.hbweight">
                                <el-row :gutter="20">
                                    <el-col :span="8">
                                        <el-checkbox label="edit_hbweight_weight" :disabled="isPermissionDisabled('edit_hbweight_weight', 'column')">合并配置重量</el-checkbox>
                                    </el-col>
                                </el-row>
                            </el-checkbox-group>
                        </el-collapse-item>
                    </el-collapse>
                </div>
                
                <div slot="footer" class="dialog-footer">
                    <el-button @click="permissionDialogVisible = false">取消</el-button>
                    <el-button type="primary" @click="saveUserPermissions">保存</el-button>
                </div>
            </el-dialog>
            
            <!-- 修改密码弹窗 -->
            <el-dialog 
                title="修改密码" 
                v-model="passwordDialogVisible"
                :visible.sync="passwordDialogVisible"
                width="40%"
            >
                <el-form :model="passwordForm" :rules="passwordRules" ref="passwordForm" label-width="100px">
                    <el-form-item label="新密码" prop="newPassword">
                        <el-input 
                            type="password" 
                            v-model="passwordForm.newPassword"
                            show-password
                        ></el-input>
                    </el-form-item>
                    <el-form-item label="确认密码" prop="confirmPassword">
                        <el-input 
                            type="password" 
                            v-model="passwordForm.confirmPassword"
                            show-password
                        ></el-input>
                    </el-form-item>
                </el-form>
                <div slot="footer" class="dialog-footer">
                    <el-button @click="passwordDialogVisible = false">取消</el-button>
                    <el-button type="primary" @click="updatePassword">保存</el-button>
                </div>
            </el-dialog>
        </div>
    </div>
</template>        

<script>
import { ElMessage } from 'element-plus';
import axios from '@/axios';
import NavBar from '@/components/NavBar.vue';
import { useStore } from 'vuex';
import { compileScript } from 'vue/compiler-sfc';

export default {
  name: 'UserManagement',
  components: {
    NavBar,
  },
  data() {
    const validatePassword = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请输入密码'));
      } else if (value.length < 6) {
        callback(new Error('密码长度不能小于6位'));
      } else {
        callback();
      }
    };
    
    const validateConfirmPassword = (rule, value, callback) => {
      if (value === '') {
        callback(new Error('请再次输入密码'));
      } else if (value !== this.passwordForm.newPassword) {
        callback(new Error('两次输入密码不一致'));
      } else {
        callback();
      }
    };
    
    return {
      activeTab: 'users',
      users: [], // 用户列表
      searchKeyword: '',
      currentUser: null,
      permissionDialogVisible: false,
      passwordDialogVisible: false,
      selectedRoleGroup: 'custom',
      
      // 分组权限模板
      adminPermissions: [
        'view_report_jrjxh','view_report_lw','view_report_jrjpx','view_report_jrjconfig','view_report_dvcchange','view_report_hbweight',
        'manage_users', 'manage_permissions','create_user','delete_user',
        'edit_all_columns'
      ],
      operatorPermissions: [
        'view_report_jrjxh','view_report_lw','view_report_jrjpx','view_report_jrjconfig','view_report_dvcchange','view_report_hbweight',
        'edit_some_columns','edit_all_columns'  
      ],
      viewerPermissions: [
        'view_report_jrjxh','view_report_lw','view_report_jrjpx','view_report_jrjconfig','view_report_dvcchange','view_report_hbweight'
      ],
      
      // 页面权限列表
      pagePermissions: [
        { value: 'manage_users', label: '用户权限管理' },
      ],
      
      // 报表访问权限
      reportPermissions: [
        { value: 'view_report_jrjxh', label: '浸润剂消耗报表'},
        { value: 'view_report_lw', label: '炉位数据报表'},
        { value: 'view_report_jrjpx', label: '浸润剂排产报表'},
        { value: 'view_report_jrjconfig', label: '浸润剂配置报表'},
        { value: 'view_report_dvcchange', label: '低位槽更换报表'},
        { value: 'view_report_hbweight', label: '合并配置重量报表'}
      ],
      
      // 操作权限列表
      actionPermissions: [
        { label: '管理用户', value: 'manage_permissions' },
        { label: '创建用户', value: 'create_user' },
        { label: '删除用户', value: 'delete_user' },
      ],
      
      // 临时存储用户权限
      tempUserPermissions: {
        pages: [],
        actions: [],
        reports: [],
        columns: {
          jrjxh: [],
          jrjconfig: [],
          jrjpx: [],
          jrjlw: [],
          dvcChange: [],
          hbweight: []
        }
      },
      
      // 密码表单
      passwordForm: {
        userId: '',
        newPassword: '',
        confirmPassword: ''
      },
      
      // 密码验证规则
      passwordRules: {
        newPassword: [
          { required: true, message: '请输入新密码', trigger: 'blur' },
          { validator: validatePassword, trigger: 'blur' }
        ],
        confirmPassword: [
          { required: true, message: '请再次输入密码', trigger: 'blur' },
          { validator: validateConfirmPassword, trigger: 'blur' }
        ]
      }
    };
  },
  computed: {
    filteredUsers() {
      if (!this.searchKeyword) {
        return this.users;
      }
      return this.users.filter(user => 
        user.username.toLowerCase().includes(this.searchKeyword.toLowerCase())
      );
    }
  },
  created() {
    this.checkLogin();
    this.fetchUsers();
  },
  methods: {
    // 登录检查方法
    checkLogin() {
      const isLoggedIn = !!localStorage.getItem('session_id');
      if (!isLoggedIn) {
        this.$router.push('/');
      }
      
      // 检查是否有权限访问此页面(不使用setup中的store)
      const userPermissions = JSON.parse(localStorage.getItem('permissions')) || [];
      if (!userPermissions.includes('manage_users')) {
        ElMessage.error('您没有权限访问此页面');
        this.$router.push('/overview');
      }
    },
    
    // 获取用户列表
    async fetchUsers() {
      try {
        console.log('获取用户列表...');
        const response = await axios.get('/api/users');
        console.log('用户列表响应:', response.data);
        this.users = response.data.users;
      } catch (error) {
        console.error('获取用户列表失败:', error);
        ElMessage.error('获取用户列表失败');
      }
    },
    
    // 根据权限判断用户类型
    getUserType(permissions) {
      // console.log("判断用户类型",permissions)
      // 首先检查是否有角色标识
      if (permissions.includes('role_admin')) {
        return { label: '管理员', type: 'danger' };
      }
      
      if (permissions.includes('role_operator')) {
        return { label: '操作员', type: 'success' };
      }
      
      if (permissions.includes('role_viewer')) {
        return { label: '访客', type: 'info' };
      }
      
      // 兼容旧数据：如果没有角色标识，使用权限集合判断
      const isAdmin = this.adminPermissions.every(perm => permissions.includes(perm));
      if (isAdmin) {
        return { label: '管理员', type: 'danger' };
      }
      
      const isOperator = this.operatorPermissions.every(perm => permissions.includes(perm));
      if (isOperator) {
        return { label: '操作员', type: 'success' };
      }
      
      // 默认为访客
      return { label: '访客', type: 'info' };
    },
    
    // 获取权限的显示名称
    getPermissionLabel(perm) {
      const pagePermission = this.pagePermissions.find(p => p.value === perm);
      if (pagePermission) return pagePermission.label;
      
      const actionPermission = this.actionPermissions.find(p => p.value === perm);
      if (actionPermission) return actionPermission.label;
      
      return perm;
    },
    
    // 打开创建用户页面
    goToCreateUser() {
      this.$router.push('/createuser');
    },
    
    // 打开权限配置弹窗
    openPermissionDialog(user) {
      console.log('打开权限配置对话框:', user);
      this.currentUser = JSON.parse(JSON.stringify(user));  // 深拷贝避免直接引用
      this.resetTempPermissions();
      
      // 解析用户当前权限
      user.permissions.forEach(perm => {
        console.log("解析用户权限：", perm)
        if (this.isPagePermission(perm)) {
          this.tempUserPermissions.pages.push(perm);
        } else if (this.isActionPermission(perm)) {
          this.tempUserPermissions.actions.push(perm);
        } else if (this.isReportPermission(perm)) {
            this.tempUserPermissions.reports.push(perm);
        } else if (perm.startsWith('edit_')) {
          const columnPerm = perm;
          // 解析列权限
          if (perm.includes('jrjxh_')){
            this.tempUserPermissions.columns.jrjxh.push(columnPerm);
          } else if (perm.includes('jrjconfig_')){
            this.tempUserPermissions.columns.jrjconfig.push(columnPerm);
          } else if (perm.includes('jrjpx_')){
            this.tempUserPermissions.columns.jrjpx.push(columnPerm);
          } else if (perm.includes('jrjlw_')){
            this.tempUserPermissions.columns.jrjlw.push(columnPerm);
          } else if (perm.includes('dvcChange_')){
            this.tempUserPermissions.columns.dvcChange.push(columnPerm);
          } else if (perm.includes('hbweight_')){
            this.tempUserPermissions.columns.hbweight.push(columnPerm);
          }
            
        }
      });
      
      // 检测用户角色组
      this.detectUserRoleGroup();
      
      // 显示对话框
      this.permissionDialogVisible = true;
    },
    
    // 检测用户当前的角色组
    detectUserRoleGroup() {
      const userPermissions = this.currentUser.permissions;
      
      // 首先检查是否有角色标识
      if (userPermissions.includes('role_admin')) {
        this.selectedRoleGroup = 'admin';
        return;
      }
      
      if (userPermissions.includes('role_operator')) {
        this.selectedRoleGroup = 'operator';
        return;
      }
      
      if (userPermissions.includes('role_viewer')) {
        this.selectedRoleGroup = 'viewer';
        return;
      }
      
      // 兼容旧数据：如果没有角色标识，使用权限集合判断
      const permissionSet = [...this.tempUserPermissions.pages, ...this.tempUserPermissions.actions, ...this.tempUserPermissions.reports];
      
      if (this.adminPermissions.every(perm => permissionSet.includes(perm))) {
        this.selectedRoleGroup = 'admin';
      } else if (this.operatorPermissions.every(perm => permissionSet.includes(perm))) {
        this.selectedRoleGroup = 'operator';
      } else if (this.viewerPermissions.every(perm => permissionSet.includes(perm))) {
        this.selectedRoleGroup = 'viewer';
      } else {
        // 默认为访客
        this.selectedRoleGroup = 'viewer';
      }
    },
    
    // 重置临时权限
    resetTempPermissions() {
      this.tempUserPermissions = {
        pages: [],
        actions: [],
        reports: [],
        columns: {
          jrjxh: [],
          jrjconfig: [],
          jrjpx: [],
          jrjlw: [],
          dvcChange: [],
          hbweight: []
        }
      };
    },
    
    // 判断是否为页面权限
    isPagePermission(perm) {
      return this.pagePermissions.some(p => p.value === perm);
    },
    
    // 判断是否为操作权限
    isActionPermission(perm) {
      return this.actionPermissions.some(p => p.value === perm);
    },
    
    // 判断是否为报表权限
    isReportPermission(perm) {
      return this.reportPermissions.some(p => p.value === perm);
    },
    
    // 应用角色组权限
    applyRolePermissions(role) {
      this.resetTempPermissions();
      
      if (role === 'admin') {
        // 管理员拥有所有页面访问权限和操作权限
        this.tempUserPermissions.pages = this.adminPermissions.filter(perm => this.isPagePermission(perm));
        this.tempUserPermissions.actions = this.adminPermissions.filter(perm => this.isActionPermission(perm));
        this.tempUserPermissions.reports = this.reportPermissions.map(p => p.value);
        // 管理员拥有所有报表编辑权限
        this.tempUserPermissions.columns.jrjxh = [
          'edit_jrjxh_jrj_name', 'edit_jrjxh_day_data', 'edit_jrjxh_night_data', 
          'edit_jrjxh_lw_today', 'edit_jrjxh_jrj_pzxs', 'edit_jrjxh_suggest_config', 'edit_jrjxh_available_time'
        ];
        this.tempUserPermissions.columns.jrjconfig = [
          'edit_jrjconfig_number', 'edit_jrjconfig_jrj_name', 'edit_jrjconfig_jrj_pzsj', 'edit_jrjconfig_jrj_pzxs'
        ];
        this.tempUserPermissions.columns.jrjpx = [
          'edit_jrjpx_dvc_number', 'edit_jrjpx_pzg_number', 'edit_jrjpx_jiaoliao_weight', 'edit_jrjpx_jiaoliao_start',
          'edit_jrjpx_jiaoliao_end', 'edit_jrjpx_jiaoliao_time', 'edit_jrjpx_start_weight', 'edit_jrjpx_jrj_xjy', 'edit_jrjpx_jiaoliao_status'
        ];
        this.tempUserPermissions.columns.jrjlw = ['edit_jrjlw_jrj_name', 'edit_jrjlw_lw_today']
        this.tempUserPermissions.columns.dvcChange = [
          'edit_dvcChange_source_dvc', 'edit_dvcChange_target_dvc', 'edit_dvcChange_jrj_name', 'edit_dvcChange_jrj_line', 'edit_dvcChange_change_time'
        ]
        this.tempUserPermissions.columns.hbweight = ['edit_hbweight_weight']
      } else if (role === 'operator') {
        // 操作员拥有部分页面访问权限，但没有用户管理权限
        this.tempUserPermissions.pages = this.operatorPermissions.filter(perm => this.isPagePermission(perm));
        this.tempUserPermissions.actions = this.operatorPermissions.filter(perm => this.isActionPermission(perm));
        this.tempUserPermissions.reports = this.reportPermissions.map(p => p.value);
        // 操作员拥有所有报表编辑权限
        this.tempUserPermissions.columns.jrjxh = [
          'edit_jrjxh_jrj_name', 'edit_jrjxh_day_data', 'edit_jrjxh_night_data', 
          'edit_jrjxh_lw_today', 'edit_jrjxh_jrj_pzxs', 'edit_jrjxh_suggest_config', 'edit_jrjxh_available_time'
        ];
        this.tempUserPermissions.columns.jrjconfig = [
          'edit_jrjconfig_number', 'edit_jrjconfig_jrj_name', 'edit_jrjconfig_jrj_pzsj', 'edit_jrjconfig_jrj_pzxs'
        ];
        this.tempUserPermissions.columns.jrjpx = [
          'edit_jrjpx_dvc_number', 'edit_jrjpx_pzg_number', 'edit_jrjpx_jiaoliao_weight', 'edit_jrjpx_jiaoliao_start',
          'edit_jrjpx_jiaoliao_end', 'edit_jrjpx_jiaoliao_time', 'edit_jrjpx_start_weight', 'edit_jrjpx_jrj_xjy', 'edit_jrjpx_jiaoliao_status'
        ];
        this.tempUserPermissions.columns.jrjlw = ['edit_jrjlw_jrj_name', 'edit_jrjlw_lw_today']
        this.tempUserPermissions.columns.dvcChange = [
          'edit_dvcChange_source_dvc', 'edit_dvcChange_target_dvc', 'edit_dvcChange_jrj_name', 'edit_dvcChange_jrj_line', 'edit_dvcChange_change_time'
        ]
        this.tempUserPermissions.columns.hbweight = ['edit_hbweight_weight']
      } else if (role === 'viewer') {
        // 访客只有页面访问权限
        this.tempUserPermissions.pages = this.viewerPermissions.filter(perm => this.isPagePermission(perm));
        this.tempUserPermissions.reports = this.reportPermissions.map(p => p.value);
      }
    },
    
    // 根据当前选择的角色判断权限是否禁用
    isPermissionDisabled(permission, type) {
      // 管理员可以编辑所有权限
      if (this.selectedRoleGroup === 'admin') {
        return false;
      }
      
      // 操作员只能编辑部分页面访问权限和报表编辑权限，不能编辑操作权限
      if (this.selectedRoleGroup === 'operator') {
        // 禁止操作员编辑操作权限
        if (type === 'action') {
          return true;
        }
        
        // 禁止操作员编辑权限管理页面的访问权限
        if (type === 'page' && (permission === 'manage_users')) {
          return true;
        }
        
        return false;
      }
      
      // 访客只能编辑部分页面访问权限，不能编辑操作权限和报表权限
      if (this.selectedRoleGroup === 'viewer') {
        // 禁止访客编辑操作权限
        if (type === 'action') {
          return true;
        }
        
        // 禁止访客编辑权限管理页面的访问权限
        if (type === 'page' && (permission === 'manage_users')) {
          return true;
        }
        
        // 禁止访客编辑报表权限
        if (this.tempUserPermissions.columns && permission.startsWith('edit_')) {
          return true;
        }
        
        return false;
      }
      
      return false;
    },
    
    // 保存用户权限
    async saveUserPermissions() {
      if (!this.currentUser) return;
      console.log("保存用户权限：",this.currentUser)
      
      // 添加角色标识
      let roleIdentifiers = [];
      if (this.selectedRoleGroup === 'admin') {
        roleIdentifiers.push('role_admin');
      } else if (this.selectedRoleGroup === 'operator') {
        roleIdentifiers.push('role_operator');
      } else if (this.selectedRoleGroup === 'viewer') {
        roleIdentifiers.push('role_viewer');
      }
      
      // 合并所有权限
      const allPermissions = [
        ...this.tempUserPermissions.pages,
        ...this.tempUserPermissions.actions,
        ...this.tempUserPermissions.reports,
        ...roleIdentifiers
      ];
      
      // 添加列级权限
      this.tempUserPermissions.columns.jrjxh.forEach(columnPerm => {
        allPermissions.push(columnPerm);
      });

      this.tempUserPermissions.columns.jrjconfig.forEach(columnPerm => {
        allPermissions.push(columnPerm);
      });

      this.tempUserPermissions.columns.jrjpx.forEach(columnPerm => {
        allPermissions.push(columnPerm);
      });

      this.tempUserPermissions.columns.jrjlw.forEach(columnPerm => {
        allPermissions.push(columnPerm);
      });

      this.tempUserPermissions.columns.dvcChange.forEach(columnPerm => {
        allPermissions.push(columnPerm);
      });

      this.tempUserPermissions.columns.hbweight.forEach(columnPerm => {
        allPermissions.push(columnPerm);
      });
      
      try {
        await axios.post(`/api/users/${this.currentUser.id}/permissions`, { 
          permissions: allPermissions 
        });
        
        // 更新本地数据
        const userIndex = this.users.findIndex(u => u.id === this.currentUser.id);
        if (userIndex !== -1) {
          this.users[userIndex].permissions = allPermissions;
        }
        
        ElMessage.success('权限保存成功');
        this.permissionDialogVisible = false;
      } catch (error) {
        console.error('保存权限失败:', error);
        ElMessage.error('保存权限失败');
      }
    },
    
    // 打开修改密码弹窗
    openPasswordDialog(user) {
      console.log('打开修改密码对话框:', user);
      this.passwordForm.userId = user.id;
      this.passwordForm.newPassword = '';
      this.passwordForm.confirmPassword = '';
      
      // 显示对话框
      this.passwordDialogVisible = true;
    },
    
    // 更新密码
    async updatePassword() {
      this.$refs.passwordForm.validate(async (valid) => {
        if (!valid) return;
        
        try {
          await axios.post(`/api/users/${this.passwordForm.userId}/password`, { 
            password: this.passwordForm.newPassword 
          });
          
          ElMessage.success('密码修改成功');
          this.passwordDialogVisible = false;
        } catch (error) {
          console.error('密码修改失败:', error);
          ElMessage.error('密码修改失败');
        }
      });
    }
  }
};
</script>

<style scoped>
.home-page {
  display: flex;
}

.content {
  flex-grow: 1;
  padding: 20px;
  background-color: #f5f5f5;
}

h1 {
  margin-bottom: 20px;
  text-align: center;
  color: #409EFF;
}

.tab-content {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.action-row {
  margin-bottom: 20px;
}

.role-card {
  height: 100%;
  margin-bottom: 20px;
}

.role-content {
  height: 200px;
  overflow-y: auto;
}

.permissions-list {
  margin-top: 10px;
}

.permissions-list .el-tag {
  margin: 3px;
}

.info-alert {
  margin-bottom: 20px;
}

.quick-assign {
  margin-bottom: 20px;
}

.permission-dialog .el-checkbox {
  margin-bottom: 10px;
}

.dialog-footer {
  text-align: right;
}


/* 兼容不同版本的Vue */
:deep(.el-table th),
:deep(.el-table td) {
  text-align: center !important;
}

/* 添加表头样式 */
:deep(.el-table__header) {
  display: inline-block;
}

:deep(.cell) {
  text-align: center !important;
}

/* 直接样式 */
.el-table th, .el-table td {
  text-align: center !important;
}

.el-table .cell {
  text-align: center !important;
}
</style>
  