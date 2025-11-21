import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Layout, ToastContainer } from './components'
import {
  DashboardPage,
  ProjectsPage,
  AnalysisPage,
  InnovationPage,
  DocumentsPage,
  HistoryPage,
  SettingsPage
} from './pages'
import { ComponentDemoPage } from './pages/ComponentDemoPage'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
})

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/projects" element={<ProjectsPage />} />
            <Route path="/analysis" element={<AnalysisPage />} />
            <Route path="/innovation" element={<InnovationPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/demo" element={<ComponentDemoPage />} />
          </Routes>
        </Layout>
        <ToastContainer />
      </Router>
    </QueryClientProvider>
  )
}

export default App
