<template>
    <div class="home-page">
        <NavBar />
        <div class="content"><router-view>
			<h1>拉丝机炉位数量变化表</h1>
      
            
			<el-form :inline="true" class="demo-form-inline">
				<el-form-item label="日期">
					<el-date-picker
						v-model="value"
						type="date"
						format="YYYY/MM/DD"
						value-format="YYYY-MM-DD"
						placeholder="Pick a day"
						style="width: 150px;">
					</el-date-picker>
				</el-form-item>
				<el-form-item>
					<el-button type="primary" @click="fetchData">查询</el-button>
				</el-form-item>
				<el-form-item label="化工确认人" class="form-spacer">
					<el-select v-model="selectedHGR" disabled="true" placeholder="请选择化工确认人" style="width: 150px;">
						<el-option
							v-for="item in hgConfirmers"
							:key="item.value"
							:label="item.label"
							:value="item.value">
						</el-option>
					</el-select>  
				</el-form-item>
				<el-form-item label="拉丝配置人">
					<el-select v-model="selectedLSR" placeholder="请选择拉丝配置人" style="width: 150px;" @change="handleLSRChange">
						<el-option
							v-for="item in lsConfigurers"
							:key="item.value"
							:label="item.label"
							:value="item.value">
						</el-option>
					</el-select>
				</el-form-item>
				<!-- <el-form-item> -->
					<!-- <el-radio-group v-model="radio">
						<el-radio value="101" border>101</el-radio>
						<el-radio value="102" border>102</el-radio>
					</el-radio-group> -->
					<!-- <el-button type="primary" style="margin-left: 2%;" @click="fetchData">查询</el-button>  -->
				<!-- </el-form-item> -->
        
			</el-form>
			<div class="weight-sheet">
        <el-affix position="top" :offset="20" z-index="50">
          <el-button  v-if="ls_confirmed && tableData.length" type="primary" @click="openPermissionDialog()" class="add-button" style="background-color: #67C23A;border-color: #67C23A;">临时变更</el-button>
          <el-button  v-if="!ls_confirmed && tableData.length" type="primary" @click="checkLwData()" class="add-button" style="background-color: #67C23A;border-color: #67C23A;">炉位变更确认</el-button>
        </el-affix>
				<el-table 
					v-if="hg_confirmed" 
					:data="tableData" 
					style="width: 1600px; height: 750px" 
					border 
					stripe
					header-cell-class-name="table-header" 
					cell-class-name="table-cell"
					:row-class-name="getRowClassName"
					show-summary
					:summary-method="getSummaries"
					@sort-change="handleSortChange">
          <el-table-column prop="ID" label="ID" v-if="false" />
          <el-table-column prop="dvc" label="低位槽" fixed width="100" align="center" class-name="dvc-cell" sortable>
            <template v-slot="scope">
              <span>{{ formatDvc(scope.row.dvc) }}</span>
            </template>
          </el-table-column>
					<el-table-column v-if="!ls_confirmed" prop="dvc_name" label="浸润剂品种" fixed width="180" align="center" />
          <el-table-column v-else prop="dvc_name" label="浸润剂品种" fixed width="150" align="center" />
            <!-- <template v-if="!ls_confirmed" v-slot="scope">
              <el-autocomplete v-model.trim="scope.row.dvc_name" :fetch-suggestions="searchQuery" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjlw_jrj_name')" @change="changeLW(scope.row)"/>
						</template> -->
          <el-table-column prop="used_weight_day" label="昨日白班消耗" width="85" class-name="used-day-cell"></el-table-column>
          <el-table-column prop="used_weight_night" label="昨日晚班消耗" width="85" class-name="used-night-cell"></el-table-column>
          <el-table-column prop="used_weight" label="昨日合计消耗" width="85" class-name="used-total-cell"></el-table-column>
          <el-table-column prop="balance_weight_night" label="结余重量" width="60" class-name="balance-cell"></el-table-column>
          <!-- <el-table-column prop="lw_yestday" label="昨日炉位数量" width="80" align="center" v-if="false"/>
          <el-table-column prop="lw_change" label="炉位增减" width="90" align="center" v-if="false">
            <template v-if="!ls_confirmed" v-slot="scope">
              <el-input v-model.number="scope.row.lw_change" type="number" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjlw_lw_today') " @change="changeLW(scope.row)" class="center-input"/>
            </template>
          </el-table-column> -->
          <el-table-column prop="lw_today" label="今日炉位数量" width="80" align="center"/>
          <!-- <el-table-column prop="xxh_number" label="小循环增减" width="80" align="center" v-if="false">
            <template v-if="!ls_confirmed" v-slot="scope">
              <el-input v-model.number="scope.row.xxh_number" type="number" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjlw_lw_today') " @change="changeLW(scope.row)" class="center-input"/>
            </template>
          </el-table-column>
          <el-table-column prop="changeLwTime" label="炉位变更时间" width="130" v-if="false">
            <template v-if="!ls_confirmed" v-slot="scope">
              <el-time-picker
                v-model="scope.row.changeLwTime"
                format="HH:mm"
                value-format="HH:mm:00"
                :disabled="!scope.row.disabled"
                @change="changeLW(scope.row)"
                style="width:100%"
                placeholder="选择时间">
              </el-time-picker>
            </template>
          </el-table-column> -->
          <el-table-column prop="pzxs" label="配置系数" width="100" align="center" v-if="false"/>
          <el-table-column prop="suggest_weight" label="建议配置量" width="95" >
            <template v-slot="scope">
              <span :style="{ color: shouldHighlightWeight(scope.row.suggest_weight, scope.row.used_weight) ? 'red' : 'inherit' }">
                {{ scope.row.suggest_weight }}
              </span>
            </template>
          </el-table-column>
          <el-table-column prop="ls_weight" label="拉丝建议配置量" width="90" >
            <template v-if="!ls_confirmed" v-slot="scope">
              <el-input v-model="scope.row.ls_weight" :disabled="!hasColumnPermission('edit_jrjlw_lw_today')" @change="calculateValues(scope.row)"/>
            </template>
          </el-table-column>
          <el-table-column prop="yest_weight" label="昨日配置量" width="70" />
          <el-table-column prop="suggest_config_weight" label="化工实际配置量" width="90" v-if="ls_confirmed"></el-table-column>
          <el-table-column prop="xhsd" label="消耗速度" width="100" align="center" v-if="false"/>
          <el-table-column prop="balance_weight_tomorrow" label="明日预计结余重量" width="90" align="center" >
            <template #header><div>明日预计<br>结余重量</div></template>
          </el-table-column>
          <el-table-column prop="available_time_tomorrow" label="明日预计用尽时间" width="120" align="center" >
            <template #header><div>明日预计<br>用尽时间</div></template>
            <template v-slot="scope">
              <span>{{ calcfinaltime(scope.row) }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="today_finish_num" label="今日预计用尽顺序" width="100" align="center" sortable="custom" />
          <template #header><div>今日预计<br>用尽顺序</div></template>
          <el-table-column prop="today_finish_time" label="今日预计用尽时间" width="120" align="center" >
            <template #header><div>今日预计<br>用尽时间</div></template>
            <template v-slot="scope">
              <span>{{ calcfinaltime_today(scope.row) }}</span>
            </template>
          </el-table-column>
          <!-- <el-table-column prop="isNew" label="是否新增" width="60" >
            <template v-slot="scope">
              <el-checkbox 
                v-model="scope.row.isNew" 
                :disabled="!scope.row.disabled"
                @change="changeLW(scope.row)">
              </el-checkbox>
            </template>
          </el-table-column> -->
          <el-table-column v-if="!ls_confirmed" prop="beizhu" label="备注" width="150" />
          <el-table-column v-else prop="beizhu" label="备注" width="180" />
            <!-- <template v-if="!ls_confirmed" v-slot="scope">
              <el-input v-model="scope.row.beizhu" :disabled="!scope.row.disabled || !hasColumnPermission('edit_jrjlw_lw_today')" />
            </template> -->
          <el-table-column v-if="hasEditPermission() && !ls_confirmed" label="修改" width="90" >
            <template v-slot="scope">
              <el-button type="primary" size="default"
                @click="openLwChangeDialog(scope.row)">修改
              </el-button>
            </template>
          </el-table-column>
          <!-- <el-table-column v-if="hasEditPermission() && !ls_confirmed" label="操作" width="160" align="center" >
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
          </el-table-column> -->
				</el-table>
        <div v-else class="loading-container">
          <el-empty description="暂无数据或化工还未确认消耗数据" v-if="!loading"></el-empty>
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

    <el-dialog
    title="炉位临时变更"
    v-model="permissionDialogVisible"
    width="60%"
    class="permission-dialog"
    :close-on-click-modal="false"
    :close-on-press-escape="false"
    >
      <div class="dialog-content">
        <div class="hebing-table">
          <h3>炉位临时变更列表</h3>
          <div class="table-header-actions">
              <el-button type="primary" @click="addMergeRow()">添加变更行</el-button>
            </div>
					<el-table
            :data="changeData"
            style="width: 100%"
            border
						stripe
            header-cell-class-name="table-header"
            cell-class-name="table-cell"
          >
            <el-table-column prop="ID" label="ID" width="80" align="center" v-if="false"/>
            <el-table-column prop="date" label="日期" width="150" align="center" v-if="false"/>
            <el-table-column prop="cx" label="产线" width="150" align="center" v-if="false"/>
            <el-table-column prop="dvc" label="储槽编号" width="120" align="center">
              <template v-slot="scope">
                <span v-if="scope.row.flag">{{ formatDvc(scope.row.dvc) }}</span>
                <el-select 
                  v-if="!scope.row.flag"
                  v-model="scope.row.dvc" 
                  placeholder="请选择储槽编号"
                  @change="handleDvcChange($event, scope.row,scope.$index)"
                >
                  <el-option
                    v-for="item in dvcOptions"
                    :key="item.dvc"
                    :label="formatDvc(item.dvc)"
                    :value="item.dvc"
                  />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column prop="dvc_name" label="浸润剂品种" width="150" align="center">
              <template v-slot="scope">
                <el-input 
                  v-if="!scope.row.flag" 
                  v-model="scope.row.dvc_name" 
                  @input="handleDvcNameInput(scope.row)"
                  @blur="handleDvcNameBlur(scope.row)"
                  placeholder="请输入浸润剂品种"
                  :maxlength="50" />
              </template>
            </el-table-column>
            <el-table-column prop="used_weight_night" label="昨日晚班消耗量" width="100" class-name="used-night-cell"></el-table-column>
            <el-table-column prop="used_weight" label="昨日总消耗量" width="100" v-if="false"></el-table-column>
            <el-table-column prop="balance_weight_night" label="结余重量" width="60" v-if="false"></el-table-column>
            <el-table-column prop="lw_yestday" label="炉位变更前" width="70" align="center" />
            <el-table-column prop="lw_change" label="炉位变更数" width="80" align="center" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model.number="scope.row.lw_change" type="number"  @change="changeLW(scope.row)" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="lw_today" label="炉位变更后" width="70" align="center" />
            <el-table-column prop="xxh_number" label="小循环变更数" width="80" align="center" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model.number="scope.row.xxh_number" type="number"  @change="changeLW(scope.row)" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="changeLwTime" label="炉位变更时间" width="130" >
              <template v-slot="scope">
                <el-time-picker
                  v-if="!scope.row.flag"
                  v-model="scope.row.changeLwTime"
                  format="HH:mm"
                  value-format="HH:mm:00"
                  @change="changeLW(scope.row)"
                  style="width:100%"
                  placeholder="选择时间">
                </el-time-picker>
              </template>
            </el-table-column>
            <el-table-column prop="pzxs" label="配置系数" width="100" align="center" v-if="false"/>
            <el-table-column prop="suggest_weight" label="建议配置量" width="80" align="center" >
              <template v-slot="scope">
                <span :style="{ color: shouldHighlightWeight(scope.row.suggest_weight, scope.row.used_weight) ? 'red' : 'inherit' }">
                  {{ scope.row.suggest_weight }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="ls_weight" label="修改后配置量" width="90" align="center" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model="scope.row.ls_weight" @change="calculateValues(scope.row)"/>
              </template>
            </el-table-column>
            <el-table-column prop="suggest_config_weight" label="原配置量" width="80" align="center" v-if="false"/>
            <el-table-column prop="completed_weight" label="已完成配置量" width="80" align="center" />
            <el-table-column prop="xhsd" label="消耗速度" width="80" align="center"/>
            <el-table-column prop="balance_weight_tomorrow" label="明日预计结余重量" width="100" align="center"/>
            <el-table-column prop="available_time_tomorrow" label="明日预计用尽时间" width="100" align="center" >
              <template v-slot="scope">
                <span>{{ calcfinaltime(scope.row) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="isNew" label="是否新增" width="60" >
              <template v-slot="scope">
                <el-checkbox 
                  v-if="!scope.row.flag"
                  v-model="scope.row.isNew" 
                  @change="changeLW(scope.row)">
                </el-checkbox>
              </template>
            </el-table-column>
            <el-table-column prop="beizhu" label="备注" width="180" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model="scope.row.beizhu" />
              </template>
            </el-table-column>
            <!-- el-table-column prop="status" label="化工确认状态" width="80" align="center" / -->
            <el-table-column label="操作" width="100" align="center">
              <template v-slot="scope">
                <el-button
                  v-if="!scope.row.flag"
                  type="danger"
                  size="small"
                  @click="removeMergeRow(scope.$index)"
                >删除</el-button>
              </template>
            </el-table-column>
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

    <!-- 炉位修改调整弹窗 -->
    <el-dialog
    title="炉位修改调整"
    v-model="LwChangeDialogVisible"
    width="70%"
    class="permission-dialog"
    :close-on-click-modal="false"
    :close-on-press-escape="false"
    >
      <div class="dialog-content">
        <div class="hebing-table">
          <h3>炉位修改调整</h3>
					<el-table
            :data="currentRow"
            style="width: 100%"
            border
						stripe
            header-cell-class-name="table-header"
            cell-class-name="table-cell"
          >
            <el-table-column prop="ID" label="ID" width="80" align="center" v-if="false"/>
            <el-table-column prop="date" label="日期" width="150" align="center" v-if="false"/>
            <el-table-column prop="cx" label="产线" width="150" align="center" v-if="false"/>
            <el-table-column prop="dvc" label="储槽编号" width="60" align="center">
              <template v-slot="scope">
                <span>{{ formatDvc(scope.row.dvc) }}</span>
            </template>
            </el-table-column>
            <el-table-column prop="dvc_name" label="浸润剂品种" width="120" align="center">
              <template v-slot="scope">
                <el-input 
                  v-model="scope.row.dvc_name" 
                  @input="handleDvcNameInput(scope.row)"
                  @blur="handleDvcNameBlur(scope.row)"
                  @change="calculateValues(scope.row)"
                  placeholder="请输入浸润剂品种"
                  :maxlength="50" />
              </template>
            </el-table-column>
            <el-table-column prop="used_weight_night" label="昨日晚班消耗" width="60" class-name="used-night-cell"></el-table-column>
            <el-table-column prop="used_weight" label="昨日总消耗量" width="60" class-name="used-total-cell"></el-table-column>
            <el-table-column prop="balance_weight_night" label="结余重量" width="60" class-name="balance-cell"></el-table-column>
            <el-table-column prop="lw_yestday" label="昨日炉位数量" width="60" align="center" />
            <el-table-column prop="lw_change" label="炉位变更数" width="80" align="center" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model.number="scope.row.lw_change" type="number"  @change="changeLW(scope.row)" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="lw_today" label="今日炉位数量" width="60" align="center" />
            <el-table-column prop="xxh_number" label="小循环变更数" width="80" align="center" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model.number="scope.row.xxh_number" type="number"  @change="changeLW(scope.row)" class="center-input"/>
              </template>
            </el-table-column>
            <el-table-column prop="changeLwTime" label="炉位变更时间" width="120" >
              <template v-slot="scope">
                <el-time-picker
                  v-if="!scope.row.flag"
                  v-model="scope.row.changeLwTime"
                  format="HH:mm"
                  value-format="HH:mm:00"
                  @change="changeLW(scope.row)"
                  style="width:100%"
                  placeholder="选择时间">
                </el-time-picker>
              </template>
            </el-table-column>
            <el-table-column prop="pzxs" label="配置系数" width="100" align="center" v-if="false"/>
            <el-table-column prop="suggest_weight" label="建议配置量" width="80" align="center" >
              <template v-slot="scope">
                <span :style="{ color: shouldHighlightWeight(scope.row.suggest_weight, scope.row.used_weight) ? 'red' : 'inherit' }">
                  {{ scope.row.suggest_weight }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="ls_weight" label="拉丝配置量" width="90" align="center" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" v-model="scope.row.ls_weight" @change="calculateValues(scope.row)"/>
              </template>
            </el-table-column>
            <el-table-column prop="xhsd" label="消耗速度" width="80" align="center" v-if="false"/>
            <el-table-column prop="balance_weight_tomorrow" label="明日预计结余重量" width="80" align="center" />
            <el-table-column prop="available_time_tomorrow" label="明日预计用尽时间" width="80" align="center" >
              <template v-slot="scope">
                <span>{{ calcfinaltime(scope.row) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="isNew" label="是否新增" width="60" >
              <template v-slot="scope">
                <el-checkbox 
                  v-if="!scope.row.flag"
                  v-model="scope.row.isNew" 
                  @change="changeLW(scope.row)">
                </el-checkbox>
              </template>
            </el-table-column>
            <el-table-column prop="beizhu" label="备注" width="120" >
              <template v-slot="scope">
                <el-input v-if="!scope.row.flag" placeholder="请输入备注" v-model="scope.row.beizhu" />
              </template>
            </el-table-column>
            <!-- el-table-column prop="status" label="化工确认状态" width="80" align="center" / -->
            <!-- <el-table-column label="操作" width="100" align="center">
              <template v-slot="scope">
                <el-button
                  v-if="!scope.row.flag"
                  type="danger"
                  size="small"
                  @click="removeMergeRow(scope.$index)"
                >删除</el-button>
              </template>
            </el-table-column> -->
          </el-table>
        </div>
      </div>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="lwCancel">取 消</el-button>
          <el-button type="primary" @click="lwSave">保 存</el-button>
        </div>
      </template>
    </el-dialog>
</template>
  
  <script>
  import NavBar from '@/components/NavBar.vue';
  import axios from '@/axios';
  import { ElMessage } from 'element-plus';
  import { useStore } from 'vuex';
  import { ref, computed } from 'vue';


  export default { 
    name: 'lw_changes',
    components: {
      NavBar,
    },
    data() {
      return {
        value: new Date().toISOString().slice(0, 10), // 默认值为今日（YYYY-MM-DD）
        radio: "202",	//产线
        tableData: [],	//原始数据
        permissionDialogVisible: false,
        LwChangeDialogVisible: false,
        changeData: [], //变更数据
        dvcOptions: [],
        hg_confirmed: false,
        ls_confirmed: false,
        currentRow: [],
        localUsername: localStorage.getItem('username'),
        interimData: [],
        deletedID: [],
        rcpList: [],
        rcp_xhsd: [],
        isManualSorting: false, // 标记是否正在进行手动排序
        selectedHGR_id: '', //化工人员ID
        selectedLSR_id: '', //拉丝人员ID
        selectedHGR: '', // 选中的化工确认人
        selectedLSR: '', // 选中的拉丝配置人
        // 化工确认人列表
        hgConfirmers: [
        ],
        // 拉丝配置人列表
        lsConfigurers: [
          { value: '杨立伟', label: '杨立伟' },
          { value: '计滨峰', label: '计滨峰' },
          { value: '钟正', label: '钟正' },
          { value: '陆臻', label: '陆臻' }
        ],
      };
    },
    created() {
      this.checkLogin();
      this.fetchData();
      this.getRcpList();
    },
    setup() {
      const store = useStore();
      const tableData = ref([]);
      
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
    computed: {
      
    },
    methods: {
      // 计算建议配置量与昨日总消耗量的差距百分比
      calculateWeightDifference(suggestWeight, usedWeight) {
        if (!suggestWeight || !usedWeight || usedWeight === 0) {
          return 0;
        }
        const diff = Math.abs(suggestWeight - usedWeight) / usedWeight;
        return diff * 100; // 返回百分比
      },
      // 判断是否需要标红（差距≥10%）
      shouldHighlightWeight(suggestWeight, usedWeight) {
        return this.calculateWeightDifference(suggestWeight, usedWeight) >= 10;
      },
      // 计算时间差（分钟）
      calculateTimeDifference(updateTime, createTime) {
        if (!updateTime || !createTime) {
          return 0;
        }
        const update = new Date(updateTime);
        const create = new Date(createTime);
        
        if (isNaN(update) || isNaN(create)) {
          return 0;
        }
        
        const diffInMs = Math.abs(update - create);
        return diffInMs / (1000 * 60); // 转换为分钟
      },
      // 判断是否需要变色（时间差>1分钟）
      shouldHighlightRow(updateTime, createTime) {
        return this.calculateTimeDifference(updateTime, createTime) > 1;
      },
      // 获取行样式类名
      getRowClassName({ row, rowIndex }) {
        if (this.shouldHighlightRow(row.updateTime, row.createTime)) {
          return 'modified-row';
        }
        return '';
      },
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
      getRcpList(){
        const rcpData = []
        axios.post('/api/query-jrj-config')
        .then(response => {
          if (response.data && response.data.data) {
            this.rcpData = response.data.data.map(item => ({
              ...item
            }));

            this.rcpData.forEach(item=>{
              this.rcpList.push(item.dvc_name);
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
      isEditTime(){
        const now = new Date();
        const hours = now.getHours();
        return hours >= 7 && hours <9;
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
        this.selectedHGR = ''
        this.selectedLSR = ''
		    //console.log(this.value)
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }

        const date = this.value;
        const line = this.radio;
        axios.post('/api/query-lw-data', { date, line})
          .then(response => {
            if (response.data && response.data.data) {
              this.tableData = response.data.data.map(item => ({
                ...item,
                edit: false,
                disabled: false,
                username: this.localUsername
              }));
              this.total = response.data.total || 0; // 总条数
              console.log('获取到的数据:', this.tableData);
              //console.log("hg_confirmed:",this.hg_confirmed,"ls_confirmed:",this.ls_confirmed);
              this.hg_confirmed = this.tableData.some(item => item.hg_confirmed === true)
              this.ls_confirmed = this.tableData.some(item => item.ls_confirmed === true)

              if(!this.hg_confirmed){
                this.tableData = [];
              } else {
                // 为today_finish_num赋值，按照today_finish_time排序
                this.assignTodayFinishNum();
              }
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
      updateData(row) {
        console.log('正在更新行数据:', row);
        return axios.post('/api/update-lw-data', { row })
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
          return axios.post('/api/delete-lw-data', { row })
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
        console.log(row)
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

        // 去除所有输入中的空格
        const clean = obj => {
          Object.keys(obj).forEach(key => {
            if (typeof obj[key] === 'string' && key !== 'beizhu' && key !== 'changeLwTime') {
              obj[key] = obj[key].replace(/\s+/g, '');
            }

          });
        };

        if (row) clean(row);

        Object.keys(row).forEach(key=>{
          //console.log(row[key])
          row[key] = row[key] === null ? '' : row[key];
        })
        
        
        const updatedRow = [row];
        console.log('提交更新的行:', updatedRow);
        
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
      checkLwData(){
        // 先计算 lw_today 合计
        const totalLwToday = (this.tableData || []).reduce((sum, item) => {
          const val = Number(item.lw_today) || 0;
          return sum + val;
        }, 0);

        if (totalLwToday > 180) {
          this.$alert(`炉位数量异常：${totalLwToday}`, '警告', {
            confirmButtonText: '确认',
            type: 'warning'
          });
          return;
        }

        if (this.selectedLSR) {
          this.$confirm('是否确认修改？', '提示', {
            confirmButtonText: '确认',
            cancelButtonText: '取消',
            type: 'warning'
          }).then(() => {
            const date = this.value;
            const line = this.radio;

            return axios.post('/api/check-lw-data', { date,line })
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
          this.$confirm('请先选择拉丝确认人员？', '提示', {
            confirmButtonText: '确认',
            cancelButtonText: '取消',
            type: 'warning'
          })
          console.log(this.tableData)
        }

        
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
      changeLW(row){
        console.log("changeLW",row)
        row.lw_today = row.lw_yestday + row.lw_change;

        // 确保所有需要的值都存在且为数字
        let used_weight_night = parseFloat(row.used_weight_night) || 0;
        let used_weight = parseFloat(row.used_weight) || 0;
        let lw_yestday = parseFloat(row.lw_yestday) || 0; 
        let lw_today = parseFloat(row.lw_today) || 0;
        let pzxs = parseFloat(row.pzxs) || 1.03;
        let balance_weight_night = parseFloat(row.balance_weight_night) || 0;
        let suggest_weight = parseFloat(row.suggest_weight) || 0;
        let ls_weight = parseFloat(row.ls_weight) || 0;
        let xhsd = parseFloat(row.xhsd) || 0;
        let xxh_number = parseFloat(row.xxh_number) || 0;
        let pudi_weight = 0;
        let changetime = this.value + ' ' + row.changeLwTime;
        let hours = 0;
        const starttime = this.value + ' 08:00:00';

        if(row.changeLwTime){
          console.log(changetime,starttime)
          hours = this.getTimeDiff(changetime,starttime);
          // console.log(hours)
        }
        if (row.xxh_before){
          xxh_number = parseFloat(row.xxh_before) + xxh_number;
        }

        if(row.isNew){
          let xhsd_day = this.rcp_xhsd[row.dvc_name];
          
          if (row.dvc.slice(-2) in ['25']){
            pudi_weight = 100;
          }else{
            pudi_weight = 350;
          }
          console.log(xhsd_day,row,pudi_weight);
          if (xhsd_day && lw_today){
            suggest_weight = xhsd_day/24 * lw_today * (24-hours) + (xxh_number * 70) + pudi_weight + (xhsd_day * lw_today / 3);
          }else{
            suggest_weight = 0;
          }
          balance_weight_night = 0;
          used_weight_night = 0;
        }else{
          if(lw_today){
            suggest_weight = ((4*used_weight - 3*balance_weight_night)/3 + (xxh_number * 70)).toFixed(0);
          }else{
            suggest_weight = 0;
          }
          
        }
        
        if(lw_yestday && used_weight_night){
          // 计算今日建议配置重量
          //console.log(hours,12*hours)
          if(used_weight >= 4000){
            suggest_weight = (((used_weight_night / 12 * hours) + (used_weight_night / 12 / lw_yestday * lw_today * (24-hours))) * pzxs + (xxh_number * 70)).toFixed(0);
          }else{
            suggest_weight = (((used_weight_night / 12 * hours) + (used_weight_night / 12 / lw_yestday * lw_today * (24-hours))) * pzxs + (xxh_number * 70)).toFixed(0);
          }
          ls_weight = this.roundTo50_00((((used_weight_night / 12 * hours) + (used_weight_night / 12 / lw_yestday * lw_today * (24-hours))) * pzxs + (xxh_number * 70)).toFixed(0));
          if (lw_today){
            xhsd = ((used_weight_night/12/lw_yestday) * lw_today).toFixed(2);
          }else{
            xhsd = (used_weight_night/12).toFixed(2);
          }
        }else{
          ls_weight = this.roundTo50_00(suggest_weight);
          if(this.rcp_xhsd[row.dvc_name]){
            xhsd = this.rcp_xhsd[row.dvc_name] / 24 * lw_today;
          }else{
            xhsd = 0;
          }
        }
        
        if(suggest_weight < 0 ){
          suggest_weight = 0;
          ls_weight =  0;
        }
        // 明日预计结余更新
        let balance_weight_tomorrow = (balance_weight_night + parseFloat(ls_weight)) - (xhsd * 24).toFixed(0);
        // 明日预计剩余时间更新
        let available_time_tomorrow = xhsd == 0? 0 : (balance_weight_tomorrow/xhsd).toFixed(2);
        // available_time_tomorrow =  this.calcfinaltime(available_time_tomorrow)
        
        
        //赋值
        row.xhsd = xhsd;
        row.suggest_weight = suggest_weight;
        row.ls_weight = ls_weight;
        row.balance_weight_tomorrow = balance_weight_tomorrow;
        row.available_time_tomorrow = available_time_tomorrow;
        
        
        console.log(row)
      },
      calcfinaltime_today(row){
        if (row.dvc_name == ' '){
          let formatted = null
          return formatted
        }
        let time = row.available_time
        if (!time || time == 'NaN'){
          time = 0
        }
        // 步骤 1：解析 this.value 为 Date 对象
        let baseDate = new Date(this.value);
        // console.log(baseDate,this.value)

        // 步骤 2：加 1 天并加 8 小时
        baseDate.setDate(baseDate.getDate()); // 加 1 天
        baseDate.setHours(8, 0, 0, 0); // 设置为 08:00:00
        // console.log(baseDate)

        // 步骤 3：加 time 小时
        let additionalHours = parseFloat(time); // 转换为数字
        let totalMinutes = additionalHours * 60 + (8 * 60); // 转换为分钟,多+8小时以应对toISOString转化为UTC时间
        baseDate.setMinutes(baseDate.getMinutes() + totalMinutes); // 增加分钟
        
        let formatted = baseDate.toISOString().slice(5, 16).replace('T', ' ');
        // console.log(formatted); // 输出如: 2025-08-26 17:30:00
        return formatted
      },
      calcfinaltime(row){
        if (row.dvc_name == ' '){
          let formatted = null
          return formatted
        }
        let time = row.available_time_tomorrow
        if (!time || time == 'NaN'){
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
        
        let formatted = baseDate.toISOString().slice(5, 16).replace('T', ' ');
        console.log(baseDate.toISOString());
        console.log(baseDate.toISOString().slice(5, 16));
        // console.log(formatted); // 输出如: 2025-08-26 17:30:00
        return formatted
      },
      calculateValues(row) {
        // console.log(row)
        // 确保所有需要的值都存在且为数字
        const ls_weight = parseFloat(row.ls_weight) || 0;
        const xhsd = parseFloat(row.xhsd) || 0; 
        const balance_weight_night = parseFloat(row.balance_weight_night) || 0;
        const suggest_config_weight = parseFloat(row.suggest_config_weight) || 0;
        const jrjname = row.dvc_name

        
        // 明日预计结余更新
        row.balance_weight_tomorrow = (balance_weight_night + ls_weight) - (xhsd * 24).toFixed(0);
        // 明日预计剩余时间更新
        let available_time_tomorrow = xhsd == 0? 0 : (row.balance_weight_tomorrow/xhsd).toFixed(2);
        // available_time_tomorrow =  this.calcfinaltime(available_time_tomorrow)
        row.available_time_tomorrow = available_time_tomorrow;
        // console.log(row,this.permissionDialogVisible,this.LwChangeDialogVisible)

        if(jrjname != ''){
          if(ls_weight == 0 && suggest_config_weight != 0){
            row.dvc_name = '';
            row.lw_today = 0;
            row.lw_change = 0 - row.lw_yestday;
            row.beizhu = '出槽';
          }else if(suggest_config_weight == 0){
            row.beizhu = '入槽';
          }
        }else{
          if(suggest_config_weight != 0){
            row.ls_weight = 0;
            row.lw_today = 0;
            row.lw_change = 0 - row.lw_yestday;
            row.beizhu = '出槽';
          }
        }


        if (!this.permissionDialogVisible && !this.LwChangeDialogVisible){
          // console.log("直接执行数据保存")
          this.confirmEdit(row)
        }
        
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
            response.data.data.forEach(item=>{
              console.log(item);
              if (item.gd == 'HG'){
                this.selectedHGR = item.name
                this.selectedHGR_id = item.ID
              }else{
                this.selectedLSR = item.name
                this.selectedLSR_id = item.ID
              }
            });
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
      // 获取当前还完成加料的和未使用的储槽
      getDvc() {
        if (!this.value) {
          ElMessage.error('请选择日期');
          return;
        }
        const date = this.value;
        const line = this.radio;
        axios.post('/api/get-dvc', { date, line})
          .then(response => {
            if (response.data && response.data.data) {
              this.dvcOptions = response.data.data.map(item => ({
                ...item,
                balance_weight_tomorrow: ((item.balance_weight_night+item.ls_weight)-(item.xhsd*24)).toFixed(0),
                available_time_tomorrow: (item.xhsd === 0 ?0 : (((item.balance_weight_night+item.ls_weight)-(item.xhsd*24)).toFixed(0)/item.xhsd).toFixed(2) ),
                username: this.localUsername
              }));
              console.log('获取到的还未完成加料的储槽数据',this.dvcOptions);
            } else {
              this.dvcOptions = [];
              console.log('未获取到数据');
            }
          })
          .catch(error => {
            console.error('查询失败:', error);
            ElMessage.error('查询失败');
            this.dvcOptions = [];  //清空数据
          });
      },
      // 删除行
      removeMergeRow(index) {
        // console.log("------------------------删除------------------------");
        if (this.changeData[index].ID){
          this.deletedID.push([this.changeData[index].ID]);
        }
        this.changeData.splice(index, 1);
        // console.log("------------------------------------------------");
      },
      // 打开拉丝炉位修改窗口
      openLwChangeDialog(row) {
        // 获取临时变更数据
        const date = this.value;
        const line = this.radio;
        // console.log(date,line)

        // 当前行数据
        this.currentRow = [{ ...row }];
        console.log(this.currentRow)

        // 显示对话框
        this.LwChangeDialogVisible = true;
      },
      // 打开临时变更窗口
      openPermissionDialog() {
        // 获取临时变更数据
        const date = this.value;
        const line = this.radio;
        const gongduan = 'ls';
        axios.post('/api/get-interim-data', { date, line, gongduan})
        .then(response => {
          if (response.data && response.data.data) {
            this.changeData = response.data.data.map(item => ({
              ...item,
              flag: item.status,
              username: this.localUsername
            }));
          } else {
            this.dvcOptions = [];
            console.log('未获取到数据');
          }
        })
        .catch(error => {
          console.error('查询失败:', error);
          ElMessage.error('查询失败');
          this.dvcOptions = [];  //清空数据
        });
        // 获取当前还完成加料的和未使用的储槽
        this.getDvc()
        console.log(this.changeData)

        // 显示对话框
        this.permissionDialogVisible = true;
      },
      // 处理临时变更数据
      handleDvcChange(value, row, index) {
        // 根据选择的储槽编号更新其他字段
        const selectedDvc = this.dvcOptions.find(item => item.dvc === value);
        
        if (selectedDvc) {
          console.log(selectedDvc)
          row.dvc_name = selectedDvc.dvc_name;
          row.used_weight_night = selectedDvc.used_weight_night;
          row.used_weight = selectedDvc.used_weight;
          row.balance_weight_night = selectedDvc.balance_weight_night;
          row.lw_yestday = selectedDvc.lw_today;
          row.lw_change = 0;
          row.lw_today = row.lw_yestday;
          row.suggest_weight = selectedDvc.suggest_weight;
          row.suggest_config_weight = selectedDvc.suggest_config_weight;
          row.ls_weight = selectedDvc.ls_weight;
          row.completed_weight = selectedDvc.completedFeedWeight;
          row.xhsd = selectedDvc.xhsd;
          row.balance_weight_tomorrow = selectedDvc.balance_weight_tomorrow;
          row.available_time_tomorrow = selectedDvc.available_time_tomorrow;
          row.xxh_before = selectedDvc.xxh_number;
          row.xxh_number = 0;
          row.xxh_after = row.xxh_before;
          row.isNew = selectedDvc.isNew;
          row.changeLwTime = selectedDvc.changeLwTime;
        }
      },
      // 添加临时变更行
      addMergeRow() {
        const newRow = {
          ID: '',
          date: this.value,
          cx: this.radio,
          dvc: '',
          dvc_name: '',
          used_weight_night: '',
          used_weight: '',
          balance_weight_night: '',
          lw_yestday: '',
          lw_change: '',
          lw_today: '',
          pzxs: '',
          suggest_weight: '',
          ls_weight: '',
          completed_weight: '',
          xhsd: '',
          balance_weight_tomorrow: '',
          available_time_tomorrow: '',
          beizhu: '',
          username: this.localUsername,
          xxh_number: '',
          isNew: false,
          changeLwTime: '',
          flag: false
        };
        this.changeData.push(newRow);
        console.log("新增:",this.changeData);
      },
      datacheck(rows){
        
        // 去除输入中的空格
        const clean = obj => {
          Object.keys(obj).forEach(key => {
            if (typeof obj[key] === 'string' && key !== 'beizhu' && key !== 'changeLwTime') {
              // 对于dvc_name字段，只去除前导和尾随空格，保留中间空格
              if (key === 'dvc_name') {
                obj[key] = obj[key].trim();
              } else {
                obj[key] = obj[key].replace(/\s+/g, '');
              }
            }

          });
        };

        for (const key in rows){
          let row = rows[key]
          console.log("test::",key,row)

          clean(row)
          // 将None转为''
          Object.keys(row).forEach(key=>{
            //console.log(row[key])
            row[key] = row[key] === null ? '' : row[key];
          })
        }

        

        return rows
      },
      lwCancel(){
        //this.changeData = [];
        this.LwChangeDialogVisible = false;
      },
      lwSave(){
        let updatedRow = this.currentRow;
        updatedRow = this.datacheck(updatedRow)
        
        console.log('提交更新的行:', ...updatedRow);
        
        this.updateData(updatedRow).then(statusCode => {
          if (statusCode === 200) {
            ElMessage({
              message: '已成功修改!',
              type:'success'
            });
            
            this.refreshData(); // 重新加载数据
          }
        });
        
        this.currentRow = [];
        this.LwChangeDialogVisible = false;
      },
      handleCancel(){
        //this.changeData = [];
        this.permissionDialogVisible = false;
      },
      handleSave(){
        let changeData = this.changeData;
        changeData = this.datacheck(changeData)

        this.updateLWData(changeData);
        this.changeData = [];
        this.permissionDialogVisible = false;
      },
      updateLWData(row) {
        console.log('正在更新行数据:', row);
        const deletedID = this.deletedID
        return axios.post('/api/update-lw-change', { row,deletedID })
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
      // 处理浸润剂品种输入，去除前导空格
      handleDvcNameInput(row) {
        if (row.dvc_name && typeof row.dvc_name === 'string') {
          // 去除前导和尾随空格
          row.dvc_name = row.dvc_name.trim();
        }
      },
      // 处理浸润剂品种失去焦点时的清理
      handleDvcNameBlur(row) {
        if (row.dvc_name && typeof row.dvc_name === 'string') {
          // 去除前导和尾随空格，并确保没有多余的空格
          row.dvc_name = row.dvc_name.trim();
        }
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
      // 处理表格排序
      handleSortChange({ column, prop, order }) {
        if (!prop || !order) {
          // 如果没有排序，恢复原始数据
          this.fetchData();
          return;
        }

        // 创建数据副本进行排序
        const sortedData = [...this.tableData].sort((a, b) => {
          let aVal = a[prop];
          let bVal = b[prop];

          // 检查是否为空值
          const aIsEmpty = aVal === null || aVal === undefined || aVal === '';
          const bIsEmpty = bVal === null || bVal === undefined || bVal === '';

          // 空值始终排在最后
          if (aIsEmpty && !bIsEmpty) return 1;
          if (!aIsEmpty && bIsEmpty) return -1;
          if (aIsEmpty && bIsEmpty) return 0;

          // 数值比较
          if (prop === 'today_finish_num') {
            aVal = parseFloat(aVal) || 0;
            bVal = parseFloat(bVal) || 0;
          }

          if (order === 'ascending') {
            return aVal > bVal ? 1 : aVal < bVal ? -1 : 0;
          } else {
            return aVal < bVal ? 1 : aVal > bVal ? -1 : 0;
          }
        });

        // 直接替换数据
        this.tableData = sortedData;
      },
      // 为today_finish_num赋值，按照today_finish_time排序
      assignTodayFinishNum() {
        console.log('assignTodayFinishNum 被调用了');
        
        // 如果正在进行手动排序，跳过重新计算
        if (this.isManualSorting) {
          console.log('跳过重新计算，正在进行手动排序');
          return;
        }
        
        // 过滤出有dvc_name且不为空的记录
        const validRecords = this.tableData.filter(item => 
          item.dvc_name && item.dvc_name.trim() !== ''
        );
        
        // 按照today_finish_time排序（从小到大）
        validRecords.sort((a, b) => {
          const timeA = parseFloat(a.today_finish_time) || 0;
          const timeB = parseFloat(b.today_finish_time) || 0;
          return timeA - timeB;
        });
        
        // 为排序后的记录分配序号
        validRecords.forEach((item, index) => {
          item.today_finish_num = index + 1;
        });
        
        // 为没有dvc_name或dvc_name为空的记录设置today_finish_num为null或空
        this.tableData.forEach(item => {
          if (!item.dvc_name || item.dvc_name.trim() === '') {
            item.today_finish_num = null;
          }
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
          if (column.property === 'lw_yestday' || column.property === 'lw_today' ||
            column.property === 'used_weight_day' || column.property === 'used_weight_night' || column.property === 'used_weight' ||
            column.property === 'suggest_weight' || column.property === 'ls_weight'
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

.form-spacer {
  margin-left: 40%;
}

@media (max-width: 768px) {
  .demo-form-inline {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }
  
  .demo-form-inline .el-form-item {
    width: 100%;
  }
  
  .demo-form-inline .el-select,
  .demo-form-inline .el-date-picker {
    width: 100% !important;
  }
}

.demo-form-inline .el-form-item {
  margin-bottom: 0;
  margin-right: 0;
  display: flex;
  align-items: center;
}

.demo-form-inline .el-form-item__label {
  font-weight: 500;
  color: #606266;
  margin-right: 8px;
  white-space: nowrap;
}

.demo-form-inline .el-form-item__content {
  display: flex;
  align-items: center;
}

.demo-form-inline .el-select,
.demo-form-inline .el-date-picker {
  width: 150px !important;
}

.demo-form-inline .el-select .el-input__wrapper,
.demo-form-inline .el-date-picker .el-input__wrapper {
  height: 32px;
  line-height: 32px;
}

.demo-form-inline .el-button {
  height: 32px;
  padding: 0 20px;
  line-height: 1;
}

.demo-form-inline .el-form-item__content {
  display: flex;
  align-items: center;
  height: 32px;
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

/* 修改过的行样式 */
.modified-row {
  background-color: #f0f9ff !important;
}

.modified-row td {
  background-color: #e6f7ff !important;
}

/* 输入框居中样式 */
.center-input .el-input__inner {
  text-align: center !important;
}

/* 表格整体样式 */
.weight-sheet .el-table {
  margin-top: 20px;
}

/* 加深斑马纹行颜色，便于识别 */
::deep(.el-table--striped .el-table__body tr.el-table__row--striped td) {
  background-color: #44474b !important; /* 比默认更深一些的浅蓝底 */
}

/* 悬浮时保持明显但不压过 hover 效果 */
::deep(.el-table--striped .el-table__body tr.el-table__row--striped:hover > td) {
  background-color: #DDEBFF !important;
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

/* 弹窗样式 */
.dialog-content {
  padding: 20px;
}

.hebing-table {
  margin-top: 20px;
}

.hebing-table h3 {
  margin-bottom: 15px;
  color: #303133;
  font-size: 16px;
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

/* 覆盖默认斑马纹颜色（通过变量与高优先级选择器双保险） */
.weight-sheet .el-table {
  --el-table-row-striped-background-color: #dfe4e9; /* 更深一些的浅蓝 */
}

.el-table--striped .el-table__body tr.el-table__row--striped > td {
  background-color: var(--el-table-row-striped-background-color) !important;
}
</style>

<style>
/* 全局样式,但用特定的类名限制作用域 */
.weight-sheet .el-table__body td.dvc-cell {
  /* color: #000000 !important; */
  font-weight: 800 !important;
}
.weight-sheet .el-table__body td.used-day-cell {
  color: #2b7a0b !important;
  font-weight: 600 !important;
}
.weight-sheet .el-table__body td.used-night-cell {
  color: #b35c00 !important;
  font-weight: 600 !important;
}
.weight-sheet .el-table__body td.used-total-cell {
  color: #8a2be2 !important;
  font-weight: 600 !important;
}
.weight-sheet .el-table__body td.balance-cell{
  color: #3052c2 !important;
  font-weight: 700 !important;
}
</style>