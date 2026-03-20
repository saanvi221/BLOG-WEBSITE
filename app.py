from flask import Flask, render_template, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

db = SQLAlchemy(app)

# ================= MODELS =================

class Blog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    content = db.Column(db.Text)
    image = db.Column(db.String(200))
    category = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    message = db.Column(db.Text)

# CREATE DB
with app.app_context():
    db.create_all()

# ================= HOME (SEARCH + CATEGORY) =================

@app.route("/")
def home():
    search = request.args.get("q")
    category = request.args.get("category")

    blogs = Blog.query

    # 🔍 SEARCH FIX
    if search:
        blogs = blogs.filter(
            Blog.title.contains(search) |
            Blog.content.contains(search) |
            Blog.category.contains(search)
        )

    # 📂 CATEGORY FILTER
    if category:
        blogs = blogs.filter_by(category=category)

    blogs = blogs.order_by(Blog.created_at.desc()).all()

    recent = Blog.query.order_by(Blog.created_at.desc()).limit(3).all()
    categories = db.session.query(Blog.category).distinct().all()

    return render_template("index.html", blogs=blogs, recent=recent, categories=categories)

# ================= BLOG VIEW =================

@app.route("/blog/<int:id>")
def blog(id):
    blog = Blog.query.get_or_404(id)
    return render_template("blog.html", blog=blog)

# ================= LOGIN =================

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "123":
            session["admin"] = True
            return redirect("/dashboard")
        else:
            error = "Invalid Credentials ❌"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")

# ================= DASHBOARD =================

@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/login")

    blogs = Blog.query.order_by(Blog.created_at.desc()).all()
    messages = Message.query.order_by(Message.id.desc()).all()

    return render_template("dashboard.html", blogs=blogs, messages=messages)

# ================= ADD BLOG =================

@app.route("/add", methods=["POST"])
def add():
    if "admin" not in session:
        return redirect("/login")

    title = request.form["title"]
    content = request.form["content"]
    category = request.form["category"]

    file = request.files.get("image")  # ✅ FIX

    filename = ""

    if file and file.filename != "":
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    new_blog = Blog(title=title, content=content, image=filename, category=category)

    db.session.add(new_blog)
    db.session.commit()

    return redirect("/dashboard")

# ================= DELETE =================

@app.route("/delete/<int:id>")
def delete(id):
    if "admin" not in session:
        return redirect("/login")

    blog = Blog.query.get_or_404(id)
    db.session.delete(blog)
    db.session.commit()

    return redirect("/dashboard")

# ================= EDIT =================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "admin" not in session:
        return redirect("/login")

    blog = Blog.query.get_or_404(id)

    if request.method == "POST":
        blog.title = request.form["title"]
        blog.content = request.form["content"]
        blog.category = request.form["category"]

        file = request.files.get("image")  # ✅ FIX

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            blog.image = filename

        db.session.commit()
        return redirect("/dashboard")

    return render_template("edit.html", blog=blog)

# ================= CONTACT =================

@app.route("/contact", methods=["POST"])
def contact():
    name = request.form["name"]
    email = request.form["email"]
    msg = request.form["message"]

    new_msg = Message(name=name, email=email, message=msg)

    db.session.add(new_msg)
    db.session.commit()

    return redirect("/")

# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True)