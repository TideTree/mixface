/**
 * 签到弹窗组件
 */
import { useState, useEffect } from 'react';
import { X, Calendar, Gift, Flame, Star, Check } from 'lucide-react';
import { checkinApi } from '../api';

// 签到奖励配置
const REWARDS = [
  { day: 1, points: 10 },
  { day: 2, points: 10 },
  { day: 3, points: 15, bonus: true },
  { day: 4, points: 10 },
  { day: 5, points: 10 },
  { day: 6, points: 10 },
  { day: 7, points: 25, bonus: true },
];

export default function CheckInModal({ isOpen, onClose, onSuccess }) {
  const [loading, setLoading] = useState(false);
  const [checking, setChecking] = useState(false);
  const [status, setStatus] = useState(null);
  const [result, setResult] = useState(null);

  useEffect(() => {
    if (isOpen) {
      loadStatus();
    }
  }, [isOpen]);

  const loadStatus = async () => {
    setLoading(true);
    try {
      const data = await checkinApi.getStatus();
      setStatus(data);
    } catch (err) {
      console.error('Failed to load checkin status:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleCheckin = async () => {
    setChecking(true);
    try {
      const data = await checkinApi.checkin();
      setResult(data);
      // 重新加载状态
      await loadStatus();
      if (onSuccess) {
        onSuccess(data);
      }
    } catch (err) {
      alert(err.message);
    } finally {
      setChecking(false);
    }
  };

  if (!isOpen) return null;

  const today = new Date().getDate();
  const consecutiveDays = status?.consecutive_days || 0;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white rounded-3xl shadow-2xl w-full max-w-md overflow-hidden animate-slide-up">
        {/* 头部 */}
        <div className="bg-gradient-to-r from-amber-500 to-orange-500 p-6 text-white relative">
          <button
            onClick={onClose}
            className="absolute right-4 top-4 p-1 rounded-full hover:bg-white/20 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-3">
            <div className="bg-white/20 p-2 rounded-xl">
              <Calendar className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-xl font-bold">每日签到</h2>
              <p className="text-white/80 text-sm flex items-center gap-1">
                <Flame className="w-4 h-4" />
                已连续签到 {consecutiveDays} 天
              </p>
            </div>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* 签到成功提示 */}
          {result && (
            <div className="bg-gradient-to-r from-green-50 to-emerald-50 border border-green-200 rounded-2xl p-4 text-center animate-bounce-in">
              <div className="w-12 h-12 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-2">
                <Check className="w-6 h-6 text-white" />
              </div>
              <p className="text-green-700 font-semibold">{result.message}</p>
              <p className="text-green-600 text-sm mt-1">
                当前积分: {result.total_points}
              </p>
            </div>
          )}

          {/* 7天签到日历 */}
          <div>
            <h3 className="text-sm font-semibold text-gray-600 mb-3">本周签到</h3>
            <div className="grid grid-cols-7 gap-2">
              {REWARDS.map((item, index) => {
                const isChecked = index < consecutiveDays;
                const isToday = index === consecutiveDays && !status?.today_checked;
                const isPast = index < consecutiveDays;
                
                return (
                  <div
                    key={item.day}
                    className={`relative aspect-square rounded-xl flex flex-col items-center justify-center text-xs transition-all ${
                      isChecked
                        ? 'bg-gradient-to-br from-amber-400 to-orange-500 text-white shadow-lg'
                        : isToday
                        ? 'bg-amber-50 border-2 border-amber-400 border-dashed'
                        : 'bg-gray-50 text-gray-400'
                    }`}
                  >
                    {isChecked && (
                      <Check className="w-4 h-4 mb-0.5" />
                    )}
                    {!isChecked && (
                      <span className="text-[10px]">第{item.day}天</span>
                    )}
                    <span className={`font-bold ${isChecked ? '' : 'text-amber-600'}`}>
                      +{item.points}
                    </span>
                    {item.bonus && (
                      <Star className="absolute -top-1 -right-1 w-4 h-4 text-amber-400 fill-amber-400" />
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* 签到按钮 */}
          {!status?.today_checked && !result && (
            <button
              onClick={handleCheckin}
              disabled={checking || loading}
              className="w-full py-4 rounded-2xl bg-gradient-to-r from-amber-500 to-orange-500 text-white font-bold text-lg hover:shadow-xl hover:-translate-y-0.5 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
            >
              {checking ? (
                <>
                  <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  签到中...
                </>
              ) : (
                <>
                  <Gift className="w-5 h-5" />
                  立即签到
                </>
              )}
            </button>
          )}

          {status?.today_checked && !result && (
            <div className="text-center py-4">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <Check className="w-8 h-8 text-green-600" />
              </div>
              <p className="text-gray-600 font-medium">今日已签到</p>
              <p className="text-gray-400 text-sm">明天继续加油哦~</p>
            </div>
          )}

          {/* 签到规则 */}
          <div className="bg-gray-50 rounded-xl p-4 text-xs text-gray-500 space-y-1">
            <p>📌 每日签到可获得 10 积分</p>
            <p>🔥 连续签到 3/7/14/30 天有额外奖励</p>
            <p>💎 积分可兑换会员天数 (20积分/天)</p>
          </div>
        </div>
      </div>
    </div>
  );
}
