<template>
  <div class="app-container">
    <el-row :gutter="20" class="header">
      <el-col :span="7">
        <el-input placeholder="请输入部门名称..." v-model="queryForm.query" clearable></el-input>
      </el-col>
      <el-button type="primary" :icon="Search" @click="initDeptList">搜索</el-button>
      <el-button type="success" :icon="DocumentAdd" @click="handleDialogValue()">新增</el-button>
      <el-button type="info" :icon="Sort" @click="toggleExpand">{{ expandAll ? '折叠' : '展开' }}</el-button>
    </el-row>

    <el-table
        ref="deptTable"
        :data="tableData"
        row-key="id"
        :default-expand-all="expandAll"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
        stripe
        class="custom-table"
        style="width: 100%">
      <el-table-column prop="order_num" label="排序" width="80" align="center"/>
      <el-table-column prop="name" label="部门名称" width="250"/>
      <el-table-column prop="leader" label="负责人" width="120" align="center"/>
      <el-table-column prop="phone" label="联系电话" width="130" align="center"/>
      <el-table-column prop="status" label="状态" width="200" align="center">
        <template v-slot="{row}">
          <el-switch v-model="row.status" @change="statusChangeHandle(row)" 
                     active-text="正常" inactive-text="停用" 
                     active-value="0" inactive-value="1"></el-switch>
        </template>
      </el-table-column>
      <el-table-column prop="create_time" label="创建时间" width="260" align="center"/>
      <el-table-column prop="action" label="操作" width="220" fixed="right" align="center">
        <template v-slot="scope">
          <div class="action-buttons">
            <el-button type="primary" size="small" :icon="Plus" 
                       @click="handleDialogValue(null, scope.row.id)">新增</el-button>
            <el-button type="primary" size="small" :icon="Edit" 
                       @click="handleDialogValue(scope.row.id)"></el-button>
            <el-popconfirm title="确定删除此部门吗？" @confirm="handleDelete(scope.row.id)">
              <template #reference>
                <el-button type="danger" size="small" :icon="Delete"/>
              </template>
            </el-popconfirm>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="formData" label-width="100px" :rules="rules" ref="formRef">
        <el-form-item label="上级部门">
          <el-tree-select
            v-model="formData.parent_id"
            :data="deptOptions"
            :props="{ label: 'name', value: 'id', children: 'children' }"
            placeholder="请选择上级部门"
            clearable
            check-strictly
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="部门名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入部门名称"/>
        </el-form-item>
        <el-form-item label="负责人">
          <el-input v-model="formData.leader" placeholder="请输入负责人"/>
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="formData.phone" placeholder="请输入联系电话"/>
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="formData.email" placeholder="请输入邮箱"/>
        </el-form-item>
        <el-form-item label="显示顺序">
          <el-input-number v-model="formData.order_num" :min="0" :max="999"/>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="formData.status">
            <el-radio value="0">正常</el-radio>
            <el-radio value="1">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" placeholder="请输入备注"/>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import requestUtil from '@/util/request'
import { Search, Delete, DocumentAdd, Edit, Plus, Sort } from '@element-plus/icons-vue'
import { ref, nextTick } from "vue"
import { ElMessage } from 'element-plus'

const tableData = ref([])
const deptOptions = ref([])
const queryForm = ref({ query: '' })
const dialogVisible = ref(false)
const dialogTitle = ref("")
const expandAll = ref(true)
const deptTable = ref(null)
const formRef = ref(null)

const formData = ref({
  id: null,
  name: '',
  parent_id: null,
  order_num: 0,
  leader: '',
  phone: '',
  email: '',
  status: '0',
  remark: ''
})

const rules = {
  name: [{ required: true, message: '请输入部门名称', trigger: 'blur' }]
}

// 获取部门树
const initDeptList = async () => {
  const res = await requestUtil.get("bsns/dept/list")
  if (res.data.code == 200) {
    tableData.value = res.data.deptList
    deptOptions.value = [{ id: null, name: '顶级部门', children: res.data.deptList }]
  }
}

// 切换展开/折叠
const toggleExpand = () => {
  expandAll.value = !expandAll.value
  initDeptList()
}

// 打开弹窗
const handleDialogValue = async (deptId, parentId) => {
  // 重置表单
  formData.value = {
    id: null,
    name: '',
    parent_id: parentId || null,
    order_num: 0,
    leader: '',
    phone: '',
    email: '',
    status: '0',
    remark: ''
  }
  
  if (deptId) {
    dialogTitle.value = "编辑部门"
    const res = await requestUtil.get("bsns/dept/detail?id=" + deptId)
    if (res.data.code == 200) {
      Object.assign(formData.value, res.data.dept)
    }
  } else {
    dialogTitle.value = "新增部门"
  }
  dialogVisible.value = true
}

// 提交表单
const submitForm = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  let res
  if (formData.value.id) {
    res = await requestUtil.put("bsns/dept/action", formData.value)
  } else {
    res = await requestUtil.post("bsns/dept/action", formData.value)
  }
  
  if (res.data.code == 200) {
    ElMessage.success(res.data.msg)
    dialogVisible.value = false
    initDeptList()
  } else {
    ElMessage.error(res.data.msg)
  }
}

// 删除
const handleDelete = async (id) => {
  const res = await requestUtil.del("bsns/dept/action", [id])
  if (res.data.code == 200) {
    ElMessage.success('删除成功')
    initDeptList()
  } else {
    ElMessage.error(res.data.msg)
  }
}

// 状态变更
const statusChangeHandle = async (row) => {
  const res = await requestUtil.post("bsns/dept/status", { id: row.id, status: row.status })
  if (res.data.code == 200) {
    ElMessage.success('状态修改成功')
  } else {
    ElMessage.error(res.data.msg)
    initDeptList()
  }
}

initDeptList()
</script>

<style lang="scss" scoped>
.app-container {
  padding: 24px;
  animation: fadeIn 0.4s ease;
}

.header {
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.action-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  flex-wrap: nowrap;
  white-space: nowrap;
}

.dialog-form {
  padding: 0 20px;
  
  .el-form-item {
    margin-bottom: 22px;
  }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
