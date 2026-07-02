import { useRef, useState, type ReactNode } from 'react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip,
  ResponsiveContainer, ReferenceLine
} from 'recharts'
import { Button, Title, Collapse, Card, Loading, Tooltip, Modal, Select } from 'animal-island-ui'
import { usePlant, usePlantHistory, useUploadPhoto } from '../hooks/usePlants'
import { useCountries, useCities } from '../hooks/useWeather'
import type { Plant, Photo } from '../types'

interface PlantDetailProps {
  plant: Plant
  onBack: () => void
}

function getHealthClass(pct: number | null): string {
  if (pct === null) return 'warning'
  if (pct >= 80) return 'healthy'
  if (pct >= 40) return 'warning'
  return 'critical'
}

function formatDate(iso: string) {
  const d = new Date(iso)
  return d.toLocaleDateString('es-ES', { day: '2-digit', month: 'short', year: 'numeric' })
}

function formatDateShort(iso: string) {
  const d = new Date(iso)
  return d.toLocaleDateString('es-ES', { day: '2-digit', month: 'short' })
}

const CARE_ICONS: Record<string, string> = {
  watering: '💧',
  light: '☀️',
  ph: '🧪',
  temperature: '🌡️',
  fertilizer: '🌱',
}

const CARE_LABELS: Record<string, string> = {
  watering: 'Riego',
  light: 'Luz',
  ph: 'pH',
  temperature: 'Temperatura',
  fertilizer: 'Fertilizante',
}

interface ChartData {
  date: string
  fullDate: string
  health: number | null
  status: string
}

function HealthChart({ photos }: { photos: Photo[] }) {
  const data: ChartData[] = photos
    .slice()
    .sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime())
    .map(p => ({
      date: formatDateShort(p.created_at),
      fullDate: formatDate(p.created_at),
      health: p.health_percentage,
      status: p.health_status,
    }))

  if (data.length === 0) return null

  const getColor = (pct: number | null) => {
    if (pct === null) return '#f5c31c'
    if (pct >= 80) return '#6fba2c'
    if (pct >= 40) return '#f5c31c'
    return '#e05a5a'
  }

  // Last known health percentage for color
  const lastHealth = data[data.length - 1]?.health
  const areaColor = getColor(lastHealth)

  return (
    <div className="chart-wrapper">
      <div className="chart-title">📈 Evolución de Salud a lo Largo del Tiempo</div>
      <ResponsiveContainer width="100%" height={220}>
        <AreaChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
          <defs>
            <linearGradient id="healthGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={areaColor} stopOpacity={0.3} />
              <stop offset="95%" stopColor={areaColor} stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#e8dcc8" />
          <XAxis
            dataKey="date"
            tick={{ fontSize: 11, fill: '#9f927d', fontFamily: 'Nunito, sans-serif', fontWeight: 600 }}
            axisLine={{ stroke: '#c4b89e' }}
            tickLine={false}
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fontSize: 11, fill: '#9f927d', fontFamily: 'Nunito, sans-serif', fontWeight: 600 }}
            axisLine={{ stroke: '#c4b89e' }}
            tickLine={false}
            tickFormatter={v => `${v}%`}
          />
          <RechartsTooltip
            contentStyle={{
              background: 'rgb(247, 243, 223)',
              border: '2px solid #c4b89e',
              borderRadius: 14,
              fontFamily: 'Nunito, sans-serif',
              fontSize: 13,
              fontWeight: 600,
              color: '#725d42',
              boxShadow: '0 4px 12px rgba(61,52,40,0.12)',
            }}
            formatter={(value: number | string) => [`${value}%`, 'Salud']}
            labelFormatter={(label: ReactNode, payload) => {
              const item = payload?.[0]?.payload as ChartData | undefined
              return item ? item.fullDate : label
            }}
          />
          <ReferenceLine y={80} stroke="#6fba2c" strokeDasharray="4 4" strokeOpacity={0.5} />
          <ReferenceLine y={40} stroke="#f5c31c" strokeDasharray="4 4" strokeOpacity={0.5} />
          <Area
            type="monotone"
            dataKey="health"
            name="Salud"
            stroke={areaColor}
            strokeWidth={3}
            fill="url(#healthGrad)"
            dot={{ fill: areaColor, strokeWidth: 2, r: 5, stroke: '#fff' }}
            activeDot={{ r: 7, strokeWidth: 2, stroke: '#fff' }}
            connectNulls={false}
          />
        </AreaChart>
      </ResponsiveContainer>
      <div style={{ display: 'flex', gap: 20, marginTop: 12, fontSize: 11, color: 'var(--text-secondary)', fontWeight: 600 }}>
        <span><span style={{ color: '#6fba2c' }}>—</span> Saludable (&gt;80%)</span>
        <span><span style={{ color: '#f5c31c' }}>—</span> Atención (40–80%)</span>
        <span><span style={{ color: '#e05a5a' }}>—</span> Crítico (&lt;40%)</span>
      </div>
    </div>
  )
}

