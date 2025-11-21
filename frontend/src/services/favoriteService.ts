/**
 * Favorite service - API calls for favorites management
 */
import axios from 'axios'
import type {
  Favorite,
  FavoriteCreate,
  FavoriteListResponse,
  FavoriteDeleteResponse,
  FavoriteFolder,
  FavoriteFolderCreate,
  FavoriteFolderListResponse,
} from '../types/favorite'

const API_BASE_URL = 'http://localhost:8000'

// Favorite Folder APIs

/**
 * Create a new favorite folder
 */
export const createFavoriteFolder = async (
  folder: FavoriteFolderCreate
): Promise<FavoriteFolder> => {
  const response = await axios.post<FavoriteFolder>(
    `${API_BASE_URL}/api/favorites/folders`,
    folder
  )
  return response.data
}

/**
 * Get all favorite folders
 */
export const getAllFavoriteFolders = async (): Promise<FavoriteFolderListResponse> => {
  const response = await axios.get<FavoriteFolderListResponse>(
    `${API_BASE_URL}/api/favorites/folders`
  )
  return response.data
}

/**
 * Delete a favorite folder
 */
export const deleteFavoriteFolder = async (folderId: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/api/favorites/folders/${folderId}`)
}

// Favorite APIs

/**
 * Create a new favorite
 */
export const createFavorite = async (
  favorite: FavoriteCreate
): Promise<Favorite> => {
  const response = await axios.post<Favorite>(
    `${API_BASE_URL}/api/favorites`,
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
  const response = await axios.get<FavoriteListResponse>(
    `${API_BASE_URL}/api/favorites`,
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
  const response = await axios.delete<FavoriteDeleteResponse>(
    `${API_BASE_URL}/api/favorites/${favoriteId}`
  )
  return response.data
}
