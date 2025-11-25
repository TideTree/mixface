/**
 * 用户菜单组件
 */
import { useState, useRef, useEffect } from 'react';
import { 
  User, Crown, Calendar, LogOut, Settings, 
  ChevronDown, Sparkles, Gift, History
} from 'lucide-react';
import { userApi } from '../api';

export default function UserMenu({ 
  user, 
  onLogin, 
  onLogout, 
  onOpenCheckIn, 
  onOpenVIP,
  onOpenHistory 
}) {
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  if (!user) {
    return (
      <button
        onClick={onLogin}
        className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-indigo-600 to-fuchsia-600 text-white font-medium hover:shadow-lg hover:-translate-y-0.5 transition-all"
      >
        <User className="w-4 h-4" />
        登录
      </button>
    );
  }

  return (
    <div className="relative" ref={menuRef}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-2 rounded-xl bg-white/80 border border-gray-200 hover:bg-white hover:shadow-md transition-all"
      >
        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-fuchsia-500 flex items-center justify-center text-white text-sm font-bold">
          {user.username[0].toUpperCase()}
        </div>
        <div className="text-left hidden sm:block">
          <div className="text-sm font-medium text-gray-800 flex items-center gap-1">
            {user.username}
            {user.is_vip && (
              <Crown className="w-4 h-4 text-amber-500" />
            )}
          </div>
          <div className="text-xs text-gray-500 flex items-center gap-1">
            <Sparkles className="w-3 h-3" />
            {user.points} 积分
          </div>
        </div>
        <ChevronDown className={`w-4 h-4 text-gray-400 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {isOpen && (
        <div className="absolute right-0 top-full mt-2 w-56 bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden animate-slide-down z-50">
          {/* 用户信息 */}
          <div className="p-4 bg-gradient-to-r from-indigo-50 to-fuchsia-50 border-b">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-full bg-gradient-to-br from-indigo-500 to-fuchsia-500 flex items-center justify-center text-white text-lg font-bold">
                {user.username[0].toUpperCase()}
              </div>
              <div>
                <div className="font-semibold text-gray-800">{user.username}</div>
                {user.is_vip ? (
                  <div className="flex items-center gap-1 text-amber-600 text-xs">
                    <Crown className="w-3 h-3" />
                    VIP 会员
                  </div>
                ) : (
                  <div className="text-gray-500 text-xs">普通用户</div>
                )}
              </div>
            </div>
            <div className="flex items-center justify-between mt-3 text-xs">
              <div className="text-gray-600">
                <span className="text-indigo-600 font-bold">{user.points}</span> 积分
              </div>
              <div className="text-gray-600">
                已使用 <span className="text-indigo-600 font-bold">{user.total_mix_count || 0}</span> 次
              </div>
            </div>
          </div>

          {/* 菜单项 */}
          <div className="py-2">
            <button
              onClick={() => { setIsOpen(false); onOpenCheckIn?.(); }}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <Calendar className="w-5 h-5 text-amber-500" />
              每日签到
              <Gift className="w-4 h-4 text-amber-400 ml-auto" />
            </button>
            
            <button
              onClick={() => { setIsOpen(false); onOpenVIP?.(); }}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <Crown className="w-5 h-5 text-amber-500" />
              会员中心
            </button>
            
            <button
              onClick={() => { setIsOpen(false); onOpenHistory?.(); }}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-gray-700 hover:bg-gray-50 transition-colors"
            >
              <History className="w-5 h-5 text-indigo-500" />
              历史记录
            </button>

            <div className="border-t border-gray-100 my-2" />

            <button
              onClick={() => { setIsOpen(false); onLogout?.(); }}
              className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-red-600 hover:bg-red-50 transition-colors"
            >
              <LogOut className="w-5 h-5" />
              退出登录
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
