/**
 * MixFace 微信小程序 - 主应用
 */
App({
  globalData: {
    userInfo: null,
    token: null,
    isVip: false,
    apiUrl: 'https://your-api-domain.com', // TODO: 替换为实际后端地址
  },

  onLaunch() {
    // 检查登录状态
    this.checkLoginStatus();
    
    // 获取系统信息
    const systemInfo = wx.getSystemInfoSync();
    this.globalData.systemInfo = systemInfo;
    this.globalData.statusBarHeight = systemInfo.statusBarHeight;
    this.globalData.isIphoneX = systemInfo.model.includes('iPhone X') || 
                                systemInfo.model.includes('iPhone 1') ||
                                systemInfo.safeArea?.bottom < systemInfo.screenHeight;
  },

  // 检查登录状态
  checkLoginStatus() {
    const token = wx.getStorageSync('token');
    const userInfo = wx.getStorageSync('userInfo');
    
    if (token && userInfo) {
      this.globalData.token = token;
      this.globalData.userInfo = userInfo;
      this.globalData.isVip = userInfo.is_vip || false;
    }
  },

  // 微信登录
  async wxLogin() {
    return new Promise((resolve, reject) => {
      wx.login({
        success: async (res) => {
          if (res.code) {
            try {
              const result = await this.request('/api/wechat/login', {
                method: 'POST',
                data: { code: res.code }
              });
              
              this.globalData.token = result.access_token;
              this.globalData.userInfo = result.user;
              this.globalData.isVip = result.user.is_vip;
              
              wx.setStorageSync('token', result.access_token);
              wx.setStorageSync('userInfo', result.user);
              
              resolve(result);
            } catch (err) {
              reject(err);
            }
          } else {
            reject(new Error('登录失败'));
          }
        },
        fail: reject
      });
    });
  },

  // 退出登录
  logout() {
    this.globalData.token = null;
    this.globalData.userInfo = null;
    this.globalData.isVip = false;
    wx.removeStorageSync('token');
    wx.removeStorageSync('userInfo');
  },

  // 封装请求
  request(url, options = {}) {
    return new Promise((resolve, reject) => {
      const token = this.globalData.token;
      
      wx.request({
        url: this.globalData.apiUrl + url,
        method: options.method || 'GET',
        data: options.data,
        header: {
          'Content-Type': options.contentType || 'application/json',
          'Authorization': token ? `Bearer ${token}` : ''
        },
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(res.data);
          } else if (res.statusCode === 401) {
            // Token 过期，重新登录
            this.logout();
            reject(new Error('请重新登录'));
          } else {
            reject(new Error(res.data?.detail || '请求失败'));
          }
        },
        fail: (err) => {
          reject(new Error('网络错误'));
        }
      });
    });
  },

  // 上传文件
  uploadFile(filePath, formData = {}) {
    return new Promise((resolve, reject) => {
      const token = this.globalData.token;
      
      wx.uploadFile({
        url: this.globalData.apiUrl + '/mix',
        filePath: filePath,
        name: 'file',
        formData: formData,
        header: {
          'Authorization': token ? `Bearer ${token}` : ''
        },
        success: (res) => {
          if (res.statusCode === 200) {
            resolve(JSON.parse(res.data));
          } else {
            const data = JSON.parse(res.data);
            reject(new Error(data?.detail || '上传失败'));
          }
        },
        fail: (err) => {
          reject(new Error('上传失败'));
        }
      });
    });
  }
});
