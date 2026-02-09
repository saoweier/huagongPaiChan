<template>
    <div class="home-page">
        <NavBar />
        <div class="content"><router-view>
			<h1>浸润剂合并重量表</h1>
      
            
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
        
			</el-form>
			<div class="weight-sheet">
				<el-table 
					v-if="tableData.length" 
					:data="tableData" 
					style="width: 100%" 
					border 
					header-cell-class-name="table-header" 
					cell-class-name="table-cell"
					show-summary
					:summary-method="getSummaries">
          <el-table-column prop="ID" label="ID" v-if="false" />
          <el-table-column prop="dvc" label="低位槽" width="150" align="center" >
            <template v-slot="scope">
              <span>{{ formatDvc(scope.row.dvc) }}</span>
            </template>
          </el-table-column>
					<el-table-column prop="dvc_name" label="浸润剂品种" width="200" align="center" />
          <el-table-column prop="used_weight" label="昨日消耗量" width="150" />
          <el-table-column prop="lw_yestday" label="昨日炉位数量" width="150" align="center" />
          <el-table-column prop="lw_today" label="今日炉位数量" width="150" align="center" />
          <el-table-column prop="balance_weight_night" label="今日结余重量" width="150" />
          <el-table-column prop="xhsd" label="消耗速度" width="150" />
          <el-table-column prop="available_time" label="8点时剩余使用时间" width="150" />
          <el-table-column prop="suggest_config_weight" label="实际配置量" width="150" />
          <el-table-column label="合并配置量" width="200">
            <template v-slot="scope">
                <el-button 
                    type="primary" 
                    size="small"
                    @click="openPermissionDialog(scope.row)"
                >合并配置量</el-button>
            </template>
          </el-table-column>
				</el-table>
			</div>

      <el-dialog
        title="合并配置重量"
        v-model="permissionDialogVisible"
        width="60%"
        class="permission-dialog"
        :close-on-click-modal="false"
        :close-on-press-escape="false"
      >
        <div class="dialog-content">
          <div class="current-row-info">
            <h3>当前行信息</h3>
            <el-descriptions :column="3" border>
              <el-descriptions-item label="低位槽">{{ currentRow?.dvc }}</el-descriptions-item>
              <el-descriptions-item label="浸润剂品种">{{ currentRow?.dvc_name }}</el-descriptions-item>
              <el-descriptions-item label="总配置量">{{ currentRow?.suggest_config_weight }}</el-descriptions-item>
            </el-descriptions>
          </div>

          <div class="hebing-table">
            <h3>合并配置列表</h3>
            <div class="table-header-actions">
              <el-button type="primary" @click="addMergeRow(currentRow)">添加合并项</el-button>
            </div>
            <el-table
              :data="hebing_data"
              style="width: 100%"
              border
              header-cell-class-name="table-header"
              cell-class-name="table-cell"
            >
              <el-table-column prop="ID" label="ID" width="80" align="center" v-if="false"/>
              <el-table-column prop="xishi_ID" label="稀释ID" width="200" align="center" />
              <el-table-column prop="date" label="日期" width="150" align="center" />
              <el-table-column prop="dvc" label="储槽编号" width="150" align="center">
                <template v-slot="scope">
                  <el-select 
                    v-model="scope.row.dvc" 
                    placeholder="请选择储槽编号"
                    @change="handleDvcChange($event, scope.row,scope.$index)"
                  >
                    <el-option
                      v-for="item in dvcOptions"
                      :key="item.dvc"
                      :label="item.dvc"
                      :value="item.dvc"
                    />
                  </el-select>
                </template>
              </el-table-column>
              <el-table-column prop="dvc_name" label="浸润剂品种" width="200" align="center">
              </el-table-column>
              <el-table-column prop="dvc_weight" label="合并配置量" width="120" align="center">
                <template v-slot="scope">
                  <el-input v-model="scope.row.dvc_weight" @input="calc_hebing_data()"/>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="100" align="center">
                <template v-slot="scope">
                  <el-button
                    type="danger"
                    size="small"
                    @click="removeMergeRow(scope.$index)"
                  >删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>

          <div class="hebing-table">
            <h3>合并后配置信息</h3>
            <el-table
              :data="new_hebing_data"
              style="width: 100%"
              border
              header-cell-class-name="table-header"
              cell-class-name="table-cell"
            >
              <el-table-column prop="xishi_id" label="稀释ID" width="200" align="center" />
              <el-table-column prop="date" label="日期" width="150" align="center" />
              <el-table-column prop="dvc" label="储槽编号" width="150" align="center"/>
              <el-table-column prop="dvc_name" label="浸润剂品种" width="200" align="center"/>
              <el-table-column prop="dvc_weight" label="合并配置量" width="120" align="center"/>
            </el-table>
          </div>
        </div>
        <template #footer>
          <div class="dialog-footer">
            <el-button @click="handleCancel">取 消</el-button>
            <el-button type="primary" @click="handleSave">保 存</el-button>
          </div>
        </template>
      </el-dialog>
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
        value: new Date().toISOString().slice(0, 10),
        radio: "101",
        tableData: [],
        hebing_data: [],
        new_hebing_data: [],
        currentRow: null,
        permissionDialogVisible: false,
        mergedData: [],
        dvcOptions: [],
        del_xishi_id: [],
        deletedID: []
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
          'edit_jrjlw_jrj_name',
          'edit_jrjlw_lw_today'
        ];
        
        return columnPermissions.some(perm => userPermissions.includes(perm));
      };
      
      return {
        hasColumnPermission,
        hasEditPermission,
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
          dvc_name: '',
          lw_yestday: 0,
          lw_today: '',
          date: this.value,
          line:this.radio,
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
      },
      // 获取数据
      fetchData() {
		    console.log(this.value)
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
              this.tableData = response.data.data.map(item => ({
                ...item,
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
      // 更新数据
      updateData(row,date,new_hebing_data) {
        console.log('正在更新合并数据:', new_hebing_data);
        const deletedID = this.deletedID
        const del_xishi_id = this.del_xishi_id
        
        console.log('删除行ID：',this.deletedID,"稀释id",del_xishi_id);
        return axios.post('/api/update-hebing-data', { row,date,deletedID,new_hebing_data,del_xishi_id })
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
      getSummaries({ columns, data }) {
        const sums = [];
        columns.forEach((column, index) => {
          // 第一列显示"总计"文字
          if (index === 0) {
            sums[index] = '总计';
            return;
          }
          
          // 只计算昨日炉位数量和今日炉位数量
          if (column.property === 'lw_yestday' || column.property === 'lw_today') {
            const values = data.map(item => Number(item[column.property]) || 0);
            const sum = values.reduce((prev, curr) => {
              return prev + curr;
            }, 0);
            sums[index] = sum;
          } else {
            sums[index] = '';
          }
        });
        return sums;
      },
      // 打开合并配置重量弹窗
      openPermissionDialog(row) {
        // console.log('打开合并配置重量对话框:', row, this.value);
        const date = this.value;
        const dvc = row.dvc;

        // 保存当前行数据
        this.currentRow = { ...row };
        this.hebing_data = []; // 清空合并数据
        this.new_hebing_data = [];
        this.deletedID = [];
        this.del_xishi_id = [];

        // 更新选项数据
        this.updateDvcOptions(row.dvc_name);

        axios.post('/api/query-hebing-weight', { date, dvc})
          .then(response => {
            if (response.data && response.data.data) {
              this.hebing_data = response.data.data.map(item => ({
                ...item,
              }));
              console.log("获取到的合并配置数据",this.hebing_data)
              // this.hebing_data.forEach(item=>{
              //   console.log(item)
              //   this.updateHebingData(item)
              // })
              // this.new_hebing_data[0].dvc_weight = this.roundTo50_00(this.new_hebing_data[0].dvc_weight)

              // 获取合并后的数据
              if (this.hebing_data.length > 0){
                const hebingData = this.hebing_data
                axios.post('/api/query-new-hebing-weight', { date, hebingData})
                .then(response => {
                  if (response.data && response.data.data) {
                    this.new_hebing_data = response.data.data.map(item => ({
                      ...item,
                    }));
                  }
                })
                .catch(error => {
                  console.error('查询失败:', error);
                  ElMessage.error('查询失败');
                  this.new_hebing_data = [];
                });
              }
            }
          })
          .catch(error => {
            console.error('查询失败:', error);
            ElMessage.error('查询失败');
            this.hebing_data = [];
          });

        // 显示对话框
        this.permissionDialogVisible = true;
      },
      handleMerge(row) {
        const index = this.mergedData.findIndex(item => item.dvc === row.dvc);
        if (index === -1) {
          this.mergedData.push({ ...row });
          row.isSelected = true;
          ElMessage.success('已添加到合并列表');
        } else {
          this.mergedData.splice(index, 1);
          row.isSelected = false;
          ElMessage.info('已从合并列表移除');
        }
      },
      // 弹窗-取消
      handleCancel() {
        this.permissionDialogVisible = false;
        this.currentRow = null;
        this.hebing_data = [];
        this.deletedID = [];
        this.new_hebing_data = [];
        this.del_xishi_id = [];
        // console.log('删除行ID：',this.deletedID);
      },
      // 弹窗-保存
      handleSave() {
        // 去除所有输入中的空格
        const clean = obj => {
          Object.keys(obj).forEach(key => {
            if (typeof obj[key] === 'string') {
              obj[key] = obj[key].replace(/\s+/g, '');
            }
          });
        };

        this.hebing_data.forEach(row => clean(row));
        this.new_hebing_data.forEach(row => clean(row));
        if (this.currentRow) clean(this.currentRow);
        
        // 验证数据完整性
        const invalidRow = this.hebing_data.find(row => 
          !row.dvc || !row.dvc_name || !row.dvc_weight
        );

        if (invalidRow) {
          ElMessage.warning('请完整填写所有数据');
          return;
        }
        console.log("保存：",this.hebing_data,this.new_hebing_data,this.deletedID);
        if (this.hebing_data.length > 0 || this.deletedID.length > 0){
          this.updateData(this.hebing_data,this.value,this.new_hebing_data);
        }
        
        this.deletedID = [];
        this.del_xishi_id = [];
        this.permissionDialogVisible = false;

      },

      // 添加合并行
      addMergeRow(row) {
        // console.log("新增:",this.hebing_data.length,"当前行数据：",row);
        let xs_id = '';
        if (this.hebing_data.length > 1){
          xs_id = this.hebing_data[0].xishi_ID;
        }
        if (this.hebing_data.length == 0){
          const thisRow = {
            ID: '',
            date: this.value,
            xishi_ID: xs_id,
            dvc: row.dvc,
            dvc_name: row.dvc_name,
            dvc_weight: row.suggest_config_weight,
            available_time: row.available_time,
          };
          this.hebing_data.push(thisRow);
          this.updateHebingData(this.hebing_data[0])
        }
        
        const newRow = {
          ID: '',
          date: this.value,
          xishi_ID: xs_id,
          dvc: '',
          dvc_name: '',
          dvc_weight: '',
          available_time: '',
        };
        this.hebing_data.push(newRow);
        // console.log("新增:",this.value,this.hebing_data);
      },

      // 删除合并行
      removeMergeRow(index) {
        // console.log("------------------------删除------------------------");
        console.log("hebing:",this.hebing_data[index],"new_hebing:",this.new_hebing_data);
        const ID = this.hebing_data[index].ID;
        const xishi_ID = this.hebing_data[index].xishi_ID;
        if (this.hebing_data[index].ID){
          this.deletedID.push([ID])
        }
        
        this.hebing_data.splice(index, 1);
        this.calc_hebing_data();
        if (this.new_hebing_data.length == 0){
          this.del_xishi_id.push([xishi_ID])
        }
        // console.log("hebing:",this.hebing_data,"new_hebing:",this.new_hebing_data);
        // console.log("------------------------------------------------");
      },

      // 将数字进为50或100结尾
      roundTo50_00(number) {
        const num = number % 100
        if (num == 0) {
          return number
        }
        else if (num <= 50){
          return number - num + 50
        }
        else if (num > 50){
          return number - num + 100
        }
      },

      // 处理储槽编号变化
      handleDvcChange(value, row, index) {
        // 根据选择的储槽编号更新其他字段
        const selectedDvc = this.dvcOptions.find(item => item.dvc === value);
        if (selectedDvc) {
          console.log("selectedDVC",selectedDvc)
          row.dvc_name = selectedDvc.dvc_name;
          row.dvc_weight = selectedDvc.suggest_config_weight || '';
          row.available_time = selectedDvc.available_time,
          
          this.updateHebingData(this.hebing_data);
          this.new_hebing_data[0].dvc_weight = this.roundTo50_00(this.new_hebing_data[0].dvc_weight)
        }
      },

      // 修改重量值后改变合并和重量
      calc_hebing_data() {
        let max_ghl = '';
        let weight = 0;
        let dvc = ''
        let dvc_name = ''
        console.log(this.hebing_data);
        if (this.hebing_data.length > 0){
          this.hebing_data.forEach(item=>{
          const ghl = parseFloat(item.dvc_name.split("(")[1]?.split(")")[0]);
          if (max_ghl == ''){
            max_ghl = ghl;
            dvc = item.dvc;
            dvc_name = item.dvc_name;
          }
          if (ghl > max_ghl){
            max_ghl = ghl;
            dvc = item.dvc;
            dvc_name = item.dvc_name;
          }
          })
          this.hebing_data.forEach(item=>{
            const ghl = parseFloat(item.dvc_name.split("(")[1]?.split(")")[0]);
            weight = weight + item.dvc_weight * ghl / max_ghl;
          })
          this.new_hebing_data[0].dvc = dvc;
          this.new_hebing_data[0].dvc_name = dvc_name;
          this.new_hebing_data[0].dvc_weight = this.roundTo50_00(weight);
        }else{
          this.new_hebing_data = []
        }
        
      },

      //更新合并后的信息
      updateHebingData(selectedDvcs) {
        console.log("需合并数据：",selectedDvcs)
        this.new_hebing_data = []
        for (let i=0; i<selectedDvcs.length; i++){
          let selectedDvc = selectedDvcs[i]
          // 动态选择 dvc_weight 的值
          const selectedWeight = selectedDvc.suggest_config_weight !== undefined ? selectedDvc.suggest_config_weight : selectedDvc.dvc_weight || 0;
          // console.log("计算得到的 selectedWeight:", selectedWeight, "类型:", typeof selectedWeight);
          if (this.new_hebing_data.length){
            // console.log("信息1",this.new_hebing_data);
            let dvc = this.new_hebing_data[0].dvc;
            let dvc_name = this.new_hebing_data[0].dvc_name;
            let dvc_weight = this.new_hebing_data[0].dvc_weight;

            let ghl1 = parseFloat(dvc_name.split("(")[1]?.split(")")[0]);
            let ghl2 = parseFloat(selectedDvc.dvc_name.split("(")[1]?.split(")")[0]);
            let available_time1 = parseFloat(this.new_hebing_data[0].available_time);
            let available_time2 = parseFloat(selectedDvc.available_time);
            // console.log(ghl1,ghl2)
            if (!isNaN(ghl1) && !isNaN(ghl2)){
              if (ghl1 == ghl2){
                console.log("固含量相等：",this.new_hebing_data[0].available_time,selectedDvc.available_time)
                if (available_time1 > available_time2){
                  this.new_hebing_data[0].dvc = selectedDvc.dvc;
                  this.new_hebing_data[0].dvc_name = selectedDvc.dvc_name;
                  this.new_hebing_data[0].available_time = selectedDvc.available_time;
                  this.new_hebing_data[0].dvc_weight = dvc_weight + selectedWeight;
                }else{
                  this.new_hebing_data[0].dvc_weight = dvc_weight + selectedWeight;
                }
              }
              else if (ghl1 > ghl2){
                dvc_weight = dvc_weight + selectedWeight*ghl2/ghl1;
                this.new_hebing_data[0].dvc_weight = dvc_weight;
              }else{
                // console.log("ghl1 < ghl2")
                this.new_hebing_data[0].dvc = selectedDvc.dvc;
                this.new_hebing_data[0].dvc_name = selectedDvc.dvc_name;
                dvc_weight = dvc_weight*ghl1/ghl2 + selectedWeight;
                this.new_hebing_data[0].dvc_weight = dvc_weight;
                this.new_hebing_data[0].available_time = selectedDvc.available_time;
              }
            }else{
              if (dvc_name.split("(")[1]?.split(")")[0] == selectedDvc.dvc_name.split("(")[1]?.split(")")[0]){
                if (available_time1 > available_time2){
                  this.new_hebing_data[0].dvc = selectedDvc.dvc;
                  this.new_hebing_data[0].dvc_name = selectedDvc.dvc_name;
                  this.new_hebing_data[0].available_time = selectedDvc.available_time;
                  this.new_hebing_data[0].dvc_weight = dvc_weight + selectedWeight;
                }else{
                  this.new_hebing_data[0].dvc_weight = dvc_weight + selectedWeight;
                }
              }else if (dvc_name.split("(")[1]?.split(")")[0] > selectedDvc.dvc_name.split("(")[1]?.split(")")[0]){
                dvc_weight = dvc_weight + selectedWeight;
                this.new_hebing_data[0].dvc_weight = dvc_weight;
              }else{
                this.new_hebing_data[0].dvc = selectedDvc.dvc;
                this.new_hebing_data[0].dvc_name = selectedDvc.dvc_name;
                dvc_weight = dvc_weight + selectedWeight;
                this.new_hebing_data[0].dvc_weight = dvc_weight;
                this.new_hebing_data[0].available_time = selectedDvc.available_time;
              }
              
            }
            
            console.log("信息2",this.new_hebing_data);
          }else{
            console.log("准备 push，selectedDvc:", selectedDvc, "selectedWeight:", selectedWeight);
            const newItem = {
              ID: '',
              xishi_id: '',
              date: this.value,
              dvc: selectedDvc.dvc,
              dvc_name: selectedDvc.dvc_name,
              dvc_weight: selectedWeight,
              available_time: selectedDvc.available_time
            };
            this.new_hebing_data.push(newItem)
            console.log("push 后数据:",this.new_hebing_data)
          }
        }

      },

      // 更新储槽编号选项
      updateDvcOptions(dvcName) {
        if (!dvcName) return;
        // 从原始数据中筛选出相同浸润剂品种的储槽编号
        this.dvcOptions = this.tableData.filter(item => 
          item.dvc_name.split("(")[0] === dvcName.split("(")[0]
        );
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

.permission-dialog .el-checkbox {
  margin-bottom: 10px;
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

/* 弹窗样式 */
.dialog-content {
  padding: 20px;
}

.current-row-info {
  margin-bottom: 30px;
}

.current-row-info h3 {
  margin-bottom: 15px;
  color: #303133;
  font-size: 16px;
}

.hebing-table {
  margin-top: 20px;
}

.hebing-table h3 {
  margin-bottom: 15px;
  color: #303133;
  font-size: 16px;
}

.permission-dialog .el-descriptions {
  margin-bottom: 20px;
}

.permission-dialog .el-descriptions__label {
  width: 120px;
  background-color: #f5f7fa;
}

.permission-dialog .el-descriptions__content {
  padding: 12px 15px;
}

.permission-dialog .el-table {
  margin-top: 10px;
}

.permission-dialog .el-button {
  padding: 8px 15px;
}

/* 弹窗底部按钮样式 */
.dialog-footer {
  text-align: right;
  padding-top: 20px;
}

.dialog-footer .el-button {
  margin-left: 10px;
  min-width: 80px;
}

.dialog-footer .el-button--primary {
  background-color: #409EFF;
  border-color: #409EFF;
}

.dialog-footer .el-button--default {
  background-color: #fff;
  border-color: #dcdfe6;
  color: #606266;
}

.dialog-footer .el-button:hover {
  opacity: 0.85;
  transform: translateY(-2px);
}

/* 表格头部操作按钮样式 */
.table-header-actions {
  margin-bottom: 15px;
  text-align: right;
}

.table-header-actions .el-button {
  background-color: #67C23A;
  border-color: #67C23A;
}

/* 下拉框样式 */
.el-select {
  width: 100%;
}

.el-select .el-input__inner {
  text-align: center;
}

/* 数字输入框样式 */
.el-input-number {
  width: 100%;
}

.el-input-number .el-input__inner {
  text-align: center;
}

/* 删除按钮样式 */
.el-button--danger {
  background-color: #F56C6C;
  border-color: #F56C6C;
}

.el-button--danger:hover {
  background-color: #f78989;
  border-color: #f78989;
}
</style>