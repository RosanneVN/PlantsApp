import { useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { Cursor, Time, Footer, Button } from 'animal-island-ui'
import { useAuth } from './hooks/useAuth'
import PlantList from './components/PlantList'
import PlantDetail from './components/PlantDetail'
import ProtectedRoute from './components/ProtectedRoute'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import type { Plant } from './types'

function Dashboard() {
  const { user, logout } = useAuth()
  const [selectedPlant, setSelectedPlant] = useState<Plant | null>(null)

  return (
    <div className="app-layout">
      <header className="app-header">
        <div className="app-header-left">
          <span className="app-logo-emoji">🌿</span>
          <span className="app-title">Isla Nook – Cuidado de Plantas</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-secondary)' }}>
            {user?.full_name || user?.username}
          </span>
          <Button size="small" type="text" onClick={logout}>
            Cerrar sesión
          </Button>
          {selectedPlant && (
            <button
              onClick={() => setSelectedPlant(null)}
              className="back-button"
              style={{ marginRight: 8 }}
            >
              ← Mis Plantas
            </button>
          )}
          <Time />
        </div>
      </header>

      <main className="app-main">
        {selectedPlant === null ? (
          <PlantList onSelectPlant={(plant) => setSelectedPlant(plant)} />
        ) : (
          <PlantDetail
            plant={selectedPlant}
            onBack={() => setSelectedPlant(null)}
          />
        )}
      </main>

      <Footer type="tree" />
    </div>
  )
}

export default function App() {
  return (
    <Cursor>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Cursor>
  )
}
