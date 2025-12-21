<template>
  <div class="app-container">

    <el-row :gutter="20" class="header">
      <el-col :span="7">
        <el-input placeholder="请输入用户名..." v-model="queryForm.query" clearable></el-input>
      </el-col>
      <el-button type="primary" :icon="Search" @click="initUserList">搜索</el-button>
      <el-button type="success" :icon="DocumentAdd" @click="handleDialogValue()">新增</el-button>
      <el-popconfirm title="您确定批量删除这些记录吗？" @confirm="handleDelete(null)">
        <template #reference>
          <el-button type="danger" :disabled="delBtnStatus" :icon="Delete">批量删除</el-button>
        </template>
      </el-popconfirm>
    </el-row>

    <el-table ref="multipleTable" :data="tableData" stripe style="width: 100%" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55"/>
      <el-table-column prop="avatar" label="头像" width="80" align="center">
        <template v-slot="scope">
          <img :src="getServerUrl()+'media/userAvatar/'+(scope.row.avatar || 'default.jpg')" width="50" height="50"/>
        </template>
      </el-table-column>
      <el-table-column prop="username" label="用户名" width="100" align="center"/>
      <el-table-column prop="dept_name" label="部门" width="120" align="center">
        <template v-slot="scope">
          <span>{{ scope.row.dept_name || '-' }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="postList" label="岗位" width="200" align="center">
        <template v-slot="scope">
          <el-tag size="small" type="success" v-for="item in scope.row.postList" :key="item.id" style="margin: 2px;">{{ item.name }}</el-tag>
          <span v-if="!scope.row.postList || scope.row.postList.length === 0">-</span>
        </template>
      </el-table-column>
      <el-table-column prop="roles" label="拥有角色" width="150" align="center">
        <template v-slot="scope">
          <el-tag size="small" type="warning" v-for="item in scope.row.roleList"> {{ item.name }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="email" label="邮箱" width="200" align="center"/>
      <el-table-column prop="phonenumber" label="手机号" width="120" align="center"/>
      <el-table-column prop="status" label="状态？" width="200" align="center">
        <template v-slot="{row}">
          <el-switch v-model="row.status" @change="statusChangeHandle(row)" active-text="正常"
                     inactive-text="禁用" :active-value="1" :inactive-value="0"></el-switch>
        </template>
      </el-table-column>
      <el-table-column prop="create_time" label="创建时间" width="200" align="center"/>
      <el-table-column prop="login_date" label="最后登录时间" width="200" align="center"/>
      <el-table-column prop="remark" label="备注"/>
      <el-table-column prop="action" label="操作" width="280" fixed="right" align="center">
        <template v-slot="scope">
          <div class="action-buttons">
            <el-button type="primary" size="small" :icon="Tools" @click="handleRoleDialogValue(scope.row.id,scope.row.roleList)">角色</el-button>
            <el-popconfirm v-if="scope.row.username!='python222'" title="确定重置密码吗？"
                           @confirm="handleResetPassword(scope.row.id)">
              <template #reference>
                <el-button type="warning" size="small" :icon="RefreshRight">重置</el-button>
              </template>
            </el-popconfirm>
            <el-button type="primary" size="small" v-if="scope.row.username!='python222'" :icon="Edit"
                       @click="handleDialogValue(scope.row.id)"></el-button>
            <el-popconfirm v-if="scope.row.username!='python222'" title="确定删除吗？"
                           @confirm="handleDelete(scope.row.id)">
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
    <Dialog v-model="dialogVisible" :dialogVisible="dialogVisible" :id="id" :dialogTitle="dialogTitle"
            @initUserList="initUserList"></Dialog>
    
    <!-- 角色分配弹窗 -->
    <el-dialog v-model="roleDialogVisible" title="分配角色" width="400px">
      <el-select v-model="selectedRoleId" placeholder="请选择角色" style="width: 100%">
        <el-option v-for="role in roleList" :key="role.id" :label="role.name" :value="role.id"/>
      </el-select>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRoleGrant">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import requestUtil,{getServerUrl} from '@/util/request'
import {Search, Delete, DocumentAdd, Edit, Tools, RefreshRight} from '@element-plus/icons-vue'
import {ref} from "vue";
import Dialog from './components/dialog'
import { ElMessage } from 'element-plus'

const tableData=ref([])
const total=ref(0)
const queryForm=ref({
  query:'',
  pageNum:1,
  pageSize:10
})

const dialogVisible = ref(false)

const dialogTitle = ref("")

const id = ref(-1)

// 角色分配相关变量
const roleDialogVisible = ref(false)
const roleList = ref([])
const selectedRoleId = ref(null)
const currentUserId = ref(null)

// 批量删除相关变量
const multipleTable = ref(null)
const multipleSelection = ref([])
const delBtnStatus = ref(true)

const handleDialogValue = (userId) => {
  if (userId) {
    id.value = userId;
    dialogTitle.value = "用户修改"
  } else {
    id.value = -1;
    dialogTitle.value = "用户添加"
  }
  dialogVisible.value = true
}

const initUserList=async ()=>{
  const res=await requestUtil.post("user/search",queryForm.value)
  tableData.value=res.data.userList
  total.value=res.data.total
}

const handleSizeChange=(pageSize)=>{
  queryForm.value.pageSize=pageSize
  queryForm.value.pageNum=1
  initUserList()
}

const handleCurrentChange=(pageNum)=>{
  queryForm.value.pageNum=pageNum
  initUserList()
}

// 处理选择变化
const handleSelectionChange = (selection) => {
  console.log("勾选了")
  console.log(selection)
  multipleSelection.value = selection;
  delBtnStatus.value = selection.length == 0;
}

// 状态变更处理函数
const statusChangeHandle = async (row) => {
  // 发送POST请求到后端状态修改接口
  let res = await requestUtil.post("user/status", {id: row.id, status: row.status});
  
  // 判断响应状态码
  if (res.data.code == 200) {
    // 成功提示
    ElMessage({
      type: 'success',
      message: '执行成功!'
    })
    // 刷新用户列表
    initUserList();
  } else {
    // 错误提示，并恢复开关状态
    ElMessage({
      type: 'error',
      message: res.data.msg,
    })
    // 恢复用户列表
    initUserList();
  }
}

const handleRoleDialogValue = async (userId, userRoleList) => {
  currentUserId.value = userId
  // 加载所有角色
  const res = await requestUtil.post("role/search", {query: '', pageNum: 1, pageSize: 100})
  if (res.data.code == 200) {
    roleList.value = res.data.roleList
    // 设置当前角色
    selectedRoleId.value = userRoleList && userRoleList.length > 0 ? userRoleList[0].id : null
    roleDialogVisible.value = true
  }
}

const submitRoleGrant = async () => {
  const res = await requestUtil.post("role/userGrant", {
    userId: currentUserId.value,
    roleId: selectedRoleId.value
  })
  if (res.data.code == 200) {
    ElMessage.success('角色分配成功！')
    roleDialogVisible.value = false
    initUserList()
  } else {
    ElMessage.error(res.data.msg || '分配失败')
  }
}

// 重置密码处理函数
const handleResetPassword = async (id) => {
  // 发送GET请求到后端重置密码接口
  const res = await requestUtil.get("user/resetPassword?id=" + id)
  
  // 判断响应状态码
  if (res.data.code == 200) {
    // 成功提示
    ElMessage({
      type: 'success',
      message: '执行成功!'
    })
    // 刷新用户列表
    initUserList();
  } else {
    // 错误提示
    ElMessage({
      type: 'error',
      message: res.data.msg,
    })
  }
}

const handleDelete = async (id) => {
  var ids = []
  if (id) {
    ids.push(id)
  } else {
    multipleSelection.value.forEach(row => {
      ids.push(row.id)
    })
  }
  const res = await requestUtil.del("user/action", ids)
  if (res.data.code == 200) {
    ElMessage({
      type: 'success',
      message: '执行成功!'
    })
    initUserList();
  } else {
    ElMessage({
      type: 'error',
      message: res.data.msg,
    })
  }
}

initUserList()

</script>

<style lang="scss" scoped>
.app-container {
  padding: 24px;
  animation: fadeIn 0.4s ease;
}

.header {
  padding-bottom: 20px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.el-pagination {
  margin-top: 20px;
  padding: 16px 0;
  box-sizing: border-box;
  display: flex;
  justify-content: flex-end;
}

/* 表格头像样式 */
.el-table img {
  border-radius: 8px;
  border: 2px solid rgba(102, 126, 234, 0.3);
  transition: all 0.3s ease;
  
  &:hover {
    transform: scale(1.1);
    border-color: rgba(102, 126, 234, 0.6);
  }
}

/* 操作按钮组 */
.action-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  flex-wrap: nowrap;
}

.el-tag--small {
  margin-left: 5px;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
