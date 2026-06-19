import streamlit as st
import pandas as pd

st.set_page_config(page_title="AI Health & Diet Planner", page_icon="💪", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: radial-gradient(ellipse at 20% 10%, #0c2a3a 0%, #080f1a 55%); }
section[data-testid="stSidebar"] { background: rgba(0,0,0,0.55); border-right: 1px solid rgba(255,255,255,0.10); }
section[data-testid="stSidebar"] * { color: #f1f5f9 !important; }
h1, h2, h3, h4, p, label, div, span { color: #f1f5f9; }
div[data-testid="stMetric"] { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.10); border-radius: 16px; padding: 18px !important; text-align: center; }
.stButton > button { background: linear-gradient(135deg, #0ea5e9, #38bdf8); color: white; border: none; border-radius: 10px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

def init():
    defaults = {"logged_in": False, "step": 0, "name": "", "age": 22, "height": 170, "weight": 70, "blood_group": "O+", "goal": "Lose Weight"}
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init()

DIET = {
    "Lose Weight": {
        "color": "#38bdf8", "icon": "📉",
        "cal_fn": lambda w: int(w * 30 - 500),
        "meals": [
            ("🌅 Breakfast", ["Oatmeal with berries", "2 boiled eggs", "Green tea"]),
            ("🍎 Mid-Morning", ["Apple or banana", "A handful of almonds"]),
            ("☀️ Lunch", ["Grilled chicken / paneer 150g", "Brown rice half cup", "Mixed salad"]),
            ("🌆 Evening", ["Sprouts chaat", "Black coffee or green tea"]),
            ("🌙 Dinner", ["Steamed fish / tofu", "Stir-fried vegetables", "1 roti"]),
        ],
        "tips": ["Cut sugar and fried food", "Eat slowly - 20 minute rule", "Sleep 7-8 hrs for fat loss"],
        "workout": [
            ("🏃 Cardio", "30 min", "Running, cycling, or jumping rope"),
            ("🚶 Walk", "20 min", "Brisk walk burns fat without stressing joints"),
            ("💪 Pushups", "3 x 15 reps", "Full-body activation, no equipment"),
            ("🦵 Squats", "3 x 20 reps", "Biggest muscle = biggest calorie burn"),
            ("🧘 Core Work", "15 min", "Planks, crunches, leg raises"),
        ],
    },
    "Maintain Weight": {
        "color": "#4ade80", "icon": "⚖️",
        "cal_fn": lambda w: int(w * 30),
        "meals": [
            ("🌅 Breakfast", ["Whole-grain toast + peanut butter", "1 banana", "Milk or curd"]),
            ("🍎 Mid-Morning", ["Mixed nuts", "Seasonal fruit"]),
            ("☀️ Lunch", ["Dal + 2 rotis", "Rice 1 cup", "Salad + curd"]),
            ("🌆 Evening", ["Roasted chana or makhana", "Tea or black coffee"]),
            ("🌙 Dinner", ["Paneer / chicken curry", "2 rotis or rice", "Sabzi + salad"]),
        ],
        "tips": ["Keep meal timings consistent", "Hydrate well - 2.5 L minimum", "Balance carbs protein and fats"],
        "workout": [
            ("🚶 Daily Walk", "30 min", "Simplest habit biggest long-term payoff"),
            ("🧘 Yoga/Stretch", "20 min", "Flexibility and mobility for longevity"),
            ("❤️ Moderate Cardio", "20 min 3x/wk", "Keeps heart strong"),
            ("💪 Light Resistance", "2x/week", "Maintain muscle tone and bone density"),
            ("🤸 Mobility Work", "10 min daily", "Joint health most underrated investment"),
        ],
    },
    "Gain Weight": {
        "color": "#fb923c", "icon": "📈",
        "cal_fn": lambda w: int(w * 30 + 500),
        "meals": [
            ("🌅 Breakfast", ["4 whole eggs scrambled", "Peanut butter toast x2", "Full-fat milk 300 ml"]),
            ("🍎 Mid-Morning", ["Banana + dry fruits", "Protein shake optional"]),
            ("☀️ Lunch", ["Chicken / paneer 200g", "Rice 1.5 cups", "Dal + roti + ghee"]),
            ("🌆 Evening", ["Sweet potato chaat", "Whole milk or lassi"]),
            ("🌙 Dinner", ["Paneer / mutton gravy", "3-4 rotis with ghee", "Kheer or fruit custard"]),
        ],
        "tips": ["Eat every 3 hours", "Add ghee and healthy fats", "Lift weights to build muscle not just fat"],
        "workout": [
            ("🏋️ Weight Training", "5 days/week", "Compound lifts bench deadlift squat"),
            ("💪 Pushups/Pullups", "4 x 12 reps", "Upper body mass foundation"),
            ("🦵 Leg Press/Squats", "4 x 10 reps", "Heavy legs = more muscle everywhere"),
            ("🥤 Post-Workout", "Within 30 min", "Protein + carbs shake right after gym"),
            ("😴 Sleep", "7-9 hrs", "Muscle is built while you sleep"),
        ],
    },
}

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

def onboarding():
    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown("<div style='text-align:center;font-size:48px'>💪</div>", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align:center'>Health Planner</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:rgba(255,255,255,0.45)'>Your personal health companion</p>", unsafe_allow_html=True)

        step = st.session_state.step

        if step == 0:
            st.markdown("### Step 1 — Basic Info")
            st.session_state.name = st.text_input("Your Name", value=st.session_state.name, placeholder="e.g. Rahul")
            st.session_state.age = st.number_input("Age", 10, 100, st.session_state.age)
            st.session_state.height = st.slider("Height (cm)", 100, 250, st.session_state.height)
            st.session_state.weight = st.slider("Weight (kg)", 30, 200, st.session_state.weight)
            if st.button("Continue →", use_container_width=True):
                if st.session_state.name.strip():
                    st.session_state.step = 1
                    st.rerun()
                else:
                    st.warning("Please enter your name.")

        elif step == 1:
            st.markdown("### Step 2 — Blood Group")
            st.session_state.blood_group = st.radio("Blood Group", BLOOD_GROUPS, index=BLOOD_GROUPS.index(st.session_state.blood_group), horizontal=True, label_visibility="collapsed")
            st.info("Your blood group helps tailor nutrition recommendations.")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("← Back", use_container_width=True):
                    st.session_state.step = 0; st.rerun()
            with c2:
                if st.button("Continue →", use_container_width=True):
                    st.session_state.step = 2; st.rerun()

        elif step == 2:
            st.markdown("### Step 3 — Your Goal")
            goal_choice = st.radio("Goal", ["📉 Lose Weight", "⚖️ Maintain Weight", "📈 Gain Weight"], label_visibility="collapsed")
            st.session_state.goal = goal_choice.split(" ", 1)[1]
            c1, c2 = st.columns(2)
            with c1:
                if st.button("← Back", use_container_width=True):
                    st.session_state.step = 1; st.rerun()
            with c2:
                if st.button("Let's Go 💪", use_container_width=True):
                    st.session_state.logged_in = True; st.rerun()

def main_app():
    name = st.session_state.name
    age = st.session_state.age
    height = st.session_state.height
    weight = st.session_state.weight
    bg = st.session_state.blood_group
    goal = st.session_state.goal
    plan = DIET[goal]

    bmi = weight / (height / 100) ** 2
    bmi_label = "Underweight" if bmi < 18.5 else "Normal" if bmi < 25 else "Overweight" if bmi < 30 else "Obese"
    calories = plan["cal_fn"](weight)

    with st.sidebar:
        st.markdown(f"## 💪 {name}")
        st.markdown(f"**Goal:** {plan['icon']} {goal}")
        st.markdown(f"**Blood Group:** {bg}  |  **Age:** {age} yrs")
        st.divider()
        page = st.radio("Navigation", ["🏠 Home", "📊 BMI", "🥗 Diet Plan", "💧 Water", "🏋️ Workout", "📈 Progress"], label_visibility="collapsed")
        st.divider()
        if st.button("Sign Out", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init()
            st.rerun()

    if page == "🏠 Home":
        st.title(f"Hey, {name} 👋")
        st.markdown(f"Goal: **{goal}** &nbsp;|&nbsp; Blood Group: **{bg}** &nbsp;|&nbsp; Age: **{age} yrs**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Weight", f"{weight} kg")
        c2.metric("Height", f"{height} cm")
        c3.metric("BMI", f"{bmi:.1f} — {bmi_label}")
        c4.metric("Daily Calories", f"{calories} kcal")

    elif page == "📊 BMI":
        st.title("📊 BMI Calculator")
        w = st.slider("Weight (kg)", 30, 200, weight)
        h = st.slider("Height (cm)", 100, 250, height)
        b = w / (h / 100) ** 2
        bl = "Underweight" if b < 18.5 else "Normal" if b < 25 else "Overweight" if b < 30 else "Obese"
        c1, c2 = st.columns(2)
        c1.metric("Your BMI", f"{b:.1f}")
        c2.metric("Category", bl)
        st.divider()
        st.markdown("| Range | Category |\n|---|---|\n| < 18.5 | Underweight |\n| 18.5 – 24.9 | Normal ✅ |\n| 25 – 29.9 | Overweight |\n| ≥ 30 | Obese |")

    elif page == "🥗 Diet Plan":
        st.title("🥗 Diet Plan")
        st.markdown(f"Personalised for your **{goal}** goal")
        c1, c2, c3 = st.columns(3)
        c1.metric("Daily Calories", f"{calories} kcal")
        c2.metric("Protein Target", f"{int(weight * 1.6)} g")
        c3.metric("Water Goal", "2.5 – 3.5 L")
        st.divider()
        st.markdown("### Meal Plan")
        for time_label, items in plan["meals"]:
            st.markdown(f"**{time_label}**")
            for item in items:
                st.markdown(f"&nbsp;&nbsp;• {item}")
            st.markdown("")
        st.divider()
        st.markdown("### Tips")
        for tip in plan["tips"]:
            st.success(f"✓ {tip}")

    elif page == "💧 Water":
        st.title("💧 Water Tracker")
        water = st.slider("Today's intake (litres)", 0.0, 5.0, 2.0, 0.1)
        pct = int((water / 3.5) * 100)
        c1, c2 = st.columns(2)
        c1.metric("Consumed", f"{water:.1f} L")
        c2.metric("Goal Progress", f"{min(pct, 100)}%")
        st.progress(min(pct, 100))
        if water < 1.5:
            st.warning("Drink more water — your body needs it!")
        elif water < 2.5:
            st.info("Good progress, keep it up!")
        else:
            st.success("Excellent hydration! 🏆")

    elif page == "🏋️ Workout":
        st.title("🏋️ Workout Planner")
        st.markdown(f"Plan for **{goal}**")
        for icon_title, meta, desc in plan["workout"]:
            c1, c2 = st.columns([1, 3])
            with c1:
                st.markdown(f"**{icon_title}**")
                st.caption(meta)
            with c2:
                st.markdown(f"_{desc}_")
            st.divider()

    elif page == "📈 Progress":
        st.title("📈 Progress")
        delta = 0.6 if goal == "Gain Weight" else (-0.6 if goal == "Lose Weight" else 0)
        data = pd.DataFrame({
            "Week": [f"Week {i+1}" for i in range(5)],
            "Weight": [round(weight + delta * i, 1) for i in range(5)],
        }).set_index("Week")
        st.line_chart(data, use_container_width=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Start Weight", f"{weight} kg")
        c2.metric("5-Week Target", f"{round(weight + delta * 4, 1)} kg")
        c3.metric("Change", f"{'+' if delta >= 0 else ''}{round(delta * 4, 1)} kg")
        st.success("Consistency beats perfection. Small daily actions compound into big results!")

if st.session_state.logged_in:
    main_app()
else:
    onboarding()