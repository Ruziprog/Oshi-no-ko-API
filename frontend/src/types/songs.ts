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