import telebot
from telebot import types

# Токен вашего бота (замените на свой)
TOKEN = 'YOUR_BOT_TOKEN'
bot = telebot.TeleBot(TOKEN)

# Список для хранения задач
tasks = []

# Счётчик для генерации ID задач
next_id = 1


class Task:
    """Класс, описывающий задачу."""

    def __init__(self, name):
        """Конструктор. id генерируется автоматически, статус — 'не выполнена'."""
        global next_id
        self.id = next_id
        next_id += 1
        self.name = name
        self.is_completed = False

    def complete(self):
        """Отмечает задачу как выполненную."""
        self.is_completed = True

    def __str__(self):
        """Красивый вывод задачи для пользователя."""
        status = "✅" if self.is_completed else "❌"
        return f"Задача №{self.id}: {self.name} {status}"


# ---------- Вспомогательные функции ----------

def get_task_by_id(task_id):
    """Возвращает задачу по id или None, если не найдена."""
    for task in tasks:
        if task.id == task_id:
            return task
    return None


def delete_task_by_id(task_id):
    """Удаляет задачу по id. Возвращает True, если удаление выполнено."""
    global tasks
    for i, task in enumerate(tasks):
        if task.id == task_id:
            del tasks[i]
            return True
    return False


def format_task_list():
    """Формирует красивое текстовое представление списка задач."""
    if not tasks:
        return "📭 Список задач пуст."

    result = "📋 Ваш список задач:\n"
    for task in tasks:
        result += f"\n{task}"
    return result


# ---------- Обработчики команд бота ----------

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Приветственное сообщение."""
    bot.reply_to(
        message,
        "👋 Привет! Я бот для управления списком задач.\n\n"
        "Доступные команды:\n"
        "/help - показать список команд\n"
        "/add <название> - добавить новую задачу\n"
        "/list - показать все задачи\n"
        "/delete <номер> - удалить задачу по номеру\n"
        "/complete <номер> - отметить задачу как выполненную"
    )


@bot.message_handler(commands=['help'])
def send_help(message):
    """Показывает список доступных команд."""
    bot.reply_to(
        message,
        "📌 Доступные команды:\n\n"
        "/start - приветственное сообщение\n"
        "/help - показать этот список\n"
        "/add <название> - добавить новую задачу\n"
        "/list - вывести список текущих задач\n"
        "/delete <номер> - удалить задачу по номеру\n"
        "/complete <номер> - отметить задачу как выполненную"
    )


@bot.message_handler(commands=['add'])
def add_task(message):
    """
    Добавляет новую задачу.
    Формат: /add Купить молоко
    """
    try:
        # Извлекаем текст команды: после '/add ' должно быть название
        task_name = message.text.split(' ', 1)[1].strip()
        if not task_name:
            raise IndexError
    except IndexError:
        bot.reply_to(message, "❌ Ошибка: неверный формат команды.\nИспользуйте: /add <название задачи>")
        return

    # Создаём и добавляем задачу
    new_task = Task(task_name)
    tasks.append(new_task)
    bot.reply_to(message, f"✅ Задача добавлена:\n{new_task}")


@bot.message_handler(commands=['list'])
def list_tasks(message):
    """Выводит список всех задач."""
    bot.reply_to(message, format_task_list())


@bot.message_handler(commands=['delete'])
def delete_task(message):
    """
    Удаляет задачу по номеру.
    Формат: /delete 3
    """
    try:
        task_id = int(message.text.split(' ', 1)[1].strip())
    except (IndexError, ValueError):
        bot.reply_to(message, "❌ Ошибка: неверный формат команды.\nИспользуйте: /delete <номер задачи>")
        return

    if delete_task_by_id(task_id):
        bot.reply_to(message, f"🗑 Задача №{task_id} удалена.")
    else:
        bot.reply_to(message, f"❌ Ошибка: задачи с номером {task_id} не существует.")


@bot.message_handler(commands=['complete'])
def complete_task(message):
    """
    Отмечает задачу как выполненную.
    Формат: /complete 2
    """
    try:
        task_id = int(message.text.split(' ', 1)[1].strip())
    except (IndexError, ValueError):
        bot.reply_to(message, "❌ Ошибка: неверный формат команды.\nИспользуйте: /complete <номер задачи>")
        return

    task = get_task_by_id(task_id)
    if task is None:
        bot.reply_to(message, f"❌ Ошибка: задачи с номером {task_id} не существует.")
        return

    if task.is_completed:
        bot.reply_to(message, f"⚠ Задача №{task_id} уже была выполнена ранее.")
    else:
        task.complete()
        bot.reply_to(message, f"🎉 Задача №{task_id} отмечена как выполненная!\n{task}")


@bot.message_handler(func=lambda message: True)
def handle_unknown(message):
    """Обработка любых других сообщений (не команд)."""
    bot.reply_to(message, "🤔 Неизвестная команда.\nВведите /help для списка доступных команд.")


# ---------- Запуск бота ----------
if __name__ == '__main__':
    print("Бот запущен...")
    bot.polling(none_stop=True)