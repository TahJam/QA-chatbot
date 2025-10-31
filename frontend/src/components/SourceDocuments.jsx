import { ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'

export default function SourceDocuments({ sources }) {
  const [expanded, setExpanded] = useState(false)

  if (!sources || sources.length === 0) {
    return null
  }

  return (
    <div className="mt-4 border-t border-gray-200 pt-4">
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex items-center gap-2 text-sm font-medium text-gray-700 hover:text-gray-900"
      >
        {expanded ? (
          <ChevronUp className="w-4 h-4" />
        ) : (
          <ChevronDown className="w-4 h-4" />
        )}
        Sources ({sources.length})
      </button>

      {expanded && (
        <div className="mt-3 space-y-2">
          {sources.map((source, index) => (
            <div key={index} className="bg-gray-50 p-3 rounded text-xs text-gray-600 max-h-24 overflow-y-auto">
              <p className="font-medium text-gray-700 mb-1">Source {index + 1}</p>
              <p className="line-clamp-3">{source.content}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
