from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from functools import wraps
from models import db, User, Doctor, Patient, Department, Appointment, Treatment
from config import Config
from datetime import datetime, date

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))


def role_required(*roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('login'))
            if current_user.role not in roles:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('dashboard'))
            return func(*args, **kwargs)
        return wrapper
    return decorator


def setup_database():
    with app.app_context():
        db.create_all()

        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@hospital.com',
                full_name='System Administrator',
                role='admin',
                phone='1234567890'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)

            dept_list = [
                Department(name='Cardiology', description='Heart and cardiovascular system'),
                Department(name='Neurology', description='Brain and nervous system'),
                Department(name='Orthopedics', description='Bones and muscles'),
                Department(name='Pediatrics', description='Children healthcare'),
                Department(name='General Medicine', description='General health issues'),
            ]
            for d in dept_list:
                db.session.add(d)

            db.session.commit()
            print('Database initialized with admin user and departments!')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        uname = request.form.get('username')
        pwd = request.form.get('password')

        found_user = User.query.filter_by(username=uname).first()

        if found_user and found_user.check_password(pwd):
            login_user(found_user)
            flash(f'Welcome back, {found_user.full_name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        uname = request.form.get('username')
        email = request.form.get('email')
        pwd = request.form.get('password')
        fname = request.form.get('full_name')
        phone_num = request.form.get('phone')
        dob = request.form.get('date_of_birth')
        gender = request.form.get('gender')
        addr = request.form.get('address')
        blood = request.form.get('blood_group')

        if User.query.filter_by(username=uname).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))

        new_user = User(
            username=uname,
            email=email,
            full_name=fname,
            phone=phone_num,
            role='patient'
        )
        new_user.set_password(pwd)
        db.session.add(new_user)
        db.session.flush()

        new_patient = Patient(
            user_id=new_user.id,
            date_of_birth=datetime.strptime(dob, '%Y-%m-%d').date() if dob else None,
            gender=gender,
            address=addr,
            blood_group=blood
        )
        db.session.add(new_patient)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('show_admin_dashboard'))
    elif current_user.role == 'doctor':
        return redirect(url_for('show_doctor_dashboard'))
    elif current_user.role == 'patient':
        return redirect(url_for('show_patient_dashboard'))


@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def show_admin_dashboard():
    docs_count = Doctor.query.count()
    patients_count = Patient.query.count()
    appointments_count = Appointment.query.count()
    pending_count = Appointment.query.filter_by(status='Booked').count()

    recent_apps = Appointment.query.order_by(Appointment.created_at.desc()).limit(10).all()

    return render_template('admin_dashboard.html',
                         total_doctors=docs_count,
                         total_patients=patients_count,
                         total_appointments=appointments_count,
                         pending_appointments=pending_count,
                         recent_appointments=recent_apps)


@app.route('/admin/doctors')
@login_required
@role_required('admin')
def list_doctors():
    search_term = request.args.get('search', '')

    if search_term:
        docs = Doctor.query.join(User).filter(
            (User.full_name.contains(search_term)) |
            (Doctor.specialization.contains(search_term))
        ).all()
    else:
        docs = Doctor.query.all()

    return render_template('admin_doctors.html', doctors=docs, search_query=search_term)


@app.route('/admin/doctor/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_new_doctor():
    if request.method == 'POST':
        uname = request.form.get('username')
        email = request.form.get('email')
        pwd = request.form.get('password')
        fname = request.form.get('full_name')
        phone_num = request.form.get('phone')
        dept_id = request.form.get('department_id')
        spec = request.form.get('specialization')
        qual = request.form.get('qualification')
        exp = request.form.get('experience_years')
        fee = request.form.get('consultation_fee')
        days = ','.join(request.form.getlist('available_days'))
        start_time = request.form.get('available_time_start')
        end_time = request.form.get('available_time_end')

        if User.query.filter_by(username=uname).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('add_new_doctor'))

        doc_user = User(
            username=uname,
            email=email,
            full_name=fname,
            phone=phone_num,
            role='doctor'
        )
        doc_user.set_password(pwd)
        db.session.add(doc_user)
        db.session.flush()

        doc_profile = Doctor(
            user_id=doc_user.id,
            department_id=dept_id,
            specialization=spec,
            qualification=qual,
            experience_years=int(exp) if exp else None,
            consultation_fee=float(fee) if fee else None,
            available_days=days,
            available_time_start=start_time,
            available_time_end=end_time,
            is_available=True
        )
        db.session.add(doc_profile)
        db.session.commit()

        flash(f'Doctor {fname} added successfully!', 'success')
        return redirect(url_for('list_doctors'))

    depts = Department.query.all()
    return render_template('admin_add_doctor.html', departments=depts)


