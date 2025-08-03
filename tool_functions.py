import requests
from dotenv import load_dotenv
from spotify_control import play_song
load_dotenv()
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
import winapps

def get_weather(location: str) -> str:
    find_url = "https://ai-weather-by-meteosource.p.rapidapi.com/find_places"
    headers = {
        "x-rapidapi-key": os.getenv("RAPIDAPI_KEY"),
        "x-rapidapi-host": os.getenv("RAPIDAPI_HOST")
    }

    place_resp = requests.get(find_url, headers=headers, params={"text": location, "language": "en"})
    places = place_resp.json()

    if not places:
        return f"Sorry, I couldn't find weather data for {location}."

    lat = places[0]['lat']
    lon = places[0]['lon']

    weather_url = "https://ai-weather-by-meteosource.p.rapidapi.com/current"
    weather_resp = requests.get(weather_url, headers=headers, params={
        "lat": lat,
        "lon": lon,
        "timezone": "auto",
        "language": "en",
        "units": "metric"
    })

    weather = weather_resp.json()['current']

    return (
        f"🌤 {weather['summary']}, "
        f"🌡 {weather['temperature']}°C (Feels like {weather['feels_like']}°C), "
        f"💧 Humidity: {weather['humidity']}%, "
        f"🌬 Wind: {weather['wind']['speed']} km/h {weather['wind']['dir']}"
    )

def search_web(query: str) -> str:
    url = "https://google-search72.p.rapidapi.com/search"

    headers = {
        "x-rapidapi-key": os.getenv("RAPIDAPI_KEY"),
        "x-rapidapi-host": "google-search72.p.rapidapi.com"
    }

    params = {
        "q": query,
        "lr": "en-US",
        "num": "5"
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        data = response.json()

        results = data.get("items", [])
        if not results:
            return "Sorry, I couldn't find anything relevant."

        # Summarize the top 3 results
        summary = "🔎 Here’s what I found:\n\n"
        for item in results[:3]:
            summary += f"📌 {item['title']}\n{item['link']}\n📝 {item['snippet']}\n\n"

        return summary.strip()

    except Exception as e:
        print("Search Error:", e)
        return "Something went wrong while searching the web."

def play_on_spotify(song_name: str) -> str:
    return play_song(song_name)

def control_spotify(action):
    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
        scope="user-modify-playback-state user-read-playback-state"
    ))

    devices = sp.devices().get("devices", [])
    if not devices:
        return "No active Spotify device found."

    device_id = devices[0]["id"]

    try:
        if action == "next":
            sp.next_track(device_id=device_id)
            return "Skipped to the next song."
        elif action == "previous":
            sp.previous_track(device_id=device_id)
            return "Going back to the previous song."
        elif action == "pause":
            sp.pause_playback(device_id=device_id)
            return "Playback paused."
        elif action == "resume":
            sp.start_playback(device_id=device_id)
            return "Resumed playing."
        else:
            return "Unknown action."
    except Exception as e:
        return f"Error while trying to control Spotify: {str(e)}"

installed_app_map = {}

def list_installed_apps():
    global installed_app_map
    try:
        installed_app_map.clear()
        for app in winapps.list_installed():
            if app.name and app.install_location:
                installed_app_map[app.name.lower()] = app.install_location

        if not installed_app_map:
            return "No installed applications were found."

        apps = list(installed_app_map.keys())[:20]
        return "Here are some of the installed apps on your system: " + ", ".join(apps) + "..."
    except Exception as e:
        return f"An error occurred while listing apps: {e}"

def open_app_by_name(app_name):
    global installed_app_map
    try:
        app_name = app_name.lower()
        for name, path in installed_app_map.items():
            if app_name in name:
                os.startfile(path)
                return f"Opening {name}."
        return f"I couldn't find the app named {app_name}."
    except Exception as e:
        return f"Failed to open the app: {e}"

