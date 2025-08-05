from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext, CallbackQueryHandler
import json
import os

AUTHORIZED_USERNAME = ""  # Укажите свой юзернейм без @ для назначения администратора, админимстратор сможет создавать квиз
DATA_FILE = 'quizzes.json'
def is_authorized(update: Update) -> bool:
    """Проверяет, авторизован ли пользователь."""
    username = update.effective_user.username
    return username == AUTHORIZED_USERNAME

def load_quizzes():
    """Загружает квизы из файла."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('quizzes', [])
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    return []

def save_quizzes(quizzes):
    """Сохраняет квизы в файл."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump({"quizzes": quizzes}, f, ensure_ascii=False, indent=4)
def start(update: Update, context: CallbackContext):
    """Отправляет приветственное сообщение и кнопку для создания квиза."""
    if is_authorized(update):
        keyboard = [[InlineKeyboardButton("Создать новый квиз", callback_data='add_quiz')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        update.message.reply_text(
            "Добро пожаловать в Квиз-Бот!\nНажмите кнопку ниже или используйте /addquiz для создания нового квиза.",
            reply_markup=reply_markup
        )
    else:
        update.message.reply_text("Привет! Я Квиз-Бот 🤖. Чтобы пройти квизы, используйте приложение.")

def add_quiz_command(update: Update, context: CallbackContext):
    """Начинает процесс создания нового квиза."""
    if not is_authorized(update):
        update.message.reply_text("Привет! Я Квиз-Бот 🤖. Чтобы пройти квизы, используйте приложение.")
        return
    
    context.user_data['quiz'] = {}
    update.message.reply_text("Пожалуйста, отправьте название квиза.")

def clear_quizzes_command(update: Update, context: CallbackContext):
    """Удаляет все квизы из файла (команда администратора)."""
    if not is_authorized(update):
        update.message.reply_text("У вас нет прав на выполнение этой команды.")
        return
    
    save_quizzes([])
    update.message.reply_text("Все квизы были успешно удалены.")
def handle_text(update: Update, context: CallbackContext):
    """Обрабатывает текстовые сообщения для создания квиза."""
    if not is_authorized(update):
        return

    if 'quiz' not in context.user_data:
        update.message.reply_text("Пожалуйста, начните создание квиза с помощью команды /addquiz.")
        return

    quiz = context.user_data['quiz']
    current_question = quiz['questions'][-1] if 'questions' in quiz and quiz['questions'] else None
    if 'title' not in quiz:
        quiz['title'] = update.message.text
        keyboard = [[InlineKeyboardButton("Изменить название", callback_data='edit_title')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        update.message.reply_text(
            f'Ваше название: "{quiz["title"]}". Теперь отправьте ссылку на фотографию для квиза (или "-" если без фото).',
            reply_markup=reply_markup
        )
    elif 'quiz_image' not in quiz:
        photo_url = update.message.text.strip()
        quiz['quiz_image'] = photo_url if photo_url != '-' else ''
        keyboard = [[InlineKeyboardButton("Изменить фото квиза", callback_data='edit_quiz_image')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if quiz['quiz_image']:
            try:
                update.message.reply_photo(quiz['quiz_image'], caption="Ваша фотография для квиза.", reply_markup=reply_markup)
            except Exception:
                quiz['quiz_image'] = ''
                update.message.reply_text("Ошибка: не удалось загрузить фотографию по ссылке. Проверьте ссылку и попробуйте ещё раз.", reply_markup=reply_markup)
                return
        else:
            update.message.reply_text("Фото для квиза не добавлено.", reply_markup=reply_markup)
        
        update.message.reply_text("Теперь напишите первый вопрос.")
    elif current_question is None or 'question' not in current_question:
        if 'questions' not in quiz:
            quiz['questions'] = []
        quiz['questions'].append({'question': update.message.text, 'image': '', 'answers': []})
        keyboard = [[InlineKeyboardButton("Исправить вопрос", callback_data='edit_question')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        update.message.reply_text(
            f'Ваш вопрос: "{quiz["questions"][-1]["question"]}". Теперь отправьте ссылку на фотографию к вопросу (или "-" если без фото).',
            reply_markup=reply_markup
        )
    elif 'image' not in current_question or current_question['image'] is None:
        photo_url = update.message.text.strip()
        current_question['image'] = photo_url if photo_url != '-' else ''
        keyboard = [[InlineKeyboardButton("Изменить фотографию", callback_data='edit_image')]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        if current_question['image']:
            try:
                update.message.reply_photo(current_question['image'], caption="Ваша фотография для вопроса.", reply_markup=reply_markup)
            except Exception:
                current_question['image'] = ''
                update.message.reply_text("Ошибка: не удалось загрузить фотографию по ссылке. Проверьте ссылку и попробуйте ещё раз.", reply_markup=reply_markup)
                return
        else:
            update.message.reply_text("Фото не добавлено.", reply_markup=reply_markup)
        
        update.message.reply_text("Теперь отправьте 4 варианта ответов через запятую.")
    elif not current_question['answers']:
        current_question['answers'] = [ans.strip() for ans in update.message.text.split(',')]
        answers = current_question['answers']
        keyboard = [
            [InlineKeyboardButton(ans, callback_data=f'set_correct_{i}') for i, ans in enumerate(answers)],
            [InlineKeyboardButton("Изменить ответы", callback_data='edit_answers')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        update.message.reply_text("Выберите правильный вариант ответа:", reply_markup=reply_markup)
def add_quiz_callback(update: Update, context: CallbackContext):
    """Начинает новый квиз по нажатию кнопки."""
    update.callback_query.answer()
    context.user_data['quiz'] = {}
    update.callback_query.edit_message_text("Пожалуйста, отправьте название квиза.")

def edit_title_callback(update: Update, context: CallbackContext):
    """Позволяет изменить название квиза."""
    update.callback_query.answer()
    update.callback_query.edit_message_text("Введите новое название квиза:")
    context.user_data['quiz'].pop('title', None)

def edit_quiz_image_callback(update: Update, context: CallbackContext):
    """Позволяет изменить главное фото квиза."""
    update.callback_query.answer()
    update.callback_query.edit_message_text("Отправьте новую ссылку на фотографию для квиза (или '-' если без фото):")
    context.user_data['quiz'].pop('quiz_image', None)

def edit_question_callback(update: Update, context: CallbackContext):
    """Позволяет изменить текст последнего вопроса."""
    update.callback_query.answer()
    update.callback_query.edit_message_text("Введите новый вопрос:")
    if 'questions' in context.user_data['quiz'] and context.user_data['quiz']['questions']:
        context.user_data['quiz']['questions'][-1].pop('question', None)

def edit_image_callback(update: Update, context: CallbackContext):
    """Позволяет изменить изображение для последнего вопроса."""
    update.callback_query.answer()
    update.callback_query.edit_message_text("Отправьте новую ссылку на фотографию (или '-' если без фото):")
    if 'questions' in context.user_data['quiz'] and context.user_data['quiz']['questions']:
        context.user_data['quiz']['questions'][-1]['image'] = None

def edit_answers_callback(update: Update, context: CallbackContext):
    """Позволяет изменить варианты ответов для последнего вопроса."""
    update.callback_query.answer()
    update.callback_query.edit_message_text("Введите новые 4 варианта ответов через запятую:")
    if 'questions' in context.user_data['quiz'] and context.user_data['quiz']['questions']:
        context.user_data['quiz']['questions'][-1]['answers'] = []
        context.user_data['quiz']['questions'][-1].pop('correct', None)

def set_correct_callback(update: Update, context: CallbackContext):
    """Устанавливает правильный вариант ответа."""
    query = update.callback_query
    query.answer()
    quiz = context.user_data['quiz']
    last_q = quiz['questions'][-1]
    idx = int(query.data.replace('set_correct_', ''))
    last_q['correct'] = idx
    
    keyboard = [
        [InlineKeyboardButton("Добавить вопрос", callback_data='add_question')],
        [InlineKeyboardButton("Закончить квиз", callback_data='finish_quiz')]
    ]
    correct = last_q['answers'][idx]
    query.edit_message_text(
        f'Правильный вариант ответа: "{correct}"',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def add_question_callback(update: Update, context: CallbackContext):
    """Позволяет добавить новый вопрос."""
    update.callback_query.answer()
    context.user_data['quiz']['questions'].append({})
    update.callback_query.edit_message_text("Напишите новый вопрос:")

def finish_quiz_callback(update: Update, context: CallbackContext):
    """Завершает создание квиза и сохраняет его в файл."""
    update.callback_query.answer()
    if 'quiz' in context.user_data and context.user_data['quiz'].get('questions'):
        quizzes = load_quizzes()
        quizzes.append(context.user_data['quiz'])
        save_quizzes(quizzes)
        update.callback_query.edit_message_text("Квиз успешно сохранён!")
        del context.user_data['quiz']
    else:
        update.callback_query.edit_message_text("Квиз не может быть сохранён, так как он пустой.")
def main():
    """Запускает бота."""
    updater = Updater("")                           # ТОКЕН БОТА 

    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("addquiz", add_quiz_command))
    dp.add_handler(CommandHandler("clear", clear_quizzes_command))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_text))
    dp.add_handler(CallbackQueryHandler(add_quiz_callback, pattern='^add_quiz$'))
    dp.add_handler(CallbackQueryHandler(edit_title_callback, pattern='^edit_title$'))
    dp.add_handler(CallbackQueryHandler(edit_quiz_image_callback, pattern='^edit_quiz_image$'))
    dp.add_handler(CallbackQueryHandler(edit_question_callback, pattern='^edit_question$'))
    dp.add_handler(CallbackQueryHandler(edit_image_callback, pattern='^edit_image$'))
    dp.add_handler(CallbackQueryHandler(edit_answers_callback, pattern='^edit_answers$'))
    dp.add_handler(CallbackQueryHandler(set_correct_callback, pattern=r'^set_correct_\d+$'))
    dp.add_handler(CallbackQueryHandler(add_question_callback, pattern='^add_question$'))
    dp.add_handler(CallbackQueryHandler(finish_quiz_callback, pattern='^finish_quiz$'))
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()