/**
 * Favorite service - API calls for favorites management
 */
import apiClient from '../lib/apiClient'
import type {
  Favorite,
  FavoriteCreate,
  FavoriteListResponse,
  FavoriteDeleteResponse,
  FavoriteFolder,
  FavoriteFolderCreate,
  FavoriteFolderListResponse,
} from '../types/favorite'

// Favorite Folder APIs

/**
 * Create a new favorite folder
 */
export const createFavoriteFolder = async (
  folder: FavoriteFolderCreate
): Promise<FavoriteFolder> => {
  const response = await apiClient.post<FavoriteFolder>(
    '/api/favorites/folders',
    folder
  )
  return response.data
}

/**
 * Get all favorite folders
 */
export const getAllFavoriteFolders = async (): Promise<FavoriteFolderListResponse> => {
  const response = await apiClient.get<FavoriteFolderListResponse>(
    '/api/favorites/folders'
  )
  return response.data
}

/**
 * Delete a favorite folder
 */
export const deleteFavoriteFolder = async (folderId: string): Promise<void> => {
  await apiClient.delete(`/api/favorites/folders/${folderId}`)
}

// Favorite APIs

/**
 * Create a new favorite
 */
export const createFavorite = async (
  favorite: FavoriteCreate
): Promise<Favorite> => {
  const response = await apiClient.post<Favorite>(
    '/api/favorites',
    favorite
  )
  return response.data
}

/**
 * Get all favorites with optional filters
 */
export const getAllFavorites = async (params?: {
  folder_id?: string
  item_type?: string
}): Promise<FavoriteListResponse> => {
  const response = await apiClient.get<FavoriteListResponse>(
    '/api/favorites',
    { params }
  )
  return response.data
}

/**
 * Delete a favorite
 */
export const deleteFavorite = async (
  favoriteId: string
): Promise<FavoriteDeleteResponse> => {
  const response = await apiClient.delete<FavoriteDeleteResponse>(
    `/api/favorites/${favoriteId}`
  )
  return response.data
}
