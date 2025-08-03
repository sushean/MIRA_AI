weather_tool = {
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current temperature and conditions for a given location.",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "City and country name, e.g., Jammu, India"
                }
            },
            "required": ["location"]
        }
    }
}
search_tool = {
    "type": "function",
    "function": {
        "name": "search_web",
        "description": "Searches the web for real-time results about the user's query.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search term, e.g., 'Saiyaara movie', 'latest news', 'Elon Musk today'"
                }
            },
            "required": ["query"]
        }
    }
}
play_on_spotify_tool = {
    "type": "function",
    "function": {
        "name": "play_on_spotify",
        "description": "Plays a song on Spotify.",
        "parameters": {
            "type": "object",
            "properties": {
                "song_name": {
                    "type": "string",
                    "description": "Name of the song to play."
                }
            },
            "required": ["song_name"]
        }
    }
}
spotify_control_tool = {
    "type": "function",
    "function": {
        "name": "control_spotify",
        "description": "Controls Spotify playback (e.g. next song, pause, resume).",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["next", "previous", "pause", "resume"],
                    "description": "Playback action to perform on Spotify"
                }
            },
            "required": ["action"]
        }
    }
}

open_app_by_name={
    "type": "function",
    "function": {
        "name": "open_app_by_name",
        "description": "Opens an installed application by name.",
        "parameters": {
            "type": "object",
            "properties": {
                "app_name": {
                    "type": "string",
                    "description": "The name of the application to open."
                }
            },
            "required": ["app_name"]
        }
    }
}
list_installed_apps={
    "type": "function",
    "function": {
        "name": "list_installed_apps",
        "description": "Lists all applications installed on the user's system.",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    }
}

tools = [weather_tool, search_tool, play_on_spotify_tool, spotify_control_tool,open_app_by_name,list_installed_apps]