# -*- coding: utf-8 -*-
"""
Serveur AgentTube Studio - Backend Multi-Agents avec Authentification & Credits (Payload JWT)
Port: 8081
"""
import http.server
import socketserver
import os
import sys
import json
import urllib.request
import urllib.parse
import itertools

sys.stdout.reconfigure(encoding='utf-8')

PORT = 8081
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIRECTORY)

from auth_engine import AuthEngine, handle_auth_routes, get_authenticated_user

auth_engine = AuthEngine(os.path.join(DIRECTORY, "accounts.db"))

GEMINI_KEYS = [
    "AQ.Ab8RN6KlJXPmg_2BfCfDwFyfOxIcp_gomojdrtMm3o44GK27_g",
    "AQ.Ab8RN6LGHulf17zwOVx7FATaQI6uH3KaAUFc2SiVZIKoQ8u37w"
]
KEY_CYCLE = itertools.cycle(GEMINI_KEYS)

def call_gemini_json(prompt):
    models = ['gemini-3.5-flash-lite', 'gemini-flash-lite-latest', 'gemini-3.1-flash-lite']
    for _ in range(len(GEMINI_KEYS)):
        api_key = next(KEY_CYCLE)
        for model in models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "response_mime_type": "application/json",
                    "temperature": 0.3
                }
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json', 'x-goog-api-key': api_key}
            )
            try:
                with urllib.request.urlopen(req, timeout=9) as resp:
                    data = json.loads(resp.read().decode('utf-8'))
                    text = data['candidates'][0]['content']['parts'][0]['text'].strip()
                    if text:
                        return json.loads(text)
            except Exception:
                continue
    return None

class AgentTubeHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "service": "AgentTube_Studio", "port": PORT, "auth": "enabled"}).encode("utf-8"))
            return
        
        if parsed.path == "/api/auth/me":
            ok, user_payload = get_authenticated_user(self, auth_engine)
            if not ok:
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"success": False, "error": user_payload}).encode("utf-8"))
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "user": user_payload}).encode("utf-8"))
            return

        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8') if content_length > 0 else "{}"
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        # 1. Routes Auth
        if handle_auth_routes(self, parsed, data, auth_engine):
            return

        # 2. Generation IA YouTube Shorts
        if parsed.path == '/api/generate':
            auth_header = self.headers.get("Authorization", "")
            user_info = None
            if "Bearer " in auth_header:
                ok, user_payload = get_authenticated_user(self, auth_engine)
                if ok:
                    user_info = user_payload
                    auth_engine.deduct_credits(user_payload["sub"], amount=1)

            topic = data.get('topic', "Pourquoi l'IA va tout changer en 2026")
            format_type = data.get('format', 'short')
            tone = data.get('tone', 'hypnotic')

            prompt = (
                f"Tu es l'equipe de production d'AgentTube (Scenariste, Specialiste CTR, Designer et Monteur SFX).\n"
                f"Sujet : {topic}\nFormat : {format_type}\nTonalite : {tone}\n"
                f"Genere un pack YouTube/Shorts complet au format JSON strict avec ce schema :\n"
                f"{{\n"
                f'  "hook": "Accroche choc des 3 premieres secondes",\n'
                f'  "script": "Script decoupe avec reperes de temps",\n'
                f'  "titles": [{{"title": "Titre 1", "ctr": "12.4% CTR"}}],\n'
                f'  "thumbnail_prompt": "Prompt Midjourney v6 photorealiste",\n'
                f'  "sfx": [{{"t": "00:01", "sfx": "Nom", "action": "Zoom"}}\n'
                f"}}"
            )

            result = call_gemini_json(prompt)
            if not result:
                result = {
                    "hook": f"Attention : 99% des gens font une erreur fatale avec {topic[:35]} en 2026.",
                    "script": f"[00:00 - 00:03] ACCROCHE HYPNOTIQUE\n\"{topic}...\"\n\n[00:03 - 00:20] BOUCLE OUVERTE 1 : L'ERREUR D'ANALYSE\nPourquoi tout le monde se trompe.\n\n[00:20 - 00:45] BOUCLE OUVERTE 2 : LE SYSTEME CONCRET\nLa methode en 3 etapes.\n\n[00:45 - 01:00] APPEL A L'ACTION",
                    "titles": [
                        {"title": f"Pourquoi {topic} en 2026", "ctr": "12.8% CTR"},
                        {"title": f"Arretez tout : La verite sur {topic}", "ctr": "11.6% CTR"}
                    ],
                    "thumbnail_prompt": f"Close-up intense expressive face reacting in awe, studio lighting for {topic[:25]}",
                    "sfx": [{"t": "00:01", "sfx": "Bass Sub-Drop Whoosh", "action": "Zoom instantane 1.2x"}]
                }

            result["user_authenticated"] = user_info is not None
            result["user_tier"] = user_info["tier"] if user_info else "guest"

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()

class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

if __name__ == '__main__':
    with ThreadedServer(("", PORT), AgentTubeHandler) as httpd:
        print(f"AgentTube Studio avec Auth demarre sur http://localhost:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            httpd.server_close()
