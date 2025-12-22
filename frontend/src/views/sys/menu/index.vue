<template>
  <div class="app-container">
    <!-- 搜索栏 -->
    <el-row :gutter="20" class="header">
      <el-col :span="6">
        <el-input placeholder="请输入菜单名称..." v-model="queryForm.query" clearable></el-input>
      </el-col>
      <el-button type="primary" :icon="Search" @click="initMenuList">搜索</el-button>
      <el-button type="info" :icon="RefreshRight" @click="handleReset">重置</el-button>
      <el-button type="success" :icon="Plus" @click="handleDialogValue()">新增</el-button>
    </el-row>

    <!-- 树形表格 -->
    <el-table
        :data="tableData"
        style="width: 100%; background: var(--content-bg);"
        row-key="id"
        :tree-props="{ children: 'children' }"
        default-expand-all>
      <el-table-column prop="name" label="菜单名称" width="200"/>
      <el-table-column prop="icon" label="图标" width="100" align="center">
        <template #default="scope">
          <span>{{ scope.row.icon || '-' }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="menu_type" label="类型" width="100" align="center">
        <template #default="scope">
          <el-tag v-if="scope.row.menu_type === 'M'" type="primary">目录</el-tag>
          <el-tag v-else-if="scope.row.menu_type === 'C'" type="success">菜单</el-tag>
          <el-tag v-else-if="scope.row.menu_type === 'F'" type="warning">按钮</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="order_num" label="排序" width="80" align="center"/>
      <el-table-column prop="path" label="路由地址" width="180"/>
      <el-table-column prop="component" label="组件路径" width="200"/>
      <el-table-column prop="perms" label="权限标识" width="150"/>
      <el-table-column prop="create_time" label="创建时间" width="120" align="center"/>
      <el-table-column label="操作" width="200" fixed="right" align="center">
        <template #default="scope">
          <el-button type="primary" :icon="Edit" size="small" @click="handleDialogValue(scope.row.id)"/>
          <el-popconfirm title="确定删除该菜单吗？" @confirm="handleDelete(scope.row.id)">
            <template #reference>
              <el-button type="danger" :icon="Delete" size="small"/>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>
  </div>

  <!-- 新增/编辑弹窗 -->
  <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" destroy-on-close>
    <el-form :model="menuForm" label-width="100px">
      <el-form-item label="父级菜单">
        <el-select v-model="menuForm.parent_id" placeholder="请选择父菜单" clearable style="width: 100%">
          <el-option label="顶级菜单" :value="0"/>
          <el-option v-for="item in parentMenuList" :key="item.id" :label="item.name" :value="item.id"/>
        </el-select>
      </el-form-item>
      <el-form-item label="菜单类型">
        <el-radio-group v-model="menuForm.menu_type">
          <el-radio value="M">目录</el-radio>
          <el-radio value="C">菜单</el-radio>
          <el-radio value="F">按钮</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="菜单名称">
        <el-input v-model="menuForm.name" placeholder="请输入菜单名称"/>
      </el-form-item>
      <el-form-item label="菜单图标">
        <el-input v-model="menuForm.icon" placeholder="请输入图标名称"/>
      </el-form-item>
      <el-form-item label="显示排序">
        <el-input-number v-model="menuForm.order_num" :min="0" :max="999"/>
      </el-form-item>
      <el-form-item label="路由地址" v-if="menuForm.menu_type !== 'F'">
        <el-input v-model="menuForm.path" placeholder="请输入路由地址"/>
      </el-form-item>
      <el-form-item label="组件路径" v-if="menuForm.menu_type === 'C'">
        <el-input v-model="menuForm.component" placeholder="请输入组件路径"/>
      </el-form-item>
      <el-form-item label="权限标识">
        <el-input v-model="menuForm.perms" placeholder="如: sys:menu:add"/>
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="menuForm.remark" type="textarea" :rows="2"/>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref } from 'vue'
import { Search, Plus, Edit, Delete, RefreshRight } from '@element-plus/icons-vue'
import requestUtil from '@/util/request'
import { ElMessage } from 'element-plus'
import axios from 'axios'

// 搜索表单
const queryForm = ref({ query: '' })

// 表格数据
const tableData = ref([])

// 弹窗控制
const dialogVisible = ref(false)
const dialogTitle = ref('')
const currentId = ref(-1)

// 父菜单列表
const parentMenuList = ref([])

// 菜单表单
const menuForm = ref({
  parent_id: 0,
  menu_type: 'C',
  name: '',
  icon: '',
  order_num: 0,
  path: '',
  component: '',
  perms: '',
  remark: ''
})

// 加载菜单列表
const initMenuList = async () => {
  const res = await requestUtil.get('menu/treeList', { query: queryForm.value.query })
  if (res.data.code === 200) {
    tableData.value = res.data.treeList
  }
}

// 加载父菜单列表
const loadParentMenuList = async () => {
  const res = await requestUtil.get('menu/list')
  if (res.data.code === 200) {
    parentMenuList.value = res.data.menuList
  }
}

// 重置搜索
const handleReset = () => {
  queryForm.value.query = ''
  initMenuList()
}

// 打开新增/编辑弹窗
const handleDialogValue = async (id) => {
  await loadParentMenuList()
  
  if (id) {
    currentId.value = id
    dialogTitle.value = '编辑菜单'
    // 加载菜单详情
    const res = await requestUtil.get('menu/action', { id })
    if (res.data.code === 200) {
      const menu = res.data.menu
      menuForm.value = {
        parent_id: menu.parent_id || 0,
        menu_type: menu.menu_type || 'C',
        name: menu.name || '',
        icon: menu.icon || '',
        order_num: menu.order_num || 0,
        path: menu.path || '',
        component: menu.component || '',
        perms: menu.perms || '',
        remark: menu.remark || ''
      }
    }
  } else {
    currentId.value = -1
    dialogTitle.value = '新增菜单'
    menuForm.value = {
      parent_id: 0,
      menu_type: 'C',
      name: '',
      icon: '',
      order_num: 0,
      path: '',
      component: '',
      perms: '',
      remark: ''
    }
  }
  dialogVisible.value = true
}

// 提交表单
const handleSubmit = async () => {
  let res
  if (currentId.value === -1) {
    // 新增
    res = await requestUtil.post('menu/action', menuForm.value)
  } else {
    // 编辑
    res = await axios.put('http://localhost:8000/menu/action', { id: currentId.value, ...menuForm.value })
  }
  
  if (res.data.code === 200) {
    ElMessage.success(res.data.msg)
    dialogVisible.value = false
    initMenuList()
  } else {
    ElMessage.error(res.data.msg)
  }
}

// 删除菜单
const handleDelete = async (id) => {
  const res = await requestUtil.del('menu/action', [id])
  if (res.data.code === 200) {
    ElMessage.success('删除成功')
    initMenuList()
  } else {
    ElMessage.error(res.data.msg)
  }
}

// 初始加载
initMenuList()
</script>

<style lang="scss" scoped>
.header {
  padding-bottom: 16px;
  box-sizing: border-box;
}

::v-deep th.el-table__cell {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15), rgba(118, 75, 162, 0.1)) !important;
  color: var(--text-secondary) !important;
  height: 40px;
  font-size: 13px;
  border-bottom: 1px solid var(--border-color) !important;
}
</style>
