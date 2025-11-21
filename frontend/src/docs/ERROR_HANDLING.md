# Error Handling and User Feedback System

This document describes the comprehensive error handling and user feedback system implemented in the application.

## Overview

The error handling system consists of several layers:

1. **Global Error Boundary** - Catches React component errors
2. **API Error Handling** - Centralized error handling for API calls
3. **Toast Notifications** - User-friendly error messages
4. **Loading States** - Visual feedback for async operations
5. **Error Utilities** - Helper functions for error processing

## Components

### 1. ErrorBoundary

A React Error Boundary component that catches JavaScript errors anywhere in the component tree.

**Usage:**

```tsx
import { ErrorBoundary } from './components';

function App() {
  return (
    <ErrorBoundary>
      <YourApp />
    </ErrorBoundary>
  );
}
```

**Features:**
- Catches and displays React errors
- Shows user-friendly error UI
- Provides retry and refresh options
- Shows error details in development mode
- Logs errors for debugging

**Custom Fallback:**

```tsx
<ErrorBoundary
  fallback={<CustomErrorUI />}
  onError={(error, errorInfo) => {
    // Custom error handling
    console.error('Error caught:', error);
  }}
>
  <YourComponent />
</ErrorBoundary>
```

### 2. Toast Notifications

A toast notification system for displaying temporary messages.

**Usage:**

```tsx
import { useToast } from './components/Toast';

function MyComponent() {
  const toast = useToast();

  const handleSuccess = () => {
    toast.success('操作成功！');
  };

  const handleError = () => {
    toast.error('操作失败，请重试', 5000); // 5 seconds
  };

  const handleWarning = () => {
    toast.warning('请注意！');
  };

  const handleInfo = () => {
    toast.info('提示信息');
  };

  return (
    <button onClick={handleSuccess}>Show Toast</button>
  );
}
```

**Toast Container:**

Add `<ToastContainer />` to your app root:

```tsx
import { ToastContainer } from './components';

function App() {
  return (
    <>
      <YourApp />
      <ToastContainer />
    </>
  );
}
```

### 3. ErrorDisplay

A component for displaying error messages inline.

**Usage:**

```tsx
import { ErrorDisplay } from './components';

function MyComponent() {
  const { error } = useQuery(...);

  if (error) {
    return (
      <ErrorDisplay
        title="加载失败"
        message={error.message}
        onRetry={() => refetch()}
      />
    );
  }

  return <YourContent />;
}
```

**Full Screen Error:**

```tsx
<ErrorDisplay
  title="应用错误"
  message="无法连接到服务器"
  fullScreen={true}
  onRetry={handleRetry}
/>
```

### 4. Loading Component

A loading indicator component.

**Usage:**

```tsx
import { Loading } from './components';

function MyComponent() {
  const { isLoading } = useQuery(...);

  if (isLoading) {
    return <Loading text="加载中..." />;
  }

  return <YourContent />;
}
```

## Hooks

### 1. useErrorHandler

A custom hook for handling errors with toast notifications.

**Basic Usage:**

```tsx
import { useErrorHandler } from './hooks';

function MyComponent() {
  const { handleError } = useErrorHandler({
    context: 'MyComponent',
    showToast: true
  });

  const handleSubmit = async () => {
    try {
      await someAsyncOperation();
    } catch (error) {
      handleError(error);
    }
  };

  return <button onClick={handleSubmit}>Submit</button>;
}
```

**Advanced Usage:**

```tsx
const { handleError, createAsyncErrorHandler } = useErrorHandler({
  context: 'DataFetching',
  customMessage: '数据加载失败',
  toastDuration: 5000,
  onError: (error) => {
    // Custom error handling
    console.error('Error occurred:', error);
  }
});

// Wrap async function with error handling
const fetchData = createAsyncErrorHandler(async () => {
  const response = await api.getData();
  return response;
});

// Use it
await fetchData();
```

**Silent Error Handling:**

