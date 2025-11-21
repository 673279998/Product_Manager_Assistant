import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as favoriteService from '../services/favoriteService';
import { FavoriteCreate, FavoriteFolderCreate } from '../types/favorite';

export const useFavorites = (folderId?: string) => {
  return useQuery({
    queryKey: ['favorites', folderId],
    queryFn: () => favoriteService.getAllFavorites(folderId ? { folder_id: folderId } : undefined),
  });
};

export const useFavoriteFolders = () => {
  return useQuery({
    queryKey: ['favorites', 'folders'],
    queryFn: favoriteService.getAllFavoriteFolders,
  });
};

export const useAddFavorite = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: FavoriteCreate) => favoriteService.createFavorite(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['favorites'] });
    },
  });
};

export const useRemoveFavorite = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (id: string) => favoriteService.deleteFavorite(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['favorites'] });
    },
  });
};

export const useCreateFolder = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: FavoriteFolderCreate) => favoriteService.createFavoriteFolder(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['favorites', 'folders'] });
    },
  });
};
