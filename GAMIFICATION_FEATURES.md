# 🎮 Gamification Features - BMC Worker Dashboard

## Overview
EcoSaksham now includes a comprehensive gamification system for BMC workers to track performance, earn badges, and receive citizen feedback. This document outlines all implemented features.

---

## 🎯 1. Performance Scorecard (Daily/Weekly Scoring)

### Features
- **Weekly Performance Score**: Aggregated score for the past 7 days
- **Daily Score Tracking**: Individual daily scores with breakdown by component
- **Score Components**:
  - ⚡ **Quick Resolution Points** (+5 per complaint resolved same day)
  - ✅ **Attendance Points** (+10 for perfect attendance)
  - ⭐ **Feedback Points** (Based on citizen ratings)

### How It Works
1. Workers complete complaints and resolve citizen issues
2. System automatically calculates scores based on:
   - Time to resolution (< 24 hours = bonus points)
   - Daily attendance marking
   - Citizen feedback ratings received
3. Scores are displayed on BMC Dashboard in real-time

### Database Tables
- `worker_daily_scores` - Stores daily/weekly performance metrics
- `worker_attendance` - Tracks attendance records

### API Endpoints
```
GET /api/worker/<worker_id>/scorecard
  Returns: {
    weekly_score: number,
    daily_scores: [{score_date, total_score, point_breakdown}],
    badges: [{name, emoji, description}],
    feedback: {average_rating, total_ratings, stars},
    complaint_stats: {total, resolved, in_progress, pending}
  }
```

---

## 🎖️ 2. Digital Achievement Badges

### Available Badges

| Emoji | Badge Name | Criteria | Description |
|-------|-----------|----------|-------------|
| 🔥 | Fast Responder | 10+ complaints resolved within 24 hours | Respond quickly to citizen needs |
| 🧹 | Cleanliness Champion | 25+ complaints resolved | Dedicated to waste management |
| 🛠️ | Problem Solver Pro | 90%+ complaint resolution rate | Master of solutions |
| 🌱 | Green Guardian | 28 days of perfect attendance | Reliable and committed |
| 🎖️ | Top Worker of the Week | Highest weekly performance score | Weekly leader recognition |
| 👨‍💼 | Community Officer | 5+ community meetings organized | Active community member |
| 📸 | Photo Master | 20+ complaints with evidence photos | Documentation expert |

### Badge System Features
- **Automatic Earning**: Badges are earned automatically when criteria are met
- **Visual Display**: Badges displayed on worker profile with emoji and description
- **Notifications**: Workers receive real-time notifications when earning badges
- **Persistent Storage**: Badge history is maintained in database

### Database Tables
- `badges` - Badge definitions
- `worker_badges` - Many-to-many relationship between workers and earned badges

### Badge Award Logic
```python
check_and_award_badges(db, worker_id)
```
This function automatically:
1. Checks all badge criteria for the worker
2. Awards new badges if criteria are met
3. Sends notification to worker
4. Records achievement timestamp

---

## ⭐ 3. Star Rating System (Citizen Feedback)

### Features
- **5-Star Rating**: Citizens rate BMC workers on resolved complaints
- **Feedback Comments**: Optional text feedback from citizens
- **Average Rating Display**: Worker's average rating shown on dashboard
- **Rating Impact**: Affects performance score calculation

### How It Works
1. When a resident views a resolved complaint
2. "Rate Worker" button becomes available
3. Resident selects star rating (1-5 stars)
4. Optional feedback comment can be added
5. Rating is recorded and counted toward worker's performance score

### Star Rating Points
- Each 5-star feedback adds bonus points
- 4-star feedback partially counts toward performance
- Average rating displayed with star visualization

### Database Tables
- `feedback_ratings` - Stores citizen ratings and comments

### API Endpoints
```
POST /complaint/<complaint_id>/rate
  Parameters: rating (1-5), comment (optional)
  Returns: redirect to dashboard with success message
```

---

## 📊 4. Performance Dashboard Display

### BMC Worker Dashboard Sections

#### 1. **Performance Scorecard Card**
```
📊 Weekly Performance
├─ Large Score Display (e.g., "342 points")
├─ Days Active (this week)
├─ Total Ratings Count
└─ Badges Earned Count
```

#### 2. **Achievements & Badges Card**
```
🎖️ Achievements & Badges
├─ Visual Badge Display (emoji + name)
├─ Badge Descriptions on Hover
└─ Earned Date Tracking
```

#### 3. **Citizen Feedback Card**
```
⭐ Citizen Feedback
├─ Average Star Rating (0-5)
├─ Star Visualization (⭐⭐⭐⭐☆)
└─ Total Ratings Count
```

#### 4. **Updated Resolution Overview**
- Pie chart showing pending/in-progress/resolved complaints
- Color-coded status indicators

---

## 👥 5. Workers Leaderboard

### Features
- **Weekly Rankings**: Top 10 BMC workers by weekly score
- **Top Worker of Week**: Special recognition and badge
- **Badge Count**: Number of achievements earned
- **Ward-Based Filtering**: Can filter by specific ward

### API Endpoints
```
GET /api/workers/leaderboard
  Returns: [{id, name, ward, weekly_score, badge_count}]

GET /api/worker/top-of-week?ward=<ward>
  Returns: {id, name, ward, weekly_score, badges: [{name, emoji}]}
```

---

## 🔧 6. Backend Implementation Details

### New Helper Functions

