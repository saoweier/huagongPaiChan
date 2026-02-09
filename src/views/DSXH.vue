<template>
    <div class="home-page">
        <NavBar />
        <div class="content"><router-view>
			<h1>吨丝消耗报表</h1>
      
			<el-form :inline="true" class="demo-form-inline">
				<el-form-item label="日期" class="date-form-item"> 
					<el-date-picker 
                        class="date-picker-custom"
                        v-model="dateRange"
                        type="daterange"
                        range-separator="至"
                        start-placeholder="开始日期"
                        end-placeholder="结束日期"
                        format="YYYY-MM-DD"
                        value-format="YYYY-MM-DD"
                        unlink-panels
                        :clearable="true"
                        @change="getRcpList"
                        />
                    <el-form-item label="班组" class="form-spacer" style="margin-left: 20px;">
                        <el-select v-model="selectedBZ" clearable placeholder="请选择班组" style="width: 150px;">
                            <el-option
                                v-for="item in banzu"
                                :key="item.value"
                                :label="item.label"
                                :value="item.value">
                            </el-option>
                        </el-select>  
                    </el-form-item>
                    <el-form-item label="浸润剂品种" class="form-spacer">
                        <el-select v-model="selectedJRJ" clearable placeholder="请选择浸润剂品种" style="width: 150px;">
                            <el-option
                                v-for="item in rcpList"
                                :key="item.value"
                                :label="item.label"
                                :value="item.value">
                            </el-option>
                        </el-select>  
                    </el-form-item>
                    <el-button type="primary" class="query-button" @click="fetchData">查询</el-button>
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
					:summary-method="getSummaries"
					>
                    <el-table-column prop="date" label="日期" min-width="120" />
                    <!-- <el-table-column prop="shift" label="班别" min-width="100" /> -->
                    <el-table-column prop="class" label="班组" min-width="100" />
                    <el-table-column prop="jrj" label="浸润剂名称" min-width="160" />
                    <el-table-column prop="jrjxh" label="浸润剂消耗重量(kg)" min-width="160" align="right">
                    <template #default="scope">{{ formatNumber(scope.row.jrjxh) }}</template>
                    </el-table-column>
                    <el-table-column prop="lscl" label="拉丝产量(kg)" min-width="140" align="right">
                    <template #default="scope">{{ formatNumber(scope.row.lscl) }}</template>
                    </el-table-column>
                    <el-table-column prop="dsxh" label="吨丝消耗(kg/吨)" min-width="160" align="right">
                    <template #default="scope">{{ formatNumber(scope.row.dsxh) }}</template>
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
		</router-view></div>
    </div>
</template>

