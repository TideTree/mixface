/**
 * VIP 会员页面
 */
const app = getApp();

Page({
  data: {
    userInfo: null,
    isVip: false,
    vipLevelName: '',
    daysRemaining: 0,
    
    packages: [],
    selectedPackage: null,
  },

  onLoad() {
    this.setData({
      userInfo: app.globalData.userInfo,
      isVip: app.globalData.isVip,
    });
    
    this.loadPackages();
    this.loadVipStatus();
  },

  // 加载套餐
  async loadPackages() {
    try {
      const packages = await app.request('/api/vip/packages');
      this.setData({
        packages,
        selectedPackage: packages[1] || packages[0], // 默认选中推荐套餐
      });
    } catch (err) {
      console.error('加载套餐失败', err);
    }
  },

  // 加载会员状态
  async loadVipStatus() {
    if (!this.data.userInfo) return;
    
    try {
      const status = await app.request('/api/vip/status');
      this.setData({
        isVip: status.is_vip,
        vipLevelName: status.vip_level_name,
        daysRemaining: status.days_remaining,
      });
    } catch (err) {
      console.error('加载会员状态失败', err);
    }
  },

  // 选择套餐
  selectPackage(e) {
    const pkg = e.currentTarget.dataset.package;
    this.setData({ selectedPackage: pkg });
  },

  // 购买会员
  async doPurchase() {
    if (!this.data.userInfo) {
      wx.showModal({
        title: '提示',
        content: '请先登录后再购买',
        showCancel: false,
      });
      return;
    }
    
    wx.showLoading({ title: '创建订单...' });
    
    try {
      const result = await app.request('/api/vip/purchase', {
        method: 'POST',
        data: {
          vip_type: this.data.selectedPackage.type,
          pay_method: 'wechat',
        },
      });
      
      wx.hideLoading();
      
      // TODO: 调起微信支付
      // 这里需要接入真实的微信支付
      wx.showModal({
        title: '订单已创建',
        content: `订单号: ${result.order_no}\n金额: ¥${result.price}\n\n请使用微信支付完成付款`,
        showCancel: false,
        success: () => {
          // 模拟支付成功
          this.simulatePaySuccess(result.order_no);
        }
      });
      
    } catch (err) {
      wx.hideLoading();
      wx.showToast({ title: err.message || '创建订单失败', icon: 'none' });
    }
  },

  // 模拟支付成功（开发测试用）
  async simulatePaySuccess(orderNo) {
    try {
      await app.request(`/api/vip/callback?order_no=${orderNo}&pay_status=paid`, {
        method: 'POST',
      });
      
      wx.showToast({ title: '开通成功', icon: 'success' });
      
      // 刷新状态
      this.loadVipStatus();
      
      // 更新全局状态
      app.globalData.isVip = true;
      
    } catch (err) {
      console.error('支付回调失败', err);
    }
  },

  // 积分兑换
  async usePointsExchange() {
    if (!this.data.userInfo) {
      wx.showToast({ title: '请先登录', icon: 'none' });
      return;
    }
    
    const points = this.data.userInfo.points || 0;
    const maxDays = Math.floor(points / 20);
    
    if (maxDays < 1) {
      wx.showToast({ title: '积分不足，至少需要 20 积分', icon: 'none' });
      return;
    }
    
    wx.showModal({
      title: '积分兑换',
      content: `当前积分: ${points}\n最多可兑换 ${maxDays} 天会员\n\n确定兑换 7 天会员吗？（需 140 积分）`,
      success: async (res) => {
        if (res.confirm) {
          try {
            const result = await app.request('/api/vip/use-points?days=7', {
              method: 'POST',
            });
            
            wx.showToast({ title: result.message, icon: 'success' });
            
            // 更新用户积分
            this.setData({
              'userInfo.points': result.remaining_points,
            });
            app.globalData.userInfo.points = result.remaining_points;
            
            // 刷新会员状态
            this.loadVipStatus();
            
          } catch (err) {
            wx.showToast({ title: err.message || '兑换失败', icon: 'none' });
          }
        }
      }
    });
  },
});
