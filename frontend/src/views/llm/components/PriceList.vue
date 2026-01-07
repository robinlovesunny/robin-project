<template>
  <div class="price-list">
    <el-card class="info-card">
      <h2 style="text-align: center; margin-bottom: 30px;">阿里云大模型产品报价清单</h2>
      
      <el-form :model="formData" label-width="100px">
        <el-form-item label="客户名称">
          <el-input v-model="formData.customer_name" placeholder="请输入客户名称"></el-input>
        </el-form-item>
        
        <el-form-item label="报价日期">
          <el-date-picker 
            v-model="formData.quote_date" 
            type="date" 
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
          ></el-date-picker>
        </el-form-item>
        
        <el-form-item label="有效期">
          <el-select v-model="formData.valid_days" placeholder="请选择">
            <el-option label="30天" :value="30"></el-option>
            <el-option label="60天" :value="60"></el-option>
            <el-option label="90天" :value="90"></el-option>
          </el-select>
        </el-form-item>
        
        <el-form-item label="折扣">
          <el-input-number 
            v-model="formData.discount" 
            :min="0" 
            :max="100" 
            :step="1"
            @change="calculateTotal"
          ></el-input-number>
          <span style="margin-left: 10px;">%</span>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card" style="margin-top: 20px;">
      <el-table 
        :data="tableData" 
        border
        show-summary
        :summary-method="getSummaries"
        style="width: 100%"
      >
        <el-table-column type="index" label="序号" width="60"></el-table-column>
        <el-table-column prop="model_name" label="模型名称" width="250"></el-table-column>
        <el-table-column prop="category" label="分类" width="150"></el-table-column>
        <el-table-column prop="input_price" label="输入单价" width="180"></el-table-column>
        <el-table-column prop="output_price" label="输出单价" width="180"></el-table-column>
        <el-table-column label="小计(元)" width="120">
          <template #default="scope">
            <el-input-number 
              v-model="scope.row.subtotal" 
              :min="0" 
              :step="1"
              @change="calculateTotal"
              size="small"
            ></el-input-number>
          </template>
        </el-table-column>
      </el-table>

      <div class="total-section">
        <el-row :gutter="20" style="margin-top: 20px;">
          <el-col :span="12" :offset="12">
            <div class="total-item">
              <span class="total-label">合计:</span>
              <span class="total-value">¥{{ totalPrice.toFixed(2) }}</span>
            </div>
            <div class="total-item">
              <span class="total-label">折后价({{ formData.discount }}%):</span>
              <span class="total-value final-price">¥{{ finalPrice.toFixed(2) }}</span>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-card>
  </div>
</template>

<script>
export default {
  name: 'PriceList',
  props: {
    selectedModels: {
      type: Array,
      default: () => []
    },
    modelConfigs: {
      type: Object,
      default: () => ({})
    },
    quotationData: {
      type: Object,
      default: () => ({})
    }
  },
  data() {
    return {
      formData: {
        customer_name: '',
        quote_date: new Date().toISOString().split('T')[0],
        valid_days: 30,
        discount: 100
      },
      tableData: [],
      totalPrice: 0,
      finalPrice: 0
    }
  },
  watch: {
    selectedModels: {
      handler(newModels) {
        this.tableData = newModels.map(model => ({
          id: model.id,
          model_name: model.model_name,
          category: model.category,
          input_price: model.input_price,
          output_price: model.output_price,
          subtotal: 0
        }))
        this.calculateTotal()
      },
      immediate: true,
      deep: true
    },
    quotationData: {
      handler(newData) {
        if (newData) {
          this.formData = { ...this.formData, ...newData }
        }
      },
      immediate: true,
      deep: true
    }
  },
  methods: {
    calculateTotal() {
      this.totalPrice = this.tableData.reduce((sum, item) => sum + (item.subtotal || 0), 0)
      this.finalPrice = this.totalPrice * (this.formData.discount / 100)
      
      this.emitUpdate()
    },
    
    getSummaries(param) {
      const { columns } = param
      const sums = []
      columns.forEach((column, index) => {
        if (index === 0) {
          sums[index] = '合计'
          return
        }
        if (index === columns.length - 1) {
          sums[index] = `¥${this.totalPrice.toFixed(2)}`
        } else {
          sums[index] = ''
        }
      })
      return sums
    },
    
    emitUpdate() {
      const items = this.tableData.map(item => ({
        pricing_id: item.id,
        subtotal: item.subtotal
      }))
      
      this.$emit('update:quotation-data', {
        ...this.formData,
        items,
        total_price: this.totalPrice,
        final_price: this.finalPrice
      })
    }
  }
}
</script>

<style scoped>
.price-list {
  padding: 20px;
}

.info-card {
  margin-bottom: 20px;
}

.total-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 2px solid #409EFF;
}

.total-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  font-size: 16px;
}

.total-label {
  font-weight: bold;
  color: #606266;
}

.total-value {
  font-size: 18px;
  font-weight: bold;
  color: #409EFF;
}

.final-price {
  font-size: 20px;
  color: #F56C6C;
}
</style>