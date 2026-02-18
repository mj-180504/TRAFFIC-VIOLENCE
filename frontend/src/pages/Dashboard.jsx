import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { AlertTriangle, Clock, CheckCircle, XCircle, Upload, ArrowRight } from 'lucide-react'
import { violationsApi } from '../api/client'
import { format } from 'date-fns'

function Dashboard() {
  const [stats, setStats] = useState(null)
  const [recentViolations, setRecentViolations] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [statsRes, violationsRes] = await Promise.all([
        violationsApi.getStats(),
        violationsApi.list({ page: 1, page_size: 5 })
      ])
      setStats(statsRes.data)
      setRecentViolations(violationsRes.data.items)
    } catch (error) {
      console.error('Failed to load dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      pending: 'badge-pending',
      confirmed: 'badge-confirmed',
      false_positive: 'badge-false-positive'
    }
    return badges[status] || 'badge-pending'
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 mt-1">Overview of wrong-way driving detections</p>
        </div>
        <Link to="/upload" className="btn btn-primary flex items-center gap-2">
          <Upload className="w-4 h-4" />
          Upload Video
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Violations</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stats?.total_violations || 0}</p>
            </div>
            <div className="w-12 h-12 bg-red-100 rounded-lg flex items-center justify-center">
              <AlertTriangle className="w-6 h-6 text-red-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Today's Violations</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stats?.today_violations || 0}</p>
            </div>
            <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center">
              <Clock className="w-6 h-6 text-orange-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Pending Review</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stats?.pending_count || 0}</p>
            </div>
            <div className="w-12 h-12 bg-yellow-100 rounded-lg flex items-center justify-center">
              <Clock className="w-6 h-6 text-yellow-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Confirmed</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{stats?.confirmed_count || 0}</p>
            </div>
            <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
              <CheckCircle className="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Recent Violations */}
      <div className="card">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-lg font-semibold text-gray-900">Recent Violations</h2>
          <Link to="/violations" className="text-primary hover:text-primary-light flex items-center gap-1 text-sm font-medium">
            View All <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        {recentViolations.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Timestamp</th>
                  <th>Vehicle</th>
                  <th>Plate</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {recentViolations.map((violation) => (
                  <tr key={violation.id}>
                    <td className="font-mono text-sm">
                      {violation.id.slice(0, 8)}...
                    </td>
                    <td>{format(new Date(violation.created_at), 'MMM dd, HH:mm')}</td>
                    <td className="capitalize">{violation.vehicle_class}</td>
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
          <div className="text-center py-8">
            <AlertTriangle className="w-12 h-12 text-gray-300 mx-auto mb-3" />
            <p className="text-gray-500">No violations detected yet</p>
          </div>
        )}
      </div>

      {/* Quick Stats by Vehicle Type */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Violations by Vehicle Type</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {Object.entries(stats?.by_vehicle_type || {}).map(([type, count]) => (
            <div key={type} className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-2xl font-bold text-gray-900">{count}</p>
              <p className="text-sm text-gray-500 capitalize">{type}s</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
