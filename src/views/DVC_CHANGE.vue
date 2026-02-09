<template>
    <div class="home-page">
        <NavBar />
        <div class="content"><router-view>
			<h1>浸润剂储罐更改记录报表</h1>
      
            
			<el-form :inline="false	" class="demo-form-inline">
				<el-form-item label="日期">
					<el-date-picker
						v-model="value"
						type="date"
						format="YYYY/MM/DD"
						value-format="YYYY-MM-DD"
						placeholder="Pick a day">
					</el-date-picker>
          <el-button type="primary" style="margin-left: 2%;" @click="fetchData">查询</el-button>
				</el-form-item>
				<!-- <el-form-item label="产线">
					<el-radio-group v-model="radio">
						<el-radio value="101" border>101</el-radio>
						<el-radio value="102" border>102</el-radio>
					</el-radio-group> -->
				
				<!-- </el-form-item> -->
        
			</el-form>
			<div class="weight-sheet">
        <el-affix position="top" :offset="20" z-index="50">
          <el-button  v-if="hasEditPermission()" type="primary" @click="addNewRow" class="add-button" style="background-color: #67C23A;border-color: #67C23A;">新增行</el-button>
        </el-affix>
				<el-table 
					v-if="tableData.length" 
					:data="tableData" 
					style="width: 100%" 
					border 
					header-cell-class-name="table-header" 
					cell-class-name="table-cell"
					>
          <el-table-column prop="ID" label="ID" v-if="false" />
          <el-table-column prop="source_dvc" label="原储罐" width="150" align="center">
            <template v-slot="scope">
              <span>{{ formatDvc(scope.row.dvc) }}</span>
              <el-select 
                v-model="scope.row.source_dvc" 
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_dvcChange_source_dvc')"
                placeholder="请选择储槽"
                @change="handleDvcChange($event, scope.row,scope.$index)"
              >
                <el-option
                  v-for="item in sourceDvcOptions"
                  :key="item.dvc"
                  :label="formatDvc(item.dvc)"
                  :value="item.dvc"
                />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column prop="target_dvc" label="目标储罐" width="150" align="center">
            <template v-slot="scope">
              <span>{{ formatDvc(scope.row.dvc) }}</span>
              <el-select 
                v-model="scope.row.target_dvc" 
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_dvcChange_target_dvc')"
                placeholder="请选择储槽"
              >
                <el-option
                  v-for="item in targetDvcOptions"
                  :key="item.dvc"
                  :label="formatDvc(item.dvc)"
                  :value="item.dvc"
                />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column prop="jrj_name" label="浸润剂品种" width="150" align="center" >
            <template v-slot="scope">
              <el-input v-model="scope.row.jrj_name" :disabled="!scope.row.disabled || !hasColumnPermission('edit_dvcChange_jrj_name')" class="center-input"/>
            </template>
          </el-table-column>
          <el-table-column prop="jrj_line" label="产线" width="150" align="center" >
            <template v-slot="scope">
              <el-input v-model="scope.row.jrj_line" :disabled="!scope.row.disabled || !hasColumnPermission('edit_dvcChange_jrj_line')" class="center-input"/>
            </template>
          </el-table-column>
          <el-table-column prop="changeTime" label="更换时间" width="300" >
            <template v-slot="scope">
              <el-date-picker
                v-model="scope.row.changeTime"
                type="datetime"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DD HH:mm:ss"
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_dvcChange_change_time')"
                placeholder="选择时间">
              </el-date-picker>
            </template>
          </el-table-column>
          <el-table-column v-if="hasEditPermission()" label="操作" width="200" align="center" >
            <template v-slot="scope">
              <el-button v-if="scope.row.edit" type="success"
                @click="confirmEdit(scope.row)">保存
              </el-button>
              <el-button v-else type="primary" 
                @click="startEdit(scope.row)">编辑
              </el-button>
              <el-button v-if="scope.row.edit" type="warning" 
                @click="cancelEdit(scope.row)">取消
              </el-button>
              <el-button v-else type="danger" 
                @click="deleteRow(scope.row)">删除
              </el-button>
            </template>
          </el-table-column>
				</el-table>
        <div v-else class="loading-container">
          <el-empty description="暂无数据" v-if="!loading"></el-empty>
          <div v-else class="loading">
            <el-icon class="is-loading"><loading /></el-icon>
            <span>数据加载中...</span>
          </div>
        </div>
			</div>
        <!-- <el-pagination
          @current-change="handlePageChange"
          :current-page="currentPage" 
          :page-size="pageSize"
          layout="total, prev, pager, next"
          :total="total">
        </el-pagination> -->
		</router-view></div>
    </div>
