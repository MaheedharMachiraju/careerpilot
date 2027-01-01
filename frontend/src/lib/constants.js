export const STATUS_OPTIONS = [
  { value: 'wishlist', label: 'Wishlist', badge: 'bg-slate-100 text-slate-700 ring-slate-200', bar: 'bg-slate-500' },
  { value: 'applied', label: 'Applied', badge: 'bg-blue-50 text-blue-700 ring-blue-200', bar: 'bg-blue-600' },
  { value: 'assessment', label: 'Assessment', badge: 'bg-violet-50 text-violet-700 ring-violet-200', bar: 'bg-violet-600' },
  { value: 'interview', label: 'Interview', badge: 'bg-amber-50 text-amber-700 ring-amber-200', bar: 'bg-amber-500' },
  { value: 'offer', label: 'Offer', badge: 'bg-emerald-50 text-emerald-700 ring-emerald-200', bar: 'bg-emerald-600' },
  { value: 'rejected', label: 'Rejected', badge: 'bg-rose-50 text-rose-700 ring-rose-200', bar: 'bg-rose-500' },
  { value: 'withdrawn', label: 'Withdrawn', badge: 'bg-gray-100 text-gray-600 ring-gray-200', bar: 'bg-gray-400' },
]

export const STATUS_MAP = Object.fromEntries(
  STATUS_OPTIONS.map((item) => [item.value, item])
)