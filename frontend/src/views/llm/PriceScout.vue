<template>
  <div class="price-scout-container">
    <el-card class="wizard-card">
      <el-steps :active="currentStep" align-center finish-status="success">
        <el-step title="模型选择" icon="el-icon-search"></el-step>
        <el-step title="模型配置" icon="el-icon-setting"></el-step>
        <el-step title="价格清单" icon="el-icon-document"></el-step>
      </el-steps>

      <div class="step-content">
        <ModelSelect 
          v-show="currentStep === 0" 
          :selected-models="selectedModels"
          @update:selected-models="selectedModels = $event"
        />
        
        <ModelConfig 
          v-show="currentStep === 1" 
          :selected-models="selectedModels"
          :model-configs="modelConfigs"
          @update:model-configs="modelConfigs = $event"
        />
        
        <PriceList 
          v-show="currentStep === 2" 
          :selected-models="selectedModels"
          :model-configs="modelConfigs"
          :quotation-data="quotationData"
          @update:quotation-data="quotationData = $event"
        />
      </div>

      <div class="step-actions">
        <el-button v-if="currentStep > 0" @click="prevStep">上一步</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
        <el-button 
          v-if="currentStep < 2" 
          type="primary" 
          @click="nextStep"
        >
          下一步
        </el-button>
        <el-button 
          v-if="currentStep === 2" 
          type="success" 
          @click="completeQuotation"
        >
          完成
        </el-button>
        <el-button 
          v-if="currentStep === 2" 
          type="warning" 
          @click="exportExcel"
        >
          导出
        </el-button>
      </div>
    </el-card>
  </div>
</template>

<script>
import ModelSelect from './components/ModelSelect.vue'
import ModelConfig from './components/ModelConfig.vue'
import PriceList from './components/PriceList.vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

export default {
  name: 'PriceScout',
  components: {
    ModelSelect,
    ModelConfig,
    PriceList
  },
  data() {
    return {
      currentStep: 0,
      selectedModels: [],
      modelConfigs: {},
      quotationData: {
        id: null,
        customer_name: '',
        quote_date: new Date().toISOString().split('T')[0],
        valid_days: 30,
        discount: 100,
        items: []
      }
    }
  },
  methods: {
    nextStep() {
      if (this.currentStep === 0 && this.selectedModels.length === 0) {
        ElMessage.warning('请至少选择一个模型')
        return
      }
      
      if (this.currentStep < 2) {
        this.currentStep++
      }
    },
    
    prevStep() {
      if (this.currentStep > 0) {
        this.currentStep--
      }
    },
    
    async handleSave() {
      try {
        const items = this.selectedModels.map(model => ({
          pricing_id: model.id,
          config_data: this.modelConfigs[model.id] || {},
          subtotal: 0
        }))
        
        const data = {
          ...this.quotationData,
          items
        }
        
        const response = await axios.post('/price-scout/quotation', data)
        
        if (response.data.code === 200) {
          this.quotationData.id = response.data.data.id
          ElMessage.success('保存成功')
        }
      } catch (error) {
        ElMessage.error('保存失败: ' + error.message)
      }
    },
    
    async completeQuotation() {
      await this.handleSave()
      ElMessage.success('报价单已完成')
    },
    
    async exportExcel() {
      if (!this.quotationData.id) {
        ElMessage.warning('请先保存报价单')
        return
      }
      
      try {
        const response = await axios.get(
          `/price-scout/quotation/${this.quotationData.id}/export`,
          { responseType: 'blob' }
        )
        
        const blob = new Blob([response.data], {
          type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = `报价单_${this.quotationData.customer_name}.xlsx`
        link.click()
        window.URL.revokeObjectURL(url)
        
        ElMessage.success('导出成功')
      } catch (error) {
        ElMessage.error('导出失败: ' + error.message)
      }
    }
  }
}
</script>

<style scoped>
.price-scout-container {
  padding: 20px;
  background: #f5f7fa;
  min-height: 100vh;
}

.wizard-card {
  max-width: 1400px;
  margin: 0 auto;
}

.step-content {
  min-height: 500px;
  padding: 40px 20px;
}

.step-actions {
  display: flex;
  justify-content: center;
  gap: 10px;
  padding: 20px;
  border-top: 1px solid #ebeef5;
}
</style>