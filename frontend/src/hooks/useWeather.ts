import { useQuery } from '@tanstack/react-query'

const API_BASE = ''

// ===== FETCH COUNTRIES =====
export function useCountries(enabled = true) {
  return useQuery<string[]>({
    queryKey: ['countries'],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/weather/countries`)
      if (!res.ok) throw new Error('Error al cargar los países')
      return res.json()
    },
    enabled,
    staleTime: 5 * 60 * 1000, // Cache 5 min - países no cambian frecuentemente
  })
}

// ===== FETCH CITIES FOR A COUNTRY =====
export function useCities(country: string, enabled = true) {
  return useQuery<string[]>({
    queryKey: ['cities', country],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/weather/countries/${encodeURIComponent(country)}/cities`)
      if (!res.ok) throw new Error('Error al cargar las ciudades')
      return res.json()
    },
    enabled: enabled && !!country,
    staleTime: 5 * 60 * 1000,
  })
}
