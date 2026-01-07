import { createRouter, createWebHashHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'

const routes = [
  {
    path: '/',
    name: '主页',
    component: () => import('../layout/index.vue'),
    redirect: '/index',
    children: [
      {
        path: '/index',
        name: '首页',
        component: () => import('../views/index/index.vue')
      },
      {
        path: '/sys/user',
        name: '用户管理',
        component: () => import('../views/sys/user/index.vue')
      },
      {
        path: '/sys/role',
        name: '角色管理',
        component: () => import('../views/sys/role/index.vue')
      },
      {
        path: '/sys/menu',
        name: '菜单管理',
        component: () => import('../views/sys/menu/index.vue')
      },
      {
        path: '/bsns/department',
        name: '部门管理',
        component: () => import('../views/bsns/Department')
      },
      {
        path: '/bsns/post',
        name: '岗位管理',
        component: () => import('../views/bsns/Post')
      },
      {
        path: '/userCenter',
        name: '个人中心',
        component: () => import('../views/userCenter/index.vue')
      },

      {
        path: '/intelligence/hot-app',
        name: '热门APP追踪',
        component: () => import('../views/intelligence/HotAppTracking.vue')
      },
      {
        path: '/intelligence/ranking-list',
        name: '编码大模型榜单',
        component: () => import('../views/intelligence/RankingList.vue')
      },
      {
        path: '/llm/chat',
        name: 'AI聊天助手',
        component: () => import('../views/llm/ChatBot.vue')
      },
      {
        path: '/llm/price-scout',
        name: '报价侠',
        component: () => import('../views/llm/PriceScout.vue')
      },
      {
        path: '/quotation',
        name: '询价管理',
        component: () => import('../views/llm/PriceScout.vue')
      },
      {
        path: '/history',
        name: '历史记录',
        component: () => import('../views/llm/PriceScout.vue')
      },
      {
        path: '/price-scout',
        name: '报价侠模块',
        component: () => import('../views/llm/PriceScout.vue'),
        redirect: '/quotation'
      }
    ]
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/login.vue')
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

export default router
