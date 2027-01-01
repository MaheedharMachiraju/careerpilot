import { useEffect, useState } from 'react'
import {
  AlertCircle,
  FileText,
  Loader2,
  MessageSquareText,
  Sparkles,
  Target,
  Trash2,
  Upload,
} from 'lucide-react'
import { apiRequest } from '../lib/apiClient'

export default function AiTools() {
  const [resumes, setResumes] = useState([])
  const [title, setTitle] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  async function loadResumes() {
    setLoading(true)
    setError('')
    try {
      const data = await apiRequest('/resumes')
      setResumes(data || [])
    } catch (err) {
      setError(err.message || 'Failed to load resumes')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadResumes()
  }, [])

  async function handleUpload(e) {
    e.preventDefault()
    if (!file) return
    if (file.size > 5 * 1024 * 1024) {
      setError('PDF must be 5 MB or smaller.')
      return
    }

    setUploading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('title', title.trim() || file.name.replace(/\.pdf$/i, ''))
      formData.append('file', file)

      await apiRequest('/resumes', {
        method: 'POST',
        body: formData,
      })
      setTitle('')
      setFile(null)
      e.target.reset()
      loadResumes()
    } catch (err) {
      setError(err.message || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  async function handleDelete(resume) {
    if (!window.confirm(`Delete resume "${resume.title}"?`)) return
    try {
      await apiRequest(`/resumes/${resume.id}`, { method: 'DELETE' })
      setResumes((prev) => prev.filter((r) => r.id !== resume.id))
    } catch (err) {
      setError(err.message || 'Could not delete resume')
    }
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
          Resumes & AI Workspace
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Upload PDF resumes to extract text for Resume–JD matching and Career Chat RAG.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Live Resume Upload Section */}
      <div className="grid gap-6 lg:grid-cols-5">
        <form
          onSubmit={handleUpload}
          className="space-y-4 rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs lg:col-span-2"
        >
          <div className="flex items-center gap-2">
            <Upload className="h-4.5 w-4.5 text-blue-600" />
            <h2 className="text-base font-semibold text-slate-900">Upload Resume PDF</h2>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">
              Resume Title
            </label>
            <input
              type="text"
              maxLength={120}
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="SDE Intern — Backend v1"
              className="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold text-slate-700">
              PDF File (max 5 MB)
            </label>
            <input
              type="file"
              required
              accept="application/pdf,.pdf"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="block w-full cursor-pointer rounded-lg border border-dashed border-slate-300 bg-slate-50 px-3 py-3 text-xs text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-blue-600 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-white hover:file:bg-blue-700"
            />
          </div>

          <button
            type="submit"
            disabled={uploading || !file}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:opacity-50"
          >
            {uploading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Upload className="h-4 w-4" />
            )}
            <span>{uploading ? 'Extracting PDF text...' : 'Upload & Parse PDF'}</span>
          </button>
        </form>

        {/* Uploaded Resumes List */}
        <div className="rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs lg:col-span-3">
          <h2 className="mb-4 text-base font-semibold text-slate-900">
            Your Parsed Resumes ({resumes.length})
          </h2>

          {loading ? (
            <div className="space-y-3">
              {[1, 2].map((n) => (
                <div key={n} className="h-14 animate-pulse rounded-lg bg-slate-100" />
              ))}
            </div>
          ) : resumes.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-200 py-10 text-center">
              <FileText className="mx-auto h-7 w-7 text-slate-300" />
              <p className="mt-2 text-sm font-medium text-slate-700">No resumes uploaded</p>
              <p className="mt-1 text-xs text-slate-500">
                Upload a PDF on the left to link it to applications and power AI tools.
              </p>
            </div>
          ) : (
            <ul className="divide-y divide-slate-100">
              {resumes.map((r) => (
                <li
                  key={r.id}
                  className="flex items-center justify-between gap-3 py-3 first:pt-0 last:pb-0"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                      <FileText className="h-4.5 w-4.5" />
                    </div>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-slate-900">
                        {r.title}
                      </p>
                      <p className="text-xs text-slate-500">
                        Uploaded {new Date(r.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                  <button
                    onClick={() => handleDelete(r)}
                    className="rounded-lg p-2 text-slate-400 transition hover:bg-rose-50 hover:text-rose-600"
                    title="Delete resume"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {/* Upcoming GenAI & RAG Modules */}
      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200/80 bg-gradient-to-br from-white to-blue-50/40 p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white">
              <Target className="h-5 w-5" />
            </div>
            <span className="rounded-full bg-blue-50 px-2.5 py-1 text-xs font-semibold text-blue-700 ring-1 ring-blue-200">
              Next Step · Gemini
            </span>
          </div>
          <h3 className="mt-4 text-base font-bold text-slate-900">
            JD Parser & Resume Match Score
          </h3>
          <p className="mt-1.5 text-sm text-slate-600">
            Paste any job description to extract structured requirements, compute a 0–100
            embedding match score, and highlight missing skills.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200/80 bg-gradient-to-br from-white to-indigo-50/40 p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-white">
              <MessageSquareText className="h-5 w-5" />
            </div>
            <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold text-indigo-700 ring-1 ring-indigo-200">
              Next Step · pgvector RAG
            </span>
          </div>
          <h3 className="mt-4 text-base font-bold text-slate-900">
            Career Chat with Citations
          </h3>
          <p className="mt-1.5 text-sm text-slate-600">
            Ask questions grounded in your uploaded resumes, job descriptions, and notes
            with live streaming answers and [1], [2] source citations.
          </p>
        </div>
      </div>
    </div>
  )
}