import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { Button, Input, Card, Title } from 'animal-island-ui'
import { useAuth } from '../hooks/useAuth'

export default function RegisterPage() {
  const { register, isAuthenticated, isLoading: authLoading } = useAuth()
  const navigate = useNavigate()

  const [username, setUsername] = useState('')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [success, setSuccess] = useState(false)

  if (authLoading) return null
  if (isAuthenticated) return <Navigate to="/" replace />

  const validate = (): string | null => {
    if (!username.trim() || !fullName.trim() || !email.trim() || !password || !confirmPassword) {
      return 'Por favor completa todos los campos'
    }
    if (username.trim().length < 3) {
      return 'El usuario debe tener al menos 3 caracteres'
    }
    if (fullName.trim().length < 2) {
      return 'El nombre debe tener al menos 2 caracteres'
    }
    if (password.length < 8) {
      return 'La contraseña debe tener al menos 8 caracteres'
    }
    if (password !== confirmPassword) {
      return 'Las contraseñas no coinciden'
    }
    if (!/^[a-zA-Z0-9_]+$/.test(username.trim())) {
      return 'El usuario solo puede contener letras, números y guión bajo (_)'
    }
    return null
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const validationError = validate()
    if (validationError) {
      setError(validationError)
      return
    }
    setError('')
    setLoading(true)
    try {
      await register({
        username: username.trim(),
        full_name: fullName.trim(),
        email: email.trim(),
        password,
      })
      setSuccess(true)
      setTimeout(() => navigate('/login', { replace: true }), 2000)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error inesperado')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !loading) handleSubmit(e)
  }

  if (success) {
    return (
      <div className="auth-page">
        <Card className="auth-card">
          <div className="auth-header">
            <div className="auth-emoji">🎉</div>
            <Title size="middle" color="app-green">¡Cuenta creada!</Title>
            <p className="auth-subtitle">Redirigiendo al inicio de sesión...</p>
          </div>
        </Card>
      </div>
    )
  }

  return (
    <div className="auth-page">
      <div className="auth-bg-decoration" />
      <Card className="auth-card">
        <div className="auth-header">
          <div className="auth-emoji">🌱</div>
          <Title size="middle" color="app-green">Crear Cuenta</Title>
          <p className="auth-subtitle">Únete a Isla Nook y cuida tus plantas</p>
        </div>

        <form onSubmit={handleSubmit} onKeyDown={handleKeyDown} className="auth-form">
          <div className="form-group">
            <label className="form-label">Nombre de usuario</label>
            <Input
              placeholder="Ej: plant_lover"
              value={username}
              onChange={e => setUsername(e.target.value)}
              size="large"
              allowClear
              autoFocus
            />
          </div>

          <div className="form-group">
            <label className="form-label">Nombre completo</label>
            <Input
              placeholder="Ej: María García"
              value={fullName}
              onChange={e => setFullName(e.target.value)}
              size="large"
              allowClear
            />
          </div>

          <div className="form-group">
            <label className="form-label">Correo electrónico</label>
            <Input
              type="email"
              placeholder="ejemplo@correo.com"
              value={email}
              onChange={e => setEmail(e.target.value)}
              size="large"
              allowClear
            />
          </div>

          <div className="form-group">
            <label className="form-label">Contraseña</label>
            <Input
              type="password"
              placeholder="Mínimo 8 caracteres"
              value={password}
              onChange={e => setPassword(e.target.value)}
              size="large"
            />
          </div>

          <div className="form-group">
            <label className="form-label">Confirmar contraseña</label>
            <Input
              type="password"
              placeholder="Repite la contraseña"
              value={confirmPassword}
              onChange={e => setConfirmPassword(e.target.value)}
              size="large"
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
            {loading ? 'Creando cuenta...' : '🌱 Crear Cuenta'}
          </Button>
        </form>

        <div className="auth-footer">
          ¿Ya tienes cuenta?{' '}
          <Link to="/login" className="auth-link">Iniciar sesión</Link>
        </div>
      </Card>
    </div>
  )
}
