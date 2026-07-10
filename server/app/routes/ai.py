from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.database import get_db, User, Meal, Workout
from app.schemas import DietPlanResponse
from app.security import decode_token

router = APIRouter()

def get_current_user(authorization: str = Header(None), db: Session = Depends(get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        token = authorization.split(" ")[1]
        payload = decode_token(token)
        if payload is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        user = db.query(User).filter(User.email == email).first()
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")

        return user
    except (IndexError, AttributeError):
        raise HTTPException(status_code=401, detail="Invalid token format")

def calculate_tdee(age: int, weight: float, height: float, activity_level: str = "moderate") -> float:
    """Calculate Total Daily Energy Expenditure (TDEE)"""
    if weight == 0 or height == 0:
        return 2000  # Default if no data

    # Mifflin-St Jeor equation for BMR (simplified for both genders average)
    bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5

    # Activity multiplier
    multipliers = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9
    }

    tdee = bmr * multipliers.get(activity_level, 1.55)
    return tdee

def generate_diet_plan(user: User, avg_daily_calories: float, total_workouts: int) -> str:
    """Generate AI-based personalized diet plan"""
    tdee = calculate_tdee(user.age, user.weight or 70, user.height or 170, "moderate")

    plan = f"## Personalized Diet Plan for {user.name}\n\n"
    plan += f"**Your Current Stats:**\n"
    plan += f"- Age: {user.age} years\n"
    plan += f"- Weight: {user.weight or 'Not set'} kg\n"
    plan += f"- Height: {user.height or 'Not set'} cm\n"
    plan += f"- Fitness Goal: {user.fitness_goal.replace('-', ' ').title()}\n\n"

    plan += f"**Analysis:**\n"
    plan += f"- Estimated Daily Calorie Burn (TDEE): {tdee:.0f} cal\n"
    plan += f"- Your Average Daily Intake: {avg_daily_calories:.0f} cal\n"
    plan += f"- Weekly Workouts: {total_workouts}\n\n"

    if user.fitness_goal == "weight-loss":
        target_calories = int(tdee * 0.85)  # 15% deficit
        plan += f"**Weight Loss Recommendations:**\n"
        plan += f"- Target Daily Calories: {target_calories} cal (15% deficit)\n"
        plan += f"- Protein: {int(user.weight * 2.2 if user.weight else 150)} g (maintain muscle)\n"
        plan += f"- Carbs: {int(target_calories * 0.40 / 4)} g\n"
        plan += f"- Fat: {int(target_calories * 0.30 / 9)} g\n"
        plan += f"- Suggested Weekly Deficit: 0.5-1 kg loss\n"

    elif user.fitness_goal == "muscle-gain":
        target_calories = int(tdee * 1.10)  # 10% surplus
        plan += f"**Muscle Gain Recommendations:**\n"
        plan += f"- Target Daily Calories: {target_calories} cal (10% surplus)\n"
        plan += f"- Protein: {int(user.weight * 2.2 if user.weight else 150)} g (essential for muscle)\n"
        plan += f"- Carbs: {int(target_calories * 0.45 / 4)} g (energy for workouts)\n"
        plan += f"- Fat: {int(target_calories * 0.25 / 9)} g\n"
        plan += f"- Focus on resistance training (current: {total_workouts} workouts/week)\n"

    elif user.fitness_goal == "endurance":
        target_calories = int(tdee)
        plan += f"**Endurance Training Recommendations:**\n"
        plan += f"- Target Daily Calories: {target_calories} cal (maintenance)\n"
        plan += f"- Protein: {int(user.weight * 1.6 if user.weight else 110)} g\n"
        plan += f"- Carbs: {int(target_calories * 0.55 / 4)} g (fuel for cardio)\n"
        plan += f"- Fat: {int(target_calories * 0.25 / 9)} g\n"
        plan += f"- Recommended aerobic training frequency: 4-5 times per week\n"

    else:  # maintenance
        target_calories = int(tdee)
        plan += f"**Maintenance Recommendations:**\n"
        plan += f"- Target Daily Calories: {target_calories} cal (maintenance)\n"
        plan += f"- Protein: {int(user.weight * 1.6 if user.weight else 110)} g\n"
        plan += f"- Carbs: {int(target_calories * 0.45 / 4)} g\n"
        plan += f"- Fat: {int(target_calories * 0.30 / 9)} g\n"
        plan += f"- Mix of strength and cardio training: {total_workouts} times per week\n"

    plan += f"\n**AI Tips:**\n"
    if avg_daily_calories > target_calories * 1.1:
        plan += f"⚠️ You're consuming more than recommended. Consider portion control.\n"
    elif avg_daily_calories < target_calories * 0.9:
        plan += f"⚠️ You might be under-eating. Ensure adequate nutrition.\n"
    else:
        plan += f"✓ Your caloric intake is on target!\n"

    if total_workouts < 3:
        plan += f"- Aim for at least 3-4 workouts per week for optimal results.\n"
    elif total_workouts >= 5:
        plan += f"- Great consistency! Ensure proper rest and recovery.\n"

    return plan

@router.post("/generate-diet-plan", response_model=DietPlanResponse)
async def generate_diet_plan_endpoint(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate personalized diet plan using AI"""
    # Get last 7 days of data
    week_ago = datetime.utcnow() - timedelta(days=7)

    meals = db.query(Meal).filter(
        Meal.user_id == current_user.id,
        Meal.date >= week_ago
    ).all()

    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= week_ago
    ).all()

    # Calculate averages
    avg_daily_calories = sum(m.calories for m in meals) / 7 if meals else 0
    total_workouts = len(workouts)

    # Generate plan
    plan = generate_diet_plan(current_user, avg_daily_calories, total_workouts)

    return {
        "plan": plan,
        "recommendations": f"Based on {len(workouts)} workouts and {len(meals)} meals logged this week."
    }

@router.post("/workout-recommendation")
async def get_workout_recommendation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI-powered workout recommendation based on user's history and goals"""
    # Get last 30 days of workout data
    month_ago = datetime.utcnow() - timedelta(days=30)

    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= month_ago
    ).all()

    # Analyze workout patterns
    workout_types = {}
    total_duration = 0
    total_sessions = len(workouts)

    for workout in workouts:
        workout_types[workout.exercise_type] = workout_types.get(workout.exercise_type, 0) + 1
        total_duration += workout.duration

    avg_duration = total_duration / total_sessions if total_sessions > 0 else 0

    # Generate AI recommendation
    recommendation = generate_workout_recommendation(
        current_user, workout_types, total_sessions, avg_duration
    )

    return {
        "recommendation": recommendation,
        "analysis": f"Based on {total_sessions} workouts in the last 30 days"
    }

@router.post("/progress-prediction")
async def get_progress_prediction(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI-powered progress prediction and timeline estimation"""
    # Get all workout and weight data
    workouts = db.query(Workout).filter(Workout.user_id == current_user.id).all()

    # Calculate progress metrics
    total_workouts = len(workouts)
    total_duration = sum(w.duration for w in workouts)
    total_calories = sum(w.calories_burned for w in workouts)

    # Generate prediction
    prediction = generate_progress_prediction(current_user, total_workouts, total_duration, total_calories)

    return {
        "prediction": prediction,
        "current_stats": {
            "total_workouts": total_workouts,
            "total_hours": round(total_duration / 60, 1),
            "total_calories": total_calories
        }
    }

@router.post("/injury-prevention")
async def get_injury_prevention_advice(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI-powered injury prevention and recovery advice"""
    # Get recent workout data
    week_ago = datetime.utcnow() - timedelta(days=7)

    recent_workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= week_ago
    ).all()

    # Analyze workout intensity and patterns
    high_intensity_days = sum(1 for w in recent_workouts if w.intensity == "high")
    consecutive_days = 0

    # Check for overtraining patterns
    advice = generate_injury_prevention_advice(current_user, recent_workouts, high_intensity_days)

    return {
        "advice": advice,
        "risk_level": "low" if high_intensity_days <= 2 else "medium" if high_intensity_days <= 4 else "high"
    }

@router.post("/muscle-balance")
async def get_muscle_balance_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI-powered muscle group balance analysis"""
    # Get recent workout data
    month_ago = datetime.utcnow() - timedelta(days=30)

    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= month_ago
    ).all()

    # Analyze muscle group distribution
    muscle_groups = analyze_muscle_groups(workouts)

    # Generate balance recommendations
    analysis = generate_muscle_balance_recommendations(muscle_groups)

    return {
        "analysis": analysis,
        "muscle_distribution": muscle_groups
    }

@router.post("/recovery-optimization")
async def get_recovery_optimization(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI-powered recovery optimization advice"""
    # Get recent workout and sleep data (assuming we have sleep tracking)
    week_ago = datetime.utcnow() - timedelta(days=7)

    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= week_ago
    ).all()

    # Calculate recovery needs
    total_intensity = sum(w.intensity_score for w in workouts if hasattr(w, 'intensity_score'))
    workout_days = len(set(w.date.date() for w in workouts))

    # Generate recovery plan
    recovery_plan = generate_recovery_optimization(current_user, workouts, workout_days)

    return {
        "recovery_plan": recovery_plan,
        "recovery_score": min(100, max(0, 100 - (total_intensity * 2)))
    }

