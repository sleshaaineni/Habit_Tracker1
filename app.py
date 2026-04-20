from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime, date, timedelta
from sqlalchemy import func
import calendar

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Models
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.Date, nullable=False)
    is_fixed = db.Column(db.Boolean, default=True)
    is_completed = db.Column(db.Boolean, default=False)
    priority = db.Column(db.String(20))  # urgent-important, urgent-not, not-urgent-important, not-urgent-not
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
class DailyStats(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, unique=True)
    total_tasks = db.Column(db.Integer, default=0)
    fixed_tasks = db.Column(db.Integer, default=0)
    completed_tasks = db.Column(db.Integer, default=0)
    completed_fixed = db.Column(db.Integer, default=0)
    score = db.Column(db.Float, default=0.0)

class Bookmark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    category = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Journal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    content = db.Column(db.Text, nullable=False)
    mood = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Essay(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    word_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    type = db.Column(db.String(20), nullable=False)  # spending or saving
    category = db.Column(db.String(50))
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def index():
    today = date.today()
    tasks = Task.query.filter_by(date=today).order_by(Task.is_fixed.desc()).all()
    
    stats = calculate_daily_stats(today)
    week_stats = get_week_stats(today)
    
    return render_template('index.html', tasks=tasks, today=today, stats=stats, week_stats=week_stats)

@app.route('/calendar')
def calendar_view():
    year = request.args.get('year', date.today().year, type=int)
    month = request.args.get('month', date.today().month, type=int)
    
    # Get all tasks for the month
    first_day = date(year, month, 1)
    if month == 12:
        last_day = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(year, month + 1, 1) - timedelta(days=1)
    
    tasks = Task.query.filter(Task.date >= first_day, Task.date <= last_day).all()
    
    # Organize tasks by date
    tasks_by_date = {}
    for task in tasks:
        day = task.date.day
        if day not in tasks_by_date:
            tasks_by_date[day] = []
        tasks_by_date[day].append(task)
    
    # Get calendar data
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    return render_template('calendar.html', 
                         calendar_data=cal,
                         tasks_by_date=tasks_by_date,
                         year=year, 
                         month=month,
                         month_name=month_name,
                         today=date.today())

@app.route('/tasks/add', methods=['POST'])
def add_task():
    data = request.get_json()
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
        is_fixed=data.get('is_fixed', True)
    )
    db.session.add(task)
    db.session.commit()
    return jsonify({'success': True, 'task_id': task.id})

@app.route('/tasks/<int:id>/toggle', methods=['POST'])
def toggle_task(id):
    task = Task.query.get_or_404(id)
    task.is_completed = not task.is_completed
    db.session.commit()
    
    # Update daily stats
    update_daily_stats(task.date)
    
    return jsonify({'success': True, 'completed': task.is_completed})

@app.route('/tasks/<int:id>/delete', methods=['POST'])
def delete_task(id):
    task = Task.query.get_or_404(id)
    task_date = task.date
    db.session.delete(task)
    db.session.commit()
    
    # Update daily stats
    update_daily_stats(task_date)
    
    return jsonify({'success': True})

@app.route('/analytics')
def analytics():
    # Get last 30 days stats
    end_date = date.today()
    start_date = end_date - timedelta(days=29)
    
    stats = DailyStats.query.filter(
        DailyStats.date >= start_date,
        DailyStats.date <= end_date
    ).order_by(DailyStats.date).all()
    
    # Fill missing dates
    all_stats = []
    current = start_date
    stats_dict = {s.date: s for s in stats}
    
    while current <= end_date:
        if current in stats_dict:
            all_stats.append(stats_dict[current])
        else:
            all_stats.append(DailyStats(date=current, score=0))
        current += timedelta(days=1)
    
    # Finance stats
    transactions = Transaction.query.filter(
        Transaction.date >= start_date,
        Transaction.date <= end_date
    ).all()
    
    total_spending = sum(t.amount for t in transactions if t.type == 'spending')
    total_saving = sum(t.amount for t in transactions if t.type == 'saving')
    
    # Journal count
    journal_count = Journal.query.filter(
        Journal.date >= start_date,
        Journal.date <= end_date
    ).count()
    
    return render_template('analytics.html', 
                         stats=all_stats,
                         total_spending=total_spending,
                         total_saving=total_saving,
                         journal_count=journal_count)

