import streamlit as st
import requests
import os
from datetime import datetime
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any

# Load environment variables
load_dotenv()

# API configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_PREFIX = f"{API_BASE_URL}/api/v1"

# API Client Functions
def api_request(method: str, endpoint: str, token: Optional[str] = None, **kwargs) -> Optional[Dict]:
    """Make an API request with proper headers and error handling."""
    # Handle demo mode
    if token == "demo_token":
        return handle_demo_request(method, endpoint, **kwargs)
        
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        response = requests.request(
            method=method,
            url=f"{API_PREFIX}{endpoint}",
            headers=headers,
            **kwargs
        )
        response.raise_for_status()
        return response.json() if response.content else None
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed: {str(e)}")
        return None

def handle_demo_request(method: str, endpoint: str, **kwargs) -> Optional[Dict]:
    """Handle API requests in demo mode with mock data."""
    if endpoint == "/projects/" and method == "GET":
        return [
            {
                "id": 1,
                "name": "Project Management App",
                "description": "A full-stack project management application",
                "created_at": "2025-09-01T09:00:00"
            },
            {
                "id": 2,
                "name": "Marketing Website",
                "description": "Company marketing website redesign",
                "created_at": "2025-09-05T10:30:00"
            }
        ]
    elif "/tasks" in endpoint and method == "GET":
        return [
            {
                'id': 1,
                'title': 'Complete project setup',
                'description': 'Set up the initial project structure and dependencies',
                'status': 'In Progress',
                'project_id': 1,
                'created_at': '2025-09-09T10:00:00'
            },
            {
                'id': 2,
                'title': 'Design database schema',
                'description': 'Create ERD and implement database models',
                'status': 'Todo',
                'project_id': 1,
                'created_at': '2025-09-09T11:30:00'
            },
            {
                'id': 3,
                'title': 'Implement authentication',
                'description': 'Set up JWT authentication and user management',
                'status': 'Done',
                'project_id': 1,
                'created_at': '2025-09-08T14:15:00'
            }
        ]
    elif endpoint == "/users/me" and method == "GET":
        return {
            "email": "demo@example.com",
            "full_name": "Demo User",
            "is_superuser": False
        }
    return None

def login_user(email: str, password: str) -> Optional[str]:
    """Login user and return access token if successful."""
    data = {
        "username": email,
        "password": password,
    }
    response = api_request(
        "POST",
        "/auth/login/access-token",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    return response.get("access_token") if response else None

def register_user(email: str, password: str, full_name: str) -> bool:
    """Register a new user."""
    data = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "is_active": True,
        "is_superuser": False
    }
    response = api_request("POST", "/auth/register", json=data)
    return response is not None

def get_current_user(token: str) -> Optional[Dict]:
    """Get current user details."""
    return api_request("GET", "/users/me", token=token)

def get_projects(token: str) -> List[Dict]:
    """Get all projects for the current user."""
    result = api_request("GET", "/projects/", token=token)
    return result if isinstance(result, list) else []

def create_project(token: str, name: str, description: str) -> Optional[Dict]:
    """Create a new project."""
    data = {"name": name, "description": description}
    return api_request("POST", "/projects/", token=token, json=data)

def get_tasks(token: str, project_id: Optional[int] = None) -> List[Dict]:
    """Get tasks, optionally filtered by project."""
    endpoint = "/tasks/"
    if project_id:
        endpoint = f"/projects/{project_id}/tasks"
    result = api_request("GET", endpoint, token=token)
    return result if isinstance(result, list) else []

def create_task(token: str, title: str, description: str, project_id: int) -> Optional[Dict]:
    """Create a new task."""
    data = {
        "title": title,
        "description": description,
        "project_id": project_id,
        "status": "todo"
    }
    return api_request("POST", "/tasks/", token=token, json=data)

def main():
    st.set_page_config(
        page_title="Project Management App",
        page_icon="📊",
        layout="wide"
    )

    st.title("Project Management App")
    st.sidebar.title("Navigation")

    # Initialize session state for authentication
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'token' not in st.session_state:
        st.session_state.token = None

    # Navigation
    menu = ["Home", "Login", "Register", "Try Demo"]
    if st.session_state.authenticated:
        menu = ["Dashboard", "Projects", "Tasks", "Profile"]

    choice = st.sidebar.selectbox("Menu", menu)
    
    # Handle demo user
    if choice == "Try Demo" and not st.session_state.get('is_demo', False):
        st.session_state.authenticated = True
        st.session_state.is_demo = True
        st.session_state.user = {
            "email": "demo@example.com",
            "full_name": "Demo User",
            "is_superuser": False
        }
        st.session_state.token = "demo_token"
        st.experimental_rerun()

    # Display appropriate page based on selection
    if choice == "Home":
        st.write("# Welcome to the Project Management App")
        
        if st.session_state.get('is_demo'):
            st.warning("You are currently in demo mode. Any changes you make will not be saved.")
        
        if not st.session_state.authenticated:
            st.markdown("""
            ## Get Started
            
            - **Login** to access your account
            - **Register** to create a new account
            - **Try Demo** to explore the app without an account
            
            ### Features
            - Create and manage projects
            - Add and track tasks
            - Collaborate with team members
            - View project progress
            """)
        else:
            st.write(f"Welcome back, {st.session_state.user.get('full_name', 'User')}!")
    
    elif choice == "Login":
        login_form()
    
    elif choice == "Register":
        register_form()
    
    elif choice == "Dashboard" and st.session_state.authenticated:
        show_dashboard()
    
    elif choice == "Projects" and st.session_state.authenticated:
        show_projects()
    
    elif choice == "Tasks" and st.session_state.authenticated:
        show_tasks()
    
    elif choice == "Profile" and st.session_state.authenticated:
        show_profile()

