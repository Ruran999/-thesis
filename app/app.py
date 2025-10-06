from flask import Flask, render_template, request, flash, url_for, redirect
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from flask_migrate import Migrate
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from forms import RegistrationForm, LoginForm
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
app.config['SECRET_KEY'] = 'your_secret_key'

login_manager = LoginManager(app)
login_manager.login_view = 'login'

class Base(DeclarativeBase):
  pass

db = SQLAlchemy(app, model_class=Base)
migrate = Migrate(app, db)

class Producement(db.Model):
    table_type: Mapped[str] = mapped_column(db.String, nullable=False)
    production_date: Mapped[str] = mapped_column(db.String, primary_key=True, nullable=False)
    motherboard_type: Mapped[str] = mapped_column(db.String, nullable=False)
    conveyor_lane: Mapped[str] = mapped_column(db.String, nullable=False)
    produced_count: Mapped[int] = mapped_column(db.String, nullable=False)

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50), default='user')  # 'user' or 'admin'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        username = form.username.data
        password = generate_password_hash(form.password.data, method='pbkdf2:sha256')
        role = 'admin' if User.query.count() == 0 else 'user'  # First user is admin
        new_user = User(username=username, password=password, role=role)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('index'))
        flash('Login failed. Check your username and password', 'danger')
    return render_template('login.html', form=form)

@app.route('/handle_form', methods=['POST'])
@login_required
def handle_form():
    action = request.form["action"]
    table_type = request.form["table_type"]

    motherboard_type = request.form["motherboard_type"]
    production_date = request.form["production_date"]
    conveyor_lane = request.form["conveyor_lane"]
    produced_count = request.form["produced_count"]

    if any(value is None or value == "" for value in [motherboard_type, production_date, conveyor_lane]):
        return "500"

    if request.method == "POST" and action == "add":
        producement = Producement(
            table_type=table_type,
            production_date=production_date,
            motherboard_type=motherboard_type,
            conveyor_lane=conveyor_lane,
            produced_count=produced_count
        )

        db.session.add(producement)
        db.session.commit()
        return redirect('/')
    else:
      summary = Producement.query.filter(Producement.production_date == production_date and Producement.motherboard_type == motherboard_type and Producement.conveyor_lane == conveyor_lane).first()

      return render_template('summary.html', summary=summary)

    return "200"

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    sections = {
      "ready": "Готовые",
      "defected": "Брак",
      "transfer": "Передача"
    }

    return render_template('index.html', sections=sections, username=current_user.username, role=current_user.role)

if __name__ == '__main__':
    with app.app_context():
       db.create_all()

       app.run(debug=True)
