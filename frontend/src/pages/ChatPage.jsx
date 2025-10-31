import { useState, useEffect } from 'react'
import { LogOut, RotateCcw } from 'lucide-react'
import ChatHistory from '../components/ChatHistory'
import ChatInput from '../components/ChatInput'
import LoadingSpinner from '../components/LoadingSpinner'
import ErrorAlert from '../components/ErrorAlert'
import SourceDocuments from '../components/SourceDocuments'
import { sendChat, deleteSession } from '../api/client'

export default function ChatPage({ sessionId, onSessionEnd }) {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [currentSources, setCurrentSources] = useState([])

  const handleSendMessage = async (query) => {
    setError(null)
    setLoading(true)

    try {
      const response = await sendChat(sessionId, query)
      
      // Update messages with the response
      setMessages(response.message_history.map(msg => ({
        role: msg.role,
        content: msg.content
      })))
      
      // Store sources from the last response
      if (response.sources && response.sources.length > 0) {
        setCurrentSources(response.sources)
      }
    } catch (err) {
      setError(err.message || 'Failed to send message. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleEndSession = async () => {
    if (window.confirm('Are you sure you want to end this session?')) {
      try {
        await deleteSession(sessionId)
        onSessionEnd()
      } catch (err) {
        setError('Failed to end session. Please try again.')
      }
    }
  }

  const handleNewSession = () => {
    onSessionEnd()
  }

  return (
    <div className="h-screen flex flex-col bg-white">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white p-4 shadow-lg">
        <div className="max-w-4xl mx-auto flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">Q&A Chatbot</h1>
            <p className="text-blue-100 text-sm">Session: {sessionId.slice(0, 8)}...</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleNewSession}
              className="bg-blue-500 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg flex items-center gap-2 transition-colors"
            >
              <RotateCcw className="w-4 h-4" />
              New Session
            </button>
            <button
              onClick={handleEndSession}
              className="bg-red-500 hover:bg-red-700 text-white font-medium py-2 px-4 rounded-lg flex items-center gap-2 transition-colors"
            >
              <LogOut className="w-4 h-4" />
              End Session
            </button>
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Messages */}
        <ChatHistory messages={messages} />

        {/* Sources */}
        {currentSources.length > 0 && (
          <div className="px-4 pb-2 max-w-4xl mx-auto w-full">
            <SourceDocuments sources={currentSources} />
          </div>
        )}

        {/* Error Alert */}
        {error && (
          <div className="px-4 pb-2 max-w-4xl mx-auto w-full">
            <ErrorAlert message={error} onClose={() => setError(null)} />
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="px-4 pb-2">
            <LoadingSpinner message="Processing your question..." />
          </div>
        )}
      </div>

      {/* Input Area */}
      <ChatInput onSendMessage={handleSendMessage} disabled={loading} />
    </div>
  )
}
