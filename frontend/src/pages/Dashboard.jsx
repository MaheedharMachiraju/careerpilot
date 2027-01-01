import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  AlertCircle,
  ArrowRight,
  Award,
  BellRing,
  Briefcase,
  CalendarClock,
  RefreshCw,
  TrendingUp,
  Users,
} from 'lucide-react'
import { apiRequest } from '../lib/apiClient'
import { STATUS_MAP, STATUS_OPTIONS } from '../lib/constants'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [followUps, setFollowUps] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function loadDashboard() {
    setLoading(true)
    setError('')
    try {
      const [statsData, followUpsData] = await Promise.all([
        apiRequest('/dashboard/stats'),
        apiRequest('/dashboard/follow-ups'),
      ])
      setStats(statsData)
      setFollowUps(followUpsData)
    } catch (err) {
      setError(err.message || 'Failed to load dashboard')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  const statCards = [
    {
      label: 'Total Applications',
      value: stats?.total ?? 0,
      icon: Briefcase,
      accent: 'bg-blue-50 text-blue-600',
    },
    {
      label: 'Response Rate',
      value: `${stats?.response_rate ?? 0}%`,
      icon: TrendingUp,
      accent: 'bg-violet-50 text-violet-600',
    },
    {
      label: 'Interviews',
      value: stats?.interviews ?? 0,
      icon: Users,
      accent: 'bg-amber-50 text-amber-600',
    },
    {
      label: 'Offers',
      value: stats?.offers ?? 0,
      icon: Award,
      accent: 'bg-emerald-50 text-emerald-600',
    },
  ]

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Dashboard
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Your live job search pipeline and upcoming follow-ups.
          </p>
        </div>
        <Link
          to="/applications"
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-blue-700"
        >
          <span>Manage Applications</span>
          <ArrowRight className="h-4 w-4" />
        </Link>
      </div>

      {/* Error State */}
      {error && (
        <div className="flex items-center justify-between rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
          <button
            onClick={loadDashboard}
            className="inline-flex items-center gap-1.5 rounded-md bg-white px-3 py-1 text-xs font-semibold text-rose-700 ring-1 ring-rose-200 hover:bg-rose-100"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Retry
          </button>
        </div>
      )}

      {/* 4 Stat Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {statCards.map(({ label, value, icon: Icon, accent }) => (
          <div
            key={label}
            className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-xs transition hover:border-slate-300"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm font-medium text-slate-500">{label}</p>
              <div className={`flex h-9 w-9 items-center justify-center rounded-lg ${accent}`}>
                <Icon className="h-4.5 w-4.5" />
              </div>
            </div>
            {loading ? (
              <div className="mt-4 h-8 w-20 animate-pulse rounded-md bg-slate-100" />
            ) : (
              <p className="mt-3 text-3xl font-bold tracking-tight text-slate-900">
                {value}
              </p>
            )}
          </div>
        ))}
      </div>

      {/* Breakdown + Follow-ups */}
      <div className="grid gap-6 lg:grid-cols-5">
        {/* Status Breakdown */}
        <section className="rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs lg:col-span-3">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Pipeline Breakdown
              </h2>
              <p className="text-xs text-slate-500">
                Distribution across all application stages
              </p>
            </div>
          </div>

          {loading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4].map((n) => (
                <div key={n} className="h-7 animate-pulse rounded-md bg-slate-100" />
              ))}
            </div>
          ) : stats?.total === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-200 py-10 text-center">
              <p className="text-sm font-medium text-slate-700">No applications yet</p>
              <p className="mt-1 text-xs text-slate-500">
                Add your first role to see your conversion metrics here.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              {STATUS_OPTIONS.map((opt) => {
                const count = stats?.by_status?.[opt.value] || 0
                const pct = stats?.total ? Math.round((count / stats.total) * 100) : 0
                return (
                  <div key={opt.value} className="space-y-1.5">
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-medium text-slate-700">{opt.label}</span>
                      <span className="text-xs font-medium text-slate-500">
                        {count} ({pct}%)
                      </span>
                    </div>
                    <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${opt.bar}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </section>

        {/* Due Follow-ups */}
        <section className="rounded-xl border border-slate-200/80 bg-white p-6 shadow-xs lg:col-span-2">
          <div className="mb-5 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <BellRing className="h-4.5 w-4.5 text-amber-600" />
              <h2 className="text-base font-semibold text-slate-900">
                Due Follow-ups
              </h2>
            </div>
            <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-700 ring-1 ring-amber-200">
              {followUps.length}
            </span>
          </div>

          {loading ? (
            <div className="space-y-3">
              {[1, 2, 3].map((n) => (
                <div key={n} className="h-14 animate-pulse rounded-lg bg-slate-100" />
              ))}
            </div>
          ) : followUps.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-200 py-10 text-center">
              <CalendarClock className="mx-auto h-7 w-7 text-slate-300" />
              <p className="mt-2 text-sm font-medium text-slate-700">All caught up!</p>
              <p className="mt-1 text-xs text-slate-500">
                No overdue or due-today follow-ups.
              </p>
            </div>
          ) : (
            <ul className="divide-y divide-slate-100">
              {followUps.map((item) => {
                const statusInfo = STATUS_MAP[item.status] || STATUS_MAP.applied
                return (
                  <li key={item.id} className="py-3 first:pt-0 last:pb-0">
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <p className="truncate text-sm font-semibold text-slate-900">
                          {item.company}
                        </p>
                        <p className="truncate text-xs text-slate-500">{item.role}</p>
                      </div>
                      <span
                        className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ${statusInfo.badge}`}
                      >
                        {statusInfo.label}
                      </span>
                    </div>
                    <p className="mt-1.5 text-xs font-medium text-amber-700">
                      Follow up by {item.follow_up_on}
                    </p>
                  </li>
                )
              })}
            </ul>
          )}
        </section>
      </div>
    </div>
  )
}