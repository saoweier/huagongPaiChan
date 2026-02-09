<template>
  <div class="home-page">
    <NavBar />
    <div class="content">
      <router-view>
        <h1>浸润剂配置时间和优先级表</h1>
        
        <div class="weight-sheet">
          <div class="search-bar">
            <el-input
              v-model="searchQuery"
              placeholder="请输入浸润剂名称搜索"
              class="search-input"
              clearable
              @input="handleSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </div>

          <el-affix position="top" :offset="20" z-index="50">
            <el-button v-if="hasEditPermission()" type="primary" @click="addNewRow" class="add-button">新增行</el-button>
          </el-affix>
          
          <el-table 
            v-if="filteredData.length" 
            :data="paginatedData" 
            style="width: 100%" 
            border 
            header-cell-class-name="table-header" 
            cell-class-name="table-cell"
          >
            <el-table-column prop="ID" label="ID" v-if="false" />
            <el-table-column prop="snumber" label="浸润剂编号" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.snumber" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_number')" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="dvc_name" label="浸润剂名称" width="180" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.dvc_name" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_name')" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="config_time" label="配置时间" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.config_time" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_pzsj')" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="pzxs" label="配置系数" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.pzxs" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_pzxs')" class="center-input"/>
              </template>
            </el-table-column>
            <!-- <el-table-column prop="priority" label="优先级" width="150" align="center" header-align="center">
              <template v-slot="scope">
                <el-input v-model="scope.row.priority" :disabled="!scope.row.edit" class="center-input"/>
              </template>
            </el-table-column> -->
            <el-table-column prop="lsll" label="拉丝流量" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.lsll" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_pzxs')" class="center-input" @input="calc_xhsd(scope.row)" />
              </template>
            </el-table-column>
            <el-table-column prop="kjl" label="开机率" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.kjl" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_pzxs')" class="center-input" @input="calc_xhsd(scope.row)" />
              </template>
            </el-table-column>
            <el-table-column prop="dsxh" label="吨丝消耗" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.dsxh" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_pzxs')" class="center-input" @input="calc_xhsd(scope.row)" />
              </template>
            </el-table-column>
            <el-table-column prop="xhsd" label="每台每天消耗速度" width="150" align="center" header-align="center" >
              <template v-slot="scope">
                <el-input v-model="scope.row.xhsd" :disabled="!scope.row.edit || !hasColumnPermission('edit_jrjconfig_jrj_pzxs')" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column v-if="hasEditPermission()" label="操作" width="200" align="center" header-align="center">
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
          <div class="demo-pagination-block">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[5, 10, 20, 50]"
              :size="size"
              layout="total, sizes, prev, pager, next, jumper"
              :total="filteredData.length"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </div>
      </router-view>
    </div>
  </div>
</template>

<script>
import NavBar from '@/components/NavBar.vue';
import axios from '@/axios';
import { ElMessage } from 'element-plus';
import { useStore } from 'vuex';
import { ref, computed } from 'vue'
import { Search } from '@element-plus/icons-vue'

