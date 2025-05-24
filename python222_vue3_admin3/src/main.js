import { createApp } from 'vue'
import SvgIcon from '@/icons'
import App from './App.vue'
import router from './router'
import store from './store'
// 20250502导入element-plus
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
// 20250518导入border.css和reset.css
import '@/assets/styles/border.css'
import '@/assets/styles/reset.css'



const app=createApp(App)
SvgIcon(app);
app.use(store)
app.use(router)
app.use(ElementPlus)
app.mount('#app')