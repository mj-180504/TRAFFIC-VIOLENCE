import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { Upload as UploadIcon, FileVideo, CheckCircle, AlertCircle } from 'lucide-react'
import { videosApi } from '../api/client'

function Upload() {
  const navigate = useNavigate()
  const fileInputRef = useRef(null)
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState(null)
  const [dragActive, setDragActive] = useState(false)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    setError(null)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const selectedFile = e.dataTransfer.files[0]
      validateAndSetFile(selectedFile)
    }
  }

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0])
    }
  }

  const validateAndSetFile = (selectedFile) => {
    const allowedTypes = ['video/mp4', 'video/avi', 'video/quicktime', 'video/x-matroska', 'video/webm']
    const allowedExtensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
    const extension = selectedFile.name.toLowerCase().slice(selectedFile.name.lastIndexOf('.'))

    if (!allowedExtensions.includes(extension)) {
      setError('Invalid file type. Please upload MP4, AVI, MOV, MKV, or WebM files.')
      return
    }

    if (selectedFile.size > 500 * 1024 * 1024) {
      setError('File too large. Maximum size is 500MB.')
      return
    }

    setFile(selectedFile)
    setError(null)
  }

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setProgress(0)
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await videosApi.upload(formData, (uploadProgress) => {
        setProgress(Math.round((uploadProgress.loaded / uploadProgress.total) * 100))
      })

      navigate(`/videos/${response.data.id}`)
    } catch (err) {
      console.error('Upload error:', err)
      setError(err.message || err.response?.data?.detail || 'Upload failed. Please try again.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Upload Traffic Video</h1>
        <p className="text-gray-500 mt-1">Upload CCTV footage for wrong-way detection analysis</p>
      </div>

      {/* Upload Zone */}
      <div 
        className={`drop-zone ${dragActive ? 'active' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          className="hidden"
          accept=".mp4,.avi,.mov,.mkv,.webm"
          onChange={handleFileSelect}
        />

        {file ? (
          <div className="flex items-center justify-center gap-4">
            <FileVideo className="w-12 h-12 text-primary" />
            <div className="text-left">
              <p className="font-medium text-gray-900">{file.name}</p>
              <p className="text-sm text-gray-500">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
            </div>
            <button 
              onClick={(e) => {
                e.stopPropagation()
                setFile(null)
              }}
              className="ml-4 text-gray-400 hover:text-gray-600"
            >
              Change
            </button>
          </div>
        ) : (
          <>
            <UploadIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 font-medium">
              Drag and drop your video here
            </p>
            <p className="text-gray-400 text-sm mt-2">
              or click to browse • MP4, AVI, MOV, MKV, WebM (max 500MB)
            </p>
          </>
        )}
      </div>

      {/* Error Message */}
      {error && (
        <div className="flex items-center gap-2 p-4 bg-red-50 text-red-700 rounded-lg">
          <AlertCircle className="w-5 h-5" />
          <p>{error}</p>
        </div>
      )}

      {/* Upload Progress */}
      {uploading && (
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-gray-600">Uploading...</span>
            <span className="font-medium text-primary">{progress}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-primary h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Upload Button */}
      {file && !uploading && (
        <button
          onClick={handleUpload}
          className="btn btn-primary w-full py-3 flex items-center justify-center gap-2"
        >
          <UploadIcon className="w-5 h-5" />
          Start Processing
        </button>
      )}

      {/* Info Card */}
      <div className="bg-blue-50 p-4 rounded-lg">
        <h3 className="font-medium text-blue-900 mb-2">How it works</h3>
        <ul className="text-sm text-blue-800 space-y-1">
          <li>1. Upload your traffic CCTV video</li>
          <li>2. Our AI will analyze the video for wrong-way driving</li>
          <li>3. Detected violations will appear in the Violations page</li>
          <li>4. Review and confirm each violation</li>
        </ul>
      </div>
    </div>
  )
}

export default Upload
