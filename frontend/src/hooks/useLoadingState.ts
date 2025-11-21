/**
 * Custom hook for managing loading states
 * Provides utilities for tracking async operations
 */

import { useState, useCallback, useRef, useEffect } from 'react'

interface UseLoadingStateOptions {
  /**
   * Initial loading state
   */
  initialLoading?: boolean
  
  /**
   * Minimum loading duration in milliseconds
   * Prevents flickering for fast operations
   */
  minDuration?: number
  
  /**
   * Callback when loading starts
   */
  onLoadingStart?: () => void
  
  /**
   * Callback when loading ends
   */
  onLoadingEnd?: () => void
}

export const useLoadingState = (options: UseLoadingStateOptions = {}) => {
  const {
    initialLoading = false,
    minDuration = 0,
    onLoadingStart,
    onLoadingEnd
  } = options

  const [isLoading, setIsLoading] = useState(initialLoading)
  const loadingStartTimeRef = useRef<number | null>(null)
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  // Cleanup timeout on unmount
  useEffect(() => {
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current)
      }
    }
  }, [])

  /**
   * Start loading
   */
  const startLoading = useCallback(() => {
    setIsLoading(true)
    loadingStartTimeRef.current = Date.now()
    onLoadingStart?.()
  }, [onLoadingStart])

  /**
   * Stop loading (with minimum duration enforcement)
   */
  const stopLoading = useCallback(() => {
    if (minDuration > 0 && loadingStartTimeRef.current) {
      const elapsed = Date.now() - loadingStartTimeRef.current
      const remaining = minDuration - elapsed

      if (remaining > 0) {
        timeoutRef.current = setTimeout(() => {
          setIsLoading(false)
          loadingStartTimeRef.current = null
          onLoadingEnd?.()
        }, remaining)
        return
      }
    }

    setIsLoading(false)
    loadingStartTimeRef.current = null
    onLoadingEnd?.()
  }, [minDuration, onLoadingEnd])

  /**
   * Wrap an async function with loading state
   */
  const withLoading = useCallback(
    async <T,>(asyncFn: () => Promise<T>): Promise<T> => {
      startLoading()
      try {
        const result = await asyncFn()
        return result
      } finally {
        stopLoading()
      }
    },
    [startLoading, stopLoading]
  )

  /**
   * Reset loading state
   */
  const reset = useCallback(() => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current)
      timeoutRef.current = null
    }
    setIsLoading(false)
    loadingStartTimeRef.current = null
  }, [])

  return {
    isLoading,
    startLoading,
    stopLoading,
    withLoading,
    reset
  }
}

/**
 * Hook for managing multiple loading states
 */
export const useMultipleLoadingStates = () => {
  const [loadingStates, setLoadingStates] = useState<Record<string, boolean>>({})

  const setLoading = useCallback((key: string, loading: boolean) => {
    setLoadingStates(prev => ({
      ...prev,
      [key]: loading
    }))
  }, [])

  const isLoading = useCallback((key: string) => {
    return loadingStates[key] || false
  }, [loadingStates])

  const isAnyLoading = useCallback(() => {
    return Object.values(loadingStates).some(loading => loading)
  }, [loadingStates])

  const reset = useCallback((key?: string) => {
    if (key) {
      setLoadingStates(prev => {
        const newState = { ...prev }
        delete newState[key]
        return newState
      })
    } else {
      setLoadingStates({})
    }
  }, [])

  return {
    loadingStates,
    setLoading,
    isLoading,
    isAnyLoading,
    reset
  }
}
