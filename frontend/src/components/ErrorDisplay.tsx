import React from 'react'
import { Button } from './Button'

interface ErrorDisplayProps {
  title?: string
  message: string
  onRetry?: () => void
  fullScreen?: boolean
}

export const ErrorDisplay: React.FC<ErrorDisplayProps> = ({
  title = '出错了',
  message,
  onRetry,
  fullScreen = false
}) => {
  const content = (
    <div className="flex flex-col items-center justify-center text-center">
      <div className="rounded-full bg-red-100 p-3 mb-4">
        <svg
          className="h-8 w-8 text-red-600"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
      </div>
      <h3 className="text-lg font-semibold text-gray-900 mb-2">{title}</h3>
      <p className="text-sm text-gray-600 mb-4 max-w-md">{message}</p>
      {onRetry && (
        <Button onClick={onRetry} variant="primary">
          重试
        </Button>
      )}
    </div>
  )

  if (fullScreen) {
    return (
      <div className="fixed inset-0 bg-white flex items-center justify-center z-50">
        {content}
      </div>
    )
  }

  return (
    <div className="p-8">
      {content}
    </div>
  )
}
