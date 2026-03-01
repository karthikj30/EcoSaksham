# 🎯 Daily Achievement Badges - Implementation Guide

## Overview
Daily Achievement Badges are automatic, earned-daily badges that reset each day. They provide real-time motivation for BMC workers to complete tasks and deliver excellent service throughout the day.

---

## 🏆 Daily Badges Implemented

### 1. **Daily Fast Responder** ⚡
- **Emoji**: ⚡
- **Criteria**: Resolved at least 1 complaint **within the same day it was created**
- **Points**: Awarded once per day
- **Trigger**: When worker responds to and resolves a complaint on the same day it was created

### 2. **Task Completion Star** ⭐
- **Emoji**: ⭐
- **Criteria**: Completed all assigned tasks for the day (no pending complaints assigned to worker)
- **Points**: Awarded once per day
- **Trigger**: When worker has resolved at least 1 complaint AND has 0 pending assignments

### 3. **Clean Day Champion** 🧹
- **Emoji**: 🧹
- **Criteria**: Handled **3+ waste-related complaints** in one day
- **Categories Counted**: garbage, littering, ewaste, drainage
- **Points**: Awarded once per day
- **Trigger**: When worker responds to 3 or more waste-category complaints in a single day

### 4. **Citizen Smile Badge** 😊
- **Emoji**: 😊
- **Criteria**: Received a **5-star rating** from a citizen **today**
- **Points**: At least 1 five-star feedback rating
- **Trigger**: When a citizen submits a 5-star rating for the worker's complaint response

### 5. **Zero Pending Day** ✅
- **Emoji**: ✅
- **Criteria**: **Clear all pending complaints** at end of day (no pending status complaints)
- **Points**: Awarded once per day
- **Trigger**: When all complaints assigned to worker have been resolved or are in-progress (zero pending)

---

## 🗄️ Database Schema

### `daily_badges` Table
Stores badge definitions (auto-seeded during initialization).

```sql
CREATE TABLE daily_badges (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE,
    emoji           TEXT NOT NULL,
    description     TEXT NOT NULL,
    award_condition TEXT NOT NULL,
    created         TEXT DEFAULT CURRENT_TIMESTAMP
);
```

**Seeded Data:**
- Daily Fast Responder
- Task Completion Star
- Clean Day Champion
- Citizen Smile Badge
- Zero Pending Day

### `worker_daily_badges` Table
Records which badges a worker earned on which date.

```sql
CREATE TABLE worker_daily_badges (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id       INTEGER NOT NULL,
    badge_id        INTEGER NOT NULL,
    badge_date      TEXT NOT NULL,
    earned_at       TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(worker_id, badge_id, badge_date),
    FOREIGN KEY(worker_id) REFERENCES users(id),
    FOREIGN KEY(badge_id) REFERENCES daily_badges(id)
);
```

---

## 🔧 Backend Implementation

### Helper Functions

#### `award_daily_badge(db, worker_id, badge_name, badge_date=None)`
Awards a specific daily badge to a worker for a date (prevents duplicates).

```python
award_daily_badge(db, worker_id, "Daily Fast Responder")
```

#### `get_today_daily_badges(db, worker_id, check_date=None)`
Retrieves all daily badges earned by a worker for a specific date.

```python
badges = get_today_daily_badges(db, worker_id)
# Returns: [{"id": 1, "name": "Daily Fast Responder", "emoji": "⚡", ...}, ...]
```

#### `check_and_award_daily_badges(db, worker_id, check_date=None)`
Checks all 5 badge criteria and awards applicable badges for the day.

**Called automatically when:**
- Worker submits a response to a complaint
- Worker updates complaint status
- Worker receives citizen feedback

```python
check_and_award_daily_badges(db, worker_id)
```

#### `get_daily_badges_summary(db, worker_id)`
Returns today's badges + stats for dashboard display.

```python
summary = get_daily_badges_summary(db, worker_id)
# Returns: {
#   "badges": [badge1, badge2, ...],
#   "stats": {
#     "resolved_today": 2,
#     "in_progress_today": 1,
#     "pending_today": 0,
#     "total_responses_today": 3
#   }
# }
```

---

