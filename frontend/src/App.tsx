import { lazy, Suspense } from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { QueryClientProvider } from '@tanstack/react-query'
import { Layout, ToastContainer, ErrorBoundary, Loading } from './components'
import { queryClient } from './lib/queryClient'

// Lazy load page components for better performance
const DashboardPage = lazy(() => import('./pages/DashboardPage'))
const ProjectsPage = lazy(() => import('./pages/ProjectsPage'))
const AnalysisPage = lazy(() => import('./pages/AnalysisPage'))
const InnovationPage = lazy(() => import('./pages/InnovationPage'))
const DocumentsPage = lazy(() => import('./pages/DocumentsPage'))
const HistoryPage = lazy(() => import('./pages/HistoryPage'))
const SettingsPage = lazy(() => import('./pages/SettingsPage'))
// Demo pages removed - not needed in production
// const ComponentDemoPage = lazy(() => import('./pages/ComponentDemoPage'))
// const ErrorHandlingDemoPage = lazy(() => import('./pages/ErrorHandlingDemoPage'))

function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <Router>
          <Layout>
            <Suspense fallback={<Loading />}>
              <Routes>
                <Route path="/" element={<DashboardPage />} />
                <Route path="/projects" element={<ProjectsPage />} />
                <Route path="/analysis" element={<AnalysisPage />} />
                <Route path="/innovation" element={<InnovationPage />} />
                <Route path="/documents" element={<DocumentsPage />} />
                <Route path="/history" element={<HistoryPage />} />
                <Route path="/settings" element={<SettingsPage />} />
                {/* Demo pages removed - not needed in production */}
                {/* <Route path="/demo" element={<ComponentDemoPage />} /> */}
                {/* <Route path="/error-demo" element={<ErrorHandlingDemoPage />} /> */}
              </Routes>
            </Suspense>
          </Layout>
          <ToastContainer />
        </Router>
      </QueryClientProvider>
    </ErrorBoundary>
  )
}

export default App
