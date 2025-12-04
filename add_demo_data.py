from app import app
from models import db, User, Doctor, Patient, Department, Appointment
from datetime import datetime, timedelta

def add_demo_data():
    with app.app_context():
        if Doctor.query.count() > 0:
            print("Demo data already exists!")
            return

        cardiology = Department.query.filter_by(name='Cardiology').first()
        neurology = Department.query.filter_by(name='Neurology').first()
        orthopedics = Department.query.filter_by(name='Orthopedics').first()
        pediatrics = Department.query.filter_by(name='Pediatrics').first()
        general_medicine = Department.query.filter_by(name='General Medicine').first()

        doctors_data = [
            {
                'username': 'dr.rajesh',
                'email': 'rajesh.kumar@hospital.in',
                'full_name': 'Dr. Rajesh Kumar',
                'phone': '9876543210',
                'password': 'doctor123',
                'department': cardiology,
                'specialization': 'Interventional Cardiology',
                'qualification': 'MBBS, MD, DM (Cardiology)',
                'experience': 15,
                'fee': 1500.00,
                'days': 'Mon,Tue,Wed,Thu,Fri',
                'start': '09:00',
                'end': '17:00'
            },
            {
                'username': 'dr.priya',
                'email': 'priya.sharma@hospital.in',
                'full_name': 'Dr. Priya Sharma',
                'phone': '9876543211',
                'password': 'doctor123',
                'department': neurology,
                'specialization': 'Clinical Neurology',
                'qualification': 'MBBS, MD (Neurology)',
                'experience': 12,
                'fee': 1400.00,
                'days': 'Mon,Wed,Fri',
                'start': '10:00',
                'end': '16:00'
            },
            {
                'username': 'dr.amit',
                'email': 'amit.patel@hospital.in',
                'full_name': 'Dr. Amit Patel',
                'phone': '9876543212',
                'password': 'doctor123',
                'department': orthopedics,
                'specialization': 'Sports Medicine',
                'qualification': 'MBBS, MS (Orthopedics)',
                'experience': 10,
                'fee': 1300.00,
                'days': 'Tue,Thu,Sat',
                'start': '08:00',
                'end': '14:00'
            },
            {
                'username': 'dr.sneha',
                'email': 'sneha.reddy@hospital.in',
                'full_name': 'Dr. Sneha Reddy',
                'phone': '9876543213',
                'password': 'doctor123',
                'department': pediatrics,
                'specialization': 'Child Healthcare',
                'qualification': 'MBBS, MD (Pediatrics)',
                'experience': 8,
                'fee': 1200.00,
                'days': 'Mon,Tue,Wed,Thu,Fri',
                'start': '09:00',
                'end': '17:00'
            },
            {
                'username': 'dr.vikram',
                'email': 'vikram.singh@hospital.in',
                'full_name': 'Dr. Vikram Singh',
                'phone': '9876543214',
                'password': 'doctor123',
                'department': general_medicine,
                'specialization': 'General Practice',
                'qualification': 'MBBS, MD',
                'experience': 20,
                'fee': 1000.00,
                'days': 'Mon,Tue,Wed,Thu,Fri,Sat',
                'start': '08:00',
                'end': '18:00'
            }
        ]

        print("Adding demo doctors...")
        for doc_data in doctors_data:
            user = User(
                username=doc_data['username'],
                email=doc_data['email'],
                full_name=doc_data['full_name'],
                phone=doc_data['phone'],
                role='doctor'
            )
            user.set_password(doc_data['password'])
            db.session.add(user)
            db.session.flush()

            doctor = Doctor(
                user_id=user.id,
                department_id=doc_data['department'].id,
                specialization=doc_data['specialization'],
                qualification=doc_data['qualification'],
                experience_years=doc_data['experience'],
                consultation_fee=doc_data['fee'],
                available_days=doc_data['days'],
                available_time_start=doc_data['start'],
                available_time_end=doc_data['end'],
                is_available=True
            )
            db.session.add(doctor)

        patients_data = [
            {
                'username': 'arjun.verma',
                'email': 'arjun.verma@gmail.com',
                'full_name': 'Arjun Verma',
                'phone': '9123456789',
                'password': 'patient123',
                'dob': datetime(1985, 5, 15).date(),
                'gender': 'Male',
                'blood_group': 'O+',
                'address': 'Flat 204, Shanti Apartments, Koramangala, Bangalore - 560034',
                'medical_history': 'No known allergies. Previous appendectomy in 2018.'
            },
            {
                'username': 'ananya.iyer',
                'email': 'ananya.iyer@gmail.com',
                'full_name': 'Ananya Iyer',
                'phone': '9123456790',
                'password': 'patient123',
                'dob': datetime(1990, 8, 22).date(),
                'gender': 'Female',
                'blood_group': 'A+',
                'address': 'House 12, MG Road, Anna Nagar, Chennai - 600040',
                'medical_history': 'Allergic to penicillin. Type 2 Diabetes under control.'
            },
            {
                'username': 'ravi.nair',
                'email': 'ravi.nair@gmail.com',
                'full_name': 'Ravi Nair',
                'phone': '9123456791',
                'password': 'patient123',
                'dob': datetime(1978, 3, 10).date(),
                'gender': 'Male',
                'blood_group': 'B+',
                'address': '45/B, Gandhi Nagar, Pune - 411001',
                'medical_history': 'Hypertension managed with medication. Family history of heart disease.'
            }
        ]

        print("Adding demo patients...")
        patient_objects = []
        for pat_data in patients_data:
            user = User(
                username=pat_data['username'],
                email=pat_data['email'],
                full_name=pat_data['full_name'],
                phone=pat_data['phone'],
                role='patient'
            )
            user.set_password(pat_data['password'])
            db.session.add(user)
            db.session.flush()

            patient = Patient(
                user_id=user.id,
                date_of_birth=pat_data['dob'],
                gender=pat_data['gender'],
                address=pat_data['address'],
                blood_group=pat_data['blood_group'],
                medical_history=pat_data['medical_history']
            )
            db.session.add(patient)
            patient_objects.append(patient)

        db.session.commit()

        print("Adding demo appointments...")
        doctors = Doctor.query.all()

        appointments_data = [
            {
                'patient': patient_objects[0],
                'doctor': doctors[0],
                'date': datetime.now().date() + timedelta(days=2),
                'time': '10:00',
                'reason': 'Routine cardiac checkup and ECG',
                'status': 'Booked'
            },
            {
                'patient': patient_objects[1],
                'doctor': doctors[3],
                'date': datetime.now().date() + timedelta(days=5),
                'time': '14:00',
                'reason': 'Child vaccination consultation',
                'status': 'Booked'
            },
            {
                'patient': patient_objects[2],
                'doctor': doctors[4],
                'date': datetime.now().date() + timedelta(days=1),
                'time': '11:00',
                'reason': 'Blood pressure monitoring and medication review',
                'status': 'Booked'
            }
        ]

        for apt_data in appointments_data:
            appointment = Appointment(
                patient_id=apt_data['patient'].id,
                doctor_id=apt_data['doctor'].id,
                appointment_date=apt_data['date'],
                appointment_time=apt_data['time'],
                reason=apt_data['reason'],
                status=apt_data['status']
            )
            db.session.add(appointment)

        db.session.commit()
        print("Demo data added successfully!")
        print("\n=== Demo Login Credentials ===")
        print("\nAdmin:")
        print("  Username: admin")
        print("  Password: admin123")
        print("\nDoctors:")
        print("  Username: dr.rajesh, dr.priya, dr.amit, dr.sneha, dr.vikram")
        print("  Password: doctor123")
        print("\nPatients:")
        print("  Username: arjun.verma, ananya.iyer, ravi.nair")
        print("  Password: patient123")
        print("\n==============================")

if __name__ == '__main__':
    add_demo_data()