def generate_workout_recommendation(user: User, workout_types: dict, total_sessions: int, avg_duration: float) -> str:
    """Generate AI-powered workout recommendations"""
    recommendation = f"## 🤖 AI Workout Recommendation for {user.name}\n\n"

    # Analyze current patterns
    most_common = max(workout_types.keys(), key=lambda k: workout_types[k]) if workout_types else "general"

    recommendation += f"**Your Current Pattern:**\n"
    recommendation += f"- Most frequent workout: {most_common.title()}\n"
    recommendation += f"- Weekly sessions: {total_sessions}\n"
    recommendation += f"- Average duration: {avg_duration:.0f} minutes\n\n"

    # Goal-based recommendations
    if user.fitness_goal == "weight-loss":
        recommendation += f"**🎯 Weight Loss Focus:**\n"
        recommendation += f"- **HIIT Cardio**: 3-4 sessions/week (20-30 min)\n"
        recommendation += f"- **Strength Training**: 2-3 sessions/week (45-60 min)\n"
        recommendation += f"- **Active Recovery**: Walking or yoga on rest days\n"
        recommendation += f"- **Progressive Overload**: Increase intensity every 2 weeks\n\n"

    elif user.fitness_goal == "muscle-gain":
        recommendation += f"**💪 Muscle Building Focus:**\n"
        recommendation += f"- **Compound Lifts**: Squats, Deadlifts, Bench Press (3x/week)\n"
        recommendation += f"- **Progressive Overload**: Increase weight/reps weekly\n"
        recommendation += f"- **Recovery**: 48-72 hours between muscle groups\n"
        recommendation += f"- **Nutrition**: 1.6-2.2g protein per kg bodyweight\n\n"

    elif user.fitness_goal == "endurance":
        recommendation += f"**🏃 Endurance Focus:**\n"
        recommendation += f"- **Long Cardio**: 45-90 min sessions 3-4x/week\n"
        recommendation += f"- **Zone 2 Training**: 60-70% max heart rate\n"
        recommendation += f"- **Hill Workouts**: Build strength and power\n"
        recommendation += f"- **Recovery Runs**: Easy pace sessions\n\n"

    else:  # maintenance
        recommendation += f"**⚖️ Maintenance Focus:**\n"
        recommendation += f"- **Mixed Training**: Cardio + Strength balance\n"
        recommendation += f"- **Consistency**: 3-4 sessions per week\n"
        recommendation += f"- **Variety**: Rotate exercises to prevent boredom\n\n"

    # AI Insights
    if total_sessions < 3:
        recommendation += f"⚠️ **AI Insight**: You're under-training. Aim for 3-5 sessions/week for optimal results.\n\n"
    elif total_sessions > 6:
        recommendation += f"⚠️ **AI Insight**: High training frequency detected. Ensure adequate recovery to prevent overtraining.\n\n"

    if avg_duration < 30:
        recommendation += f"💡 **AI Tip**: Consider longer sessions (45-60 min) for better results.\n\n"

    return recommendation

