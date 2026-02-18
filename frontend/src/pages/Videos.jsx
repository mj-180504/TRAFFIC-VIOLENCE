import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Video, Clock, CheckCircle, AlertTriangle, Loader } from 'lucide-react'
import { videosApi } from '../api/client'
import { format } from 'date-fns'

function Videos() {
  const [videos, setVideos] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadVideos()
  }, [])

  const loadVideos = async () => {
    setLoading(true)
    try {
      const response = await videosApi.list({ limit: 50 })
      setVideos(response.data)
    } catch (error) {
      console.error('Failed to load videos:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      pending: 'badge-pending',
      processing: 'bg-blue-100 text-blue-800',
      completed: 'badge-confirmed',
      failed: 'bg-red-100 text-red-800'
    }
    return badges[status] || 'badge-pending'
  }

  const formatDuration = (seconds) => {
    if (!seconds) return '-'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'processing':
        return <Loader className="w-4 h-4 animate-spin" />
      case 'completed':
        return <CheckCircle className="w-4 h-4" />
      case 'failed':
        return <AlertTriangle className="w-4 h-4" />
      default:
        return <Clock className="w-4 h-4" />
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Videos</h1>
          <p className="text-gray-500 mt-1">Manage uploaded traffic videos</p>
        </div>
        <Link to="/upload" className="btn btn-primary">
          Upload New Video
        </Link>
      </div>

      {/* Videos Grid */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
        </div>
      ) : videos.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {videos.map((video) => (
            <div key={video.id} className="card">
              {/* Video Preview Placeholder */}
              <div className="bg-gray-100 rounded-lg h-40 flex items-center justify-center mb-4">
                <Video className="w-12 h-12 text-gray-300" />
              </div>

              {/* Video Info */}
              <h3 className="font-semibold text-gray-900 truncate mb-2" title={video.original_name}>
                {video.original_name}
              </h3>

              <div className="space-y-2 text-sm text-gray-500 mb-4">
                <p>Duration: {formatDuration(video.duration)}</p>
                <p>Resolution: {video.width && video.height ? `${video.width}x${video.height}` : '-'}</p>
                <p>Uploaded: {format(new Date(video.upload_date), 'MMM dd, yyyy HH:mm')}</p>
                <p>Violations: {video.violation_count}</p>
              </div>

              {/* Status */}
              <div className="flex items-center justify-between">
                <span className={`badge ${getStatusBadge(video.status)} flex items-center gap-1`}>
                  {getStatusIcon(video.status)}
                  {video.status}
                </span>
                <Link 
                  to={`/videos/${video.id}`}
                  className="text-primary hover:text-primary-light text-sm font-medium"
                >
                  View
                </Link>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <Video className="w-16 h-16 text-gray-300 mx-auto mb-4" />
          <p className="text-gray-500 mb-4">No videos uploaded yet</p>
          <Link to="/upload" className="btn btn-primary">
            Upload Your First Video
          </Link>
        </div>
      )}
    </div>
  )
}

export default Videos
