<template>
  <div class="app-container">
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <span>编码大模型榜单 (SWE-bench)</span>
          <div class="header-actions">
            <!-- Basic search by name -->
            <el-input
              v-model="searchQuery"
              placeholder="搜索模型名称"
              style="width: 200px; margin-right: 10px;"
              clearable
              @clear="fetchData"
              @keyup.enter="fetchData"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" :loading="loading" @click="fetchData">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>


      <el-table
        v-loading="loading"
        :data="filteredData"
        style="width: 100%"
        border
        stripe
        :default-sort="{ prop: 'resolved_rate', order: 'descending' }"
      >
        <!-- Rank -->
        <el-table-column prop="rank" label="排名" width="60" align="center" />
        
        <!-- Model Name -->
        <el-table-column prop="name" label="模型" min-width="200" sortable>
           <template #default="scope">
             <div style="display: flex; align-items: center;">
                 <!-- Logo if available -->
                 <img v-if="scope.row.logo_url" :src="scope.row.logo_url" style="width: 20px; height: 20px; margin-right: 8px; border-radius: 50%;" />
                 <span style="font-weight: bold;">{{ scope.row.name }}</span>
                 <el-tag v-if="scope.row.is_open_source" size="small" type="success" style="margin-left: 5px">Open Source</el-tag>
             </div>
           </template>
        </el-table-column>

        <!-- % Resolved -->
        <el-table-column prop="resolved_rate" label="% Resolved" width="120" sortable align="center">
            <template #default="scope">
                <span style="color: #409eff; font-weight: bold;">{{ scope.row.resolved_rate ? scope.row.resolved_rate.toFixed(2) : '0.00' }}%</span>
            </template>
        </el-table-column>

        <!-- Avg Cost -->
        <el-table-column prop="instance_cost" label="Avg. $" width="100" sortable align="right">
             <template #default="scope">
                ${{ scope.row.instance_cost }}
            </template>
        </el-table-column>

         <!-- Release Date -->
        <el-table-column prop="date" label="Date" width="120" sortable align="center" />
        
        <!-- Version -->
        <el-table-column prop="release_version" label="Release" width="100" align="center" />
        
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import request from '@/util/request'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const allData = ref([])
const searchQuery = ref('')

// Calculate filtered data
const filteredData = computed(() => {
  let data = allData.value
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    data = data.filter(item => item.name.toLowerCase().includes(q))
  }
  return data
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request.get('intelligence/coding-ranking/')
    
    // Check structure
    let results = []
    if (res.data && Array.isArray(res.data.results)) {
        results = res.data.results
        
        // Check sync status
        if (res.data.sync_success === false) {
             console.warn("Sync failed:", res.data.error_message)
             // Show friendly warning
             ElMessage.warning({
                message: '最新数据同步失败，已显示本地缓存数据',
                duration: 5000
             })
        } else {
             ElMessage.success('数据已更新')
        }
    } else if (Array.isArray(res.data)) {
        // Fallback for old format if something weird happens
        results = res.data
    }
    
    allData.value = results;

  } catch (error) {
    console.error("Failed to fetch data", error)
    ElMessage.error('获取榜单数据失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.app-container {
  padding: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.header-actions {
  display: flex;
  align-items: center;
}
</style>