@app.route('/admin/doctor/edit/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit_doctor_profile(doctor_id):
    doc = Doctor.query.get_or_404(doctor_id)

    if request.method == 'POST':
        doc.user.full_name = request.form.get('full_name')
        doc.user.email = request.form.get('email')
        doc.user.phone = request.form.get('phone')
        doc.department_id = request.form.get('department_id')
        doc.specialization = request.form.get('specialization')
        doc.qualification = request.form.get('qualification')
        doc.experience_years = int(request.form.get('experience_years')) if request.form.get('experience_years') else None
        doc.consultation_fee = float(request.form.get('consultation_fee')) if request.form.get('consultation_fee') else None
        doc.available_days = ','.join(request.form.getlist('available_days'))
        doc.available_time_start = request.form.get('available_time_start')
        doc.available_time_end = request.form.get('available_time_end')
        doc.is_available = request.form.get('is_available') == 'on'

        new_pwd = request.form.get('new_password')
        if new_pwd:
            doc.user.set_password(new_pwd)

        db.session.commit()
        flash(f'Doctor {doc.user.full_name} updated successfully!', 'success')
        return redirect(url_for('list_doctors'))

    depts = Department.query.all()
    return render_template('admin_edit_doctor.html', doctor=doc, departments=depts)


@app.route('/admin/doctor/delete/<int:doctor_id>', methods=['POST'])
@login_required
@role_required('admin')
def remove_doctor(doctor_id):
    doc = Doctor.query.get_or_404(doctor_id)
    user = doc.user

    db.session.delete(doc)
    db.session.delete(user)
    db.session.commit()

    flash('Doctor deleted successfully!', 'success')
    return redirect(url_for('list_doctors'))


@app.route('/admin/patients')
@login_required
@role_required('admin')
def list_patients():
    search_term = request.args.get('search', '')

    if search_term:
        patients_list = Patient.query.join(User).filter(
            (User.full_name.contains(search_term)) |
            (User.email.contains(search_term)) |
            (User.phone.contains(search_term)) |
            (Patient.id == int(search_term) if search_term.isdigit() else False)
        ).all()
    else:
        patients_list = Patient.query.all()

    return render_template('admin_patients.html', patients=patients_list, search_query=search_term)


@app.route('/admin/patient/delete/<int:patient_id>', methods=['POST'])
@login_required
@role_required('admin')
def remove_patient(patient_id):
    pat = Patient.query.get_or_404(patient_id)
    user = pat.user

    db.session.delete(pat)
    db.session.delete(user)
    db.session.commit()

    flash('Patient deleted successfully!', 'success')
    return redirect(url_for('list_patients'))


@app.route('/admin/appointments')
@login_required
@role_required('admin')
def view_all_appointments():
    status_filter = request.args.get('status', '')

    if status_filter:
        apps = Appointment.query.filter_by(status=status_filter).order_by(Appointment.appointment_date.desc()).all()
    else:
        apps = Appointment.query.order_by(Appointment.appointment_date.desc()).all()

    return render_template('admin_appointments.html', appointments=apps, status_filter=status_filter)


@app.route('/doctor/dashboard')
@login_required
@role_required('doctor')
def show_doctor_dashboard():
    doc = Doctor.query.filter_by(user_id=current_user.id).first()

    today_date = date.today()
    todays_apps = Appointment.query.filter_by(
        doctor_id=doc.id,
        appointment_date=today_date
    ).all()

    upcoming_apps = Appointment.query.filter(
        Appointment.doctor_id == doc.id,
        Appointment.appointment_date >= today_date,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date).limit(10).all()

    patient_count = Appointment.query.filter_by(doctor_id=doc.id).distinct(Appointment.patient_id).count()

    return render_template('doctor_dashboard.html',
                         doctor=doc,
                         today_appointments=todays_apps,
                         upcoming_appointments=upcoming_apps,
                         total_patients=patient_count)


@app.route('/doctor/appointments')
@login_required
@role_required('doctor')
def doctor_appointments_list():
    doc = Doctor.query.filter_by(user_id=current_user.id).first()
    status_filter = request.args.get('status', '')

    if status_filter:
        apps = Appointment.query.filter_by(doctor_id=doc.id, status=status_filter).order_by(Appointment.appointment_date.desc()).all()
    else:
        apps = Appointment.query.filter_by(doctor_id=doc.id).order_by(Appointment.appointment_date.desc()).all()

    return render_template('doctor_appointments.html', appointments=apps, status_filter=status_filter)


@app.route('/doctor/appointment/<int:appointment_id>/complete', methods=['GET', 'POST'])
@login_required
@role_required('doctor')
def complete_appointment(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    doc = Doctor.query.filter_by(user_id=current_user.id).first()

    if appt.doctor_id != doc.id:
        flash('You do not have permission to access this appointment.', 'danger')
        return redirect(url_for('doctor_appointments_list'))

    if request.method == 'POST':
        diag = request.form.get('diagnosis')
        presc = request.form.get('prescription')
        notes = request.form.get('notes')
        followup = request.form.get('follow_up_date')

        treatment = Treatment(
            appointment_id=appt.id,
            diagnosis=diag,
            prescription=presc,
            notes=notes,
            follow_up_date=datetime.strptime(followup, '%Y-%m-%d').date() if followup else None
        )
        db.session.add(treatment)

        appt.status = 'Completed'
        db.session.commit()

        flash('Treatment details saved and appointment marked as completed!', 'success')
        return redirect(url_for('doctor_appointments_list'))

    past_visits = Appointment.query.filter_by(
        patient_id=appt.patient_id,
        status='Completed'
    ).join(Treatment).order_by(Appointment.appointment_date.desc()).all()

    return render_template('doctor_complete_appointment.html',
                         appointment=appt,
                         patient_history=past_visits)


@app.route('/doctor/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
@role_required('doctor')
def cancel_doctor_appointment(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    doc = Doctor.query.filter_by(user_id=current_user.id).first()

    if appt.doctor_id != doc.id:
        flash('You do not have permission to cancel this appointment.', 'danger')
        return redirect(url_for('doctor_appointments_list'))

    if appt.status != 'Booked':
        flash('Only booked appointments can be cancelled.', 'warning')
        return redirect(url_for('doctor_appointments_list'))

    appt.status = 'Cancelled'
    db.session.commit()

    flash('Appointment cancelled successfully.', 'info')
    return redirect(url_for('doctor_appointments_list'))


@app.route('/doctor/patient/<int:patient_id>/history')
@login_required
@role_required('doctor')
def view_patient_history(patient_id):
    pat = Patient.query.get_or_404(patient_id)

    apps = Appointment.query.filter_by(
        patient_id=patient_id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()

    return render_template('doctor_patient_history.html', patient=pat, appointments=apps)


@app.route('/patient/dashboard')
@login_required
@role_required('patient')
def show_patient_dashboard():
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    upcoming_apps = Appointment.query.filter_by(
        patient_id=pat.id,
        status='Booked'
    ).order_by(Appointment.appointment_date).limit(5).all()

    recent_treatments = Appointment.query.filter_by(
        patient_id=pat.id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).limit(5).all()

    depts = Department.query.all()

    return render_template('patient_dashboard.html',
                         patient=pat,
                         upcoming_appointments=upcoming_apps,
                         recent_treatments=recent_treatments,
                         departments=depts)


@app.route('/patient/profile', methods=['GET', 'POST'])
@login_required
@role_required('patient')
def edit_patient_profile():
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.email = request.form.get('email')
        current_user.phone = request.form.get('phone')

        pat.date_of_birth = datetime.strptime(request.form.get('date_of_birth'), '%Y-%m-%d').date() if request.form.get('date_of_birth') else None
        pat.gender = request.form.get('gender')
        pat.address = request.form.get('address')
        pat.blood_group = request.form.get('blood_group')
        pat.medical_history = request.form.get('medical_history')

        new_pwd = request.form.get('new_password')
        if new_pwd:
            current_user.set_password(new_pwd)

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('edit_patient_profile'))

    return render_template('patient_profile.html', patient=pat)


@app.route('/patient/doctors')
@login_required
@role_required('patient')
def search_doctors():
    search_term = request.args.get('search', '')
    dept_id = request.args.get('department', '')

    docs_query = Doctor.query.filter_by(is_available=True)

    if search_term:
        docs_query = docs_query.join(User).filter(
            (User.full_name.contains(search_term)) |
            (Doctor.specialization.contains(search_term))
        )

    if dept_id:
        docs_query = docs_query.filter_by(department_id=dept_id)

    docs = docs_query.all()
    depts = Department.query.all()

    return render_template('patient_search_doctors.html',
                         doctors=docs,
                         departments=depts,
                         search_query=search_term,
                         selected_department=dept_id)


@app.route('/patient/book-appointment/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@role_required('patient')
def book_appointment(doctor_id):
    doc = Doctor.query.get_or_404(doctor_id)
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        appt_date = request.form.get('appointment_date')
        appt_time = request.form.get('appointment_time')
        reason = request.form.get('reason')

        conflict = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_date=datetime.strptime(appt_date, '%Y-%m-%d').date(),
            appointment_time=appt_time,
            status='Booked'
        ).first()

        if conflict:
            flash('This time slot is already booked. Please choose another time.', 'warning')
            return redirect(url_for('book_appointment', doctor_id=doctor_id))

        new_appt = Appointment(
            patient_id=pat.id,
            doctor_id=doctor_id,
            appointment_date=datetime.strptime(appt_date, '%Y-%m-%d').date(),
            appointment_time=appt_time,
            reason=reason,
            status='Booked'
        )
        db.session.add(new_appt)
        db.session.commit()

        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('my_appointments'))

    return render_template('patient_book_appointment.html', doctor=doc)


@app.route('/patient/appointments')
@login_required
@role_required('patient')
def my_appointments():
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    apps = Appointment.query.filter_by(patient_id=pat.id).order_by(Appointment.appointment_date.desc()).all()

    return render_template('patient_appointments.html', appointments=apps)


@app.route('/patient/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
@role_required('patient')
def cancel_my_appointment(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    if appt.patient_id != pat.id:
        flash('You do not have permission to cancel this appointment.', 'danger')
        return redirect(url_for('my_appointments'))

    if appt.status != 'Booked':
        flash('Only booked appointments can be cancelled.', 'warning')
        return redirect(url_for('my_appointments'))

    appt.status = 'Cancelled'
    db.session.commit()

    flash('Appointment cancelled successfully.', 'info')
    return redirect(url_for('my_appointments'))


@app.route('/patient/appointment/<int:appointment_id>/reschedule', methods=['GET', 'POST'])
@login_required
@role_required('patient')
def reschedule_appointment(appointment_id):
    appt = Appointment.query.get_or_404(appointment_id)
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    if appt.patient_id != pat.id:
        flash('You do not have permission to reschedule this appointment.', 'danger')
        return redirect(url_for('my_appointments'))

    if appt.status != 'Booked':
        flash('Only booked appointments can be rescheduled.', 'warning')
        return redirect(url_for('my_appointments'))

    if request.method == 'POST':
        new_date_str = request.form.get('appointment_date')
        new_time = request.form.get('appointment_time')

        conflict = Appointment.query.filter_by(
            doctor_id=appt.doctor_id,
            appointment_date=datetime.strptime(new_date_str, '%Y-%m-%d').date(),
            appointment_time=new_time,
            status='Booked'
        ).filter(Appointment.id != appt.id).first()

        if conflict:
            flash('This time slot is already booked. Please choose another time.', 'warning')
            return redirect(url_for('reschedule_appointment', appointment_id=appointment_id))

        appt.appointment_date = datetime.strptime(new_date_str, '%Y-%m-%d').date()
        appt.appointment_time = new_time
        db.session.commit()

        flash('Appointment rescheduled successfully!', 'success')
        return redirect(url_for('my_appointments'))

    return render_template('patient_reschedule_appointment.html', appointment=appt)


@app.route('/patient/treatment-history')
@login_required
@role_required('patient')
def my_treatment_history():
    pat = Patient.query.filter_by(user_id=current_user.id).first()

    treatments = Appointment.query.filter_by(
        patient_id=pat.id,
        status='Completed'
    ).order_by(Appointment.appointment_date.desc()).all()

    return render_template('patient_treatment_history.html', treatments=treatments)


if __name__ == '__main__':
    setup_database()
    app.run(debug=True)