def generate_progress_prediction(user: User, total_workouts: int, total_duration: int, total_calories: int) -> str:
    """Generate AI-powered progress predictions"""
    prediction = f"## 🔮 AI Progress Prediction for {user.name}\n\n"

    # Calculate current metrics
    weeks_active = max(1, total_workouts / 3)  # Assuming 3 workouts/week average
    avg_calories_per_workout = total_calories / total_workouts if total_workouts > 0 else 0

    prediction += f"**Current Performance:**\n"
    prediction += f"- Total Workouts: {total_workouts}\n"
    prediction += f"- Training Duration: {total_duration // 60} hours {total_duration % 60} minutes\n"
    prediction += f"- Calories Burned: {total_calories:,}\n"
    prediction += f"- Average per Workout: {avg_calories_per_workout:.0f} calories\n\n"

    # Goal-based predictions
    if user.fitness_goal == "weight-loss":
        weekly_loss = 0.5  # kg per week (sustainable rate)
        monthly_projection = weekly_loss * 4
        prediction += f"**🎯 Weight Loss Projection:**\n"
        prediction += f"- Sustainable Rate: 0.5 kg/week\n"
        prediction += f"- 1 Month: {monthly_projection:.1f} kg loss\n"
        prediction += f"- 3 Months: {monthly_projection * 3:.1f} kg loss\n"
        prediction += f"- 6 Months: {monthly_projection * 6:.1f} kg loss\n\n"

    elif user.fitness_goal == "muscle-gain":
        weekly_gain = 0.25  # kg per week (realistic rate)
        monthly_gain = weekly_gain * 4
        prediction += f"**💪 Muscle Gain Projection:**\n"
        prediction += f"- Realistic Rate: {weekly_gain:.2f} kg/week\n"
        prediction += f"- 1 Month: {monthly_gain:.2f} kg gain\n"
        prediction += f"- 3 Months: {monthly_gain * 3:.2f} kg gain\n"
        prediction += f"- 6 Months: {monthly_gain * 6:.2f} kg gain\n\n"

    elif user.fitness_goal == "endurance":
        prediction += f"**🏃 Endurance Improvement Projection:**\n"
        prediction += f"- 1 Month: 15-25% improvement in endurance metrics\n"
        prediction += f"- 3 Months: 30-40% improvement in performance\n"
        prediction += f"- 6 Months: Significant cardiovascular adaptation\n\n"

    # AI Timeline Estimation
    if total_workouts < 10:
        prediction += f"**📅 Timeline to Results:**\n"
        prediction += f"- Beginner Phase: 4-6 weeks (building foundation)\n"
        prediction += f"- Adaptation Phase: 8-12 weeks (noticeable changes)\n"
        prediction += f"- Results Phase: 3-6 months (significant progress)\n\n"
    elif total_workouts < 50:
        prediction += f"**📅 Timeline to Results:**\n"
        prediction += f"- Intermediate Phase: 2-4 weeks (continued progress)\n"
        prediction += f"- Advanced Phase: 1-3 months (accelerated gains)\n"
        prediction += f"- Peak Performance: 6+ months (optimal results)\n\n"

    # AI Confidence Level
    confidence = min(95, max(60, total_workouts * 2))
    prediction += f"**🎯 AI Confidence Level: {confidence}%**\n"
    prediction += f"Based on {total_workouts} workouts and consistent training patterns.\n\n"

    return prediction

