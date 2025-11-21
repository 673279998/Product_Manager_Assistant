import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { LLMProvider, SearchProvider, MCPServer } from '../types/config';

interface ConfigState {
  // LLM Providers
  llmProviders: LLMProvider[];
  defaultLLMProvider: string | null;
  
  // Search Providers
  searchProviders: SearchProvider[];
  defaultSearchProvider: string | null;
  
  // MCP Servers
  mcpServers: Record<string, MCPServer>;
  
  // Actions
  setLLMProviders: (providers: LLMProvider[]) => void;
  setDefaultLLMProvider: (providerName: string) => void;
  addLLMProvider: (provider: LLMProvider) => void;
  updateLLMProvider: (providerName: string, provider: Partial<LLMProvider>) => void;
  removeLLMProvider: (providerName: string) => void;
  
  setSearchProviders: (providers: SearchProvider[]) => void;
  setDefaultSearchProvider: (providerName: string) => void;
  
  setMCPServers: (servers: Record<string, MCPServer>) => void;
  addMCPServer: (name: string, server: MCPServer) => void;
  updateMCPServer: (name: string, server: Partial<MCPServer>) => void;
  removeMCPServer: (name: string) => void;
}

export const useConfigStore = create<ConfigState>()(
  persist(
    (set) => ({
      // Initial state
      llmProviders: [],
      defaultLLMProvider: null,
      searchProviders: [],
      defaultSearchProvider: null,
      mcpServers: {},
      
      // LLM Provider actions
      setLLMProviders: (providers) => set({ llmProviders: providers }),
      
      setDefaultLLMProvider: (providerName) => set({ defaultLLMProvider: providerName }),
      
      addLLMProvider: (provider) => set((state) => ({
        llmProviders: [...state.llmProviders, provider],
        defaultLLMProvider: state.defaultLLMProvider || provider.provider_name,
      })),
      
      updateLLMProvider: (providerName, updates) => set((state) => ({
        llmProviders: state.llmProviders.map((p) =>
          p.provider_name === providerName ? { ...p, ...updates } : p
        ),
      })),
      
      removeLLMProvider: (providerName) => set((state) => ({
        llmProviders: state.llmProviders.filter((p) => p.provider_name !== providerName),
        defaultLLMProvider: state.defaultLLMProvider === providerName 
          ? state.llmProviders.find((p) => p.provider_name !== providerName)?.provider_name || null
          : state.defaultLLMProvider,
      })),
      
      // Search Provider actions
      setSearchProviders: (providers) => set({ searchProviders: providers }),
      
      setDefaultSearchProvider: (providerName) => set({ defaultSearchProvider: providerName }),
      
      // MCP Server actions
      setMCPServers: (servers) => set({ mcpServers: servers }),
      
      addMCPServer: (name, server) => set((state) => ({
        mcpServers: { ...state.mcpServers, [name]: server },
      })),
      
      updateMCPServer: (name, updates) => set((state) => ({
        mcpServers: {
          ...state.mcpServers,
          [name]: { ...state.mcpServers[name], ...updates },
        },
      })),
      
      removeMCPServer: (name) => set((state) => {
        const { [name]: _, ...rest } = state.mcpServers;
        return { mcpServers: rest };
      }),
    }),
    {
      name: 'config-storage',
      partialize: (state) => ({
        defaultLLMProvider: state.defaultLLMProvider,
        defaultSearchProvider: state.defaultSearchProvider,
      }),
    }
  )
);
