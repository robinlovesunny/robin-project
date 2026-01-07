<template>
  <div class="model-select">
    <el-form :inline="true" class="filter-form">
      <el-form-item label="搜索">
        <el-input 
          v-model="searchText" 
          placeholder="输入模型名称" 
          clearable
          @clear="fetchModels"
        ></el-input>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="fetchModels">查找</el-button>
        <el-button @click="syncPricing">同步定价数据</el-button>
      </el-form-item>
    </el-form>

    <el-form label-width="100px">
      <el-form-item label="地域">
        <el-radio-group v-model="filters.region" @change="fetchModels">
          <el-radio label="中国大陆">中国大陆</el-radio>
          <el-radio label="">全部</el-radio>
        </el-radio-group>
      </el-form-item>

      <el-form-item label="模型品牌">
        <el-checkbox-group v-model="filters.brands" @change="fetchModels">
          <el-checkbox label="通义千问">通义千问</el-checkbox>
          <el-checkbox label="通义万相">通义万相</el-checkbox>
          <el-checkbox label="通义百聆">通义百聆</el-checkbox>
          <el-checkbox label="其他">其他</el-checkbox>
        </el-checkbox-group>
      </el-form-item>

      <el-form-item label="能力归属">
        <el-checkbox-group v-model="filters.capabilities" @change="fetchModels">
          <el-checkbox label="文本">文本</el-checkbox>
          <el-checkbox label="语音">语音</el-checkbox>
          <el-checkbox label="视觉">视觉</el-checkbox>
          <el-checkbox label="其他">其他</el-checkbox>
        </el-checkbox-group>
      </el-form-item>
    </el-form>

    <el-table 
      :data="models" 
      border
      @selection-change="handleSelectionChange"
      style="width: 100%"
    >
      <el-table-column type="selection" width="55"></el-table-column>
      <el-table-column prop="model_name" label="模型名称" width="250"></el-table-column>
      <el-table-column prop="category" label="分类" width="150"></el-table-column>
      <el-table-column prop="region" label="地域" width="120"></el-table-column>
      <el-table-column prop="brand" label="品牌" width="120"></el-table-column>
      <el-table-column prop="capability" label="能力" width="100"></el-table-column>
      <el-table-column prop="input_price" label="输入单价"></el-table-column>
      <el-table-column prop="output_price" label="输出单价"></el-table-column>
    </el-table>
  </div>
</template>

<script>
import axios from 'axios'
import { ElMessage } from 'element-plus'

export default {
  name: 'ModelSelect',
  props: {
    selectedModels: {
      type: Array,
      default: () => []
    }
  },
  data() {
    return {
      searchText: '',
      filters: {
        region: '中国大陆',
        brands: [],
        capabilities: []
      },
      models: []
    }
  },
  mounted() {
    this.fetchModels()
  },
  methods: {
    async fetchModels() {
      try {
        const params = {
          region: this.filters.region,
          search: this.searchText
        }
        
        if (this.filters.brands.length > 0) {
          params.brand = this.filters.brands.join(',')
        }
        
        if (this.filters.capabilities.length > 0) {
          params.capability = this.filters.capabilities.join(',')
        }
        
        const response = await axios.get('/price-scout/models', { params })
        
        if (response.data.code === 200) {
          this.models = response.data.data.items
        }
      } catch (error) {
        ElMessage.error('获取模型列表失败: ' + error.message)
      }
    },
    
    async syncPricing() {
      try {
        ElMessage.info('正在同步定价数据...')
        const response = await axios.post('/price-scout/sync-pricing')
        
        if (response.data.code === 200) {
          ElMessage.success(`同步成功,共${response.data.data.total_models}个模型`)
          this.fetchModels()
        }
      } catch (error) {
        ElMessage.error('同步失败: ' + error.message)
      }
    },
    
    handleSelectionChange(selection) {
      this.$emit('update:selected-models', selection)
    }
  }
}
</script>

<style scoped>
.model-select {
  padding: 20px;
}

.filter-form {
  margin-bottom: 20px;
}
</style>