def generate_injury_prevention_advice(user: User, recent_workouts: list, high_intensity_days: int) -> str:
    """Generate AI-powered injury prevention advice"""
    advice = f"## 🛡️ AI Injury Prevention Analysis for {user.name}\n\n"

    # Risk Assessment
    risk_factors = []

    if high_intensity_days >= 4:
        risk_factors.append("High training frequency")
    if len(recent_workouts) > 5:
        risk_factors.append("Limited rest days")
    if not any(w.exercise_type in ['yoga', 'stretching', 'mobility'] for w in recent_workouts):
        risk_factors.append("No mobility work")

    advice += f"**Risk Assessment:**\n"
    if not risk_factors:
        advice += f"✅ **Low Risk** - Your training pattern shows good balance and recovery.\n\n"
    else:
        advice += f"⚠️ **Medium Risk** - {len(risk_factors)} potential risk factors identified:\n"
        for factor in risk_factors:
            advice += f"  • {factor}\n"
        advice += f"\n"

    # Prevention Strategies
    advice += f"**🛡️ Prevention Strategies:**\n\n"

    advice += f"**1. Warm-up Protocol:**\n"
    advice += f"- 5-10 minutes dynamic stretching\n"
    advice += f"- Joint mobility exercises\n"
    advice += f"- Light cardio activation\n\n"

    advice += f"**2. Recovery Practices:**\n"
    advice += f"- Foam rolling or massage\n"
    advice += f"- Active recovery on rest days\n"
    advice += f"- 7-9 hours sleep nightly\n"
    advice += f"- Proper nutrition and hydration\n\n"

    advice += f"**3. Training Balance:**\n"
    advice += f"- Alternate high/low intensity days\n"
    advice += f"- Include mobility work 2-3x/week\n"
    advice += f"- Progressive overload (max 10% increase/week)\n"
    advice += f"- Listen to your body - rest when needed\n\n"

    # Specific Recommendations
    if user.fitness_goal == "weight-loss":
        advice += f"**🎯 Weight Loss Specific:**\n"
        advice += f"- Combine cardio with strength training\n"
        advice += f"- Include joint-friendly exercises\n"
        advice += f"- Monitor for overuse injuries\n\n"

    elif user.fitness_goal == "muscle-gain":
        advice += f"**💪 Muscle Building Specific:**\n"
        advice += f"- Focus on proper form over heavy weights\n"
        advice += f"- Include antagonist muscle training\n"
        advice += f"- Allow 48-72 hours recovery between sessions\n\n"

    # AI Monitoring
    advice += f"**🤖 AI Monitoring:**\n"
    advice += f"- Track workout consistency\n"
    advice += f"- Monitor for pain vs. normal muscle soreness\n"
    advice += f"- Adjust training based on recovery indicators\n\n"

    return advice

