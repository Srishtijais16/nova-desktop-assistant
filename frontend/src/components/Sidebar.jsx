import { NavLink } from 'react-router-dom'
import { MessageSquare, Calendar, Settings, Mic, MicOff } from 'lucide-react'
import { useEffect, useState } from 'react'
import wsService from '../services/websocket'

export default function Sidebar() {
  const [isListening, setIsListening] = useState(false)

  useEffect(() => {
    const onStarted = () => setIsListening(true)
    const onStopped = () => setIsListening(false)
    const onError = () => setIsListening(false)

    wsService.on('listening_started', onStarted)
    wsService.on('listening_stopped', onStopped)
    wsService.on('error', onError)

    return () => {
      wsService.off('listening_started', onStarted)
      wsService.off('listening_stopped', onStopped)
      wsService.off('error', onError)
    }
  }, [])

  const toggleListening = () => {
    if (isListening) {
      wsService.stopListening()
    } else {
      wsService.startListening()
    }
  }

  const navItems = [
    { path: '/', icon: MessageSquare, label: 'Chat' },
    { path: '/calendar', icon: Calendar, label: 'Calendar' },
    { path: '/settings', icon: Settings, label: 'Settings' },
  ]

  return (
    <div className="w-64 bg-white shadow-lg flex flex-col">
      {/* Header */}
      <div className="p-6 border-b">
        <h1 className="text-2xl font-bold text-primary-600">Jarvis</h1>
        <p className="text-sm text-gray-500">AI Assistant</p>
      </div>

      {/* Voice Control */}
      <div className="p-4 border-b">
        <button
          onClick={toggleListening}
          className={`w-full flex items-center justify-center gap-2 py-3 rounded-lg transition-colors ${
            isListening
              ? 'bg-red-500 hover:bg-red-600 text-white'
              : 'bg-primary-600 hover:bg-primary-700 text-white'
          }`}
        >
          {isListening ? <MicOff size={20} /> : <Mic size={20} />}
          {isListening ? 'Stop Listening' : 'Start Voice'}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4">
        <ul className="space-y-2">
          {navItems.map((item) => (
            <li key={item.path}>
              <NavLink
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                    isActive
                      ? 'bg-primary-100 text-primary-700 font-medium'
                      : 'text-gray-700 hover:bg-gray-100'
                  }`
                }
              >
                <item.icon size={20} />
                {item.label}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {/* Footer */}
      <div className="p-4 border-t text-center text-xs text-gray-500">
        <p>Powered by Groq AI</p>
        <p>v1.0.0</p>
      </div>
    </div>
  )
}
