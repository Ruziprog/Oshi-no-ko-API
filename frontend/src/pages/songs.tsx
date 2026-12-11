import { useEffect, useState } from 'react'
import { getSongs } from '../api/songs'
import type { Song } from '../types/songs'
import '../styles/songs.scss'
import { useNavigate } from 'react-router-dom'


function renderSongTitle(title: string) {
    return title.split(/([\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff]+)/g).map((part, index) => {
        const isJapanese = /[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff]/.test(part)

        return isJapanese ? (
            <span className="japanese-text" key={index}>{part}</span>
        ) : (
            part
        )
    })
}

function Songs() {
    const [songs, setSongs] = useState<Song[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)
    const navigate = useNavigate()
    const [isExiting, setIsExiting] = useState(false)

    function openSong(id: string) {
    if (isExiting) return

    setIsExiting(true)

    setTimeout(() => {
        navigate(`/songs/${id}`)
    }, 350)
}
    useEffect(() => {
        async function fetchSongs() {
            try {
                const data = await getSongs()
                setSongs(data)
            } catch (error) {
                console.error('Failed to fetch songs:', error)
                setError('Failed to load songs.')
            } finally {
                setLoading(false)
            }
        }

        fetchSongs()
    }, [])

    if (loading) {
        return (
            <main className="songs-page">
                <p className="songs-status">Loading songs...</p>
            </main>
        )
    }

    if (error) {
        return (
            <main className="songs-page">
                <p className="songs-status">{error}</p>
            </main>
        )
    }

    return (
        <main className={`songs-page ${isExiting ? 'catalog-exit' : ''}`}>
            <header className="songs-header">
                <span className="songs-eyebrow">
                    OSHI NO KO DATABASE
                </span>

                <h1>Music</h1>

                <p>Explore the music of Oshi no Ko.</p>
            </header>

            {songs.length === 0 ? (
                <p className="songs-status">
                    No songs found.
                </p>
            ) : (
                <div className="songs-grid">
                    {songs.map((song) => (
                        <article
                            className="song-card"
                            key={song.id}
                            onClick={() => openSong(song.id)}
                        >
                            <div className="song-cover">
                                {song.cover_url ? (
                                    <img
                                        src={song.cover_url}
                                        alt={`${song.title} cover`}
                                        loading="lazy"
                                        onError={(event) => {
                                            event.currentTarget.style.display = 'none'
                                            event.currentTarget.parentElement?.classList.add('cover-failed')
                                        }}
                                    />
                                ) : (
                                    <div className="cover-placeholder">
                                        No cover available
                                    </div>
                                )}
                            </div>

                            <div className="song-info">
                                <h2>{renderSongTitle(song.title)}</h2>

                                <span className="song-type">
                                    {song.song_type}
                                </span>

                                <p className="song-season">
                                    Season {song.season}
                                </p>

                                {song.episode !== null && (
                                    <p className="song-episode">
                                        Episode {song.episode}
                                    </p>
                                )}

                                {song.idol_names.length > 0 && (
                                    <p className="song-idols">
                                        {song.idol_names.join(', ')}
                                    </p>
                                )}
                            </div>
                        </article>
                    ))}
                </div>
            )}
        </main>
    )
}

export default Songs