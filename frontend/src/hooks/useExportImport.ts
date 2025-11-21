import { useMutation, useQueryClient } from '@tanstack/react-query';
import * as exportImportService from '../services/exportImportService';

export const useExportProject = () => {
  return useMutation({
    mutationFn: (projectId: string) => exportImportService.exportProject(projectId),
  });
};

export const useDownloadProjectExport = () => {
  return useMutation({
    mutationFn: (projectId: string) => exportImportService.downloadProjectExport(projectId),
  });
};

export const useExportAll = () => {
  return useMutation({
    mutationFn: () => exportImportService.exportAllProjects(),
  });
};

export const useDownloadAllExport = () => {
  return useMutation({
    mutationFn: () => exportImportService.downloadAllProjectsExport(),
  });
};

export const useValidateImport = () => {
  return useMutation({
    mutationFn: (data: any) => exportImportService.validateImportData(data),
  });
};

export const useImportData = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ data, overwrite }: { data: exportImportService.ProjectExport; overwrite?: boolean }) => 
      exportImportService.importProject(data, overwrite),
    onSuccess: () => {
      // Invalidate all relevant queries after import
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      queryClient.invalidateQueries({ queryKey: ['history'] });
      queryClient.invalidateQueries({ queryKey: ['favorites'] });
    },
  });
};
