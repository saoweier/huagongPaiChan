<template>
    <div class="home-page">
        <NavBar />
        <div class="content"><router-view>
			<h1>浸润剂结余和消耗表格</h1>
            
			<el-form :inline="true	" class="demo-form-inline">
				<el-form-item label="日期">
					<el-date-picker
						v-model="value"
						type="date"
						format="YYYY/MM/DD"
						value-format="YYYY-MM-DD"
						placeholder="Pick a day"
            style="width: 150px;">
					</el-date-picker>
          <el-button type="primary" @click="fetchData">查询</el-button>
				</el-form-item>
        <el-form-item label="化工确认人" class="form-spacer">
					<el-select v-model="selectedHGR" placeholder="请选择化工确认人" style="width: 150px;" @change="handleHGRChange">
						<el-option
							v-for="item in hgConfirmers"
							:key="item.value"
							:label="item.label"
							:value="item.value">
						</el-option>
					</el-select>
				</el-form-item>
				<el-form-item label="拉丝配置人">
					<el-select v-model="selectedLSR" disabled="true" placeholder="请选择拉丝配置人" style="width: 150px;" >
            <el-option
							v-for="item in lsConfigurers"
							:key="item.value"
							:label="item.label"
							:value="item.value">
						</el-option>
					</el-select>
				</el-form-item>
				<!-- <el-form-item width="100%"> -->
					<!-- <el-radio-group v-model="radio">
						<el-radio value="202" border>101</el-radio>
						<el-radio value="202" border>102</el-radio>
					</el-radio-group> -->
					<!-- <el-button type="primary" style="margin-left: 2%;" @click="fetchData">查询</el-button>
				</el-form-item> -->
			</el-form>
			<div class="weight-sheet">
        <el-affix position="top" :offset="20" z-index="50">
          <el-button v-if="!hg_confirmed && tableData.length" type="primary" class="add-button" style="background-color: #67C23A;border-color: #67C23A;" @click="checkData">昨日消耗数据确认</el-button>
        </el-affix>
				<el-table v-if="tableData.length" :data="tableData" style="width: 1600px; height: 750px" border show-summary :summary-method="getSummaries">
          <el-table-column prop="ID" label="ID" v-if="false" />
					<el-table-column prop="dvc" label="低位槽编号" fixed width="100" >
            <template v-slot="scope">
              <span>{{ formatDvc(scope.row.dvc) }}</span>
            </template>
          </el-table-column>
					<el-table-column prop="dvc_name" label="浸润剂品种" fixed width="150" >
						<template v-slot="scope">
              <el-autocomplete v-model.trim="scope.row.dvc_name" :fetch-suggestions="searchQuery" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjlw_jrj_name')"/>
						</template>
					</el-table-column>
					<el-table-column label="昨日班别">
						<el-table-column label="昨日白班">
              <el-table-column prop="starting_weight_day" label="白班起始重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.starting_weight_day" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_day_data')" @input="calcDaydata(scope.row)"/>
                </template>
              </el-table-column>
							<el-table-column prop="feed_weight_day" label="白班配置重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.feed_weight_day" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_day_data')" @input="calcDaydata(scope.row)"/>
                </template>
              </el-table-column>
							<el-table-column prop="balance_weight_day" label="白班结余重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.balance_weight_day" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_day_data')" @input="calcDaydata(scope.row)"/>
                </template>
              </el-table-column>
							<el-table-column prop="used_weight_day" label="白班消耗重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.used_weight_day" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_day_data')" @input="calcUsedWeight(scope.row)" />
                </template>
              </el-table-column>
						</el-table-column>
						<el-table-column label="昨日晚班">
              <el-table-column prop="starting_weight_night" label="晚班起始重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.starting_weight_night" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_night_data')" @input="calcNightdata(scope.row)"/>
                </template>
              </el-table-column>
							<el-table-column prop="feed_weight_night" label="晚班配置重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.feed_weight_night" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_night_data')" @input="calcNightdata(scope.row)"/>
                </template>
              </el-table-column>
							<el-table-column prop="balance_weight_night" label="晚班结余重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.balance_weight_night" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_night_data')" @input="calcNightdata(scope.row)"/>
                </template>
              </el-table-column>
							<el-table-column prop="used_weight_night" label="晚班消耗重量" width="120" >
                <template v-if = "!hg_confirmed" v-slot="scope">
                  <el-input v-model="scope.row.used_weight_night" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_night_data')" @input="calculateValues(scope.row)" />
                </template>
              </el-table-column>
						</el-table-column>
					</el-table-column>
          <el-table-column prop="lw_yestday" label="昨日炉位数量" width="70" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.lw_yestday" :disabled="!scope.row.disabled " @input="calculateValues(scope.row)" />
            </template> -->
          </el-table-column>
          <el-table-column v-if="ls_confirmed" prop="lw_today" label="今日炉位数量" width="70" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.lw_today" :disabled="!scope.row.disabled " @input="calculateValues(scope.row)" />
            </template> -->
          </el-table-column>
          <el-table-column v-if="false" prop="xxh_number" label="小循环数量" width="70" />
          <el-table-column v-if="ls_confirmed" prop="lw_change" label="炉位变更数量" width="70">
            <template #default="scope">
              <div :style="{
                display: 'block',
                backgroundColor: scope.row.lw_change == 0 ? 'white' : (scope.row.lw_change > 0 ? 'lightblue' : 'lightgreen')
              }">{{ scope.row.lw_change }}</div>
            </template>
          </el-table-column>
          <el-table-column v-if="ls_confirmed" prop="changeLwTime" label="炉位变更时间" width="80" />
          <el-table-column v-if="ls_confirmed" prop="isNew" label="是否新增" width="60" >
            <template v-slot="scope">
              <el-checkbox 
                v-model="scope.row.isNew" 
                :disabled="!scope.row.disabled"
                @change="changeLW(scope.row)">
              </el-checkbox>
            </template>
          </el-table-column>
          <el-table-column prop="pzxs" label="配置系数" width="85" >
            <template v-slot="scope">
              <el-input v-model="scope.row.pzxs" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_jrj_pzxs')" @input="calculateValues(scope.row)"/>
            </template>
          </el-table-column>
          <el-table-column v-if="ls_confirmed" prop="xhsd" label="消耗速度(kg/h)" width="80" />
          <el-table-column prop="used_weight" label="昨日消耗量" width="80" />
          <el-table-column  prop="suggest_weight" label="建议配置量" width="80" />
          <el-table-column v-if="ls_confirmed" prop="ls_weight" label="拉丝建议配置量" width="80" >
            <!-- <template v-slot="scope">
              <el-input v-model="scope.row.ls_weight" :disabled="!scope.row.disabled" @input="calculateValues(scope.row)"/>
            </template> -->
          </el-table-column>
					<el-table-column v-if="ls_confirmed" prop="suggest_config_weight" label="化工实际配置量" width="100" >
            <template v-slot="scope">
              <el-input v-model="scope.row.suggest_config_weight" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_suggest_config')" @input="calculateValues(scope.row)"/>
            </template>
          </el-table-column>
          <el-table-column v-if="ls_confirmed" prop="balance_weight_tomorrow" label="明日预计结余" width="80" />
          <el-table-column v-if="ls_confirmed" prop="available_time_tomorrow" label="预计用尽时间" width="100" >
            <template v-slot="scope">
              <span>{{ calcfinaltime(scope.row) }}</span>
            </template>
          </el-table-column>
          <!-- <el-table-column prop="available_time" label="剩余可用时间" width="110" >
            <template v-slot="scope">
              <el-input v-model="scope.row.available_time" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_available_time')" />
            </template>
          </el-table-column> -->
          <el-table-column v-if="ls_confirmed" prop="beizhu" label="备注" width="100" >
            <template v-slot="scope">
              <el-input v-model="scope.row.beizhu" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjxh_suggest_config')"/>
            </template>
          </el-table-column>
          <el-table-column v-if="hasEditPermission()" label="操作" width="160" >
            <template v-slot="scope">
              <el-button v-if="scope.row.edit" type="success"
                @click="confirmEdit(scope.row)">保存
              </el-button>
              <el-button v-else type="primary" :style="{display: 'inline'}"
                @click="startEdit(scope.row)">编辑
              </el-button>
              <el-button v-if="scope.row.edit" 
                type="warning" @click="cancelEdit(scope.row)">取消
              </el-button>
              <!-- <el-button type="danger" @click="handleConfig(scope.row)">删除</el-button> -->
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
    name: 'jrjxh_day',
    components: {
      NavBar,
    },
    data() {
      return {
        value: new Date().toISOString().slice(0, 10), // 默认值为今日（YYYY-MM-DD）
        radio: "202",	//产线
        tableData: [],	//原始数据
        refreshInterval: null, // 定时器 ID
        ls_confirmed: false,
        hg_confirmed: false,
        changeData: [],
        flag: false,
        rcpList: [],
        rcp_xhsd: [],
        selectedHGR_id: '', //化工人员ID
        selectedLSR_id: '', //拉丝人员ID
        selectedHGR: '', // 选中的化工确认人
        selectedLSR: '', // 选中的拉丝配置人
        // 化工确认人列表
        hgConfirmers: [
          { value: '钱云庆', label: '钱云庆' },
          { value: '翁享龙', label: '翁享龙' },
          { value: '缪建富', label: '缪建富' },
          { value: '徐佳', label: '徐佳' },
          { value: '钟奇华', label: '钟奇华' },
          { value: '钟少杰', label: '钟少杰' },
          { value: '汪健伟', label: '汪健伟' }
        ],
        // 拉丝配置人列表
        lsConfigurers: [
        ],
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
      this.getRcpList();
    },
    setup() { 
      const store = useStore();
      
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
          'edit_jrjxh_jrj_name',
          'edit_jrjxh_day_data',
          'edit_jrjxh_night_data',
          'edit_jrjxh_lw_today',
          'edit_jrjxh_jrj_pzxs',
          'edit_jrjxh_suggest_config',
          'edit_jrjxh_available_time'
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
      getRcpList(){
        const rcpData = []
        axios.post('/api/query-jrj-config')
        .then(response => {
          if (response.data && response.data.data) {
            this.rcpData = response.data.data.map(item => ({
              ...item
            }));

            this.rcpData.forEach(item=>{
              this.rcpList.push(item.dvc_name)
            });
            // 将 dvc_name 和 xhsd 以键值对形式推入 rcp_xhsd
            this.rcp_xhsd = this.rcpData
            .filter(item => item.dvc_name) // 过滤掉空值
            .reduce((acc, item) => {
              acc[item.dvc_name] = item.xhsd;
              return acc;
            }, {});
          } else {
            this.rcpList = [];
            console.log('未获取到数据');
          }
          this.loading = false;
        })
        .catch(error => {
          console.error('查询失败:', error);
          ElMessage.error('查询失败');
          this.rcpList = [];
        });
      },
      searchQuery(queryString, cb){
        let results = queryString
          ? this.rcpList.filter(item => item.toLowerCase().includes(queryString.toLowerCase()))
          : [];
        cb(results.map(item => ({ value: item })));
      },
      formatDvc(dvc){
        if (!dvc || dvc.length === 0) return '';
        return dvc.replace('dvc', '') + '#';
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
            this.checkNew(); 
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
      // 刷新数据
      refreshData() {
        if (!this.value) {
          ElMessage.warning('请选择日期');
          return;
        }
        this.fetchData();
        this.checkNew();
      },
      checkData() {
        if (this.selectedHGR) {
          this.$confirm('是否确认修改？', '提示', {
            confirmButtonText: '确认',
            cancelButtonText: '取消',
            type: 'warning'
          }).then(() => {
            const date = this.value;
            const line = this.radio;

            return axios.post('/api/check-data', { date,line })
            .then(response => {
                if (response.data && response.data.success === 200) {
                  ElMessage.success('更新成功');
                  this.refreshData();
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
          });
        }else{
          this.$confirm('请先选择化工确认人员？', '提示', {
            confirmButtonText: '确认',
            cancelButtonText: '取消',
            type: 'warning'
          })
        }
         

      },
      calcfinaltime(row){
        if (!row.dvc_name || row.dvc.includes("手工罐")){
          let formatted = null
          return formatted
        }
        let time = row.available_time_tomorrow
        if (!time){
          time = 0
        }
        // 步骤 1：解析 this.value 为 Date 对象
        let baseDate = new Date(this.value);
        // console.log(baseDate,this.value)

        // 步骤 2：加 1 天并加 8 小时
        baseDate.setDate(baseDate.getDate() + 1); // 加 1 天
        baseDate.setHours(8, 0, 0, 0); // 设置为 08:00:00
        // console.log(baseDate)

        // 步骤 3：加 time 小时
        let additionalHours = parseFloat(time); // 转换为数字
        let totalMinutes = additionalHours * 60 + (8 * 60); // 转换为分钟,多+8小时以应对toISOString转化为UTC时间
        baseDate.setMinutes(baseDate.getMinutes() + totalMinutes); // 增加分钟
        
        // console.log(baseDate.toISOString().slice(5, 16))
        let formatted = baseDate.toISOString().slice(5, 16).replace('T', ' ');
        // let formatted
        // console.log(formatted); // 输出如: 2025-08-26 17:30:00
        
        return formatted
      },
      fetchData() {
        this.selectedHGR = ''
        this.selectedLSR = ''
		    console.log(this.value)
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const line = this.radio;
        const localUsername = localStorage.getItem('username');
        axios.post('/api/query-jrjxh-data', { date, line})
          .then(response => {
            if (response.data && response.data.data) {
              this.tableData = response.data.data.map(item => ({
                ...item,
                edit: false,
                disabled: false,
                username: localUsername
              }));
              this.total = response.data.total || 0; // 总条数
              
              this.hg_confirmed = this.tableData.some(item => item.hg_confirmed === true)
              this.ls_confirmed = this.tableData.some(item => item.ls_confirmed === true)
              this.checkNew();
              this.checkTabledata()
              console.log('获取到的数据:', this.tableData,this.hg_confirmed,this.ls_confirmed);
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
          this.getHGLSRY()
      },
      checkTabledata(){
        this.tableData.forEach(item=>{
          // console.log("tabledata数据:",item.dvc_name)
          if(item.dvc_name == ' ' || item.dvc_name == null){
            // console.log("无dvc_name")
            item.dvc_name = null
            item.starting_weight_day = null
            item.starting_weight_night = null
            item.suggest_config_weight = null
            item.suggest_weight = null
            item.today_finish_num = null
            item.today_finish_time = null
            item.used_weight = null
            item.used_weight_day = null
            item.used_weight_night = null
            item.xhsd = null
            item.xxh_number = null
            item.pzxs = null
            item.lw_yestday = null
            item.lw_today = null
            item.lw_change = null
            item.ls_weight = null
            item.feed_weight_night = null
            item.feed_weight_day = null
            item.changeLwTime = null
            item.beizhu = null
            item.balance_weight_tomorrow = null
            item.available_time_tomorrow = null
            item.available_time = null
          }
        });
      },
      checkNew(){
        // 查询拉丝有无临时修改炉位数据
        const gongduan = 'hg';
        const date = this.value;
        const line = this.radio;
        const localUsername = localStorage.getItem('username');

        axios.post('/api/get-interim-data', { date, line, gongduan})
        .then(response => {
          if (response.data && response.data.data) {
            this.changeData = response.data.data.map(item => ({
              ...item,
              username: localUsername
            }));
            if(this.changeData.length > 0){
              this.flag = true;
            }
            // console.log(this.changeData,this.flag)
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
      updateData(row) {
        console.log('正在更新行数据:', row);
        return axios.post('/api/update-jrjxh-data', { row })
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
      // 获取今日化工确认人和拉丝确认人
      getHGLSRY() {
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const line = this.radio;
        axios.post('/api/get-hgls-rylxb', { date, line})
          .then(response => {
            // console.log("666666666666666666666666",response.data.data)
            response.data.data.forEach(item=>{
              console.log(item);
              if (item.gd == 'HG'){
                this.selectedHGR = item.name
                this.selectedHGR_id = item.ID
                console.log(item,this.selectedHGR_id)
              }else{
                this.selectedLSR = item.name
                this.selectedLSR_id = item.ID
              }
            });
            console.log(this.selectedHGR,this.selectedLSR)
          })
          .catch(error => {
            console.error('查询失败:', error);
            ElMessage.error('查询失败');
            this.selectedHGR = '';
            this.selectedLSR = '';
            this.selectedHGR_id = '';
            this.selectedLSR_id = '';
          });
      },
      updateHGLSRY(gongduan) {
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const line = this.radio;
        const selectedHGR_id = this.selectedHGR_id;
        const selectedLSR_id = this.selectedLSR_id;
        let selectedRY = ''
        let selectedID = ''
        if (gongduan == 'HG'){
          selectedRY = this.selectedHGR;
          selectedID = selectedHGR_id;
        }else{
          selectedRY = this.selectedLSR;
          selectedID = selectedLSR_id
        }

        return axios.post('/api/update-hglsry', { date,line,selectedID,gongduan,selectedRY })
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
      // 处理化工确认人选择变化
      handleHGRChange(value) {
        console.log('选择的化工确认人:', value);
        this.updateHGLSRY("HG")
        this.getHGLSRY()
      },
      // 处理拉丝配置人选择变化
      handleLSRChange(value) {
        console.log('选择的拉丝配置人:', value);
        this.updateHGLSRY("LS")
        this.getHGLSRY()
      },
      getTimeDiff(strtime1, strtime2) {
        const date1 = new Date(strtime1);
        const date2 = new Date(strtime2);

        if (isNaN(date1) || isNaN(date2)) {
          return '无效的时间格式'
        }
        //毫秒差
        const diffInMs = Math.abs(date2 - date1);
        //秒差
        const seconds = Math.floor(diffInMs / 1000);
        //分钟差
        const minutes = Math.floor(seconds / 60);
        //小时差
        const hours = Math.floor(minutes / 60);

        return hours;
      },
      calcUsedWeight(row) {
        const used_weight_day = parseFloat(row.used_weight_day) || 0;
        const used_weight_night = parseFloat(row.used_weight_night) || 0;
        row.used_weight = used_weight_day + used_weight_night;
      },
      calcDaydata(row) {
        // 昨日白班数据更新
        const starting_weight_day = parseFloat(row.starting_weight_day) || 0;
        const feed_weight_day = parseFloat(row.feed_weight_day) || 0;
        const balance_weight_day = parseFloat(row.balance_weight_day) || 0;

        row.used_weight_day = starting_weight_day + feed_weight_day - balance_weight_day;
        row.used_weight = row.used_weight_day + row.used_weight_night;
        console.log(row)
      },
      calcNightdata(row) {
        // 昨日晚班数据更新
        const starting_weight_night = parseFloat(row.starting_weight_night) || 0;
        const feed_weight_night = parseFloat(row.feed_weight_night) || 0;
        const balance_weight_night = parseFloat(row.balance_weight_night) || 0;

        row.used_weight_night = starting_weight_night + feed_weight_night - balance_weight_night;
        row.used_weight = row.used_weight_day + row.used_weight_night;

        this.calculateValues(row);
      },
      calculateValues(row) {
        console.log("数据计算",row)
        let used_weight_day = parseFloat(row.used_weight_day) || 0;
        let used_weight_night = parseFloat(row.used_weight_night) || 0;
        let pzxs = parseFloat(row.pzxs) || 0;
        let lw_yestday = parseFloat(row.lw_yestday) || 0;
        let lw_today = parseFloat(row.lw_today) || 0;
        let used_weight = parseFloat(row.used_weight) || 0;
        let suggest_weight = parseFloat(row.suggest_weight) || 0;
        let xhsd = parseFloat(row.xhsd) || 0;
        let available_time = parseFloat(row.available_time) || 0;
        let balance_weight_night = parseFloat(row.balance_weight_night) || 0;
        let suggest_config_weight = parseFloat(row.suggest_config_weight) || 0;
        let balance_weight_tomorrow = parseFloat(row.balance_weight_tomorrow) || 0;
        let available_time_tomorrow = parseFloat(row.available_time_tomorrow) || 0;
        let xxh_number = parseFloat(row.xxh_number) || 0;
        let pudi_weight = 0;
        let changetime = row.changeLwTime;
        let hours = 0;
        const starttime = this.value + ' 08:00:00';

        if(row.changeLwTime){
          hours = this.getTimeDiff(changetime,starttime);
          // console.log(hours)
        }

        // 昨日总消耗更新
        used_weight = used_weight_day + used_weight_night;
        // 判断是否新增
        if(row.isNew){
          let xhsd_day = this.rcp_xhsd[row.dvc_name];
          
          if (row.dvc.slice(-2) in ['25']){
            pudi_weight = 100;
          }else{
            pudi_weight = 350;
          }
          // console.log(xhsd_day,row,pudi_weight);
          suggest_weight = xhsd_day/24 * row.lw_today * (24-hours) + (xxh_number * 70) + pudi_weight;
          balance_weight_night = 0;
          used_weight_night = 0;
        }else{
          suggest_weight = (used_weight_night * 2 * pzxs + (xxh_number * 70)).toFixed(0);
          // console.log("建议配置量计算",row.suggest_weight)
        }
        // 消耗速度更新
        if(lw_yestday && used_weight_night){
          // 计算今日建议配置重量
          // row.suggest_config_weight = ((row.used_weight_night / row.lw_yestday) * row.lw_today * 2 * row.pzxs + (xxh_number * 70)).toFixed(0);
          if (lw_today){
            xhsd = ((used_weight_night/12/lw_yestday) * lw_today).toFixed(2);
          }else{
            xhsd = (used_weight_night/12).toFixed(2);
          }
        }else{
          // row.suggest_config_weight = row.suggest_weight;
          xhsd = this.rcp_xhsd[row.dvc_name] / 24 * lw_today;
        }
        // 剩余可用时间更新
        available_time = xhsd == 0? 0 : (balance_weight_night/xhsd).toFixed(2);
        // 明日预计结余更新
        balance_weight_tomorrow = (balance_weight_night + suggest_config_weight) - (xhsd * 24).toFixed(0);
        // 明日预计剩余时间更新
        available_time_tomorrow = xhsd == 0? 0 : (balance_weight_tomorrow/xhsd).toFixed(2);

        // 更新数据
        row.used_weight = used_weight;
        row.suggest_weight = suggest_weight;
        row.xhsd = xhsd;
        row.available_time = available_time;
        row.balance_weight_tomorrow = balance_weight_tomorrow;
        row.available_time_tomorrow = available_time_tomorrow;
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
      // 编辑
      startEdit(row) {
        const checkRow = { ...row };
        const date = this.value

        axios.post('/api/query-linestatus', { date, checkRow})
        .then(response => {
          console.log(response.data.flag, response.data.success)
          if (response.data.flag == true && response.data.success == 200) {
            // 保存原始值以供取消时使用
            row.originalValues = { ...row };
            row.edit = true;
            row.disabled = true;
            this.stopAutoRefresh(); // 编辑时暂停自动刷新
            console.log('开始编辑行:', row);
          } else {
            ElMessage.warning('加料已完成，无法进行编辑');
          }
        })
        .catch(error => {
          console.error('查询失败:', error);
          ElMessage.error('查询失败');
        });
        
        
      },
      // 保存
      confirmEdit(row) {
        row.edit = false;
        row.disabled = false;
        
        // this.calculateValues(row);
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
              type:'success'
            });
            
            this.refreshData(); // 重新加载数据
            this.startAutoRefresh(); // 编辑结束恢复自动刷新
          }
        });
      },    
      // 取消
      cancelEdit(row) {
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
        this.startAutoRefresh(); // 编辑取消后恢复自动刷新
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
          if (column.property === 'lw_yestday' || column.property === 'lw_today' ||
            column.property === 'used_weight_day' || column.property === 'used_weight_night' || column.property === 'used_weight' ||
            column.property === 'suggest_weight' || column.property === 'ls_weight' || column.property === 'suggest_config_weight'
          ) {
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
      handleCancel(){
        this.flag = false;
      },
      handleSave(){
        this.flag = false;
        const changeData = this.changeData;
        const date = this.value;
        const localUsername = localStorage.getItem('username');
        console.log(changeData)
        return axios.post('/api/update-lwchange-status', { changeData,date,localUsername })
         .then(response => {
            if (response.data && response.data.success === 200) {
              ElMessage.success('更新成功');
              this.refreshData()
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
      getCellStyle(row){
        console.log("lw_change",row)
        const value = parseFloat(row.lw_change) || 0
        console.log("lw_change",value)
        const baseStyle = {
          width: '100%',
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          margin: '-12px',
          padding: '12px',
          boxSizing: 'border-box'
        }

        if (value < 0) {
          console.log("负数")
          return { 
            ...baseStyle,
            backgroundColor: '#ffffff' };
        }else if (value > 0) {
          console.log("正数")
          return { 
            ...baseStyle,
            backgroundColor: '#e6f3ff' };
        }
        return { ...baseStyle };
      }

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
    max-width: 100%;
    overflow-x: auto;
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
    .demo-form-inline {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 15px;
    padding: 0 20px 10px 20px;
    background-color: transparent;
    border-radius: 0;
    margin-bottom: 10px;
    box-shadow: none;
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

    .form-spacer {
      margin-left: 40%;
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

    .permission-dialog .el-checkbox {
      margin-bottom: 10px;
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
  </style>
  
  <style>
    input[disabled], input:disabled, input.disabled {
      color: #000000;
      -webkit-text-fill-color: #000000;
      -webkit-opacity: 1;
      opacity: 1;
      font-weight: 900;
    }
 </style>