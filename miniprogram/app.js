App({
  globalData: {
    build: '20261210-1234'
  },
  onLaunch() {
    // 兼容基础库老版本
    if (!wx.getStorageSync) return;
  }
});
