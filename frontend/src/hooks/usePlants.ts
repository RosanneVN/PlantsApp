import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiGet, apiPost, apiDelete, ApiError } from '../lib/api'
import type { Plant, Photo } from '../types'

// ===== FETCH ALL PLANTS =====
export function usePlants() {
  return useQuery<Plant[]>({
    queryKey: ['plants'],
    queryFn: async () => {
      try {
        return await apiGet<Plant[]>('/plants/')
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) return []
        throw new Error('Error al cargar las plantas', { cause: err })
      }
    },
  })
}

// ===== FETCH SINGLE PLANT =====
export function usePlant(plantId: number) {
  return useQuery<Plant>({
    queryKey: ['plant', plantId],
    queryFn: async () => {
      return await apiGet<Plant>(`/plants/${plantId}`)
    },
    enabled: !!plantId,
  })
}

// ===== FETCH PHOTO HISTORY =====
export function usePlantHistory(plantId: number) {
  return useQuery<Photo[]>({
    queryKey: ['plantHistory', plantId],
    queryFn: async () => {
      try {
        return await apiGet<Photo[]>(`/plants/${plantId}/history`)
      } catch (err) {
        if (err instanceof ApiError && err.status === 404) return []
        throw new Error('Error al cargar el historial', { cause: err })
      }
    },
    enabled: !!plantId,
  })
}

// ===== CREATE PLANT =====
export function useCreatePlant() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (formData: FormData) => {
      try {
        return await apiPost<Plant>('/plants/', formData, true)
      } catch (err) {
        if (err instanceof ApiError) throw new Error(err.detail || 'Error al crear la planta', { cause: err })
        throw new Error('Error al crear la planta', { cause: err })
      }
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
      try {
        return await apiPost<Photo>(`/plants/${plantId}/photo`, formData, true)
      } catch (err) {
        if (err instanceof ApiError) throw new Error(err.detail || 'Error al subir la foto', { cause: err })
        throw new Error('Error al subir la foto', { cause: err })
      }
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
      await apiDelete(`/plants/${plantId}`)
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['plants'] })
    },
  })
}
