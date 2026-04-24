<template>
  <div class="admin-layout">
    <!-- 顶部导航栏 -->
    <header class="admin-header">
      <div class="logo">管理系统</div>
      <div class="user-info">
        <span>管理员</span>
        <button class="logout-btn">退出</button>
      </div>
    </header>

    <div class="admin-body">
      <!-- 左侧导航菜单 -->
      <aside class="admin-sidebar">
        <ul class="menu-list">
          <li 
            v-for="item in menuItems" 
            :key="item.key"
            :class="['menu-item', { active: activeMenu === item.key }]"
            @click="activeMenu = item.key"
          >
            {{ item.label }}
          </li>
        </ul>
      </aside>

      <!-- 主内容区域 -->
      <main class="admin-content">
        <h2>{{ currentMenuLabel }}</h2>
        <div class="content-card">
          <p>欢迎使用管理系统，当前页面：{{ currentMenuLabel }}</p>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const activeMenu = ref('home')

const menuItems = [
  { key: 'home', label: '首页' },
  { key: 'settings', label: '系统设置' },
  { key: 'users', label: '用户管理' },
  { key: 'reports', label: '数据报表' },
  { key: 'logs', label: '操作日志' }
]

const currentMenuLabel = computed(() => {
  const item = menuItems.find(m => m.key === activeMenu.value)
  return item ? item.label : ''
})
</script>

<style scoped>
.admin-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 60px;
  background-color: #001529;
  color: white;
}

.logo {
  font-size: 20px;
  font-weight: bold;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.logout-btn {
  background: transparent;
  border: 1px solid #fff;
  color: #fff;
  padding: 5px 10px;
  cursor: pointer;
  border-radius: 4px;
}

.logout-btn:hover {
  background: rgba(255, 255, 255, 0.1);
}

.admin-body {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.admin-sidebar {
  width: 200px;
  background-color: #001529;
  color: #fff;
  padding-top: 20px;
}

.menu-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.menu-item {
  padding: 12px 20px;
  cursor: pointer;
  transition: background 0.3s;
}

.menu-item:hover {
  background-color: #1890ff;
}

.menu-item.active {
  background-color: #1890ff;
}

.admin-content {
  flex: 1;
  padding: 20px;
  background-color: #e8f5e9; /* 修改为浅绿色背景 */
  overflow-y: auto;
  color: #000000; /* 中间字体改为黑色 */
}

.content-card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-top: 20px;
  color: #000000; /* 卡片内字体改为黑色 */
}
</style>