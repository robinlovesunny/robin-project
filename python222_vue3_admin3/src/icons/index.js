// 導入 SvgIcon 組件
import SvgIcon from '@/components/SvgIcon'

// 自動導入 svg 目錄下的所有 .svg 文件
const svgRequired = require.context('./svg', false, /\.svg$/)

// 遍歷所有 svg 文件並註冊
svgRequired.keys().forEach((item) => svgRequired(item))

// 導出一個函數，用於全局註冊 svg-icon 組件
export default (app) => {
  app.component('svg-icon', SvgIcon)
}