</template>
  
  <script>
  import NavBar from '@/components/NavBar.vue';
  import axios from '@/axios';
  import { ElMessage } from 'element-plus';
  import { useStore } from 'vuex';


  export default { 
    name: 'lw_changes',
    components: {
      NavBar,
    },
    data() {
      return {
        value: new Date().toISOString().slice(0, 10), // 默认值为今日（YYYY-MM-DD）
        radio: "101",	//产线
        tableData: [],	//原始数据
        sourceDvcOptions: [],
        targetDvcOptions: [],
        dvcData: [],
      };
    },
    created() {
      this.checkLogin();
      this.fetchData();
    },
    setup() {
      const store = useStore();
      
      // 检查是否有列权限
      const hasColumnPermission = (permission) => {
        // 直接从localStorage读取权限，避免store可能的同步问题
        const userPermissions = JSON.parse(localStorage.getItem('permissions')) || [];
        
        // 管理员拥有所有权限
        if (userPermissions.includes('role_admin')) {
          return true;
        }
        
        // 如果用户有edit_all_columns权限，则允许编辑所有列
        if (userPermissions.includes('edit_all_columns')) {
          return true;
        }
        
        // 检查特定列的编辑权限
        return userPermissions.includes(permission);
      };
      
      // 检查是否有任何编辑权限
      const hasEditPermission = () => {
        // 直接从localStorage读取权限，避免store可能的同步问题
        const userPermissions = JSON.parse(localStorage.getItem('permissions')) || [];
        
        // 管理员拥有所有权限
        if (userPermissions.includes('role_admin')) {
          return true;
        }
        
        // 如果有edit_all_columns权限，可以编辑
        if (userPermissions.includes('edit_all_columns')) {
          return true;
        }
        
        // 检查是否至少有一个列的编辑权限
        const columnPermissions = [
          'edit_dvcChange_source_dvc',
          'edit_dvcChange_target_dvc',
          'edit_dvcChange_jrj_name',
          'edit_dvcChange_jrj_line',
          'edit_dvcChange_change_time'
        ];
        
        return columnPermissions.some(perm => userPermissions.includes(perm));
      };
      
      return {
        hasColumnPermission,
        hasEditPermission
      };
    },
    methods: {
      // 新增登录检查方法
      checkLogin() {
        // 这里可以根据实际情况修改，比如从Vuex中获取登录状态或者从Cookie/LocalStorage中获取session_id
        const isLoggedIn = !!localStorage.getItem('session_id'); // 简单示例，检查localStorage中是否有session_id
        if (!isLoggedIn) {
          this.$router.push('/'); // 未登录，跳转到登录页面
        }
      },
      formatDvc(dvc){
        if (!dvc || dvc.length === 0) return '';
        return dvc.replace('dvc', '') + '#';
      },
      // 新增行
      addNewRow() {
        const localUsername = localStorage.getItem('username');
        const newRow = {
          ID: '',
          date: this.value,
          source_dvc: '',
          target_dvc: '',
          jrj_name: '',
          jrj_line: '',
          changeTime: '',
          disabled: true,
          edit: true,
          isNew: true,
          username: localUsername
        };
        this.fetchDvcData();
        this.tableData.unshift(newRow);
      },
      // 刷新数据
      refreshData() {
        if (!this.value) {
          ElMessage.warning('请选择日期');
          return;
        }
        this.fetchData();
      },
      fetchData() {
		    console.log(this.value)
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const localUsername = localStorage.getItem('username');
        axios.post('/api/query-dvc-change', { date})
          .then(response => {
            if (response.data && response.data.data) {
              this.tableData = response.data.data.map(item => ({
                ...item,
                edit: false,
                disabled: false,
                username: localUsername
              }));
              this.total = response.data.total || 0; // 总条数
              console.log('获取到的数据:', this.tableData);
            } else {
              this.tableData = [];
              this.total = 0;
              console.log('未获取到数据');
            }
          })
          .catch(error => {
            console.error('查询失败:', error);
            ElMessage.error('查询失败');
            this.tableData = [];  //清空数据
            this.total = 0; // 清空总条数
          });
      },
      updateData(row) {

        if (row.changeTime === null){
          row.changeTime = '';
        }
        console.log('正在更新行数据:', row);
        return axios.post('/api/update-dvc-change', { row })
         .then(response => {
            if (response.data && response.data.success === 200) {
              ElMessage.success('更新成功');
              return 200;
            } else {
              console.error('更新失败，返回结果:', response.data);
              ElMessage.error('更新失败');
              return 0;
            }
          })
         .catch(error => {
            console.error('更新失败:', error);
            ElMessage.error('更新失败');
            return Promise.reject(error);
         }); 
      },
      deleteRow(row){
        this.$confirm('是否确认删除？', '提示', {
          confirmButtonText: '确认',
          cancelButtonText: '取消',
          type: 'warning'
        }).then(() => {
          console.log('删除行数据:', row);
          const deleteRow = {...row}
          return axios.post('/api/delete-dvc-change', { row })
            .then(response => {
              if (response.data && response.data.success === 200) {
                ElMessage.success('删除成功');
                this.fetchData();
              } else {
                console.error('删除失败，返回结果:', response.data);
                ElMessage.error('删除失败');
                this.fetchData();
              }
            })
            .catch(error => {
              console.error('删除失败:', error);
              ElMessage.error('删除失败');
              return Promise.reject(error);
          }); 
        })
        .catch(() => {
          // 取消时恢复状态
          return 0;
        });
        
      },
      // 编辑
      startEdit(row) {
        // 保存原始值以供取消时使用
        row.originalValues = { ...row };
        
        row.edit = true;
        row.disabled = true;
        console.log('开始编辑行:', row);
      },
      // 保存
      confirmEdit(row) {
        row.edit = false;
        row.disabled = false;
        
        console.log('提交更新的行:', row);

        // 去除所有输入中的空格
        const clean = obj => {
          Object.keys(obj).forEach(key => {
            if (typeof obj[key] === 'string' && key !== 'changeTime') {
              obj[key] = obj[key].replace(/\s+/g, '');
            }
          });
        };

        if (row) clean(row);
        
        const updatedRow = { ...row };
        this.updateData(updatedRow).then(statusCode => {
          if (statusCode === 200) {
            ElMessage({
              message: '已成功修改!',
              type:'success'
            });
            
            this.refreshData(); // 重新加载数据
          }
        });
      },    
      // 取消
      cancelEdit(row) {
        // 如果是新增的行，直接移除
        if (row.isNew) {
          const index = this.tableData.findIndex(item => item === row);
          if (index !== -1) {
            this.tableData.splice(index, 1);
          }
          return;
        }
        // 恢复到原始值
        if (row.originalValues) {
          Object.keys(row.originalValues).forEach(key => {
            if (key !== 'edit' && key !== 'disabled' && key !== 'originalValues') {
              row[key] = row.originalValues[key];
            }
          });
        }
        
        row.edit = false;
        row.disabled = false;
        
        ElMessage({
          message: '已取消修改!',
          type: 'warning'
        });
      },
      fetchDvcData() {
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const line = this.radio;
        const localUsername = localStorage.getItem('username');
        axios.post('/api/query-peizhi-data', { date})
          .then(response => {
            if (response.data && response.data.data) {
              this.dvcData = response.data.data.map(item => ({
                ...item,
                edit: false,
                disabled: false,
                username: localUsername,
                
              }));
              console.log('获取dvc数据成功:');
              this.updateDvcOptions()
            } else {
              this.dvcData = [];
              console.log('未获取到数据');
            }
          })
          .catch(error => {
            console.error('查询失败:', error);
            ElMessage.error('查询失败');
            this.dvcData = [];  //清空数据
          });
      },
      // 更新储槽编号选项
      updateDvcOptions() {
        this.sourceDvcOptions = this.dvcData.filter(item => 
          // item.dvc_name.replace(/\s+/g, "") !== ""
          1==1
        );
        this.targetDvcOptions = this.dvcData.filter(item => 
          // item.dvc_name.replace(/\s+/g, "") == ""
          1==1
        );
        console.log(this.sourceDvcOptions, this.targetDvcOptions)
      },
      // 处理储槽编号变化
      handleDvcChange(value, row, index) {
        // 根据选择的储槽编号更新其他字段
        const selectedDvc = this.sourceDvcOptions.find(item => item.dvc === value);
        if (selectedDvc) {
          console.log("selectedDVC",selectedDvc)
          row.jrj_name = selectedDvc.dvc_name;
          row.jrj_line = selectedDvc.cx;
        }
      },


    },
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
.weight-sheet {
padding: 20px;
}

.tables-container {
display: grid;
grid-template-columns: repeat(4, 1fr); /* 四个表格一行显示 */
gap: 10px; /* 缩小间距 */
}

.weight-table {
width: 100%;
border-collapse: collapse;
font-size: 12px; /* 缩小字体 */
}

.weight-table th, .weight-table td {
border: 1px solid #ccc;
padding: 4px; /* 缩小间距 */
text-align: center;
}

.weight-table th {
background-color: #f4f4f4;
}

.weight-table td {
background-color: #fff;
}

.weight-table tbody tr:nth-child(even) td {
background-color: #f9f9f9;
}
h1 {
  text-align: center; /* 标题居中 */
  margin-bottom: 20px; /* 调整标题与表单之间的间距 */
}
.demo-form-inline .el-form-item {
  margin-right: 10px;
}   
.autocomplete-popper {
  width: 300px !important;
}

/* 添加表头样式 */
:deep(.el-table__header) {
  display: inline-block;
}

:deep(.el-table__footer) {
  display: inline-block;
}


/* 兼容不同版本的Vue */
:deep(.el-table th),
:deep(.el-table td) {
  text-align: center !important;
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

/* 编辑按钮样式 */
.edit-buttons {
  display: flex;
  justify-content: center;
  gap: 10px;
}

.edit-buttons .el-button {
  margin: 0;
  transition: all 0.3s;
}

.edit-buttons .el-button:hover {
  transform: scale(1.05);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}

/* 按钮通用样式 */
.action-button {
  min-width: 80px;
  height: 36px;
  padding: 8px 16px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 500;
  font-size: 14px;
}

/* 按钮文本样式 */
.button-text {
  margin-left: 5px;
  text-align: center;
}

/* 编辑按钮特有样式 */
.edit-button {
  min-width: 80px;
  background-color: #409EFF;
  border-color: #409EFF;
}



/* 保存按钮特有样式 */
.save-button {
  background-color: #67C23A;
  border-color: #67C23A;
}

/* 取消按钮特有样式 */
.cancel-button {
  background-color: #F56C6C;
  border-color: #F56C6C;
}

.el-button.is-plain {
  background: transparent;
}

.el-button--primary {
  background-color: #409EFF;
  border-color: #409EFF;
}

.el-button--success {
  background-color: #67C23A;
  border-color: #67C23A;
}

.el-button--danger {
  background-color: #F56C6C;
  border-color: #F56C6C;
}

/* 添加一点动画效果 */
.el-button {
  transition: all 0.3s;
}

.el-button:hover {
  opacity: 0.85;
  transform: translateY(-2px);
}
</style>
  
<style>
input[disabled], input:disabled, input.disabled {
  color: #000000;
  -webkit-text-fill-color: #000000;
  -webkit-opacity: 1;
  opacity: 1;
  font-weight: 900;
}

.add-button {
  position: fixed;
  right: 50px;
  top: 70px;
  z-index: 1000;
  background-color: #67C23A;
  border-color: #67C23A;
  color: white;
  font-weight: bold;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

/* 表格头部居中样式 */
.table-header {
  text-align: center !important;
  background-color: #f5f7fa !important;
  color: #606266;
  font-weight: bold;
}

/* 表格单元格居中样式 */
.table-cell {
  text-align: center !important;
}

/* 输入框居中样式 */
.center-input .el-input__inner {
  text-align: center !important;
}

/* 表格整体样式 */
.weight-sheet .el-table {
  margin-top: 20px;
}

/* 标题居中 */
h1 {
  text-align: center;
  margin-bottom: 20px;
}

/* 总计行样式 */
.el-table__footer td {
  text-align: center !important;
  font-weight: bold;
  background-color: #f5f7fa !important;
}

/* 确保总计行数值居中 */
.el-table__footer .cell {
  text-align: center !important;
}
</style>