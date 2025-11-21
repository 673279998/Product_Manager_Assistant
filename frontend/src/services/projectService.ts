/**
 * Project API service
 */
import apiClient from '../lib/apiClient'
import type {
  Project,
  ProjectCreate,
  ProjectUpdate,
  ProjectListResponse,
  ProjectDeleteResponse
} from '../types/project'

export const getAllProjects = async (): Promise<ProjectListResponse> => {
  const response = await apiClient.get<ProjectListResponse>('/api/projects')
  return response.data
}

export const getProject = async (projectId: string): Promise<Project> => {
  const response = await apiClient.get<Project>(`/api/projects/${projectId}`)
  return response.data
}

export const createProject = async (project: ProjectCreate): Promise<Project> => {
  const response = await apiClient.post<Project>('/api/projects', project)
  return response.data
}

export const updateProject = async (
  projectId: string,
  project: ProjectUpdate
): Promise<Project> => {
  const response = await apiClient.put<Project>(`/api/projects/${projectId}`, project)
  return response.data
}

export const deleteProject = async (projectId: string): Promise<ProjectDeleteResponse> => {
  const response = await apiClient.delete<ProjectDeleteResponse>(`/api/projects/${projectId}`)
  return response.data
}
