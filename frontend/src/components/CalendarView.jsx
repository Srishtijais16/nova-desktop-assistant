import { useState, useEffect, useCallback } from 'react'
import { Calendar as CalendarIcon, Plus, Trash2 } from 'lucide-react'
import wsService from '../services/websocket'

export default function CalendarView() {
  const [events, setEvents] = useState([])
  const [showAddEvent, setShowAddEvent] = useState(false)
  const [newEvent, setNewEvent] = useState({ title: '', date: '', time: '' })

  const loadEvents = useCallback(() => {
    wsService.sendQuery('What tasks do I have?')
  }, [])

  useEffect(() => {
    // Load events when the view mounts
    loadEvents()

    const handleResponse = (payload) => {
      if (payload.intent !== 'calendar') return

      if (payload.action === 'list_events' && payload.data?.events) {
        setEvents(payload.data.events)
      } else if (
        (payload.action === 'add_event' || payload.action === 'delete_event') &&
        payload.data?.success
      ) {
        // Refresh the list after a successful add or delete
        loadEvents()
      }
    }

    wsService.on('response', handleResponse)
    return () => wsService.off('response', handleResponse)
  }, [loadEvents])

  const handleAddEvent = (e) => {
    e.preventDefault()
    const eventText = `Add ${newEvent.title} on ${newEvent.date} at ${newEvent.time}`
    wsService.sendQuery(eventText)
    setNewEvent({ title: '', date: '', time: '' })
    setShowAddEvent(false)
  }

  const handleDeleteEvent = (eventTitle) => {
    wsService.sendQuery(`Delete event ${eventTitle}`)
  }

  const formatDateTime = (isoString) => {
    if (!isoString) return ''
    try {
      const d = new Date(isoString)
      return d.toLocaleString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      })
    } catch {
      return isoString
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="bg-white shadow-sm px-6 py-4 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-800">Calendar & Tasks</h2>
          <p className="text-sm text-gray-500">Manage your schedule</p>
        </div>
        <button
          onClick={() => setShowAddEvent(!showAddEvent)}
          className="btn btn-primary flex items-center gap-2"
        >
          <Plus size={20} />
          Add Event
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-6">
        {/* Add Event Form */}
        {showAddEvent && (
          <div className="card mb-6">
            <h3 className="text-lg font-semibold mb-4">Add New Event</h3>
            <form onSubmit={handleAddEvent} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Event Title
                </label>
                <input
                  type="text"
                  value={newEvent.title}
                  onChange={(e) =>
                    setNewEvent({ ...newEvent, title: e.target.value })
                  }
                  className="input"
                  placeholder="Team meeting"
                  required
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Date
                  </label>
                  <input
                    type="date"
                    value={newEvent.date}
                    onChange={(e) =>
                      setNewEvent({ ...newEvent, date: e.target.value })
                    }
                    className="input"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Time
                  </label>
                  <input
                    type="time"
                    value={newEvent.time}
                    onChange={(e) =>
                      setNewEvent({ ...newEvent, time: e.target.value })
                    }
                    className="input"
                    required
                  />
                </div>
              </div>
              <div className="flex gap-3">
                <button type="submit" className="btn btn-primary">
                  Add Event
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddEvent(false)}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Events List */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">Upcoming Events</h3>
            <button
              onClick={loadEvents}
              className="text-sm text-primary-600 hover:text-primary-700"
            >
              Refresh
            </button>
          </div>

          {events.length === 0 ? (
            <div className="text-center py-12">
              <CalendarIcon size={48} className="mx-auto text-gray-300 mb-4" />
              <p className="text-gray-500">No events scheduled</p>
              <p className="text-sm text-gray-400 mt-1">
                Add an event or ask Jarvis to manage your calendar
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {events.map((event) => (
                <div
                  key={event.id}
                  className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:border-primary-500 transition-colors"
                >
                  <div>
                    <h4 className="font-medium text-gray-800">{event.title}</h4>
                    <p className="text-sm text-gray-500">
                      {formatDateTime(event.start_time)}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDeleteEvent(event.title)}
                    className="text-red-500 hover:text-red-700"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="mt-6 grid grid-cols-3 gap-4">
          <button
            onClick={() => wsService.sendQuery('What tasks do I have today?')}
            className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors"
          >
            <p className="font-medium text-gray-700">Today's Tasks</p>
          </button>
          <button
            onClick={() => wsService.sendQuery('What tasks do I have tomorrow?')}
            className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors"
          >
            <p className="font-medium text-gray-700">Tomorrow's Tasks</p>
          </button>
          <button
            onClick={() => wsService.sendQuery('What tasks do I have this week?')}
            className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors"
          >
            <p className="font-medium text-gray-700">This Week</p>
          </button>
        </div>
      </div>
    </div>
  )
}