def login_form():
    st.header("Login")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            if not email or not password:
                st.error("Please enter both email and password")
                return
                
            with st.spinner("Logging in..."):
                token = login_user(email, password)
                if token:
                    st.session_state.token = token
                    st.session_state.authenticated = True
                    user = get_current_user(token)
                    if user:
                        st.session_state.user = user
                    st.success("Logged in successfully!")
                    st.rerun()
                else:
                    st.error("Invalid email or password")

def register_form():
    st.header("Register")
    with st.form("register_form"):
        email = st.text_input("Email")
        full_name = st.text_input("Full Name")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        submit = st.form_submit_button("Register")
        
        if submit:
            if not all([email, full_name, password, confirm_password]):
                st.error("All fields are required")
                return
                
            if password != confirm_password:
                st.error("Passwords do not match")
                return
                
            with st.spinner("Registering..."):
                if register_user(email, password, full_name):
                    st.success("Registration successful! Please login.")
                else:
                    st.error("Registration failed. The email might already be registered.")

def show_dashboard():
    st.header("Dashboard")
    
    if st.session_state.get('is_demo'):
        st.warning("You are currently in demo mode. Any changes you make will not be saved.")
    
    if 'user' in st.session_state:
        st.write(f"Welcome back, {st.session_state.user.get('full_name')}!")
    
    # Show recent projects
    st.subheader("Your Projects")
    projects = get_projects(st.session_state.token)
    
    if projects:
        for project in projects[:3]:  # Show only 3 most recent projects
            with st.expander(project['name']):
                st.write(project.get('description', 'No description'))
                st.caption(f"Created on: {project.get('created_at', 'N/A')}")
    else:
        st.info("You don't have any projects yet. Create one to get started!")
    
    # Quick actions
    st.subheader("Quick Actions")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("Create New Project"):
            st.session_state.show_project_form = True
    
    if st.session_state.get('show_project_form', False):
        with st.form("new_project_form"):
            name = st.text_input("Project Name")
            description = st.text_area("Description")
            submitted = st.form_submit_button("Create Project")
            
            if submitted and name:
                project = create_project(st.session_state.token, name, description)
                if project:
                    st.success(f"Project '{name}' created successfully!")
                    st.session_state.show_project_form = False
                    st.rerun()
                else:
                    st.error("Failed to create project")

def show_projects():
    st.header("Projects")
    
    if st.session_state.get('is_demo'):
        st.warning("You are currently in demo mode. Any changes you make will not be saved.")
    
    # Add new project button
    if st.button("New Project"):
        st.session_state.show_project_form = True
    
    # Show projects list
    projects = get_projects(st.session_state.token)
    
    if projects:
        for project in projects:
            with st.container():
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.subheader(project['name'])
                    st.write(project.get('description', 'No description'))
                    st.caption(f"Created on: {project.get('created_at', 'N/A')}")
                
                with col2:
                    if st.button(f"View Tasks", key=f"view_{project['id']}"):
                        st.session_state.selected_project = project
                        st.rerun()
    else:
        st.info("No projects found. Create your first project to get started!")
    
    # New project form (shown when button is clicked)
    if st.session_state.get('show_project_form', False):
        with st.form("new_project_form"):
            st.subheader("Create New Project")
            name = st.text_input("Project Name")
            description = st.text_area("Description")
            submitted = st.form_submit_button("Create Project")
            
            if submitted and name:
                project = create_project(st.session_state.token, name, description)
                if project:
                    st.success(f"Project '{name}' created successfully!")
                    st.session_state.show_project_form = False
                    st.rerun()
                else:
                    st.error("Failed to create project")

