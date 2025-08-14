from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import re
from pymongo import MongoClient
from bson.objectid import ObjectId

# ===== Flask app initialization =====
app = Flask(__name__)
app.secret_key = "your_secret_key"

# ===== MongoDB connection =====
MONGO_URI = "mongodb://localhost:27017/"  # Local MongoDB
try:
    mongo_client = MongoClient(MONGO_URI)
    db = mongo_client["hackathon_vit"]  # Database
    users_collection = db["users"]      # Collection
    service_providers = db["service_providers"]  # Service providers collection
    bookings_collection = db["bookings"]  # Bookings collection
    services_collection = db["services"]  # Services collection
    technicians = db['technicians']
    bookings = db['bookings']

    print("✅ MongoDB connected successfully!")
except Exception as e:
    print("❌ MongoDB connection failed:", e)

# ===== File upload settings =====
UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# ===== Initialize Sample Data =====
def initialize_sample_data():
    # Sample services
    if services_collection.count_documents({}) == 0:
        services_collection.insert_many([
            # Plumbing services
            {
                "name": "Pipe Repair/Replacement",
                "category": "plumbing",
                "description": "Expert diagnosis and repair of leaking pipes",
                "image": "https://images.unsplash.com/photo-1600566752355-35792bedcfea"
            },
            {
                "name": "Drain Cleaning",
                "category": "plumbing",
                "description": "Advanced hydro-jetting technology to clear stubborn clogs",
                "image": "https://images.unsplash.com/photo-1600585152220-90363fe7e115"
            },
            # Electrical services
            {
                "name": "Electrical Wiring",
                "category": "electrical",
                "description": "Expert installation and repair of electrical wiring",
                "image": "https://images.unsplash.com/photo-1603302576837-37561b2e2302"
            },
            {
                "name": "Circuit Breaker Repair",
                "category": "electrical",
                "description": "Diagnosis and repair of faulty circuit breakers",
                "image": "https://images.unsplash.com/photo-1605152276897-4f618f831968"
            }
        ])
    
    # Sample service providers
    if service_providers.count_documents({}) == 0:
        service_providers.insert_many([
            # Plumbers
            {
                "name": "John Smith",
                "service_type": "plumbing",
                "photo": "https://randomuser.me/api/portraits/men/32.jpg",
                "rating": 4.7,
                "reviews": 128,
                "distance": 5,
                "available": True,
                "specialties": ["pipe-repair", "drain-cleaning"]
            },
            # Electricians
            {
                "name": "Michael Johnson",
                "service_type": "electrical",
                "photo": "https://randomuser.me/api/portraits/men/45.jpg",
                "rating": 5.0,
                "reviews": 87,
                "distance": 3,
                "available": True,
                "specialties": ["wiring", "breaker"]
            }
        ])

# ===== DASHBOARD =====
@app.route("/")
def dashboard():
    current_year = datetime.now().year
    user_name = session.get('user_name', None)
    user_role = session.get('role', None)
    user_data = None

    if 'user_id' in session:
        try:
            user_data = users_collection.find_one({"_id": ObjectId(session['user_id'])})
        except:
            user_data = None

    return render_template("dashboard.html",
                         current_year=current_year,
                         user_name=user_name,
                         user_role=user_role,
                         user_data=user_data)

