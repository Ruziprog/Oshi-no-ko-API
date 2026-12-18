
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getSongById, getSongCredits, getSongLyricSources, createSongCredit } from '../api/songs'
import type { Song, SongCredit, SongLyricSource } from '../types/songs'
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
    const [credits, setCredits] = useState<SongCredit[]>([])
    const [creditRole, setCreditRole] = useState('')
    const [creditName, setCreditName] = useState('')
    const [creditAlias, setCreditAlias] = useState('')
    const [creditError, setCreditError] = useState<string | null>(null)
    const [creditLoading, setCreditLoading] = useState(false)
    const [lyricSources, setLyricSources] = useState<SongLyricSource[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    const [lyricsMode, setLyricsMode] = useState<
        'original' | 'romanized' | 'translation'
    >('original')

    async function handleAddCredit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (!id) return

    try {
        setCreditLoading(true)
        setCreditError(null)

        const newCredit = await createSongCredit(id, {
            role: creditRole.trim(),
            name: creditName.trim(),
            credited_as: creditAlias.trim() || null
        })

        setCredits(previous => [...previous, newCredit])

        setCreditRole('')
        setCreditName('')
        setCreditAlias('')
    } catch (error) {
        console.error('Failed to add song credit:', error)
        setCreditError('Failed to add credit.')
    } finally {
        setCreditLoading(false)
    }
}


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

                const [creditsData, sourcesData] = await Promise.all([
                    getSongCredits(id).catch(error => {
                        console.error('Failed to fetch song credits:', error)
                        return []
                    }),
                    getSongLyricSources(id).catch(error => {
                        console.error('Failed to fetch lyric sources:', error)
                        return []
                    })
                ])

                setCredits(creditsData)
                setLyricSources(sourcesData)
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

            <section className="song-credits">
            <h2>Credits</h2>

            <form className="credit-form" onSubmit={handleAddCredit}>
                <h3>Add Credit</h3>

                <input
                    type="text"
                    placeholder="Role (Composer, Lyricist...)"
                    value={creditRole}
                    onChange={event => setCreditRole(event.target.value)}
                    required
                    maxLength={50}
                />

                <input
                    type="text"
                    placeholder="Full name"
                    value={creditName}
                    onChange={event => setCreditName(event.target.value)}
                    required
                    maxLength={100}
                />

                <input
                    type="text"
                    placeholder="Credited as (optional)"
                    value={creditAlias}
                    onChange={event => setCreditAlias(event.target.value)}
                    maxLength={100}
                />

                {creditError && (
                    <p className="form-error">{creditError}</p>
                )}

                <button type="submit" disabled={creditLoading}>
                    {creditLoading ? 'Adding...' : 'Add Credit'}
                </button>
            </form>

            {credits.length > 0 ? (
                <div className="credits-list">
                    {credits.map(credit => (
                        <div className="credit-item" key={credit.id}>
                            <span className="credit-role">
                                {credit.role}
                            </span>

                            <span className="credit-name">
                                {credit.name}
                            </span>

                            {credit.credited_as && (
                                <span className="credit-alias">
                                    ({credit.credited_as})
                                </span>
                            )}
                        </div>
                    ))}
                </div>
            ) : (
                <p>No credits available.</p>
            )}
        </section>

        <section className="song-lyric-sources">
            <h2>Lyrics Sources</h2>

            {lyricSources.length > 0 ? (
                <div className="lyric-sources-list">
                    {lyricSources.map(source => (
                        <div className="lyric-source-item" key={source.id}>
                            <div className="lyric-source-info">
                                <span className="lyric-source-type">
                                    {source.lyrics_type}
                                </span>

                                <span className="lyric-source-name">
                                    {source.source_name}
                                </span>

                                {source.contributor && (
                                    <span className="lyric-source-contributor">
                                        Added by: {source.contributor}
                                    </span>
                                )}
                            </div>

                            <a
                                href={source.source_url}
                                target="_blank"
                                rel="noopener noreferrer"
                            >
                                Visit source ↗
                            </a>
                        </div>
                    ))}
                </div>
            ) : (
                <p>No lyric sources available.</p>
            )}
        </section>
        </main>
    )
}

export default SongDetail
