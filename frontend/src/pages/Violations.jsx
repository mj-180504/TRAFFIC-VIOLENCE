import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Search, ChevronLeft, ChevronRight } from 'lucide-react'
import { violationsApi } from '../api/client'
import { format } from 'date-fns'

function Violations() {
  const [violations, setViolations] = useState([])
  const [loading, setLoading] = useState(true)
  const [pagination, setPagination] = useState({ page: 1, page_size: 20, total: 0, pages: 0 })
  const [filters, setFilters] = useState({
    search: '',
    status: '',
    vehicle_class: '',
    start_date: '',
    end_date: ''
  })

  useEffect(() => {
    loadViolations()
  }, [pagination.page, filters])

  const loadViolations = async () => {
    setLoading(true)
    try {
      const params = {
        page: pagination.page,
        page_size: pagination.page_size,
        ...Object.fromEntries(
          Object.entries(filters).filter(([_, v]) => v)
        )
      }
      const response = await violationsApi.list(params)
      setViolations(response.data.items)
      setPagination(prev => ({
        ...prev,
        total: response.data.total,
        pages: response.data.pages
      }))
    } catch (error) {
      console.error('Failed to load violations:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }))
    setPagination(prev => ({ ...prev, page: 1 }))
  }

  const getStatusBadge = (status) => {
    const badges = {
      pending: 'badge-pending',
      confirmed: 'badge-confirmed',
      false_positive: 'badge-false-positive'
    }
    return badges[status] || 'badge-pending'
  }

  const formatTimestamp = (timestamp) => {
    const minutes = Math.floor(timestamp / 60)
    const seconds = Math.floor(timestamp % 60)
    return `${minutes}:${seconds.toString().padStart(2, '0')}`
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Violations</h1>
        <p className="text-gray-500 mt-1">View and manage detected wrong-way driving violations</p>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex flex-wrap gap-4">
          {/* Search */}
          <div className="flex-1 min-w-[200px]">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search by plate number..."
                className="input pl-10"
                value={filters.search}
                onChange={(e) => handleFilterChange('search', e.target.value)}
              />
            </div>
          </div>

          {/* Status Filter */}
          <select
            className="input w-auto"
            value={filters.status}
            onChange={(e) => handleFilterChange('status', e.target.value)}
          >
            <option value="">All Status</option>
            <option value="pending">Pending</option>
            <option value="confirmed">Confirmed</option>
            <option value="false_positive">False Positive</option>
          </select>

          {/* Vehicle Type Filter */}
          <select
            className="input w-auto"
            value={filters.vehicle_class}
            onChange={(e) => handleFilterChange('vehicle_class', e.target.value)}
          >
            <option value="">All Vehicles</option>
            <option value="car">Car</option>
            <option value="truck">Truck</option>
            <option value="bus">Bus</option>
            <option value="motorcycle">Motorcycle</option>
          </select>

          {/* Date Filters */}
          <input
            type="date"
            className="input w-auto"
            value={filters.start_date}
            onChange={(e) => handleFilterChange('start_date', e.target.value)}
            placeholder="Start Date"
          />
          <input
            type="date"
            className="input w-auto"
            value={filters.end_date}
            onChange={(e) => handleFilterChange('end_date', e.target.value)}
            placeholder="End Date"
          />
        </div>
      </div>

      {/* Results Count */}
      <div className="text-sm text-gray-500">
        Showing {violations.length} of {pagination.total} violations
      </div>

      {/* Table */}
      <div className="card p-0 overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
          </div>
        ) : violations.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Date</th>
                  <th>Video</th>
                  <th>Time</th>
                  <th>Vehicle</th>
                  <th>Confidence</th>
                  <th>Plate</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {violations.map((violation) => (
                  <tr key={violation.id}>
                    <td className="font-mono text-sm">
                      {violation.id.slice(0, 8)}...
                    </td>
                    <td>{format(new Date(violation.created_at), 'MMM dd, yyyy')}</td>
                    <td className="max-w-[150px] truncate">
                      {violation.video_original_name || '-'}
                    </td>
                    <td className="font-mono">{formatTimestamp(violation.timestamp)}</td>
                    <td className="capitalize">{violation.vehicle_class}</td>
                    <td>{(violation.confidence * 100).toFixed(1)}%</td>
                    <td>{violation.plate_number || '-'}</td>
                    <td>
                      <span className={`badge ${getStatusBadge(violation.status)}`}>
                        {violation.status}
                      </span>
                    </td>
                    <td>
                      <Link 
                        to={`/violations/${violation.id}`}
                        className="text-primary hover:text-primary-light text-sm font-medium"
                      >
                        View
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">No violations found</p>
          </div>
        )}

        {/* Pagination */}
        {pagination.pages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t">
            <button
              onClick={() => setPagination(p => ({ ...p, page: p.page - 1 }))}
              disabled={pagination.page === 1}
              className="btn btn-secondary flex items-center gap-1 disabled:opacity-50"
            >
              <ChevronLeft className="w-4 h-4" />
              Previous
            </button>
            <span className="text-sm text-gray-600">
              Page {pagination.page} of {pagination.pages}
            </span>
            <button
              onClick={() => setPagination(p => ({ ...p, page: p.page + 1 }))}
              disabled={pagination.page === pagination.pages}
              className="btn btn-secondary flex items-center gap-1 disabled:opacity-50"
            >
              Next
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default Violations
