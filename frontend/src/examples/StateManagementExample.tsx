/**
 * Example component demonstrating state management usage
 * This file shows how to use Zustand stores and React Query hooks
 */
import React from 'react';
import { useConfigStore, useProjectStore, useUIStore } from '../stores';
import { useProjects, useCreateProject, useLLMProviders } from '../hooks';

export const StateManagementExample: React.FC = () => {
  // ============================================================================
  // Zustand Store Examples
  // ============================================================================
  
  // Select specific state from stores
  const defaultProvider = useConfigStore((state) => state.defaultLLMProvider);
  const currentProject = useProjectStore((state) => state.currentProject);
  const theme = useUIStore((state) => state.theme);
  
  // Select actions from stores
  const setDefaultProvider = useConfigStore((state) => state.setDefaultLLMProvider);
  const setCurrentProject = useProjectStore((state) => state.setCurrentProject);
  const addToast = useUIStore((state) => state.addToast);
  const toggleTheme = useUIStore((state) => state.toggleTheme);
  
  // ============================================================================
  // React Query Examples
  // ============================================================================
  
  // Fetch data with React Query
  const { data: projectsData, isLoading: projectsLoading, error: projectsError } = useProjects();
  const { data: llmData, isLoading: llmLoading } = useLLMProviders();
  
  // Mutations
  const createProject = useCreateProject();
  
  // ============================================================================
  // Event Handlers
  // ============================================================================
  
  const handleCreateProject = async () => {
    try {
      const newProject = await createProject.mutateAsync({
        name: 'New Project',
        category: 'Snacks',
        target_market: 'Young Adults',
        description: 'A new innovative snack product',
      });
      
      // Update Zustand store
      setCurrentProject(newProject);
      
      // Show success toast
      addToast({
        message: 'Project created successfully!',
        type: 'success',
      });
    } catch (error) {
      addToast({
        message: 'Failed to create project',
        type: 'error',
      });
    }
  };
  
  const handleChangeProvider = () => {
    if (llmData?.providers && llmData.providers.length > 0) {
      const firstProvider = llmData.providers[0];
      setDefaultProvider(firstProvider.provider_name);
      
      addToast({
        message: `Switched to ${firstProvider.provider_name}`,
        type: 'info',
      });
    }
  };
  
  // ============================================================================
  // Render
  // ============================================================================
  
  if (projectsLoading || llmLoading) {
    return <div className="p-4">Loading...</div>;
  }
  
  if (projectsError) {
    return <div className="p-4 text-red-600">Error: {projectsError.message}</div>;
  }
  
  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">State Management Example</h1>
      
      {/* Zustand Store State */}
      <div className="bg-white p-4 rounded-lg shadow">
        <h2 className="text-xl font-semibold mb-3">Zustand Store State</h2>
        <div className="space-y-2">
          <p><strong>Theme:</strong> {theme}</p>
          <p><strong>Default LLM Provider:</strong> {defaultProvider || 'None'}</p>
          <p><strong>Current Project:</strong> {currentProject?.name || 'None'}</p>
        </div>
        
        <div className="mt-4 space-x-2">
          <button
            onClick={toggleTheme}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            Toggle Theme
          </button>
          <button
            onClick={handleChangeProvider}
            className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600"
          >
            Change Provider
          </button>
        </div>
      </div>
      
      {/* React Query Data */}
      <div className="bg-white p-4 rounded-lg shadow">
        <h2 className="text-xl font-semibold mb-3">React Query Data</h2>
        <div className="space-y-2">
          <p><strong>Total Projects:</strong> {projectsData?.total || 0}</p>
          <p><strong>LLM Providers:</strong> {llmData?.providers.length || 0}</p>
        </div>
        
        <div className="mt-4">
          <button
            onClick={handleCreateProject}
            disabled={createProject.isPending}
            className="px-4 py-2 bg-purple-500 text-white rounded hover:bg-purple-600 disabled:opacity-50"
          >
            {createProject.isPending ? 'Creating...' : 'Create Project'}
          </button>
        </div>
      </div>
      
      {/* Projects List */}
      <div className="bg-white p-4 rounded-lg shadow">
        <h2 className="text-xl font-semibold mb-3">Projects</h2>
        <div className="space-y-2">
          {projectsData?.projects.map((project) => (
            <div
              key={project.id}
              className="p-3 border rounded hover:bg-gray-50 cursor-pointer"
              onClick={() => setCurrentProject(project)}
            >
              <p className="font-medium">{project.name}</p>
              <p className="text-sm text-gray-600">{project.category}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
