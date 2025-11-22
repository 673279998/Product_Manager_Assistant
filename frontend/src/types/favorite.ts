/**
 * Favorite types
 */

export interface FavoriteFolder {
  id: string
  name: string
  created_at: string
}

export interface FavoriteFolderCreate {
  name: string
}

export interface FavoriteFolderListResponse {
  folders: FavoriteFolder[]
  total: number
}

export interface Favorite {
  id: string
  item_type: string
  item_id: string
  title: string
  folder_id: string | null
  item_data: string | null
  created_at: string
}

export interface FavoriteCreate {
  item_type: string
  item_id: string
  title: string
  folder_id?: string | null
  item_data?: string | null
}

export interface FavoriteListResponse {
  favorites: Favorite[]
  total: number
}

export interface FavoriteDeleteResponse {
  success: boolean
  message: string
  deleted_id: string
}