#### `calculate_worker_score(db, worker_id, score_date=None)`
Calculates daily performance score for a worker with components.

#### `get_weekly_performance_score(db, worker_id)`
Aggregates 7-day performance score.

#### `award_badge(db, worker_id, badge_name)`
Awards a single badge to worker if not already earned.

#### `check_and_award_badges(db, worker_id)`
Checks all badge criteria and awards applicable badges.

#### `get_top_worker_of_week(db, ward=None)`
Retrieves top performing worker for the week.

#### `get_worker_badges(db, worker_id)`
Gets all earned badges for a worker.

### Database Schema

#### `worker_daily_scores`
```sql
CREATE TABLE worker_daily_scores (
    id INTEGER PRIMARY KEY,
    worker_id INTEGER NOT NULL,
    score_date TEXT NOT NULL,
    quick_resolution_points INTEGER DEFAULT 0,
    attendance_points INTEGER DEFAULT 0,
    feedback_points INTEGER DEFAULT 0,
    total_score INTEGER DEFAULT 0,
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(worker_id) REFERENCES users(id)
);
```

#### `badges`
```sql
CREATE TABLE badges (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    emoji TEXT NOT NULL,
    description TEXT NOT NULL,
    icon_color TEXT DEFAULT '#198754',
    created TEXT DEFAULT CURRENT_TIMESTAMP
);
```

#### `worker_badges`
```sql
CREATE TABLE worker_badges (
    id INTEGER PRIMARY KEY,
    worker_id INTEGER NOT NULL,
    badge_id INTEGER NOT NULL,
    earned_date TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(worker_id, badge_id),
    FOREIGN KEY(worker_id) REFERENCES users(id),
    FOREIGN KEY(badge_id) REFERENCES badges(id)
);
```

#### `feedback_ratings`
```sql
CREATE TABLE feedback_ratings (
    id INTEGER PRIMARY KEY,
    complaint_id INTEGER NOT NULL,
    worker_id INTEGER NOT NULL,
    citizen_id INTEGER NOT NULL,
    rating INTEGER NOT NULL,
    comment TEXT DEFAULT '',
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(complaint_id) REFERENCES complaints(id),
    FOREIGN KEY(worker_id) REFERENCES users(id),
    FOREIGN KEY(citizen_id) REFERENCES users(id)
);
```

#### `worker_attendance`
```sql
CREATE TABLE worker_attendance (
    id INTEGER PRIMARY KEY,
    worker_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    is_present INTEGER DEFAULT 1,
    created TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(worker_id, attendance_date),
    FOREIGN KEY(worker_id) REFERENCES users(id)
);
```

---

## 🌐 7. Frontend Components

### BMC Dashboard Updates
- New "Performance Scorecard" card with gradient background
- "Achievements & Badges" section with badge grid
- "Citizen Feedback" section with star rating display
- Real-time score loading via JavaScript

### Resident Dashboard Updates
- "Rate Worker" button on resolved complaints
- Star rating modal with 5-star selection
- Optional feedback comment field
- Visual star selection interface

### JavaScript Functions
- `loadPerformanceScorecard()` - Loads and displays worker score
- `loadBadges()` - Displays earned badges
- `loadFeedback()` - Shows average rating
- `openRatingModal(complaintId)` - Opens rating form
- `setRating(rating)` - Updates star selection

---

## 📈 8. Usage Guide

### For BMC Workers

1. **View Your Performance**
   - Navigate to BMC Dashboard
   - Check "Performance Scorecard" card for weekly score
   - Monitor daily progress

2. **Earn Badges**
   - Complete complaints within 24 hours (Fast Responder)
   - Maintain perfect attendance (Green Guardian)
   - Resolve 25+ complaints (Cleanliness Champion)
   - Badges award automatically with notifications

3. **Improve Rating**
   - Residents rate your responses to complaints
   - Aim for 5-star ratings
   - Ratings boost your performance score

### For Residents

1. **Rate Worker Response**
   - View your complaint status
   - When resolved, click "Rate Worker"
   - Select 1-5 stars based on service
   - Optional: Leave feedback comment
   - Submit rating

---

## 🚀 9. Future Enhancements

Potential features to add:
- [ ] Monthly bonus multipliers for consistent performance
- [ ] Leaderboard tiers (Gold, Silver, Bronze)
- [ ] Skill-based badges (e.g., "E-Waste Specialist")
- [ ] Team performance metrics
- [ ] Citizen appreciation rewards
- [ ] Performance predictions/trends
- [ ] Cross-ward comparisons

---

## 📚 10. Testing Endpoints

### Test the Gamification System

```bash
# Get worker scorecard
curl http://localhost:5000/api/worker/2/scorecard

# Get workers leaderboard
curl http://localhost:5000/api/workers/leaderboard

# Get top worker of week
curl http://localhost:5000/api/worker/top-of-week

# Submit feedback rating
curl -X POST http://localhost:5000/complaint/1/rate \
  -d "rating=5&comment=Excellent service!"

# Mark attendance
curl -X POST http://localhost:5000/worker/attendance \
  -d "is_present=1&date=2024-03-01"
```

---

## 📝 Notes

- Scores are calculated automatically when responses are submitted
- Badges are awarded automatically when criteria are met
- Workers receive instant notifications for badge achievements
- Feedback ratings impact performance score calculation
- All data is persisted in SQLite database
- Dashboard sections load dynamically via JavaScript

---

Generated: March 1, 2026
Version: 1.0
