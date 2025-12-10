/**
 * Centralized API client with interceptors, error handling, and retry logic
 */
import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig, AxiosResponse } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

// Request cancellation tracking
const pendingRequests = new Map<string, AbortController>()

/**
 * Generate a unique key for request cancellation
 */
const generateRequestKey = (config: InternalAxiosRequestConfig): string => {
  return `${config.method}:${config.url}:${JSON.stringify(config.params || {})}`
}

/**
 * Create axios instance with default configuration
 */
const createApiClient = (): AxiosInstance => {
  const client = axios.create({
    baseURL: API_BASE_URL,
    timeout: 300000, // 300 seconds (5 minutes) for long-running AI operations
    headers: {
      'Content-Type': 'application/json'
    }
  })

  // Request interceptor
  client.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      // Add request cancellation support
      const requestKey = generateRequestKey(config)
      
      // Cancel previous request with same key if exists
      if (pendingRequests.has(requestKey)) {
        const controller = pendingRequests.get(requestKey)
        controller?.abort()
        pendingRequests.delete(requestKey)
      }

      // Create new abort controller for this request
      const controller = new AbortController()
      config.signal = controller.signal
      pendingRequests.set(requestKey, controller)

      // Add timestamp for request tracking
      config.metadata = { startTime: new Date().getTime() }

      return config
    },
    (error: AxiosError) => {
      return Promise.reject(error)
    }
  )

  // Response interceptor
  client.interceptors.response.use(
    (response: AxiosResponse) => {
      // Remove from pending requests
      const requestKey = generateRequestKey(response.config as InternalAxiosRequestConfig)
      pendingRequests.delete(requestKey)

      // Log response time in development
      if (import.meta.env.DEV && response.config.metadata?.startTime) {
        const duration = new Date().getTime() - response.config.metadata.startTime
        console.log(`[API] ${response.config.method?.toUpperCase()} ${response.config.url} - ${duration}ms`)
      }

      return response
    },
    async (error: AxiosError) => {
      const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean; _retryCount?: number }

      // Remove from pending requests
      if (originalRequest) {
        const requestKey = generateRequestKey(originalRequest)
        pendingRequests.delete(requestKey)
      }

      // Handle request cancellation - don't show error to user
      if (axios.isCancel(error) || error.code === 'ERR_CANCELED' || error.message?.includes('cancel')) {
        // console.log('[API] Request cancelled:', error.message)
        // Return a special error that won't be displayed to the user
        const cancelError = new Error('Request cancelled')
        ;(cancelError as any).isCancelled = true
        ;(cancelError as any).code = 'ERR_CANCELED'
        return Promise.reject(cancelError)
      }

      // Retry logic for network errors and 5xx errors
      const shouldRetry = (
        error.code === 'ECONNABORTED' ||
        error.code === 'ERR_NETWORK' ||
        (error.response && error.response.status >= 500)
      )

      if (shouldRetry && originalRequest && !originalRequest._retry) {
        originalRequest._retryCount = originalRequest._retryCount || 0

        // Retry up to 3 times
        if (originalRequest._retryCount < 3) {
          originalRequest._retryCount++
          originalRequest._retry = true

          // Exponential backoff: 1s, 2s, 4s
          const delay = Math.pow(2, originalRequest._retryCount - 1) * 1000
          
          console.log(`[API] Retrying request (${originalRequest._retryCount}/3) after ${delay}ms`)
          
          await new Promise(resolve => setTimeout(resolve, delay))

          // Create new abort controller for retry
          const controller = new AbortController()
          originalRequest.signal = controller.signal
          const requestKey = generateRequestKey(originalRequest)
          pendingRequests.set(requestKey, controller)

          return client(originalRequest)
        }
      }

      // Enhanced error handling
      const enhancedError = enhanceError(error)
      
      // Log error in development
      if (import.meta.env.DEV) {
        console.error('[API Error]', {
          url: originalRequest?.url,
          method: originalRequest?.method,
          status: error.response?.status,
          message: enhancedError.message,
          data: error.response?.data
        })
      }

      return Promise.reject(enhancedError)
    }
  )

  return client
}

/**
 * Enhanced error object with user-friendly messages
 */
interface EnhancedError extends Error {
  status?: number
  code?: string
  data?: any
  isNetworkError?: boolean
  isTimeout?: boolean
  isServerError?: boolean
  isClientError?: boolean
}

/**
 * Enhance error with additional information and user-friendly messages
 */
const enhanceError = (error: AxiosError): EnhancedError => {
  const enhanced: EnhancedError = new Error()
  
  // Network error
  if (!error.response) {
    enhanced.message = error.code === 'ECONNABORTED' 
      ? '请求超时，请检查网络连接或稍后重试'
      : '网络连接失败，请检查网络设置'
    enhanced.isNetworkError = true
    enhanced.isTimeout = error.code === 'ECONNABORTED'
    enhanced.code = error.code
    return enhanced
  }

  // Server responded with error
  const status = error.response.status
  const data = error.response.data as any

  enhanced.status = status
  enhanced.data = data
  enhanced.isServerError = status >= 500
  enhanced.isClientError = status >= 400 && status < 500

  // Extract error message from response
  if (data?.message) {
    enhanced.message = data.message
  } else if (data?.detail) {
    // FastAPI validation errors
    if (Array.isArray(data.detail)) {
      enhanced.message = data.detail.map((err: any) => err.msg).join(', ')
    } else {
      enhanced.message = data.detail
    }
  } else {
    // Default messages based on status code
    switch (status) {
      case 400:
        enhanced.message = '请求参数错误'
        break
      case 401:
        enhanced.message = '未授权，请检查API密钥配置'
        break
      case 403:
        enhanced.message = '禁止访问'
        break
      case 404:
        enhanced.message = '请求的资源不存在'
        break
      case 409:
        enhanced.message = '资源冲突'
        break
      case 422:
        enhanced.message = '数据验证失败'
        break
      case 429:
        enhanced.message = '请求过于频繁，请稍后重试'
        break
      case 500:
        enhanced.message = '服务器内部错误'
        break
      case 502:
        enhanced.message = '网关错误'
        break
      case 503:
        enhanced.message = '服务暂时不可用'
        break
      case 504:
        enhanced.message = '网关超时'
        break
      default:
        enhanced.message = `请求失败 (${status})`
    }
  }

  return enhanced
}

/**
 * Cancel a specific request
 */
export const cancelRequest = (method: string, url: string, params?: any): void => {
  const key = `${method}:${url}:${JSON.stringify(params || {})}`
  const controller = pendingRequests.get(key)
  if (controller) {
    controller.abort()
    pendingRequests.delete(key)
  }
}

/**
 * Cancel all pending requests
 */
export const cancelAllRequests = (): void => {
  pendingRequests.forEach((controller) => {
    controller.abort()
  })
  pendingRequests.clear()
}

/**
 * Get count of pending requests
 */
export const getPendingRequestsCount = (): number => {
  return pendingRequests.size
}

// Create and export the API client instance
const apiClient = createApiClient()

export default apiClient

// Type augmentation for axios config
declare module 'axios' {
  export interface InternalAxiosRequestConfig {
    metadata?: {
      startTime: number
    }
  }
}
