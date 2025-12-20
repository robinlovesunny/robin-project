// 導入 SvgIcon 組件
import SvgIcon from '@/components/SvgIcon'
// webpack自动导入svg文件
const req = require.context('@/assets/icons/svg', false, /\.svg$/)
const requireAll = requireContext => requireContext.keys().map(requireContext)
requireAll(req)

// 注册为全局组件
export default (app) => {
  app.component('svg-icon', SvgIcon)
}