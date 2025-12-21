import { createApp } from 'vue'
import SvgIcon from '@/icons'
import App from './App.vue'
import router from './router'
import store from './store'
// 20250502导入element-plus
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
// 国际化中文 - 导入中文语言包
import zhCn from 'element-plus/es/locale/lang/zh-cn'
// 20250518导入border.css和reset.css
import '@/assets/styles/border.css'
import '@/assets/styles/reset.css'
// 导入全局科技感主题样式
import '@/assets/styles/theme.scss'



const app=createApp(App)
SvgIcon(app);
app.use(store)
app.use(router)
// 配置Element Plus使用中文语言包
app.use(ElementPlus, {
  locale: zhCn,
})
app.mount('#app')