```tsx
const { handleErrorSilently } = useErrorHandler();

try {
  await backgroundOperation();
} catch (error) {
  // Log error without showing toast
  handleErrorSilently(error);
}
```

### 2. useQueryErrorHandler

A specialized hook for React Query error handling.

**Usage:**

```tsx
import { useQueryErrorHandler } from './hooks';

function MyComponent() {
  const { onError } = useQueryErrorHandler('ProjectsPage');

  const { data } = useQuery({
    queryKey: ['projects'],
    queryFn: fetchProjects,
    onError // Automatically handles errors with toast
  });

  return <YourContent />;
}
```

### 3. useLoadingState

A hook for managing loading states with minimum duration support.

**Basic Usage:**

```tsx
import { useLoadingState } from './hooks';

function MyComponent() {
  const { isLoading, withLoading } = useLoadingState({
    minDuration: 500 // Prevent flickering
  });

  const handleSubmit = async () => {
    await withLoading(async () => {
      await saveData();
    });
  };

  return (
    <>
      {isLoading && <Loading />}
      <button onClick={handleSubmit}>Submit</button>
    </>
  );
}
```

**Manual Control:**

```tsx
const { isLoading, startLoading, stopLoading } = useLoadingState();

const handleOperation = async () => {
  startLoading();
  try {
    await operation();
  } finally {
    stopLoading();
  }
};
```

### 4. useMultipleLoadingStates

Manage multiple loading states simultaneously.

**Usage:**

```tsx
import { useMultipleLoadingStates } from './hooks';

function MyComponent() {
  const { setLoading, isLoading, isAnyLoading } = useMultipleLoadingStates();

  const handleSave = async () => {
    setLoading('save', true);
    try {
      await saveData();
    } finally {
      setLoading('save', false);
    }
  };

  const handleDelete = async () => {
    setLoading('delete', true);
    try {
      await deleteData();
    } finally {
      setLoading('delete', false);
    }
  };

  return (
    <>
      <button disabled={isLoading('save')} onClick={handleSave}>
        {isLoading('save') ? 'Saving...' : 'Save'}
      </button>
      <button disabled={isLoading('delete')} onClick={handleDelete}>
        {isLoading('delete') ? 'Deleting...' : 'Delete'}
      </button>
      {isAnyLoading() && <GlobalLoadingIndicator />}
    </>
  );
}
```

## Utilities

### Error Handler Utilities

Located in `utils/errorHandler.ts`:

**normalizeError(error: unknown): AppError**
- Converts any error type to a standardized AppError object

**getErrorMessage(error: unknown): string**
- Extracts user-friendly error message

**isNetworkError(error: unknown): boolean**
- Checks if error is a network error

**isTimeoutError(error: unknown): boolean**
- Checks if error is a timeout error

**isServerError(error: unknown): boolean**
- Checks if error is a server error (5xx)

**isClientError(error: unknown): boolean**
- Checks if error is a client error (4xx)

**isRetryableError(error: unknown): boolean**
- Checks if error should be retried

**logError(error: unknown, context?: string): void**
- Logs error to console (dev) or error service (prod)

**Example:**

```tsx
import { getErrorMessage, isRetryableError } from './utils/errorHandler';

try {
  await apiCall();
} catch (error) {
  const message = getErrorMessage(error);
  console.log(message); // User-friendly message
  
  if (isRetryableError(error)) {
    // Retry logic
  }
}
```

## API Client Error Handling

The API client (`lib/apiClient.ts`) includes:

1. **Automatic Retry** - Retries failed requests with exponential backoff
2. **Request Cancellation** - Cancels duplicate requests
3. **Enhanced Errors** - Adds user-friendly error messages
4. **Timeout Handling** - 95-second timeout with proper error messages

**Features:**
- Retries network errors and 5xx errors up to 3 times
- Exponential backoff: 1s, 2s, 4s
- Cancels previous requests with same key
- Logs request duration in development
- Provides detailed error information

## React Query Integration

The query client is configured with smart retry logic:

