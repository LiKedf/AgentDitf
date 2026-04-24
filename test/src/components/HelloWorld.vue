<template>
  <div class="admin-layout">
    <!-- 顶部导航栏 -->
    <header class="admin-header">
      <div class="logo-container">
        <div class="logo-icon">⚙️</div>
        <div class="logo-text">智能管理系统</div>
      </div>
      <nav class="header-nav">
        <span class="nav-item">首页</span>
        <span class="nav-item">帮助</span>
        <span class="nav-item">关于</span>
      </nav>
      <div class="user-info">
        <div class="avatar">👤</div>
        <div class="user-details">
          <span class="username">管理员</span>
          <span class="role">超级管理员</span>
        </div>
        <button class="logout-btn">退出登录</button>
      </div>
    </header>

    <div class="admin-body">
      <!-- 左侧导航菜单 -->
      <aside class="admin-sidebar">
        <div class="sidebar-logo">
          <span class="sidebar-icon">📊</span>
          <span class="sidebar-title">管理控制台</span>
        </div>
        <ul class="menu-list">
          <li 
            v-for="item in menuItems" 
            :key="item.key"
            :class="['menu-item', { active: activeMenu === item.key }]"
            @click="activeMenu = item.key"
          >
            <span class="menu-icon">{{ item.icon }}</span>
            <span class="menu-label">{{ item.label }}</span>
            <span class="menu-arrow">›</span>
          </li>
        </ul>
        
        <!-- 底部信息 -->
        <div class="sidebar-footer">
          <p>系统版本 v2.0</p>
          <p>© 2024 Admin System</p>
        </div>
      </aside>

      <!-- 主内容区域 -->
      <main class="admin-content">
        <!-- 面包屑导航 -->
        <div class="breadcrumb">
          <span>首页</span> / <span>{{ currentMenuLabel }}</span>
        </div>
        
        <!-- 页面标题 -->
        <div class="page-header">
          <h1 class="page-title">{{ currentMenuLabel }}</h1>
          <p class="page-subtitle">欢迎回来，管理员！今天是 {{ currentDate }}</p>
        </div>

        <!-- 统计卡片 -->
        <div class="stats-grid" v-if="activeMenu !== 'users'">
          <div class="stat-card" v-for="(stat, index) in stats" :key="index">
            <div class="stat-icon" :style="{ background: stat.color }">{{ stat.icon }}</div>
            <div class="stat-info">
              <span class="stat-value">{{ stat.value }}</span>
              <span class="stat-label">{{ stat.label }}</span>
              <span class="stat-change" :class="stat.change > 0 ? 'up' : 'down'">
                {{ stat.change > 0 ? '↑' : '↓' }} {{ Math.abs(stat.change) }}%
              </span>
            </div>
          </div>
        </div>

        <!-- ==================== 用户管理页面 ==================== -->
        <div v-if="activeMenu === 'users'" class="users-page">
          <!-- 用户管理头部操作区 -->
          <div class="users-header">
            <div class="search-box">
              <input 
                type="text" 
                v-model="searchKeyword" 
                placeholder="搜索用户名、邮箱..." 
                class="search-input"
              />
              <button class="search-btn">🔍 搜索</button>
            </div>
            <button class="add-user-btn" @click="showAddModal = true">
              ➕ 添加用户
            </button>
          </div>

          <!-- 用户列表表格 -->
          <div class="content-card user-table-card">
            <div class="card-header">
              <h3 class="card-title">👥 用户列表 (共 {{ filteredUsers.length }} 人)</h3>
            </div>
            <div class="table-wrapper">
              <table class="user-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>用户名</th>
                    <th>邮箱</th>
                    <th>手机号</th>
                    <th>角色</th>
                    <th>状态</th>
                    <th>创建时间</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="user in filteredUsers" :key="user.id">
                    <td>{{ user.id }}</td>
                    <td>
                      <div class="user-cell">
                        <div class="user-avatar-small">{{ user.name.charAt(0) }}</div>
                        <span>{{ user.name }}</span>
                      </div>
                    </td>
                    <td>{{ user.email }}</td>
                    <td>{{ user.phone }}</td>
                    <td>
                      <span class="role-tag" :class="'role-' + user.role">{{ user.role }}</span>
                    </td>
                    <td>
                      <span class="status-tag" :class="'status-' + user.status">
                        {{ user.status === 'active' ? '正常' : '禁用' }}
                      </span>
                    </td>
                    <td>{{ user.createdAt }}</td>
                    <td>
                      <div class="action-buttons">
                        <button class="btn-view" @click="viewUser(user)">查看</button>
                        <button class="btn-edit" @click="editUser(user)">编辑</button>
                        <button class="btn-delete" @click="deleteUser(user.id)">删除</button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="filteredUsers.length === 0">
                    <td colspan="8" class="empty-row">暂无用户数据</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
        <!-- ==================== 用户管理页面结束 ==================== -->

        <!-- 内容卡片 - 非用户管理页面时显示 -->
        <div class="content-card" v-if="activeMenu !== 'users'">
          <div class="card-header">
            <h3 class="card-title">📋 快速操作</h3>
            <button class="card-action-btn">查看更多 →</button>
          </div>
          <div class="card-body">
            <p class="welcome-text">欢迎使用智能管理系统，当前页面：<strong>{{ currentMenuLabel }}</strong></p>
            <div class="action-buttons">
              <button class="action-btn primary">新建项目</button>
              <button class="action-btn secondary">数据导入</button>
              <button class="action-btn tertiary">系统设置</button>
            </div>
          </div>
        </div>

        <!-- 最近活动 - 非用户管理页面时显示 -->
        <div class="content-card activity-card" v-if="activeMenu !== 'users'">
          <div class="card-header">
            <h3 class="card-title">🕐 最近活动</h3>
          </div>
          <div class="activity-list">
            <div class="activity-item" v-for="(activity, index) in activities" :key="index">
              <div class="activity-dot" :style="{ background: activity.color }"></div>
              <div class="activity-content">
                <p class="activity-text">{{ activity.text }}</p>
                <span class="activity-time">{{ activity.time }}</span>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>

    <!-- 添加/编辑用户弹窗 -->
    <div class="modal-overlay" v-if="showAddModal || showEditModal" @click.self="closeModal">
      <div class="modal">
        <div class="modal-header">
          <h3>{{ showEditModal ? '编辑用户' : '添加用户' }}</h3>
          <button class="modal-close" @click="closeModal">×</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="handleSubmit" class="user-form">
            <div class="form-group">
              <label>用户名 *</label>
              <input 
                type="text" 
                v-model="formData.name" 
                placeholder="请输入用户名"
                required
              />
            </div>
            <div class="form-group">
              <label>邮箱 *</label>
              <input 
                type="email" 
                v-model="formData.email" 
                placeholder="请输入邮箱地址"
                required
              />
            </div>
            <div class="form-group">
              <label>手机号</label>
              <input 
                type="tel" 
                v-model="formData.phone" 
                placeholder="请输入手机号"
              />
            </div>
            <div class="form-group">
              <label>角色 *</label>
              <select v-model="formData.role" required>
                <option value="">请选择角色</option>
                <option value="admin">管理员</option>
                <option value="editor">编辑者</option>
                <option value="viewer">查看者</option>
              </select>
            </div>
            <div class="form-group">
              <label>状态</label>
              <select v-model="formData.status">
                <option value="active">正常</option>
                <option value="disabled">禁用</option>
              </select>
            </div>
            <div class="form-actions">
              <button type="button" class="btn-cancel" @click="closeModal">取消</button>
              <button type="submit" class="btn-submit">{{ showEditModal ? '保存修改' : '确认添加' }}</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- 查看用户详情弹窗 -->
    <div class="modal-overlay" v-if="showViewModal" @click.self="showViewModal = false">
      <div class="modal view-modal">
        <div class="modal-header">
          <h3>👤 用户详情</h3>
          <button class="modal-close" @click="showViewModal = false">×</button>
        </div>
        <div class="modal-body">
          <div class="user-detail-card" v-if="viewingUser">
            <div class="detail-avatar">
              <div class="avatar-large">{{ viewingUser.name.charAt(0) }}</div>
            </div>
            <div class="detail-info">
              <div class="detail-row">
                <span class="detail-label">用户名：</span>
                <span class="detail-value">{{ viewingUser.name }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">邮箱：</span>
                <span class="detail-value">{{ viewingUser.email }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">手机号：</span>
                <span class="detail-value">{{ viewingUser.phone || '未填写' }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">角色：</span>
                <span class="role-tag" :class="'role-' + viewingUser.role">{{ viewingUser.role }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">状态：</span>
                <span class="status-tag" :class="'status-' + viewingUser.status">
                  {{ viewingUser.status === 'active' ? '正常' : '禁用' }}
                </span>
              </div>
              <div class="detail-row">
                <span class="detail-label">创建时间：</span>
                <span class="detail-value">{{ viewingUser.createdAt }}</span>
              </div>
              <div class="detail-row">
                <span class="detail-label">用户ID：</span>
                <span class="detail-value">#{{ viewingUser.id }}</span>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-close-modal" @click="showViewModal = false">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const activeMenu = ref('home')

const menuItems = [
  { key: 'home', label: '首页概览', icon: '🏠' },
  { key: 'settings', label: '系统设置', icon: '⚙️' },
  { key: 'users', label: '用户管理', icon: '👥' },
  { key: 'reports', label: '数据报表', icon: '📈' },
  { key: 'logs', label: '操作日志', icon: '📝' }
]

const currentMenuLabel = computed(() => {
  const item = menuItems.find(m => m.key === activeMenu.value)
  return item ? item.label : ''
})

const currentDate = computed(() => {
  const now = new Date()
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日`
})

// ==================== 用户管理相关 ====================
const searchKeyword = ref('')
const showAddModal = ref(false)
const showEditModal = ref(false)
const showViewModal = ref(false)
const viewingUser = ref(null)
const editingUserId = ref(null)

// 初始用户数据
const users = ref([
  { id: 1, name: '张三', email: 'zhangsan@example.com', phone: '13800138001', role: 'admin', status: 'active', createdAt: '2024-01-15 10:30:00' },
  { id: 2, name: '李四', email: 'lisi@example.com', phone: '13800138002', role: 'editor', status: 'active', createdAt: '2024-02-20 14:20:00' },
  { id: 3, name: '王五', email: 'wangwu@example.com', phone: '13800138003', role: 'viewer', status: 'disabled', createdAt: '2024-03-10 09:15:00' },
  { id: 4, name: '赵六', email: 'zhaoliu@example.com', phone: '13800138004', role: 'editor', status: 'active', createdAt: '2024-04-05 16:45:00' },
  { id: 5, name: '孙七', email: 'sunqi@example.com', phone: '13800138005', role: 'admin', status: 'active', createdAt: '2024-05-12 11:00:00' }
])

// 表单数据
const formData = ref({
  name: '',
  email: '',
  phone: '',
  role: '',
  status: 'active'
})

// 过滤后的用户列表
const filteredUsers = computed(() => {
  if (!searchKeyword.value) return users.value
  const keyword = searchKeyword.value.toLowerCase()
  return users.value.filter(user => 
    user.name.toLowerCase().includes(keyword) || 
    user.email.toLowerCase().includes(keyword)
  )
})

// 重置表单
const resetForm = () => {
  formData.value = {
    name: '',
    email: '',
    phone: '',
    role: '',
    status: 'active'
  }
  editingUserId.value = null
}

// 打开添加弹窗
const openAddModal = () => {
  resetForm()
  showAddModal.value = true
}

// 编辑用户
const editUser = (user) => {
  formData.value = { ...user }
  editingUserId.value = user.id
  showEditModal.value = true
  showAddModal.value = false
}

// 查看用户
const viewUser = (user) => {
  viewingUser.value = { ...user }
  showViewModal.value = true
}

// 删除用户
const deleteUser = (id) => {
  if (confirm('确定要删除该用户吗？')) {
    users.value = users.value.filter(u => u.id !== id)
  }
}

// 提交表单
const handleSubmit = () => {
  if (editingUserId.value) {
    // 编辑模式
    const index = users.value.findIndex(u => u.id === editingUserId.value)
    if (index !== -1) {
      users.value[index] = { ...users.value[index], ...formData.value }
    }
  } else {
    // 添加模式
    const newUser = {
      id: users.value.length + 1,
      ...formData.value,
      createdAt: new Date().toLocaleString('zh-CN', { 
        year: 'numeric', 
        month: '2-digit', 
        day: '2-digit', 
        hour: '2-digit', 
        minute: '2-digit', 
        second: '2-digit' 
      }).replace(/\//g, '-')
    }
    users.value.push(newUser)
  }
  closeModal()
}

// 关闭弹窗
const closeModal = () => {
  showAddModal.value = false
  showEditModal.value = false
  resetForm()
}

// ==================== 原有数据 ====================
const stats = [
  { icon: '👥', value: '1,284', label: '总用户数', change: 12.5, color: '#1890ff' },
  { icon: '💰', value: '¥58,920', label: '本月收入', change: 8.3, color: '#52c41a' },
  { icon: '📦', value: '3,842', label: '订单数量', change: -2.1, color: '#faad14' },
  { icon: '⭐', value: '4.8', label: '满意度', change: 5.2, color: '#f5222d' }
]

const activities = [
  { text: '管理员 admin 登录了系统', time: '2分钟前', color: '#1890ff' },
  { text: '新用户 zhangsan 注册成功', time: '15分钟前', color: '#52c41a' },
  { text: '系统自动备份完成', time: '1小时前', color: '#faad14' },
  { text: '数据报表已生成并发送', time: '3小时前', color: '#722ed1' }
]
</script>

<style scoped>
/* 全局重置 */
:global(html, body) {
  margin: 0;
  padding: 0;
  height: 100%;
  width: 100%;
  overflow: hidden;
}

:global(#app) {
  height: 100%;
  width: 100%;
}

.admin-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100%;
  font-family: 'Segoe UI', 'Microsoft YaHei', Tahoma, Geneva, Verdana, sans-serif;
  box-sizing: border-box;
  background: #f0f2f5;
}

/* ========== 顶部导航栏 ========== */
.admin-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30px;
  height: 70px;
  background: linear-gradient(135deg, #001529 0%, #003a70 100%);
  color: white;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  z-index: 100;
}

.logo-container {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 28px;
}

.logo-text {
  font-size: 22px;
  font-weight: bold;
  letter-spacing: 2px;
}

.header-nav {
  display: flex;
  gap: 30px;
}

.nav-item {
  font-size: 15px;
  cursor: pointer;
  opacity: 0.8;
  transition: all 0.3s;
}

.nav-item:hover {
  opacity: 1;
  transform: translateY(-1px);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.user-details {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}

.username {
  font-size: 15px;
  font-weight: 600;
}

.role {
  font-size: 12px;
  opacity: 0.7;
}

.logout-btn {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.5);
  color: #fff;
  padding: 8px 18px;
  cursor: pointer;
  border-radius: 6px;
  font-size: 14px;
  transition: all 0.3s;
}

.logout-btn:hover {
  background: rgba(255, 255, 255, 0.15);
  border-color: #fff;
}

/* ========== 主体区域 ========== */
.admin-body {
  display: flex;
  flex: 1;
  overflow: hidden;
  height: calc(100vh - 70px);
}

/* ========== 侧边栏 ========== */
.admin-sidebar {
  width: 240px;
  background: linear-gradient(180deg, #001529 0%, #002140 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 20px 30px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.sidebar-icon {
  font-size: 24px;
}

.sidebar-title {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: 1px;
}

.menu-list {
  list-style: none;
  padding: 10px 0;
  margin: 0;
  flex: 1;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 16px 24px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  font-size: 16px;
  gap: 12px;
}

.menu-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: #1890ff;
  transform: scaleY(0);
  transition: transform 0.3s;
}

.menu-item:hover {
  background-color: rgba(24, 144, 255, 0.15);
}

.menu-item:hover::before {
  transform: scaleY(1);
}

.menu-item.active {
  background-color: rgba(24, 144, 255, 0.2);
  color: #1890ff;
}

.menu-item.active::before {
  transform: scaleY(1);
}

.menu-icon {
  font-size: 18px;
}

.menu-label {
  flex: 1;
}

.menu-arrow {
  opacity: 0;
  transition: opacity 0.3s;
  font-size: 18px;
}

.menu-item:hover .menu-arrow {
  opacity: 0.7;
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 12px;
  opacity: 0.6;
  text-align: center;
  line-height: 1.8;
}

/* ========== 主内容区 ========== */
.admin-content {
  flex: 1;
  padding: 30px;
  background-color: #f0f2f5;
  overflow-y: auto;
  color: #333;
}

/* 面包屑 */
.breadcrumb {
  font-size: 14px;
  color: #999;
  margin-bottom: 15px;
}

.breadcrumb span:last-child {
  color: #333;
  font-weight: 500;
}

/* 页面标题 */
.page-header {
  margin-bottom: 30px;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 15px;
  color: #888;
  margin: 0;
}

/* 统计卡片网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  border: 1px solid rgba(0, 0, 0, 0.04);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26px;
  flex-shrink: 0;
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: #1a1a1a;
}

.stat-label {
  font-size: 14px;
  color: #888;
}

.stat-change {
  font-size: 13px;
  font-weight: 500;
}

.stat-change.up {
  color: #52c41a;
}

.stat-change.down {
  color: #f5222d;
}

/* 内容卡片 */
.content-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
  border: 1px solid rgba(0, 0, 0, 0.04);
  overflow: hidden;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #f0f0f0;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}

.card-action-btn {
  background: none;
  border: none;
  color: #1890ff;
  cursor: pointer;
  font-size: 14px;
  transition: color 0.3s;
}

.card-action-btn:hover {
  color: #40a9ff;
}

.card-body {
  padding: 24px;
}

.welcome-text {
  font-size: 16px;
  color: #555;
  margin: 0 0 20px 0;
  line-height: 1.6;
}

.action-buttons {
  display: flex;
  gap: 15px;
}

.action-btn {
  padding: 12px 28px;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn.primary {
  background: linear-gradient(135deg, #1890ff, #40a9ff);
  color: white;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3);
}

.action-btn.primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(24, 144, 255, 0.4);
}

.action-btn.secondary {
  background: #f6ffed;
  color: #52c41a;
  border: 1px solid #b7eb8f;
}

.action-btn.secondary:hover {
  background: #d9f7be;
}

.action-btn.tertiary {
  background: #fff7e6;
  color: #fa8c16;
  border: 1px solid #ffd591;
}

.action-btn.tertiary:hover {
  background: #ffe7ba;
}

/* 活动列表 */
.activity-list {
  padding: 20px 24px;
}

.activity-item {
  display: flex;
  align-items: flex-start;
  gap: 15px;
  padding: 14px 0;
  border-bottom: 1px solid #f5f5f5;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  margin-top: 6px;
  flex-shrink: 0;
}

.activity-content {
  flex: 1;
}

.activity-text {
  font-size: 15px;
  color: #333;
  margin: 0 0 4px 0;
}

.activity-time {
  font-size: 13px;
  color: #999;
}

/* ==================== 用户管理页面样式 ==================== */
.users-page {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 用户管理头部 */
.users-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.search-box {
  display: flex;
  gap: 10px;
}

.search-input {
  padding: 10px 16px;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  font-size: 14px;
  width: 300px;
  outline: none;
  transition: border-color 0.3s;
}

.search-input:focus {
  border-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

.search-btn {
  padding: 10px 20px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.3s;
}

.search-btn:hover {
  background: #40a9ff;
}

.add-user-btn {
  padding: 10px 24px;
  background: linear-gradient(135deg, #52c41a, #73d13d);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s;
  box-shadow: 0 4px 12px rgba(82, 196, 26, 0.3);
}

.add-user-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(82, 196, 26, 0.4);
}

/* 用户表格 */
.table-wrapper {
  overflow-x: auto;
}

.user-table {
  width: 100%;
  border-collapse: collapse;
}

.user-table th,
.user-table td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid #f0f0f0;
}

.user-table th {
  background: #fafafa;
  font-weight: 600;
  color: #1a1a1a;
  font-size: 14px;
  position: sticky;
  top: 0;
}

.user-table tbody tr {
  transition: background 0.2s;
}

.user-table tbody tr:hover {
  background: #f5f5f5;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar-small {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1890ff, #40a9ff);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
}

.role-tag {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.role-admin {
  background: #fff1f0;
  color: #cf1322;
  border: 1px solid #ffa39e;
}

.role-editor {
  background: #e6f7ff;
  color: #096dd9;
  border: 1px solid #91caff;
}

.role-viewer {
  background: #f6ffed;
  color: #389e0d;
  border: 1px solid #b7eb8f;
}

.status-tag {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-active {
  background: #f6ffed;
  color: #52c41a;
  border: 1px solid #b7eb8f;
}

.status-disabled {
  background: #fff1f0;
  color: #f5222d;
  border: 1px solid #ffa39e;
}

/* 操作按钮 */
.action-buttons {
  display: flex;
  gap: 8px;
}

.btn-view,
.btn-edit,
.btn-delete {
  padding: 6px 14px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-view {
  background: #e6f7ff;
  color: #1890ff;
  border: 1px solid #91caff;
}

.btn-view:hover {
  background: #bae7ff;
}

.btn-edit {
  background: #fff7e6;
  color: #fa8c16;
  border: 1px solid #ffd591;
}

.btn-edit:hover {
  background: #ffe7ba;
}

.btn-delete {
  background: #fff1f0;
  color: #f5222d;
  border: 1px solid #ffa39e;
}

.btn-delete:hover {
  background: #ffccc7;
}

.empty-row {
  text-align: center;
  color: #999;
  padding: 40px !important;
}

/* ==================== 弹窗样式 ==================== */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeInOverlay 0.3s ease;
}

@keyframes fadeInOverlay {
  from { opacity: 0; }
  to { opacity: 1; }
}

.modal {
  background: white;
  border-radius: 16px;
  width: 500px;
  max-width: 90vw;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 12px 48px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #f0f0f0;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  color: #1a1a1a;
}

.modal-close {
  background: none;
  border: none;
  font-size: 24px;
  color: #999;
  cursor: pointer;
  padding: 0;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s;
}

.modal-close:hover {
  background: #f5f5f5;
  color: #333;
}

.modal-body {
  padding: 24px;
}

/* 表单样式 */
.user-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.form-group input,
.form-group select {
  padding: 10px 14px;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: all 0.3s;
}

.form-group input:focus,
.form-group select:focus {
  border-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 10px;
}

.btn-cancel,
.btn-submit {
  padding: 10px 24px;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-cancel {
  background: #f5f5f5;
  color: #666;
  border: 1px solid #d9d9d9;
}

.btn-cancel:hover {
  background: #e8e8e8;
}

.btn-submit {
  background: linear-gradient(135deg, #1890ff, #40a9ff);
  color: white;
  border: none;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3);
}

.btn-submit:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(24, 144, 255, 0.4);
}

/* 查看用户详情弹窗 */
.view-modal {
  width: 450px;
}

.user-detail-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.detail-avatar {
  margin-bottom: 10px;
}

.avatar-large {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #1890ff, #40a9ff);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: 600;
}

.detail-info {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px solid #f5f5f5;
}

.detail-label {
  font-size: 14px;
  color: #888;
  min-width: 80px;
}

.detail-value {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  justify-content: flex-end;
}

.btn-close-modal {
  padding: 10px 24px;
  background: #f5f5f5;
  color: #666;
  border: 1px solid #d9d9d9;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.btn-close-modal:hover {
  background: #e8e8e8;
}

/* 滚动条美化 */
.admin-content::-webkit-scrollbar {
  width: 8px;
}

.admin-content::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

.admin-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

.admin-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.modal::-webkit-scrollbar {
  width: 6px;
}

.modal::-webkit-scrollbar-track {
  background: transparent;
}

.modal::-webkit-scrollbar-thumb {
  background: #d9d9d9;
  border-radius: 3px;
}
</style>
