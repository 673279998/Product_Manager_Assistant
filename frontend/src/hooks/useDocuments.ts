import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as documentService from '../services/documentService';
import { GenerateDocumentRequest, ExportDocumentRequest } from '../types/document';

export const useDocumentTemplates = () => {
  return useQuery({
    queryKey: ['documents', 'templates'],
    queryFn: documentService.getTemplates,
  });
};

export const useGenerateDocument = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: GenerateDocumentRequest) => documentService.generateDocument(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};

export const useExportDocument = () => {
  return useMutation({
    mutationFn: (data: ExportDocumentRequest) => documentService.exportDocument(data),
  });
};
