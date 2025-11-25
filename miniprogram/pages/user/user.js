/**
 * 用户中心页面
 */
const app = getApp();

Page({
  data: {
    userInfo: null,
    todayChecked: false,
    consecutiveDays: 0,
    weekDays: [
      { day: 1, points: 10, checked: false },
      { day: 2, points: 10, checked: false },
      { day: 3, points: 15, checked: false },
      { day: 4, points: 10, checked: false },
      { day: 5, points: 10, checked: false },
      { day: 6, points: 10, checked: false },
      { day: 7, points: 25, checked: false },
    ],
  },

  onLoad() {
    this.refreshData();
  },

  onShow() {
    this.refreshData();
  },

  refreshData() {
    this.setData({
      userInfo: app.globalData.userInfo,
    });
    
    if (app.globalData.userInfo) {
      this.loadCheckinStatus();
    }
  },

  // 加载签到状态
  async loadCheckinStatus() {
    try {
      const status = await app.request('/api/checkin/status');
      
      // 更新周签到状态
      const weekDays = this.data.weekDays.map((item, index) => ({
        ...item,
        checked: index < status.consecutive_days,
        isToday: index === status.consecutive_days && !status.today_checked,
      }));
      
      this.setData({
        todayChecked: status.today_checked,
        consecutiveDays: status.consecutive_days,
        weekDays,
      });
    } catch (err) {
      console.error('加载签到状态失败', err);
    }
  },

  // 执行签到
  async doCheckin() {
    if (this.data.todayChecked) return;
    
    wx.showLoading({ title: '签到中...' });
    
    try {
      const result = await app.request('/api/checkin/', { method: 'POST' });
      
      wx.showToast({
        title: `+${result.points_earned} 积分`,
        icon: 'success',
      });
      
      // 刷新状态
      this.loadCheckinStatus();
      
      // 更新用户积分
      if (this.data.userInfo) {
        this.setData({
          'userInfo.points': result.total_points,
        });
        app.globalData.userInfo.points = result.total_points;
      }
      
    } catch (err) {
      wx.showToast({ title: err.message || '签到失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  // 微信登录
  async doLogin() {
    wx.showLoading({ title: '登录中...' });
    
    try {
      const result = await app.wxLogin();
      this.setData({ userInfo: result.user });
      this.loadCheckinStatus();
      wx.showToast({ title: '登录成功', icon: 'success' });
    } catch (err) {
      wx.showToast({ title: '登录失败', icon: 'error' });
    } finally {
      wx.hideLoading();
    }
  },

  // 退出登录
  doLogout() {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          app.logout();
          this.setData({ userInfo: null });
          wx.showToast({ title: '已退出', icon: 'success' });
        }
      }
    });
  },

  // 跳转会员页
  goToVip() {
    if (!this.data.userInfo) {
      this.doLogin();
      return;
    }
    wx.navigateTo({ url: '/pages/vip/vip' });
  },

  // 跳转历史记录
  goToHistory() {
    if (!this.data.userInfo) {
      this.doLogin();
      return;
    }
    wx.showToast({ title: '功能开发中', icon: 'none' });
  },

  // 分享
  shareApp() {
    // 触发分享
  },

  onShareAppMessage() {
    return {
      title: 'MixFace - 与明星融合，发现不一样的自己',
      path: '/pages/index/index',
    };
  },

  // 联系客服
  contactService() {
    wx.showToast({ title: '请在小程序内反馈', icon: 'none' });
  },

  // 关于我们
  showAbout() {
    wx.showModal({
      title: '关于 MixFace',
      content: 'MixFace 是一款有趣的人脸融合小程序，让你和明星合成独一无二的照片。\n\n版本：1.0.0',
      showCancel: false,
    });
  },
});
