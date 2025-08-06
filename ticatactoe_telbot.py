import nest_asyncio
nest_asyncio.apply()

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

games = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    games[chat_id] = {
        'board': [' '] * 9,
        'current_player': 'X',
        'game_over': False
    }
    await update.message.reply_text("به بازی دوز خوش آمدید! شما X هستید. خانه‌ای که می‌خواهید انتخاب کنید را لمس کنید.")
    await show_board(update, context)

async def show_board(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    game = games.get(chat_id)
    if not game:
        return

    keyboard = []
    for i in range(3):
        row = []
        for j in range(3):
            idx = i * 3 + j
            cell = game['board'][idx]
            if cell == 'X':
                text = '❌'
            elif cell == 'O':
                text = '⭕️'
            else:
                text = '▫️'
            row.append(InlineKeyboardButton(text, callback_data=str(idx)))
        keyboard.append(row)

    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.edit_message_text(text="صفحه بازی:", reply_markup=reply_markup)
    else:
        await update.message.reply_text("صفحه بازی:", reply_markup=reply_markup)

def check_winner(board):
    lines = [
        (0,1,2), (3,4,5), (6,7,8),
        (0,3,6), (1,4,7), (2,5,8),
        (0,4,8), (2,4,6)
    ]
    for a,b,c in lines:
        if board[a] == board[b] == board[c] != ' ':
            return board[a]
    if ' ' not in board:
        return 'Draw'
    return None

async def make_move(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    game = games.get(chat_id)
    if not game or game['game_over']:
        await update.callback_query.answer("ابتدا /start را بزنید.")
        return

    idx = int(update.callback_query.data)
    board = game['board']

    if board[idx] != ' ':
        await update.callback_query.answer("این خانه قبلا انتخاب شده!")
        return

    board[idx] = game['current_player']

    winner = check_winner(board)
    if winner:
        game['game_over'] = True
        if winner == 'Draw':
            await update.callback_query.edit_message_text("بازی مساوی شد!")
        else:
            await update.callback_query.edit_message_text(f"بازیکن {winner} برنده شد!")
        return

    game['current_player'] = 'O' if game['current_player'] == 'X' else 'X'

    await show_board(update, context)

async def main():
    app = ApplicationBuilder().token("8306366427:AAGIj5hTaq-BlV1eO4PQcTpL-mnO1NABWyQ").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(make_move))

    print("ربات شروع به کار کرد...")
    await app.run_polling()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())