# ===== REGISTER =====

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # Get form data
        full_name = request.form.get("fullName").strip()
        email = request.form.get("email").lower().strip()
        phone = request.form.get("phone").strip()
        password = request.form.get("password")
        confirm_password = request.form.get("confirmPassword")
        role = request.form.get("role", "customer")
        business_name = request.form.get("businessName", "").strip()
        id_proof = request.files.get("idProof")
        terms = request.form.get("terms")

        # Validation checks
        errors = []
        
        if not full_name or len(full_name) < 2:
            errors.append("Full name must be at least 2 characters long.")
            
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append("Invalid email address format.")
            
        if not re.match(r"^\+?\d{7,15}$", phone):
            errors.append("Invalid phone number format.")
            
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        elif password != confirm_password:
            errors.append("Passwords do not match.")
            
        if not terms:
            errors.append("You must accept the terms and conditions.")

        # Additional validation for service providers/enterprises
        if role in ["enterprise", "serviceProvider"]:
            if not business_name:
                errors.append("Business name is required for this role.")
            if not id_proof or not allowed_file(id_proof.filename):
                errors.append("Please upload a valid ID proof (PDF, JPG, PNG).")

        if errors:
            for error in errors:
                flash(error, "error")
            return redirect(url_for("register"))

        # Check if email already exists
        if users_collection.find_one({"email": email}):
            flash("Email is already registered. Please login instead.", "error")
            return redirect(url_for("login"))

        # Handle file upload if present
        file_path = None
        if id_proof and allowed_file(id_proof.filename):
            filename = secure_filename(f"{email}_{id_proof.filename}")
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            id_proof.save(file_path)

        # Create user document
        user_data = {
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "password": generate_password_hash(password),
            "role": role,
            "business_name": business_name if business_name else None,
            "id_proof": file_path,
            "terms_accepted": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        try:
            # Insert user into database
            result = users_collection.insert_one(user_data)
            user_id = str(result.inserted_id)
            
            # Debug print to verify insertion
            print(f"✅ User registered successfully. ID: {user_id}")
            print(f"User data: {user_data}")
            
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))
            
        except Exception as e:
            print(f"❌ Database error: {str(e)}")
            flash("An error occurred during registration. Please try again.", "error")
            return redirect(url_for("register"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email").lower().strip()
        password = request.form.get("password")
        remember = request.form.get("remember")

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return redirect(url_for("login"))

        # Find user in database
        user = users_collection.find_one({"email": email})
        
        # Debug print to verify query
        print(f"Looking for user: {email}")
        print(f"Found user: {user}")

        if not user:
            flash("Email not registered. Please register first.", "error")
            return redirect(url_for("register"))

        # Verify password
        if not check_password_hash(user["password"], password):
            flash("Incorrect password. Please try again.", "error")
            return redirect(url_for("login"))

        # Set session variables
        session["user_id"] = str(user["_id"])
        session["user_name"] = user.get("full_name", email)
        session["role"] = user.get("role", "customer")
        session["email"] = email

        # Debug print for session
        print(f"Session set for user: {session}")
        
        if remember:
            session.permanent = True

        flash(f"Welcome back, {session['user_name']}!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("login"))


# ===== PLUMBING SERVICE =====
@app.route("/plumbing")
def plumbing():
    current_year = datetime.now().year
    user_name = session.get('user_name', None)
    user_role = session.get('role', None)
    
    try:
        plumbers = list(service_providers.find({"service_type": "plumbing"}).limit(4))
        services = list(services_collection.find({"category": "plumbing"}))
    except Exception as e:
        print("Error fetching plumbing data:", e)
        plumbers = []
        services = []

    return render_template("plumbing.html",
                         current_year=current_year,
                         user_name=user_name,
                         user_role=user_role,
                         plumbers=plumbers,
                         services=services)

@app.route("/book-plumber", methods=["POST"])
def book_plumber():
    if 'user_id' not in session:
        flash("Please login to book a plumber", "error")
        return redirect(url_for("login"))

    user_id = session['user_id']
    service_type = request.form.get("service-type")
    problem_description = request.form.get("problem-description")
    address = request.form.get("address")
    date_time = request.form.get("date-time")
    plumber_id = request.form.get("plumber-id")  # If selecting from nearby plumbers

    # Basic validation
    if not all([service_type, problem_description, address, date_time]):
        flash("Please fill all required fields", "error")
        return redirect(url_for("plumbing"))

    try:
        # Create booking record in database
        booking_data = {
            "user_id": ObjectId(user_id),
            "service_type": service_type,
            "problem_description": problem_description,
            "address": address,
            "scheduled_time": datetime.strptime(date_time, "%Y-%m-%dT%H:%M"),
            "plumber_id": ObjectId(plumber_id) if plumber_id else None,
            "status": "pending",
            "created_at": datetime.utcnow()
        }

        # Insert into bookings collection
        bookings_collection.insert_one(booking_data)

        # If specific plumber was selected, update their bookings
        if plumber_id:
            service_providers.update_one(
                {"_id": ObjectId(plumber_id)},
                {"$push": {"bookings": booking_data}}
            )

        flash("Booking request submitted successfully! A plumber will contact you soon.", "success")
        return redirect(url_for("plumbing"))

    except Exception as e:
        print("Booking error:", e)
        flash("Error processing your booking. Please try again.", "error")
        return redirect(url_for("plumbing"))

@app.route("/api/nearby-plumbers", methods=["GET"])
def nearby_plumbers():
    try:
        plumbers = list(service_providers.find(
            {"service_type": "plumbing", "available": True},
            {"_id": 1, "name": 1, "rating": 1, "distance": 1, "photo": 1, "specialties": 1, "reviews": 1}
        ).limit(4))

        # Convert ObjectId to string for JSON serialization
        for plumber in plumbers:
            plumber['id'] = str(plumber.pop('_id'))

        return jsonify({
            "success": True,
            "plumbers": plumbers
        })
    except Exception as e:
        print("Error fetching plumbers:", e)
        return jsonify({
            "success": False,
            "message": "Error fetching nearby plumbers"
        }), 500

# ===== ELECTRICAL SERVICE =====
@app.route("/electric")
def electric_services():
    current_year = datetime.now().year
    user_name = session.get('user_name', None)
    user_role = session.get('role', None)
    
    try:
        electricians = list(service_providers.find({"service_type": "electrical"}).limit(4))
        services = list(services_collection.find({"category": "electrical"}))
    except Exception as e:
        print("Error fetching electrical data:", e)
        electricians = []
        services = []

    return render_template("electric.html",
                         current_year=current_year,
                         user_name=user_name,
                         user_role=user_role,
                         electricians=electricians,
                         services=services)

@app.route("/book-electrician", methods=["POST"])
def book_electrician():
    if 'user_id' not in session:
        flash("Please login to book an electrician", "error")
        return redirect(url_for("login"))

    user_id = session['user_id']
    service_type = request.form.get("service-type")
    problem_description = request.form.get("problem-description")
    address = request.form.get("address")
    date_time = request.form.get("date-time")
    electrician_id = request.form.get("electrician-id")

    # Basic validation
    if not all([service_type, problem_description, address, date_time]):
        flash("Please fill all required fields", "error")
        return redirect(url_for("electric_services"))

    try:
        # Create booking record in database
        booking_data = {
            "user_id": ObjectId(user_id),
            "service_type": service_type,
            "problem_description": problem_description,
            "address": address,
            "scheduled_time": datetime.strptime(date_time, "%Y-%m-%dT%H:%M"),
            "electrician_id": ObjectId(electrician_id) if electrician_id else None,
            "status": "pending",
            "created_at": datetime.utcnow()
        }

        # Insert into bookings collection
        bookings_collection.insert_one(booking_data)

        # If specific electrician was selected, update their bookings
        if electrician_id:
            service_providers.update_one(
                {"_id": ObjectId(electrician_id)},
                {"$push": {"bookings": booking_data}}
            )

        flash("Booking request submitted successfully! An electrician will contact you soon.", "success")
        return redirect(url_for("electric_services"))

    except Exception as e:
        print("Booking error:", e)
        flash("Error processing your booking. Please try again.", "error")
        return redirect(url_for("electric_services"))

@app.route("/api/nearby-electricians", methods=["GET"])
def nearby_electricians():
    try:
        electricians = list(service_providers.find(
            {"service_type": "electrical", "available": True},
            {"_id": 1, "name": 1, "rating": 1, "distance": 1, "photo": 1, "specialties": 1, "reviews": 1}
        ).limit(4))

        # Convert ObjectId to string for JSON serialization
        for electrician in electricians:
            electrician['id'] = str(electrician.pop('_id'))

        return jsonify({
            "success": True,
            "electricians": electricians
        })
    except Exception as e:
        print("Error fetching electricians:", e)
        return jsonify({
            "success": False,
            "message": "Error fetching nearby electricians"
        }), 500
        
        
        
        
        #tech backend logic
        

# Initialize sample technician data if collection is empty
if technicians.count_documents({}) == 0:
    sample_techs = [
        {
            "name": "Sarah Johnson",
            "specialties": ["computer-repair", "virus-removal"],
            "rating": 4.8,
            "reviews": 124,
            "photo": "https://randomuser.me/api/portraits/women/32.jpg",
            "location": {"type": "Point", "coordinates": [-122.4194, 37.7749]},
            "available": True
        },
        {
            "name": "Michael Chen",
            "specialties": ["network-setup", "software-help"],
            "rating": 4.6,
            "reviews": 89,
            "photo": "https://randomuser.me/api/portraits/men/45.jpg",
            "location": {"type": "Point", "coordinates": [-122.408, 37.789]},
            "available": True
        },
        {
            "name": "David Wilson",
            "specialties": ["data-recovery", "computer-repair"],
            "rating": 4.9,
            "reviews": 215,
            "photo": "https://randomuser.me/api/portraits/men/22.jpg",
            "location": {"type": "Point", "coordinates": [-122.401, 37.781]},
            "available": True
        }
    ]
    technicians.insert_many(sample_techs)

@app.route('/tech-support')
def tech_support():
    """Render the tech support page with current year and technician data"""
    current_year = datetime.now().year
    return render_template('tech.html', 
                         current_year=current_year,
                         technicians=list(technicians.find({"available": True})))

@app.route('/api/book', methods=['POST'])
def book_technician():
    """Handle technician booking form submission"""
    try:
        # Get form data
        data = {
            "service_type": request.form.get('service-type'),
            "problem_description": request.form.get('problem-description'),
            "address": request.form.get('address'),
            "date_time": datetime.strptime(request.form.get('date-time'), '%Y-%m-%dT%H:%M'),
            "tech_id": request.form.get('tech-id'),
            "status": "pending",
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Validate required fields
        if not all([data['service_type'], data['problem_description'], 
                  data['address'], data['date_time']]):
            return jsonify({"success": False, "message": "All fields are required"}), 400
        
        # Convert tech_id to ObjectId if provided
        if data['tech_id']:
            data['tech_id'] = ObjectId(data['tech_id'])
        
        # Insert booking into database
        result = bookings.insert_one(data)
        
        return jsonify({
            "success": True,
            "message": "Booking created successfully",
            "booking_id": str(result.inserted_id)
        })
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/find-technicians', methods=['POST'])
def find_technicians():
    """Find available technicians based on service type"""
    try:
        service_type = request.form.get('service_type')
        query = {"available": True}
        
        # Filter by service type if provided
        if service_type:
            query["specialties"] = service_type
        
        techs = list(technicians.find(query))
        
        # Add random distance for demo purposes
        for tech in techs:
            tech['distance'] = round(random.uniform(0.5, 5.0), 1)
            tech['id'] = str(tech['_id'])
        
        return jsonify({
            "success": True,
            "technicians": techs
        })
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500 

if __name__ == "__main__":
    initialize_sample_data()
    app.run(debug=True)

