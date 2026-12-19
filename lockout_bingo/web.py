"""HTTP API and static frontend for the Telegram Mini App."""
from __future__ import annotations

import hashlib, hmac, json, os
from pathlib import Path
from urllib.parse import parse_qsl
from aiohttp import web
from .config import BOARD_LAYOUT, JUDGE_TEAM_BY_TELEGRAM_ID, TEAM_NAMES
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
        if not identity: return web.json_response({"message":"Open this page from Telegram.","team_required":False}, status=401)
        if identity[1] not in TEAM_NAMES: return web.json_response({"message":"Choose your team to open the board.","team_required":True,"teams":TEAM_NAMES}, status=401)
        _, team, judge = identity; state = service.repository.load(); team_state = state.teams[team]
        tasks = [{"number":t.number,"name":t.name,"instructions":t.instructions,"location":t.location,"judge_details":t.judge_details if judge else "","timer_mode":t.timer_mode if judge else None,"timer_seconds":t.timer_seconds if judge else None,"timer_increment":t.timer_increment if judge else None} for t in service.tasks.values()]
        return web.json_response({"team":team,"judge":judge,"score":team_state.score,"completed_tasks":team_state.completed_tasks,"bingo_lines":team_state.bingo_lines_awarded,"completions":state.completions,"tasks":tasks,"board_layout":BOARD_LAYOUT})
    async def choose_team(request: web.Request) -> web.Response:
        identity = auth(request)
        if not identity: return web.json_response({"message":"Open this page from Telegram."}, status=401)
        user_id, current_team, judge = identity
        if judge: return web.json_response({"message":"Judge teams are configured by the bot administrator."}, status=403)
        try: payload = await request.json()
        except (json.JSONDecodeError, ValueError): return web.json_response({"message":"Invalid team selection."}, status=400)
        team = payload.get("team") if isinstance(payload, dict) else None
        if team not in TEAM_NAMES: return web.json_response({"message":"Choose one of the configured teams."}, status=400)
        service.register_user(user_id, team)
        return web.json_response({"team":team})
    async def complete(request: web.Request) -> web.Response:
        identity = auth(request)
        if not identity or not identity[2]: return web.json_response({"message":"Only judges can confirm task completions."}, status=403)
        result = service.submit_completion(identity[1], int(request.match_info["task_number"]), identity[0])
        return web.json_response({"message":result.message,"accepted":result.accepted}, status=200 if result.accepted else 409)
    app = web.Application(); app.router.add_get("/api/board", board); app.router.add_post("/api/team", choose_team); app.router.add_post("/api/complete/{task_number}", complete)
    app.router.add_get("/", lambda request: web.FileResponse(root / "index.html")); app.router.add_static("/static", root)
    return app

async def start_web_server(service: LockoutBingoService, bot_token: str):
    runner = web.AppRunner(create_web_app(service, bot_token)); await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", "8080"))).start(); return runner