@app.route('/eisenhower')
def eisenhower():
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    
    tasks = Task.query.filter(
        Task.date >= week_start,
        Task.date <= week_end,
        Task.is_completed == False
    ).all()
    
    matrix = {
        'urgent-important': [],
        'urgent-not': [],
        'not-urgent-important': [],
        'not-urgent-not': []
    }
    
    for task in tasks:
        if task.priority:
            matrix[task.priority].append(task)
    
    return render_template('eisenhower.html', matrix=matrix, tasks=tasks)

@app.route('/tasks/<int:id>/prioritize', methods=['POST'])
def prioritize_task(id):
    task = Task.query.get_or_404(id)
    data = request.get_json()
    task.priority = data.get('priority')
    db.session.commit()
    return jsonify({'success': True})

@app.route('/notes')
def notes():
    bookmarks = Bookmark.query.order_by(Bookmark.created_at.desc()).all()
    notes = Note.query.order_by(Note.updated_at.desc()).all()
    journals = Journal.query.order_by(Journal.date.desc()).limit(30).all()
    return render_template('notes.html', bookmarks=bookmarks, notes=notes, journals=journals, today=date.today())

@app.route('/bookmarks/add', methods=['POST'])
def add_bookmark():
    data = request.get_json()
    bookmark = Bookmark(
        title=data['title'],
        url=data['url'],
        category=data.get('category', '')
    )
    db.session.add(bookmark)
    db.session.commit()
    return jsonify({'success': True, 'id': bookmark.id})

@app.route('/bookmarks/<int:id>/delete', methods=['POST'])
def delete_bookmark(id):
    bookmark = Bookmark.query.get_or_404(id)
    db.session.delete(bookmark)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/notes/add', methods=['POST'])
def add_note():
    data = request.get_json()
    note = Note(title=data['title'], content=data.get('content', ''))
    db.session.add(note)
    db.session.commit()
    return jsonify({'success': True, 'id': note.id})

@app.route('/notes/<int:id>/update', methods=['POST'])
def update_note(id):
    note = Note.query.get_or_404(id)
    data = request.get_json()
    note.title = data['title']
    note.content = data['content']
    db.session.commit()
    return jsonify({'success': True})

@app.route('/notes/<int:id>/delete', methods=['POST'])
def delete_note(id):
    note = Note.query.get_or_404(id)
    db.session.delete(note)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/journals/add', methods=['POST'])
def add_journal():
    data = request.get_json()
    journal = Journal(
        date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
        content=data['content'],
        mood=data.get('mood', '')
    )
    db.session.add(journal)
    db.session.commit()
    return jsonify({'success': True, 'id': journal.id})

@app.route('/journals/<int:id>/delete', methods=['POST'])
def delete_journal(id):
    journal = Journal.query.get_or_404(id)
    db.session.delete(journal)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/finance')
def finance():
    # Get current month transactions
    today = date.today()
    first_day = today.replace(day=1)
    
    transactions = Transaction.query.filter(
        Transaction.date >= first_day
    ).order_by(Transaction.date.desc()).all()
    
    # Calculate totals
    spending = sum(t.amount for t in transactions if t.type == 'spending')
    saving = sum(t.amount for t in transactions if t.type == 'saving')
    
    # Category breakdown
    spending_by_category = {}
    for t in transactions:
        if t.type == 'spending' and t.category:
            spending_by_category[t.category] = spending_by_category.get(t.category, 0) + t.amount
    
    return render_template('finance.html', 
                         transactions=transactions,
                         spending=spending,
                         saving=saving,
                         spending_by_category=spending_by_category,
                         today=today)

