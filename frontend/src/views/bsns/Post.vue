<template>
  <div class="app-container">
    <el-row :gutter="20" class="header">
      <el-col :span="7">
        <el-input placeholder="请输入岗位名称..." v-model="queryForm.query" clearable></el-input>
      </el-col>
      <el-button type="primary" :icon="Search" @click="initPostList">搜索</el-button>
      <el-button type="success" :icon="DocumentAdd" @click="handleDialogValue()">新增</el-button>
      <el-popconfirm title="您确定批量删除这些记录吗？" @confirm="handleDelete(null)">
        <template #reference>
          <el-button type="danger" :disabled="delBtnStatus" :icon="Delete">批量删除</el-button>
        </template>
      </el-popconfirm>
    </el-row>

    <el-table
        ref="multipleTable"
        :data="tableData"
        stripe
        :cell-style="{ padding: '20px 12px' }"
        :header-cell-style="{ padding: '18px 12px', backgroundColor: '#f5f7fa', fontWeight: '600' }"
        style="width: 100%"
        @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55"/>
      <el-table-column prop="order_num" label="排序" width="80" align="center"/>
      <el-table-column prop="code" label="岗位编码" width="150" align="center"/>
      <el-table-column prop="name" label="岗位名称" width="150" align="center"/>
      <el-table-column prop="status" label="状态" width="200" align="center">
        <template v-slot="{row}">
          <el-switch v-model="row.status" @change="statusChangeHandle(row)" 
                     active-text="正常" inactive-text="停用" 
                     active-value="0" inactive-value="1"></el-switch>
        </template>
      </el-table-column>
      <el-table-column prop="create_time" label="创建时间" width="260" align="center"/>
      <el-table-column prop="remark" label="备注" show-overflow-tooltip/>
      <el-table-column prop="action" label="操作" width="160" fixed="right" align="center">
        <template v-slot="scope">
          <div class="action-buttons">
            <el-button type="primary" size="small" :icon="Edit" 
                       @click="handleDialogValue(scope.row.id)"></el-button>
            <el-popconfirm title="确定删除此岗位吗？" @confirm="handleDelete(scope.row.id)">
              <template #reference>
                <el-button type="danger" size="small" :icon="Delete"/>
              </template>
            </el-popconfirm>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
        v-model:current-page="queryForm.pageNum"
        v-model:page-size="queryForm.pageSize"
        :page-sizes="[10, 20, 30, 40]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="total"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
    />

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="formData" label-width="100px" :rules="rules" ref="formRef">
        <el-form-item label="岗位编码" prop="code">
          <el-input v-model="formData.code" placeholder="请输入岗位编码"/>
        </el-form-item>
        <el-form-item label="岗位名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入岗位名称"/>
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
import { Search, Delete, DocumentAdd, Edit } from '@element-plus/icons-vue'
import { ref } from "vue"
import { ElMessage } from 'element-plus'

const tableData = ref([])
const total = ref(0)
const queryForm = ref({
  query: '',
  pageNum: 1,
  pageSize: 10
})
const dialogVisible = ref(false)
const dialogTitle = ref("")
const multipleTable = ref(null)
const multipleSelection = ref([])
const delBtnStatus = ref(true)
const formRef = ref(null)

const formData = ref({
  id: null,
  code: '',
  name: '',
  order_num: 0,
  status: '0',
  remark: ''
})

const rules = {
  code: [{ required: true, message: '请输入岗位编码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入岗位名称', trigger: 'blur' }]
}

// 获取岗位列表
const initPostList = async () => {
  const res = await requestUtil.post("bsns/post/search", queryForm.value)
  if (res.data.code == 200) {
    tableData.value = res.data.postList
    total.value = res.data.total
  }
}

// 分页
const handleSizeChange = (pageSize) => {
  queryForm.value.pageSize = pageSize
  queryForm.value.pageNum = 1
  initPostList()
}

const handleCurrentChange = (pageNum) => {
  queryForm.value.pageNum = pageNum
  initPostList()
}

// 多选
const handleSelectionChange = (selection) => {
  multipleSelection.value = selection
  delBtnStatus.value = selection.length == 0
}

// 打开弹窗
const handleDialogValue = async (postId) => {
  formData.value = {
    id: null,
    code: '',
    name: '',
    order_num: 0,
    status: '0',
    remark: ''
  }
  
  if (postId) {
    dialogTitle.value = "编辑岗位"
    const res = await requestUtil.get("bsns/post/detail?id=" + postId)
    if (res.data.code == 200) {
      Object.assign(formData.value, res.data.post)
    }
  } else {
    dialogTitle.value = "新增岗位"
  }
  dialogVisible.value = true
}

// 提交表单
const submitForm = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  let res
  if (formData.value.id) {
    res = await requestUtil.put("bsns/post/action", formData.value)
  } else {
    res = await requestUtil.post("bsns/post/action", formData.value)
  }
  
  if (res.data.code == 200) {
    ElMessage.success(res.data.msg)
    dialogVisible.value = false
    initPostList()
  } else {
    ElMessage.error(res.data.msg)
  }
}

// 删除
const handleDelete = async (id) => {
  let ids = []
  if (id) {
    ids.push(id)
  } else {
    multipleSelection.value.forEach(row => ids.push(row.id))
  }
  
  const res = await requestUtil.del("bsns/post/action", ids)
  if (res.data.code == 200) {
    ElMessage.success('删除成功')
    initPostList()
  } else {
    ElMessage.error(res.data.msg)
  }
}

// 状态变更
const statusChangeHandle = async (row) => {
  const res = await requestUtil.post("bsns/post/status", { id: row.id, status: row.status })
  if (res.data.code == 200) {
    ElMessage.success('状态修改成功')
  } else {
    ElMessage.error(res.data.msg)
    initPostList()
  }
}

initPostList()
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

.el-pagination {
  margin-top: 24px;
  padding: 20px 0;
  display: flex;
  justify-content: flex-end;
}

.action-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  flex-wrap: nowrap;
  white-space: nowrap;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
