import api from './client'
import type { Song } from '../types/songs'

export async function getSongs(): Promise<Song[]> {
    const response = await api.get<Song[]>('/songs')

    return response.data
}

export async function getSongById(id: string): Promise<Song> {
    const response = await api.get<Song>(`/songs/${id}`)

    return response.data
}