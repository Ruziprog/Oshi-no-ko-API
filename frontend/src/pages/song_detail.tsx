
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getSongById } from '../api/songs'
import type { Song } from '../types/songs'
import '../styles/song_detail.scss'


function formatLyrics(lyrics: string | null) {
    if (!lyrics) {
        return <p>Lyrics not available.</p>
    }

    return lyrics
        .trim()
        .split(/\n\s*\n/)
        .map((paragraph, index) => (
            <p className="lyrics-paragraph" key={index}>
                {paragraph}
            </p>
        ))
}

function SongDetail() {
    const { id } = useParams()
    const navigate = useNavigate()
    const [isExiting, setIsExiting] = useState(false)

    const [song, setSong] = useState<Song | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    const [lyricsMode, setLyricsMode] = useState<
        'original' | 'romanized' | 'translation'
    >('original')


    function handleBack() {
    if (isExiting) return

    setIsExiting(true)

    setTimeout(() => {
        navigate('/songs')
    }, 450)
}
    useEffect(() => {
        async function fetchSong() {
            if (!id) {
                setError('Invalid song ID.')
                setLoading(false)
                return
            }

            try {
                setLoading(true)
                setError(null)

                const data = await getSongById(id)
                setSong(data)
            } catch (error) {
                console.error('Failed to fetch song:', error)
                setError('Failed to load song.')
            } finally {
                setLoading(false)
            }
        }

        fetchSong()
    }, [id])

    if (loading) {
        return (
            <main className="song-detail-page">
                <p>Loading song...</p>
            </main>
        )
    }

    if (error || !song) {
        return (
            <main className="song-detail-page">
                <button
                    className="back-to-songs"
                    onClick={() => navigate('/songs')}
                >
                    ← Back to Music
                </button>

                <p>{error || 'Song not found.'}</p>
            </main>
        )
    }

    return (
        <main className={`song-detail-page ${isExiting ? 'page-exit' : ''}`}>
            <button
                className="back-to-songs"
                onClick={handleBack}
            >
                ← Back to Music
            </button>

            <div className="song-detail-header">
                {song.cover_url && (
                    <img
                        className="song-detail-cover"
                        src={song.cover_url}
                        alt={`${song.title} cover`}
                    />
                )}

                <div className="song-detail-info">
                    <span className="song-detail-label">
                        OSHI NO KO MUSIC
                    </span>

                    <h1>{song.title}</h1>

                    <p>{song.song_type}</p>
                    <p>Season {song.season}</p>

                    {song.episode !== null && (
                        <p>Episode {song.episode}</p>
                    )}

                    {song.idol_names.length > 0 && (
                        <p className="song-detail-idols">
                            Performed by: {song.idol_names.join(', ')}
                        </p>
                    )}
                </div>
            </div>

            <div className="lyrics-tabs">
                <button
                    className={lyricsMode === 'original' ? 'active' : ''}
                    onClick={() => setLyricsMode('original')}
                >
                    Original
                </button>

                <button
                    className={lyricsMode === 'romanized' ? 'active' : ''}
                    onClick={() => setLyricsMode('romanized')}
                >
                    Romanized
                </button>

                <button
                    className={lyricsMode === 'translation' ? 'active' : ''}
                    onClick={() => setLyricsMode('translation')}
                >
                    English Translation
                </button>
            </div>

            <div className="lyrics-content">
                {lyricsMode === 'original' &&
                    formatLyrics(song.lyrics_original)}

                {lyricsMode === 'romanized' &&
                    formatLyrics(song.lyrics_romanized)}

                {lyricsMode === 'translation' &&
                    formatLyrics(song.lyrics_translation)}
            </div>

            {song.lyrics_source && (
                <p className="lyrics-source">
                    Source: {song.lyrics_source}
                </p>
            )}

            {song.lyrics_source_url && (
                <a
                    href={song.lyrics_source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                >
                    View original source
                </a>
            )}
        </main>
    )
}

export default SongDetail
