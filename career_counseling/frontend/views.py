from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
import mysql.connector

# 🔹 Function to establish MySQL connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="theanimesh2005",  # Change to your actual MySQL password
        database="careerhub_db"
    )

# 🔹 Signup View

from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import connection


def signup_view(request):
    messages.get_messages(request).used = True  # Clears old messages

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()
        confirm_password = request.POST.get("confirm_password", "").strip()
        aadhaar_no = request.POST.get("aadhaar_no", "").strip()

        # ✅ Validate required fields
        if not all([full_name, email, password, confirm_password, aadhaar_no]):
            messages.error(request, "All fields are required!")
            return redirect("signup")

        # ✅ Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect("signup")

        # ✅ Aadhaar validation: should be exactly 12 digits and numeric
        if not aadhaar_no.isdigit() or len(aadhaar_no) != 12:
            messages.error(request, "Aadhaar number must be a 12-digit numeric value!")
            return redirect("signup")

        try:
            conn = connection
            cursor = conn.cursor()

            # ✅ Check if email is already registered
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                messages.error(request, "Email already registered! Please login.")
                return redirect("login")

            # ✅ Check if Aadhaar is already registered
            cursor.execute("SELECT * FROM users WHERE aadhaar_no = %s", (aadhaar_no,))
            if cursor.fetchone():
                messages.error(request, "Aadhaar number is already registered!")
                return redirect("signup")

            # ✅ Store Aadhaar as an integer
            cursor.execute(
                "INSERT INTO users (full_name, email, password, aadhaar_no) VALUES (%s, %s, %s, %s)",
                (full_name, email, password, int(aadhaar_no))
            )
            conn.commit()

            cursor.close()

            messages.success(request, "Signup successful! Please log in.")
            return redirect("login")  # ✅ Redirects to login page

        except Exception as e:
            messages.error(request, f"Database error: {str(e)}")
            return redirect("signup")

    return render(request, "signup.html")

# 🔹 Login View

from django.shortcuts import render, redirect
from django.db import connection

def login_view(request):
    messages.get_messages(request).used = True  # Clears old messages

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        if not email or not password:
            messages.error(request, "All fields are required!")
            return redirect("login")

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            # Check if the user exists
            cursor.execute("SELECT full_name, password FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user and password == user["password"]:  # Plain-text password check
                request.session["user_email"] = email
                request.session["user_name"] = user["full_name"]

                cursor.close()
                conn.close()

                messages.success(request, f"Welcome, {user['full_name']}! You are now logged in.")
                return redirect("index")

            else:
                messages.error(request, "Invalid email or password!")
                return redirect("login")

        except mysql.connector.Error as e:
            messages.error(request, f"Database error: {str(e)}")
            return redirect("login")

    return render(request, "login.html")


# 🔹 Logout View
def logout_view(request):
    request.session.flush()  
    messages.success(request, "You have been logged out.")
    return redirect("login")

# 🔹 Dashboard/Home Page
def index(request):
    if "user_email" not in request.session:
        messages.error(request, "Please log in first.")
        return redirect("login")

    return render(request, "index.html", {"user_name": request.session.get("user_name")})




from django.shortcuts import render
from django.db import connection

from django.shortcuts import render, redirect
from django.db import connection

def profile_view(request):
    # Check if user is logged in using session
    if "user_email" not in request.session:
        return redirect('login')  # Redirect to login if not logged in

    user_email = request.session["user_email"]  # Get email from session

    # Fetch user details from the database
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT name, email, phone, city, state FROM user_profiles WHERE email = %s",
            [user_email]
        )
        user_data = cursor.fetchone()

    # Prepare data for the template
    if user_data:
        user_profile = {
            "name": user_data[0],
            "email": user_data[1],
            "phone": user_data[2],
            "city": user_data[3],
            "state": user_data[4],
        }
    else:
        user_profile = None

    return render(request, "profile.html", {"user_profile": user_profile})



from django.shortcuts import render, redirect
from django.db import connection

def file_view(request):
    # Check if user is logged in using session
    if "user_email" not in request.session:
        return redirect('login')  # Redirect to login if not logged in

    user_email = request.session["user_email"]  # Get email from session

    # Fetch user details from the database
    with connection.cursor() as cursor:
        cursor.execute("SELECT name, email, phone, age, experience, city, state, country, skills, education, interests FROM user_profiles WHERE email = %s", [user_email])
        user_data = cursor.fetchone()

    if user_data:
        user_profile = {
            "name": user_data[0],
            "email": user_data[1],
            "phone": user_data[2],
            "age": user_data[3],
            "experience": user_data[4],
            "city": user_data[5],
            "state": user_data[6],
            "country": user_data[7],
            "skills": user_data[8],
            "education": user_data[9],
            "interests": user_data[10],
        }
    else:
        user_profile = None

    return render(request, "file.html", {"user_profile": user_profile})



