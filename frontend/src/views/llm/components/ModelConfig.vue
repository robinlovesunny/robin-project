<template>
  <div class="model-config">
    <el-collapse v-model="activeNames" accordion>
      <el-collapse-item 
        v-for="model in selectedModels" 
        :key="model.id" 
        :title="`${model.model_name} - ${model.category}`"
        :name="model.id"
      >
        <el-form :model="configs[model.id]" label-width="120px">
          <el-form-item label="并发数量">
            <el-select 
              v-model="configs[model.id].concurrency" 
              placeholder="请选择"
              @change="updateConfig(model.id)"
            >
              <el-option label="配置项或不配置" value=""></el-option>
              <el-option label="10并发" value="10"></el-option>
              <el-option label="50并发" value="50"></el-option>
              <el-option label="100并发" value="100"></el-option>
            </el-select>
          </el-form-item>

          <el-form-item label="协议类型">
            <el-select 
              v-model="configs[model.id].protocol" 
              placeholder="请选择"
              @change="updateConfig(model.id)"
            >
              <el-option label="配置项或不配置" value=""></el-option>
              <el-option label="HTTP" value="http"></el-option>
              <el-option label="gRPC" value="grpc"></el-option>
              <el-option label="WebSocket" value="websocket"></el-option>
            </el-select>
          </el-form-item>

          <el-form-item label="内存管理">
            <el-select 
              v-model="configs[model.id].memory" 
              placeholder="请选择"
              @change="updateConfig(model.id)"
            >
              <el-option label="配置项或不配置" value=""></el-option>
              <el-option label="标准" value="standard"></el-option>
              <el-option label="高级" value="advanced"></el-option>
            </el-select>
          </el-form-item>

          <el-form-item label="输出方式">
            <el-select 
              v-model="configs[model.id].output_mode" 
              placeholder="请选择"
              @change="updateConfig(model.id)"
            >
              <el-option label="配置项或不配置" value=""></el-option>
              <el-option label="流式输出" value="stream"></el-option>
              <el-option label="批量输出" value="batch"></el-option>
            </el-select>
          </el-form-item>
        </el-form>
      </el-collapse-item>
    </el-collapse>

    <el-empty v-if="selectedModels.length === 0" description="请先选择模型"></el-empty>
  </div>
</template>

<script>
export default {
  name: 'ModelConfig',
  props: {
    selectedModels: {
      type: Array,
      default: () => []
    },
    modelConfigs: {
      type: Object,
      default: () => ({})
    }
  },
  data() {
    return {
      activeNames: [],
      configs: {}
    }
  },
  watch: {
    selectedModels: {
      handler(newModels) {
        newModels.forEach(model => {
          if (!this.configs[model.id]) {
            this.$set(this.configs, model.id, {
              concurrency: '',
              protocol: '',
              memory: '',
              output_mode: ''
            })
          }
        })
      },
      immediate: true,
      deep: true
    }
  },
  methods: {
    updateConfig(modelId) {
      this.$emit('update:model-configs', { ...this.configs })
    }
  }
}
</script>

<style scoped>
.model-config {
  padding: 20px;
}
</style>