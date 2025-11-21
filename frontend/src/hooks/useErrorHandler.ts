/**
 * Custom hook for error handling
 * Provides utilities for handling errors with toast notifications
 */

import { useCallback } from 'react'
import { useToast } from '../components/Toast'
import { getErrorMessage, logError, isRetryableError } from '../utils/errorHandler'

interface UseErrorHandlerOptions {
  /**
   * Context string for error logging
   */
  context?: string
  
  /**
   * Whether to show toast notification
   */
  showToast?: boolean
  
  /**
   * Custom error message override
   */
  customMessage?: string
  
  /**
   * Toast duration in milliseconds
   */
  toastDuration?: number
  
  /**
   * Callback to execute after error is handled
   */
  onError?: (error: unknown) => void
}

export const useErrorHandler = (options: UseErrorHandlerOptions = {}) => {
  const {
    context,
    showToast = true,
    customMessage,
    toastDuration = 5000,
    onError
  } = options

  const toast = useToast()

  /**
   * Handle error with logging and optional toast notification
   */
  const handleError = useCallback(
    (error: unknown, overrideOptions?: Partial<UseErrorHandlerOptions>) => {
      // Merge options
      const finalOptions = { ...options, ...overrideOptions }
      
      // Log error
      logError(error, finalOptions.context || context)

      // Get error message
      const message = finalOptions.customMessage || customMessage || getErrorMessage(error)

      // Show toast if enabled
      if (finalOptions.showToast !== false && showToast) {
        const retryable = isRetryableError(error)
        const finalMessage = retryable ? `${message} 请稍后重试。` : message
        
        toast.error(finalMessage, finalOptions.toastDuration || toastDuration)
      }

      // Call custom error handler
      if (finalOptions.onError) {
        finalOptions.onError(error)
      } else if (onError) {
        onError(error)
      }

      return message
    },
    [context, showToast, customMessage, toastDuration, onError, toast]
  )

  /**
   * Handle error silently (no toast, only logging)
   */
  const handleErrorSilently = useCallback(
    (error: unknown) => {
      logError(error, context)
      if (onError) {
        onError(error)
      }
    },
    [context, onError]
  )

  /**
   * Create an error handler for async operations
   */
  const createAsyncErrorHandler = useCallback(
    <T extends (...args: any[]) => Promise<any>>(
      asyncFn: T,
      errorOptions?: UseErrorHandlerOptions
    ): T => {
      return (async (...args: Parameters<T>) => {
        try {
          return await asyncFn(...args)
        } catch (error) {
          handleError(error, errorOptions)
          throw error
        }
      }) as T
    },
    [handleError]
  )

  return {
    handleError,
    handleErrorSilently,
    createAsyncErrorHandler
  }
}

/**
 * Hook for handling errors in React Query mutations
 */
export const useQueryErrorHandler = (context?: string) => {
  const { handleError } = useErrorHandler({ context })

  return {
    onError: handleError
  }
}
