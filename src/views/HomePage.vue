<template>
  <div class="home-page">
    <NavBar />
    <div class="content">
      <router-view>
        <h1>浸润剂数据分析</h1>
        
        <div class="charts-container">
          <!-- 浸润剂消耗量趋势图 -->
          <div class="chart-card">
            <div class="chart-header">
              <div class="header-left">
                <h2>浸润剂近7天消耗量趋势</h2>
              </div>
              <el-select 
                v-model="selectedConsumption" 
                placeholder="选择浸润剂" 
                @change="updateConsumptionChart"
                class="custom-select"
              >
                <el-option
                  v-for="item in jrjOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </div>
            <div class="chart" ref="consumptionChart"></div>
          </div>

          <!-- 浸润剂配置量趋势图 -->
          <div class="chart-card">
            <div class="chart-header">
              <div class="header-left">
                <h2>浸润剂近7天配置量趋势</h2>
              </div>
              <el-select 
                v-model="selectedConfig" 
                placeholder="选择浸润剂" 
                @change="updateConfigChart"
                class="custom-select"
              >
                <el-option
                  v-for="item in jrjOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </div>
            <div class="chart" ref="configChart"></div>
          </div>

          <!-- 浸润剂消耗对比图 -->
          <div class="chart-card">
            <div class="chart-header">
              <div class="header-left">
                <h2>各浸润剂横向消耗对比</h2>
              </div>
              <el-select 
                v-model="compareDate" 
                placeholder="选择日期" 
                @change="updateCompareChart"
                class="custom-select"
              >
                <el-option
                  v-for="item in dateOptions"
                  :key="item"
                  :label="item"
                  :value="item"
                />
              </el-select>
            </div>
            <div class="chart" ref="compareChart"></div>
          </div>

          <!-- 炉位数量变化图 -->
          <div class="chart-card">
            <div class="chart-header">
              <div class="header-left">
                <h2>近7天浸润剂对应炉位数量变化</h2>
              </div>
              <el-select 
                v-model="selectedLw" 
                placeholder="选择浸润剂" 
                @change="updateLwChart"
                class="custom-select"
              >
                <el-option
                  v-for="item in jrjOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </div>
            <div class="chart" ref="lwChart"></div>
          </div>
        </div>
      </router-view>
    </div>
  </div>
</template>

