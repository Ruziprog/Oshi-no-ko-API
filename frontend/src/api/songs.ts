import api from './client'
import type {
    Song,
    SongCredit,
    SongLyricSource
} from '../types/songs'

export async function getSongs(): Promise<Song[]> {
    const response = await api.get<Song[]>('/songs')

    return response.data
}

export async function getSongById(id: string): Promise<Song> {
    const response = await api.get<Song>(`/songs/${id}`)

    return response.data
}

export async function getSongCredits(
    songId: string
): Promise<SongCredit[]> {
    const response = await api.get<SongCredit[]>(
        `/songs/${songId}/credits`
    )

    return response.data
}


export async function createSongCredit(
    songId: string,
    data: Omit<SongCredit, 'id'>
): Promise<SongCredit> {
    const response = await api.post<SongCredit>(
        `/songs/${songId}/credits`,
        data
    )

    return response.data
}


export async function getSongLyricSources(
    songId: string
): Promise<SongLyricSource[]> {
    const response = await api.get<SongLyricSource[]>(
        `/songs/${songId}/lyric-sources`
    )

    return response.data
}


export async function createSongLyricSource(
    songId: string,
    data: Omit<SongLyricSource, 'id' | 'accessed_at'>
): Promise<SongLyricSource> {
    const response = await api.post<SongLyricSource>(
        `/songs/${songId}/lyric-sources`,
        data
    )

    return response.data
}