function HistoryCard({ photo }: { photo: Photo }) {
  const hCls = getHealthClass(photo.health_percentage)
  return (
    <div className="history-card">
      <img
        src={`/${photo.image_path}`}
        alt="Historial"
        className="history-card-image"
        onError={(e) => {
          const target = e.target as HTMLImageElement
          target.style.display = 'none'
        }}
      />
      <div className="history-card-body">
        <div className="history-card-date">
          📅 {formatDate(photo.created_at)}
          {photo.city && <span> · 📍 {photo.city}</span>}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
          <span className={`health-status-badge ${hCls}`}>
            {hCls === 'healthy' ? '✅' : hCls === 'warning' ? '⚠️' : '🚨'} {photo.health_status}
          </span>
          {photo.health_percentage != null && (
            <span style={{ fontSize: 16, fontWeight: 900, color: hCls === 'healthy' ? '#5a9e1e' : hCls === 'warning' ? '#c89010' : '#c94444' }}>
              {photo.health_percentage}%
            </span>
          )}
        </div>
        {photo.possible_issue && (
          <div className="history-card-issue">🔍 {photo.possible_issue}</div>
        )}
        {photo.ai_response && (
          <div className="history-card-response">🤖 {photo.ai_response}</div>
        )}
      </div>
    </div>
  )
}

