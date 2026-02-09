<template>
    <div class="home-page">
      <NavBar />
      <div class="content">
        <h1>创建新用户</h1>
        <el-form :model="userForm" ref="userForm" label-width="120px" class="user-form" :rules="formRules">
          <el-form-item label="用户名" prop="username">
            <el-input v-model="userForm.username" placeholder="请输入用户名"></el-input>
          </el-form-item>
          <el-form-item label="密码" prop="password">
            <el-input type="password" v-model="userForm.password" placeholder="请输入密码" show-password></el-input>
          </el-form-item>
          <el-form-item label="确认密码" prop="confirmPassword">
            <el-input type="password" v-model="userForm.confirmPassword" placeholder="请确认密码" show-password></el-input>
          </el-form-item>
          
          <el-form-item label="用户角色">
            <el-radio-group v-model="selectedRoleGroup" @change="applyRolePermissions">
              <el-radio-button label="admin">管理员</el-radio-button>
              <el-radio-button label="operator">操作员</el-radio-button>
              <el-radio-button label="viewer">访客</el-radio-button>
            </el-radio-group>
          </el-form-item>
          
          <el-divider content-position="left">页面访问权限</el-divider>
          <el-form-item label="页面权限">
            <el-checkbox-group v-model="tempUserPermissions.pages">
              <el-row :gutter="20">
                <el-col :span="8" v-for="perm in pagePermissions" :key="perm.value">
                  <el-checkbox :label="perm.value" :disabled="isPermissionDisabled(perm.value, 'page')">{{ perm.label }}</el-checkbox>
                </el-col>
              </el-row>
            </el-checkbox-group>
          </el-form-item>
          
          <el-divider content-position="left">操作权限</el-divider>
          <el-form-item label="操作权限">
            <el-checkbox-group v-model="tempUserPermissions.actions">
              <el-row :gutter="20">
                <el-col :span="8" v-for="perm in actionPermissions" :key="perm.value">
                  <el-checkbox :label="perm.value" :disabled="isPermissionDisabled(perm.value, 'action')">{{ perm.label }}</el-checkbox>
                </el-col>
              </el-row>
            </el-checkbox-group>
          </el-form-item>
          
          <el-divider content-position="left">报表编辑权限</el-divider>
          <el-form-item label="报表权限">
            <el-collapse accordion>
              <el-collapse-item style="width: 680px;" title="浸润剂结余和消耗表格" name="jrjxh-report" :disabled="this.selectedRoleGroup === 'viewer'">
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
              <el-collapse-item style="width: 680px;" title="浸润剂配置时间和优先级表格" name="jrjconfig-report" :disabled="this.selectedRoleGroup === 'viewer'">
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
              <!-- <el-collapse-item style="width: 680px;" title="浸润剂品种-炉位数量关系表" name="jrjlw-report" :disabled="this.selectedRoleGroup === 'viewer'">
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
              </el-collapse-item> -->
              <el-collapse-item style="width: 680px;" title="低位槽储槽更换表" name="dvcChange-report" :disabled="this.selectedRoleGroup === 'viewer'">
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
              <el-collapse-item style="width: 680px;" title="浸润剂排产顺序指导表格" name="jrjpx-report" :disabled="this.selectedRoleGroup === 'viewer'">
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
            </el-collapse>
          </el-form-item>
          
          <el-form-item>
            <el-button type="primary" @click="createUser">创建用户</el-button>
            <el-button @click="goBack">返回</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </template>
  
  <script>
  import { ElMessage } from 'element-plus';
  import axios from '@/axios';
  import NavBar from '@/components/NavBar.vue';
  
  export default {
    name: 'CreateUser',
    components: {
      NavBar,
    },
    data() {
      const validateUsername = (rule, value, callback) => {
        if (!value) {
          return callback(new Error('请输入用户名'));
        }
        callback();
      };
      
      const validatePassword = (rule, value, callback) => {
        if (!value) {
          return callback(new Error('请输入密码'));
        }
        if (value.length < 6) {
          return callback(new Error('密码长度不能小于6个字符'));
        }
        callback();
      };
      
      const validateConfirmPassword = (rule, value, callback) => {
        if (!value) {
          return callback(new Error('请确认密码'));
        }
        if (value !== this.userForm.password) {
          return callback(new Error('两次输入的密码不一致'));
        }
        callback();
      };
      
      return {
        selectedRoleGroup: 'viewer', // 默认为查看者角色
        userForm: {
          username: '',
          password: '',
          confirmPassword: '',
          permissions: []
        },
        formRules: {
          username: [
            { required: true, message: '请输入用户名', trigger: 'blur' },
            { validator: validateUsername, trigger: 'blur' }
          ],
          password: [
            { required: true, message: '请输入密码', trigger: 'blur' },
            { validator: validatePassword, trigger: 'blur' }
          ],
          confirmPassword: [
            { required: true, message: '请确认密码', trigger: 'blur' },
            { validator: validateConfirmPassword, trigger: 'blur' }
          ]
        },
        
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
          { value: 'view_report_jrjxh', label: '浸润剂消耗报表'},
          { value: 'view_report_lw', label: '炉位数据报表'},
          { value: 'view_report_jrjpx', label: '浸润剂排产报表'},
          { value: 'view_report_jrjconfig', label: '浸润剂配置报表'},
          { value: 'view_report_dvcchange', label: '低位槽更换报表'},
          { value: 'view_report_hbweight', label: '合并配置重量报表'},
          { label: '权限管理', value: 'manage_users' },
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
          columns: {
            jrjxh: [],
            jrjconfig: [],
            jrjpx: [],
            jrjlw: [],
            dvcChange: []
          }
        }
      };
    },
    created() {
      this.checkLogin();
      this.applyRolePermissions(this.selectedRoleGroup);
    },
    methods: {
      // 登录检查
      checkLogin() {
        const isLoggedIn = !!localStorage.getItem('session_id');
        if (!isLoggedIn) {
          this.$router.push('/');
        }
      },
      
      // 返回用户管理页面
      goBack() {
        this.$router.push('/usermanagement');
      },
      
      // 重置临时权限
      resetTempPermissions() {
        this.tempUserPermissions = {
          pages: [],
          actions: [],
          columns: {
            jrjxh: [],
            jrjconfig: [],
            jrjpx: [],
            jrjlw: [],
            dvcChange: []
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
      
      // 应用角色组权限
      applyRolePermissions(role) {
        this.resetTempPermissions();
        
        if (role === 'admin') {
          // 管理员拥有所有页面访问权限和操作权限
          this.tempUserPermissions.pages = this.adminPermissions.filter(perm => this.isPagePermission(perm));
          this.tempUserPermissions.actions = this.adminPermissions.filter(perm => this.isActionPermission(perm));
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
          this.tempUserPermissions.columns.jrjlw = ['edit_jrjlw_jrj_name', 'edit_jrjlw_lw_today'];
          this.tempUserPermissions.columns.dvcChange = [
          'edit_dvcChange_source_dvc', 'edit_dvcChange_target_dvc', 'edit_dvcChange_jrj_name', 'edit_dvcChange_jrj_line', 'edit_dvcChange_change_time'
          ]
        } else if (role === 'operator') {
          // 操作员拥有除权限管理外的所有页面访问权限
          this.tempUserPermissions.pages = this.operatorPermissions.filter(perm => 
            this.isPagePermission(perm) && perm !== 'manage_users'
          );
          // 操作员没有操作权限
          this.tempUserPermissions.actions = [];
          // 操作员拥有部分报表编辑权限
          this.tempUserPermissions.columns.jrjxh = [];
          this.tempUserPermissions.columns.jrjconfig = [];
          this.tempUserPermissions.columns.jrjpx = [];
          this.tempUserPermissions.columns.jrjlw = [];
          this.tempUserPermissions.columns.dvcChange = [];
        } else if (role === 'viewer') {
          // 访客拥有除权限管理外的基本页面访问权限
          this.tempUserPermissions.pages = this.viewerPermissions.filter(perm => 
            this.isPagePermission(perm) && perm !== 'manage_users'
          );
          // 访客没有操作权限
          this.tempUserPermissions.actions = [];
          // 访客没有报表编辑权限
          this.tempUserPermissions.columns.jrjxh = [];
          this.tempUserPermissions.columns.jrjconfig = [];
          this.tempUserPermissions.columns.jrjpx = [];
          this.tempUserPermissions.columns.jrjlw = [];
          this.tempUserPermissions.columns.dvcChange = [];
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
          if (type === 'column') {
            return true;
          }
          
          return false;
        }
        
        return false;
      },
      
      // 创建用户
      createUser() {
        this.$refs.userForm.validate(async (valid) => {
          if (valid) {
            try {
              const permissions = [];
              
              // 添加所有勾选的页面权限
              permissions.push(...this.tempUserPermissions.pages);
              
              // 添加所有勾选的操作权限
              permissions.push(...this.tempUserPermissions.actions);
              
              // 添加所有勾选的列权限
              this.tempUserPermissions.columns.jrjxh.forEach(perm => {
                permissions.push(perm);
              });
              this.tempUserPermissions.columns.jrjconfig.forEach(perm => {
                permissions.push(perm);
              });
              this.tempUserPermissions.columns.jrjpx.forEach(perm => {
                permissions.push(perm);
              });
              this.tempUserPermissions.columns.jrjlw.forEach(perm => {
                permissions.push(perm);
              });
              this.tempUserPermissions.columns.dvcChange.forEach(perm => {
                permissions.push(perm);
              });
              
              // 添加角色标识
              if (this.selectedRoleGroup === 'admin') {
                permissions.push('role_admin');
              } else if (this.selectedRoleGroup === 'operator') {
                permissions.push('role_operator');
              } else if (this.selectedRoleGroup === 'viewer') {
                permissions.push('role_viewer');
              }
              
              const response = await axios.post('/api/users', {
                username: this.userForm.username,
                password: this.userForm.password,
                permissions: permissions
              });
              
              if (response.data && response.data.success) {
                ElMessage.success('用户创建成功');
                this.$router.push('/usermanagement');
              } else {
                ElMessage.error(response.data.message || '创建用户失败');
              }
            } catch (error) {
              console.error('创建用户失败:', error);
              ElMessage.error('创建用户失败');
            }
          } else {
            ElMessage.warning('请完善表单信息');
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
  
  .user-form {
    background: #fff;
    padding: 20px;
    border-radius: 4px;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
    max-width: 800px;
    margin: 0 auto;
  }
  </style>
  