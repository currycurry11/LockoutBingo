"""Telegram application and handlers."""

from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

from .config import GAME_NAME, JUDGE_TEAM_BY_TELEGRAM_ID, TEAM_CODES, TEAM_NAMES
from .game import LockoutBingoService
from .repository import GameStateRepository
from .ui import BoardRenderer
from .web import start_web_server

LOGGER = logging.getLogger(__name__)


class LockoutBingoBot:
    def __init__(self, application: Application, service: LockoutBingoService, renderer: BoardRenderer):
        self.application = application
        self.service = service
        self.renderer = renderer
        self.web_runner = None

    @classmethod
    def build(cls) -> "LockoutBingoBot":
        load_dotenv()
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is missing. Copy .env.example to .env and set it.")
        root = Path(__file__).resolve().parent.parent
        repository = GameStateRepository(root / "data", TEAM_NAMES)
        service = LockoutBingoService(repository)
        renderer = BoardRenderer(service)
        application = ApplicationBuilder().token(token).build()
        bot = cls(application, service, renderer)
        bot._register_handlers()
        return bot

    def _register_handlers(self) -> None:
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("board", self.board))
        self.application.add_handler(CommandHandler("progress", self.progress))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CallbackQueryHandler(self.callback))

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user_id = update.effective_user.id
        judge_team = JUDGE_TEAM_BY_TELEGRAM_ID.get(user_id)
        registered_team = self.service.team_for_user(user_id)
        if judge_team:
            self.service.register_user(user_id, judge_team)
            await self._send_board(update, judge_team, judge=True, intro=f"You are the judge for <b>{judge_team}</b> team.")
            return
        if registered_team:
            await self._send_board(update, registered_team, judge=False, intro=f"You are viewing the <b>{registered_team}</b> team board.")
            return
        keyboard = [[InlineKeyboardButton(team, callback_data=f"join:{team}")] for team in TEAM_NAMES]
        if os.getenv("MINI_APP_URL"):
            keyboard.insert(0, [InlineKeyboardButton("Open Mini App", web_app=WebAppInfo(os.environ["MINI_APP_URL"]))])
        await update.effective_message.reply_text(
            f"Welcome to <b>{GAME_NAME}</b>!\n\nChoose your team to view the board.",
            parse_mode=ParseMode.HTML,
            reply_markup=InlineKeyboardMarkup(keyboard),
        )

    async def board(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        team = self._team_for_update(update)
        if not team:
            await update.effective_message.reply_text("Please use /start and choose your team first.")
            return
        await self._send_board(update, team, judge=self._is_judge(update.effective_user.id))

    async def progress(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        team = self._team_for_update(update)
        if not team:
            await update.effective_message.reply_text("Please use /start and choose your team first.")
            return
        score, completed, lines = self.service.render_team_progress(team)
        message = [f"<b>{team} team progress</b>", f"Completed tasks: {', '.join(f'{n:02d}' for n in completed) or 'None'}"]
        if self._is_judge(update.effective_user.id):
            message.insert(1, f"Current score: <b>{score}</b>")
        else:
            message.insert(1, "Score: hidden during the game")
        message.append(f"Bingo lines: {', '.join(lines) or 'None'}")
        await update.effective_message.reply_text("\n".join(message), parse_mode=ParseMode.HTML)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await update.effective_message.reply_text(
            "<b>How to use the bot</b>\n\n"
            "/start — choose a team and open the board\n"
            "/board — show the board\n"
            "/progress — show your team’s progress\n"
            "/help — show this message\n\n"
            "Only judges can submit official task completions. Players can view the board and their team’s completed tasks.",
            parse_mode=ParseMode.HTML,
        )

    async def callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        query = update.callback_query
        await query.answer()
        user_id = update.effective_user.id
        data = query.data or ""
        if data.startswith("join:"):
            team = data.split(":", 1)[1]
            self.service.register_user(user_id, team)
            await query.edit_message_text(self.renderer.board_text(team), parse_mode=ParseMode.HTML, reply_markup=self.renderer.board_keyboard(False))
            return
        team = self._team_for_update(update)
        if not team:
            await query.edit_message_text("Please use /start and choose your team first.")
            return
        judge = self._is_judge(user_id)
        if data == "board":
            await query.edit_message_text(self.renderer.board_text(team), parse_mode=ParseMode.HTML, reply_markup=self.renderer.board_keyboard(judge))
        elif data == "progress":
            await self._show_progress_query(query, team, judge)
        elif data.startswith("task:"):
            task_number = int(data.split(":", 1)[1])
            if judge:
                keyboard = InlineKeyboardMarkup([
                    [InlineKeyboardButton("✅ Confirm completion", callback_data=f"confirm:{task_number}")],
                    [InlineKeyboardButton("⬅️ Back to board", callback_data="board")],
                ])
                await query.edit_message_text(
                    self.renderer.task_text(task_number, team, judge=True) + "\n\nConfirm only after the judge has verified the task.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=keyboard,
                )
            else:
                await query.edit_message_text(self.renderer.task_text(task_number, team), parse_mode=ParseMode.HTML, reply_markup=self.renderer.board_keyboard(False))
        elif data.startswith("confirm:"):
            if not judge:
                await query.answer("Only judges can submit completions.", show_alert=True)
                return
            task_number = int(data.split(":", 1)[1])
            result = self.service.submit_completion(team, task_number, user_id)
            await query.edit_message_text(
                self.renderer.board_text(team),
                parse_mode=ParseMode.HTML,
                reply_markup=self.renderer.board_keyboard(judge=True),
            )
            if not result.accepted:
                await query.answer(result.message, show_alert=True)
            elif result.new_bingo_lines:
                await query.answer(
                    "🎉 Bingo bonus: " + ", ".join(result.new_bingo_lines),
                    show_alert=True,
                )

    async def _show_progress_query(self, query, team: str, judge: bool) -> None:
        score, completed, lines = self.service.render_team_progress(team)
        message = [f"<b>{team} team progress</b>"]
        message.append(f"Current score: <b>{score}</b>" if judge else "Score: hidden during the game")
        message.append(f"Completed: {', '.join(f'{n:02d}' for n in completed) or 'None'}")
        message.append(f"Bingo lines: {', '.join(lines) or 'None'}")
        await query.edit_message_text("\n".join(message), parse_mode=ParseMode.HTML, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back to board", callback_data="board")]]))

    async def _send_board(self, update: Update, team: str, judge: bool, intro: str | None = None) -> None:
        text = (intro + "\n\n" if intro else "") + self.renderer.board_text(team)
        await update.effective_message.reply_text(text, parse_mode=ParseMode.HTML, reply_markup=self.renderer.board_keyboard(judge))

    def _team_for_update(self, update: Update) -> str | None:
        user = update.effective_user
        if not user:
            return None
        judge_team = JUDGE_TEAM_BY_TELEGRAM_ID.get(user.id)
        return judge_team or self.service.team_for_user(user.id)

    @staticmethod
    def _is_judge(user_id: int) -> bool:
        return user_id in JUDGE_TEAM_BY_TELEGRAM_ID


def run() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    bot = LockoutBingoBot.build()
    LOGGER.info("Starting Lockout Bingo bot")
    # Python 3.14 no longer creates a default event loop automatically.
    # python-telegram-bot's run_polling() expects one to exist on startup.
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())
    async def post_init(application: Application) -> None:
        mini_app_url = os.getenv("MINI_APP_URL")
        if mini_app_url:
            from telegram import MenuButtonWebApp
            await application.bot.set_chat_menu_button(menu_button=MenuButtonWebApp("Open board", WebAppInfo(mini_app_url)))
        bot.web_runner = await start_web_server(bot.service, os.environ["TELEGRAM_BOT_TOKEN"])
    bot.application.post_init = post_init
    bot.application.run_polling(allowed_updates=Update.ALL_TYPES)

