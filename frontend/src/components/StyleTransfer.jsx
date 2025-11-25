/**
 * AI 风格迁移组件
 */
import { useState, useEffect } from 'react';
import { Palette, Lock, Sparkles, Download, RefreshCw } from 'lucide-react';
import { aiApi } from '../api';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function StyleTransfer({ imageUrl, file, user, onUpgrade }) {
  const [styles, setStyles] = useState([]);
  const [selectedStyle, setSelectedStyle] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingStyles, setLoadingStyles] = useState(true);
  const [result, setResult] = useState(null);

  useEffect(() => {
    loadStyles();
  }, [user]);

  const loadStyles = async () => {
    setLoadingStyles(true);
    try {
      const data = await aiApi.getStyles();
      setStyles(data.styles || []);
    } catch (err) {
      console.error('Failed to load styles:', err);
    } finally {
      setLoadingStyles(false);
    }
  };

  const handleTransfer = async () => {
    if (!selectedStyle || !file) return;
    
    // 检查是否是 VIP 专属
    const style = styles.find(s => s.id === selectedStyle);
    if (style?.vip_only && !user?.is_vip) {
      onUpgrade?.();
      return;
    }
    
    setLoading(true);
    setResult(null);
    
    try {
      const data = await aiApi.styleTransfer(file, selectedStyle);
      setResult(data);
    } catch (err) {
      if (err.message.includes('VIP')) {
        onUpgrade?.();
      } else {
        alert(err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  if (!imageUrl && !file) {
    return (
      <div className="bg-gray-50 rounded-2xl p-6 text-center text-gray-400">
        <Palette className="w-12 h-12 mx-auto mb-3 text-gray-300" />
        <p>请先上传照片后使用风格迁移功能</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h3 className="font-semibold text-gray-800 flex items-center gap-2">
        <Palette className="w-5 h-5 text-fuchsia-500" />
        AI 风格迁移
        <span className="text-xs bg-gradient-to-r from-fuchsia-500 to-purple-500 text-white px-2 py-0.5 rounded-full">
          AI
        </span>
      </h3>

      {/* 风格选择 */}
      <div className="grid grid-cols-4 gap-2">
        {loadingStyles ? (
          Array(8).fill(0).map((_, i) => (
            <div key={i} className="aspect-square rounded-xl bg-gray-100 animate-pulse" />
          ))
        ) : (
          styles.map((style) => {
            const isLocked = style.vip_only && !user?.is_vip;
            const isSelected = selectedStyle === style.id;
            
            return (
              <button
                key={style.id}
                onClick={() => !isLocked && setSelectedStyle(style.id)}
                className={`relative aspect-square rounded-xl border-2 transition-all flex flex-col items-center justify-center text-xs gap-1 ${
                  isSelected
                    ? 'border-fuchsia-500 bg-fuchsia-50 shadow-lg'
                    : isLocked
                    ? 'border-gray-200 bg-gray-100 opacity-60'
                    : 'border-gray-200 hover:border-fuchsia-300'
                }`}
              >
                <span className="text-2xl">{style.icon}</span>
                <span className={isSelected ? 'text-fuchsia-600 font-medium' : 'text-gray-600'}>
                  {style.name}
                </span>
                {isLocked && (
                  <div className="absolute inset-0 flex items-center justify-center bg-black/10 rounded-xl">
                    <Lock className="w-4 h-4 text-gray-500" />
                  </div>
                )}
              </button>
            );
          })
        )}
      </div>

      {/* 转换按钮 */}
      <button
        onClick={handleTransfer}
        disabled={!selectedStyle || loading}
        className="w-full py-3 rounded-xl bg-gradient-to-r from-fuchsia-500 to-purple-500 text-white font-medium hover:shadow-lg hover:-translate-y-0.5 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
      >
        {loading ? (
          <>
            <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            AI 处理中...
          </>
        ) : (
          <>
            <Sparkles className="w-5 h-5" />
            应用风格
          </>
        )}
      </button>

      {/* 结果展示 */}
      {result && (
        <div className="space-y-3 animate-fade-in">
          <div className="relative rounded-2xl overflow-hidden shadow-lg border-2 border-fuchsia-100">
            <img
              src={`${API_URL}${result.result_url}`}
              alt="风格迁移结果"
              className="w-full"
            />
          </div>
          <div className="flex gap-2">
            <a
              href={`${API_URL}${result.result_url}`}
              download={`style_${result.style_applied}.jpg`}
              className="flex-1 flex items-center justify-center gap-2 py-2 rounded-xl bg-white border border-gray-200 text-gray-700 text-sm hover:bg-gray-50"
            >
              <Download className="w-4 h-4" />
              下载
            </a>
            <button
              onClick={() => setResult(null)}
              className="flex-1 flex items-center justify-center gap-2 py-2 rounded-xl bg-fuchsia-50 border border-fuchsia-200 text-fuchsia-700 text-sm hover:bg-fuchsia-100"
            >
              <RefreshCw className="w-4 h-4" />
              重试
            </button>
          </div>
        </div>
      )}

      {/* VIP 提示 */}
      {!user?.is_vip && (
        <div className="bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-200 rounded-xl p-3 text-center text-sm">
          <span className="text-amber-700">
            🔓 开通 VIP 解锁全部 8 种风格
          </span>
          <button
            onClick={onUpgrade}
            className="ml-2 text-amber-600 font-medium hover:underline"
          >
            立即开通
          </button>
        </div>
      )}
    </div>
  );
}