export default {
  name: 'JRJConfig',
  components: {
    NavBar,
    Search
  },
  data() {
    return {
      tableData: [],
      filteredData: [],
      searchQuery: '',
      loading: false,
      currentPage: 1,
      pageSize: 10,
      size: 'default'
    };
  },
  computed: {
    paginatedData() {
      const start = (this.currentPage - 1) * this.pageSize;
      const end = start + this.pageSize;
      return this.filteredData.slice(start, end);
    },

  },
  created() {
    this.checkLogin();
    this.fetchData();
  },
  setup() {

    const currentPage1 = ref(5)
    const currentPage2 = ref(5)
    const currentPage3 = ref(5)
    const currentPage4 = ref(4)
    const pageSize2 = ref(100)
    const pageSize3 = ref(100)
    const pageSize4 = ref(100)
    const store = useStore();

    // const handleSizeChange = (val: number) => {
    //   console.log(`${val} items per page`)
    // }
    // const handleCurrentChange = (val: number) => {
    //   console.log(`current page: ${val}`)
    // }

    // 检查是否有列权限
    const hasColumnPermission = (permission) => {
      // 直接从localStorage读取权限，避免store可能的同步问题
      const userPermissions = JSON.parse(localStorage.getItem('permissions')) || [];
      // console.log(userPermissions)
      
      // 管理员拥有所有权限
      if (userPermissions.includes('role_admin')) {
        return true;
      }
      
      // 如果用户有edit_all_columns权限，则允许编辑所有列
      if (userPermissions.includes('edit_all_columns')) {
        return true;
      }
      
      // 检查特定列的编辑权限
      // console.log("检查权限", permission)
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
        'edit_jrjconfig_number',
        'edit_jrjconfig_jrj_name',
        'edit_jrjconfig_jrj_pzsj',
        'edit_jrjconfig_jrj_pzxs'
      ];
      
      return columnPermissions.some(perm => userPermissions.includes(perm));
    };

    return {
      hasColumnPermission,
      hasEditPermission
    };

  },
  methods: {
    // 登录检查方法
    checkLogin() {
      const isLoggedIn = !!localStorage.getItem('session_id');
      if (!isLoggedIn) {
        this.$router.push('/');
      }
    },
    // 新增行
    addNewRow() {
      const localUsername = localStorage.getItem('username');

      
      const newRow = {
        ID: '',
        snumber: '',
        dvc_name: '',
        config_time: '',
        pzxs: '',
        priority: '',
        xhsd: '',
        disabled: true,
        edit: true,
        isNew: true,
        username: localUsername
      };
      console.log("新增行：",newRow)
      this.tableData.unshift(newRow);
      this.filteredData.unshift(newRow);
      this.currentPage = 1; // 新增后回到第一页
    },
    // 获取数据
    fetchData() {
      this.loading = true;
      const localUsername = localStorage.getItem('username');
      axios.post('/api/query-jrj-config')
        .then(response => {
          if (response.data && response.data.data) {
            this.tableData = response.data.data.map(item => ({
              ...item,
              edit: false,
              username: localUsername
            }));
            this.filteredData = [...this.tableData];
            console.log('获取到的数据:', this.tableData);
            this.handleSearch();
          } else {
            this.tableData = [];
            this.filteredData = [];
            console.log('未获取到数据');
          }
          this.loading = false;
        })
        .catch(error => {
          console.error('查询失败:', error);
          ElMessage.error('查询失败');
          this.tableData = [];
          this.filteredData = [];
          this.loading = false;
        });
    },
    // 更新数据
    updateData(row) {
      console.log('正在更新行数据:', row);
      return axios.post('/api/update-jrj-config', { row })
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
        return axios.post('/api/delete-jrj-config', { row })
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
    // 开始编辑
    startEdit(row) {
      // 保存原始值以供取消时使用
      row.originalValues = { ...row };
      row.edit = true;
      console.log('开始编辑行:', row);
    },
    // 确认编辑
    confirmEdit(row) {
      row.edit = false;
      
      console.log('提交更新的行:', row);

      // 去除所有输入中的空格
      const clean = obj => {
          Object.keys(obj).forEach(key => {
            if (typeof obj[key] === 'string') {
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
            type: 'success'
          });
          
          //this.fetchData(); // 重新加载数据
          
        }
      });
    },
    // 取消编辑
    cancelEdit(row) {
      // 如果是新增的行，直接移除
      if (row.isNew) {
        const index = this.filteredData.findIndex(item => item === row);
        if (index !== -1) {
          this.filteredData.splice(index, 1);
        }
        return;
      }
      // 恢复到原始值
      console.log(row)
      if (row.originalValues) {
        Object.keys(row.originalValues).forEach(key => {
          if (key !== 'edit' && key !== 'originalValues') {
            row[key] = row.originalValues[key];
          }
        });
      }
      
      row.edit = false;
      
      ElMessage({
        message: '已取消修改!',
        type: 'warning'
      });
    },
    // 处理每页显示数量变化
    handleSizeChange(val) {
      this.pageSize = val;
      this.currentPage = 1; // 重置到第一页
    },
    // 处理页码变化
    handleCurrentChange(val) {
      this.currentPage = val;
    },
    // 新增：处理搜索
    handleSearch() {
      if (!this.searchQuery) {
        this.filteredData = [...this.tableData];
      } else {
        this.filteredData = this.tableData.filter(item => 
          item.dvc_name.toLowerCase().includes(this.searchQuery.toLowerCase())
        );
      }
      this.currentPage = 1; // 重置到第一页
    },
    // 计算消耗速度
    calc_xhsd(row){
      let lsll = parseFloat(row.lsll) || 0;
      let kjl  = parseFloat(row.kjl)  || 0;
      let dsxh = parseFloat(row.dsxh) || 0;

      let xhsd = ((lsll * 24 * (kjl/100) /1000) * dsxh).toFixed(0);
      console.log(xhsd)
      if (xhsd == 0){
        1
      }else{
        row.xhsd = xhsd;
      }
    }
  }
};
</script>

<style scoped>
/* 添加表头样式 */
:deep(.el-table__header) {
  display: inline-block;
}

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
  background-color: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

h1 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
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

/* 添加一点动画效果 */
.el-button {
  transition: all 0.3s;
}

.el-button:hover {
  opacity: 0.85;
  transform: translateY(-2px);
}

/* 加载中样式 */
.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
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

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  color: #909399;
}

.search-bar {
  margin-bottom: 20px;
  display: flex;
}

.search-input {
  width: 300px;
}

.search-input :deep(.el-input__wrapper) {
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
}

.search-input :deep(.el-input__inner) {
  height: 36px;
  line-height: 36px;
}

.search-input :deep(.el-input__prefix) {
  color: #909399;
}
</style>
<!-- 
<style>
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
</style>  -->