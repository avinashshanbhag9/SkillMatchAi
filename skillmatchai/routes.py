import os
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, make_response, current_app as app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from bson.objectid import ObjectId
import pdfkit
import pytz # Import the pytz library

from .forms import SignupForm, LoginForm
from .models import User
from .services import extract_text_from_file, get_expert_mock_analysis
from . import mongo

main = Blueprint('main', __name__)

@main.route('/')
@main.route('/index')
def home():
    return render_template('index.html')

@main.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        username = form.username.data
        email = form.email.data
        password = form.password.data

        if mongo.db.users.find_one({"email": email}):
            flash("An account with that email already exists.", "warning")
            return redirect(url_for('main.signup'))

        hashed_password = generate_password_hash(password)
        mongo.db.users.insert_one({
            'username': username,
            'email': email,
            'password': hashed_password
        })
        
        flash("Account created successfully! Please log in.", "success")
        return redirect(url_for('main.login'))
    return render_template('signup.html', form=form, title='Sign Up')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user_data = mongo.db.users.find_one({'email': form.email.data})
        if user_data and check_password_hash(user_data['password'], form.password.data):
            user_obj = User(user_data)
            login_user(user_obj, remember=form.remember_me.data)
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    return render_template('login.html', form=form, title='Login')

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.home'))

@main.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        if 'resume' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        
        resume_file = request.files['resume']
        if resume_file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
        
        if resume_file:
            filename = secure_filename(resume_file.filename)
            upload_folder = os.path.join(os.getcwd(), 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            file_path = os.path.join(upload_folder, filename)
            resume_file.save(file_path)
            
            resume_text = extract_text_from_file(file_path, filename)
            job_description_text = request.form.get('job_description')
            os.remove(file_path)

            if not resume_text:
                flash("Could not read the resume file. Please ensure it is a valid PDF or DOCX document.", "danger")
                return redirect(url_for('main.dashboard'))

            analysis_report = get_expert_mock_analysis(resume_text, job_description_text)
            
            report_id = mongo.db.reports.insert_one({
                'user_id': current_user.id,
                'created_at': datetime.utcnow(),
                'report_data': analysis_report
            }).inserted_id
            
            return redirect(url_for('main.view_report', report_id=report_id))
    
    reports = list(mongo.db.reports.find({'user_id': current_user.id}).sort('created_at', -1))
    
    # Pass the pytz library to the template for timezone conversion
    return render_template('dashboard.html', title='Dashboard', reports=reports, pytz=pytz)

@main.route('/report/<report_id>')
@login_required
def view_report(report_id):
    report = mongo.db.reports.find_one_or_404({'_id': ObjectId(report_id)})
    if report['user_id'] != current_user.id:
        return "Unauthorized", 403
    
    return render_template('report.html', report=report['report_data'], report_id=report_id, title="Analysis Report")

@main.route('/report/<report_id>/download')
@login_required
def download_report(report_id):
    """Generates and downloads a PDF of the report."""
    report = mongo.db.reports.find_one_or_404({'_id': ObjectId(report_id)})
    if report['user_id'] != current_user.id:
        return "Unauthorized", 403

    rendered_html = render_template('report_pdf.html', report=report['report_data'])
    
    # --- ADD THIS OPTIONS DICTIONARY ---
    # This explicitly tells wkhtmltopdf to render background colors and images
    options = {
        'enable-local-file-access': None,
        'print-media-type': True,
        'enable-background': True # This is the most important option
    }
    # ---
    
    try:
        path_wkhtmltopdf = r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe'
        config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)
        # Pass the options to pdfkit
        pdf = pdfkit.from_string(rendered_html, False, configuration=config, options=options)
    except (FileNotFoundError, OSError):
        # Pass the options for Mac/Linux as well
        pdf = pdfkit.from_string(rendered_html, False, options=options)
    
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=SkillMatchAI_Report_{report_id}.pdf'
    
    return response

# --- THIS IS THE NEWLY ADDED DELETE FUNCTION ---
@main.route('/report/<report_id>/delete', methods=['POST'])
@login_required
def delete_report(report_id):
    """Deletes a specific report."""
    report = mongo.db.reports.find_one_or_404({'_id': ObjectId(report_id)})
    
    # Ensure the user owns the report before deleting
    if report['user_id'] != current_user.id:
        flash('You do not have permission to delete this report.', 'danger')
        return "Unauthorized", 403

    mongo.db.reports.delete_one({'_id': ObjectId(report_id)})
    flash('Report deleted successfully.', 'success')
    return redirect(url_for('main.dashboard'))