## 🌐 API Endpoints

### Get Worker's Today's Daily Badges
```
GET /api/worker/<worker_id>/daily-badges
```

**Response:**
```json
{
  "badges": [
    {
      "id": 1,
      "name": "Daily Fast Responder",
      "emoji": "⚡",
      "description": "Resolved at least 1 complaint within the same day",
      "award_condition": "same_day_resolution"
    }
  ],
  "stats": {
    "resolved_today": 2,
    "in_progress_today": 1,
    "pending_today": 0,
    "total_responses_today": 3
  }
}
```

### Check and Award Daily Badges
```
POST /api/worker/<worker_id>/check-daily-badges
Authorization: BMC Worker or NGO
```

**Response:**
```json
{
  "status": "checked",
  "summary": {
    "badges": [...],
    "stats": {...}
  }
}
```

---

## 🎨 Frontend Components

### BMC Dashboard Card
A new gradient card "Today's Daily Achievements" is displayed in the right column of the BMC dashboard.

**Card Features:**
- **Gradient Background**: Pink to Red (stands out from other cards)
- **Dynamic Badge Display**: Shows earned badges with emoji and name
- **Auto-Refresh**: Updates every 30 seconds
- **Stats Row**: Shows Today's resolved, in-progress, pending, total responses
- **Empty State**: Motivational message when no badges earned yet

**Layout:**
```
🎯 Today's Daily Achievements (Card Header)
├── Badge Items (3 columns on desktop)
│   ├── Badge Emoji (large)
│   ├── Badge Name
│   └── ✓ Earned Badge
├── Stats Row (4 stats)
│   ├── Resolved Today
│   ├── Total Responses
│   ├── In Progress
│   └── Pending
```

**JavaScript Function:**
```javascript
loadDailyBadges() {
  // Fetches /api/worker/{userId}/daily-badges
  // Renders badges and stats
  // Auto-refreshes every 30 seconds
}
```

---

## 🔄 Auto-Award Logic

### When Badges Are Automatically Checked

1. **After Complaint Response**
   - Worker submits a response to a complaint
   - `respond_complaint()` function calls `check_and_award_daily_badges()`
   - All 5 criteria are evaluated

2. **After Citizen Feedback**
   - Citizen submits a 5-star rating
   - `rate_complaint()` function calls `check_and_award_daily_badges()`
   - "Citizen Smile Badge" is checked and awarded if applicable

### Award Conditions Check Order

```python
def check_and_award_daily_badges(db, worker_id, check_date):
    # 1. Fast Responder: 1+ same-day resolution
    if same_day_resolutions >= 1:
        award_daily_badge(db, worker_id, "Daily Fast Responder", check_date)
    
    # 2. Task Completion Star: 0 pending + 1+ resolution
    if pending_count == 0 and fast_count > 0:
        award_daily_badge(db, worker_id, "Task Completion Star", check_date)
    
    # 3. Clean Day Champion: 3+ waste-category responses
    if waste_responses >= 3:
        award_daily_badge(db, worker_id, "Clean Day Champion", check_date)
    
    # 4. Citizen Smile Badge: 1+ five-star rating today
    if five_star_ratings >= 1:
        award_daily_badge(db, worker_id, "Citizen Smile Badge", check_date)
    
    # 5. Zero Pending Day: All complaints resolved/in-progress
    if pending_count == 0:
        award_daily_badge(db, worker_id, "Zero Pending Day", check_date)
```

---

## 📊 Data Storage

### Example: Day's Badge Records

**Worker ID 2 - March 1, 2026**

| badge_id | badge_name | badge_date | earned_at |
|----------|-----------|-----------|-----------|
| 1 | Daily Fast Responder | 2026-03-01 | 2026-03-01 10:15:30 |
| 3 | Clean Day Champion | 2026-03-01 | 2026-03-01 14:45:00 |
| 4 | Citizen Smile Badge | 2026-03-01 | 2026-03-01 16:20:15 |

