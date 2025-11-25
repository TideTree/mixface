/**
 * 历史记录弹窗组件
 */
import { useState, useEffect } from 'react';
import { X, History, Download, Trash2, Star, MessageCircle } from 'lucide-react';
import { mixApi } from '../api';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function HistoryModal({ isOpen, onClose, user }) {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [hasMore, setHasMore] = useState(false);
  const [offset, setOffset] = useState(0);

  useEffect(() => {
    if (isOpen && user) {
      loadRecords(0);
    }
  }, [isOpen, user]);

  const loadRecords = async (newOffset = 0) => {
    setLoading(true);
    try {
      const data = await mixApi.getRecords(20, newOffset);
      if (newOffset === 0) {
        setRecords(data.records);
      } else {
        setRecords(prev => [...prev, ...data.records]);
      }
      setHasMore(data.has_more);
      setOffset(newOffset);
    } catch (err) {
      console.error('Failed to load records:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadMore = () => {
    loadRecords(offset + 20);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white rounded-3xl shadow-2xl w-full max-w-2xl max-h-[80vh] overflow-hidden animate-slide-up flex flex-col">
        {/* 头部 */}
        <div className="bg-gradient-to-r from-indigo-600 to-fuchsia-600 p-6 text-white flex-shrink-0">
          <button
            onClick={onClose}
            className="absolute right-4 top-4 p-1 rounded-full hover:bg-white/20 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
          <div className="flex items-center gap-3">
            <div className="bg-white/20 p-2 rounded-xl">
              <History className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-xl font-bold">我的作品</h2>
              <p className="text-white/80 text-sm">
                共 {records.length} 个融合记录
              </p>
            </div>
          </div>
        </div>

        {/* 内容 */}
        <div className="flex-1 overflow-y-auto p-6">
          {loading && records.length === 0 ? (
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              {[1, 2, 3, 4, 5, 6].map((i) => (
                <div key={i} className="aspect-square bg-gray-100 rounded-2xl animate-pulse" />
              ))}
            </div>
          ) : records.length === 0 ? (
            <div className="text-center py-12 text-gray-400">
              <History className="w-16 h-16 mx-auto mb-4 text-gray-300" />
              <p className="text-lg font-medium">还没有融合记录</p>
              <p className="text-sm">快去尝试你的第一次融合吧！</p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                {records.map((record) => (
                  <div
                    key={record.id}
                    className="group relative aspect-square rounded-2xl overflow-hidden bg-gray-100 shadow-md hover:shadow-xl transition-all"
                  >
                    <img
                      src={`${API_URL}${record.result_url}`}
                      alt="融合结果"
                      className="w-full h-full object-cover"
                    />
                    
                    {/* 悬浮信息 */}
                    <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity flex flex-col justify-end p-3">
                      {record.ai_score && (
                        <div className="flex items-center gap-1 text-amber-400 text-sm mb-1">
                          <Star className="w-4 h-4 fill-amber-400" />
                          {record.ai_score.toFixed(1)} 分
                        </div>
                      )}
                      {record.ai_comment && (
                        <p className="text-white text-xs line-clamp-2 flex items-start gap-1">
                          <MessageCircle className="w-3 h-3 mt-0.5 flex-shrink-0" />
                          {record.ai_comment}
                        </p>
                      )}
                      <div className="text-gray-300 text-[10px] mt-1">
                        {new Date(record.created_at).toLocaleDateString()}
                      </div>
                    </div>

                    {/* 操作按钮 */}
                    <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
                      <a
                        href={`${API_URL}${record.result_url}`}
                        download={`mixface_${record.id}.jpg`}
                        className="p-1.5 bg-white/90 rounded-lg hover:bg-white transition-colors"
                        onClick={(e) => e.stopPropagation()}
                      >
                        <Download className="w-4 h-4 text-gray-700" />
                      </a>
                    </div>
                  </div>
                ))}
              </div>

              {hasMore && (
                <button
                  onClick={loadMore}
                  disabled={loading}
                  className="w-full mt-6 py-3 rounded-xl border border-gray-200 text-gray-600 hover:bg-gray-50 transition-colors"
                >
                  {loading ? '加载中...' : '加载更多'}
                </button>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
