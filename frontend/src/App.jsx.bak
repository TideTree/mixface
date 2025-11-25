import { useState, useEffect, Component } from 'react';
import { Upload, Sparkles, ImageIcon, RefreshCw, Download, AlertCircle } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error('Uncaught error in App:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
          <div className="bg-white p-8 rounded-2xl shadow-2xl max-w-md w-full text-center space-y-4">
            <AlertCircle className="w-12 h-12 text-red-500 mx-auto" />
            <h2 className="text-2xl font-bold text-gray-900">页面发生错误</h2>
            <p className="text-sm text-gray-600">
              {this.state.error?.message || '发生了未知错误，请刷新页面重试。'}
            </p>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="mt-2 inline-flex items-center justify-center px-5 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700"
            >
              刷新页面
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

function AppContent() {
  const [presets, setPresets] = useState([]);
  const [selectedPreset, setSelectedPreset] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [resultUrl, setResultUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [presetsLoading, setPresetsLoading] = useState(true);

  const fetchPresets = async () => {
    setPresetsLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_URL}/presets`);
      if (!res.ok) {
        throw new Error(`获取预设明星失败：${res.statusText}`);
      }
      const data = await res.json();
      if (!Array.isArray(data)) {
        throw new Error('后端返回的预设数据格式不正确');
      }
      setPresets(data);
      if (data.length > 0) {
        setSelectedPreset(data[0]);
      }
    } catch (err) {
      console.error('Failed to load presets', err);
      setError('无法连接后端服务，请确认 FastAPI 已在 8000 端口运行。');
    } finally {
      setPresetsLoading(false);
    }
  };

  useEffect(() => {
    fetchPresets();
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  const handleFileSelect = (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;

    if (!file.type.startsWith('image/')) {
      alert('请选择图片文件');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      alert('图片过大，请选择小于 10MB 的图片');
      return;
    }

    setSelectedFile(file);
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    setPreviewUrl(URL.createObjectURL(file));
    setResultUrl(null);
  };

  const handleMix = async () => {
    if (!selectedFile || !selectedPreset || loading) return;

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('preset_id', selectedPreset.id);

    try {
      const res = await fetch(`${API_URL}/mix`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || '合成失败，请稍后重试');
      }

      const data = await res.json();
      if (data && data.result_url) {
        setResultUrl(`${API_URL}${data.result_url}`);
      } else {
        throw new Error('后端返回数据格式异常');
      }
    } catch (err) {
      console.error('Error mixing faces:', err);
      setError(err.message || '合成失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  };

  const canGenerate = !!selectedFile && !!selectedPreset && !loading;

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 py-10 px-4 sm:px-6 lg:px-8 text-gray-800">
      <div className="max-w-6xl mx-auto space-y-8">
        <header className="text-center space-y-3">
          <h1 className="text-4xl sm:text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-fuchsia-600 tracking-tight flex items-center justify-center gap-3">
            <Sparkles className="w-10 h-10 text-indigo-500" />
            MixFace
          </h1>
          <p className="text-base sm:text-lg text-gray-600 max-w-2xl mx-auto">
            上传你的正脸照片，选择一位明星，一键生成你和 Ta 融合后的高颜值效果图。
          </p>
        </header>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl flex items-start gap-3">
            <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
            <div className="flex-1 text-sm">{error}</div>
            <button
              type="button"
              onClick={() => setError(null)}
              className="text-xs text-red-500 hover:text-red-700"
            >
              关闭
            </button>
          </div>
        )}

        <main className="bg-white/80 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/60 overflow-hidden">
          <div className="p-6 sm:p-8 lg:p-10 grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-10">
            {/* 左侧：选择明星 + 上传照片 */}
            <div className="space-y-8">
              <section>
                <h2 className="text-lg sm:text-xl font-bold text-gray-800 mb-4 flex items-center gap-3">
                  <span className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 text-sm font-semibold">
                    1
                  </span>
                  选择明星模板
                  <ImageIcon className="w-5 h-5 text-indigo-400" />
                </h2>

                {presetsLoading ? (
                  <div className="grid grid-cols-3 sm:grid-cols-4 gap-4 animate-pulse">
                    {[1, 2, 3, 4].map((i) => (
                      <div key={i} className="h-24 rounded-xl bg-gray-200" />
                    ))}
                  </div>
                ) : presets.length === 0 ? (
                  <div className="text-sm text-gray-500 bg-gray-50 border border-dashed border-gray-300 rounded-2xl p-4">
                    当前还没有预设明星图片，请在后端 <code className="px-1 py-0.5 bg-gray-100 rounded">backend/assets/presets</code> 目录放入几张明星正脸照后刷新页面。
                  </div>
                ) : (
                  <div className="grid grid-cols-3 sm:grid-cols-4 gap-4 max-h-80 overflow-y-auto pr-1">
                    {presets.map((preset) => (
                      <button
                        key={preset.id}
                        type="button"
                        onClick={() => setSelectedPreset(preset)}
                        className={`relative group rounded-xl overflow-hidden transition-all duration-200 transform hover:-translate-y-0.5 shadow-sm hover:shadow-lg border ${
                          selectedPreset?.id === preset.id
                            ? 'border-indigo-500 ring-2 ring-indigo-300 scale-[1.02]'
                            : 'border-gray-100'
                        }`}
                      >
                        <img
                          src={`${API_URL}${preset.url}`}
                          alt={preset.name}
                          className="w-full h-24 object-cover"
                        />
                        <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/80 to-transparent text-white text-[11px] font-medium px-2 pb-1 pt-3 text-center truncate">
                          {preset.name}
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </section>

              <section>
                <h2 className="text-lg sm:text-xl font-bold text-gray-800 mb-4 flex items-center gap-3">
                  <span className="w-8 h-8 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-600 text-sm font-semibold">
                    2
                  </span>
                  上传你的照片
                  <Upload className="w-5 h-5 text-indigo-400" />
                </h2>

                <div className="relative group">
                  {previewUrl ? (
                    <div className="relative w-full aspect-video bg-gray-100 rounded-2xl overflow-hidden shadow-inner border border-indigo-100">
                      <img src={previewUrl} alt="预览" className="w-full h-full object-contain" />
                      <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
                        <button
                          type="button"
                          onClick={() => {
                            setPreviewUrl(null);
                            setSelectedFile(null);
                            setResultUrl(null);
                          }}
                          className="bg-white text-gray-900 px-4 py-2 rounded-full text-sm font-medium shadow-lg flex items-center gap-2"
                        >
                          <RefreshCw className="w-4 h-4" />
                          更换照片
                        </button>
                      </div>
                    </div>
                  ) : (
                    <label className="flex flex-col items-center justify-center w-full h-48 border-2 border-dashed border-gray-300 rounded-2xl cursor-pointer hover:border-indigo-300 hover:bg-indigo-50/40 transition-colors">
                      <div className="flex flex-col items-center justify-center pt-4 pb-5 text-center">
                        <div className="bg-indigo-100 p-3 rounded-full mb-3 text-indigo-600">
                          <Upload className="w-7 h-7" />
                        </div>
                        <p className="mb-1 text-sm text-gray-700">
                          <span className="font-semibold text-indigo-600">点击上传</span> 或拖拽图片到这里
                        </p>
                        <p className="text-xs text-gray-500">支持 JPG / PNG / GIF，最大 10MB</p>
                      </div>
                      <input
                        type="file"
                        accept="image/*"
                        className="hidden"
                        onChange={handleFileSelect}
                      />
                    </label>
                  )}
                </div>
              </section>

              <button
                type="button"
                onClick={handleMix}
                disabled={!canGenerate}
                className={`w-full flex items-center justify-center py-3.5 px-6 rounded-2xl text-sm sm:text-base font-semibold text-white transition-all shadow-lg focus:outline-none focus:ring-4 focus:ring-indigo-300 ${
                  canGenerate
                    ? 'bg-gradient-to-r from-indigo-600 to-fuchsia-600 hover:from-indigo-700 hover:to-fuchsia-700 hover:-translate-y-0.5'
                    : 'bg-gray-300 cursor-not-allowed shadow-none'
                }`}
              >
                {loading ? (
                  <span className="flex items-center gap-2">
                    <span className="w-5 h-5 border-2 border-white/40 border-t-white rounded-full animate-spin" />
                    正在合成中，请稍候...
                  </span>
                ) : (
                  <span className="flex items-center gap-2">
                    <Sparkles className="w-5 h-5" />
                    生成融合效果
                  </span>
                )}
              </button>
            </div>

            {/* 右侧：结果展示 */}
            <div className="flex flex-col">
              <div className="flex-1 bg-gray-50 rounded-2xl border border-gray-100 p-5 sm:p-6 flex flex-col items-center justify-center min-h-[360px] shadow-inner">
                {resultUrl ? (
                  <div className="w-full space-y-4 animate-fade-in flex flex-col h-full">
                    <div className="flex items-center justify-between mb-1">
                      <h3 className="text-lg font-semibold text-gray-800">合成结果</h3>
                    </div>
                    <div className="flex-1 flex items-center justify-center">
                      <div className="relative rounded-2xl overflow-hidden shadow-2xl border-4 border-white bg-white">
                        <img
                          src={resultUrl}
                          alt="合成结果"
                          className="max-h-[360px] w-auto object-contain"
                        />
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-3 mt-2">
                      <a
                        href={resultUrl}
                        download="mixface_result.jpg"
                        className="inline-flex items-center justify-center px-3 py-2.5 rounded-xl bg-white border border-gray-200 text-gray-700 text-sm font-medium hover:bg-gray-50"
                      >
                        <Download className="w-4 h-4 mr-2 text-gray-500" />
                        下载图片
                      </a>
                      <button
                        type="button"
                        onClick={() => {
                          setResultUrl(null);
                        }}
                        className="inline-flex items-center justify-center px-3 py-2.5 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-700 text-sm font-medium hover:bg-indigo-100"
                      >
                        <RefreshCw className="w-4 h-4 mr-2" />
                        重新合成
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="text-center text-gray-400 max-w-xs mx-auto">
                    <div className="w-28 h-28 bg-white rounded-full mx-auto mb-4 flex items-center justify-center shadow-md border border-gray-100">
                      <Sparkles className="w-10 h-10 text-indigo-200" />
                    </div>
                    <h3 className="text-base font-semibold text-gray-600 mb-1">等待你的精彩变身</h3>
                    <p className="text-xs text-gray-500">
                      先在左侧选择一位明星，再上传一张清晰的正脸自拍，然后点击「生成融合效果」，这里就会出现合成后的照片。
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </main>

        <footer className="text-center text-gray-400 text-xs sm:text-sm pb-2">
          © {new Date().getFullYear()} MixFace · 娱乐性质，仅供体验
        </footer>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <ErrorBoundary>
      <AppContent />
    </ErrorBoundary>
  );
}