export default function PlantDetail({ plant: initialPlant, onBack }: PlantDetailProps) {
  const { data: plant } = usePlant(initialPlant.id)
  const { data: history } = usePlantHistory(initialPlant.id)
  const uploadPhoto = useUploadPhoto(initialPlant.id)
  const fileRef = useRef<HTMLInputElement>(null)

  const [showLocationModal, setShowLocationModal] = useState(false)
  const [selectedCountry, setSelectedCountry] = useState<string | null>(null)
  const [selectedCity, setSelectedCity] = useState<string | null>(null)
  const [pendingFile, setPendingFile] = useState<File | null>(null)

  const { data: countries = [], isLoading: loadingCountries } = useCountries(showLocationModal)
  const { data: cities = [], isLoading: loadingCities } = useCities(selectedCountry ?? '', showLocationModal)

  const currentPlant = plant ?? initialPlant
  const photos = history ?? currentPlant.photos ?? []
  const latestPhoto = [...photos].sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  )[0]

  const hCls = getHealthClass(currentPlant.health_percentage)

  const handleUpload = (file: File) => {
    setPendingFile(file)
    setSelectedCountry(null)
    setSelectedCity(null)
    setShowLocationModal(true)
  }

  const handleConfirmUpload = async () => {
    if (!pendingFile) return
    const formData = new FormData()
    formData.append('file', pendingFile)
    if (selectedCity) {
      formData.append('city', selectedCity)
    }
    try {
      await uploadPhoto.mutateAsync(formData)
    } catch (e) {
      console.error(e)
    } finally {
      setShowLocationModal(false)
      setPendingFile(null)
    }
  }

  const careRec = latestPhoto?.care_recommendation

  const sortedHistory = [...photos].sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  )

  return (
    <div className="fade-in">
      {/* Header */}
      <div className="detail-header">
        <button className="back-button" onClick={onBack}>
          ← Mis Plantas
        </button>
        <Title size="middle" color="app-green">Historial de la Planta 🌿</Title>
      </div>

      {/* Hero section */}
      <div className="detail-hero">
        {latestPhoto ? (
          <img
            src={`/${latestPhoto.image_path}`}
            alt={currentPlant.name}
            className="detail-hero-image"
            onError={(e) => {
              const t = e.target as HTMLImageElement
              t.style.display = 'none'
              t.nextElementSibling?.setAttribute('style', 'display: flex')
            }}
          />
        ) : (
          <div className="detail-hero-image-placeholder">🌿</div>
        )}

        <div className="detail-info-section">
          <div>
            <div className="detail-plant-name">{currentPlant.name || 'Planta sin nombre'}</div>
            <div className="detail-plant-species">
              🌿 {currentPlant.species || 'Especie no identificada'}
            </div>
          </div>

          {/* Health block */}
          <div className="detail-health-block">
            <div className="detail-health-label">Estado de Salud Actual</div>
            {currentPlant.health_percentage != null ? (
              <>
                <div className={`detail-health-percentage ${hCls}`}>
                  {currentPlant.health_percentage}%
                </div>
                <div style={{ marginTop: 8 }}>
                  <div className="health-bar-track" style={{ height: 14 }}>
                    <div
                      className={`health-bar-fill ${hCls}`}
                      style={{ width: `${currentPlant.health_percentage}%` }}
                    />
                  </div>
                </div>
                <div style={{ marginTop: 10 }}>
                  <span className={`health-status-badge ${hCls}`}>
                    {hCls === 'healthy' ? '✅ SALUDABLE' : hCls === 'warning' ? '⚠️ ATENCIÓN' : '🚨 CRÍTICO'}
                  </span>
                </div>
              </>
            ) : (
              <div style={{ color: 'var(--text-secondary)', fontStyle: 'italic', fontSize: 14 }}>
                Sin análisis todavía
              </div>
            )}
          </div>

          {/* Upload new photo */}
          <div>
            <div className="detail-health-label" style={{ marginBottom: 8 }}>Actualizar análisis</div>
            <div
              className="upload-section"
              style={{ padding: '16px 20px', textAlign: 'left' }}
              onClick={() => fileRef.current?.click()}
            >
              <input
                ref={fileRef}
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                style={{ display: 'none' }}
                onChange={e => {
                  const f = e.target.files?.[0]
                  if (f) handleUpload(f)
                  e.target.value = ''
                }}
              />
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <span style={{ fontSize: 28 }}>📷</span>
                <div>
                  <div className="upload-section-text">Subir nueva foto</div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 2 }}>
                    La IA analizará el estado actual
                  </div>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4, fontStyle: 'italic' }}>
                    💡 Foto clara, buena luz y sin objetos de fondo para mejor análisis
                  </div>
                </div>
              </div>
            </div>
          </div>

          {latestPhoto?.possible_issue && (
            <Card color="app-yellow">
              <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 6 }}>
                🔍 Problema detectado
              </div>
              <div style={{ fontSize: 13, lineHeight: 1.6 }}>
                {latestPhoto.possible_issue}
              </div>
            </Card>
          )}
        </div>
      </div>

      {/* Health Chart */}
      <HealthChart photos={photos} />

      {/* Care Recommendations */}
      {careRec && (
        <div style={{ marginBottom: 28 }}>
          <Title size="small" color="app-teal" style={{ marginBottom: 16 }}>
            💚 Cuidados Recomendados
          </Title>
          <div className="care-grid">
            {(Object.keys(CARE_LABELS) as Array<keyof typeof CARE_LABELS>).map(key => (
              <Tooltip
                key={key}
                title={careRec[key as keyof typeof careRec] || 'No disponible'}
                placement="top"
              >
                <div className="care-item">
                  <span className="care-item-icon">{CARE_ICONS[key]}</span>
                  <span className="care-item-label">{CARE_LABELS[key]}</span>
                  <span className="care-item-value">
                    {careRec[key as keyof typeof careRec] || 'No disponible'}
                  </span>
                </div>
              </Tooltip>
            ))}
          </div>
        </div>
      )}

      {/* AI Full Analysis — Collapse */}
      {latestPhoto?.ai_response && (
        <div style={{ marginBottom: 28 }}>
          <Collapse
            question="🤖 Ver análisis completo de la IA"
            answer={
              <div style={{ fontSize: 14, lineHeight: 1.7, color: 'var(--text-body)', padding: '4px 0 8px' }}>
                {latestPhoto.ai_response}
              </div>
            }
          />
        </div>
      )}

      {/* Photo History */}
      <div style={{ marginBottom: 40 }}>
        <Title size="small" color="app-orange" style={{ marginBottom: 16 }}>
          📸 Historial de Fotos ({sortedHistory.length})
        </Title>
        {sortedHistory.length === 0 ? (
          <div className="empty-state" style={{ padding: '32px 16px' }}>
            <div className="empty-state-emoji" style={{ fontSize: 48 }}>📷</div>
            <div className="empty-state-title">Sin historial</div>
            <div className="empty-state-desc">Sube tu primera foto para empezar el seguimiento</div>
          </div>
        ) : (
          <div className="history-grid">
            {sortedHistory.map(photo => (
              <HistoryCard key={photo.id} photo={photo} />
            ))}
          </div>
        )}
      </div>

      {/* Location selection modal */}
      <Modal
        open={showLocationModal}
        title="📍 ¿Dónde está tu planta?"
        onClose={() => setShowLocationModal(false)}
        footer={null}
        typewriter={false}
      >
        <div style={{ marginBottom: 12, fontSize: 14, color: '#725d42' }}>
          Selecciona tu ubicación para recomendaciones de clima precisas
        </div>

        <div style={{ marginBottom: 16 }}>
          <Select
            value={selectedCountry ?? ''}
            options={countries.map(c => ({ key: c, label: c }))}
            onChange={val => {
              setSelectedCountry(val)
              setSelectedCity(null)
            }}
            placeholder={loadingCountries ? 'Cargando países...' : 'Seleccionar país'}
          />
        </div>

        {selectedCountry && (
          <div style={{ marginBottom: 16 }}>
            <Select
              value={selectedCity ?? ''}
              options={cities.map(c => ({ key: c, label: c }))}
              onChange={val => setSelectedCity(val)}
              placeholder={loadingCities ? 'Cargando ciudades...' : 'Seleccionar ciudad'}
            />
          </div>
        )}

        <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end', marginTop: 20 }}>
          <Button onClick={() => setShowLocationModal(false)}>
            Cancelar
          </Button>
          <Button
            type="primary"
            onClick={handleConfirmUpload}
            disabled={!selectedCity}
          >
            📷 Subir foto
          </Button>
        </div>
      </Modal>

      <Loading active={uploadPhoto.isPending} />
    </div>
  )
}