def analyze_muscle_groups(workouts: list) -> dict:
    """Analyze muscle group distribution from workouts"""
    muscle_groups = {
        'chest': 0, 'back': 0, 'shoulders': 0, 'arms': 0,
        'legs': 0, 'core': 0, 'cardio': 0
    }

    for workout in workouts:
        exercise = workout.exercise_type.lower()

        # Categorize exercises by muscle groups
        if any(word in exercise for word in ['push', 'bench', 'chest', 'pec']):
            muscle_groups['chest'] += 1
        elif any(word in exercise for word in ['pull', 'row', 'back', 'lat']):
            muscle_groups['back'] += 1
        elif any(word in exercise for word in ['shoulder', 'press', 'deltoid']):
            muscle_groups['shoulders'] += 1
        elif any(word in exercise for word in ['bicep', 'tricep', 'curl', 'extension', 'arm']):
            muscle_groups['arms'] += 1
        elif any(word in exercise for word in ['squat', 'lunge', 'leg', 'quad', 'hamstring', 'calf']):
            muscle_groups['legs'] += 1
        elif any(word in exercise for word in ['plank', 'crunch', 'core', 'abs']):
            muscle_groups['core'] += 1
        elif any(word in exercise for word in ['cardio', 'run', 'bike', 'elliptical', 'treadmill']):
            muscle_groups['cardio'] += 1

    return muscle_groups

