from flask import Flask, render_template, request, redirect, session
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

app.secret_key = "basil_secret_key"

# Temporary user store
users = {}

# Deterministic height prediction
def predict_height(temp, humidity, light, ph, tds):
    height = (
        0.08 * temp +
        0.05 * humidity +
        0.01 * light +
        0.9 * ph +
        0.002 * tds -
        4.2496
    )
    return round(height, 2)

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        users[request.form["username"]] = request.form["password"]
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]
        if u in users and users[u] == p:
            session["user"] = u
            return redirect("/predict")
        return "Invalid credentials"
    return render_template("login.html")

@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "user" not in session:
        return redirect("/login")

    result = None
    if request.method == "POST":
        result = predict_height(
            float(request.form["temperature"]),
            float(request.form["humidity"]),
            float(request.form["light"]),
            float(request.form["ph"]),
            float(request.form["tds"])
        )

    return render_template("predict.html", result=result)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
