# Hospital Ophthalmology Department Database System

A desktop eye clinic management system built with **MySQL** and **Python (Tkinter)**. Team database project, Fall 2026.

## Features

- **Dashboard** for an overview of the clinic
- **Patients:** add, edit and delete patient records
- **Appointments:** book, edit, cancel (with a reason) and delete
- **Exams & Tests:** eye exams (visual acuity, eye pressure) and tests (OCT, visual field, fundus photography)
- **Prescriptions:** medication and glasses prescriptions
- **Billing:** invoices, payments and refunds
- **Doctors & Staff:** doctors, nurses, receptionists and doctors’ working hours

## Database Design

The schema has 29 tables, with primary and foreign keys, `CHECK` constraints and 8 triggers that:

- prevent double booking of a room or doctor in reservations
- require the correct, reserved room for appointments, tests and surgeries
- keep new appointments within the doctor’s working hours
- cancel the room reservation when an appointment or surgery is cancelled

The ERD and relational schema are in the [`docs`](docs) folder.

## Tech Stack

MySQL 8.0.16+, Python 3, Tkinter, mysql-connector-python

## Project Structure

```
├── app/
│   └── Final_Eye_Clinic_GUI.py
├── database/
│   └── Final_Eye_Clinic.sql
├── docs/
│   ├── Final_Eye_Clinic_ERD.pdf
│   ├── Final_Eye_Clinic_ERD.drawio
│   ├── Final_Eye_Clinic_Schema.pdf
│   └── Final_Eye_Clinic_Schema_v2.drawio
└── README.md
```

## Getting Started

1. Install the connector:
   ```bash
   pip install mysql-connector-python
   ```
2. Create the database and load the sample data. **Warning:** the script drops any existing `eye_clinic` database.
   ```bash
   mysql -u root -p < database/Final_Eye_Clinic.sql
   ```
3. Run the app and enter your MySQL root password when asked:
   ```bash
   python app/Final_Eye_Clinic_GUI.py
   ```

## My Contribution

- Built the foundation of the ERD and wrote the SQL code.
- Assisted in developing the Tkinter GUI connected to the database.

## Note

This is an educational prototype that uses demo data only. It is not a production-ready medical system.
