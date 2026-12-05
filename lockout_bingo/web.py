"""HTTP API and static frontend for the Telegram Mini App."""
from __future__ import annotations

import hashlib, hmac, json, os
from pathlib import Path
from urllib.parse import parse_qsl
from aiohttp import web
from .config import JUDGE_TEAM_BY_TELEGRAM_ID, TEAM_NAMES
from .game import LockoutBingoService

def _telegram_user_id(init_data: str, bot_token: str) -> int | None:
    if not init_data or not bot_token: return None
    fields = dict(parse_qsl(init_data, keep_blank_values=True)); received = fields.pop("hash", "")
    check_string = "\n".join(f"{key}={fields[key]}" for key in sorted(fields))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(received, expected): return None
    try: return int(json.loads(fields.get("user", "{}"))["id"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError): return None

def create_web_app(service: LockoutBingoService, bot_token: str) -> web.Application:
    root = Path(__file__).resolve().parent.parent / "web"
    def auth(request: web.Request):
        user_id = _telegram_user_id(request.headers.get("X-Telegram-Init-Data", ""), bot_token)
        if user_id is None: return None
        team = JUDGE_TEAM_BY_TELEGRAM_ID.get(user_id) or service.team_for_user(user_id)
        return user_id, team, user_id in JUDGE_TEAM_BY_TELEGRAM_ID
    async def board(request: web.Request) -> web.Response:
        identity = auth(request)
        if not identity or identity[1] not in TEAM_NAMES: return web.json_response({"message":"Open the bot and choose a team first."}, status=401)
        _, team, judge = identity; state = service.repository.load(); team_state = state.teams[team]
        tasks = [{"number":t.number,"name":t.name,"instructions":t.instructions} for t in service.tasks.values()]
        return web.json_response({"team":team,"judge":judge,"score":team_state.score,"completed_tasks":team_state.completed_tasks,"bingo_lines":team_state.bingo_lines_awarded,"completions":state.completions,"tasks":tasks})
    async def complete(request: web.Request) -> web.Response:
        identity = auth(request)
        if not identity or not identity[2]: return web.json_response({"message":"Only judges can confirm task completions."}, status=403)
        result = service.submit_completion(identity[1], int(request.match_info["task_number"]), identity[0])
        return web.json_response({"message":result.message,"accepted":result.accepted}, status=200 if result.accepted else 409)
    app = web.Application(); app.router.add_get("/api/board", board); app.router.add_post("/api/complete/{task_number}", complete)
    app.router.add_get("/", lambda request: web.FileResponse(root / "index.html")); app.router.add_static("/static", root)
    return app

async def start_web_server(service: LockoutBingoService, bot_token: str):
    runner = web.AppRunner(create_web_app(service, bot_token)); await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", "8080"))).start(); return runner
