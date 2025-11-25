/**
 * 融合结果页面
 */
const app = getApp();

Page({
  data: {
    resultUrl: '',
    fullResultUrl: '',
    aiComment: '',
    aiScore: null,
  },

  onLoad(options) {
    const resultUrl = decodeURIComponent(options.resultUrl || '');
    const aiComment = decodeURIComponent(options.aiComment || '');
    const aiScore = options.aiScore ? parseFloat(options.aiScore) : null;
    
    this.setData({
      resultUrl,
      fullResultUrl: app.globalData.apiUrl + resultUrl,
      aiComment,
      aiScore,
    });
  },

  // 预览图片
  previewImage() {
    wx.previewImage({
      current: this.data.fullResultUrl,
      urls: [this.data.fullResultUrl],
    });
  },

  // 保存到相册
  async saveImage() {
    wx.showLoading({ title: '保存中...' });
    
    try {
      // 先下载图片
      const downloadRes = await new Promise((resolve, reject) => {
        wx.downloadFile({
          url: this.data.fullResultUrl,
          success: resolve,
          fail: reject,
        });
      });
      
      if (downloadRes.statusCode !== 200) {
        throw new Error('下载失败');
      }
      
      // 保存到相册
      await new Promise((resolve, reject) => {
        wx.saveImageToPhotosAlbum({
          filePath: downloadRes.tempFilePath,
          success: resolve,
          fail: (err) => {
            if (err.errMsg.includes('auth deny')) {
              wx.showModal({
                title: '提示',
                content: '请允许访问相册权限',
                success: (res) => {
                  if (res.confirm) {
                    wx.openSetting();
                  }
                }
              });
            }
            reject(err);
          },
        });
      });
      
      wx.showToast({ title: '已保存到相册', icon: 'success' });
      
    } catch (err) {
      wx.showToast({ title: '保存失败', icon: 'error' });
    } finally {
      wx.hideLoading();
    }
  },

  // 返回首页
  goBack() {
    wx.navigateBack();
  },

  // 分享
  onShareAppMessage() {
    return {
      title: '快来看看我和明星的融合效果！',
      path: '/pages/index/index',
      imageUrl: this.data.fullResultUrl,
    };
  },

  onShareTimeline() {
    return {
      title: 'MixFace - 与明星融合',
      imageUrl: this.data.fullResultUrl,
    };
  },
});
