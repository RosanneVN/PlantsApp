import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Button, Input, Card, Title, Checkbox } from 'animal-island-ui'
import { useAuth } from '../hooks/useAuth'

export default function LoginPage() {
  const { login, isAuthenticated, isLoading: authLoading } = useAuth()
  const navigate = useNavigate()

  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [rememberMe, setRememberMe] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  if (authLoading) return null
  if (isAuthenticated) return <Navigate to="/" replace />

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!username.trim() || !password) {
      setError('Por favor completa todos los campos')
      return
    }
    setError('')
    setLoading(true)
    try {
      await login(username.trim(), password, rememberMe)
      navigate('/', { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error inesperado')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !loading) handleSubmit(e)
  }

  return (
    <div className="auth-page">
      <div className="auth-bg-decoration" />
      <Card className="auth-card">
        <div className="auth-header">
          <div className="auth-emoji">🌿</div>
          <Title size="middle" color="app-teal">Isla Nook</Title>
          <p className="auth-subtitle">¡Bienvenid@ de nuevo!</p>
        </div>

        <form onSubmit={handleSubmit} onKeyDown={handleKeyDown} className="auth-form">
          <div className="form-group">
            <label className="form-label">Usuario</label>
            <Input
              placeholder="Tu nombre de usuario"
              value={username}
              onChange={e => setUsername(e.target.value)}
              size="large"
              allowClear
              autoFocus
            />
          </div>

          <div className="form-group">
            <label className="form-label">Contraseña</label>
            <Input
              type="password"
              placeholder="••••••••"
              value={password}
              onChange={e => setPassword(e.target.value)}
              size="large"
            />
          </div>

          <div className="form-group" style={{ marginTop: 4 }}>
            <Checkbox
              options={[{ value: 'remember', label: 'Recordarme por 30 días' }]}
              value={rememberMe ? ['remember'] : []}
              onChange={vals => setRememberMe(vals.includes('remember'))}
            />
          </div>

          {error && <div className="auth-error">{error}</div>}

          <Button
            type="primary"
            htmlType="submit"
            block
            size="large"
            loading={loading}
            style={{ marginTop: 8 }}
          >
            {loading ? 'Iniciando sesión...' : 'Iniciar Sesión'}
          </Button>
        </form>

        <div className="auth-footer">
          ¿No tienes cuenta?{' '}
          <Link to="/register" className="auth-link">Crear cuenta</Link>
        </div>
      </Card>
    </div>
  )
}
