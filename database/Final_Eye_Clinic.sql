-- Eye Clinic Database (MySQL 8.0.16+)
DROP DATABASE IF EXISTS eye_clinic;
CREATE DATABASE eye_clinic;
USE eye_clinic;

-- ========== People ==========
CREATE TABLE Person (
  SSN CHAR(14) PRIMARY KEY,
  F_name VARCHAR(50) NOT NULL,
  L_name VARCHAR(50) NOT NULL,
  Gender VARCHAR(50) NOT NULL,
  Birth_date DATE NOT NULL,
  Address VARCHAR(255),
  Email VARCHAR(50)
);

-- Age is derived from Birth_date, so we do not store it
CREATE TABLE Person_Phone (
  SSN CHAR(14),
  Phone VARCHAR(50),
  PRIMARY KEY (SSN, Phone),
  FOREIGN KEY (SSN) REFERENCES Person(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Patient (
  SSN CHAR(14) PRIMARY KEY,
  Patient_number VARCHAR(50) NOT NULL UNIQUE,
  Registration_date DATE NOT NULL,
  Current_status VARCHAR(50),
  Blood_pressure VARCHAR(50),
  Heart_rate INT,
  Temperature DECIMAL(5,2),
  FOREIGN KEY (SSN) REFERENCES Person(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Staff (
  SSN CHAR(14) PRIMARY KEY,
  Hire_date DATE NOT NULL,
  Salary DECIMAL(10,2) NOT NULL CHECK (Salary >= 0),
  FOREIGN KEY (SSN) REFERENCES Person(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Doctor (
  SSN CHAR(14) PRIMARY KEY,
  License_number VARCHAR(50) NOT NULL UNIQUE,
  Subspecialty VARCHAR(50) NOT NULL,
  Degree VARCHAR(50) NOT NULL,
  FOREIGN KEY (SSN) REFERENCES Staff(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

-- Schedule: multivalued composite attribute of Doctor
CREATE TABLE Doctor_Schedule (
  Doctor_SSN CHAR(14),
  Day VARCHAR(30) CHECK (Day IN ('Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday')),
  Start_time TIME,
  End_time TIME NOT NULL,
  PRIMARY KEY (Doctor_SSN, Day, Start_time),
  CHECK (End_time > Start_time),
  FOREIGN KEY (Doctor_SSN) REFERENCES Doctor(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Nurse (
  SSN CHAR(14) PRIMARY KEY,
  License_number VARCHAR(50) NOT NULL UNIQUE,
  Qualification VARCHAR(50) NOT NULL,
  FOREIGN KEY (SSN) REFERENCES Staff(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

-- Shifts: multivalued attribute of Nurse
CREATE TABLE Nurse_Shift (
  Nurse_SSN CHAR(14),
  Shift VARCHAR(30) CHECK (Shift IN ('Morning','Evening','Night')),
  PRIMARY KEY (Nurse_SSN, Shift),
  FOREIGN KEY (Nurse_SSN) REFERENCES Nurse(SSN) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE Receptionist (
  SSN CHAR(14) PRIMARY KEY,
  Desk_number INT NOT NULL,
  FOREIGN KEY (SSN) REFERENCES Staff(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

-- ========== Patient records ==========
CREATE TABLE Admission (
  Admission_ID INT AUTO_INCREMENT PRIMARY KEY,
  Patient_SSN CHAR(14) NOT NULL,
  Admission_date DATE NOT NULL,
  Discharge_date DATE,
  CHECK (Discharge_date >= Admission_date),
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE
);

CREATE TABLE Medical_History (
  History_ID INT AUTO_INCREMENT PRIMARY KEY,
  Patient_SSN CHAR(14) NOT NULL,
  Type VARCHAR(30) NOT NULL CHECK (Type IN ('Chronic disease','Allergy','Previous eye surgery')),
  Condition_name VARCHAR(50) NOT NULL,
  Date_recorded DATE NOT NULL,
  Notes VARCHAR(255),
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE TABLE Treats (
  Patient_SSN CHAR(14),
  Doctor_SSN CHAR(14),
  Weekly_hours DECIMAL(5,2) NOT NULL CHECK (Weekly_hours BETWEEN 0 AND 168),
  PRIMARY KEY (Patient_SSN, Doctor_SSN),
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Doctor_SSN) REFERENCES Doctor(SSN) ON UPDATE CASCADE
);

-- ========== Rooms and visits ==========
CREATE TABLE Room (
  Room_number VARCHAR(50) PRIMARY KEY,
  Room_type VARCHAR(30) NOT NULL CHECK (Room_type IN ('Examination','Test','Operating')),
  Floor VARCHAR(50) NOT NULL
);

-- Reserves: relationship (action). The doctor reserves a room for a patient
CREATE TABLE Reserves (
  Reservation_ID INT AUTO_INCREMENT PRIMARY KEY,
  Room_number VARCHAR(50) NOT NULL,
  Start_time DATETIME NOT NULL,
  Doctor_SSN CHAR(14) NOT NULL,
  Patient_SSN CHAR(14) NOT NULL,
  End_time DATETIME NOT NULL,
  Purpose VARCHAR(50) NOT NULL,
  Status VARCHAR(30) NOT NULL DEFAULT 'Active' CHECK (Status IN ('Active','Cancelled')),
  CHECK (End_time > Start_time),
  FOREIGN KEY (Room_number) REFERENCES Room(Room_number),
  FOREIGN KEY (Doctor_SSN) REFERENCES Doctor(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE
);

CREATE TABLE Appointment (
  Appointment_ID INT AUTO_INCREMENT PRIMARY KEY,
  Patient_SSN CHAR(14) NOT NULL,
  Doctor_SSN CHAR(14) NOT NULL,
  Receptionist_SSN CHAR(14),
  Room_number VARCHAR(50),
  Date_time DATETIME NOT NULL,
  End_time DATETIME NOT NULL,
  Visit_type VARCHAR(30) NOT NULL CHECK (Visit_type IN ('New visit','Follow-up')),
  Status VARCHAR(30) NOT NULL DEFAULT 'Scheduled' CHECK (Status IN ('Scheduled','Completed','Cancelled')),
  Reason VARCHAR(255),
  Cancel_date DATE,
  Cancel_reason VARCHAR(255),
  CHECK (End_time > Date_time),
  CHECK (Status <> 'Completed' OR Room_number IS NOT NULL),
  CHECK (Status = 'Cancelled' OR (Cancel_date IS NULL AND Cancel_reason IS NULL)),
  UNIQUE (Appointment_ID, Patient_SSN),
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Doctor_SSN) REFERENCES Doctor(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Receptionist_SSN) REFERENCES Receptionist(SSN) ON UPDATE CASCADE ON DELETE SET NULL,
  FOREIGN KEY (Room_number) REFERENCES Room(Room_number)
);

CREATE TABLE Eye_Exam (
  Exam_ID INT AUTO_INCREMENT PRIMARY KEY,
  Appointment_ID INT NOT NULL UNIQUE,
  Patient_SSN CHAR(14) NOT NULL,
  Nurse_SSN CHAR(14) NOT NULL,
  VA_OD VARCHAR(50) NOT NULL,
  VA_OS VARCHAR(50) NOT NULL,
  Pressure_OD DECIMAL(5,2) NOT NULL,
  Pressure_OS DECIMAL(5,2) NOT NULL,
  Notes VARCHAR(255),
  FOREIGN KEY (Appointment_ID, Patient_SSN) REFERENCES Appointment(Appointment_ID, Patient_SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Nurse_SSN) REFERENCES Nurse(SSN) ON UPDATE CASCADE
);

CREATE TABLE Eye_Test (
  Test_ID INT AUTO_INCREMENT PRIMARY KEY,
  Exam_ID INT NOT NULL,
  Nurse_SSN CHAR(14) NOT NULL,
  Room_number VARCHAR(50),
  Test_type VARCHAR(30) NOT NULL CHECK (Test_type IN ('OCT','Visual field','Fundus photography')),
  Test_date DATE NOT NULL,
  Eye VARCHAR(30) NOT NULL CHECK (Eye IN ('Right','Left','Both')),
  Result VARCHAR(255),
  FOREIGN KEY (Exam_ID) REFERENCES Eye_Exam(Exam_ID),
  FOREIGN KEY (Nurse_SSN) REFERENCES Nurse(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Room_number) REFERENCES Room(Room_number)
);

-- ========== Treatment ==========
CREATE TABLE Diagnosis (
  Diagnosis_ID INT AUTO_INCREMENT PRIMARY KEY,
  Name VARCHAR(50) NOT NULL,
  Description VARCHAR(255)
);

CREATE TABLE Exam_Diagnosis (
  Exam_ID INT,
  Diagnosis_ID INT,
  Affected_eye VARCHAR(30) NOT NULL CHECK (Affected_eye IN ('Right','Left','Both')),
  PRIMARY KEY (Exam_ID, Diagnosis_ID),
  FOREIGN KEY (Exam_ID) REFERENCES Eye_Exam(Exam_ID) ON DELETE CASCADE,
  FOREIGN KEY (Diagnosis_ID) REFERENCES Diagnosis(Diagnosis_ID)
);

CREATE TABLE Prescription (
  Prescription_ID INT AUTO_INCREMENT PRIMARY KEY,
  Doctor_SSN CHAR(14) NOT NULL,
  Patient_SSN CHAR(14) NOT NULL,
  Exam_ID INT,
  Issue_date DATE NOT NULL,
  FOREIGN KEY (Doctor_SSN) REFERENCES Doctor(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Exam_ID) REFERENCES Eye_Exam(Exam_ID) ON DELETE SET NULL
);

CREATE TABLE Medication (
  Medication_ID INT AUTO_INCREMENT PRIMARY KEY,
  Name VARCHAR(50) NOT NULL,
  Form VARCHAR(50) NOT NULL,
  Strength VARCHAR(50) NOT NULL
);

CREATE TABLE Prescription_Medication (
  Prescription_ID INT,
  Medication_ID INT,
  Dosage VARCHAR(50) NOT NULL,
  Frequency_per_day INT NOT NULL,
  Start_date DATE NOT NULL,
  End_date DATE NOT NULL,
  PRIMARY KEY (Prescription_ID, Medication_ID),
  CHECK (End_date >= Start_date),
  FOREIGN KEY (Prescription_ID) REFERENCES Prescription(Prescription_ID) ON DELETE CASCADE,
  FOREIGN KEY (Medication_ID) REFERENCES Medication(Medication_ID)
);

CREATE TABLE Glasses_Prescription (
  Glasses_ID INT AUTO_INCREMENT PRIMARY KEY,
  Exam_ID INT NOT NULL UNIQUE,
  Issue_date DATE NOT NULL,
  Sphere_right DECIMAL(5,2) NOT NULL,
  Sphere_left DECIMAL(5,2) NOT NULL,
  Cylinder_right DECIMAL(5,2) NOT NULL,
  Cylinder_left DECIMAL(5,2) NOT NULL,
  Axis_right INT NOT NULL,
  Axis_left INT NOT NULL,
  Near_addition DECIMAL(5,2) NOT NULL,
  Pupillary_distance DECIMAL(5,2) NOT NULL,
  FOREIGN KEY (Exam_ID) REFERENCES Eye_Exam(Exam_ID)
);

CREATE TABLE Surgery (
  Surgery_ID INT AUTO_INCREMENT PRIMARY KEY,
  Patient_SSN CHAR(14) NOT NULL,
  Room_number VARCHAR(50),
  Type VARCHAR(50) NOT NULL,
  Date_time DATETIME NOT NULL,
  End_time DATETIME NOT NULL,
  Eye VARCHAR(30) NOT NULL CHECK (Eye IN ('Right','Left','Both')),
  Status VARCHAR(30) NOT NULL DEFAULT 'Scheduled' CHECK (Status IN ('Scheduled','Completed','Cancelled')),
  Notes VARCHAR(255),
  CHECK (End_time > Date_time),
  FOREIGN KEY (Patient_SSN) REFERENCES Patient(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Room_number) REFERENCES Room(Room_number)
);

CREATE TABLE Surgery_Doctor (
  Surgery_ID INT,
  Doctor_SSN CHAR(14),
  PRIMARY KEY (Surgery_ID, Doctor_SSN),
  FOREIGN KEY (Surgery_ID) REFERENCES Surgery(Surgery_ID) ON DELETE CASCADE,
  FOREIGN KEY (Doctor_SSN) REFERENCES Doctor(SSN) ON UPDATE CASCADE
);

CREATE TABLE Surgery_Nurse (
  Surgery_ID INT,
  Nurse_SSN CHAR(14),
  PRIMARY KEY (Surgery_ID, Nurse_SSN),
  FOREIGN KEY (Surgery_ID) REFERENCES Surgery(Surgery_ID) ON DELETE CASCADE,
  FOREIGN KEY (Nurse_SSN) REFERENCES Nurse(SSN) ON UPDATE CASCADE
);

-- ========== Billing and contact ==========
CREATE TABLE Invoice (
  Invoice_ID INT AUTO_INCREMENT PRIMARY KEY,
  Receptionist_SSN CHAR(14) NOT NULL,
  Appointment_ID INT UNIQUE,
  Surgery_ID INT UNIQUE,
  Invoice_date DATE NOT NULL,
  Total DECIMAL(10,2) NOT NULL CHECK (Total >= 0),
  Status VARCHAR(30) NOT NULL DEFAULT 'Unpaid' CHECK (Status IN ('Unpaid','Paid','Refunded')),
  CHECK ((Appointment_ID IS NOT NULL AND Surgery_ID IS NULL)
      OR (Appointment_ID IS NULL AND Surgery_ID IS NOT NULL)),
  FOREIGN KEY (Receptionist_SSN) REFERENCES Receptionist(SSN) ON UPDATE CASCADE,
  FOREIGN KEY (Appointment_ID) REFERENCES Appointment(Appointment_ID),
  FOREIGN KEY (Surgery_ID) REFERENCES Surgery(Surgery_ID)
);

CREATE TABLE Payment (
  Payment_ID INT AUTO_INCREMENT PRIMARY KEY,
  Invoice_ID INT NOT NULL UNIQUE,
  Payment_date DATE NOT NULL,
  Amount DECIMAL(10,2) NOT NULL CHECK (Amount >= 0),
  Method VARCHAR(50) NOT NULL,
  Refund_date DATE,
  Refund_amount DECIMAL(10,2),
  CHECK (Refund_amount >= 0 AND Refund_amount <= Amount),
  CHECK ((Refund_date IS NULL AND Refund_amount IS NULL)
      OR (Refund_date IS NOT NULL AND Refund_amount IS NOT NULL)),
  FOREIGN KEY (Invoice_ID) REFERENCES Invoice(Invoice_ID)
);

CREATE TABLE Contact_Request (
  Request_ID INT AUTO_INCREMENT PRIMARY KEY,
  Receptionist_SSN CHAR(14),
  Name VARCHAR(50) NOT NULL,
  Email VARCHAR(50) NOT NULL,
  Message VARCHAR(255) NOT NULL,
  Request_date DATE NOT NULL,
  Status VARCHAR(30) NOT NULL DEFAULT 'New' CHECK (Status IN ('New','Handled')),
  FOREIGN KEY (Receptionist_SSN) REFERENCES Receptionist(SSN) ON UPDATE CASCADE ON DELETE SET NULL
);

-- ========== Triggers ==========
DELIMITER $$
-- No room or doctor can be reserved twice at the same time
CREATE TRIGGER trg_reservation_insert BEFORE INSERT ON Reserves
FOR EACH ROW
BEGIN
  IF NEW.Status = 'Active' AND EXISTS (
    SELECT 1 FROM Reserves
    WHERE Status = 'Active'
      AND (Room_number = NEW.Room_number OR Doctor_SSN = NEW.Doctor_SSN)
      AND NEW.Start_time < End_time AND NEW.End_time > Start_time
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room or doctor is busy';
  END IF;
END$$

-- No room or doctor can be reserved twice at the same time
CREATE TRIGGER trg_reservation_update BEFORE UPDATE ON Reserves
FOR EACH ROW
BEGIN
  IF NEW.Status = 'Active' AND EXISTS (
    SELECT 1 FROM Reserves
    WHERE Status = 'Active'
      AND Reservation_ID <> OLD.Reservation_ID
      AND (Room_number = NEW.Room_number OR Doctor_SSN = NEW.Doctor_SSN)
      AND NEW.Start_time < End_time AND NEW.End_time > Start_time
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room or doctor is busy';
  END IF;
END$$

-- Appointment must use a room of type Examination
CREATE TRIGGER trg_appointment_room BEFORE INSERT ON Appointment
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1 FROM Room
    WHERE Room_number = NEW.Room_number AND Room_type <> 'Examination'
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Wrong room type';
  END IF;
  IF NEW.Room_number IS NOT NULL AND NEW.Status <> 'Cancelled' AND NOT EXISTS (
    SELECT 1 FROM Reserves
    WHERE Status = 'Active' AND Room_number = NEW.Room_number
      AND Patient_SSN = NEW.Patient_SSN
      AND NEW.Date_time >= Start_time AND NEW.End_time <= End_time
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room is not reserved';
  END IF;
END$$

-- Eye_Test must use a room of type Test
CREATE TRIGGER trg_eye_test_room BEFORE INSERT ON Eye_Test
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1 FROM Room
    WHERE Room_number = NEW.Room_number AND Room_type <> 'Test'
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Wrong room type';
  END IF;
  IF NEW.Room_number IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM Reserves rv
    JOIN Eye_Exam e ON e.Exam_ID = NEW.Exam_ID
    WHERE rv.Status = 'Active' AND rv.Room_number = NEW.Room_number
      AND rv.Patient_SSN = e.Patient_SSN
      AND DATE(rv.Start_time) = NEW.Test_date
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room is not reserved';
  END IF;
END$$

-- Surgery must use a room of type Operating
CREATE TRIGGER trg_surgery_room BEFORE INSERT ON Surgery
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1 FROM Room
    WHERE Room_number = NEW.Room_number AND Room_type <> 'Operating'
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Wrong room type';
  END IF;
  IF NEW.Room_number IS NOT NULL AND NEW.Status <> 'Cancelled' AND NOT EXISTS (
    SELECT 1 FROM Reserves
    WHERE Status = 'Active' AND Room_number = NEW.Room_number
      AND Patient_SSN = NEW.Patient_SSN
      AND NEW.Date_time >= Start_time AND NEW.End_time <= End_time
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Room is not reserved';
  END IF;
END$$

-- Appointment must be inside the doctor's working hours
CREATE TRIGGER trg_working_hours BEFORE INSERT ON Appointment
FOR EACH ROW
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM Doctor_Schedule
    WHERE Doctor_SSN = NEW.Doctor_SSN
      AND Day = DAYNAME(NEW.Date_time)
      AND TIME(NEW.Date_time) >= Start_time
      AND TIME(NEW.End_time) <= End_time
  ) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Outside working hours';
  END IF;
END$$

-- Cancelling a appointment cancels its reservation
CREATE TRIGGER trg_appointment_cancel AFTER UPDATE ON Appointment
FOR EACH ROW
BEGIN
  IF NEW.Status = 'Cancelled' AND OLD.Status <> 'Cancelled' THEN
    UPDATE Reserves SET Status = 'Cancelled'
    WHERE Room_number = OLD.Room_number AND Patient_SSN = NEW.Patient_SSN
      AND OLD.Date_time >= Start_time AND OLD.End_time <= End_time;
  END IF;
END$$

-- Cancelling a surgery cancels its reservation
CREATE TRIGGER trg_surgery_cancel AFTER UPDATE ON Surgery
FOR EACH ROW
BEGIN
  IF NEW.Status = 'Cancelled' AND OLD.Status <> 'Cancelled' THEN
    UPDATE Reserves SET Status = 'Cancelled'
    WHERE Room_number = OLD.Room_number AND Patient_SSN = NEW.Patient_SSN
      AND OLD.Date_time >= Start_time AND OLD.End_time <= End_time;
  END IF;
END$$
DELIMITER ;

-- ========== Sample data ==========
SET @pat='00000000000001', @doc='00000000000002',
    @nur='00000000000003', @rec='00000000000004';

INSERT INTO Person (SSN, F_name, L_name, Gender, Birth_date) VALUES
(@pat,'Mona','Ali','Female','1990-05-10'),
(@doc,'Ahmed','Hassan','Male','1980-02-15'),
(@nur,'Sara','Nabil','Female','1995-07-20'),
(@rec,'Omar','Samy','Male','1998-11-01');

INSERT INTO Person_Phone VALUES (@pat,'01000000001');
INSERT INTO Patient VALUES (@pat,'P001','2026-12-01','Stable','120/80',75,37.0);
INSERT INTO Staff VALUES (@doc,'2020-01-01',30000),(@nur,'2022-03-01',12000),
  (@rec,'2023-05-01',9000);
INSERT INTO Doctor VALUES (@doc,'D-100','Retina','MD');
INSERT INTO Doctor_Schedule VALUES (@doc,'Sunday','09:00','17:00'),(@doc,'Tuesday','09:00','17:00');
INSERT INTO Nurse VALUES (@nur,'N-200','BSc Nursing');
INSERT INTO Nurse_Shift VALUES (@nur,'Morning'),(@nur,'Evening');
INSERT INTO Receptionist VALUES (@rec,1);
INSERT INTO Admission VALUES (1,@pat,'2026-12-22','2026-12-22');
INSERT INTO Medical_History VALUES (1,@pat,'Allergy','Penicillin','2026-12-01',NULL);
INSERT INTO Treats VALUES (@pat,@doc,1.5);
INSERT INTO Room VALUES ('R101','Examination','1'),('T201','Test','2'),('OR1','Operating','3');
INSERT INTO Reserves VALUES
(1,'R101','2026-12-20 10:00',@doc,@pat,'2026-12-20 10:30','Appointment','Active'),
(2,'T201','2026-12-20 10:30',@doc,@pat,'2026-12-20 11:00','Eye test','Active'),
(3,'OR1','2026-12-22 09:00',@doc,@pat,'2026-12-22 10:00','Surgery','Active');
INSERT INTO Appointment VALUES
(1,@pat,@doc,@rec,'R101','2026-12-20 10:00','2026-12-20 10:30','New visit','Completed','Blurred vision',NULL,NULL);
INSERT INTO Eye_Exam VALUES (1,1,@pat,@nur,'6/12','6/9',15,16,NULL);
INSERT INTO Eye_Test VALUES (1,1,@nur,'T201','OCT','2026-12-20','Both','Normal');
INSERT INTO Diagnosis VALUES (1,'Cataract','Clouding of the eye lens');
INSERT INTO Exam_Diagnosis VALUES (1,1,'Right');
INSERT INTO Prescription VALUES (1,@doc,@pat,1,'2026-12-20');
INSERT INTO Medication VALUES (1,'Artificial tears','Eye drops','0.5%');
INSERT INTO Prescription_Medication VALUES (1,1,'1 drop',3,'2026-12-20','2026-12-27');
INSERT INTO Glasses_Prescription VALUES (1,1,'2026-12-20',-1.00,-0.75,-0.50,-0.25,90,85,0,62);
INSERT INTO Surgery VALUES
(1,@pat,'OR1','Cataract surgery','2026-12-22 09:00','2026-12-22 10:00','Right','Completed',NULL);
INSERT INTO Surgery_Doctor VALUES (1,@doc);
INSERT INTO Surgery_Nurse VALUES (1,@nur);
INSERT INTO Invoice VALUES (1,@rec,1,NULL,'2026-12-20',500,'Paid'),(2,@rec,NULL,1,'2026-12-22',8000,'Unpaid');
INSERT INTO Payment VALUES (1,1,'2026-12-20',500,'Cash',NULL,NULL);
INSERT INTO Contact_Request VALUES (1,@rec,'Ali','ali@example.com','What are your hours?','2026-12-21','Handled');

-- ========== Sample queries ==========
-- 1) All female patients and staff
SELECT F_name, L_name FROM Person WHERE Gender = 'Female';

-- 2) Appointments with patient names (JOIN)
SELECT p.F_name, p.L_name, a.Date_time, a.Status
FROM Appointment a
JOIN Person p ON p.SSN = a.Patient_SSN;

-- 3) Number of appointments for each doctor (GROUP BY)
SELECT Doctor_SSN, COUNT(*) AS Total_appointments
FROM Appointment
GROUP BY Doctor_SSN;

-- 4) Total money paid (SUM)
SELECT SUM(Amount) AS Total_paid FROM Payment;

select * from Patient;
select * from Appointment; 
select * from Doctor;

SELECT p.SSN, p.F_name, p.L_name, pt.Patient_number
FROM Patient pt
JOIN Person p ON p.SSN = pt.SSN;


