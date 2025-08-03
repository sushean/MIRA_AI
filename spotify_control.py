import subprocess
import time
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from dotenv import load_dotenv

load_dotenv()
client_id = os.getenv("SPOTIPY_CLIENT_ID")
client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")
redirect_uri = os.getenv("SPOTIPY_REDIRECT_URI")

def open_spotify_app():
    try:
        subprocess.Popen(["explorer.exe", "spotify:"])
        time.sleep(5)  # Wait for the app to open
    except Exception as e:
        print("Could not open Spotify:", e)

def play_song(song_name):
    open_spotify_app()

    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri,
        scope="user-modify-playback-state user-read-playback-state"
    ))

    # Split song and artist if present in query (e.g., "Starboy by The Weeknd")
    if " by " in song_name.lower():
        parts = song_name.lower().split(" by ")
        track = parts[0].strip()
        artist = parts[1].strip()
        query = f'track:"{track}" artist:"{artist}"'
    else:
        query = f'track:"{song_name}"'

    results = sp.search(q=query, type="track", limit=1)

    if not results["tracks"]["items"]:
        return f"Could not find the song '{song_name}' on Spotify."

    track_info = results["tracks"]["items"][0]
    track_uri = track_info["uri"]
    track_name = track_info["name"]
    track_artist = track_info["artists"][0]["name"]

    devices = sp.devices()["devices"]
    if not devices:
        return "No active Spotify device found. Please open the Spotify app."

    device_id = devices[0]["id"]
    sp.start_playback(device_id=device_id, uris=[track_uri])

    return f"I'm now playing '{track_name}' by {track_artist} on Spotify. Enjoy your music!"