<script>
import NavBar from '@/components/NavBar.vue';
import axios from '@/axios';
import * as echarts from 'echarts';
import { ref, onMounted, onUnmounted, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { useStore } from 'vuex';

export default {
  name: 'HomePage',
  components: {
    NavBar
  },
  created() {
    this.checkLogin();
    this.fetchData();
  },
  setup() {
    // 图表实例
    const consumptionChart = ref(null);
    const configChart = ref(null);
    const compareChart = ref(null);
    const lwChart = ref(null);
    
    // 选择器数据
    const jrjOptions = ref([]);

    // 选择器值
    const selectedConsumption = ref('');
    const selectedConfig = ref('');
    const selectedLw = ref('');
    const compareDate = ref('');
    const dateOptions = ref([]);

    // 模拟数据
    const mockData = ref({
      dates: [],
      consumption: {},
      config: {},
      lw: {}
    });

    // 初始化图表
    const initCharts = () => {
      // 消耗量趋势图
      const consumptionChartInstance = echarts.init(consumptionChart.value);
      consumptionChartInstance.setOption({
        title: {
          text: '近7天消耗量趋势'
        },
        tooltip: {
          trigger: 'axis'
        },
        xAxis: {
          type: 'category',
          data: mockData.value.dates
        },
        yAxis: {
          type: 'value'
        },
        series: [{
      consumption: {},
          data: mockData.value.consumption[selectedConsumption.value] || [],
          type: 'line',
          smooth: true,
          symbol: 'circle',
          symbolSize: 8,
          lineStyle: {
            width: 3
          }
        }]
      });

      // 配置量趋势图
      const configChartInstance = echarts.init(configChart.value);
      configChartInstance.setOption({
        title: {
          text: '近7天配置量趋势'
        },
        tooltip: {
          trigger: 'axis'
        },
        xAxis: {
          type: 'category',
          data: mockData.value.dates
        },
        yAxis: {
          type: 'value'
        },
        series: [{
          data: mockData.value.config[selectedConfig.value],
          type: 'line',
          smooth: true,
          symbol: 'circle',
          symbolSize: 8,
          lineStyle: {
            width: 3
          }
        }]
      });

      // 消耗对比图
      const compareChartInstance = echarts.init(compareChart.value);
      compareChartInstance.setOption({
        title: {
          text: '浸润剂消耗对比'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        xAxis: {
          type: 'category',
          data: jrjOptions.value.map(item => item.label)
        },
        yAxis: {
          type: 'value'
        },
        series: [{
          data: jrjOptions.value.map(item => 
            mockData.value.consumption[item.value] ? 
            mockData.value.consumption[item.value][mockData.value.consumption[item.value].length - 1] : 0
          ),
          type: 'bar',
          barWidth: '40%'
        }]
      });

      // 炉位数量变化图
      const lwChartInstance = echarts.init(lwChart.value);
      lwChartInstance.setOption({
        title: {
          text: '炉位数量变化'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        xAxis: {
          type: 'category',
          data: mockData.value.dates
        },
        yAxis: {
          type: 'value'
        },
        series: [{
          data: mockData.value.lw[selectedLw.value],
          type: 'bar',
          barWidth: '40%',
          itemStyle: {
            borderRadius: [4, 4, 0, 0]
          }
        }]
      });

      // 保存图表实例
      window.consumptionChartInstance = consumptionChartInstance;
      window.configChartInstance = configChartInstance;
      window.compareChartInstance = compareChartInstance;
      window.lwChartInstance = lwChartInstance;
    };

    // 更新图表数据
    const updateConsumptionChart = () => {
      if (window.consumptionChartInstance) {
        window.consumptionChartInstance.setOption({
          xAxis: {
            data: mockData.value.dates
          },
          series: [{
            data: mockData.value.consumption[selectedConsumption.value] || []
          }]
        });
      }
    };

    const updateConfigChart = () => {
      if (window.configChartInstance) {
        window.configChartInstance.setOption({
          xAxis: {
            data: mockData.value.dates
          },
          series: [{
            data: mockData.value.config[selectedConfig.value] || []
          }]
        });
      }
    };

    const updateCompareChart = () => {
      if (window.compareChartInstance) {
        // 找到选中日期在日期数组中的索引
        const dateIndex = mockData.value.dates.indexOf(compareDate.value);
        if (dateIndex !== -1) {
          window.compareChartInstance.setOption({
            xAxis: {
              data: jrjOptions.value.map(item => item.label)
            },
            series: [{
              data: jrjOptions.value.map(item => 
                mockData.value.consumption[item.value] ? 
                mockData.value.consumption[item.value][dateIndex] : 0
              )
            }]
          });
        }
      }
    };

    const updateLwChart = () => {
      if (window.lwChartInstance) {
        window.lwChartInstance.setOption({
          xAxis: {
            data: mockData.value.dates
          },
          series: [{
            data: mockData.value.lw[selectedLw.value] || []
          }]
        });
      }
    };

    // 监听窗口大小变化
    const handleResize = () => {
      window.consumptionChartInstance?.resize();
      window.configChartInstance?.resize();
      window.compareChartInstance?.resize();
      window.lwChartInstance?.resize();
    };

    onMounted(() => {
      initCharts();
      window.addEventListener('resize', handleResize);
    });

    onUnmounted(() => {
      window.removeEventListener('resize', handleResize);
      window.consumptionChartInstance?.dispose();
      window.configChartInstance?.dispose();
      window.compareChartInstance?.dispose();
      window.lwChartInstance?.dispose();
    });

    return {
      consumptionChart,
      configChart,
      compareChart,
      lwChart,
      jrjOptions,
      selectedConsumption,
      selectedConfig,
      selectedLw,
      compareDate,
      dateOptions,
      mockData,
      updateConsumptionChart,
      updateConfigChart,
      updateCompareChart,
      updateLwChart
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
    // 获取数据
    fetchData() {
      axios.post('/api/query-jrjxh-week', {}, {headers: {'Content-Type': 'application/json'}})
        .then(response => {
          console.log('获取到的数据:', response);
          if (response.data && response.data.data) {
            // 更新浸润剂选项
            const jrjList = Object.keys(response.data.data[0]);
            this.jrjOptions = jrjList.map(jrj => ({
              value: jrj,
              label: jrj
            }));
            
            // 更新mockData
            this.mockData.consumption = response.data.data[0];
            this.mockData.config = response.data.data[1];
            this.mockData.lw = response.data.data[2];
            this.mockData.dates = response.data.date;
            
            // 设置日期选项
            this.dateOptions = response.data.date;
            
            // 设置默认选中第一个浸润剂
            if (jrjList.length > 0) {
              this.selectedConsumption = jrjList[0];
              this.selectedConfig = jrjList[0];
              this.selectedLw = jrjList[0];
            }
            
            // 设置对比图的默认日期为最后一天
            this.compareDate = response.data.date[response.data.date.length - 1];
            
            console.log(this.jrjOptions, this.mockData);
            
            // 更新图表
            this.updateConsumptionChart();
            this.updateCompareChart();
            this.updateConfigChart();
            this.updateLwChart();
          }
        })
        .catch(error => {
          console.error('查询失败:', error);
          ElMessage.error('查询失败');
        });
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

h1 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
  font-size: 28px;
  font-weight: 600;
}

.charts-container {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  padding: 20px;
}

.chart-card {
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  padding: 24px;
  transition: all 0.3s ease;
}

.chart-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.15);
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.chart-header h2 {
  margin: 0;
  font-size: 20px;
  color: #333;
  font-weight: 600;
}

.subtitle {
  font-size: 14px;
  color: #666;
  margin-top: 4px;
}

.custom-select {
  width: 160px;
}

.custom-select :deep(.el-input__wrapper) {
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
  padding: 0 12px;
}

.custom-select :deep(.el-input__inner) {
  height: 36px;
  line-height: 36px;
}

.chart {
  height: 400px;
  width: 100%;
}

/* 响应式布局 */
@media screen and (max-width: 1200px) {
  .charts-container {
    grid-template-columns: 1fr;
  }
  
  .chart-card {
    padding: 20px;
  }
  
  .chart-header h2 {
    font-size: 18px;
  }
  
  .subtitle {
    font-size: 13px;
  }
}
</style>
