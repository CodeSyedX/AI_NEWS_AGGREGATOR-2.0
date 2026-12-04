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

/**
 * The confirmed current session's user id. Data API requests carry this session's JWT,
 * so querying only after it exists means RLS (auth.uid() = id) sees the right user.
 */
async function requireSessionUserId(): Promise<string> {
  const {
    data: { session },
  } = await supabase.auth.getSession()
  if (!session) throw new Error('You are signed out. Please sign in again.')
  return session.user.id
}

export function useProfile() {
  const { user, session, loading } = useAuth()
  const queryClient = useQueryClient()
  const key = profileKey(user?.id)

  const query = useQuery({
    queryKey: key,
    // Only once the auth state is restored and a session is confirmed.
    enabled: !loading && !!session,
    queryFn: async (): Promise<UserProfile | null> => {
      const userId = await requireSessionUserId()
      const { data, error } = await supabase
        .from('user_profiles')
        .select('*')
        .eq('id', userId)
        .maybeSingle()
      if (error) throw error
      return data as UserProfile | null
    },
  })

  const createProfile = useMutation({
    mutationFn: async (input: ProfileInput) => {
      const { data, error } = await supabase
        .from('user_profiles')
        .insert({ id: await requireSessionUserId(), ...input })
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
        .eq('id', await requireSessionUserId())
        .select()
        .single()
      if (error) throw error
      return data as UserProfile
    },
    onSuccess: (profile) => queryClient.setQueryData(key, profile),
  })

  const deleteProfile = useMutation({
    mutationFn: async () => {
      const { error } = await supabase.from('user_profiles').delete().eq('id', await requireSessionUserId())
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
