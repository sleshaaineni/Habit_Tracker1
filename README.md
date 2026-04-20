# Daily Task Planner & Tracker

A powerful web application to plan your weekly tasks, track daily completion, and visualize your productivity with intelligent scoring.

## Features

✨ **Core Features**
- **Calendar Planning**: Click any date to add tasks for that day
- **Weekly Planning**: Plan your entire week in advance
- **Task Types**: 
  - **Fixed Tasks** (Must-Do): 70% weight in daily score
  - **Optional Tasks** (Bonus): 30% weight in daily score
- **Daily Checklist**: Clean Excel-like table showing today's tasks
- **One-Click Completion**: Check off tasks as you complete them
- **Smart Scoring**: Daily score based on task completion (0-100)

📊 **Analytics**
- Last 30 days performance chart
- Daily score tracking
- Completion statistics
- Weekly averages
- Performance insights

🎨 **User Experience**
- Beautiful gradient UI with smooth animations
- Responsive calendar grid view
- Interactive task management
- Real-time score updates
- Mobile-friendly design

## How It Works

### Scoring System
Your daily score is calculated as:
- **Fixed Tasks**: 70% of score (must complete to get high score)
- **Optional Tasks**: 30% of score (bonus points for extra productivity)

Example:
- 3 Fixed tasks, 2 Optional tasks
- Complete 2/3 Fixed + 1/2 Optional
- Score = (2/3 × 70) + (1/2 × 30) = 46.7 + 15 = **61.7**

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd Habit_Tracker
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Initialize the database:
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

5. Run the application:
```bash
python app.py
```

6. Open your browser and navigate to:
```
http://localhost:5000
```

## Usage

### Planning Tasks
1. Go to **Calendar** view
2. Click on any date
3. Add task title and description
4. Choose task type:
   - **Fixed**: Must-do tasks (70% weight)
   - **Optional**: Bonus tasks (30% weight)
5. Click "Add Task"

### Daily Tracking
1. Open the **Dashboard** (Home page)
2. See all tasks for today in a clean table
3. Check off tasks as you complete them
4. Watch your daily score update in real-time

### Viewing Analytics
- Navigate to **Analytics** page
- View last 30 days performance chart
- See completion statistics
- Track your weekly average score

## Project Structure
```
Habit_Tracker/
├── app.py                 # Main application file
├── models.py              # Database models
├── templates/             # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── analytics.html
│   └── calendar.html
├── static/                # Static files
│   ├── css/
│   └── js/
├── requirements.txt       # Python dependencies
├── ARCHITECTURE.md        # Architecture documentation
├── TECHSTACK.md          # Technology stack details
└── README.md             # This file
```

## Configuration

Environment variables (optional):
```bash
FLASK_APP=app.py
FLASK_ENV=development
DATABASE_URL=sqlite:///habits.db
SECRET_KEY=your-secret-key
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.

---

Built with ❤️ using Flask and Bootstrap
