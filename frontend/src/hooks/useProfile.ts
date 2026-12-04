import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { supabase } from '../lib/supabase'
import { useAuth } from './useAuth'

/** Row in public.user_profiles (see app/database/migrations/001_add_user_profiles.sql). */
export type UserProfile = {
  id: string
  digest_email: string
  career_role: string
  /** Postgres TIME, e.g. "08:00:00". */
  schedule_time: string
  timezone: string
  is_active: boolean
  created_at: string
  updated_at: string
}

/** The fields a user edits. RLS only lets them touch their own row. */
export type ProfileInput = Pick<UserProfile, 'digest_email' | 'career_role' | 'schedule_time' | 'timezone'>

const profileKey = (userId: string | undefined) => ['profile', userId] as const

/** "08:00:00" → "08:00" for <input type="time">. */
export const toTimeInput = (time: string) => time.slice(0, 5)

export function useProfile() {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const key = profileKey(user?.id)

  const query = useQuery({
    queryKey: key,
    enabled: !!user,
    queryFn: async (): Promise<UserProfile | null> => {
      const { data, error } = await supabase
        .from('user_profiles')
        .select('*')
        .eq('id', user!.id)
        .maybeSingle()
      if (error) throw error
      return data as UserProfile | null
    },
  })

  const createProfile = useMutation({
    mutationFn: async (input: ProfileInput) => {
      const { data, error } = await supabase
        .from('user_profiles')
        .insert({ id: user!.id, ...input })
        .select()
        .single()
      if (error) throw error
      return data as UserProfile
    },
    onSuccess: (profile) => queryClient.setQueryData(key, profile),
  })

  const updateProfile = useMutation({
    mutationFn: async (input: ProfileInput) => {
      const { data, error } = await supabase
        .from('user_profiles')
        .update(input)
        .eq('id', user!.id)
        .select()
        .single()
      if (error) throw error
      return data as UserProfile
    },
    onSuccess: (profile) => queryClient.setQueryData(key, profile),
  })

  const deleteProfile = useMutation({
    mutationFn: async () => {
      const { error } = await supabase.from('user_profiles').delete().eq('id', user!.id)
      if (error) throw error
    },
    onSuccess: () => queryClient.setQueryData(key, null),
  })

  return {
    profile: query.data ?? null,
    isLoading: query.isLoading,
    error: query.error,
    createProfile,
    updateProfile,
    deleteProfile,
  }
}
