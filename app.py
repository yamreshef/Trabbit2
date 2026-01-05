import streamlit as st
import pandas as pd
import datetime
from database import init_db, get_db
from logic import create_project, get_projects, create_task, get_tasks_by_project, delete_task, toggle_completion, get_completion_status
import time

# Initialize Database
init_db()

st.set_page_config(page_title="Trabbit - Habit Tracker", layout="wide", page_icon="🐇")

# Custom CSS for aesthetics
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 20px;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("Trabbit 🐇")

# Database Session
db = next(get_db())

# Sidebar: Project Management
with st.sidebar:
    st.header("Projects")
    new_project_name = st.text_input("New Project Name")
    if st.button("Create Project"):
        if new_project_name:
            try:
                create_project(db, new_project_name)
                st.success(f"Project '{new_project_name}' created!")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(f"Error creating project: {e}")

    projects = get_projects(db)
    project_names = [p.name for p in projects]
    
    if not projects:
        st.info("Start by creating a project!")
        st.stop()
        
    selected_project_name = st.selectbox("Select Project", project_names)
    selected_project = next((p for p in projects if p.name == selected_project_name), None)

# Main Area
if selected_project:
    st.subheader(f"Project: {selected_project.name}")
    
    # Date Selection
    col1, col2 = st.columns([1, 3])
    with col1:
        selected_date = st.date_input("Date", datetime.date.today())
    
    # Task Management
    with st.expander("Manage Tasks"):
        with st.form("new_task_form"):
            task_name = st.text_input("Task Name")
            task_type = st.selectbox("Type", ["daily", "weekly"])
            submitted = st.form_submit_button("Add Task")
            if submitted and task_name:
                create_task(db, selected_project.id, task_name, task_type)
                st.success("Task added!")
                time.sleep(1)
                st.rerun()

    # Task List & Progress
    st.write("### Tasks")
    tasks = get_tasks_by_project(db, selected_project.id)
    
    if not tasks:
        st.info("No tasks yet. Add one above!")
    else:
        for task in tasks:
            col_check, col_name, col_type, col_del = st.columns([1, 4, 2, 1])
            
            is_completed = get_completion_status(db, task.id, selected_date)
            
            with col_check:
                if st.checkbox("DONE", value=is_completed, key=f"task_{task.id}_{selected_date}"):
                    if not is_completed:
                        toggle_completion(db, task.id, selected_date)
                        st.rerun()
                else:
                    if is_completed:
                        toggle_completion(db, task.id, selected_date)
                        st.rerun()
            
            with col_name:
                st.write(f"**{task.name}**")
            
            with col_type:
                st.caption(f"{task.type if hasattr(task, 'type') else task.task_type}") # Handle possible naming mismatch
                
            with col_del:
                if st.button("🗑️", key=f"del_{task.id}"):
                    delete_task(db, task.id)
                    st.rerun()

    # Calendar View
    st.write("---")
    st.subheader("Progress Calendar")

    import altair as alt
    import calendar

    # Prepare Calendar Data
    today = datetime.date.today()
    year = today.year
    month = today.month
    
    num_days = calendar.monthrange(year, month)[1]
    days = [datetime.date(year, month, day) for day in range(1, num_days + 1)]
    
    # Calculate daily completion
    calendar_data = []
    
    # helper: check if all tasks for a specific date are completed
    # This is a bit naive (N queries), but fine for MVP. Optimization: fetch all month completions in one go.
    # Logic: "Success" = At least one task exists AND all assigned tasks are done.
    
    active_tasks = get_tasks_by_project(db, selected_project.id)
    
    for day in days:
        if not active_tasks:
            status = "No Tasks"
        else:
            # Check which tasks are applicable for this day
            # For this MVP, we treat all tasks as 'daily' or applicable.
            # (Refinement: Filter by Weekly days if implemented)
            
            day_completions = [get_completion_status(db, t.id, day) for t in active_tasks]
            
            if all(day_completions):
                status = "Completed"
            elif any(day_completions):
                status = "Partial"
            else:
                status = "None"
        
        calendar_data.append({
            "date": day.strftime("%Y-%m-%d"),
            "day": day.day,
            "status": status,
            "week": day.isocalendar()[1]
        })

    df_cal = pd.DataFrame(calendar_data)

    if not df_cal.empty:
        # Altair Heatmap
        chart = alt.Chart(df_cal).mark_rect().encode(
            x=alt.X('date:O', timeUnit='day', title='Day'),
            y=alt.Y('week:O', title='Week'),
            color=alt.Color('status', scale=alt.Scale(
                domain=['Completed', 'Partial', 'None', 'No Tasks'],
                range=['green', 'orange', 'lightgray', 'white']
            )),
            tooltip=['date', 'status']
        ).properties(
            title=f"Progress for {calendar.month_name[month]} {year}",
            width=600,
            height=300
        )
        
        st.altair_chart(chart, use_container_width=True)

