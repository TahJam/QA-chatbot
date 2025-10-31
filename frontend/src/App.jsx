import { useState, useEffect } from 'react'
import UploadPage from './pages/UploadPage'
import ChatPage from './pages/ChatPage'
import LoadingSpinner from './components/LoadingSpinner'
import { healthCheck } from './api/client'

export default function App() {
  const [currentPage, setCurrentPage] = useState('upload')
  const [sessionId, setSessionId] = useState(null)
  const [serverReady, setServerReady] = useState(false)
  const [serverError, setServerError] = useState(false)

  useEffect(() => {
    // Check if backend server is ready
    const checkServer = async () => {
      try {
        await healthCheck()
        setServerReady(true)
        setServerError(false)
      } catch (err) {
        setServerError(true)
        // Retry after 2 seconds
        setTimeout(checkServer, 2000)
      }
    }

    checkServer()
  }, [])

  const handleSessionCreated = (newSessionId) => {
    setSessionId(newSessionId)
    setCurrentPage('chat')
  }

  const handleSessionEnd = () => {
    setSessionId(null)
    setCurrentPage('upload')
  }

  if (!serverReady) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-lg p-8 max-w-md w-full">
          {serverError ? (
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-4">Connection Error</h2>
              <p className="text-gray-600 mb-4">
                Unable to connect to the backend server. Make sure it's running on http://localhost:8000
              </p>
              <p className="text-sm text-gray-500">
                To start the backend, run: <code className="bg-gray-100 px-2 py-1 rounded">python -m backend.main</code>
              </p>
            </div>
          ) : (
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-4">Connecting...</h2>
              <LoadingSpinner message="Waiting for backend server..." />
            </div>
          )}
        </div>
      </div>
    )
  }

  return (
    <div className="h-screen">
      {currentPage === 'upload' ? (
        <UploadPage onSessionCreated={handleSessionCreated} />
      ) : (
        <ChatPage sessionId={sessionId} onSessionEnd={handleSessionEnd} />
      )}
    </div>
  )
}
