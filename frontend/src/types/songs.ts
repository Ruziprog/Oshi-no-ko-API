export interface Song {
    id: string
    title: string
    song_type: string
    season: number
    episode: number | null
    cover_url: string | null
    idol_ids: string[]
    idol_names: string[]
}