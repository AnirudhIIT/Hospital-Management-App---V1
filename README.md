# Hospital Management System

A comprehensive web-based Hospital Management System built with Flask for managing hospital operations including doctors, patients, and appointments.

## Features

### Admin Features
- Manage doctors (add, edit, delete)
- View all patients and appointments
- Search functionality for doctors and patients
- Department management

### Doctor Features
- View appointments (today's and upcoming)
- Complete appointments with diagnosis and prescriptions
- View patient medical history
- Manage appointment status

### Patient Features
- Register and manage profile
- Search and view doctors by department/specialization
- Book, reschedule, and cancel appointments
- View treatment history and prescriptions

## Technology Stack

- **Backend**: Flask 3.0.0
- **Database**: SQLite (programmatically created)
- **Frontend**: Bootstrap 5, Jinja2 templates
- **Authentication**: Flask-Login with password hashing

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Steps to Run

1. **Navigate to project directory**
   ```bash
   cd hms
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Open in browser**
   ```
   http://127.0.0.1:5000
   ```

5. **(Optional) Add demo data**
   ```bash
   python add_demo_data.py
   ```

## Default Login Credentials

### Admin
- Username: `admin`
- Password: `admin123`

### Demo Doctors (Password: `doctor123`)
- `dr.rajesh` - Dr. Rajesh Kumar (Cardiology)
- `dr.priya` - Dr. Priya Sharma (Neurology)
- `dr.amit` - Dr. Amit Patel (Orthopedics)
- `dr.sneha` - Dr. Sneha Reddy (Pediatrics)
- `dr.vikram` - Dr. Vikram Singh (General Medicine)

### Demo Patients (Password: `patient123`)
- `arjun.verma` - Arjun Verma
- `ananya.iyer` - Ananya Iyer
- `ravi.nair` - Ravi Nair

## Project Structure

```
hms/
├── app.py                  # Main application with all routes
├── models.py              # Database models
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── add_demo_data.py      # Script to populate demo data
├── instance/
│   └── hospital.db       # SQLite database (auto-created)
├── templates/            # HTML templates (21 files)
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   └── ... (more templates)
├── static/
│   └── css/
│       └── custom.css    # Custom styling
└── README.md
```

## Database Schema

The system uses 6 main tables:
- **User** - Authentication and user information
- **Department** - Hospital departments
- **Doctor** - Doctor profiles and availability
- **Patient** - Patient information and medical history
- **Appointment** - Appointment bookings
- **Treatment** - Medical records and prescriptions

## Key Features Implemented

✅ Role-based access control (Admin, Doctor, Patient)
✅ Secure password hashing
✅ Appointment conflict prevention
✅ Search and filter functionality
✅ Medical history tracking
✅ Treatment record management
✅ Responsive design with Bootstrap 5

## Security Features

- Password hashing using Werkzeug
- Session management with Flask-Login
- Role-based route protection
- SQL injection prevention (SQLAlchemy ORM)
- XSS protection (Jinja2 auto-escaping)

## Author

Developed as part of MAD-1 Project submission.

## License

This project is for educational purposes.
