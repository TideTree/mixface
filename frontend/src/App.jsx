/**
 * MixFace 主应用 - 增强版
 */
import { useState, useEffect, Component } from 'react';
import { Upload, Sparkles, ImageIcon, RefreshCw, Download, AlertCircle, Crown, Calendar, Sliders, Palette, Star, Share2, ChevronRight, Trophy } from 'lucide-react';
import { mixApi, getUser, getToken, userApi, setUser } from './api';
import AuthModal from './components/AuthModal';
import CheckInModal from './components/CheckInModal';
import VIPModal from './components/VIPModal';
import UserMenu from './components/UserMenu';
import StyleTransfer from './components/StyleTransfer';
import HistoryModal from './components/HistoryModal';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ErrorBoundary extends Component {
  state = { hasError: false, error: null };
  static getDerivedStateFromError(error) { return { hasError: true, error }; }
  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
          <div className="bg-white p-8 rounded-2xl shadow-2xl max-w-md w-full text-center">
            <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
            <h2 className="text-xl font-bold mb-2">页面发生错误</h2>
            <button onClick={() => window.location.reload()} className="px-4 py-2 bg-indigo-600 text-white rounded-xl">刷新</button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}

function AppContent() {
  const [user, setUserState] = useState(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showCheckInModal, setShowCheckInModal] = useState(false);
  const [showVIPModal, setShowVIPModal] = useState(false);
  const [showHistoryModal, setShowHistoryModal] = useState(false);
  const [activeTab, setActiveTab] = useState('mix');
  const [presets, setPresets] = useState([]);
  const [selectedPreset, setSelectedPreset] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [resultUrl, setResultUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [presetsLoading, setPresetsLoading] = useState(true);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [alpha, setAlpha] = useState(0.5);
  const [beautify, setBeautify] = useState(1.0);
  const [withAiComment, setWithAiComment] = useState(true);
  const [aiComment, setAiComment] = useState(null);
  const [aiScore, setAiScore] = useState(null);
  const [styleTags, setStyleTags] = useState(null);
  const [remainingUses, setRemainingUses] = useState(null);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    const savedUser = getUser();
    if (savedUser && getToken()) { setUserState(savedUser); refreshUserData(); }
    fetchPresets();
    fetchStats();
  }, []);

  useEffect(() => { return () => { if (previewUrl) URL.revokeObjectURL(previewUrl); }; }, [previewUrl]);

  const refreshUserData = async () => {
    try { const p = await userApi.getProfile(); setUserState(p); setUser(p); } catch (e) { console.error(e); }
  };
  const fetchPresets = async () => {
    setPresetsLoading(true);
    try { const d = await mixApi.getPresets(); setPresets(d); if (d.length) setSelectedPreset(d[0]); }
    catch (e) { setError('无法连接后端'); }
    finally { setPresetsLoading(false); }
  };
  const fetchStats = async () => { try { setStats(await mixApi.getStats()); } catch (e) {} };

  const handleFileSelect = (e) => {
    const file = e.target.files?.[0];
    if (!file || !file.type.startsWith('image/') || file.size > 10*1024*1024) return;
    setSelectedFile(file);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(URL.createObjectURL(file));
    setResultUrl(null); setAiComment(null); setAiScore(null);
  };

  const handleMix = async () => {
    if (!selectedFile || !selectedPreset || loading) return;
    setLoading(true); setError(null);
    try {
      const r = await mixApi.mix(selectedFile, selectedPreset.id, { alpha, beautify, withAiComment: user ? withAiComment : false });
      setResultUrl(`${API_URL}${r.result_url}`);
      setAiComment(r.ai_comment); setAiScore(r.ai_score); setStyleTags(r.style_tags); setRemainingUses(r.remaining_uses);
      if (user) refreshUserData();
    } catch (e) { setError(e.message); if (e.message.includes('次数')) setShowVIPModal(true); }
    finally { setLoading(false); }
  };

  const handleLogin = (u) => { setUserState(u); refreshUserData(); };
  const handleLogout = () => { userApi.logout(); setUserState(null); };
  const resetMix = () => { setResultUrl(null); setAiComment(null); setAiScore(null); setStyleTags(null); };
  const canGenerate = !!selectedFile && !!selectedPreset && !loading;

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 text-gray-800">
      <nav className="sticky top-0 z-40 bg-white/80 backdrop-blur-xl border-b border-gray-200/50">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <div className="bg-gradient-to-br from-indigo-600 to-fuchsia-600 p-2 rounded-xl"><Sparkles className="w-6 h-6 text-white" /></div>
            <span className="text-xl font-black bg-clip-text text-transparent bg-gradient-to-r from-indigo-600 to-fuchsia-600">MixFace</span>
            {stats && <span className="hidden sm:flex items-center gap-1 text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded-full"><Trophy className="w-3 h-3"/>已服务 {stats.total_mixes} 次</span>}
          </div>
          <div className="flex items-center gap-3">
            {user && <button onClick={() => setShowCheckInModal(true)} className="hidden sm:flex items-center gap-1 px-3 py-1.5 text-sm text-amber-600 bg-amber-50 rounded-lg hover:bg-amber-100"><Calendar className="w-4 h-4"/>签到</button>}
            <UserMenu user={user} onLogin={() => setShowAuthModal(true)} onLogout={handleLogout} onOpenCheckIn={() => setShowCheckInModal(true)} onOpenVIP={() => setShowVIPModal(true)} onOpenHistory={() => setShowHistoryModal(true)} />
          </div>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <header className="text-center mb-8">
          <h1 className="text-3xl sm:text-4xl font-black text-gray-900 mb-3">与明星融合，发现不一样的自己</h1>
          <p className="text-gray-600">上传照片，选择明星，AI 智能融合
            {user?.is_vip && <span className="ml-2 inline-flex items-center gap-1 text-amber-600"><Crown className="w-4 h-4"/>VIP 无限次</span>}
          </p>
        </header>

        {error && <div className="mb-6 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl flex items-start gap-3"><AlertCircle className="w-5 h-5"/><div className="flex-1 text-sm">{error}</div><button onClick={() => setError(null)} className="text-xs">关闭</button></div>}

        <div className="flex justify-center mb-6">
          <div className="inline-flex bg-white rounded-xl p-1 shadow-sm border">
            <button onClick={() => setActiveTab('mix')} className={`px-6 py-2 rounded-lg text-sm font-medium ${activeTab === 'mix' ? 'bg-gradient-to-r from-indigo-600 to-fuchsia-600 text-white shadow' : 'text-gray-600'}`}><Sparkles className="w-4 h-4 inline mr-1"/>人脸融合</button>
            <button onClick={() => setActiveTab('style')} className={`px-6 py-2 rounded-lg text-sm font-medium ${activeTab === 'style' ? 'bg-gradient-to-r from-fuchsia-600 to-purple-600 text-white shadow' : 'text-gray-600'}`}><Palette className="w-4 h-4 inline mr-1"/>风格迁移<span className="text-[10px] ml-1 bg-white/20 px-1 rounded">AI</span></button>
          </div>
        </div>

        <div className="bg-white/80 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/60 overflow-hidden">
          <div className="p-6 sm:p-8 grid grid-cols-1 lg:grid-cols-2 gap-8">
            <div className="space-y-6">
              {activeTab === 'mix' && (
                <section>
                  <h2 className="text-lg font-bold mb-4 flex items-center gap-3"><span className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 text-sm">1</span>选择明星<ImageIcon className="w-5 h-5 text-indigo-400"/></h2>
                  {presetsLoading ? <div className="grid grid-cols-4 gap-3 animate-pulse">{[1,2,3,4].map(i=><div key={i} className="aspect-square rounded-xl bg-gray-200"/>)}</div>
                  : <div className="grid grid-cols-4 gap-3 max-h-64 overflow-y-auto">{presets.map(p=>(
                    <button key={p.id} onClick={()=>setSelectedPreset(p)} className={`relative rounded-xl overflow-hidden hover:-translate-y-0.5 hover:shadow-lg ${selectedPreset?.id===p.id?'ring-2 ring-indigo-500 ring-offset-2':''}`}>
                      <img src={`${API_URL}${p.url}`} alt={p.name} className="w-full aspect-square object-cover"/>
                      <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/80 to-transparent text-white text-[10px] px-1 pb-1 pt-4 text-center truncate">{p.name}</div>
                    </button>
                  ))}</div>}
                </section>
              )}
              <section>
                <h2 className="text-lg font-bold mb-4 flex items-center gap-3"><span className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 text-sm">{activeTab==='mix'?'2':'1'}</span>上传照片<Upload className="w-5 h-5 text-indigo-400"/></h2>
                <div className="relative group">
                  {previewUrl ? (
                    <div className="relative w-full aspect-video bg-gray-100 rounded-2xl overflow-hidden">
                      <img src={previewUrl} alt="预览" className="w-full h-full object-contain"/>
                      <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 flex items-center justify-center">
                        <button onClick={()=>{setPreviewUrl(null);setSelectedFile(null);resetMix();}} className="bg-white px-4 py-2 rounded-full text-sm flex items-center gap-2"><RefreshCw className="w-4 h-4"/>更换</button>
                      </div>
                    </div>
                  ) : (
                    <label className="flex flex-col items-center justify-center w-full h-48 border-2 border-dashed border-gray-300 rounded-2xl cursor-pointer hover:border-indigo-300 hover:bg-indigo-50/40">
                      <div className="bg-indigo-100 p-3 rounded-full mb-3"><Upload className="w-7 h-7 text-indigo-600"/></div>
                      <p className="text-sm"><span className="font-semibold text-indigo-600">点击上传</span> 或拖拽</p>
                      <p className="text-xs text-gray-500">JPG/PNG，最大10MB</p>
                      <input type="file" accept="image/*" className="hidden" onChange={handleFileSelect}/>
                    </label>
                  )}
                </div>
              </section>
              {activeTab === 'mix' && (
                <>
                  <button onClick={()=>setShowAdvanced(!showAdvanced)} className="flex items-center gap-2 text-sm text-gray-600 hover:text-indigo-600"><Sliders className="w-4 h-4"/>高级选项<ChevronRight className={`w-4 h-4 ${showAdvanced?'rotate-90':''}`}/></button>
                  {showAdvanced && (
                    <div className="p-4 bg-gray-50 rounded-xl space-y-4">
                      <div><label className="flex justify-between text-sm mb-2"><span>融合程度</span><span className="text-indigo-600">{Math.round(alpha*100)}%</span></label><input type="range" min="0" max="1" step="0.1" value={alpha} onChange={e=>setAlpha(parseFloat(e.target.value))} className="w-full accent-indigo-600"/></div>
                      <div><label className="flex justify-between text-sm mb-2"><span>美颜强度</span><span className="text-indigo-600">{beautify.toFixed(1)}</span></label><input type="range" min="0" max="2" step="0.1" value={beautify} onChange={e=>setBeautify(parseFloat(e.target.value))} className="w-full accent-indigo-600"/></div>
                      {user && <label className="flex items-center gap-2 text-sm cursor-pointer"><input type="checkbox" checked={withAiComment} onChange={e=>setWithAiComment(e.target.checked)} className="w-4 h-4 rounded"/>AI评语<span className="text-xs bg-amber-50 text-amber-600 px-1.5 rounded">{user.is_vip?'已开通':'VIP'}</span></label>}
                    </div>
                  )}
                  <button onClick={handleMix} disabled={!canGenerate} className={`w-full py-4 rounded-2xl font-semibold text-white flex items-center justify-center gap-2 ${canGenerate?'bg-gradient-to-r from-indigo-600 to-fuchsia-600 hover:shadow-xl hover:-translate-y-0.5':'bg-gray-300 cursor-not-allowed'}`}>
                    {loading ? <><span className="w-5 h-5 border-2 border-white/40 border-t-white rounded-full animate-spin"/>处理中...</> : <><Sparkles className="w-5 h-5"/>生成融合效果{remainingUses!==null&&<span className="text-xs bg-white/20 px-2 py-0.5 rounded-full">剩{remainingUses}次</span>}</>}
                  </button>
                </>
              )}
              {activeTab === 'style' && <StyleTransfer imageUrl={previewUrl} file={selectedFile} user={user} onUpgrade={()=>setShowVIPModal(true)}/>}
            </div>

            <div className="flex flex-col">
              <div className="flex-1 bg-gradient-to-br from-gray-50 to-gray-100 rounded-2xl border p-5 flex flex-col min-h-[400px]">
                {resultUrl ? (
                  <div className="flex-1 flex flex-col space-y-4">
                    <div className="flex items-center justify-between"><h3 className="text-lg font-semibold">合成结果</h3>{aiScore&&<div className="flex items-center gap-1 text-amber-600 bg-amber-50 px-3 py-1 rounded-full"><Star className="w-4 h-4 fill-amber-400"/><span className="font-bold">{aiScore.toFixed(1)}</span>分</div>}</div>
                    <div className="flex-1 flex items-center justify-center"><div className="rounded-2xl overflow-hidden shadow-2xl border-4 border-white"><img src={resultUrl} alt="结果" className="max-h-[300px] object-contain"/></div></div>
                    {aiComment && <div className="bg-gradient-to-r from-indigo-50 to-fuchsia-50 rounded-xl p-4 border border-indigo-100"><div className="flex items-start gap-2"><Sparkles className="w-5 h-5 text-indigo-500 flex-shrink-0"/><div><p className="text-sm text-gray-700">{aiComment}</p>{styleTags&&<div className="flex flex-wrap gap-1 mt-2">{styleTags.map((t,i)=><span key={i} className="text-xs bg-white px-2 py-0.5 rounded-full text-indigo-600 border border-indigo-100">#{t}</span>)}</div>}</div></div></div>}
                    <div className="grid grid-cols-3 gap-3">
                      <a href={resultUrl} download="mixface.jpg" className="flex items-center justify-center gap-1 py-2.5 rounded-xl bg-white border text-gray-700 text-sm hover:bg-gray-50"><Download className="w-4 h-4"/>下载</a>
                      <button onClick={()=>{navigator.share?navigator.share({title:'MixFace',url:resultUrl}):navigator.clipboard.writeText(window.location.href).then(()=>alert('已复制'));}} className="flex items-center justify-center gap-1 py-2.5 rounded-xl bg-white border text-gray-700 text-sm hover:bg-gray-50"><Share2 className="w-4 h-4"/>分享</button>
                      <button onClick={resetMix} className="flex items-center justify-center gap-1 py-2.5 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-700 text-sm hover:bg-indigo-100"><RefreshCw className="w-4 h-4"/>重试</button>
                    </div>
                  </div>
                ) : (
                  <div className="flex-1 flex items-center justify-center"><div className="text-center text-gray-400 max-w-xs"><div className="w-24 h-24 bg-white rounded-full mx-auto mb-4 flex items-center justify-center shadow-md"><Sparkles className="w-10 h-10 text-indigo-200"/></div><h3 className="font-semibold text-gray-600 mb-1">等待你的精彩变身</h3><p className="text-xs">选择明星，上传照片，点击生成</p></div></div>
                )}
              </div>
            </div>
          </div>
        </div>

        {!user && <div className="mt-8 bg-gradient-to-r from-indigo-600 to-fuchsia-600 rounded-2xl p-6 text-center text-white"><h3 className="text-xl font-bold mb-2">登录解锁更多功能</h3><p className="text-white/80 mb-4 text-sm">AI 评语、风格迁移、历史记录、签到积分...</p><button onClick={()=>setShowAuthModal(true)} className="bg-white text-indigo-600 px-6 py-2 rounded-xl font-semibold hover:shadow-lg">立即登录</button></div>}
      </main>

      <footer className="text-center text-gray-400 text-xs py-6 border-t border-gray-100">© {new Date().getFullYear()} MixFace · 娱乐性质，仅供体验</footer>

      <AuthModal isOpen={showAuthModal} onClose={()=>setShowAuthModal(false)} onSuccess={handleLogin}/>
      <CheckInModal isOpen={showCheckInModal} onClose={()=>setShowCheckInModal(false)} onSuccess={()=>refreshUserData()}/>
      <VIPModal isOpen={showVIPModal} onClose={()=>setShowVIPModal(false)} user={user} onSuccess={()=>refreshUserData()}/>
      <HistoryModal isOpen={showHistoryModal} onClose={()=>setShowHistoryModal(false)} user={user}/>
    </div>
  );
}

export default function App() { return <ErrorBoundary><AppContent/></ErrorBoundary>; }
