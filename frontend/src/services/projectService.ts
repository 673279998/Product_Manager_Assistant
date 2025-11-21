/**
 * Project API service
 */
import axios from 'axios'
import type {
  Project,
  ProjectCreate,
  ProjectUpdate,
  ProjectListResponse,
  ProjectDeleteResponse
} from '../types/project'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const getAllProjects = async (): Promise<ProjectListResponse> => {
  const response = await api.get<ProjectListResponse>('/api/projects')
  return response.data
}

export const getProject = async (projectId: string): Promise<Project> => {
  const response = await api.get<Project>(`/api/projects/${projectId}`)
  return response.data
}

export const createProject = async (project: ProjectCreate): Promise<Project> => {
  const response = await api.post<Project>('/api/projects', project)
  return response.data
}

export const updateProject = async (
  projectId: string,
  project: ProjectUpdate
): Promise<Project> => {
  const response = await api.put<Project>(`/api/projects/${projectId}`, project)
  return response.data
}

export const deleteProject = async (projectId: string): Promise<ProjectDeleteResponse> => {
  const response = await api.delete<ProjectDeleteResponse>(`/api/projects/${projectId}`)
  return response.data
}