def generate_muscle_balance_recommendations(muscle_groups: dict) -> str:
    """Generate muscle balance analysis and recommendations"""
    analysis = f"## ⚖️ AI Muscle Balance Analysis\n\n"

    # Calculate balance scores
    total_workouts = sum(muscle_groups.values())
    if total_workouts == 0:
        return analysis + "No workout data available for analysis."

    # Find imbalances
    avg_workouts = total_workouts / len(muscle_groups)
    imbalances = []

    for muscle, count in muscle_groups.items():
        percentage = (count / total_workouts) * 100
        if percentage < 10 and muscle != 'cardio':  # Cardio can be lower
            imbalances.append(f"Undertrained: {muscle.title()} ({percentage:.1f}%)")
        elif percentage > 25:
            imbalances.append(f"Overtrained: {muscle.title()} ({percentage:.1f}%)")

    analysis += f"**Muscle Group Distribution:**\n"
    for muscle, count in muscle_groups.items():
        percentage = (count / total_workouts) * 100
        analysis += f"- {muscle.title()}: {count} workouts ({percentage:.1f}%)\n"
    analysis += f"\n"

    if imbalances:
        analysis += f"**⚠️ Imbalances Detected:**\n"
        for imbalance in imbalances:
            analysis += f"- {imbalance}\n"
        analysis += f"\n"
    else:
        analysis += f"**✅ Good Balance:** Your training shows well-balanced muscle development!\n\n"

    # Recommendations
    analysis += f"**💡 AI Recommendations:**\n\n"

    # Check for undertrained areas
    undertrained = [m for m, c in muscle_groups.items() if c < avg_workouts * 0.7 and m != 'cardio']
    if undertrained:
        analysis += f"**Focus Areas to Develop:**\n"
        for muscle in undertrained:
            if muscle == 'chest':
                analysis += f"- **Chest**: Add push-ups, bench press, chest flyes\n"
            elif muscle == 'back':
                analysis += f"- **Back**: Add rows, pull-ups, deadlifts\n"
            elif muscle == 'shoulders':
                analysis += f"- **Shoulders**: Add overhead press, lateral raises\n"
            elif muscle == 'arms':
                analysis += f"- **Arms**: Add bicep curls, tricep extensions\n"
            elif muscle == 'legs':
                analysis += f"- **Legs**: Add squats, lunges, calf raises\n"
            elif muscle == 'core':
                analysis += f"- **Core**: Add planks, crunches, Russian twists\n"
        analysis += f"\n"

    # Weekly balance recommendation
    analysis += f"**📅 Weekly Balance Plan:**\n"
    analysis += f"- **Push Day**: Chest, Shoulders, Triceps\n"
    analysis += f"- **Pull Day**: Back, Biceps\n"
    analysis += f"- **Leg Day**: Quads, Hamstrings, Calves\n"
    analysis += f"- **Core/Cardio Day**: Abs, Cardio work\n\n"

    analysis += f"**🎯 Balance Benefits:**\n"
    analysis += f"- Reduced injury risk\n"
    analysis += f"- Better overall strength\n"
    analysis += f"- Improved posture and aesthetics\n"
    analysis += f"- Enhanced athletic performance\n\n"

    return analysis

