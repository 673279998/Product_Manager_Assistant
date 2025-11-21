# API Services Layer

This directory contains all API service modules for communicating with the backend. All services use a centralized API client with built-in error handling, retry logic, and request cancellation.

## Architecture

### Centralized API Client (`../lib/apiClient.ts`)

The API client is built on Axios and provides:

- **Automatic Retry Logic**: Retries failed requests up to 3 times with exponential backoff (1s, 2s, 4s)
- **Request Cancellation**: Automatically cancels duplicate requests and provides manual cancellation
- **Error Enhancement**: Converts API errors into user-friendly messages
- **Request Tracking**: Logs request duration in development mode
- **Timeout Handling**: 95-second timeout for long-running operations

### Features

#### 1. Error Handling

All API errors are enhanced with user-friendly messages:

```typescript
try {
  await someApiCall()
} catch (error) {
  // Error is automatically enhanced with:
  // - status: HTTP status code
  // - message: User-friendly error message in Chinese
  // - isNetworkError: Boolean flag for network errors
  // - isTimeout: Boolean flag for timeout errors
  // - isServerError: Boolean flag for 5xx errors
  // - isClientError: Boolean flag for 4xx errors
}
```

#### 2. Retry Logic

Network errors and 5xx server errors are automatically retried:

- Maximum 3 retry attempts
- Exponential backoff: 1s, 2s, 4s
- Only retries safe operations (idempotent requests)

#### 3. Request Cancellation

**Automatic Cancellation:**
Duplicate requests (same method, URL, and params) are automatically cancelled.

**Manual Cancellation:**
```typescript
import { cancelRequest, cancelAllRequests } from './services'

// Cancel a specific request
cancelRequest('GET', '/api/projects', { status: 'active' })

// Cancel all pending requests (useful on page navigation)
cancelAllRequests()
```

#### 4. Request Tracking

In development mode, all requests are logged with their duration:
```
[API] GET /api/projects - 234ms
```

## Service Modules

### Configuration Service (`configService.ts`)

Manages LLM providers, search providers, and MCP servers.

```typescript
import { getLLMProviders, addLLMProvider, validateLLMProvider } from './services'

// Get all LLM providers
const providers = await getLLMProviders()

// Add a new provider
await addLLMProvider({
  provider_name: 'openai',
  api_key: 'sk-...',
  base_url: 'https://api.openai.com/v1',
  model: 'gpt-4',
  api_type: 'openai'
})

// Validate provider
const result = await validateLLMProvider({
  provider_name: 'openai',
  api_key: 'sk-...'
})
```

### Project Service (`projectService.ts`)

CRUD operations for product projects.

```typescript
import { getAllProjects, createProject, updateProject, deleteProject } from './services'

// Get all projects
const projects = await getAllProjects()

// Create a project
const newProject = await createProject({
  name: '新型健康零食',
  category: '零食',
  target_market: '年轻白领'
})

// Update a project
await updateProject(projectId, { status: 'active' })

// Delete a project
await deleteProject(projectId)
```

### Analysis Service (`analysisService.ts`)

AI-powered analysis operations (market trends, competitors, consumers, ingredients).

```typescript
import { analyzeMarketTrends, analyzeCompetitor } from './services'

// Market trends analysis
const analysis = await analyzeMarketTrends({
  query: '2025年健康零食趋势',
  llm_provider: 'openai',
  project_id: 'project-uuid'
})

// Competitor analysis
const competitor = await analyzeCompetitor({
  competitor_name: '竞品名称',
  llm_provider: 'anthropic'
})
```

### Innovation Service (`innovationService.ts`)

Generate and manage product innovation suggestions.

```typescript
import { generateInnovations, rateInnovation, listInnovations } from './services'

// Generate innovations
const innovations = await generateInnovations({
  category: '饮料',
  target_market: '健身人群',
  constraints: ['低糖', '高蛋白'],
  llm_provider: 'openai'
})

// Rate an innovation
await rateInnovation(innovationId, {
  rating: 5,
  notes: '很有创意'
})

// List innovations for a project
const list = await listInnovations(projectId)
```

### Document Service (`documentService.ts`)

Generate and manage product documents.

```typescript
import { getDocumentTemplates, generateDocument, exportDocument } from './services'

// Get available templates
const templates = await getDocumentTemplates()

// Generate a document
const doc = await generateDocument({
  template_type: 'product_brief',
  project_id: projectId,
  data: { /* template data */ }
})

// Export document
const exported = await exportDocument(documentId, {
  format: 'pdf'
})
```

### History Service (`historyService.ts`)

Manage search and analysis history.

```typescript
import { getAllHistory, createHistoryRecord, deleteHistoryRecord } from './services'

// Get history with filters
const history = await getAllHistory({
  action_type: 'market_analysis',
  search: '零食',
  limit: 50
})

// Create history record
await createHistoryRecord({
  action_type: 'market_analysis',
  query: '健康零食趋势',
  result_id: 'analysis-uuid'
})

// Delete history
await deleteHistoryRecord(historyId)
```

### Favorite Service (`favoriteService.ts`)

Manage favorites and favorite folders.

```typescript
import { 
  createFavorite, 
  getAllFavorites, 
  createFavoriteFolder,
  getAllFavoriteFolders 
} from './services'

// Create a favorite folder
const folder = await createFavoriteFolder({
  name: '重要分析'
})

// Add to favorites
await createFavorite({
  folder_id: folder.id,
  item_type: 'analysis',
  item_id: 'analysis-uuid',
  title: '市场趋势分析'
})

// Get all favorites
const favorites = await getAllFavorites({
  folder_id: folder.id
})
```

