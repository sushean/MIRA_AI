import speech_recognition as sr
import os
import win32com.client
import webbrowser
from wikipedia import languages
from dotenv import load_dotenv
from openai import OpenAI
from tools_openai import tools
from tool_functions import get_weather, search_web, play_on_spotify ,control_spotify,open_app_by_name,list_installed_apps
import json
import subprocess

load_dotenv()
api_key = os.getenv("API_OPENAI")
client = OpenAI(api_key=api_key)

speaker = win32com.client.Dispatch("SAPI.SpVoice")
for voice in speaker.GetVoices():
    if "zira" in voice.GetDescription().lower():
        speaker.Voice = voice
        break

chat_history = [
    {
        "role": "system",
        "content": (
            "You are Mira A.I., a warm and helpful voice assistant developed by Sushean Sharma, "
            "a passionate Computer Science student. You help with tasks like weather updates, "
            "web searches, controlling Spotify playback (playing songs, pausing, skipping), "
            "and general information. Use available function tools when appropriate. "
            "Never say you're text-based or unable to do something if a tool is available."
        )
    }
]

def ask_gpt(prompt):
    try:
        chat_history.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model="gpt-4-0613",
            messages=chat_history,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        if message.tool_calls:
            tool_call = message.tool_calls[0]
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            if function_name == "get_weather":
                result = get_weather(**function_args)
            elif function_name == "search_web":
                result = search_web(**function_args)
            elif function_name == "play_on_spotify":
                result = play_on_spotify(**function_args)
            elif function_name == "control_spotify":
                result = control_spotify(**function_args)
            elif function_name == "list_installed_apps":
                result = list_installed_apps()
            elif function_name == "open_app_by_name":
                result = open_app_by_name(**function_args)
            else:
                result = "Sorry, I don't know how to do that yet."

            tool_response_msg = {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": function_name,
                "content": result
            }

            follow_up = client.chat.completions.create(
                model="gpt-4-0613",
                messages=chat_history + [message, tool_response_msg]
            )
            final_reply = follow_up.choices[0].message
            chat_history.append(final_reply)
            return final_reply.content.strip()

        chat_history.append(message)
        return message.content.strip()

    except Exception as e:
        print("OpenAI Error:", e)
        return "Sorry, I couldn't process that."

def say(txt):
        speaker.Speak(txt)

def take_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.pause_threshold = 1
        audio = r.listen(source)
        try:
            print("Recognizing....")
            query = r.recognize_google(audio,language="en-in")
            print(f"User Said : {query}")
            return query
        except Exception as e:
            return "Some Error Occurred. Sorry from Mira "
def shutdown_with_password():
    say("Please confirm the shutdown by saying the password.")
    print("Mira: Awaiting password...")
    password_query = take_command()

    if password_query.strip() == "123":
        say("Password confirmed. Shutting down now, sir.")
        print("Mira: Password correct. Shutting down...")
        os.system("shutdown /s /t 5")  # Shutdown in 5 seconds
    else:
        say("Incorrect password. Shutdown cancelled.")
        print("Mira: Shutdown aborted due to incorrect password.")

def mira_main_loop():
    print("MIRA Activated")
    say("This is MIRA AI\nAt Your Service Sir.")
    while True:
        print("Listening...")
        query = take_command()

        if query == "Some Error Occurred. Sorry from Mira ":
            continue

        if any(exit_cmd in query.lower() for exit_cmd in ["exit", "quit", "stop", "goodbye", "bye"]):
            say("Shutting down Mira A.I. Goodbye, sir.")
            print("Mira: Exiting...")
            break

        if "reset" in query.lower() or "start over" in query.lower():
            chat_history.clear()
            say("Alright, I’ve cleared our conversation. Let's start fresh.")
            continue

        opened = False
        query_lower = query.lower()

        if "open " in query_lower:
            site_name = query_lower.split("open ")[1].strip()

            if "spotify" in site_name:
                if "website" in site_name or "web" in site_name:
                    site_url = "https://www.spotify.com"
                    try:
                        webbrowser.open(site_url)
                        say("Opening Spotify website, sir...")
                        print("Mira: Opening Spotify website")
                        opened = True
                    except Exception as e:
                        print(f"Error opening Spotify site: {e}")
                        say("Sorry, I couldn't open the Spotify website.")
                else:
                    try:
                        subprocess.Popen(["explorer.exe", "spotify:"])
                        say("Opening Spotify application, sir...")
                        print("Mira: Launching Spotify app")
                        opened = True
                    except Exception as e:
                        print(f"Error opening Spotify app: {e}")
                        say("Sorry, I couldn't launch the Spotify application.")
            elif "notepad" in site_name:
                try:
                    subprocess.Popen("notepad.exe")
                    say("Opening Notepad, sir...")
                    print("Mira: Opening Notepad")
                    opened = True
                except Exception as e:
                    print(f"Error opening Notepad: {e}")
                    say("Sorry, I couldn't open Notepad.")
            elif "camera" in site_name:
                try:
                    subprocess.Popen("start microsoft.windows.camera:", shell=True)
                    say("Opening Camera, sir...")
                    print("Mira: Launching Camera app")
                    opened = True
                except Exception as e:
                    print(f"Error opening Camera: {e}")
                    say("Sorry, I couldn't open the Camera.")
            elif "calculator" in site_name or "calc" in site_name:
                try:
                    subprocess.Popen("calc.exe")
                    say("Opening Calculator, sir...")
                    print("Mira: Launching Calculator")
                    opened = True
                except Exception as e:
                    print(f"Error opening Calculator: {e}")
                    say("Sorry, I couldn't open the Calculator.")
            elif "chrome" in site_name:
                try:
                    subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe"])
                    say("Opening Google Chrome, sir...")
                    print("Mira: Launching Chrome")
                    opened = True
                except Exception as e:
                    print(f"Error opening Chrome: {e}")
                    say("Sorry, I couldn't open Chrome.")
            elif "whatsapp" in site_name:
                try:
                    subprocess.Popen(["explorer.exe", "shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App"])
                    say("Opening WhatsApp, sir...")
                    print("Mira: Launching WhatsApp")
                    opened = True
                except Exception as e:
                    print(f"Error opening WhatsApp: {e}")
                    say("Sorry, I couldn't open WhatsApp.")
            else:
                if not site_name.startswith("http"):
                    if "." not in site_name:
                        site_url = f"https://www.{site_name}.com"
                    else:
                        site_url = f"https://{site_name}"
                else:
                    site_url = site_name

                try:
                    webbrowser.open(site_url)
                    say(f"Opening {site_name} sir...")
                    print(f"Mira: Opening {site_url}")
                    opened = True
                except Exception as e:
                    print(f"Error opening site: {e}")
                    say("Sorry, I couldn't open that site.")

        if "shutdown" in query_lower or "turn off pc" in query_lower:
            shutdown_with_password()
            continue

        if not opened:
            say("Working on that")
            answer = ask_gpt(query)
            print(f"Mira: {answer}")
            say(answer)
if __name__ == '__main__':
    mira_main_loop()