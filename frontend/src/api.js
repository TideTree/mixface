/**
 * API 服务层
 * 统一管理所有后端 API 调用
 */

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// 存储 token
const TOKEN_KEY = 'mixface_token';
const USER_KEY = 'mixface_user';

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) => localStorage.setItem(TOKEN_KEY, token);
export const removeToken = () => localStorage.removeItem(TOKEN_KEY);

export const getUser = () => {
  const user = localStorage.getItem(USER_KEY);
  return user ? JSON.parse(user) : null;
};
export const setUser = (user) => localStorage.setItem(USER_KEY, JSON.stringify(user));
export const removeUser = () => localStorage.removeItem(USER_KEY);

// 通用请求方法
async function request(endpoint, options = {}) {
  const token = getToken();
  const headers = {
    ...options.headers,
  };
  
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }
  
  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  });
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: '请求失败' }));
    throw new Error(error.detail || '请求失败');
  }
  
  return response.json();
}

// ========== 用户相关 API ==========
export const userApi = {
  // 注册
  register: async (username, email, password) => {
    const data = await request('/api/user/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password }),
    });
    setToken(data.access_token);
    setUser(data.user);
    return data;
  },
  
  // 登录
  login: async (email, password) => {
    const data = await request('/api/user/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setToken(data.access_token);
    setUser(data.user);
    return data;
  },
  
  // 登出
  logout: () => {
    removeToken();
    removeUser();
  },
  
  // 获取个人信息
  getProfile: () => request('/api/user/profile'),
  
  // 更新个人信息
  updateProfile: (updates) => request('/api/user/profile', {
    method: 'PUT',
    body: JSON.stringify(updates),
  }),
  
  // 获取统计数据
  getStats: () => request('/api/user/stats'),
};

// ========== 签到相关 API ==========
export const checkinApi = {
  // 签到
  checkin: () => request('/api/checkin/', { method: 'POST' }),
  
  // 获取签到状态
  getStatus: () => request('/api/checkin/status'),
  
  // 获取签到历史
  getHistory: (limit = 30) => request(`/api/checkin/history?limit=${limit}`),
  
  // 获取签到日历
  getCalendar: (year, month) => request(`/api/checkin/calendar?year=${year}&month=${month}`),
};

// ========== 会员相关 API ==========
export const vipApi = {
  // 获取会员套餐
  getPackages: () => request('/api/vip/packages'),
  
  // 获取会员状态
  getStatus: () => request('/api/vip/status'),
  
  // 购买会员
  purchase: (vipType, payMethod = 'wechat') => request('/api/vip/purchase', {
    method: 'POST',
    body: JSON.stringify({ vip_type: vipType, pay_method: payMethod }),
  }),
  
  // 积分兑换会员
  usePoints: (days = 7) => request(`/api/vip/use-points?days=${days}`, {
    method: 'POST',
  }),
};

// ========== AI 功能 API ==========
export const aiApi = {
  // 获取可用风格
  getStyles: () => request('/api/ai/styles'),
  
  // 分析图像
  analyze: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return request('/api/ai/analyze', {
      method: 'POST',
      body: formData,
    });
  },
  
  // 风格迁移
  styleTransfer: async (file, style) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('style', style);
    return request('/api/ai/style-transfer', {
      method: 'POST',
      body: formData,
    });
  },
};

// ========== 融合相关 API ==========
export const mixApi = {
  // 获取预设列表
  getPresets: () => request('/presets'),
  
  // 执行融合
  mix: async (file, presetId, options = {}) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('preset_id', presetId);
    formData.append('alpha', options.alpha || 0.5);
    formData.append('beautify', options.beautify || 1.0);
    formData.append('with_ai_comment', options.withAiComment || false);
    
    return request('/mix', {
      method: 'POST',
      body: formData,
    });
  },
  
  // 获取历史记录
  getRecords: (limit = 20, offset = 0) => 
    request(`/api/records?limit=${limit}&offset=${offset}`),
  
  // 获取排行榜
  getLeaderboard: (limit = 20) => request(`/api/leaderboard?limit=${limit}`),
  
  // 获取全局统计
  getStats: () => request('/api/stats'),
};

export default {
  user: userApi,
  checkin: checkinApi,
  vip: vipApi,
  ai: aiApi,
  mix: mixApi,
};
