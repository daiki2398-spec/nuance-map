import { useState, useEffect } from 'react'
import axios from 'axios'
import { BookOpen, RefreshCw, Feather, Check, X, Loader2 } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import './index.css' // Ensure tailwind

const API_BASE = 'http://localhost:8000'

interface Article {
  url: string
  title: string
  source_name: string
  total_score: number
  body?: string
}

interface DraftResponse {
  article_title: string
  draft_content: string
}

function App() {
  const [candidates, setCandidates] = useState<Article[]>([])
  const [selectedArticle, setSelectedArticle] = useState<Article | null>(null)
  const [draft, setDraft] = useState<DraftResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [view, setView] = useState<'list' | 'reader'>('list')

  useEffect(() => {
    fetchCandidates()
  }, [])

  const fetchCandidates = async () => {
    try {
      const res = await axios.get(`${API_BASE}/candidates`)
      setCandidates(res.data)
    } catch (e) {
      console.error(e)
    }
  }

  const handleGenerate = async (article: Article) => {
    setLoading(true)
    setSelectedArticle(article)
    try {
      const res = await axios.post(`${API_BASE}/generate`, { article_url: article.url })
      setDraft(res.data)
      setView('reader')
    } catch (e) {
      alert("Generation failed")
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  const handleCloseReader = () => {
    setView('list')
    setDraft(null)
  }

  return (
    <div className="min-h-screen bg-background text-text p-8 font-sans">
      <header className="mb-12 flex justify-between items-center border-b border-surface pb-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-primary flex items-center gap-3">
            <Feather className="w-8 h-8" />
            NQIS <span className="text-muted text-sm font-normal pt-2">v2.0</span>
          </h1>
          <p className="text-muted mt-2 text-sm uppercase tracking-widest">News-to-Question Intelligence System</p>
        </div>
        <button onClick={fetchCandidates} className="p-2 hover:bg-surface rounded-full transition">
          <RefreshCw className="w-5 h-5 text-muted" />
        </button>
      </header>

      {view === 'list' && (
        <main className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {candidates.map((article) => (
            <div key={article.url} className="bg-surface p-6 rounded-xl border border-transparent hover:border-primary/30 transition shadow-lg group">
              <div className="flex justify-between items-start mb-4">
                <span className="bg-black/30 text-primary px-3 py-1 rounded-full text-xs font-bold font-mono">
                  {article.source_name}
                </span>
                {article.total_score > 0 && (
                  <span className="text-muted text-xs">Score: {article.total_score}</span>
                )}
              </div>
              <h3 className="text-xl font-bold mb-4 leading-relaxed group-hover:text-primary transition">
                {article.title}
              </h3>

              <button
                onClick={() => handleGenerate(article)}
                disabled={loading}
                className="w-full bg-background border border-surface hover:border-primary text-text py-3 rounded-lg flex items-center justify-center gap-2 transition group-hover:bg-primary/10"
              >
                {loading && selectedArticle?.url === article.url ? (
                  <Loader2 className="animate-spin w-4 h-4" />
                ) : (
                  <BookOpen className="w-4 h-4" />
                )}
                Generate Inquiry
              </button>
            </div>
          ))}
        </main>
      )}

      {view === 'reader' && draft && (
        <main className="max-w-3xl mx-auto animation-fade-in">
          <div className="mb-6 flex gap-4">
            <button onClick={handleCloseReader} className="text-muted hover:text-text flex items-center gap-2">
              &larr; Back
            </button>
          </div>

          <div className="bg-surface p-12 rounded-xl shadow-2xl relative overflow-hidden">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-primary to-transparent opacity-50"></div>

            <article className="prose prose-invert prose-lg max-w-none">
              {/* Render Markdown simple way or use library if needed. For now simple pre-wrap */}
              <pre className="whitespace-pre-wrap font-sans text-base leading-relaxed text-gray-300">
                {draft.draft_content}
              </pre>
            </article>

            <div className="mt-12 flex justify-end gap-4 border-t border-white/10 pt-6">
              <button onClick={handleCloseReader} className="px-6 py-2 rounded-lg border border-red-900/50 text-red-400 hover:bg-red-900/20 flex items-center gap-2">
                <X className="w-4 h-4" /> Reject
              </button>
              <button className="px-6 py-2 rounded-lg bg-primary text-black font-bold hover:brightness-110 flex items-center gap-2">
                <Check className="w-4 h-4" /> Approve & Copy
              </button>
            </div>
          </div>
        </main>
      )}
    </div>
  )
}

export default App