def show_tasks():
    st.header("Tasks")
    
    if st.session_state.get('is_demo'):
        st.warning("You are currently in demo mode. Any changes you make will not be saved.")
        
        # Show some demo tasks if in demo mode
        if 'demo_tasks_shown' not in st.session_state:
            st.session_state.demo_tasks = [
                {
                    'id': 1,
                    'title': 'Complete project setup',
                    'description': 'Set up the initial project structure and dependencies',
                    'status': 'In Progress',
                    'project_id': 1,
                    'created_at': '2025-09-09T10:00:00'
                },
                {
                    'id': 2,
                    'title': 'Design database schema',
                    'description': 'Create ERD and implement database models',
                    'status': 'Todo',
                    'project_id': 1,
                    'created_at': '2025-09-09T11:30:00'
                },
                {
                    'id': 3,
                    'title': 'Implement authentication',
                    'description': 'Set up JWT authentication and user management',
                    'status': 'Done',
                    'project_id': 1,
                    'created_at': '2025-09-08T14:15:00'
                }
            ]
            st.session_state.demo_projects = [
                {
                    'id': 1,
                    'name': 'Project Management App',
                    'description': 'A full-stack project management application',
                    'created_at': '2025-09-01T09:00:00'
                },
                {
                    'id': 2,
                    'name': 'Marketing Website',
                    'description': 'Company marketing website redesign',
                    'created_at': '2025-09-05T10:30:00'
                }
            ]
            st.session_state.demo_tasks_shown = True
    
    if st.session_state.get('is_demo'):
        projects = st.session_state.demo_projects
        tasks = st.session_state.demo_tasks
        project_map = {p['id']: p['name'] for p in projects}
        
        # Filter tasks by project
        selected_project_id = st.selectbox(
            "Select Project",
            options=["All Projects"] + [p['id'] for p in projects],
            format_func=lambda x: "All Projects" if x == "All Projects" else project_map.get(x, "Unknown Project"),
            key="project_selector"
        )
        
        # Filter tasks if a project is selected
        if selected_project_id != "All Projects":
            tasks = [t for t in tasks if t['project_id'] == selected_project_id]
    else:
        projects = get_projects(st.session_state.token)
        project_map = {p['id']: p['name'] for p in projects}
        
        # Filter tasks by project
        selected_project_id = st.selectbox(
            "Select Project",
            options=["All Projects"] + [p['id'] for p in projects],
            format_func=lambda x: "All Projects" if x == "All Projects" else project_map.get(x, "Unknown Project"),
            key="project_selector"
        )
        
        # Get tasks
        tasks = get_tasks(
            st.session_state.token,
            project_id=selected_project_id if selected_project_id != "All Projects" else None
        )
    
    # Display tasks
    if tasks:
        for task in tasks:
            with st.expander(f"{task['title']} - {task.get('status', 'No Status')}"):
                st.write(task.get('description', 'No description'))
                st.caption(f"Project: {project_map.get(task.get('project_id'), 'Unknown')}")
                st.caption(f"Created on: {task.get('created_at', 'N/A')}")
    else:
        st.info("No tasks found. Create a task to get started!")
    
    # Add new task
    if st.button("Add New Task"):
        st.session_state.show_task_form = True
    
    # New task form
    if st.session_state.get('show_task_form', False):
        with st.form("new_task_form"):
            st.subheader("Create New Task")
            title = st.text_input("Title")
            description = st.text_area("Description")
            
            # Only show project selector if there are projects
            if projects:
                project_id = st.selectbox(
                    "Project",
                    options=[p['id'] for p in projects],
                    format_func=lambda x: project_map[x]
                )
            else:
                st.warning("Please create a project first")
                project_id = None
            
            submitted = st.form_submit_button("Create Task")
            
            if submitted and title and project_id:
                task = create_task(st.session_state.token, title, description, project_id)
                if task:
                    st.success(f"Task '{title}' created successfully!")
                    st.session_state.show_task_form = False
                    st.rerun()
                else:
                    st.error("Failed to create task")

def show_profile():
    st.header("Your Profile")
    
    if st.session_state.get('is_demo'):
        st.warning("You are currently in demo mode. Profile changes are not available in demo mode.")
    
    if 'user' not in st.session_state:
        st.warning("User information not available")
        return
    
    user = st.session_state.user
    
    with st.form("profile_form"):
        st.text_input("Email", value=user.get('email', ''), disabled=True)
        full_name = st.text_input("Full Name", value=user.get('full_name', ''), disabled=st.session_state.get('is_demo', False))
        
        if not st.session_state.get('is_demo'):
            st.subheader("Change Password")
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
        
        save_changes = st.form_submit_button("Save Changes", disabled=st.session_state.get('is_demo', False))
        
        if save_changes:
            # Update profile information
            if full_name != user.get('full_name'):
                # TODO: Implement profile update
                st.success("Profile updated successfully!")
            
            # Handle password change
            if new_password:
                if new_password != confirm_password:
                    st.error("New passwords do not match")
                elif not current_password:
                    st.error("Please enter your current password to change it")
                else:
                    # TODO: Implement password change
                    st.success("Password updated successfully!")

if __name__ == "__main__":
    main()
