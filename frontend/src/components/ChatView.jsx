import { useState, useEffect, useRef } from 'react'
import { Send, Loader, User, Bot, Mail, X } from 'lucide-react'
import wsService from '../services/websocket'

export default function ChatView() {
  const [messages, setMessages] = useState([])
  const [inputText, setInputText] = useState('')
  const [isProcessing, setIsProcessing] = useState(false)
  const [showEmailComposer, setShowEmailComposer] = useState(false)
  const [emailRecipient, setEmailRecipient] = useState('')
  const [emailSubject, setEmailSubject] = useState('Message from Jarvis')
  const [emailBody, setEmailBody] = useState('')
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  useEffect(() => {
    // Listen for responses
    const handleResponse = (payload) => {
      setMessages((prev) => [
        ...prev,
        {
          type: 'assistant',
          text: payload.response,
          intent: payload.intent,
          timestamp: new Date(),
        },
      ])
      setIsProcessing(false)
    }

    const handleProcessing = (payload) => {
      setIsProcessing(true)
    }

    const handleVoiceTranscript = (payload) => {
      if (!payload?.text) return

      setMessages((prev) => [
        ...prev,
        {
          type: 'user',
          text: payload.text,
          timestamp: new Date(),
        },
      ])
      setIsProcessing(true)
    }

    const handleError = (payload) => {
      setMessages((prev) => [
        ...prev,
        {
          type: 'error',
          text: payload.message || 'An error occurred',
          timestamp: new Date(),
        },
      ])
      setIsProcessing(false)
    }

    wsService.on('response', handleResponse)
    wsService.on('processing', handleProcessing)
    wsService.on('voice_transcript', handleVoiceTranscript)
    wsService.on('error', handleError)

    return () => {
      wsService.off('response', handleResponse)
      wsService.off('processing', handleProcessing)
      wsService.off('voice_transcript', handleVoiceTranscript)
      wsService.off('error', handleError)
    }
  }, [])

  const handleSendMessage = (e) => {
    e.preventDefault()

    if (!inputText.trim() || isProcessing) return

    // Add user message to chat
    setMessages((prev) => [
      ...prev,
      {
        type: 'user',
        text: inputText,
        timestamp: new Date(),
      },
    ])

    // Send to backend
    wsService.sendQuery(inputText)

    // Clear input
    setInputText('')
    setIsProcessing(true)
  }

  const handleSendEmail = (e) => {
    e.preventDefault()

    if (!emailRecipient.trim() || !emailBody.trim() || isProcessing) return

    const preview = `Send email to ${emailRecipient} | Subject: ${emailSubject} | Message: ${emailBody}`
    setMessages((prev) => [
      ...prev,
      {
        type: 'user',
        text: preview,
        timestamp: new Date(),
      },
    ])

    wsService.sendEmail(emailRecipient.trim(), emailSubject.trim(), emailBody.trim())
    setIsProcessing(true)
    setShowEmailComposer(false)
    setEmailBody('')
  }

  const formatTime = (date) => {
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="bg-white shadow-sm px-6 py-4">
        <h2 className="text-2xl font-bold text-gray-800">Chat with Jarvis</h2>
        <p className="text-sm text-gray-500">Ask me anything!</p>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center mt-12">
            <Bot size={64} className="mx-auto text-gray-300 mb-4" />
            <h3 className="text-xl font-semibold text-gray-600 mb-2">
              Hello! I'm Jarvis
            </h3>
            <p className="text-gray-500">
              I can help you with browser automation, calendar management,
              <br />
              file searching, system information, and more!
            </p>
            <div className="mt-8 grid grid-cols-2 gap-4 max-w-2xl mx-auto">
              <button
                onClick={() => setInputText('Open YouTube')}
                className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              >
                <p className="font-medium text-gray-700">Open YouTube</p>
                <p className="text-sm text-gray-500">Browse the web</p>
              </button>
              <button
                onClick={() => setInputText('What tasks do I have today?')}
                className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              >
                <p className="font-medium text-gray-700">Check my tasks</p>
                <p className="text-sm text-gray-500">Calendar management</p>
              </button>
              <button
                onClick={() => setInputText('Show my projects')}
                className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              >
                <p className="font-medium text-gray-700">Show my projects</p>
                <p className="text-sm text-gray-500">VS Code integration</p>
              </button>
              <button
                onClick={() => setInputText('Check battery')}
                className="p-4 border-2 border-gray-200 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors text-left"
              >
                <p className="font-medium text-gray-700">Check battery</p>
                <p className="text-sm text-gray-500">System information</p>
              </button>
            </div>
          </div>
        ) : (
          <>
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex gap-3 ${
                  message.type === 'user' ? 'justify-end' : 'justify-start'
                }`}
              >
                {message.type === 'assistant' && (
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center">
                      <Bot size={18} className="text-white" />
                    </div>
                  </div>
                )}

                <div
                  className={`max-w-2xl ${
                    message.type === 'user'
                      ? 'bg-primary-600 text-white'
                      : message.type === 'error'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-white text-gray-800'
                  } rounded-lg px-4 py-3 shadow-sm`}
                >
                  <p className="whitespace-pre-wrap">{message.text}</p>
                  <p
                    className={`text-xs mt-1 ${
                      message.type === 'user'
                        ? 'text-primary-100'
                        : 'text-gray-400'
                    }`}
                  >
                    {formatTime(message.timestamp)}
                  </p>
                </div>

                {message.type === 'user' && (
                  <div className="flex-shrink-0">
                    <div className="w-8 h-8 rounded-full bg-gray-300 flex items-center justify-center">
                      <User size={18} className="text-gray-600" />
                    </div>
                  </div>
                )}
              </div>
            ))}

            {isProcessing && (
              <div className="flex gap-3 justify-start">
                <div className="flex-shrink-0">
                  <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center">
                    <Bot size={18} className="text-white" />
                  </div>
                </div>
                <div className="bg-white rounded-lg px-4 py-3 shadow-sm">
                  <div className="flex items-center gap-2">
                    <Loader size={16} className="animate-spin text-primary-600" />
                    <span className="text-gray-500">Jarvis is thinking...</span>
                  </div>
                </div>
              </div>
            )}
          </>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="bg-white border-t px-6 py-4">
        <div className="flex items-center justify-between mb-3">
          <button
            type="button"
            onClick={() => setShowEmailComposer((prev) => !prev)}
            className="btn btn-secondary flex items-center gap-2"
            disabled={isProcessing}
          >
            <Mail size={16} />
            {showEmailComposer ? 'Hide Email Composer' : 'Compose Email'}
          </button>
        </div>

        {showEmailComposer && (
          <form onSubmit={handleSendEmail} className="mb-4 border rounded-lg p-3 space-y-3 bg-gray-50">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <input
                type="email"
                value={emailRecipient}
                onChange={(e) => setEmailRecipient(e.target.value)}
                placeholder="Recipient email (e.g. alex@example.com)"
                className="input"
                required
                disabled={isProcessing}
              />
              <input
                type="text"
                value={emailSubject}
                onChange={(e) => setEmailSubject(e.target.value)}
                placeholder="Subject"
                className="input"
                disabled={isProcessing}
              />
            </div>
            <textarea
              value={emailBody}
              onChange={(e) => setEmailBody(e.target.value)}
              placeholder="Email message"
              className="input min-h-[96px]"
              required
              disabled={isProcessing}
            />
            <div className="flex gap-2 justify-end">
              <button
                type="button"
                onClick={() => setShowEmailComposer(false)}
                className="btn btn-secondary flex items-center gap-2"
                disabled={isProcessing}
              >
                <X size={16} />
                Cancel
              </button>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={!emailRecipient.trim() || !emailBody.trim() || isProcessing}
              >
                Send Email
              </button>
            </div>
          </form>
        )}

        <form onSubmit={handleSendMessage} className="flex gap-3">
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Type your message..."
            className="input flex-1"
            disabled={isProcessing}
          />
          <button
            type="submit"
            disabled={!inputText.trim() || isProcessing}
            className="btn btn-primary px-6 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send size={20} />
          </button>
        </form>
      </div>
    </div>
  )
}
