from flask import Flask,session,render_template,request,url_for,redirect
import json

app = Flask(__name__)

with open('config.json','r')as file:
    key=json.load(file)
    
app.secret_key=key

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/about")
def about():
    return "About this website"

@app.route("/contact")
def contact():
    return "Contact Us"

@app.route("/login",methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        if username == "admin" and password == "123456":
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Wrong username or password")
            
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None) 
    return redirect(url_for("login")) 


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return "<h1>Admin Dashboard!</h1>"


@app.route("/booking", methods=["GET", "POST"])
def booking():
    if request.method == "POST":
        customer_name = request.form.get("name")
        customer_email = request.form.get("email")
        customer_password = request.form.get("password")
        customer_phone = request.form.get("phone")
        
        checkin_date = request.form.get("checkin")
        checkout_date = request.form.get("checkout")
        room_type = request.form.get("room")
        guests_count = request.form.get("guests")

        return render_template("success.html", n=customer_name)
        
    return render_template("booking.html")

@app.route("/reviews", methods=["GET", "POST"])
def reviews():
    if request.method == "POST":
        name = request.form.get("reviewer_name")
        rating = request.form.get("rating")
        comments = request.form.get("comments")
        
        return redirect(url_for("reviews"))
        
    return render_template("reviews.html")

if __name__ == "__main__":
    app.run(debug=True)
