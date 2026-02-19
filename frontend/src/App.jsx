import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import ChatView from './components/ChatView'
import CalendarView from './components/CalendarView'
import SettingsView from './components/SettingsView'
import wsService from './services/websocket'

function App() {
  const [connected, setConnected] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Connect to WebSocket
    wsService.connect()
      .then(() => {
        setConnected(true)
        setLoading(false)
      })
      .catch((error) => {
        console.error('Failed to connect:', error)
        setLoading(false)
      })

    // Cleanup on unmount
    return () => {
      wsService.disconnect()
    }
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Connecting to Jarvis...</p>
        </div>
      </div>
    )
  }

  if (!connected) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-100">
        <div className="card text-center">
          <h2 className="text-2xl font-bold text-red-600 mb-4">Connection Failed</h2>
          <p className="text-gray-600">Could not connect to Jarvis backend.</p>
          <p className="text-sm text-gray-500 mt-2">Make sure the backend server is running on port 8000</p>
          <button
            onClick={() => window.location.reload()}
            className="btn btn-primary mt-6"
          >
            Retry Connection
          </button>
        </div>
      </div>
    )
  }

  return (
    <Router>
      <div className="flex h-screen bg-gray-100">
        <Sidebar />
        <main className="flex-1 overflow-hidden">
          <Routes>
            <Route path="/" element={<ChatView />} />
            <Route path="/calendar" element={<CalendarView />} />
            <Route path="/settings" element={<SettingsView />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
