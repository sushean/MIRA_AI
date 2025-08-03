
from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
import speech_recognition as sr
import win32com.client
import threading
import queue
import time
import json
import os
from datetime import datetime
import uuid

# Import MIRA AI functions
from main import ask_gpt, chat_history
from tool_functions import get_weather, search_web, play_on_spotify, control_spotify, list_installed_apps, open_app_by_name
import subprocess
import webbrowser

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mira_ai_secret_key_2025'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables for voice recognition
recognizer = sr.Recognizer()
microphone = sr.Microphone()
speaker = win32com.client.Dispatch("SAPI.SpVoice")

# Set voice to Zira if available
for voice in speaker.GetVoices():
    if "zira" in voice.GetDescription().lower():
        speaker.Voice = voice
        break

# Active sessions for voice recognition
active_sessions = {}

class VoiceSession:
    def __init__(self, session_id):
        self.session_id = session_id
        self.is_listening = False
        self.continuous_listening = False
        self.response_queue = queue.Queue()
        
    def start_listening(self):
        self.is_listening = True
        threading.Thread(target=self.listen_thread, daemon=True).start()
        
    def stop_listening(self):
        self.is_listening = False
        
    def listen_thread(self):
        while self.is_listening:
            try:
                with microphone as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=1, phrase_time_limit=5)
                
                try:
                    query = recognizer.recognize_google(audio, language="en-in")
                    socketio.emit('voice_input', {'text': query}, room=self.session_id)
                    
                    if not self.continuous_listening:
                        self.is_listening = False
                        
                except sr.UnknownValueError:
                    continue
                except sr.RequestError as e:
                    socketio.emit('error', {'message': f"Speech recognition error: {e}"}, room=self.session_id)
                    break
                    
            except sr.WaitTimeoutError:
                continue
            except Exception as e:
                socketio.emit('error', {'message': f"Microphone error: {e}"}, room=self.session_id)
                break

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/chat')
def chat():
    """Chat interface page"""
    return render_template('chat.html')

@app.route('/controls')
def controls():
    """Control panel page"""
    return render_template('controls.html')

@app.route('/api/weather/<city>')
def api_weather(city):
    """API endpoint for weather data"""
    try:
        result = get_weather(city)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint for web search"""
    try:
        query = request.json.get('query')
        result = search_web(query)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/spotify/play', methods=['POST'])
def api_spotify_play():
    """API endpoint for playing Spotify songs"""
    try:
        song = request.json.get('song')
        result = play_on_spotify(song)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/spotify/control', methods=['POST'])
def api_spotify_control():
    """API endpoint for Spotify controls"""
    try:
        action = request.json.get('action')
        result = control_spotify(action)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/apps/list')
def api_apps_list():
    """API endpoint for listing apps"""
    try:
        result = list_installed_apps()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/apps/open', methods=['POST'])
def api_apps_open():
    """API endpoint for opening apps"""
    try:
        app_name = request.json.get('app_name')
        result = open_app_by_name(app_name)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/quick-apps/open', methods=['POST'])
def api_quick_apps_open():
    """API endpoint for opening quick apps"""
    try:
        app_name = request.json.get('app_name')
        
        if app_name == "spotify":
            subprocess.Popen(["explorer.exe", "spotify:"])
            message = "Opening Spotify application..."
        elif app_name == "chrome":
            subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe"])
            message = "Opening Google Chrome..."
        elif app_name == "notepad":
            subprocess.Popen("notepad.exe")
            message = "Opening Notepad..."
        elif app_name == "calculator":
            subprocess.Popen("calc.exe")
            message = "Opening Calculator..."
        elif app_name == "camera":
            subprocess.Popen("start microsoft.windows.camera:", shell=True)
            message = "Opening Camera..."
        elif app_name == "whatsapp":
            subprocess.Popen(["explorer.exe", "shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App"])
            message = "Opening WhatsApp..."
        else:
            message = f"Unknown application: {app_name}"
        
        return jsonify({'success': True, 'data': message})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    """API endpoint for chat with MIRA AI"""
    try:
        message = request.json.get('message')
        response = ask_gpt(message)
        
        # Also speak the response
        speaker.Speak(response)
        
        return jsonify({
            'success': True, 
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# SocketIO Events
@socketio.on('connect')
def handle_connect():
    session_id = str(uuid.uuid4())
    session['session_id'] = session_id
    active_sessions[session_id] = VoiceSession(session_id)
    emit('connected', {'session_id': session_id})

@socketio.on('disconnect')
def handle_disconnect():
    session_id = session.get('session_id')
    if session_id in active_sessions:
        active_sessions[session_id].stop_listening()
        del active_sessions[session_id]

@socketio.on('start_listening')
def handle_start_listening():
    session_id = session.get('session_id')
    if session_id in active_sessions:
        active_sessions[session_id].start_listening()
        emit('listening_started', {'status': 'Listening for voice input...'})

@socketio.on('stop_listening')
def handle_stop_listening():
    session_id = session.get('session_id')
    if session_id in active_sessions:
        active_sessions[session_id].stop_listening()
        emit('listening_stopped', {'status': 'Voice recognition stopped'})

@socketio.on('toggle_continuous')
def handle_toggle_continuous(data):
    session_id = session.get('session_id')
    if session_id in active_sessions:
        active_sessions[session_id].continuous_listening = data['enabled']
        emit('continuous_toggled', {'enabled': data['enabled']})

@socketio.on('process_voice_input')
def handle_process_voice_input(data):
    """Process voice input and return AI response"""
    try:
        query = data['text']
        response = ask_gpt(query)
        
        # Speak the response
        speaker.Speak(response)
        
        emit('ai_response', {
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        emit('error', {'message': f"Error processing input: {e}"})

if __name__ == '__main__':
    print("🤖 Starting MIRA AI Web Platform...")
    print("🌐 Access your voice assistant at: http://localhost:5000")
    print("=" * 50)
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
