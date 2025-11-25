/**
 * MixFace 首页 - 人脸融合
 */
const app = getApp();

Page({
  data: {
    apiUrl: '',
    userInfo: null,
    isVip: false,
    remainingUses: 3,
    
    presets: [],
    presetsLoading: true,
    selectedPreset: null,
    
    previewImage: null,
    tempFilePath: null,
    
    showAdvanced: false,
    alpha: 0.5,
    beautify: 1.0,
    
    loading: false,
    canGenerate: false,
  },

  onLoad() {
    this.setData({
      apiUrl: app.globalData.apiUrl,
      userInfo: app.globalData.userInfo,
      isVip: app.globalData.isVip,
    });
    
    this.loadPresets();
  },

  onShow() {
    // 刷新用户状态
    this.setData({
      userInfo: app.globalData.userInfo,
      isVip: app.globalData.isVip,
    });
  },

  onPullDownRefresh() {
    this.loadPresets();
    wx.stopPullDownRefresh();
  },

  // 加载明星预设
  async loadPresets() {
    this.setData({ presetsLoading: true });
    
    try {
      const presets = await app.request('/presets');
      this.setData({
        presets,
        selectedPreset: presets[0] || null,
        presetsLoading: false,
      });
      this.checkCanGenerate();
    } catch (err) {
      wx.showToast({ title: '加载失败', icon: 'error' });
      this.setData({ presetsLoading: false });
    }
  },

  // 选择明星
  selectPreset(e) {
    const preset = e.currentTarget.dataset.preset;
    this.setData({ selectedPreset: preset });
    this.checkCanGenerate();
  },

  // 选择图片
  chooseImage() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      camera: 'front',
      success: (res) => {
        const tempFilePath = res.tempFiles[0].tempFilePath;
        this.setData({
          previewImage: tempFilePath,
          tempFilePath: tempFilePath,
        });
        this.checkCanGenerate();
      }
    });
  },

  // 切换高级选项
  toggleAdvanced() {
    this.setData({ showAdvanced: !this.data.showAdvanced });
  },

  // 修改融合程度
  onAlphaChange(e) {
    this.setData({ alpha: e.detail.value / 100 });
  },

  // 修改美颜强度
  onBeautifyChange(e) {
    this.setData({ beautify: e.detail.value / 10 });
  },

  // 检查是否可以生成
  checkCanGenerate() {
    const canGenerate = this.data.selectedPreset && this.data.tempFilePath && !this.data.loading;
    this.setData({ canGenerate });
  },

  // 生成融合
  async generateMix() {
    if (!this.data.canGenerate) return;
    
    // 检查登录状态
    if (!this.data.userInfo) {
      wx.showModal({
        title: '提示',
        content: '登录后才能使用融合功能，是否登录？',
        success: (res) => {
          if (res.confirm) {
            this.doLogin();
          }
        }
      });
      return;
    }
    
    this.setData({ loading: true, canGenerate: false });
    
    try {
      const result = await app.uploadFile(this.data.tempFilePath, {
        preset_id: this.data.selectedPreset.id,
        alpha: this.data.alpha.toString(),
        beautify: this.data.beautify.toString(),
        with_ai_comment: 'true',
      });
      
      // 跳转到结果页
      wx.navigateTo({
        url: `/pages/result/result?resultUrl=${encodeURIComponent(result.result_url)}&aiComment=${encodeURIComponent(result.ai_comment || '')}&aiScore=${result.ai_score || ''}`
      });
      
      // 更新剩余次数
      if (result.remaining_uses !== undefined) {
        this.setData({ remainingUses: result.remaining_uses });
      }
      
    } catch (err) {
      wx.showToast({ title: err.message || '生成失败', icon: 'none' });
      
      if (err.message.includes('次数')) {
        wx.showModal({
          title: '次数用完',
          content: '今日免费次数已用完，开通VIP可享受更多次数',
          confirmText: '开通VIP',
          success: (res) => {
            if (res.confirm) {
              this.goToVip();
            }
          }
        });
      }
    } finally {
      this.setData({ loading: false });
      this.checkCanGenerate();
    }
  },

  // 微信登录
  async doLogin() {
    wx.showLoading({ title: '登录中...' });
    
    try {
      const result = await app.wxLogin();
      this.setData({
        userInfo: result.user,
        isVip: result.user.is_vip,
      });
      wx.showToast({ title: '登录成功', icon: 'success' });
    } catch (err) {
      wx.showToast({ title: '登录失败', icon: 'error' });
    } finally {
      wx.hideLoading();
    }
  },

  // 跳转会员页
  goToVip() {
    wx.navigateTo({ url: '/pages/vip/vip' });
  },
});
