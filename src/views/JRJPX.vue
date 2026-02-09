<template>
    <div class="home-page">
        <NavBar />
        <div class="content"><router-view>
			<h1>浸润剂排产顺序指导表格</h1>
            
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
          <el-button type="primary" style="margin-right: 2%;" @click="getpcData">生成排产数据</el-button>
          <!-- <el-affix position="top" :offset="20" z-index="50">
            <el-button  v-if="hasEditPermission()" type="primary" @click="addNewRow" class="add-button">新增行</el-button>
          </el-affix> -->
				</el-form-item>
			</el-form>
			<div class="weight-sheet">
				<el-table v-if="tableData.length" :data="tableData" style="width: 100%" :row-style="rowStyle" border >
          <el-table-column prop="ID" label="ID" v-if="false" />
          <el-table-column prop="JLnumber" label="排产顺序" width="90"/>
					<el-table-column prop="dvc" label="低位槽编号" width="90" >
            <template v-slot="scope">
              <span v-if="!scope.row.disabled  || !hasColumnPermission('edit_jrjpx_dvc_number')">{{ formatDvc(scope.row.dvc) }}</span>
							<el-input v-else v-model="scope.row.dvc" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_dvc_number')" />
						</template>
          </el-table-column>
          <el-table-column prop="jrj_name" label="浸润剂品种" width="220" >
            <template v-slot="scope">
              <span style="display: flex; align-items: center; justify-content: center; gap: 8px;">
                <span>{{ scope.row.jrj_name }}</span>
                <span v-if="scope.row.color" :style="{ backgroundColor: getColorByColorName(scope.row.color), width: '16px', height: '16px', borderRadius: '3px', border: '1px solid #ccc', display: 'inline-block', flexShrink: 0 }"></span>
              </span>
						</template>
          </el-table-column>
					<el-table-column prop="pzg" label="配制罐编号" width="80" >
						<!-- <template v-slot="scope">
							<el-input v-model="scope.row.pzg" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_pzg_number')" />
						</template> -->
					</el-table-column>
          <el-table-column prop="jiaoliao_weight" label="配置重量" width="100" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.jiaoliao_weight" :disabled="!scope.row.disabled  || !hasColumnPermission('edit_jrjpx_jiaoliao_weight')" @input="calculateValues(scope.row)" />
            </template> -->
          </el-table-column>
          <el-table-column prop="startTime" label="配置开始时间" width="250" >
            <!-- <template v-slot="scope">
              <el-date-picker
                v-model="scope.row.startTime"
                type="datetime"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DD HH:mm:ss"
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jiaoliao_start')"
                placeholder="选择时间">
              </el-date-picker>
            </template> -->
          </el-table-column>
          <el-table-column prop="endTime" label="配置结束时间" width="250" >
            <!-- <template v-slot="scope">
              <el-date-picker
                v-model="scope.row.endTime"
                type="datetime"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DD HH:mm:ss"
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jiaoliao_end')"
                placeholder="选择时间">
              </el-date-picker>
            </template> -->
          </el-table-column>
          <el-table-column prop="jiaoliao_time" label="配料持续时间" width="80" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.jiaoliao_time" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jiaoliao_time')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="plTime" label="排料时间" width="250" >
            <!-- <template v-slot="scope">
              <el-date-picker
                v-model="scope.row.plTime"
                type="datetime"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DD HH:mm:ss"
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jiaoliao_start')"
                placeholder="选择时间">
              </el-date-picker>
            </template> -->
          </el-table-column>
          <el-table-column prop="start_weight" label="配置起始重量" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.start_weight" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_start_weight')" @input="calculateValues(scope.row)" />
            </template> -->
          </el-table-column>
          <el-table-column prop="xjy" label="排料时新旧油" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.xjy" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="available_time" label="剩余使用时间" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.available_time" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="pzcs" label="配置次数" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.pzcs" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column label="首次配置" width="100" >
            <template v-slot="scope">
              <el-tag v-if="scope.row.pzcs && scope.row.pzcs.startsWith('1/')" type="success" size="small">是</el-tag>
              <el-tag v-else type="info" size="small">否</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="Hebing_flag" label="是否合并配置" width="150" >
            <template v-slot="scope">
              <el-checkbox v-model="scope.row.Hebing_flag" true-label="True" false-label="False" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template>
          </el-table-column>
          <el-table-column prop="from_dvc" label="被合并低位槽" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.from_dvc" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="from_jrj" label="被合并品种" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.from_jrj" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="raw_weight" label="原重量" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.raw_weight" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="converted_weight" label="转换后重量" width="150" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.converted_weight" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jrj_xjy')" />
            </template> -->
          </el-table-column>
          <el-table-column prop="status" label="加料完成状态" width="80" >
            <template v-slot="scope">
              <el-checkbox 
                v-model="scope.row.status" 
                :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjpx_jiaoliao_status')"
                @change="handleStatusChange(scope.row)">
              </el-checkbox>
            </template>
          </el-table-column>
          <el-table-column v-if="hasEditPermission()" label="操作" width="180" >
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

    <el-dialog
    title="警 告"
    v-if="flag"
    v-model="changeData"
    width="40%"
    class="permission-dialog"
    :close-on-click-modal="false"
    :close-on-press-escape="false"
    >
      <h3>拉丝炉位临时发生变更，以下是变更内容</h3>
      <p v-for="(item,index) in changeData" :key="index" style="text-left">
      {{index+1}}:{{item.dvc}},浸润剂品种:{{item.dvc_name}},炉位变更{{item.lw_change}}台;配置量变更{{item.ls_weight-item.suggest_config_weight}}kg,备注:{{item.beizhu}}。
      </p>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="handleCancel">取 消</el-button>
          <el-button type="primary" @click="handleSave">确 认</el-button>
        </div>
      </template>
    </el-dialog>
