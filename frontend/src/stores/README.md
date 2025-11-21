# State Management

This application uses a combination of **Zustand** for client-side state and **React Query** for server-side state management.

## Architecture

### Zustand Stores (Client State)

Zustand manages local UI state and user preferences:

1. **configStore** - LLM providers, search providers, and MCP servers configuration
2. **projectStore** - Current project and recently viewed projects
3. **uiStore** - Theme, sidebar state, toasts, and loading states

### React Query (Server State)

React Query manages all server data fetching, caching, and synchronization:

- Projects
- Analysis results
- Innovation suggestions
- Documents
- History
- Favorites
- Configuration (synced with Zustand)

## Usage Examples

### Using Zustand Stores

```typescript
import { useConfigStore, useProjectStore, useUIStore } from '../stores';

function MyComponent() {
  // Select specific state
  const defaultProvider = useConfigStore((state) => state.defaultLLMProvider);
  const currentProject = useProjectStore((state) => state.currentProject);
  const theme = useUIStore((state) => state.theme);
  
  // Select actions
  const setDefaultProvider = useConfigStore((state) => state.setDefaultLLMProvider);
  const addToast = useUIStore((state) => state.addToast);
  
  // Use them
  const handleClick = () => {
    setDefaultProvider('openai');
    addToast({
      message: 'Provider updated!',
      type: 'success',
    });
  };
  
  return <div>...</div>;
}
```

### Using React Query Hooks

```typescript
import { useProjects, useCreateProject } from '../hooks';

function ProjectList() {
  // Fetch data
  const { data: projects, isLoading, error } = useProjects();
  
  // Mutations
  const createProject = useCreateProject();
  
  const handleCreate = async () => {
    try {
      await createProject.mutateAsync({
        name: 'New Project',
        category: 'Snacks',
      });
      // Query will automatically refetch
    } catch (error) {
      console.error('Failed to create project', error);
    }
  };
  
  if (isLoading) return <Loading />;
  if (error) return <Error message={error.message} />;
  
  return (
    <div>
      {projects?.map(project => (
        <ProjectCard key={project.id} project={project} />
      ))}
    </div>
  );
}
```

### Combined Usage

```typescript
import { useConfigStore } from '../stores';
import { useMarketTrendsAnalysis } from '../hooks';

function AnalysisForm() {
  const defaultProvider = useConfigStore((state) => state.defaultLLMProvider);
  const analysis = useMarketTrendsAnalysis();
  
  const handleSubmit = async (query: string) => {
    await analysis.mutateAsync({
      query,
      llm_provider: defaultProvider || 'openai',
    });
  };
  
  return <form onSubmit={handleSubmit}>...</form>;
}
```

## Available Hooks

### Projects
- `useProjects()` - Fetch all projects
- `useProject(id)` - Fetch single project
- `useCreateProject()` - Create project mutation
- `useUpdateProject()` - Update project mutation
- `useDeleteProject()` - Delete project mutation

### Configuration
- `useLLMProviders()` - Fetch LLM providers
- `useAddLLMProvider()` - Add LLM provider
- `useUpdateLLMProvider()` - Update LLM provider
- `useValidateLLMProvider()` - Validate LLM provider
- `useSearchProviders()` - Fetch search providers
- `useUpdateSearchProvider()` - Update search provider
- `useMCPServers()` - Fetch MCP servers
- `useUpdateMCPServers()` - Update MCP servers
- `useMCPTools()` - Fetch available MCP tools

### Analysis
- `useMarketTrendsAnalysis()` - Market trends analysis mutation
- `useCompetitorAnalysis()` - Competitor analysis mutation
- `useConsumerInsightsAnalysis()` - Consumer insights mutation
- `useIngredientAnalysis()` - Ingredient analysis mutation

### Innovation
- `useGenerateInnovation()` - Generate innovation suggestions
- `useRateInnovation()` - Rate innovation suggestion

### Documents
- `useDocumentTemplates()` - Fetch document templates
- `useGenerateDocument()` - Generate document mutation
- `useExportDocument()` - Export document mutation

### History & Favorites
- `useHistory(filters)` - Fetch history with filters
- `useFavorites(folderId)` - Fetch favorites
- `useFavoriteFolders()` - Fetch favorite folders
- `useAddFavorite()` - Add favorite mutation
- `useRemoveFavorite()` - Remove favorite mutation
- `useCreateFolder()` - Create folder mutation

### Export/Import
- `useExportProject()` - Export project mutation
- `useExportAll()` - Export all projects mutation
- `useImportData()` - Import data mutation

## React Query Configuration

The query client is configured with:

- **Stale Time**: 5 minutes - Data is considered fresh for 5 minutes
- **Cache Time**: 10 minutes - Unused data is garbage collected after 10 minutes
- **Retry**: 1 - Failed requests are retried once
- **Refetch on Window Focus**: Disabled
- **Refetch on Reconnect**: Enabled

## Best Practices

1. **Use Zustand for UI state** - Theme, sidebar, toasts, loading indicators
2. **Use React Query for server data** - All API calls and server state
3. **Keep stores minimal** - Only store what's needed
4. **Use selectors** - Select only the state you need to avoid unnecessary re-renders
5. **Invalidate queries** - After mutations, invalidate related queries to refetch data
6. **Handle loading and error states** - Always handle loading and error states in components
7. **Use optimistic updates** - For better UX, update UI before server confirms (when appropriate)

## Persistence

Some state is persisted to localStorage:

- **configStore**: Default LLM and search providers
- **uiStore**: Theme and sidebar collapsed state

This ensures user preferences are maintained across sessions.
