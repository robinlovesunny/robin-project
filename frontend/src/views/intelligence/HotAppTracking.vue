<template>
  <div class="app-container">
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <span>热门APP追踪 (TrustMRR)</span>
          <div class="header-actions">
            <el-input
              v-model="searchQuery"
              placeholder="搜索应用名称"
              style="width: 200px; margin-right: 10px;"
              clearable
              @clear="fetchData"
              @keyup.enter="fetchData"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" :loading="syncLoading" @click="handleSync">
              <el-icon><Refresh /></el-icon>
              同步数据
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        v-loading="loading"
        :data="tableData"
        style="width: 100%"
        border
        stripe
      >
        <el-table-column prop="rank" label="排名" width="80" align="center">
          <template #default="scope">
            <span v-if="scope.row.rank === 1">🥇</span>
            <span v-else-if="scope.row.rank === 2">🥈</span>
            <span v-else-if="scope.row.rank === 3">🥉</span>
            <span v-else>{{ scope.row.rank }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="应用名称" min-width="150">
           <template #default="scope">
             <a :href="scope.row.website_url" target="_blank" v-if="scope.row.website_url" class="app-link">{{ scope.row.name }}</a>
             <span v-else>{{ scope.row.name }}</span>
             <el-tag v-if="scope.row.status" size="small" type="warning" style="margin-left: 5px">{{ scope.row.status }}</el-tag>
           </template>
        </el-table-column>
        <el-table-column prop="revenue" label="营收/MRR" width="120" sortable />
        <el-table-column prop="growth" label="增长率" width="100" sortable />
        <el-table-column prop="founder" label="创始人" width="150" show-overflow-tooltip />
        <el-table-column prop="description" label="描述" min-width="300" show-overflow-tooltip />
        <el-table-column prop="updated_at" label="更新时间" width="180">
            <template #default="scope">
                {{ formatDate(scope.row.updated_at) }}
            </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { Search, Refresh } from '@element-plus/icons-vue'
import request from '@/util/request'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const syncLoading = ref(false)
const allData = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const searchQuery = ref('')

const total = computed(() => allData.value.length)
const tableData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return allData.value.slice(start, end)
})

const fetchData = async () => {
  loading.value = true
  try {
    const res = await request.get('intelligence/leaderboard/', {
      params: searchQuery.value
        ? { search: searchQuery.value }
        : {}
    })

    if (Array.isArray(res.data)) {
      allData.value = res.data
      currentPage.value = 1
    } else if (res.data && Array.isArray(res.data.results)) {
      allData.value = res.data.results
      currentPage.value = 1
    } else {
      allData.value = []
      currentPage.value = 1
    }
  } catch (error) {
    console.error("Failed to fetch data", error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const handleSync = async () => {
  syncLoading.value = true
  try {
    const res = await request.post('/intelligence/leaderboard/sync/')
    if (res.data.status === 'success') {
      ElMessage.success('同步成功')
      fetchData()
    } else {
      ElMessage.error('同步失败: ' + res.data.message)
    }
  } catch (error) {
    ElMessage.error('同步请求失败')
  } finally {
    syncLoading.value = false
  }
}

const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1
}

const handleCurrentChange = (val) => {
  currentPage.value = val
}

const formatDate = (dateStr) => {
    if (!dateStr) return ''
    const date = new Date(dateStr)
    return date.toLocaleString()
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
.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
.app-link {
    color: #409eff;
    text-decoration: none;
}
.app-link:hover {
    text-decoration: underline;
}
</style>