@app.route('/transactions/add', methods=['POST'])
def add_transaction():
    data = request.get_json()
    transaction = Transaction(
        date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
        type=data['type'],
        category=data.get('category', ''),
        amount=float(data['amount']),
        description=data.get('description', '')
    )
    db.session.add(transaction)
    db.session.commit()
    return jsonify({'success': True, 'id': transaction.id})

@app.route('/transactions/<int:id>/delete', methods=['POST'])
def delete_transaction(id):
    transaction = Transaction.query.get_or_404(id)
    db.session.delete(transaction)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/learning')
def learning():
    essays = Essay.query.order_by(Essay.updated_at.desc()).all()
    total_words = sum(e.word_count for e in essays)
    return render_template('learning.html', essays=essays, total_words=total_words)

@app.route('/essays/add', methods=['POST'])
def add_essay():
    data = request.get_json()
    word_count = len(data['content'].split())
    essay = Essay(
        title=data['title'],
        content=data['content'],
        word_count=word_count
    )
    db.session.add(essay)
    db.session.commit()
    return jsonify({'success': True, 'id': essay.id})

@app.route('/essays/<int:id>/update', methods=['POST'])
def update_essay(id):
    essay = Essay.query.get_or_404(id)
    data = request.get_json()
    essay.title = data['title']
    essay.content = data['content']
    essay.word_count = len(data['content'].split())
    db.session.commit()
    return jsonify({'success': True})

@app.route('/essays/<int:id>/delete', methods=['POST'])
def delete_essay(id):
    essay = Essay.query.get_or_404(id)
    db.session.delete(essay)
    db.session.commit()
    return jsonify({'success': True})

# Helper functions
def calculate_daily_stats(target_date):
    tasks = Task.query.filter_by(date=target_date).all()
    
    total = len(tasks)
    fixed = sum(1 for t in tasks if t.is_fixed)
    completed = sum(1 for t in tasks if t.is_completed)
    completed_fixed = sum(1 for t in tasks if t.is_completed and t.is_fixed)
    
    # Score calculation: Fixed tasks are mandatory, optional tasks are bonus
    if fixed > 0:
        fixed_score = (completed_fixed / fixed) * 70  # 70% weight for fixed tasks
    else:
        fixed_score = 70  # If no fixed tasks, give full fixed score
    
    optional = total - fixed
    completed_optional = completed - completed_fixed
    if optional > 0:
        optional_score = (completed_optional / optional) * 30  # 30% weight for optional
    else:
        optional_score = 0
    
    score = fixed_score + optional_score
    
    return {
        'total': total,
        'fixed': fixed,
        'completed': completed,
        'completed_fixed': completed_fixed,
        'score': round(score, 1)
    }

def update_daily_stats(target_date):
    stats_data = calculate_daily_stats(target_date)
    
    stat = DailyStats.query.filter_by(date=target_date).first()
    if not stat:
        stat = DailyStats(date=target_date)
        db.session.add(stat)
    
    stat.total_tasks = stats_data['total']
    stat.fixed_tasks = stats_data['fixed']
    stat.completed_tasks = stats_data['completed']
    stat.completed_fixed = stats_data['completed_fixed']
    stat.score = stats_data['score']
    
    db.session.commit()

def get_week_stats(target_date):
    # Get current week (Monday to Sunday)
    start = target_date - timedelta(days=target_date.weekday())
    end = start + timedelta(days=6)
    
    stats = DailyStats.query.filter(
        DailyStats.date >= start,
        DailyStats.date <= end
    ).all()
    
    total_score = sum(s.score for s in stats)
    days_with_data = len(stats)
    avg_score = total_score / 7 if days_with_data > 0 else 0
    
    return {
        'avg_score': round(avg_score, 1),
        'days_tracked': days_with_data
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
