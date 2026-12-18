export interface Song {
    id: string
    title: string
    song_type: string
    season: number
    episode: number | null
    cover_url: string | null
    lyrics_original: string | null
    lyrics_romanized: string | null
    lyrics_translation: string | null
    lyrics_source: string | null
    lyrics_source_url: string | null
    idol_ids: string[]
    idol_names: string[]
}

export interface SongCredit {
    id: string
    role: string
    name: string
    credited_as: string | null
}

export interface SongLyricSource {
    id: string
    lyrics_type: string
    source_name: string
    source_url: string
    contributor: string | null
    accessed_at: string
}