**Next Day (March 2)** - Previous day's badges don't carry over (they're separate records with different badge_date)

| badge_id | badge_name | badge_date | earned_at |
|----------|-----------|-----------|-----------|
| 2 | Task Completion Star | 2026-03-02 | 2026-03-02 09:30:45 |

---

## 🎯 Worker Motivation Features

### What Badges Encourage
1. **Daily Fast Responder** → Quick complaint resolution
2. **Task Completion Star** → Clearing all pending items
3. **Clean Day Champion** → Focus on waste management
4. **Citizen Smile Badge** → Quality customer service
5. **Zero Pending Day** → Efficient workflow management

### Dashboard Visibility
- Large, colorful card at the top of right column
- Auto-refreshes, so badges appear instantly when earned
- Stats show progress toward other badges in real-time
- Notification sent when badge is earned (with 🎉 emoji)

---

## 📱 Implementation Details

### Auto-Refresh Mechanism
```javascript
// Loads daily badges on page load
loadDailyBadges();

// Refreshes every 30 seconds
setInterval(loadDailyBadges, 30000);
```

### Empty State Messaging
When no badges earned yet:
```
⚠️ Keep Going!
Complete tasks to earn daily badges. Start by resolving complaints!
+ Stats showing 0 for all metrics
```

### Loading State
Shows spinner while fetching badges from API:
```html
<div class="spinner-border spinner-border-sm">
  <span class="visually-hidden">Loading...</span>
</div>
```

---

## 🔗 Integration with Other Features

### Interaction with Weekly Badges
- Daily badges are **separate** from weekly badges
- Daily badges reset each day
- Weekly badges accumulate over time
- Both display on dashboard

### Interaction with Performance Scorecard
- Daily badge stats feed into performance calculations
- Resolved complaints → affect daily score
- Perfect days → contribute to Green Guardian badge (weekly)

### Notification System
When a badge is earned:
```
🎉 Daily Achievement: '[Badge Name]' earned today!
(Appears in notifications center)
```

---

## 🧪 Testing Checklist

### Manual Testing Steps

1. **Daily Fast Responder**
   - Create a complaint
   - Log in as BMC worker
   - Respond and resolve same day
   - Verify badge appears in "Today's Daily Achievements"

2. **Task Completion Star**
   - Assign multiple complaints to worker
   - Resolve all but leave some pending
   - Resolve all complaints (0 pending)
   - Check badge earned

3. **Clean Day Champion**
   - Create 3+ waste-category complaints (garbage, ewaste, drainage, littering)
   - Have worker respond to all
   - Verify badge earned

4. **Citizen Smile Badge**
   - Resolve a complaint
   - Rate worker with 5 stars
   - Verify badge appears immediately

5. **Zero Pending Day**
   - Have all complaints in resolved/in-progress status
   - Verify badge earned

### API Testing
```bash
# Get daily badges for worker 2
curl http://localhost:5000/api/worker/2/daily-badges

# Check and award badges (manual trigger)
curl -X POST http://localhost:5000/api/worker/2/check-daily-badges \
  -H "Cookie: session=..." 
```

---

## 📋 FAQ

**Q: Do daily badges carry over to the next day?**
A: No, they reset each day. Each date has its own set of badges. This encourages consistent daily performance.

**Q: Can a worker earn the same badge twice in one day?**
A: No, the database UNIQUE constraint prevents duplicate (worker_id, badge_id, badge_date) combinations.

**Q: What happens if criteria is met but badge not awarded?**
A: Badges are checked automatically when:
- Worker responds to complaints
- Worker receives citizen feedback
But can also be manually checked via POST /api/worker/{id}/check-daily-badges

**Q: How do daily badges affect the performance score?**
A: Through the underlying stats - resolved complaints and feedback ratings contribute to the weekly performance score.

**Q: Can NGO users see daily badges?**
A: Yes, NGO users can view the check-daily-badges endpoint for workers they oversee.

---

## 🚀 Deployment Notes

- Daily badges tables are created automatically on app initialization
- Badge definitions are seeded on first run
- No manual database migration needed
- Safe for production (uses INSERT OR IGNORE patterns)

---

## 📚 Related Documentation

- See [GAMIFICATION_FEATURES.md](GAMIFICATION_FEATURES.md) for weekly badges
- See [app.py](app.py) for complete implementation

Generated: March 1, 2026
Version: 1.0
