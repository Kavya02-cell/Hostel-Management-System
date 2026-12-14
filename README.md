# Hostel Room Allocation & Repair Workflow Management System

## Project Overview
The Hostel Room Allocation & Repair Workflow Management System is a web-based application designed to simplify hostel administration.

It helps administrators manage student registrations, room and bed allocations, fee payments, room transfers, and maintenance complaints through a centralized system.

## Problem Statement
Traditional hostel management involves manual record keeping, which can lead to errors, duplicate allocations, difficulty tracking payments, and delays in resolving maintenance complaints.

## Proposed Solution
This project provides a centralized digital platform to automate hostel management activities, improve data accuracy, and simplify administrative operations.

## Objectives
- Manage student information.
- Allocate rooms and beds efficiently.
- Prevent duplicate active allocations.
- Manage room transfers and vacating.
- Track hostel fee payments.
- Record and monitor maintenance complaints.
- Display occupancy, fee, and repair information through a dashboard.

## Main Modules
1. Student Management
2. Room and Bed Management
3. Room Allocation
4. Transfer Management
5. Fee Management
6. Repair and Maintenance Management
7. Dashboard and Reports

## Technologies Used
- Python
- SQL / MySQL
- Streamlit (if used in the application interface)
- Database Management System

## Testing
The following modules have successfully passed testing:
- Student Management
- Room and Bed Allocation
- Transfer Management
- Fee Management
- Repair Management
- Dashboard and Integrated Testing

## Project Outcome
The system provides an organized and efficient approach to hostel administration by reducing manual work, improving record accuracy, and supporting better management decisions.

## Project Status
Core modules and integrated testing completed.


## Installation and Setup

### 1. Prerequisites

Install the following software:

- Python
- MySQL Server
- MySQL Workbench
- Visual Studio Code

### 2. Clone the Repository

```bash
git clone https://github.com/Kavya02-cell/Hostel-Management-System.git
cd Hostel-Management-System
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Database Configuration

1. Open MySQL Workbench.
2. Create the database named `hostel_management`.
3. Import the provided SQL database dump.
4. Create a `.env` file in the project folder.

Add your own MySQL connection details:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=hostel_management
DB_PORT=3306
```

Do not upload your actual `.env` file or database password to GitHub.

### 5. Run the Application

Open the project folder in VS Code and execute:

```bash
streamlit run app.py
```

The application will open in your web browser.

### 6. Project Files

| File | Description |
|---|---|
| app.py | Main Streamlit application |
| database.py | MySQL database connection |
| requirements.txt | Required Python libraries |
| test_connection.py | Database connection testing |
| Dump20261213.sql | Database backup and sample data |
| README.md | Project documentation |

### 7. Database

The project uses MySQL to store and manage student, hostel, room, bed, allocation, transfer, fee and repair information.

## Team Members

| S.No. | Name             | Roll Number |
| 1     | Kavya Reddy      | 25311A67D0  |
| 2     | Deekshitha Reddy | 25311A67F2  |

## Team Contributions

Both team members collaboratively contributed to the development of the Hostel Management System.

- Requirement analysis and project planning.
- Database design and understanding of MySQL relationships.
- Development and understanding of application modules.
- Application integration, testing and debugging.
- Validation of project functionality.
- Project documentation and presentation preparation.

Both members share responsibility for understanding the complete project architecture, database operations and application workflow.


### 8. Project Outcome

The system provides a centralized platform for hostel administration, helping simplify room allocation, student management, fee tracking and repair workflows.

