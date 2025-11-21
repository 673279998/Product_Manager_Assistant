import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as documentService from '../services/documentService';
import { DocumentGenerateRequest, DocumentExportRequest } from '../types/document';

export const useDocumentTemplates = () => {
  return useQuery({
    queryKey: ['documents', 'templates'],
    queryFn: documentService.getDocumentTemplates,
  });
};

export const useGenerateDocument = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: DocumentGenerateRequest) => documentService.generateDocument(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};

export const useExportDocument = () => {
  return useMutation({
    mutationFn: ({ documentId, request }: { documentId: string; request: DocumentExportRequest }) => 
      documentService.exportDocument(documentId, request),
  });
};
