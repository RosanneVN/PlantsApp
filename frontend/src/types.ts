// Tipos compartidos para la aplicación PlantsApp

export interface CareRecommendation {
  watering: string
  light: string
  ph: string
  temperature: string
  fertilizer: string
}

export interface Photo {
  id: number
  plant_id: number
  image_path: string
  health_status: 'HEALTHY' | 'WARNING' | 'CRITICAL'
  health_percentage: number | null
  possible_issue: string
  care_recommendation: CareRecommendation
  ai_response: string
  city: string | null
  created_at: string
}

export interface Plant {
  id: number
  name: string
  species: string | null
  health_percentage: number | null
  created_at: string
  photos: Photo[]
}

// ------------------------------------------------------------------
// Autenticación
// ------------------------------------------------------------------

export interface User {
  id: number
  username: string
  full_name: string
  email: string
  disabled: boolean
  created_at: string
}

export interface Token {
  access_token: string
  token_type: string
}

export interface RegisterData {
  username: string
  full_name: string
  email: string
  password: string
}
