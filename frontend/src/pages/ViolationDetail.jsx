import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, CheckCircle, XCircle, Trash2, Clock, Car, MapPin } from 'lucide-react'
import { violationsApi } from '../api/client'
import { format } from 'date-fns'

function ViolationDetail() {
  const { id } = useParams()
  const [violation, setViolation] = useState(null)
  const [loading, setLoading] = useState(true)
  const [updating, setUpdating] = useState(false)
  const [evidenceImage, setEvidenceImage] = useState(null)

  useEffect(() => {
    loadViolation()
  }, [id])

  const loadViolation = async () => {
    setLoading(true)
    try {
      const response = await violationsApi.get(id)
      setViolation(response.data)
    } catch (error) {
      console.error('Failed to load violation:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleConfirm = async () => {
    setUpdating(true)
    try {
      await violationsApi.confirm(id)
      loadViolation()
    } catch (error) {
      console.error('Failed to confirm:', error)
    } finally {
      setUpdating(false)
    }
  }

  const handleMarkFalsePositive = async () => {
    setUpdating(true)
    try {
      await violationsApi.markFalsePositive(id)
      loadViolation()
    } catch (error) {
      console.error('Failed to mark false positive:', error)
    } finally {
      setUpdating(false)
    }
  }

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this violation?')) return
    
    try {
      await violationsApi.delete(id)
      window.location.href = '/violations'
    } catch (error) {
      console.error('Failed to delete:', error)
    }
  }

  const formatTimestamp = (timestamp) => {
    const minutes = Math.floor(timestamp / 60)
    const seconds = Math.floor(timestamp % 60)
    return `${minutes}:${seconds.toString().padStart(2, '0')}`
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

  if (!violation) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Violation not found</p>
        <Link to="/violations" className="text-primary hover:text-primary-light mt-2 inline-block">
          Back to Violations
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link to="/violations" className="p-2 hover:bg-gray-100 rounded-lg">
          <ArrowLeft className="w-5 h-5 text-gray-600" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Violation Details</h1>
          <p className="text-gray-500">ID: {violation.id}</p>
        </div>
        <span className={`badge ml-auto ${getStatusBadge(violation.status)}`}>
          {violation.status}
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Evidence Image */}
        <div className="lg:col-span-2">
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Evidence</h2>
            {violation.thumbnail_path ? (
              <img
                src={`/api/violations/${violation.id}/evidence/0`}
                alt="Violation evidence"
                className="w-full rounded-lg"
              />
            ) : (
              <div className="bg-gray-100 rounded-lg h-64 flex items-center justify-center">
                <p className="text-gray-400">No evidence image available</p>
              </div>
            )}
          </div>
        </div>

        {/* Details */}
        <div className="space-y-6">
          {/* Violation Info */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Violation Information</h2>
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <Clock className="w-5 h-5 text-gray-400" />
                <div>
                  <p className="text-sm text-gray-500">Timestamp</p>
                  <p className="font-medium">{formatTimestamp(violation.timestamp)}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <Car className="w-5 h-5 text-gray-400" />
                <div>
                  <p className="text-sm text-gray-500">Vehicle Type</p>
                  <p className="font-medium capitalize">{violation.vehicle_class}</p>
                </div>
              </div>
              <div>
                <p className="text-sm text-gray-500 mb-1">Confidence</p>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-primary h-2 rounded-full"
                    style={{ width: `${violation.confidence * 100}%` }}
                  />
                </div>
                <p className="text-sm text-gray-600 mt-1">{(violation.confidence * 100).toFixed(1)}%</p>
              </div>
            </div>
          </div>

          {/* Number Plate */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Number Plate</h2>
            {violation.plate_number ? (
              <div className="bg-blue-50 p-4 rounded-lg text-center">
                <p className="text-2xl font-bold text-primary tracking-wider">
                  {violation.plate_number}
                </p>
                {violation.plate_confidence && (
                  <p className="text-sm text-gray-500 mt-1">
                    Confidence: {(violation.plate_confidence * 100).toFixed(1)}%
                  </p>
                )}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-4">No plate detected</p>
            )}
          </div>

          {/* Video Info */}
          <div className="card">
            <h2 className="text-lg font-semibold mb-4">Source Video</h2>
            <p className="text-gray-600">{violation.video_original_name || 'Unknown'}</p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Actions</h2>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={handleConfirm}
            disabled={updating || violation.status === 'confirmed'}
            className="btn btn-primary flex items-center gap-2 disabled:opacity-50"
          >
            <CheckCircle className="w-4 h-4" />
            Confirm Violation
          </button>
          <button
            onClick={handleMarkFalsePositive}
            disabled={updating || violation.status === 'false_positive'}
            className="btn btn-secondary flex items-center gap-2 disabled:opacity-50"
          >
            <XCircle className="w-4 h-4" />
            Mark as False Positive
          </button>
          <button
            onClick={handleDelete}
            disabled={updating}
            className="btn bg-red-500 text-white hover:bg-red-600 flex items-center gap-2 ml-auto disabled:opacity-50"
          >
            <Trash2 className="w-4 h-4" />
            Delete
          </button>
        </div>
      </div>

      {/* Timestamps */}
      <div className="text-sm text-gray-500">
        <p>Created: {format(new Date(violation.created_at), 'PPpp')}</p>
        <p>Updated: {format(new Date(violation.updated_at), 'PPpp')}</p>
      </div>
    </div>
  )
}

export default ViolationDetail