### Export/Import Service (`exportImportService.ts`)

Export and import project data.

```typescript
import { 
  exportProject, 
  downloadProjectExport,
  exportAllProjects,
  downloadAllProjectsExport,
  importProject,
  validateImportData,
  readJSONFile
} from './services'

// Export a single project
const exportData = await exportProject(projectId)

// Download project as JSON file
await downloadProjectExport(projectId)

// Export all projects
const allExport = await exportAllProjects()

// Download all projects as ZIP
await downloadAllProjectsExport()

// Import project
// 1. Read file
const file = event.target.files[0]
const data = await readJSONFile(file)

// 2. Validate
const validation = await validateImportData(data)

// 3. Import if valid
if (validation.valid) {
  await importProject(data, false)
}
```

## Usage Examples

### Basic Usage

```typescript
import { getAllProjects } from '@/services'

const MyComponent = () => {
  const [projects, setProjects] = useState([])
  
  useEffect(() => {
    const fetchProjects = async () => {
      try {
        const data = await getAllProjects()
        setProjects(data.projects)
      } catch (error) {
        console.error('Failed to fetch projects:', error.message)
      }
    }
    
    fetchProjects()
  }, [])
  
  return <div>{/* render projects */}</div>
}
```

### With React Query

```typescript
import { useQuery } from '@tanstack/react-query'
import { getAllProjects } from '@/services'

const MyComponent = () => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['projects'],
    queryFn: getAllProjects
  })
  
  if (isLoading) return <Loading />
  if (error) return <Error message={error.message} />
  
  return <div>{/* render projects */}</div>
}
```

### Request Cancellation on Unmount

```typescript
import { useEffect } from 'react'
import { cancelRequest } from '@/services'

const MyComponent = () => {
  useEffect(() => {
    // Component cleanup
    return () => {
      // Cancel specific request
      cancelRequest('GET', '/api/projects')
    }
  }, [])
  
  return <div>{/* component content */}</div>
}
```

### Cancel All Requests on Navigation

```typescript
import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { cancelAllRequests } from '@/services'

const App = () => {
  const navigate = useNavigate()
  
  useEffect(() => {
    // Cancel all pending requests when navigating away
    return () => {
      cancelAllRequests()
    }
  }, [navigate])
  
  return <Router>{/* routes */}</Router>
}
```

## Error Handling Best Practices

### 1. Display User-Friendly Messages

```typescript
try {
  await someApiCall()
} catch (error) {
  // Error message is already in Chinese and user-friendly
  toast.error(error.message)
}
```

### 2. Handle Specific Error Types

```typescript
try {
  await someApiCall()
} catch (error) {
  if (error.isNetworkError) {
    toast.error('网络连接失败，请检查网络设置')
  } else if (error.isTimeout) {
    toast.error('请求超时，请稍后重试')
  } else if (error.status === 401) {
    toast.error('请先配置API密钥')
    navigate('/settings')
  } else {
    toast.error(error.message)
  }
}
```

### 3. Retry Failed Requests Manually

```typescript
const fetchWithRetry = async (fn, maxRetries = 3) => {
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await fn()
    } catch (error) {
      if (i === maxRetries - 1) throw error
      await new Promise(resolve => setTimeout(resolve, 1000 * Math.pow(2, i)))
    }
  }
}

// Usage
const data = await fetchWithRetry(() => getAllProjects())
```

## Configuration

### Environment Variables

Set the API base URL in `.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Default: `http://localhost:8000`

### Timeout Configuration

The default timeout is 95 seconds (suitable for long-running AI operations). To customize:

```typescript
// In apiClient.ts
const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 120 seconds
  // ...
})
```

## Testing

### Mock API Calls

```typescript
import { vi } from 'vitest'
import * as services from '@/services'

// Mock a service function
vi.spyOn(services, 'getAllProjects').mockResolvedValue({
  projects: [/* mock data */]
})

// Test component
const { getByText } = render(<MyComponent />)
await waitFor(() => {
  expect(getByText('Project Name')).toBeInTheDocument()
})
```

### Test Error Handling

```typescript
vi.spyOn(services, 'getAllProjects').mockRejectedValue({
  message: '网络连接失败',
  isNetworkError: true
})

const { getByText } = render(<MyComponent />)
await waitFor(() => {
  expect(getByText('网络连接失败')).toBeInTheDocument()
})
```

## Performance Considerations

1. **Request Deduplication**: Duplicate requests are automatically cancelled
2. **Automatic Retry**: Failed requests are retried with exponential backoff
3. **Request Tracking**: Monitor request performance in development mode
4. **Timeout Handling**: Long-running requests have appropriate timeouts

## Troubleshooting

### Request Timeout

If requests are timing out:
1. Check network connection
2. Verify backend is running
3. Increase timeout in `apiClient.ts` if needed

### CORS Errors

If you see CORS errors:
1. Ensure backend CORS is configured correctly
2. Check `VITE_API_BASE_URL` matches backend URL

### Retry Not Working

Retries only work for:
- Network errors (`ECONNABORTED`, `ERR_NETWORK`)
- Server errors (5xx status codes)

Client errors (4xx) are not retried as they indicate invalid requests.

## Migration Guide

If you have existing code using direct axios calls:

**Before:**
```typescript
import axios from 'axios'

const response = await axios.get('http://localhost:8000/api/projects')
```

**After:**
```typescript
import { getAllProjects } from '@/services'

const data = await getAllProjects()
```

Benefits:
- Automatic error handling
- Built-in retry logic
- Request cancellation
- Type safety
- Consistent error messages