def generate_recovery_optimization(user: User, workouts: list, workout_days: int) -> str:
    """Generate AI-powered recovery optimization plan"""
    recovery_plan = f"## 🔄 AI Recovery Optimization for {user.name}\n\n"

    # Calculate recovery needs
    total_intensity = sum(getattr(w, 'intensity_score', 5) for w in workouts)
    avg_intensity = total_intensity / len(workouts) if workouts else 0

    recovery_plan += f"**Training Load Analysis:**\n"
    recovery_plan += f"- Workout Days/Week: {workout_days}\n"
    recovery_plan += f"- Average Intensity: {avg_intensity:.1f}/10\n"
    recovery_plan += f"- Recovery Days Needed: {max(1, workout_days // 2)}\n\n"

    # Recovery Strategies
    recovery_plan += f"**🛏️ Daily Recovery Essentials:**\n\n"

    recovery_plan += f"**1. Sleep Optimization:**\n"
    recovery_plan += f"- Target: 7-9 hours per night\n"
    recovery_plan += f"- Consistent sleep schedule\n"
    recovery_plan += f"- Cool, dark sleeping environment\n\n"

    recovery_plan += f"**2. Nutrition for Recovery:**\n"
    recovery_plan += f"- Protein: 1.6-2.2g per kg bodyweight\n"
    recovery_plan += f"- Complex carbs for glycogen replenishment\n"
    recovery_plan += f"- Healthy fats for hormone production\n"
    recovery_plan += f"- Hydration: 3-4 liters water daily\n\n"

    recovery_plan += f"**3. Active Recovery Techniques:**\n"
    if workout_days >= 4:
        recovery_plan += f"- Light walking or swimming\n"
        recovery_plan += f"- Yoga or mobility work\n"
        recovery_plan += f"- Foam rolling and stretching\n"
        recovery_plan += f"- Massage or self-myofascial release\n\n"
    else:
        recovery_plan += f"- Rest or very light activity\n"
        recovery_plan += f"- Focus on mobility and flexibility\n\n"

    # Weekly Recovery Plan
    recovery_plan += f"**📅 Weekly Recovery Schedule:**\n"
    recovery_plan += f"- **Post-Workout**: Protein shake within 30 minutes\n"
    recovery_plan += f"- **Daily**: 10-15 minutes stretching\n"
    recovery_plan += f"- **Weekly**: 1 full rest day\n"
    recovery_plan += f"- **Monthly**: Deload week (reduced intensity)\n\n"

    # AI Insights
    if workout_days > 5:
        recovery_plan += f"**⚠️ AI Alert:** High training frequency detected!\n"
        recovery_plan += f"- Prioritize recovery to prevent overtraining\n"
        recovery_plan += f"- Consider adding more rest days\n"
        recovery_plan += f"- Monitor for signs of fatigue\n\n"

    elif avg_intensity > 7:
        recovery_plan += f"**💡 AI Insight:** High intensity training requires extra recovery:\n"
        recovery_plan += f"- Extend rest periods between sets\n"
        recovery_plan += f"- Focus on quality nutrition\n"
        recovery_plan += f"- Consider longer warm-up/cool-down\n\n"

    # Recovery Score
    recovery_score = min(100, max(0, 100 - (total_intensity * 2)))
    recovery_plan += f"**📊 Recovery Readiness Score: {recovery_score}%**\n"
    if recovery_score > 80:
        recovery_plan += f"✅ Excellent recovery status - maintain current habits!\n"
    elif recovery_score > 60:
        recovery_plan += f"⚠️ Good but could be better - focus on sleep and nutrition.\n"
    else:
        recovery_plan += f"🔴 Needs improvement - prioritize recovery immediately.\n"

    return recovery_plan

@router.get("/recommendations")
async def get_ai_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-powered recommendations for fitness improvement"""
    week_ago = datetime.utcnow() - timedelta(days=7)

    meals = db.query(Meal).filter(
        Meal.user_id == current_user.id,
        Meal.date >= week_ago
    ).all()

    workouts = db.query(Workout).filter(
        Workout.user_id == current_user.id,
        Workout.date >= week_ago
    ).all()

    recommendations = {
        "cardio_recommendation": "",
        "protein_intake": "",
        "hydration_note": "",
        "next_workout": ""
    }

    if not workouts or len(workouts) < 3:
        recommendations["cardio_recommendation"] = "🏃 Try to include more cardio workouts for cardiovascular health."

    if workouts:
        high_intensity = len([w for w in workouts if w.intensity == "high"])
        recommendations["next_workout"] = f"You've done {high_intensity} high-intensity workouts this week. Consider a recovery day or low-intensity workout."

    avg_protein = sum(m.protein for m in meals) / len(meals) if meals else 0
    if avg_protein < 30:
        recommendations["protein_intake"] = "🥗 Consider increasing protein intake for better muscle recovery. Aim for 1.6-2.2g per kg of body weight."

    recommendations["hydration_note"] = "💧 Remember to drink at least 8-10 glasses of water daily, more on workout days."

    return recommendations
