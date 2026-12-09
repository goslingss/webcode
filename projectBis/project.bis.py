import os
import json
import datetime
from flask import Flask, render_template_string, redirect, url_for, request, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'codequez_ultra_secret_key_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///codequez.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

QUESTIONS = [
    {
        'id': 1, 'mode': 'theory', 'category': 'Сети',
        'text': 'Какой HTTP-метод является идемпотентным и безопасным?',
        'options': [
            {'text': 'POST', 'is_correct': False},
            {'text': 'GET', 'is_correct': True},
            {'text': 'PUT', 'is_correct': False},
            {'text': 'DELETE', 'is_correct': False}
        ]
    },
    {
        'id': 2, 'mode': 'theory', 'category': 'Базы данных',
        'text': 'Какой тип JOIN вернёт только те строки, для которых есть совпадения в обеих таблицах?',
        'options': [
            {'text': 'LEFT JOIN', 'is_correct': False},
            {'text': 'RIGHT JOIN', 'is_correct': False},
            {'text': 'INNER JOIN', 'is_correct': True},
            {'text': 'FULL OUTER JOIN', 'is_correct': False}
        ]
    },
    {
        'id': 3, 'mode': 'theory', 'category': 'Git',
        'text': 'Какая команда Git создаёт новую ветку и сразу переключается на неё?',
        'options': [
            {'text': 'git branch new', 'is_correct': False},
            {'text': 'git checkout -b new', 'is_correct': True},
            {'text': 'git merge new', 'is_correct': False},
            {'text': 'git switch --only new', 'is_correct': False}
        ]
    },
    {
        'id': 4, 'mode': 'theory', 'category': 'ООП',
        'text': 'Какой принцип ООП означает скрытие внутренней реализации и предоставление только публичного интерфейса?',
        'options': [
            {'text': 'Наследование', 'is_correct': False},
            {'text': 'Полиморфизм', 'is_correct': False},
            {'text': 'Инкапсуляция', 'is_correct': True},
            {'text': 'Абстракция', 'is_correct': False}
        ]
    },
    {
        'id': 5, 'mode': 'theory', 'category': 'Алгоритмы',
        'text': 'Какова временная сложность бинарного поиска в отсортированном массиве?',
        'options': [
            {'text': 'O(n)', 'is_correct': False},
            {'text': 'O(log n)', 'is_correct': True},
            {'text': 'O(n log n)', 'is_correct': False},
            {'text': 'O(1)', 'is_correct': False}
        ]
    },

    {
        'id': 6, 'mode': 'bugs', 'category': 'Ошибки в циклах',
        'text': 'Найди ошибку в коде:',
        'code': 'arr = [1, 2, 3]\nfor i in range(len(arr) + 1):\n    print(arr[i])',
        'options': [
            {'text': 'Ошибка типизации', 'is_correct': False},
            {'text': 'Выход за пределы массива (IndexError)', 'is_correct': True},
            {'text': 'Синтаксическая ошибка', 'is_correct': False},
            {'text': 'Бесконечный цикл', 'is_correct': False}
        ]
    },
    {
        'id': 7, 'mode': 'bugs', 'category': 'Null Pointer',
        'text': 'Что произойдёт при выполнении этого кода, если `get_user` вернёт `None`?',
        'code': 'user = get_user(123)\nprint(user.profile.name.upper())',
        'options': [
            {'text': 'Всё отработает нормально', 'is_correct': False},
            {'text': 'AttributeError / TypeError (обращение к атрибуту None)', 'is_correct': True},
            {'text': 'Вернётся пустая строка', 'is_correct': False},
            {'text': 'SyntaxError', 'is_correct': False}
        ]
    },
    {
        'id': 8, 'mode': 'bugs', 'category': 'Логические операторы',
        'text': 'В чём баг в условии?',
        'code': 'age = 25\nif age >= 18 or age <= 65:\n    print("Трудоспособный")',
        'options': [
            {'text': 'Нужно использовать `and` вместо `or`', 'is_correct': True},
            {'text': 'Код работает корректно', 'is_correct': False},
            {'text': 'Не хватает блока `else`', 'is_correct': False},
            {'text': 'Неправильные операторы сравнения', 'is_correct': False}
        ]
    },
    {
        'id': 9, 'mode': 'bugs', 'category': 'Синтаксис',
        'text': 'Что не так с этим кодом?',
        'code': 'def calculate_total(items)\n    total = 0\n    for item in items:\n        total += item\n    return total',
        'options': [
            {'text': 'Отсутствует двоеточие после определения функции', 'is_correct': True},
            {'text': 'Неправильный отступ', 'is_correct': False},
            {'text': 'Не инициализирована переменная total', 'is_correct': False},
            {'text': 'Нет return в нужном месте', 'is_correct': False}
        ]
    },
    {
        'id': 10, 'mode': 'bugs', 'category': 'Утечки памяти',
        'text': 'Какая проблема в этом JS-коде?',
        'code': 'setInterval(() => {\n    fetchData().then(data => updateUI(data));\n}, 1000);\n// Компонент размонтирован, но интервал не очищен',
        'options': [
            {'text': 'Слишком частый интервал', 'is_correct': False},
            {'text': 'Утечка памяти: таймер продолжает работать после удаления компонента', 'is_correct': True},
            {'text': 'fetchData не существует', 'is_correct': False},
            {'text': 'Нет обработки ошибок', 'is_correct': False}
        ]
    }
]


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    results = db.relationship('TestResult', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class TestResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    mode = db.Column(db.String(20))  # 'theory' или 'bugs'
    score_data = db.Column(db.Text)  # JSON: {"Категория": {"correct": 1, "errors": 0}, ...}
    date = db.Column(db.DateTime, default=datetime.datetime.now)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


BASE_LAYOUT = """
<!DOCTYPE html>
<html lang="ru" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title or 'Codequez' }}</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            /* Темная тема (по умолчанию) */
            --bg-primary: #0a0e17;
            --bg-secondary: #111827;
            --bg-card: rgba(17, 24, 39, 0.7);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent-primary: #8b5cf6;
            --accent-secondary: #ec4899;
            --success: #10b981;
            --danger: #ef4444;
            --warning: #f59e0b;
            --border-color: rgba(255, 255, 255, 0.08);
            --shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
            --glow: 0 0 30px rgba(139, 92, 246, 0.2);
        }

        [data-theme="light"] {
            /* Светлая тема */
            --bg-primary: #f1f5f9;
            --bg-secondary: #ffffff;
            --bg-card: rgba(255, 255, 255, 0.8);
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --accent-primary: #6366f1;
            --accent-secondary: #a855f7;
            --success: #10b981;
            --danger: #ef4444;
            --warning: #f59e0b;
            --border-color: rgba(0, 0, 0, 0.08);
            --shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            --glow: 0 0 30px rgba(99, 102, 241, 0.15);
        }

        * { box-sizing: border-box; margin: 0; padding: 0; transition: background-color 0.3s ease, color 0.3s ease, border-color 0.3s ease; }
        body { font-family: 'Inter', sans-serif; background-color: var(--bg-primary); color: var(--text-primary); line-height: 1.6; min-height: 100vh; display: flex; flex-direction: column; }

        .navbar { background: var(--bg-card); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border-bottom: 1px solid var(--border-color); padding: 1rem 2rem; position: sticky; top: 0; z-index: 1000; }
        .navbar-container { max-width: 1200px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }
        .logo { font-size: 1.75rem; font-weight: 700; background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-decoration: none; }
        .nav-links { display: flex; gap: 1.5rem; align-items: center; }
        .nav-link { color: var(--text-secondary); text-decoration: none; font-weight: 500; transition: all 0.2s ease; }
        .nav-link:hover { color: var(--accent-primary); }

        .theme-toggle { background: none; border: 1px solid var(--border-color); color: var(--text-primary); width: 40px; height: 40px; border-radius: 50%; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: all 0.3s ease; }
        .theme-toggle:hover { background: var(--bg-secondary); transform: rotate(15deg); }

        main { flex-grow: 1; max-width: 1200px; margin: 2rem auto; padding: 0 2rem; width: 100%; }

        .card { background: var(--bg-card); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); border: 1px solid var(--border-color); border-radius: 16px; padding: 2rem; box-shadow: var(--shadow); transition: transform 0.3s ease, box-shadow 0.3s ease; }
        .card:hover { transform: translateY(-5px); box-shadow: var(--glow); }

        .btn { display: inline-flex; align-items: center; justify-content: center; gap: 0.5rem; padding: 0.75rem 1.5rem; border-radius: 12px; font-weight: 600; text-decoration: none; border: none; cursor: pointer; transition: all 0.3s ease; font-size: 1rem; }
        .btn-primary { background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary)); color: white; box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4); }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(139, 92, 246, 0.6); }
        .btn-outline { background: transparent; border: 2px solid var(--border-color); color: var(--text-primary); }
        .btn-outline:hover { background: var(--bg-secondary); border-color: var(--accent-primary); color: var(--accent-primary); }

        .form-control { width: 100%; padding: 0.875rem 1rem; border-radius: 12px; border: 1px solid var(--border-color); background: var(--bg-secondary); color: var(--text-primary); font-size: 1rem; transition: all 0.3s ease; }
        .form-control:focus { outline: none; border-color: var(--accent-primary); box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2); }
        .form-label { display: block; margin-bottom: 0.5rem; font-weight: 500; color: var(--text-secondary); }

        .hero-section { text-align: center; padding: 4rem 2rem; position: relative; overflow: hidden; }
        .hero-bg { position: absolute; top: 0; left: 0; width: 100%; height: 100%; object-fit: cover; filter: blur(8px) brightness(0.4); z-index: -1; }
        .hero-title { font-size: 3.5rem; font-weight: 800; margin-bottom: 1rem; background: linear-gradient(135deg, var(--text-primary), var(--accent-primary)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .hero-subtitle { font-size: 1.25rem; color: var(--text-secondary); max-width: 600px; margin: 0 auto 2rem; }

        .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; margin-top: 3rem; }
        .feature-icon { width: 64px; height: 64px; border-radius: 16px; background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary)); color: white; display: flex; align-items: center; justify-content: center; font-size: 1.75rem; margin-bottom: 1.5rem; }

        .question-card { margin-bottom: 1.5rem; }
        .question-header { display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem; }
        .question-number { width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary)); color: white; display: flex; align-items: center; justify-content: center; font-weight: 700; flex-shrink: 0; }
        .category-badge { background: rgba(139, 92, 246, 0.2); color: var(--accent-primary); padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }

        .code-block { background: var(--bg-secondary); border-left: 4px solid var(--accent-secondary); padding: 1.5rem; border-radius: 12px; font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; overflow-x: auto; margin: 1rem 0; color: var(--text-primary); }

        .option-radio { display: none; }
        .option-label { display: block; padding: 1rem 1.25rem; background: var(--bg-secondary); border: 1px solid var(--border-color); border-radius: 12px; margin-bottom: 0.75rem; cursor: pointer; transition: all 0.2s ease; }
        .option-label:hover { border-color: var(--accent-primary); }
        .option-radio:checked + .option-label { background: linear-gradient(135deg, rgba(139, 92, 246, 0.1), rgba(236, 72, 153, 0.1)); border-color: var(--accent-primary); color: var(--accent-primary); font-weight: 600; }

        .profile-avatar { width: 120px; height: 120px; border-radius: 50%; background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary)); display: flex; align-items: center; justify-content: center; margin: 0 auto 1.5rem; font-size: 3rem; color: white; box-shadow: var(--glow); }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-top: 1.5rem; }
        .stat-item { background: var(--bg-secondary); padding: 1.5rem; border-radius: 12px; text-align: center; }
        .stat-value { font-size: 2rem; font-weight: 700; color: var(--accent-primary); }
        .stat-label { color: var(--text-secondary); font-size: 0.9rem; }

        .chart-container { position: relative; height: 300px; margin-top: 2rem; }

        .table-modern { width: 100%; border-collapse: separate; border-spacing: 0; }
        .table-modern th { text-align: left; padding: 1rem; color: var(--text-secondary); font-weight: 600; border-bottom: 1px solid var(--border-color); }
        .table-modern td { padding: 1rem; border-bottom: 1px solid var(--border-color); }
        .table-modern tr:last-child td { border-bottom: none; }
        .badge { padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.8rem; font-weight: 600; }
        .badge-theory { background: rgba(139, 92, 246, 0.2); color: var(--accent-primary); }
        .badge-bugs { background: rgba(239, 68, 68, 0.2); color: var(--danger); }
        .badge-success { background: rgba(16, 185, 129, 0.2); color: var(--success); }
        .badge-warning { background: rgba(245, 158, 11, 0.2); color: var(--warning); }
        .badge-danger { background: rgba(239, 68, 68, 0.2); color: var(--danger); }

        .verdict-card { padding: 1.5rem; border-radius: 12px; margin-top: 2rem; border-left: 4px solid var(--warning); background: rgba(245, 158, 11, 0.1); }
        .verdict-card.good { border-left-color: var(--success); background: rgba(16, 185, 129, 0.1); }
        .verdict-card.bad { border-left-color: var(--danger); background: rgba(239, 68, 68, 0.1); }

        footer { text-align: center; padding: 2rem; color: var(--text-secondary); border-top: 1px solid var(--border-color); margin-top: auto; }

        @keyframes floating {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-20px); }
        }
        .floating { animation: floating 3s ease-in-out infinite; }

        @media (max-width: 768px) {
            .hero-title { font-size: 2.5rem; }
            .nav-links { display: none; }
            .navbar-container { flex-wrap: wrap; }
        }
    </style>
</head>
<body>
    <nav class="navbar">
        <div class="navbar-container">
            <a href="/" class="logo"><i class="fas fa-code me-2"></i>Codequez</a>
            <div class="nav-links">
                {% if current_user.is_authenticated %}
                    <a href="/profile" class="nav-link"><i class="fas fa-user me-1"></i>{{ current_user.username }}</a>
                    <a href="/test/select" class="nav-link"><i class="fas fa-clipboard-list me-1"></i>Тесты</a>
                    <a href="/logout" class="nav-link"><i class="fas fa-sign-out-alt me-1"></i>Выход</a>
                {% else %}
                    <a href="/login" class="nav-link"><i class="fas fa-sign-in-alt me-1"></i>Вход</a>
                    <a href="/register" class="nav-link"><i class="fas fa-user-plus me-1"></i>Регистрация</a>
                {% endif %}
                <button class="theme-toggle" id="themeToggle" aria-label="Переключить тему">
                    <i class="fas fa-moon"></i>
                </button>
            </div>
        </div>
    </nav>

    <main>
        <!-- CONTENT_PLACEHOLDER -->
    </main>

    <footer>
        <p><i class="fas fa-code me-2"></i>Codequez © 2026. Все права защищены.</p>
    </footer>

    <script>
        // Логика переключения темы
        const themeToggleBtn = document.getElementById('themeToggle');
        const htmlElement = document.documentElement;
        const icon = themeToggleBtn.querySelector('i');

        function setTheme(theme) {
            htmlElement.setAttribute('data-theme', theme);
            localStorage.setItem('theme', theme);
            if (theme === 'dark') {
                icon.className = 'fas fa-moon';
            } else {
                icon.className = 'fas fa-sun';
            }
        }

        // Проверяем сохраненную тему или системные настройки
        const savedTheme = localStorage.getItem('theme');
        const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        if (savedTheme) {
            setTheme(savedTheme);
        } else {
            setTheme(systemPrefersDark ? 'dark' : 'light');
        }

        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = htmlElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
        });
    </script>
</body>
</html>
"""


def render_page(content_html, **kwargs):
    full_template = BASE_LAYOUT.replace('<!-- CONTENT_PLACEHOLDER -->', content_html)
    return render_template_string(full_template, **kwargs)


# ==========================================================
# РОУТЫ
# ==========================================================
@app.route('/')
def index():
    content = """
    <div class="hero-section">
        <img src="https://i.pinimg.com/1200x/b2/2e/06/b22e060c8da6b9db320659321561bcd8.jpg" alt="AI Background" class="hero-bg">
        <div style="position: relative; z-index: 1;">
            <div class="floating mb-4">
                <i class="fas fa-laptop-code" style="font-size: 100px; opacity: 0.9; color: var(--accent-primary);"></i>
            </div>
            <h1 class="hero-title">Проверь свои знания</h1>
            <p class="hero-subtitle">Два режима: теория и поиск багов. Узнай, в каких темах ты плаваешь, а где — настоящий сеньор.</p>
            {% if not current_user.is_authenticated %}
                <div style="display: flex; gap: 1rem; justify-content: center;">
                    <a href="/register" class="btn btn-primary"><i class="fas fa-rocket"></i>Начать бесплатно</a>
                    <a href="/login" class="btn btn-outline"><i class="fas fa-user"></i>У меня есть аккаунт</a>
                </div>
            {% else %}
                <a href="/test/select" class="btn btn-primary"><i class="fas fa-play"></i>Перейти к тестам</a>
            {% endif %}
        </div>
    </div>

    <div class="grid-3">
        <div class="card text-center">
            <div class="feature-icon mx-auto"><i class="fas fa-book"></i></div>
            <h3>Режим «Теория»</h3>
            <p style="color: var(--text-secondary);">Вопросы по базам данных, сетям, Git, ООП и алгоритмам.</p>
        </div>
        <div class="card text-center">
            <div class="feature-icon mx-auto" style="background: linear-gradient(135deg, var(--danger), #dc2626);"><i class="fas fa-bug"></i></div>
            <h3>Режим «Поиск багов»</h3>
            <p style="color: var(--text-secondary);">Найди ошибку в реальном коде. Off-by-one, null pointer, утечки памяти.</p>
        </div>
        <div class="card text-center">
            <div class="feature-icon mx-auto" style="background: linear-gradient(135deg, var(--success), #059669);"><i class="fas fa-chart-line"></i></div>
            <h3>Детальная аналитика</h3>
            <p style="color: var(--text-secondary);">Графики покажут твои сильные и слабые стороны по каждой категории.</p>
        </div>
    </div>
    """
    return render_page(content, title="Главная")


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash('Этот логин уже занят', 'danger')
            return redirect(url_for('register'))
        user = User(username=request.form['username'], email=request.form['email'])
        user.set_password(request.form['password'])
        db.session.add(user)
        db.session.commit()
        flash('Регистрация успешна! Теперь войдите.', 'success')
        return redirect(url_for('login'))

    content = """
    <div style="max-width: 500px; margin: 4rem auto;">
        <div class="card p-5">
            <div class="text-center mb-4">
                <div class="profile-avatar" style="width: 80px; height: 80px; font-size: 2rem;"><i class="fas fa-user-plus"></i></div>
                <h2 class="fw-bold">Создать аккаунт</h2>
                <p style="color: var(--text-secondary);">Присоединяйтесь к Codequez</p>
            </div>
            <form method="post">
                <div style="margin-bottom: 1.5rem;">
                    <label class="form-label">Логин</label>
                    <input type="text" name="username" class="form-control" placeholder="Придумайте логин" required>
                </div>
                <div style="margin-bottom: 1.5rem;">
                    <label class="form-label">Email</label>
                    <input type="email" name="email" class="form-control" placeholder="your@email.com" required>
                </div>
                <div style="margin-bottom: 2rem;">
                    <label class="form-label">Пароль</label>
                    <input type="password" name="password" class="form-control" placeholder="••••••••" required>
                </div>
                <button type="submit" class="btn btn-primary w-100"><i class="fas fa-user-plus"></i>Создать аккаунт</button>
            </form>
            <p class="text-center mt-4" style="color: var(--text-secondary);">Уже есть аккаунт? <a href="/login" style="color: var(--accent-primary); text-decoration: none; font-weight: 600;">Войти</a></p>
        </div>
    </div>
    """
    return render_page(content, title="Регистрация")


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.check_password(request.form['password']):
            login_user(user)
            return redirect(url_for('index'))
        flash('Неверный логин или пароль', 'danger')

    content = """
    <div style="max-width: 500px; margin: 4rem auto;">
        <div class="card p-5">
            <div class="text-center mb-4">
                <div class="profile-avatar" style="width: 80px; height: 80px; font-size: 2rem;"><i class="fas fa-sign-in-alt"></i></div>
                <h2 class="fw-bold">С возвращением!</h2>
                <p style="color: var(--text-secondary);">Войдите в свой аккаунт</p>
            </div>
            <form method="post">
                <div style="margin-bottom: 1.5rem;">
                    <label class="form-label">Логин</label>
                    <input type="text" name="username" class="form-control" placeholder="Ваш логин" required>
                </div>
                <div style="margin-bottom: 2rem;">
                    <label class="form-label">Пароль</label>
                    <input type="password" name="password" class="form-control" placeholder="Ваш пароль" required>
                </div>
                <button type="submit" class="btn btn-primary w-100"><i class="fas fa-sign-in-alt"></i>Войти</button>
            </form>
            <p class="text-center mt-4" style="color: var(--text-secondary);">Нет аккаунта? <a href="/register" style="color: var(--accent-primary); text-decoration: none; font-weight: 600;">Зарегистрироваться</a></p>
        </div>
    </div>
    """
    return render_page(content, title="Вход")


@app.route('/test/select')
@login_required
def test_select():
    content = """
    <div class="text-center mb-5">
        <h2 class="fw-bold">Выбери режим теста</h2>
        <p style="color: var(--text-secondary);">Что будем проверять сегодня?</p>
    </div>
    <div class="grid-3" style="grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); max-width: 900px; margin: 0 auto;">
        <div class="card p-5 text-center" onclick="window.location.href='/test/theory'" style="cursor:pointer;">
            <div class="feature-icon mx-auto" style="background: linear-gradient(135deg, #3b82f6, #1d4ed8);"><i class="fas fa-book"></i></div>
            <h3 class="fw-bold mb-3">Теория</h3>
            <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">Вопросы по IT-терминам: базы данных, сети, Git, ООП, алгоритмы.</p>
            <button class="btn btn-primary w-100"><i class="fas fa-play"></i>Начать</button>
        </div>
        <div class="card p-5 text-center" onclick="window.location.href='/test/bugs'" style="cursor:pointer;">
            <div class="feature-icon mx-auto" style="background: linear-gradient(135deg, var(--danger), #dc2626);"><i class="fas fa-bug"></i></div>
            <h3 class="fw-bold mb-3">Поиск багов</h3>
            <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">Найди ошибку в реальном коде. Синтаксис, циклы, null pointer.</p>
            <button class="btn w-100" style="background: linear-gradient(135deg, var(--danger), #dc2626); color: white;"><i class="fas fa-search"></i>Начать</button>
        </div>
    </div>
    """
    return render_page(content, title="Выбор режима")


@app.route('/test/<mode>', methods=['GET', 'POST'])
@login_required
def test(mode):
    if mode not in ['theory', 'bugs']:
        return redirect(url_for('test_select'))

    mode_questions = [q for q in QUESTIONS if q['mode'] == mode]

    if request.method == 'POST':
        scores = {}
        for q in mode_questions:
            cat = q['category']
            if cat not in scores:
                scores[cat] = {'correct': 0, 'errors': 0}

            answer_idx = request.form.get(f'q_{q["id"]}')
            if answer_idx is not None:
                answer_idx = int(answer_idx)
                if q['options'][answer_idx]['is_correct']:
                    scores[cat]['correct'] += 1
                else:
                    scores[cat]['errors'] += 1

        new_result = TestResult(
            user_id=current_user.id,
            mode=mode,
            score_data=json.dumps(scores)
        )
        db.session.add(new_result)
        db.session.commit()
        flash('Тест завершен! Результаты сохранены.', 'success')
        return redirect(url_for('profile'))

    # GET: рендер формы
    title_text = "Теория IT" if mode == 'theory' else "Поиск багов"
    icon = "fa-book" if mode == 'theory' else "fa-bug"
    color_class = "var(--accent-primary)" if mode == 'theory' else "var(--danger)"

    questions_html = ""
    for i, q in enumerate(mode_questions, 1):
        options_html = ""
        for j, opt in enumerate(q['options']):
            options_html += f"""
                <input type="radio" name="q_{q['id']}" id="q{q['id']}_{j}" 
                       class="option-radio" value="{j}" required>
                <label for="q{q['id']}_{j}" class="option-label">
                    {opt['text']}
                </label>
            """

        code_block = ""
        if q.get('code'):
            formatted_code = q['code'].replace('\n', '<br>').replace(' ', '&nbsp;')
            code_block = f'<div class="code-block">{formatted_code}</div>'

        questions_html += f"""
            <div class="card question-card">
                <div class="question-header">
                    <span class="question-number">{i}</span>
                    <div>
                        <span class="category-badge">{q['category']}</span>
                        <h4 style="margin-top: 0.5rem;">{q['text']}</h4>
                    </div>
                </div>
                {code_block}
                <div style="margin-top: 1.5rem;">
                    {options_html}
                </div>
            </div>
        """

    content = f"""
    <div style="max-width: 800px; margin: 0 auto;">
        <div class="text-center mb-5">
            <h2 class="fw-bold mb-3">
                <i class="fas {icon}" style="color: {color_class};"></i>
                {title_text}
            </h2>
            <p style="color: var(--text-secondary);">Ответьте на {len(mode_questions)} вопросов</p>
            <div style="height: 6px; background: var(--bg-secondary); border-radius: 10px; max-width: 400px; margin: 1.5rem auto; overflow: hidden;">
                <div id="progressBar" style="height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary)); transition: width 0.3s ease;"></div>
            </div>
        </div>

        <form method="post" id="testForm">
            {questions_html}
            <div class="text-center mt-5">
                <button type="submit" class="btn btn-primary" style="padding: 1rem 3rem; font-size: 1.1rem;">
                    <i class="fas fa-check-circle"></i>Завершить тест
                </button>
            </div>
        </form>
    </div>
    <script>
        document.querySelectorAll('.option-radio').forEach(radio => {{
            radio.addEventListener('change', function() {{
                const total = {len(mode_questions)};
                const answered = document.querySelectorAll('.option-radio:checked').length;
                const progress = (answered / total) * 100;
                document.getElementById('progressBar').style.width = progress + '%';
            }});
        }});
    </script>
    """
    return render_page(content, title=title_text)


@app.route('/profile')
@login_required
def profile():
    results = TestResult.query.filter_by(user_id=current_user.id).order_by(TestResult.date.desc()).all()

    # Агрегация статистики по всем тестам
    aggregated_scores = {}
    for r in results:
        data = json.loads(r.score_data)
        for cat, vals in data.items():
            if cat not in aggregated_scores:
                aggregated_scores[cat] = {'correct': 0, 'errors': 0}
            aggregated_scores[cat]['correct'] += vals.get('correct', 0)
            aggregated_scores[cat]['errors'] += vals.get('errors', 0)

    # Подготовка данных для графика
    labels = list(aggregated_scores.keys())
    correct_data = [aggregated_scores[k]['correct'] for k in labels]
    error_data = [aggregated_scores[k]['errors'] for k in labels]

    charts_script = ""
    verdict_html = ""

    if labels:
        charts_script = f"""
        <script>
            const ctx = document.getElementById('biasChart').getContext('2d');

            // Получаем цвета из CSS переменных
            const style = getComputedStyle(document.documentElement);
            const successColor = style.getPropertyValue('--success').trim();
            const dangerColor = style.getPropertyValue('--danger').trim();
            const textColor = style.getPropertyValue('--text-secondary').trim();

            new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: {json.dumps(labels)},
                    datasets: [
                        {{
                            label: 'Правильные ответы',
                            data: {json.dumps(correct_data)},
                            backgroundColor: successColor,
                            borderRadius: 8
                        }},
                        {{
                            label: 'Ошибки (Зона риска)',
                            data: {json.dumps(error_data)},
                            backgroundColor: dangerColor,
                            borderRadius: 8
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ labels: {{ color: textColor }} }},
                        title: {{
                            display: true,
                            text: 'Ваша статистика по категориям',
                            color: textColor,
                            font: {{ size: 16, weight: 'bold' }}
                        }}
                    }},
                    scales: {{
                        y: {{ beginAtZero: true, ticks: {{ stepSize: 1, color: textColor }}, grid: {{ color: 'rgba(255,255,255,0.05)' }} }},
                        x: {{ ticks: {{ color: textColor }}, grid: {{ display: false }} }}
                    }}
                }}
            }});
        </script>
        """

        best_cat = max(aggregated_scores, key=lambda k: aggregated_scores[k]['correct'])
        worst_cat = max(aggregated_scores, key=lambda k: aggregated_scores[k]['errors'])
        total_correct = sum(correct_data)
        total_errors = sum(error_data)
        total_questions = total_correct + total_errors
        percentage = round((total_correct / total_questions) * 100) if total_questions > 0 else 0

        verdict_class = "good" if percentage >= 80 else ("bad" if percentage < 50 else "")
        verdict_text = ""
        if percentage >= 80:
            verdict_text = f"🎉 <strong>Отличный результат!</strong> Вы лучше всего знаете <strong>{best_cat}</strong>. Так держать!"
        elif percentage >= 50:
            verdict_text = f"👍 <strong>Неплохо!</strong> Сильная сторона — <strong>{best_cat}</strong>. Но стоит подтянуть <strong>{worst_cat}</strong>."
        else:
            verdict_text = f"⚠️ <strong>Есть над чем работать.</strong> Больше всего ошибок в категории <strong>{worst_cat}</strong>. Рекомендуем повторить материал."

        verdict_html = f'<div class="verdict-card {verdict_class}">{verdict_text}</div>'

    history_rows = ""
    for r in results[:10]:
        data = json.loads(r.score_data)
        total_c = sum(v.get('correct', 0) for v in data.values())
        total_e = sum(v.get('errors', 0) for v in data.values())
        total_q = total_c + total_e
        pct = round((total_c / total_q) * 100) if total_q > 0 else 0

        worst_in_test = max(data, key=lambda k: data[k].get('errors', 0)) if any(
            v.get('errors', 0) > 0 for v in data.values()) else "Нет ошибок"

        mode_badge = '<span class="badge badge-theory"><i class="fas fa-book me-1"></i>Теория</span>' if r.mode == 'theory' else '<span class="badge badge-bugs"><i class="fas fa-bug me-1"></i>Баги</span>'
        score_badge = 'badge-success' if pct >= 80 else (
            'badge-warning' if pct >= 50 else 'badge-danger')

        history_rows += f"""
            <tr>
                <td><i class="far fa-clock me-2" style="color: var(--text-secondary);"></i>{r.date.strftime('%d.%m.%Y %H:%M')}</td>
                <td>{mode_badge}</td>
                <td><span class="badge {score_badge}">{pct}%</span></td>
                <td style="color: var(--text-secondary); font-size: 0.9rem;">{worst_in_test}</td>
            </tr>
        """

    content = f"""
    <div style="display: grid; grid-template-columns: 1fr 2fr; gap: 2rem;">
        <div class="card text-center p-4" style="height: fit-content;">
            <div class="profile-avatar"><i class="fas fa-user"></i></div>
            <h3 class="fw-bold mb-1">{current_user.username}</h3>
            <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">{current_user.email}</p>

            <div class="stats-grid" style="grid-template-columns: 1fr;">
                <div class="stat-item">
                    <div class="stat-value">{len(results)}</div>
                    <div class="stat-label">Пройдено тестов</div>
                </div>
            </div>

            <a href="/test/select" class="btn btn-primary w-100 mt-4"><i class="fas fa-play"></i>Пройти тест</a>
            <a href="/logout" class="btn btn-outline w-100 mt-2"><i class="fas fa-sign-out-alt"></i>Выйти</a>
        </div>

        <div>
            <div class="card p-4 mb-4">
                <h3 class="fw-bold mb-4"><i class="fas fa-chart-pie" style="color: var(--accent-primary);"></i> Анализ результатов</h3>
                {f'<div class="chart-container"><canvas id="biasChart"></canvas></div>' if labels else '<div class="text-center py-5" style="color: var(--text-secondary);"><i class="fas fa-chart-bar fa-3x mb-3 d-block"></i>Пройдите тест, чтобы увидеть статистику</div>'}
                {verdict_html}
            </div>

            <div class="card p-4">
                <h3 class="fw-bold mb-4"><i class="fas fa-history" style="color: var(--accent-primary);"></i> История тестов</h3>
                {f'''
                <div style="overflow-x: auto;">
                    <table class="table-modern">
                        <thead>
                            <tr>
                                <th><i class="far fa-calendar me-2"></i>Дата</th>
                                <th><i class="fas fa-gamepad me-2"></i>Тип</th>
                                <th><i class="fas fa-star me-2"></i>Результат</th>
                                <th><i class="fas fa-exclamation-triangle me-2"></i>Слабая зона</th>
                            </tr>
                        </thead>
                        <tbody>
                            {history_rows}
                        </tbody>
                    </table>
                </div>
                ''' if history_rows else '<div class="text-center py-5" style="color: var(--text-secondary);">История пуста</div>'}
            </div>
        </div>
    </div>
    {charts_script}
    """
    return render_page(content, title="Профиль")


@app.route('/logout')
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=8080)