</template>
  
  <script>
  import NavBar from '@/components/NavBar.vue';
  import axios from '@/axios';
  import { ElMessage } from 'element-plus';
  import { useStore } from 'vuex';


  export default { 
    name: 'jrjpx',
    components: {
      NavBar,
    },
    data() {
      return {
        value: new Date().toISOString().slice(0, 10), // 默认值为今日（YYYY-MM-DD）
        tableData: [],	//原始数据
        changeData: [],
        flag: false,
      };
    },
    mounted() {
      // 组件挂载时启动自动刷新，每 60 秒调用 fetchData
      this.startAutoRefresh();
    },
    beforeUnmount() {
      // 组件销毁前清除定时器
      this.stopAutoRefresh();
    },
    activated() {
      this.startAutoRefresh();
    },
    deactivated() {
      this.stopAutoRefresh();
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
          'edit_jrjpx_dvc_number', 
          'edit_jrjpx_pzg_number', 
          'edit_jrjpx_jiaoliao_weight', 
          'edit_jrjpx_jiaoliao_start',
          'edit_jrjpx_jiaoliao_end', 
          'edit_jrjpx_jiaoliao_time', 
          'edit_jrjpx_start_weight', 
          'edit_jrjpx_jrj_xjy', 
          'edit_jrjpx_jiaoliao_status'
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
      getColorByColorName(colorName) {
        if (!colorName || colorName === '') {
          return null;
        }
        const trimmedColor = colorName.trim();
        const colorMap = {
          '红色': '#ffe6e6',
          '蓝色': '#e6f0ff',
          '绿色': '#e6ffe6',
          '黄色': '#fffbe6',
          '紫色': '#f3e6ff',
          '橙色': '#fff0e6',
          '粉色': '#ffe6f3',
          '青色': '#e6ffff',
          '灰色': '#f5f5f5',
          '黑色': '#e6e6e6',
          '白色': '#ffffff',
          '棕色': '#f5e6d3'
        };
        return colorMap[trimmedColor] || trimmedColor;
      },
      rowStyle( {row} ){
        console.log("1231231",row)
        if (row.status){
          return { 'background-color': '#b3eb9d !important'  } ;
        }
        return '';
      },
      formatDvc(dvc){
        if (!dvc || dvc.length === 0) return '';
        return dvc.replace('dvc', '') + '#';
      },
      checkNew() {
        const gongduan = 'hg';
        const date = this.value;

        axios.post('/api/get-interim-data', { date, gongduan})
        .then(response => {
          if (response.data && response.data.data) {
            this.changeData = response.data.data.map(item => ({
              ...item,
              username: this.localUsername
            }));
            if(this.changeData.length > 0){
              this.flag = true;
            }
          } else {
            this.changeData = [];
            console.log('未获取到数据');
          }
        })
        .catch(error => {
          console.error('查询失败:', error);
          ElMessage.error('查询失败');
          this.changeData = [];  //清空数据
        });
      },
      handleCancel(){
        this.flag = false;
      },
      handleSave(){
        this.flag = false;
      },
      getpcData() {
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        return axios.post('/api/get_pc_data', { date })
         .then(response => {
            if (response.data && response.data.success === 200) {
              ElMessage.success('生成成功');
              this.refreshData();
              return 200;
            } else {
              console.error('生成败，返回结果:', response.data.error_info);
              ElMessage.error('生成失败');
              this.refreshData();
              return 0;
            }
          })
         .catch(error => {
            console.error('生成失败:', error);
            ElMessage.error('生成失败');
            return Promise.reject(error);
         }); 
      },
      // 新增行
      addNewRow() {
        const now = new Date();
        const localUsername = localStorage.getItem('username');
        const currentDateTime = now.toLocaleString('en-CA', { 
            year: 'numeric', 
            month: '2-digit', 
            day: '2-digit', 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit', 
            hour12: false 
        }).replace(/, /, ' ').replace(/\//g, '-');
        
        const newRow = {
          ID: '',
          dvc: '',
          pzg: '',
          jiaoliao_weight: '',
          startTime: currentDateTime,
          endTime: currentDateTime,
          jiaoliao_time: '',
          start_weight: '',
          xjy: '',
          jrj_name: '',
          status: false,
          disabled: true,
          edit: true,
          isNew: true,
          username: localUsername
        };
        this.tableData.unshift(newRow);
      },
      // 刷新数据
      refreshData() {
        if (!this.value) {
          ElMessage.warning('请选择日期');
          return;
        }
        this.fetchData();
        this.checkNew();
      },
      fetchData() {
		  // console.log(this.value)
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const localUsername = localStorage.getItem('username');
        axios.post('/api/query-jrjpx-data', { date})
          .then(response => {
            if (response.data && response.data.data) {
              this.tableData = response.data.data.map(item => ({
                ...item,
                edit: false,
                disabled: false,
                username: localUsername
              }));
              this.total = response.data.total || 0; // 总条数
              this.checkNew();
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
        console.log('正在更新行数据:', row);
        return axios.post('/api/update-jrjpx-data', { row })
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
        // 如果已经完成加料，不允许删除
        if (row.status) {
          ElMessage.warning('加料已完成，无法删除');
          return;
        }

        this.$confirm('是否确认删除？', '提示', {
          confirmButtonText: '确认',
          cancelButtonText: '取消',
          type: 'warning'
        }).then(() => {
          console.log('删除行数据:', row);
          const deleteRow = {...row}
          return axios.post('/api/delete-jrjpx-data', { row })
            .then(response => {
              if (response.data && response.data.success === 200) {
                ElMessage.success('删除成功');
                this.refreshData(); // 重新加载数据
              } else {
                console.error('删除失败，返回结果:', response.data);
                ElMessage.error('删除失败');
                this.refreshData(); // 重新加载数据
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
      calculateValues(row) {
        // 确保所有需要的值都存在且为数字
        const jiaoliao_weight = parseFloat(row.jiaoliao_weight) || 0;
        const start_weight = parseFloat(row.start_weight) || 1; // 避免除以0

        // 计算今日建议配置重量
        row.xjy = (
          jiaoliao_weight / start_weight
        ).toFixed(2);
      },
      // 编辑
      startEdit(row) {
        // 如果已经完成加料，不允许编辑
        if (row.status) {
          ElMessage.warning('加料已完成，无法编辑');
          return;
        }
        // 保存原始值以供取消时使用
        row.originalValues = { ...row };
        
        row.edit = true;
        row.disabled = true;
        this.stopAutoRefresh(); // 编辑时暂停自动刷新
        console.log('开始编辑行:', row);
      },
      // 保存
      confirmEdit(row) {
        this.calculateValues(row);
        console.log('提交更新的行:', row);

        // 去除所有输入中的空格
        const clean = obj => {
          Object.keys(obj).forEach(key => {
            if (typeof obj[key] === 'string'&& key !== 'startTime' && key !== 'endTime') {
              obj[key] = obj[key].replace(/\s+/g, '');
            }
          });
        };

        if (row) clean(row);

        
        const updatedRow = { ...row };
        console.log(updatedRow)
        this.updateData(updatedRow).then(statusCode => {
          if (statusCode === 200) {
            row.edit = false;
            row.disabled = false;
            this.refreshData();
            this.startAutoRefresh(); // 编辑结束恢复自动刷新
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
        this.startAutoRefresh(); // 编辑结束恢复自动刷新
      },
      // 处理状态变更
      handleStatusChange(row) {
        if (row.status) {
          this.$confirm('加料完成后无法继续修改，是否确认？', '提示', {
            confirmButtonText: '确认',
            cancelButtonText: '取消',
            type: 'warning'
          }).catch(() => {
            // 取消时恢复状态
            row.status = false;
          });
        }
      },
      startAutoRefresh() {
        // 每 60 秒自动刷新
        this.refreshInterval = setInterval(() => {
          // 检查是否有行正在编辑
          if (this.tableData.some(row => row.edit)) {
            // 有行正在编辑，暂停刷新
            return;
          }
          if (this.value) { // 仅在有日期时刷新
            this.checkNew(); // 传递 isAutoRefresh 参数
          }
        },600000);
      },
      stopAutoRefresh() {
        // 清除定时器
        if (this.refreshInterval) {
          clearInterval(this.refreshInterval);
          this.refreshInterval = null;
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

    :deep(.el-table__header) {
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

    .add-button:hover {
      background-color: #85ce61;
      border-color: #85ce61;
      transform: translateY(-2px);
      transition: all 0.3s;
    }

    .highlight-row{
      background-color: #b3eb9d !important;
      display: block;
      width: 100% !important;
      height: 100% !important;
    }

    .highlight-cell{
      background-color: #b3eb9d !important;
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

    .weight-sheet .el-table__body td.bgcolor {
      background-color: #b3eb9d !important;
      font-weight: 600 !important;
    }
 </style>