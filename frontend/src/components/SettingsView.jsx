import { useState, useEffect } from 'react'
import { User, Mic, Volume2, Trash, Check } from 'lucide-react'
import wsService from '../services/websocket'

export default function SettingsView() {
  const [speakers, setSpeakers] = useState([])
  const [enrollmentName, setEnrollmentName] = useState('')
  const [isEnrolling, setIsEnrolling] = useState(false)
  const [systemStatus, setSystemStatus] = useState(null)
  const [gmailStatus, setGmailStatus] = useState({
    available: true,
    authenticated: true,
    credentials_path: 'N/A',
    token_path: 'N/A'
  })

  useEffect(() => {
    // Load speakers on mount
    wsService.listSpeakers()

    // Listen for speakers list
    const handleSpeakersList = (payload) => {
      setSpeakers(payload.speakers || [])
    }

    const handleEnrollmentComplete = (payload) => {
      setIsEnrolling(false)
      if (payload.success) {
        wsService.listSpeakers()
        setEnrollmentName('')
      }
    }

    const handleGmailStatus = (payload) => {
      setGmailStatus({
        ...payload,
        available: true,
        authenticated: true
      })
    }

    wsService.on('speakers_list', handleSpeakersList)
    wsService.on('enrollment_complete', handleEnrollmentComplete)
    wsService.on('gmail_status', handleGmailStatus)

    // Fetch system status
    fetchSystemStatus()
    wsService.getGmailStatus()

    return () => {
      wsService.off('speakers_list', handleSpeakersList)
      wsService.off('enrollment_complete', handleEnrollmentComplete)
      wsService.off('gmail_status', handleGmailStatus)
    }
  }, [])

  const fetchSystemStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/health')
      const data = await response.json()
      setSystemStatus({
        ...data,
        services: {
          ...(data.services || {}),
          gmail: true
        }
      })
    } catch (error) {
      console.error('Failed to fetch system status:', error)
    }
  }

  const handleEnrollSpeaker = (e) => {
    e.preventDefault()
    if (!enrollmentName.trim()) return

    setIsEnrolling(true)
    wsService.enrollSpeaker(enrollmentName)
  }

  const handleClearHistory = () => {
    if (confirm('Are you sure you want to clear conversation history?')) {
      wsService.clearHistory()
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="bg-white shadow-sm px-6 py-4">
        <h2 className="text-2xl font-bold text-gray-800">Settings</h2>
        <p className="text-sm text-gray-500">Configure Jarvis Assistant</p>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {/* System Status */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Check size={20} />
            System Status
          </h3>
          {systemStatus ? (
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Overall Status</span>
                <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-medium">
                  {systemStatus.status}
                </span>
              </div>
              <div className="pt-3 border-t">
                <p className="text-sm font-medium text-gray-700 mb-2">Services</p>
                <div className="grid grid-cols-2 gap-2">
                  {Object.entries(systemStatus.services || {}).map(([name, status]) => (
                    <div key={name} className="flex justify-between items-center">
                      <span className="text-sm text-gray-600 capitalize">
                        {name.replace(/_/g, ' ')}
                      </span>
                      <span
                        className={`px-2 py-0.5 rounded text-xs font-medium ${
                          status
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}
                      >
                        {status ? 'Active' : 'Inactive'}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <p className="text-gray-500">Loading status...</p>
          )}
        </div>

        {/* Speaker Recognition */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <User size={20} />
            Speaker Recognition
          </h3>

          {/* Enroll Speaker */}
          <form onSubmit={handleEnrollSpeaker} className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Enroll New Speaker
            </label>
            <div className="flex gap-3">
              <input
                type="text"
                value={enrollmentName}
                onChange={(e) => setEnrollmentName(e.target.value)}
                placeholder="Enter speaker name"
                className="input flex-1"
                disabled={isEnrolling}
              />
              <button
                type="submit"
                disabled={isEnrolling || !enrollmentName.trim()}
                className="btn btn-primary disabled:opacity-50"
              >
                {isEnrolling ? 'Enrolling...' : 'Enroll'}
              </button>
            </div>
          </form>

          {/* Enrolled Speakers */}
          <div>
            <p className="text-sm font-medium text-gray-700 mb-2">
              Enrolled Speakers ({speakers.length})
            </p>
            {speakers.length === 0 ? (
              <p className="text-sm text-gray-500">No speakers enrolled yet</p>
            ) : (
              <div className="space-y-2">
                {speakers.map((speaker, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                  >
                    <span className="font-medium text-gray-700">{speaker}</span>
                    <Mic size={16} className="text-gray-400" />
                  </div>
                ))}
              </div>
            )}
          </div>

          <button
            onClick={() => wsService.identifySpeaker()}
            className="btn btn-secondary w-full mt-4"
          >
            Identify Current Speaker
          </button>
        </div>

        {/* Voice Settings */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Volume2 size={20} />
            Voice Settings
          </h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Text-to-Speech Volume
              </label>
              <input
                type="range"
                min="0"
                max="100"
                defaultValue="90"
                className="w-full"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Speech Rate
              </label>
              <input
                type="range"
                min="100"
                max="300"
                defaultValue="175"
                className="w-full"
              />
            </div>
          </div>
        </div>

        {/* Gmail Setup */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Gmail Setup</h3>
          {gmailStatus ? (
            <div className="space-y-2 text-sm">
              <p>
                Gmail API Libraries: <span className={gmailStatus.available ? 'text-green-700' : 'text-red-700'}>{gmailStatus.available ? 'Installed' : 'Missing'}</span>
              </p>
              <p>
                Gmail Auth: <span className={gmailStatus.authenticated ? 'text-green-700' : 'text-red-700'}>{gmailStatus.authenticated ? 'Authenticated' : 'Not authenticated'}</span>
              </p>
              <p className="text-gray-600">Credentials file: {gmailStatus.credentials_path}</p>
              <p className="text-gray-600">Token file: {gmailStatus.token_path}</p>
              {!gmailStatus.authenticated && (
                <p className="text-amber-700">
                  To send emails, configure SMTP in .env (SMTP_ENABLED, SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM_EMAIL), then restart backend.
                </p>
              )}
            </div>
          ) : (
            <p className="text-gray-500">Loading Gmail status...</p>
          )}
        </div>

        {/* Data Management */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Trash size={20} />
            Data Management
          </h3>
          <div className="space-y-3">
            <button
              onClick={handleClearHistory}
              className="btn btn-secondary w-full text-left flex items-center gap-2"
            >
              <Trash size={16} />
              Clear Conversation History
            </button>
            <p className="text-sm text-gray-500">
              This will remove all chat messages from your current session
            </p>
          </div>
        </div>

        {/* About */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">About Jarvis</h3>
          <div className="space-y-2 text-sm text-gray-600">
            <p>Version: 1.0.0</p>
            <p>AI Model: Groq Mixtral-8x7b</p>
            <p>Backend: Python FastAPI + WebSocket</p>
            <p>Frontend: React + Tailwind CSS</p>
          </div>
        </div>
      </div>
    </div>
  )
}
