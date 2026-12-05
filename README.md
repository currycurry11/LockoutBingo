# Lockout Bingo Bot

An OOP-based Telegram bot for the Lockout Bingo youth-camp game.

## Current features

- Shared 5x5 task board with inline buttons.
- Read-only player view.
- Judge-only task completion submission.
- First-place and second-place scoring.
- Hidden scores for players.
- Automatic bingo-line detection and bonus awarding.
- Human-readable live files in `data/`.
- No admin role: game setup is configured in code, and the bot can be stopped directly to stop new submissions.

## Setup

1. Install Python 3.11 or newer.
2. Create a virtual environment and install dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add the Telegram bot token.
4. Edit `lockout_bingo/config.py`:
   - Replace the example judge Telegram IDs.
   - Replace the example task names and instructions.
   - Adjust the scoring constants if needed.
5. Start the bot:

   ```powershell
   py -m lockout_bingo
   ```

## Telegram Mini App

The repository includes a responsive Mini App in `web/`. It shows the live 5x5 board, task details, team progress, and a judge-only completion button. The API validates Telegram `initData` before returning game state or accepting a completion.

To enable it, deploy this project behind a public HTTPS URL, then add the URL to `.env`:

```text
MINI_APP_URL=https://your-public-https-host.example.com
PORT=8080
```

The bot adds an `Open Mini App` button to `/start` and sets the chat menu button automatically. HTTPS is required by Telegram for Mini Apps. Ordinary players should choose their team with `/start` first; judges are assigned from `JUDGE_TEAM_BY_TELEGRAM_ID`.

## Finding Telegram user IDs

Temporarily use a Telegram user-ID bot, or add a small diagnostic command while testing. Judge IDs are deliberately configured manually so ordinary players cannot grant themselves write access.

## Telegram usage

- `/start` — open the board and choose a team.
- `/board` — show the shared board.
- `/progress` — show your team’s completed tasks and bingo lines.
- `/help` — show the rules.

After a judge selects their team, the judge view includes `Submit completed task`.

## Live files

The bot creates these files automatically:

- `data/game_state.json` — full game state and event history.
- `data/scores.json` — compact score summary that is easy to inspect.

The state is loaded before each action and saved after each accepted completion. This makes the files useful as the live score record. Do not manually edit them during a submission; make edits between actions and keep a backup first.

## First-version limitations

- Task completion is judged manually by the team judge.
- There is no reservation system.
- The default rules award points to the first two valid submissions only.
- The game is stopped by stopping the bot process. The bot also supports a `GAME_ACTIVE` switch in `config.py` for a clean shutdown between runs.

