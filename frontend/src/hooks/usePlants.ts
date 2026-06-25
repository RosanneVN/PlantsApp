import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import type { Plant, Photo } from '../types'

const API_BASE = ''

// ===== FETCH ALL PLANTS =====
export function usePlants() {
  return useQuery<Plant[]>({
    queryKey: ['plants'],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/plants/`)
      if (res.status === 404) return []
      if (!res.ok) throw new Error('Error al cargar las plantas')
      return res.json()
    },
  })
}

// ===== FETCH SINGLE PLANT =====
export function usePlant(plantId: number) {
  return useQuery<Plant>({
    queryKey: ['plant', plantId],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/plants/${plantId}`)
      if (!res.ok) throw new Error('Planta no encontrada')
      return res.json()
    },
    enabled: !!plantId,
  })
}

// ===== FETCH PHOTO HISTORY =====
export function usePlantHistory(plantId: number) {
  return useQuery<Photo[]>({
    queryKey: ['plantHistory', plantId],
    queryFn: async () => {
      const res = await fetch(`${API_BASE}/plants/${plantId}/history`)
      if (res.status === 404) return []
      if (!res.ok) throw new Error('Error al cargar el historial')
      return res.json()
    },
    enabled: !!plantId,
  })
}

// ===== CREATE PLANT =====
export function useCreatePlant() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (formData: FormData) => {
      const res = await fetch(`${API_BASE}/plants/`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail || 'Error al crear la planta')
      }
      return res.json() as Promise<Plant>
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plants'] })
    },
  })
}

// ===== UPLOAD NEW PHOTO =====
export function useUploadPhoto(plantId: number) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (formData: FormData) => {
      const res = await fetch(`${API_BASE}/plants/${plantId}/photo`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const err = await res.json().catch(() => ({}))
        throw new Error(err.detail || 'Error al subir la foto')
      }
      return res.json() as Promise<Photo>
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plant', plantId] })
      queryClient.invalidateQueries({ queryKey: ['plantHistory', plantId] })
      queryClient.invalidateQueries({ queryKey: ['plants'] })
    },
  })
}

// ===== DELETE PLANT =====
export function useDeletePlant() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (plantId: number) => {
      const res = await fetch(`${API_BASE}/plants/${plantId}`, {
        method: 'DELETE',
      })
      if (!res.ok) throw new Error('Error al eliminar la planta')
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plants'] })
    },
  })
}
