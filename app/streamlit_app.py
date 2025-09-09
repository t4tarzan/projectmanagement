import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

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
    menu = ["Home", "Login", "Register"]
    if st.session_state.authenticated:
        menu = ["Dashboard", "Projects", "Tasks", "Profile"]

    choice = st.sidebar.selectbox("Menu", menu)

    # Display appropriate page based on selection
    if choice == "Home":
        st.write("Welcome to the Project Management App")
        st.write("Please log in to continue.")
    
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
    with st.form("login_form"):
        st.subheader("Login")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        
        if st.form_submit_button("Login"):
            try:
                # In a real app, you would make an API call to authenticate
                # response = requests.post(f"{API_BASE_URL}/auth/login", 
                #                       json={"email": email, "password": password})
                # if response.status_code == 200:
                #     st.session_state.token = response.json().get("access_token")
                #     st.session_state.authenticated = True
                #     st.rerun()
                # else:
                #     st.error("Invalid credentials")
                
                # For demo purposes, we'll just check if both fields are filled
                if email and password:
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("Please enter both email and password")
            except Exception as e:
                st.error(f"An error occurred: {e}")

def register_form():
    with st.form("register_form"):
        st.subheader("Create a new account")
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        
        if st.form_submit_button("Register"):
            if password != confirm_password:
                st.error("Passwords do not match")
            elif not all([name, email, password]):
                st.error("Please fill in all fields")
            else:
                # In a real app, you would make an API call to register
                st.success("Registration successful! Please log in.")
                st.session_state.authenticated = False
                st.rerun()

def show_dashboard():
    st.header("Dashboard")
    st.write("Welcome to your dashboard!")
    # Add dashboard widgets and metrics here

def show_projects():
    st.header("Projects")
    st.write("Your projects will be displayed here.")
    # Add project management UI here

def show_tasks():
    st.header("Tasks")
    st.write("Your tasks will be displayed here.")
    # Add task management UI here

def show_profile():
    st.header("Profile")
    st.write("Your profile information will be displayed here.")
    # Add profile management UI here

if __name__ == "__main__":
    main()
