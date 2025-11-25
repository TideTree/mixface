/**
 * 会员中心弹窗组件
 */
import { useState, useEffect } from 'react';
import { X, Crown, Check, Zap, Star, Gift, Sparkles } from 'lucide-react';
import { vipApi } from '../api';

export default function VIPModal({ isOpen, onClose, user, onSuccess }) {
  const [packages, setPackages] = useState([]);
  const [status, setStatus] = useState(null);
  const [selectedPackage, setSelectedPackage] = useState(null);
  const [loading, setLoading] = useState(true);
  const [purchasing, setPurchasing] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadData();
    }
  }, [isOpen]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [packagesData, statusData] = await Promise.all([
        vipApi.getPackages(),
        user ? vipApi.getStatus() : Promise.resolve(null),
      ]);
      setPackages(packagesData);
      setStatus(statusData);
      // 默认选中推荐套餐
      if (packagesData.length > 1) {
        setSelectedPackage(packagesData[1]); // 季卡通常性价比最高
      }
    } catch (err) {
      console.error('Failed to load VIP data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handlePurchase = async () => {
    if (!selectedPackage || !user) return;
    
    setPurchasing(true);
    try {
      const result = await vipApi.purchase(selectedPackage.type);
      // 显示支付信息
      alert(`订单已创建！\n订单号: ${result.order_no}\n金额: ¥${result.price}\n\n请使用微信扫码支付（示例）`);
      // 实际项目中应该显示二维码或跳转支付页面
      onSuccess && onSuccess(result);
    } catch (err) {
      alert(err.message);
    } finally {
      setPurchasing(false);
    }
  };

  const handleUsePoints = async () => {
    if (!user) return;
    
    const days = prompt('请输入要兑换的天数（每天需要 20 积分）:', '7');
    if (!days) return;
    
    try {
      const result = await vipApi.usePoints(parseInt(days));
      alert(result.message);
      onSuccess && onSuccess(result);
      loadData();
    } catch (err) {
      alert(err.message);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in overflow-y-auto">
      <div className="bg-white rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden animate-slide-up my-8">
        {/* 头部 */}
        <div className="bg-gradient-to-r from-amber-400 via-orange-500 to-rose-500 p-6 text-white relative">
          <button
            onClick={onClose}
            className="absolute right-4 top-4 p-1 rounded-full hover:bg-white/20 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-3">
            <div className="bg-white/20 p-3 rounded-xl">
              <Crown className="w-8 h-8" />
            </div>
            <div>
              <h2 className="text-2xl font-bold">会员中心</h2>
              <p className="text-white/80 text-sm">
                {status?.is_vip 
                  ? `${status.vip_level_name} · 剩余 ${status.days_remaining} 天`
                  : '开通会员，享受更多特权'}
              </p>
            </div>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* 当前权益 */}
          {status?.is_vip && (
            <div className="bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200 rounded-2xl p-4">
              <h3 className="font-semibold text-amber-800 mb-2 flex items-center gap-2">
                <Star className="w-5 h-5 fill-amber-400 text-amber-400" />
                当前权益
              </h3>
              <div className="grid grid-cols-2 gap-2 text-sm text-amber-700">
                {status.benefits.map((benefit, index) => (
                  <div key={index} className="flex items-center gap-1">
                    <Check className="w-4 h-4 text-amber-500" />
                    {benefit}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* 套餐选择 */}
          <div>
            <h3 className="font-semibold text-gray-800 mb-3">选择套餐</h3>
            {loading ? (
              <div className="grid grid-cols-3 gap-4">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="h-48 bg-gray-100 rounded-2xl animate-pulse" />
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                {packages.map((pkg) => {
                  const isSelected = selectedPackage?.type === pkg.type;
                  const isRecommended = pkg.type === 2;
                  
                  return (
                    <button
                      key={pkg.type}
                      onClick={() => setSelectedPackage(pkg)}
                      className={`relative text-left p-4 rounded-2xl border-2 transition-all ${
                        isSelected
                          ? 'border-amber-500 bg-amber-50 shadow-lg scale-[1.02]'
                          : 'border-gray-200 hover:border-amber-300'
                      }`}
                    >
                      {isRecommended && (
                        <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-0.5 bg-gradient-to-r from-amber-500 to-orange-500 text-white text-xs font-bold rounded-full">
                          推荐
                        </div>
                      )}
                      <div className="text-center mb-3">
                        <div className="text-gray-800 font-bold">{pkg.name}</div>
                        <div className="text-xs text-gray-400 line-through">
                          ¥{pkg.original_price}
                        </div>
                        <div className="text-2xl font-black text-amber-600">
                          ¥{pkg.price}
                        </div>
                        <div className="text-xs text-gray-500">
                          约 ¥{(pkg.price / pkg.days).toFixed(2)}/天
                        </div>
                      </div>
                      <div className="space-y-1 text-xs text-gray-600">
                        {pkg.features.slice(0, 4).map((feature, index) => (
                          <div key={index} className="flex items-center gap-1">
                            <Check className="w-3 h-3 text-green-500 flex-shrink-0" />
                            <span className="truncate">{feature}</span>
                          </div>
                        ))}
                        {pkg.features.length > 4 && (
                          <div className="text-amber-600">+{pkg.features.length - 4} 项更多特权</div>
                        )}
                      </div>
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          {/* 购买按钮 */}
          {user ? (
            <div className="space-y-3">
              <button
                onClick={handlePurchase}
                disabled={!selectedPackage || purchasing}
                className="w-full py-4 rounded-2xl bg-gradient-to-r from-amber-500 to-orange-500 text-white font-bold text-lg hover:shadow-xl hover:-translate-y-0.5 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {purchasing ? (
                  <>
                    <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    处理中...
                  </>
                ) : (
                  <>
                    <Zap className="w-5 h-5" />
                    立即开通 ¥{selectedPackage?.price || '---'}
                  </>
                )}
              </button>
              
              {/* 积分兑换 */}
              <div className="text-center">
                <button
                  onClick={handleUsePoints}
                  className="text-sm text-amber-600 hover:underline flex items-center justify-center gap-1 mx-auto"
                >
                  <Gift className="w-4 h-4" />
                  使用积分兑换（当前 {user.points} 积分）
                </button>
              </div>
            </div>
          ) : (
            <div className="text-center py-4 text-gray-500">
              请先登录后开通会员
            </div>
          )}

          {/* VIP 特权说明 */}
          <div className="bg-gray-50 rounded-2xl p-4">
            <h4 className="font-semibold text-gray-700 mb-3 flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-amber-500" />
              VIP 专属特权
            </h4>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div className="flex items-start gap-2">
                <div className="w-8 h-8 bg-amber-100 rounded-lg flex items-center justify-center flex-shrink-0">
                  🎨
                </div>
                <div>
                  <div className="font-medium text-gray-800">AI 风格迁移</div>
                  <div className="text-gray-500 text-xs">8种艺术风格任选</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-8 h-8 bg-amber-100 rounded-lg flex items-center justify-center flex-shrink-0">
                  ✨
                </div>
                <div>
                  <div className="font-medium text-gray-800">无限次使用</div>
                  <div className="text-gray-500 text-xs">每日最高100次</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-8 h-8 bg-amber-100 rounded-lg flex items-center justify-center flex-shrink-0">
                  🤖
                </div>
                <div>
                  <div className="font-medium text-gray-800">AI 智能评语</div>
                  <div className="text-gray-500 text-xs">个性化分析点评</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <div className="w-8 h-8 bg-amber-100 rounded-lg flex items-center justify-center flex-shrink-0">
                  📥
                </div>
                <div>
                  <div className="font-medium text-gray-800">无水印下载</div>
                  <div className="text-gray-500 text-xs">高清原图导出</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
