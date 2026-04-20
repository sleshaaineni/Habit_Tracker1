# Habit Tracker - Architecture Documentation

## System Overview
A web-based habit tracking application built with Flask, allowing users to create, track, and visualize their daily habits with streak tracking and analytics.

## Architecture Pattern
**MVC (Model-View-Controller)** pattern with Flask framework

## System Components

### 1. Presentation Layer (Frontend)
- **HTML Templates**: Jinja2 templating engine
- **CSS Framework**: Bootstrap 5 with custom styling
- **JavaScript**: Vanilla JS for interactive features
- **Charts**: Chart.js for data visualization

### 2. Application Layer (Backend)
- **Flask Application**: Main web server and routing
- **Business Logic**: Habit management, streak calculation, statistics
- **Session Management**: Flask sessions for user state

### 3. Data Layer
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **ORM**: SQLAlchemy for database operations
- **Models**: Habit, HabitLog entities

## Data Models

### Habit
- id: Integer (Primary Key)
- name: String (Required)
- description: Text
- frequency: String (daily/weekly)
- target_days: Integer
- color: String (hex color)
- icon: String (emoji/icon class)
- created_at: DateTime
- is_active: Boolean

### HabitLog
- id: Integer (Primary Key)
- habit_id: Integer (Foreign Key)
- date: Date
- completed: Boolean
- notes: Text
- created_at: DateTime

## Key Features
- Habit CRUD operations
- Daily check-in tracking
- Streak calculation (current & longest)
- Analytics dashboard with charts
- Calendar view
- Progress visualization

## API Endpoints
- `GET /` - Dashboard
- `POST /habits/create` - Create habit
- `POST /habits/<id>/check` - Toggle completion
- `GET /analytics` - Analytics view
- `GET /calendar` - Calendar view

## Security
- Input validation and sanitization
- CSRF protection
- SQL injection prevention (SQLAlchemy ORM)
- XSS protection (Jinja2 auto-escaping)

## Deployment
```
[Client] → [Nginx] → [Gunicorn] → [Flask App] → [PostgreSQL]
```
