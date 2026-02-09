<template>
  <div class="colorant-page">
    <NavBar />
    <div class="content">
      <h1>着色剂维护</h1>

      <!-- 品种-原料关系表格(树形表格) -->
      <el-card class="card-margin">
        <template #header>
          <span>品种-原料关系管理</span>
        </template>

        <div class="filter-section">
          <span class="filter-label">品种名称筛选:</span>
          <el-input
            v-model="filterText"
            placeholder="请输入品种名称进行模糊搜索"
            clearable
            style="width: 280px"
            size="default"
          />
        </div>

        <el-table
          :data="filteredTableData"
          border
          style="width: 100%"
          row-key="id"
          :tree-props="{ children: 'children' }"
          :expand-row-keys="expandedRows"
          @expand-change="handleExpandChange"
          class="colorant-table"
        >
          <el-table-column prop="name" label="名称" width="300" align="center" header-align="center"></el-table-column>
          <el-table-column label="类型" width="100" align="center" header-align="center">
            <template #default="scope">
              <el-tag :type="scope.row.type === 'variety' ? 'primary' : 'info'" size="small">
                {{ scope.row.type === 'variety' ? '品种' : '原料' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="着色剂状态" width="120" align="center" header-align="center">
            <template #default="scope">
              <template v-if="scope.row.type === 'variety'">
                <el-tag :type="scope.row.hasColorant ? 'success' : 'info'" size="small">
                  {{ scope.row.hasColorant ? '已设置' : '未设置' }}
                </el-tag>
              </template>
              <template v-else>
                <el-tag :type="scope.row.isColorant ? 'success' : 'info'" size="small">
                  {{ scope.row.isColorant ? '是着色剂' : '普通原料' }}
                </el-tag>
              </template>
            </template>
          </el-table-column>
          <el-table-column label="着色剂颜色" width="150" align="center" header-align="center">
            <template #default="scope">
              <template v-if="scope.row.colorantColor">
                <span style="display: flex; align-items: center; justify-content: center; gap: 6px;">
                  <span :style="{ backgroundColor: getColorHex(scope.row.colorantColor), width: '16px', height: '16px', borderRadius: '3px', border: '1px solid #ccc' }"></span>
                  {{ scope.row.colorantColor }}
                </span>
              </template>
              <template v-else>
                <span style="color: #999;">-</span>
              </template>
            </template>
          </el-table-column>
          <el-table-column label="当前着色剂" width="200" align="center" header-align="center">
            <template #default="scope">
              <template v-if="scope.row.type === 'variety'">
                <span v-if="scope.row.colorantRaw">{{ scope.row.colorantRaw }}</span>
                <span v-else style="color: #999;">-</span>
              </template>
              <template v-else>
                <span>-</span>
              </template>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="280" align="center" header-align="center">
            <template #default="scope">
              <template v-if="scope.row.type === 'material'">
                <el-button
                  v-if="!scope.row.isColorant"
                  size="small"
                  type="primary"
                  @click="showSetColorantDialog(scope.row)"
                >
                  设置为着色剂
                </el-button>
                <el-button
                  v-else
                  size="small"
                  type="warning"
                  @click="editColorant(scope.row)"
                >
                  修改颜色
                </el-button>
                <el-button
                  v-if="scope.row.parentColorantRaw !== scope.row.name"
                  size="small"
                  type="success"
                  @click="setVarietyColorant(scope.row)"
                  style="display: none;"
                >
                  确认应用此颜色
                </el-button>
                <el-button
                  v-if="scope.row.isColorant && scope.row.colorantColor"
                  size="small"
                  type="danger"
                  @click="clearColorantColor(scope.row)"
                >
                  清除颜色
                </el-button>
                <el-tag v-else-if="scope.row.parentColorantRaw === scope.row.name" type="success" size="small">当前使用</el-tag>
              </template>
            </template>
          </el-table-column>
        </el-table>

        <div style="margin-top: 15px; display: flex; justify-content: space-between;">
          <el-button type="success" @click="syncVarietyRawMaterial">
            同步品种-原料关系
          </el-button>
          <el-button type="primary" @click="loadData">
            刷新数据
          </el-button>
        </div>
      </el-card>
    </div>

    <!-- 设置着色剂颜色对话框 -->
    <el-dialog
      v-model="setColorantDialogVisible"
      :title="isEditColorant ? '修改着色剂颜色' : '设置原料为着色剂'"
      width="400px"
    >
      <el-form :model="colorantForm" label-width="100px">
        <el-form-item label="原料名称">
          <el-input v-model="colorantForm.rawMaterial" disabled></el-input>
        </el-form-item>
        <el-form-item label="颜色">
          <el-radio-group v-model="colorantForm.color" size="default">
            <el-radio-button v-for="color in colorOptions" :key="color.value" :label="color.value">
              <span style="display: flex; align-items: center; gap: 4px;">
                <span :style="{ backgroundColor: color.hex, width: '14px', height: '14px', borderRadius: '2px', border: '1px solid #ccc' }"></span>
                {{ color.value }}
              </span>
            </el-radio-button>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="setColorantDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmSetColorant">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.colorant-page {
  display: flex;
  height: 100vh;
}

.content {
  flex-grow: 1;
  padding: 20px;
  background-color: #f5f5f5;
  overflow: auto;
}

.card-margin {
  width: 100%;
  max-width: 100%;
}

h1 {
  margin: 0 0 20px 0;
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}

.filter-section {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
  padding: 12px 16px;
  background-color: #fafafa;
  border-radius: 4px;
  border: 1px solid #ebeef5;
}

.filter-label {
  font-size: 14px;
  color: #606266;
  margin-right: 12px;
  white-space: nowrap;
  font-weight: 500;
}

/* 表格基础样式 */
.colorant-table {
  font-size: 13px;
  width: 100%;
}

/* 强制表格布局固定 */
.colorant-table :deep(table) {
  table-layout: fixed !important;
  width: 100% !important;
  border-collapse: collapse !important;
  border-spacing: 0 !important;
}

/* 表头样式 - 强制居中对齐 */
.colorant-table :deep(.el-table__header-wrapper) {
  width: 100% !important;
}

.colorant-table :deep(.el-table__header th) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 600;
  border-bottom: 1px solid #ebeef5;
  border-right: 1px solid #ebeef5;
  padding: 10px 12px;
  text-align: center !important;
}

.colorant-table :deep(.el-table__header th .cell) {
  text-align: center !important;
  justify-content: center !important;
  display: flex !important;
  align-items: center !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
}

/* 表体样式 - 强制居中对齐 */
.colorant-table :deep(.el-table__body-wrapper) {
  width: 100% !important;
}

.colorant-table :deep(.el-table__body td) {
  border-right: 1px solid #ebeef5;
  border-bottom: 1px solid #ebeef5;
  padding: 10px 12px;
  text-align: center !important;
}

.colorant-table :deep(.el-table__body td .cell) {
  text-align: center !important;
  justify-content: center !important;
  display: flex !important;
  align-items: center !important;
  word-break: break-all;
  line-height: 1.6;
  width: 100%;
  padding-left: 0 !important;
  padding-right: 0 !important;
}

/* 处理树形结构的缩进 - 只在第一列添加左边距 */
.colorant-table :deep(.el-table__body .el-table__row--level-0 td:first-child .cell) {
  padding-left: 12px !important;
  justify-content: flex-start !important;
}

.colorant-table :deep(.el-table__body .el-table__row--level-1 td:first-child .cell) {
  padding-left: 36px !important;
  justify-content: flex-start !important;
}

.colorant-table :deep(.el-table__body .el-table__row--level-2 td:first-child .cell) {
  padding-left: 60px !important;
  justify-content: flex-start !important;
}

/* 确保第一列表头也居中 */
.colorant-table :deep(.el-table__header th:first-child .cell) {
  text-align: center !important;
  justify-content: center !important;
}

/* 修复可能的滚动条宽度问题 */
.colorant-table :deep(.el-table__header-wrapper),
.colorant-table :deep(.el-table__body-wrapper) {
  overflow-x: auto !important;
}

/* 确保操作列按钮居中 */
.colorant-table :deep(.el-table__body td:last-child .cell) {
  gap: 8px;
  flex-wrap: wrap;
}
</style>

<script>
import NavBar from '@/components/NavBar.vue'
import axios from '@/axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'ColorantPage',
  components: {
    NavBar
  },
  data() {
    return {
      tableData: [],
      filterText: '',
      expandedRows: [],
      setColorantDialogVisible: false,
      isEditColorant: false,
      colorantForm: {
        rawMaterial: '',
        color: ''
      },
      currentMaterialRow: null,
      colorOptions: [
        { value: '红色', hex: '#ffe6e6' },
        { value: '蓝色', hex: '#e6f0ff' },
        { value: '绿色', hex: '#e6ffe6' },
        { value: '黄色', hex: '#fffbe6' },
        { value: '紫色', hex: '#f3e6ff' },
        { value: '橙色', hex: '#fff0e6' },
        { value: '粉色', hex: '#ffe6f3' },
        { value: '灰色', hex: '#f5f5f5' }
      ]
    }
  },
  mounted() {
    this.loadData()
  },
  computed: {
    filteredTableData() {
      if (!this.filterText.trim()) {
        return this.tableData
      }
      const filter = this.filterText.trim().toLowerCase()
      return this.tableData.filter(variety => {
        const varietyMatch = variety.name.toLowerCase().includes(filter)
        const materialMatch = variety.children?.some(m =>
          m.name.toLowerCase().includes(filter)
        )
        return varietyMatch || materialMatch
      })
    }
  },
  methods: {
    cellClassName() {
      return 'table-cell-center'
    },
    headerCellClassName() {
      return 'table-header-cell-center'
    },
    loadData() {
      this.loadVarietyMaterials()
    },
    loadVarietyMaterials() {
      axios.post('/api/query-variety-materials', {}, {
        headers: {
          'Content-Type': 'application/json'
        }
      }).then(res => {
        const varieties = res.data.data || []

        this.tableData = varieties.map((variety, index) => ({
          id: `variety-${index}`,
          name: variety.o_rcpid,
          type: 'variety',
          hasColorant: !!variety.colorant_raw,
          colorantRaw: variety.colorant_raw || '',
          colorantColor: variety.colorant_color || '',
          children: variety.materials.map((material, mIndex) => ({
            id: `material-${index}-${mIndex}`,
            name: material.o_rmname,
            type: 'material',
            isColorant: material.is_colorant,
            colorantColor: material.is_colorant ? variety.colorant_color : '',
            parentVariety: variety.o_rcpid,
            parentColorantRaw: variety.colorant_raw || '',
            rawMaterialName: material.o_rmname
          }))
        }))
      }).catch(err => {
        console.error('加载品种-原料数据失败:', err)
        ElMessage.error('加载品种-原料数据失败')
      })
    },
    handleExpandChange(row, expandedRows) {
    },
    showSetColorantDialog(row) {
      this.currentMaterialRow = row
      this.isEditColorant = false
      this.colorantForm = {
        rawMaterial: row.name,
        color: ''
      }
      this.setColorantDialogVisible = true
    },
    getColorHex(colorName) {
      if (!colorName || colorName === '') return null
      const trimmedColor = colorName.trim()
      const colorMap = {
        '红色': '#ffe6e6',
        '蓝色': '#e6f0ff',
        '绿色': '#e6ffe6',
        '黄色': '#fffbe6',
        '紫色': '#f3e6ff',
        '橙色': '#fff0e6',
        '粉色': '#ffe6f3',
        '灰色': '#f5f5f5'
      }
      return colorMap[trimmedColor] || trimmedColor
    },
    editColorant(row) {
      this.currentMaterialRow = row
      this.isEditColorant = true
      this.colorantForm = {
        rawMaterial: row.name,
        color: row.colorantColor
      }
      this.setColorantDialogVisible = true
    },
    confirmSetColorant() {
      const { rawMaterial, color } = this.colorantForm
      if (!rawMaterial || !color) {
        ElMessage.warning('原料名称和颜色不能为空')
        return
      }

      axios.post('/api/set-colorant', {
        raw_material: rawMaterial,
        color: color
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      }).then(() => {
        ElMessage.success('着色剂设置成功')
        this.setColorantDialogVisible = false
        if (this.currentMaterialRow && this.currentMaterialRow.parentVariety) {
          axios.post('/api/update-variety-colorant', {
            o_rcpid: this.currentMaterialRow.parentVariety,
            raw_material: rawMaterial
          }, {
            headers: {
              'Content-Type': 'application/json'
            }
          }).then(() => {
            ElMessage.success('品种着色剂应用成功')
            this.loadVarietyMaterials()
          }).catch(err => {
            console.error('应用品种着色剂失败:', err)
            ElMessage.error(err.response?.data?.message || '应用品种着色剂失败')
            this.loadVarietyMaterials()
          })
        } else {
          this.loadVarietyMaterials()
        }
      }).catch(err => {
        console.error('设置着色剂失败:', err)
        ElMessage.error(err.response?.data?.message || '设置着色剂失败')
      })
    },
    setVarietyColorant(row) {
      ElMessageBox.confirm(
        `确定要将品种 ${row.parentVariety} 的着色剂设置为 ${row.name} 吗？`,
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        axios.post('/api/update-variety-colorant', {
          o_rcpid: row.parentVariety,
          raw_material: row.name
        }, {
          headers: {
            'Content-Type': 'application/json'
          }
        }).then(() => {
          ElMessage.success('品种着色剂设置成功')
          this.loadVarietyMaterials()
        }).catch(err => {
          console.error('设置品种着色剂失败:', err)
          ElMessage.error(err.response?.data?.message || '设置品种着色剂失败')
        })
      }).catch(() => {
      })
    },
    clearColorantColor(row) {
      ElMessageBox.confirm(
        `确定要清除 ${row.name} 的颜色吗？`,
        '提示',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        axios.post('/api/clear-colorant-color', {
          raw_material: row.name
        }, {
          headers: {
            'Content-Type': 'application/json'
          }
        }).then(() => {
          ElMessage.success('颜色已清除')
          this.loadVarietyMaterials()
        }).catch(err => {
          console.error('清除颜色失败:', err)
          ElMessage.error(err.response?.data?.message || '清除颜色失败')
        })
      }).catch(() => {
      })
    },
    syncVarietyRawMaterial() {
      ElMessageBox.confirm('确定要同步品种-原料关系吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        axios.post('/api/sync-variety-raw-material', {}, {
          headers: {
            'Content-Type': 'application/json'
          }
        }).then(res => {
          ElMessage.success(res.data.message || '同步成功')
          this.loadVarietyMaterials()
        }).catch(err => {
          console.error('同步失败:', err)
          ElMessage.error(err.response?.data?.message || '同步失败')
        })
      }).catch(() => {
      })
    }
  }
}
</script>
