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
        <el-table-column type="index" label="排名" width="60" align="center" />
        
        <!-- Model Name -->
        <el-table-column prop="name" label="模型" min-width="200" sortable>
           <template #default="scope">
             <div style="display: flex; align-items: center;">
                 <!-- Logo if available -->
                 <img v-if="scope.row.logo && scope.row.logo[0]" :src="scope.row.logo[0]" style="width: 20px; height: 20px; margin-right: 8px; border-radius: 50%;" />
                 <span style="font-weight: bold;">{{ scope.row.name }}</span>
                 <el-tag v-if="scope.row.os_model" size="small" type="success" style="margin-left: 5px">Open Source</el-tag>
             </div>
           </template>
        </el-table-column>

        <!-- % Resolved -->
        <el-table-column prop="resolved_rate" label="% Resolved" width="120" sortable align="center">
            <template #default="scope">
                <span style="color: #409eff; font-weight: bold;">{{ scope.row.resolved_rate ? scope.row.resolved_rate.toFixed(2) : 'N/A' }}%</span>
            </template>
        </el-table-column>

        <!-- Avg Cost -->
        <el-table-column prop="instance_cost" label="Avg. $" width="100" sortable align="right">
             <template #default="scope">
                ${{ scope.row.instance_cost ? scope.row.instance_cost.toFixed(2) : '0.00' }}
            </template>
        </el-table-column>

         <!-- Release Date -->
        <el-table-column prop="date" label="Date" width="120" sortable align="center" />
        
        <!-- Version -->
        <el-table-column prop="release" label="Release" width="100" align="center">
            <template #default="scope">
                {{ scope.row['mini-swe-agent_version'] }}
            </template>
        </el-table-column>
        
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

// Calculate filtered data + derived fields
const filteredData = computed(() => {
  let data = allData.value.map(item => {
      // Logic to calculate resolved rate if not present
      // Based on screenshot, Claude 4.5 is 74.40%.
      // If the API returns it, great. If not, we might need to calculate from `per_instance_details` if available.
      // But typically for these tables, there's a summary field. 
      // Let's assume there is a pass_rate or check the JSON structure.
      // If we don't find it, we try to calculate: (resolved_count / total) * 100.
      
      let rate = 0;
      if (item.pass_rate !== undefined) {
          rate = item.pass_rate * 100; // if it's 0.744
      } else if (item.percent_resolved !== undefined) {
          rate = item.percent_resolved;
      } else if (item.resolved_rate !== undefined) { // naming guess
           rate = item.resolved_rate;
      } else if (item.per_instance_details) {
          // Calculate manually
          const instances = Object.values(item.per_instance_details);
          const total = instances.length;
          const resolved = instances.filter(i => i.resolved).length;
          if (total > 0) {
              rate = (resolved / total) * 100;
          }
      }
      return {
          ...item,
          resolved_rate: rate
      }
  });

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
    if (Array.isArray(res.data)) {
        allData.value = res.data;
    } else {
        // Fallback or error handling
        allData.value = [];
        console.warn("Unexpected response format", res.data);
    }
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
