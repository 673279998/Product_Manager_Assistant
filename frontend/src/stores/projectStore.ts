import { create } from 'zustand';
import { Project } from '../types/project';

interface ProjectState {
  // Current project
  currentProject: Project | null;
  
  // Recently viewed projects
  recentProjects: string[];
  
  // Actions
  setCurrentProject: (project: Project | null) => void;
  addRecentProject: (projectId: string) => void;
  clearRecentProjects: () => void;
}

export const useProjectStore = create<ProjectState>((set) => ({
  // Initial state
  currentProject: null,
  recentProjects: [],
  
  // Actions
  setCurrentProject: (project) => set({ currentProject: project }),
  
  addRecentProject: (projectId) => set((state) => {
    const filtered = state.recentProjects.filter((id) => id !== projectId);
    return {
      recentProjects: [projectId, ...filtered].slice(0, 10), // Keep last 10
    };
  }),
  
  clearRecentProjects: () => set({ recentProjects: [] }),
}));
