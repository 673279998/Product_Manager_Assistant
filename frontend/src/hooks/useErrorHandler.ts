/**
 * Custom hook for handling errors with toast notifications
 * Automatically filters out cancelled requests
 */
import { useToast } from '../components/Toast'
import { getToastErrorMessage } from '../utils/errorHandler'

export const useErrorHandler = () => {
  const toast = useToast()

  /**
   * Show error in toast if it should be displayed
   * Automatically filters out cancelled requests
   */
  const showError = (error: unknown, fallbackMessage: string = '操作失败') => {
    const message = getToastErrorMessage(error, fallbackMessage)
    if (message) {
      toast.error(message)
    }
  }

  /**
   * Handle error with custom logic and optional toast
   */
  const handleError = (
    error: unknown,
    options?: {
      fallbackMessage?: string
      showToast?: boolean
      onError?: (error: unknown) => void
    }
  ) => {
    const { fallbackMessage = '操作失败', showToast = true, onError } = options || {}

    // Call custom error handler if provided
    if (onError) {
      onError(error)
    }

    // Show toast if enabled
    if (showToast) {
      showError(error, fallbackMessage)
    }
  }

  return {
    showError,
    handleError,
  }
}