from django.http import JsonResponse
def save_profile(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request method"}, status=405)

    connection = get_db_connection()
    if not connection:
        return JsonResponse({"error": "Database connection failed"}, status=500)

    cursor = connection.cursor()

    try:
        # Get form data
        email = request.POST.get("email", "").strip()
        name = request.POST.get("name", "").strip()
        phone = request.POST.get("phone", "").strip()
        age = request.POST.get("age", "").strip()
        experience = request.POST.get("experience", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()
        country = request.POST.get("country", "").strip()
        skills = request.POST.get("skills", "").strip()
        education = request.POST.get("education", "").strip()
        interests = request.POST.get("interests", "").strip()

        # Check if email exists
        cursor.execute("SELECT 1 FROM user_profiles WHERE email = %s", (email,))
        profile_exists = cursor.fetchone()

        if profile_exists:
            # Update profile
            sql = """
                UPDATE user_profiles 
                SET name=%s, phone=%s, age=%s, experience=%s, city=%s, state=%s, 
                    country=%s, skills=%s, education=%s, interests=%s
                WHERE email=%s
            """
            values = (name, phone, age, experience, city, state, country, skills, education, interests, email)
        else:
            # Insert new profile
            sql = """
                INSERT INTO user_profiles (email, name, phone, age, experience, city, state, country, skills, education, interests)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (email, name, phone, age, experience, city, state, country, skills, education, interests)

        cursor.execute(sql, values)
        connection.commit()

        return JsonResponse({"message": "Profile saved successfully!"}, status=200)

    except Exception as e:
        return JsonResponse({"error": f"Database error: {str(e)}"}, status=500)

    finally:
        cursor.close()
        connection.close()


import uuid
from django.shortcuts import render, redirect
from django.db import connection
from django.contrib import messages  # Import Django's messaging framework

def skill_management_view(request):
    if "user_email" not in request.session:
        return redirect("login")  # Redirect to login page if not authenticated

    user_email = request.session["user_email"]  # Get user's email from session

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT skill_name, skill_id, skill_category, skill_type, skill_level, 
                       learning_status, certifications, learning_notes
                FROM skills
                WHERE email = %s
            """, [user_email])
            skills = cursor.fetchall()

        # Convert fetched data into a dictionary list for the template
        skill_list = [
            {
                "skill_name": skill[0],
                "skill_id": skill[1],
                "skill_category": skill[2],
                "skill_type": skill[3],
                "skill_level": skill[4],
                "learning_status": skill[5],
                "certifications": skill[6] if skill[6] else "None",
                "learning_notes": skill[7] if skill[7] else "None",
            }
            for skill in skills
        ]

        message = None if skill_list else "No skills found. Add your first skill!"

    except Exception as e:
        skill_list = []
        message = f"Error fetching skills: {str(e)}"

    return render(request, "skillmanagement.html", {"skills": skill_list, "message": message})


def save_skill(request):
    if request.method != "POST":
        return redirect("skill_management")  # Redirect to main page if accessed incorrectly

    if "user_email" not in request.session:  # Ensure user is logged in
        messages.error(request, "Unauthorized access. Please log in.")
        return redirect("login")

    user_email = request.session["user_email"]  # Get email from session

    # Get form data
    skill_name = request.POST.get("skill_name", "").strip()
    skill_category = request.POST.get("skill_category", "").strip()
    skill_type = request.POST.get("skill_type", "").strip()
    skill_level = request.POST.get("skill_level", "").strip()
    learning_status = request.POST.get("learning_status", "").strip()
    certifications = request.POST.get("certifications", "").strip()
    learning_notes = request.POST.get("learning_notes", "").strip()

    # Validate required fields
    if not all([skill_name, skill_category, skill_type, skill_level, learning_status]):
        messages.error(request, "Please fill all required fields.")
        return redirect("skill_management")

    skill_id = str(uuid.uuid4())  # Generate unique skill ID

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO skills (email, skill_name, skill_id, skill_category, skill_type, 
                                    skill_level, learning_status, certifications, learning_notes) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, [user_email, skill_name, skill_id, skill_category, skill_type, 
                  skill_level, learning_status, certifications, learning_notes])

        messages.success(request, "Skill saved successfully!")

    except Exception as e:
        messages.error(request, f"Database error: {str(e)}")

    return redirect("skillmanagement")  # Redirect back to form after saving