```typescript
// Automatically retries based on error type
retry: (failureCount, error) => {
  if (failureCount >= 2) return false;
  return isRetryableError(error);
}
```

## Best Practices

### 1. Always Handle Errors

```tsx
// ✅ Good
const { data, error } = useQuery(...);
if (error) {
  return <ErrorDisplay message={error.message} />;
}

// ❌ Bad
const { data } = useQuery(...);
// No error handling
```

### 2. Use Error Boundaries for Component Errors

```tsx
// ✅ Good
<ErrorBoundary>
  <ComplexComponent />
</ErrorBoundary>

// ❌ Bad
<ComplexComponent /> // Unhandled errors crash the app
```

### 3. Provide User Feedback

```tsx
// ✅ Good
const toast = useToast();
try {
  await saveData();
  toast.success('保存成功！');
} catch (error) {
  toast.error('保存失败，请重试');
}

// ❌ Bad
try {
  await saveData();
} catch (error) {
  // Silent failure
}
```

### 4. Use Loading States

```tsx
// ✅ Good
const { isLoading, withLoading } = useLoadingState();
const handleSubmit = () => withLoading(async () => {
  await saveData();
});

// ❌ Bad
const handleSubmit = async () => {
  await saveData(); // No loading indicator
};
```

### 5. Context-Specific Error Messages

```tsx
// ✅ Good
const { handleError } = useErrorHandler({
  context: 'ProjectCreation',
  customMessage: '创建项目失败'
});

// ❌ Bad
const { handleError } = useErrorHandler();
// Generic error messages
```

## Complete Example

Here's a complete example showing all error handling features:

```tsx
import React from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import {
  ErrorBoundary,
  ErrorDisplay,
  Loading,
  useToast
} from './components';
import {
  useErrorHandler,
  useLoadingState
} from './hooks';

function MyFeature() {
  const toast = useToast();
  const { handleError } = useErrorHandler({
    context: 'MyFeature'
  });
  const { isLoading, withLoading } = useLoadingState({
    minDuration: 500
  });

  // Query with error handling
  const { data, error, isLoading: queryLoading, refetch } = useQuery({
    queryKey: ['data'],
    queryFn: fetchData,
    onError: (error) => {
      handleError(error, {
        customMessage: '数据加载失败'
      });
    }
  });

  // Mutation with error handling
  const mutation = useMutation({
    mutationFn: saveData,
    onSuccess: () => {
      toast.success('保存成功！');
    },
    onError: (error) => {
      handleError(error, {
        customMessage: '保存失败'
      });
    }
  });

  const handleSubmit = async (formData: any) => {
    await withLoading(async () => {
      await mutation.mutateAsync(formData);
    });
  };

  if (queryLoading) {
    return <Loading text="加载数据中..." />;
  }

  if (error) {
    return (
      <ErrorDisplay
        message="无法加载数据"
        onRetry={() => refetch()}
      />
    );
  }

  return (
    <div>
      <h1>My Feature</h1>
      {/* Your content */}
      <button
        onClick={() => handleSubmit(formData)}
        disabled={isLoading}
      >
        {isLoading ? '保存中...' : '保存'}
      </button>
    </div>
  );
}

// Wrap with ErrorBoundary
export default function MyFeatureWithErrorBoundary() {
  return (
    <ErrorBoundary>
      <MyFeature />
    </ErrorBoundary>
  );
}
```

## Summary

The error handling system provides:

✅ **Comprehensive Error Catching** - Error boundaries, API interceptors, React Query integration
✅ **User-Friendly Messages** - Automatic translation of technical errors to user-friendly Chinese messages
✅ **Visual Feedback** - Toast notifications, loading states, error displays
✅ **Smart Retry Logic** - Automatic retry for network and server errors
✅ **Developer Experience** - Detailed error logging in development mode
✅ **Type Safety** - Full TypeScript support with proper error types
✅ **Flexibility** - Customizable error handling for different contexts
✅ **Performance** - Minimum duration support to prevent UI flickering

This system ensures that users always receive appropriate feedback and the application handles errors gracefully.