<script>
    import NavBar from '@/components/NavBar.vue';
    import axios from '@/axios';
    import { ElMessage } from 'element-plus';
    import { useStore } from 'vuex';
    import { defineComponent, ref, computed } from 'vue';

    export default { 
        name: 'DSXH',
        components: {
            NavBar,
        },
        data() {
            return {
                tableData: [],
                dateRange: [],
                banzu: [
                    { value: '甲', label: '甲' },
                    { value: '乙', label: '乙' },
                    { value: '丙', label: '丙' },
                ],
                selectedBZ: [],
                selectedJRJ: [],
                rcpList: [],
            };
        },
        created() {
            this.checkLogin();
        },
        setup() {
            const dateRange = ref([]);
            const loading = ref(false);
            const tableData = ref([]);

            const isRangeValid = computed(() => Array.isArray(dateRange.value) && dateRange.value.length === 2);

            const formatNumber = (val) => {
            if (val === null || val === undefined || val === '') return '-';
            const num = Number(val);
            if (Number.isNaN(num)) return String(val);
                return num.toLocaleString(undefined, { maximumFractionDigits: 2 });
            };

            // const handleQuery = async () => {
            //     if (!isRangeValid.value) return;
            //     const [startDate, endDate] = dateRange.value;
            //     loading.value = true;
            //     console.log(startDate, endDate)
            //     try {
            //         const res = await axios.get('/api/query-dsxh', {
            //         params: { start_date: startDate, end_date: endDate },
            //         showLoading: true
            //         });
            //         tableData.value = Array.isArray(res.data?.data) ? res.data.data : [];
            //     } catch (e) {
            //         tableData.value = [];
            //     } finally {
            //         loading.value = false;
            //     }
            // };

            return {
                dateRange,
                loading,
                tableData,
                isRangeValid,
                // handleQuery,
                formatNumber
            };
        },
        methods: {
            checkLogin() {
                const isLoggedIn = !!localStorage.getItem('session_id');
                if (!isLoggedIn) {
                this.$router.push('/');
                }
            },
            fetchData() {
		        // console.log(this.dateRange)
                const startDate = this.dateRange[0]
                const endDate = this.dateRange[1]
                let bz = ""
                let jrj = ""
                if(this.selectedBZ){
                    bz = this.selectedBZ
                }else{
                    bz = ""
                }

                if(this.selectedJRJ){
                    jrj = this.selectedJRJ
                }else{
                    jrj = ""
                }
                
                if (!this.dateRange) {
                    ElMessage.error('请选择日期');
                return;
                }
                console.log(startDate, endDate,bz,jrj)
                axios.post('/api/query-dsxh', { startDate, endDate,bz,jrj })
                .then(response => {
                    if (response.data && response.data.data) {
                    this.tableData = response.data.data.map(item => ({
                        ...item
                    }));
                    this.total = response.data.total || 0; // 总条数
                    console.log('获取到的数据:', this.tableData);
                    console.log(this.rcpList)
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
            getSummaries({ columns, data }) {
                const sums = [];
                columns.forEach((column, index) => {
                // 第一列显示"总计"文字
                if (index === 0) {
                    sums[index] = '总计';
                    return;
                }
                
                // 只计算昨日炉位数量和今日炉位数量
                if (column.property === 'jrjxh' || column.property === 'lscl') 
                {
                    const values = data.map(item => Number(item[column.property]) || 0);
                    const sum = values.reduce((prev, curr) => {
                    return prev + curr;
                    }, 0).toFixed(2);
                    sums[index] = sum;
                } else {
                    if ( column.property === 'dsxh' ){
                        sums[index] = (sums[4]/sums[5] * 1000).toFixed(2);
                    }else{
                        sums[index] = '';
                    }
                }
                });
                return sums;
            },
            getRcpList(){
                const startDate = this.dateRange[0]
                const endDate = this.dateRange[1]
                const rcpData = []
                axios.post('/api/query-dsxhjrj-list', { startDate, endDate})
                .then(response => {
                    if (response.data && response.data.data) {
                            this.rcpData = response.data.data.map(item => ({
                            ...item
                        }));

                        this.rcpData.forEach(item=>{
                            this.rcpList.push( { value: item.dvc_name, label: item.dvc_name } )
                        });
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

                console.log(this.rcpList)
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

h1 {
    text-align: center;
    margin-bottom: 20px;
}

/* 修复日期选择器宽度问题的关键样式 */
.demo-form-inline {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
}

.date-form-item {
    display: flex;
    align-items: center;
    margin-right: 0;
    flex-shrink: 0; /* 防止收缩 */
}

.date-form-item .el-form-item__content {
    display: flex;
    align-items: center;
    flex-shrink: 0;
}

/* 日期选择器固定宽度 */
.date-picker-custom {
    width: 220px !important;
    min-width: 220px !important;
    max-width: 220px !important;
    flex-shrink: 0 !important;
}

/* 确保日期选择器内部输入框也遵循宽度限制 */
.date-picker-custom :deep(.el-input__wrapper) {
    width: 220px !important;
}

.date-picker-custom :deep(.el-range-editor) {
    width: 220px !important;
}

.date-picker-custom :deep(.el-range-editor.el-input__wrapper) {
    width: 220px !important;
}

.query-button {
    margin-left: 10px;
    flex-shrink: 0;
}

/* 其他原有样式保持不变 */
.tables-container {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
}

.weight-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
}

.weight-table th, .weight-table td {
    border: 1px solid #ccc;
    padding: 4px;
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

.autocomplete-popper {
    width: 300px !important;
}

:deep(.el-table__header) {
    display: inline-block;
}

:deep(.el-table__footer) {
    display: inline-block;
}

:deep(.el-table th),
:deep(.el-table td) {
    text-align: center !important;
}

:deep(.cell) {
    text-align: center !important;
}

.el-table th, .el-table td {
    text-align: center !important;
}

.el-table .cell {
    text-align: center !important;
}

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

.button-text {
    margin-left: 5px;
    text-align: center;
}

.edit-button {
    min-width: 80px;
    background-color: #409EFF;
    border-color: #409EFF;
}

.save-button {
    background-color: #67C23A;
    border-color: #67C23A;
}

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

.table-header {
    text-align: center !important;
    background-color: #f5f7fa !important;
    color: #606266;
    font-weight: bold;
}

.table-cell {
    text-align: center !important;
}

.center-input .el-input__inner {
    text-align: center !important;
}

.weight-sheet .el-table {
    margin-top: 20px;
}

h1 {
    text-align: center;
    margin-bottom: 20px;
}

.el-table__footer td {
    text-align: center !important;
    font-weight: bold;
    background-color: #f5f7fa !important;
}

.el-table__footer .cell {
    text-align: center !important;
}
</style>