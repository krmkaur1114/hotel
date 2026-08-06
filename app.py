from flask import Flask, session, render_template, request, url_for, redirect, flash
from flask_sqlalchemy import SQLAlchemy
import json
import re
from datetime import datetime

ROOM_PRICES = {
    "Standard Room": 2500,
    "Superior Room": 3500,
    "Deluxe Room": 4500,
    "Suite Room": 6500
}

EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
app = Flask(__name__)

with open('config.json', 'r') as file:
    key = json.load(file)
    
app.secret_key = key["my_secret_key"] 

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///hotel.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    phone = db.Column(db.String(20))
    password = db.Column(db.String(100))

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    room = db.Column(db.String(50))
    checkin = db.Column(db.String(20))
    checkout = db.Column(db.String(20))
    guests = db.Column(db.String(10))

class Reviews(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    rating = db.Column(db.String(10))
    comments = db.Column(db.Text)
    
class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    message = db.Column(db.Text)
    
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if username == "admin" and password == "123456":
            session["admin"] = username
            return redirect(url_for("dashboard"))
        else:
            return render_template("admin.html", error="Wrong username or password")
            
    return render_template("admin.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None) 
    return redirect(url_for("home")) 

@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect(url_for("admin"))
    return render_template("dashboard.html") 

@app.route("/booking", methods=["GET", "POST"])
def booking():

    if "user" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":

        customer_name = request.form.get("name")
        customer_phone = request.form.get("phone")
        checkin_date = request.form.get("checkin")
        checkout_date = request.form.get("checkout")
        room_type = request.form.get("room")
        guests_count = request.form.get("guests")

        new_booking = Booking(
            name=customer_name,
            email=session["user"],
            phone=customer_phone,
            room=room_type,
            checkin=checkin_date,
            checkout=checkout_date,
            guests=guests_count
        )

        db.session.add(new_booking)
        db.session.commit()

        flash("Room booked successfully!", "success")
        return redirect(url_for("my_bookings"))

    return render_template("booking.html")

@app.route("/my-bookings")
def my_bookings():

    if "user" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("login"))

    bookings = Booking.query.filter_by(email=session["user"]).all()

    my_bookings_data = []
    grand_total = 0

    for b in bookings:

        nights = 1

        try:
            checkin = datetime.strptime(b.checkin, "%Y-%m-%d")
            checkout = datetime.strptime(b.checkout, "%Y-%m-%d")

            nights = (checkout - checkin).days

            if nights <= 0:
                nights = 1

        except:
            nights = 1

        price = ROOM_PRICES.get(b.room, 0)
        bill = price * nights

        grand_total += bill

        my_bookings_data.append({
            "room": b.room,
            "checkin": b.checkin,
            "checkout": b.checkout,
            "guests": b.guests,
            "nights": nights,
            "price_per_night": price,
            "bill": bill
        })

    return render_template(
        "my_bookings.html",
        my_bookings=my_bookings_data,
        grand_total=grand_total
    )

@app.route("/reviews", methods=["GET", "POST"])
def reviews():
    if request.method == "POST":
        name = request.form.get("reviewer_name")
        rating = request.form.get("rating")
        comments = request.form.get("comments")
        
        new_review = Reviews(
            name=name,
            rating=rating,
            comments=comments
        )

        db.session.add(new_review)
        db.session.commit()

        flash("Thank you! Your review has been submitted successfully.")
        return redirect(url_for("reviews"))
             
    return render_template("reviews.html")

@app.route('/facilities')
def facilities():
    services = {
        "Key hotel services": ["Free Wi-Fi", "Room service", "Concierge service", "Accessible services"],
        "Additional amenities": ["Car rental", "Dry cleaning", "Laundry service", "Luggage storage", "Multilingual staff"],
        "Dining": ["Breakfast buffet", "Bar", "Minibar or fridge"],
        "Fitness & Wellness": ["Outdoor pool", "Fitness center", "Spa", "Steam room"],
        "For families": ["Cots available"],
        "Parking facilities": ["Parking", "Valet parking"]
    }
    return render_template('facilities.html', services=services)

@app.route('/restaurant')
def restaurant():
    msg = session.pop('restaurant_message', None)
    return render_template('restaurant.html',message=msg)

@app.route('/book', methods=['POST'])
def book_table():
    name = request.form.get('customer_name')  
    session['restaurant_message'] = f"Thank you {name}! Your table has been booked for {date}."
    return render_template('success.html', n=name, message=success_msg)

@app.route("/rooms")
def rooms():
    return render_template("rooms.html")

@app.route('/gallery')
def gallery():
    return render_template('gallery.html')

@app.route('/offers')
def offers():
    return render_template('offers.html')

@app.route("/faq")
def faq():
    return render_template("faq.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        fullname = request.form.get('fullname')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
    
        if password != confirm_password:
            flash("Passwords do not match! Please check and try again.", "error")
            return redirect(url_for('register'))
        
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("Email already registered!", "error")
            return redirect(url_for('register'))
        
         
        new_user = User(
            fullname=fullname,
            email=email,
            phone=phone,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))

    return render_template('register.html')

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return redirect(url_for('login'))
        
        if not re.match(EMAIL_REGEX, email):
            flash("Please enter a valid email address (e.g., example@mail.com)", "error")
            return redirect(url_for('login'))
        
        user = User.query.filter_by(email=email,).first()       
        if not user:
            flash("This email address is not registered with us.", "error")
            return redirect(url_for('login'))
        
        if user.password == password:
            session["user"] = email
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for('login'))
        
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None) 
    return redirect(url_for("home")) 

@app.route('/location')
def location():
    return render_template('location.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        
        user = User.query.filter_by(email=email).first()
             
        if user:              
            flash("A password reset link has been sent to your email address.", "success")
            return redirect(url_for('forgot_password'))
        else:           
            flash("This email address is not registered with us.", "error")
            return redirect(url_for('forgot_password'))
            
    return render_template('reset.html') 

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        message = request.form.get("message")

        new_contact = Contact(
            name=name,
            email=email,
            message=message
        )

        db.session.add(new_contact)
        db.session.commit()

        return render_template("submit.html", n=name)

    return render_template("contact.html")

@app.route('/details')
def details():
    return render_template('details.html')

@app.route('/privacy')
@app.route('/terms')
def privacy_policy():
    return render_template('privacy.html')

with app.app_context():
    db.create_all()
    
if __name__ == '__main__': 
    app.run(debug=True)