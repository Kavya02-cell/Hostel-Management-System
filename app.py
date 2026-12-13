import streamlit as st
import pandas as pd
from datetime import date
from database import get_connection

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Hostel Management System",
    page_icon="🏠",
    layout="wide"
)

st.title("🏠 Hostel Management System")
st.write("Hostel Room Allocation & Repair Workflow")


# ==========================================
# DASHBOARD ANALYTICS
# ==========================================

st.divider()
st.subheader("📊 Hostel Management Dashboard")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        tables = {
            "Hostels": "hostels",
            "Rooms": "rooms",
            "Beds": "beds",
            "Students": "students",
            "Allocations": "allocations",
            "Fees": "fees",
            "Repair Tickets": "repair_tickets",
            "Transfer Requests": "transfer_requests"
        }

        counts = {}

        for label, table in tables.items():
            cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
            counts[label] = cursor.fetchone()[0]

        # Bed statistics
        cursor.execute("""
            SELECT
                COALESCE(SUM(status = 'Occupied'), 0),
                COALESCE(SUM(status = 'Available'), 0)
            FROM beds
        """)

        bed_data = cursor.fetchone()
        occupied_beds = int(bed_data[0])
        available_beds = int(bed_data[1])

        total_beds = occupied_beds + available_beds

        occupancy_rate = (
            occupied_beds / total_beds * 100
            if total_beds > 0 else 0
        )

        # Fee statistics
        cursor.execute("""
            SELECT
                COALESCE(SUM(paid_amount), 0),
                COALESCE(
                    SUM(total_fee - COALESCE(paid_amount, 0)), 0
                )
            FROM fees
        """)

        fee_data = cursor.fetchone()
        total_collected = float(fee_data[0])
        total_pending = float(fee_data[1])

        # Pending repairs
        cursor.execute("""
            SELECT COUNT(*)
            FROM repair_tickets
            WHERE status = 'Pending'
        """)

        pending_repairs = cursor.fetchone()[0]

        # Pending transfers
        cursor.execute("""
            SELECT COUNT(*)
            FROM transfer_requests
            WHERE status = 'Pending'
        """)

        pending_transfers = cursor.fetchone()[0]

        # General metrics
        st.markdown("### 🏠 General Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Hostels", counts["Hostels"])
        col2.metric("Total Rooms", counts["Rooms"])
        col3.metric("Total Beds", counts["Beds"])
        col4.metric("Total Students", counts["Students"])

        st.divider()

        # Occupancy metrics
        st.markdown("### 🛏️ Bed Occupancy")

        col1, col2, col3 = st.columns(3)

        col1.metric("Occupied Beds", occupied_beds)
        col2.metric("Available Beds", available_beds)
        col3.metric("Occupancy Rate", f"{occupancy_rate:.1f}%")

        bed_chart = pd.DataFrame({
            "Bed Status": ["Occupied", "Available"],
            "Number of Beds": [occupied_beds, available_beds]
        })

        st.bar_chart(
            bed_chart,
            x="Bed Status",
            y="Number of Beds"
        )

        st.divider()

        # Fee metrics
        st.markdown("### 💰 Fee Overview")

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Fees Collected",
            f"₹{total_collected:,.2f}"
        )

        col2.metric(
            "Total Pending Fees",
            f"₹{total_pending:,.2f}"
        )

        st.divider()

        # Request metrics
        st.markdown("### 🔧 Requests Overview")

        col1, col2 = st.columns(2)

        col1.metric("Pending Repair Tickets", pending_repairs)
        col2.metric("Pending Transfer Requests", pending_transfers)

        st.success("Connected to MySQL successfully!")

    except Exception as error:
        st.error(f"Unable to load dashboard: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()

else:
    st.error("Database connection failed. Check database settings.")


st.divider()
st.subheader("Welcome!")
st.write(
    "Manage hostel details, rooms, beds, students, "
    "allocations, fees, repairs and room transfer requests."
)


# ==========================================
# STUDENT REGISTRATION
# ==========================================

st.divider()
st.subheader("👩‍🎓 Student Registration")

with st.form("student_registration"):
    student_name = st.text_input("Student Name")
    department = st.text_input("Department")
    phone = st.text_input("Phone Number")
    email = st.text_input("Email")

    submitted = st.form_submit_button("Register Student")

    if submitted:
        if not student_name.strip():
            st.error("Please enter student name.")

        else:
            connection = get_connection()

            if connection:
                cursor = None

                try:
                    cursor = connection.cursor()

                    cursor.execute("""
                        INSERT INTO students
                        (student_name, department, phone, email)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        student_name.strip(),
                        department.strip() or None,
                        phone.strip() or None,
                        email.strip() or None
                    ))

                    connection.commit()
                    st.success("Student registered successfully!")
                    st.rerun()

                except Exception as error:
                    connection.rollback()
                    st.error(f"Registration failed: {error}")

                finally:
                    if cursor:
                        cursor.close()
                    connection.close()


# ==========================================
# VIEW REGISTERED STUDENTS
# ==========================================

st.divider()
st.subheader("Registered Students")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id, student_name, department, phone, email
            FROM students
            ORDER BY student_id DESC
        """)

        students = cursor.fetchall()

        if students:
            df = pd.DataFrame(
                students,
                columns=[
                    "Student ID",
                    "Student Name",
                    "Department",
                    "Phone Number",
                    "Email"
                ]
            )

            search = st.text_input("🔍 Search Student")

            if search:
                df = df[
                    df["Student Name"].str.contains(
                        search, case=False, na=False
                    )
                ]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.success(f"Total registered students: {len(students)}")

        else:
            st.info("No students registered yet.")

    except Exception as error:
        st.error(f"Unable to display students: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# UPDATE STUDENT DETAILS
# ==========================================

st.divider()
st.subheader("✏️ Update Student Details")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id, student_name,
                   department, phone, email
            FROM students
            ORDER BY student_id
        """)

        records = cursor.fetchall()

        if records:
            student_options = {row[0]: row for row in records}

            selected_id = st.selectbox(
                "Select Student ID",
                list(student_options.keys())
            )

            student = student_options[selected_id]

            with st.form("update_student_form"):
                new_name = st.text_input(
                    "Student Name", value=student[1] or ""
                )

                new_department = st.text_input(
                    "Department", value=student[2] or ""
                )

                new_phone = st.text_input(
                    "Phone Number", value=student[3] or ""
                )

                new_email = st.text_input(
                    "Email", value=student[4] or ""
                )

                update_button = st.form_submit_button("Update Student")

            if update_button:
                if not new_name.strip():
                    st.error("Student name is required.")

                else:
                    update_connection = get_connection()

                    if update_connection:
                        update_cursor = None

                        try:
                            update_cursor = update_connection.cursor()

                            update_cursor.execute("""
                                UPDATE students
                                SET student_name=%s,
                                    department=%s,
                                    phone=%s,
                                    email=%s
                                WHERE student_id=%s
                            """, (
                                new_name.strip(),
                                new_department.strip() or None,
                                new_phone.strip() or None,
                                new_email.strip() or None,
                                selected_id
                            ))

                            update_connection.commit()
                            st.success("Student details updated!")
                            st.rerun()

                        except Exception as error:
                            update_connection.rollback()
                            st.error(f"Update failed: {error}")

                        finally:
                            if update_cursor:
                                update_cursor.close()
                            update_connection.close()

        else:
            st.info("No student records available.")

    except Exception as error:
        st.error(f"Error: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# DELETE STUDENT
# ==========================================

st.divider()
st.subheader("🗑️ Delete Student Record")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id, student_name
            FROM students
            ORDER BY student_id
        """)

        records = cursor.fetchall()

        if records:
            student_ids = {row[0]: row[1] for row in records}

            delete_id = st.selectbox(
                "Select Student to Delete",
                list(student_ids.keys()),
                format_func=lambda x: f"{x} - {student_ids[x]}",
                key="delete_student_id"
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this student."
            )

            if st.button("Delete Student"):
                if confirm_delete:
                    delete_connection = get_connection()

                    if delete_connection:
                        delete_cursor = None

                        try:
                            delete_cursor = delete_connection.cursor()

                            delete_cursor.execute("""
                                DELETE FROM students
                                WHERE student_id = %s
                            """, (delete_id,))

                            delete_connection.commit()
                            st.success("Student deleted successfully!")
                            st.rerun()

                        except Exception as error:
                            delete_connection.rollback()
                            st.error(
                                "Unable to delete student. Related records "
                                f"may exist. Details: {error}"
                            )

                        finally:
                            if delete_cursor:
                                delete_cursor.close()
                            delete_connection.close()

                else:
                    st.warning("Please confirm before deleting.")

        else:
            st.info("No student records available.")

    except Exception as error:
        st.error(f"Error: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# STUDENT ROOM ALLOCATION
# ==========================================

st.divider()
st.subheader("🛏️ Student Room Allocation")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id, student_name
            FROM students
            ORDER BY student_id
        """)

        students = cursor.fetchall()

        cursor.execute("""
            SELECT b.bed_id, b.bed_number,
                   r.room_number, h.hostel_name
            FROM beds b
            JOIN rooms r ON b.room_id = r.room_id
            JOIN hostels h ON r.hostel_id = h.hostel_id
            WHERE b.status = 'Available'
            ORDER BY r.room_number, b.bed_number
        """)

        available_beds = cursor.fetchall()

        if not students:
            st.warning("Register a student first.")

        elif not available_beds:
            st.warning("No available beds found.")

        else:
            student_options = {
                f"{s[1]} (ID: {s[0]})": s[0]
                for s in students
            }

            bed_options = {
                f"Hostel: {b[3]} | Room: {b[2]} | Bed: {b[1]}": b[0]
                for b in available_beds
            }

            with st.form("room_allocation_form"):
                selected_student = st.selectbox(
                    "Select Student", list(student_options.keys())
                )

                selected_bed = st.selectbox(
                    "Select Available Bed", list(bed_options.keys())
                )

                allocate_button = st.form_submit_button("Allocate Room")

            if allocate_button:
                student_id = student_options[selected_student]
                bed_id = bed_options[selected_bed]

                connection.rollback()
                connection.start_transaction()

                cursor.execute("""
                    SELECT status FROM beds
                    WHERE bed_id = %s
                    FOR UPDATE
                """, (bed_id,))

                bed_status = cursor.fetchone()

                if not bed_status or bed_status[0] != "Available":
                    connection.rollback()
                    st.error("Selected bed is no longer available.")

                else:
                    cursor.execute("""
                        SELECT allocation_id
                        FROM allocations
                        WHERE student_id = %s
                        AND vacated_at IS NULL
                    """, (student_id,))

                    existing = cursor.fetchone()

                    if existing:
                        connection.rollback()
                        st.warning(
                            "This student already has an active allocation."
                        )

                    else:
                        cursor.execute("""
                            INSERT INTO allocations
                            (student_id, bed_id, allocated_at)
                            VALUES (%s, %s, NOW())
                        """, (student_id, bed_id))

                        cursor.execute("""
                            UPDATE beds
                            SET status = 'Occupied'
                            WHERE bed_id = %s
                        """, (bed_id,))

                        connection.commit()
                        st.success("Room allocated successfully!")
                        st.rerun()

    except Exception as error:
        connection.rollback()
        st.error(f"Allocation failed: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# VIEW CURRENT ROOM ALLOCATIONS
# ==========================================

st.divider()
st.subheader("Current Room Allocations")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.allocation_id,
                s.student_name,
                h.hostel_name,
                r.room_number,
                b.bed_number,
                a.allocated_at
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN beds b ON a.bed_id = b.bed_id
            JOIN rooms r ON b.room_id = r.room_id
            JOIN hostels h ON r.hostel_id = h.hostel_id
            WHERE a.vacated_at IS NULL
            ORDER BY a.allocation_id DESC
        """)

        data = cursor.fetchall()

        if data:
            df = pd.DataFrame(
                data,
                columns=[
                    "Allocation ID", "Student Name", "Hostel",
                    "Room Number", "Bed Number", "Allocated At"
                ]
            )

            st.dataframe(df, use_container_width=True, hide_index=True)

        else:
            st.info("No active room allocations found.")

    except Exception as error:
        st.error(f"Unable to display allocations: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# ROOM VACATING
# ==========================================

st.divider()
st.subheader("Room Vacating")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.allocation_id,
                s.student_name,
                h.hostel_name,
                r.room_number,
                b.bed_number
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN beds b ON a.bed_id = b.bed_id
            JOIN rooms r ON b.room_id = r.room_id
            JOIN hostels h ON r.hostel_id = h.hostel_id
            WHERE a.vacated_at IS NULL
        """)

        records = cursor.fetchall()

        if records:
            options = {
                f"{r[1]} | {r[2]} | Room {r[3]} | Bed {r[4]}": r[0]
                for r in records
            }

            with st.form("room_vacating_form"):
                selected = st.selectbox(
                    "Select Student to Vacate Room",
                    list(options.keys())
                )

                vacate_button = st.form_submit_button("Vacate Room")

            if vacate_button:
                allocation_id = options[selected]

                connection.rollback()
                connection.start_transaction()

                cursor.execute("""
                    SELECT bed_id
                    FROM allocations
                    WHERE allocation_id = %s
                    AND vacated_at IS NULL
                    FOR UPDATE
                """, (allocation_id,))

                allocation = cursor.fetchone()

                if allocation:
                    bed_id = allocation[0]

                    cursor.execute("""
                        UPDATE allocations
                        SET vacated_at = NOW()
                        WHERE allocation_id = %s
                    """, (allocation_id,))

                    cursor.execute("""
                        UPDATE beds
                        SET status = 'Available'
                        WHERE bed_id = %s
                    """, (bed_id,))

                    connection.commit()
                    st.success("Room vacated successfully!")
                    st.rerun()

                else:
                    connection.rollback()
                    st.error("Allocation is already vacated.")

        else:
            st.info("No active room allocations found.")

    except Exception as error:
        connection.rollback()
        st.error(f"Room vacating failed: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# ROOM TRANSFER REQUEST
# ==========================================

st.divider()
st.subheader("Room Transfer Request")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT a.student_id, s.student_name, a.bed_id,
                   r.room_number, b.bed_number
            FROM allocations a
            JOIN students s ON a.student_id = s.student_id
            JOIN beds b ON a.bed_id = b.bed_id
            JOIN rooms r ON b.room_id = r.room_id
            WHERE a.vacated_at IS NULL
        """)

        active_students = cursor.fetchall()

        cursor.execute("""
            SELECT b.bed_id, b.bed_number,
                   r.room_number, h.hostel_name
            FROM beds b
            JOIN rooms r ON b.room_id = r.room_id
            JOIN hostels h ON r.hostel_id = h.hostel_id
            WHERE b.status = 'Available'
        """)

        available_beds = cursor.fetchall()

        if active_students and available_beds:
            student_options = {
                f"{r[1]} | Current Room: {r[3]} | Bed: {r[4]}":
                (r[0], r[2])
                for r in active_students
            }

            bed_options = {
                f"{r[3]} | Room: {r[2]} | Bed: {r[1]}": r[0]
                for r in available_beds
            }

            with st.form("transfer_request_form"):
                selected_student = st.selectbox(
                    "Select Student", list(student_options.keys())
                )

                selected_bed = st.selectbox(
                    "Select Requested Bed", list(bed_options.keys())
                )

                submit_request = st.form_submit_button(
                    "Submit Transfer Request"
                )

            if submit_request:
                student_id, current_bed_id = student_options[selected_student]
                requested_bed_id = bed_options[selected_bed]

                if current_bed_id == requested_bed_id:
                    st.error("Please select a different bed.")

                else:
                    connection.rollback()
                    connection.start_transaction()

                    cursor.execute("""
                        SELECT request_id
                        FROM transfer_requests
                        WHERE student_id = %s AND status = 'Pending'
                    """, (student_id,))

                    existing = cursor.fetchone()

                    if existing:
                        connection.rollback()
                        st.warning("A pending transfer request already exists.")

                    else:
                        cursor.execute("""
                            SELECT allocation_id
                            FROM allocations
                            WHERE student_id = %s
                            AND bed_id = %s
                            AND vacated_at IS NULL
                            FOR UPDATE
                        """, (student_id, current_bed_id))

                        current_allocation = cursor.fetchone()

                        cursor.execute("""
                            SELECT status FROM beds
                            WHERE bed_id = %s
                            FOR UPDATE
                        """, (requested_bed_id,))

                        requested_bed = cursor.fetchone()

                        if not current_allocation:
                            connection.rollback()
                            st.error("Current allocation not found.")

                        elif not requested_bed or requested_bed[0] != "Available":
                            connection.rollback()
                            st.error("Requested bed is no longer available.")

                        else:
                            cursor.execute("""
                                INSERT INTO transfer_requests
                                (student_id, current_bed_id,
                                 requested_bed_id, request_date, status)
                                VALUES (%s, %s, %s, CURDATE(), 'Pending')
                            """, (
                                student_id, current_bed_id, requested_bed_id
                            ))

                            connection.commit()
                            st.success("Transfer request submitted!")
                            st.rerun()

        elif not active_students:
            st.info("No students with active allocations.")

        else:
            st.info("No available beds for transfer.")

    except Exception as error:
        connection.rollback()
        st.error(f"Transfer request failed: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# ADMIN: MANAGE TRANSFER REQUESTS
# ==========================================

st.divider()
st.subheader("Admin - Manage Transfer Requests")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                tr.request_id,
                tr.student_id,
                s.student_name,
                tr.current_bed_id,
                tr.requested_bed_id,
                old_room.room_number,
                old_bed.bed_number,
                new_room.room_number,
                new_bed.bed_number
            FROM transfer_requests tr
            JOIN students s ON tr.student_id = s.student_id
            JOIN beds old_bed ON tr.current_bed_id = old_bed.bed_id
            JOIN rooms old_room ON old_bed.room_id = old_room.room_id
            JOIN beds new_bed ON tr.requested_bed_id = new_bed.bed_id
            JOIN rooms new_room ON new_bed.room_id = new_room.room_id
            WHERE tr.status = 'Pending'
            ORDER BY tr.request_id
        """)

        requests = cursor.fetchall()

        if requests:
            for request in requests:
                st.write(
                    f"Request {request[0]} | {request[2]} | "
                    f"Room {request[5]} to Room {request[7]}"
                )

            request_options = {
                f"Request {r[0]} - {r[2]}": r[0]
                for r in requests
            }

            with st.form("admin_transfer_form"):
                selected_request = st.selectbox(
                    "Select Transfer Request",
                    list(request_options.keys())
                )

                decision = st.radio(
                    "Admin Decision",
                    ["Approve", "Reject"],
                    horizontal=True
                )

                process_request = st.form_submit_button("Submit Decision")

            if process_request:
                request_id = request_options[selected_request]

                connection.rollback()
                connection.start_transaction()

                cursor.execute("""
                    SELECT student_id, current_bed_id,
                           requested_bed_id, status
                    FROM transfer_requests
                    WHERE request_id = %s
                    FOR UPDATE
                """, (request_id,))

                transfer = cursor.fetchone()

                if not transfer or transfer[3] != "Pending":
                    connection.rollback()
                    st.error("Request is no longer pending.")

                elif decision == "Reject":
                    cursor.execute("""
                        UPDATE transfer_requests
                        SET status = 'Rejected'
                        WHERE request_id = %s
                    """, (request_id,))

                    connection.commit()
                    st.success("Transfer request rejected.")
                    st.rerun()

                else:
                    student_id = transfer[0]
                    old_bed_id = transfer[1]
                    new_bed_id = transfer[2]

                    cursor.execute("""
                        SELECT allocation_id
                        FROM allocations
                        WHERE student_id = %s
                        AND bed_id = %s
                        AND vacated_at IS NULL
                        FOR UPDATE
                    """, (student_id, old_bed_id))

                    old_allocation = cursor.fetchone()

                    cursor.execute("""
                        SELECT status FROM beds
                        WHERE bed_id = %s
                        FOR UPDATE
                    """, (new_bed_id,))

                    new_bed = cursor.fetchone()

                    if not old_allocation:
                        connection.rollback()
                        st.error("Current allocation is no longer active.")

                    elif not new_bed or new_bed[0] != "Available":
                        connection.rollback()
                        st.error("Requested bed is no longer available.")

                    else:
                        cursor.execute("""
                            UPDATE allocations
                            SET vacated_at = NOW()
                            WHERE allocation_id = %s
                        """, (old_allocation[0],))

                        cursor.execute("""
                            UPDATE beds SET status = 'Available'
                            WHERE bed_id = %s
                        """, (old_bed_id,))

                        cursor.execute("""
                            UPDATE beds SET status = 'Occupied'
                            WHERE bed_id = %s
                        """, (new_bed_id,))

                        cursor.execute("""
                            INSERT INTO allocations
                            (student_id, bed_id, allocated_at)
                            VALUES (%s, %s, NOW())
                        """, (student_id, new_bed_id))

                        cursor.execute("""
                            UPDATE transfer_requests
                            SET status = 'Approved'
                            WHERE request_id = %s
                        """, (request_id,))

                        connection.commit()
                        st.success("Transfer approved successfully!")
                        st.rerun()

        else:
            st.info("No pending transfer requests.")

    except Exception as error:
        connection.rollback()
        st.error(f"Unable to process transfer: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# REPAIR TICKET MANAGEMENT
# ==========================================

st.divider()
st.subheader("🔧 Submit Repair Complaint")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT student_id, student_name
            FROM students
            ORDER BY student_name
        """)
        students = cursor.fetchall()

        cursor.execute("""
            SELECT room_id, room_number
            FROM rooms
            ORDER BY room_number
        """)
        rooms = cursor.fetchall()

        if students and rooms:
            student_options = {
                f"{s[1]} (ID: {s[0]})": s[0]
                for s in students
            }

            room_options = {
                f"Room {r[1]}": r[0]
                for r in rooms
            }

            with st.form("repair_complaint_form"):
                selected_student = st.selectbox(
                    "Select Student", list(student_options.keys())
                )

                selected_room = st.selectbox(
                    "Select Room", list(room_options.keys())
                )

                issue_description = st.text_area(
                    "Describe the Repair Issue"
                )

                submitted = st.form_submit_button("Submit Complaint")

            if submitted:
                if not issue_description.strip():
                    st.error("Please describe the issue.")

                else:
                    cursor.execute("""
                        INSERT INTO repair_tickets
                        (room_id, student_id, issue_description,
                         reported_at, status)
                        VALUES (%s, %s, %s, CURDATE(), 'Pending')
                    """, (
                        room_options[selected_room],
                        student_options[selected_student],
                        issue_description.strip()
                    ))

                    connection.commit()
                    st.success("Repair complaint submitted!")
                    st.rerun()

        else:
            st.warning("Students or rooms are not available.")

    except Exception as error:
        connection.rollback()
        st.error(f"Complaint submission failed: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# ADMIN REPAIR DASHBOARD
# ==========================================

st.divider()
st.subheader("Admin - Repair Ticket Dashboard")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                t.ticket_id,
                s.student_name,
                r.room_number,
                t.issue_description,
                t.assigned_person,
                t.status,
                t.reported_at
            FROM repair_tickets t
            JOIN students s ON t.student_id = s.student_id
            JOIN rooms r ON t.room_id = r.room_id
            ORDER BY t.ticket_id DESC
        """)

        tickets = cursor.fetchall()

        if tickets:
            ticket_df = pd.DataFrame(
                tickets,
                columns=[
                    "Ticket ID", "Student", "Room", "Issue",
                    "Assigned Person", "Status", "Reported Date"
                ]
            )

            st.dataframe(
                ticket_df,
                use_container_width=True,
                hide_index=True
            )

            ticket_options = {
                f"Ticket {t[0]} - {t[1]} - Room {t[2]}": t[0]
                for t in tickets
            }

            with st.form("update_repair_ticket"):
                selected_ticket = st.selectbox(
                    "Select Ticket", list(ticket_options.keys())
                )

                assigned_person = st.text_input(
                    "Assign Maintenance Person"
                )

                new_status = st.selectbox(
                    "Update Status",
                    ["Pending", "In Progress", "Resolved"]
                )

                update_button = st.form_submit_button("Update Ticket")

            if update_button:
                if not assigned_person.strip():
                    st.error("Please enter the maintenance person's name.")

                else:
                    cursor.execute("""
                        UPDATE repair_tickets
                        SET assigned_person = %s, status = %s
                        WHERE ticket_id = %s
                    """, (
                        assigned_person.strip(),
                        new_status,
                        ticket_options[selected_ticket]
                    ))

                    connection.commit()
                    st.success("Repair ticket updated successfully!")
                    st.rerun()

        else:
            st.info("No repair complaints found.")

    except Exception as error:
        connection.rollback()
        st.error(f"Repair dashboard error: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ==========================================
# FEE MANAGEMENT
# ==========================================

st.divider()
st.header("💰 Fee Management")

connection = get_connection()

if connection:
    cursor = None

    try:
        cursor = connection.cursor()

        st.subheader("Add / Update Student Fee")

        cursor.execute("""
            SELECT student_id, student_name
            FROM students
            ORDER BY student_name
        """)

        students = cursor.fetchall()

        if students:
            student_options = {
                f"{s[1]} (ID: {s[0]})": s[0]
                for s in students
            }

            selected_student = st.selectbox(
                "Select Student",
                list(student_options.keys()),
                key="fee_student"
            )

            student_id = student_options[selected_student]

            cursor.execute("""
                SELECT fee_id, total_fee, paid_amount
                FROM fees
                WHERE student_id = %s
                ORDER BY fee_id DESC
                LIMIT 1
            """, (student_id,))

            existing_fee = cursor.fetchone()

            if existing_fee:
                fee_id = existing_fee[0]
                default_total = float(existing_fee[1])
                default_paid = float(existing_fee[2] or 0)

                st.info("Existing fee record found.")

            else:
                fee_id = None
                default_total = 0.0
                default_paid = 0.0

            total_fee = st.number_input(
                "Total Fee",
                min_value=0.0,
                value=default_total,
                step=500.0,
                key="total_fee_input"
            )

            paid_amount = st.number_input(
                "Paid Amount",
                min_value=0.0,
                value=default_paid,
                step=500.0,
                key="paid_amount_input"
            )

            if paid_amount > total_fee:
                st.error("Paid amount cannot exceed total fee.")

            elif st.button("Save Fee Details"):
                try:
                    payment_date = (
                        date.today() if paid_amount > 0 else None
                    )

                    if fee_id is None:
                        cursor.execute("""
                            INSERT INTO fees
                            (student_id, total_fee, paid_amount, payment_date)
                            VALUES (%s, %s, %s, %s)
                        """, (
                            student_id, total_fee,
                            paid_amount, payment_date
                        ))

                    else:
                        cursor.execute("""
                            UPDATE fees
                            SET total_fee = %s,
                                paid_amount = %s,
                                payment_date = %s
                            WHERE fee_id = %s
                        """, (
                            total_fee, paid_amount,
                            payment_date, fee_id
                        ))

                    connection.commit()
                    st.success("Fee details saved successfully!")
                    st.rerun()

                except Exception as error:
                    connection.rollback()
                    st.error(f"Fee update failed: {error}")

        else:
            st.warning("Please register students first.")

        # Display fee records
        st.subheader("Student Fee Records")

        cursor.execute("""
            SELECT
                f.fee_id,
                s.student_name,
                f.total_fee,
                f.paid_amount,
                (f.total_fee - COALESCE(f.paid_amount, 0)),
                f.payment_date
            FROM fees f
            JOIN students s ON f.student_id = s.student_id
            ORDER BY f.fee_id DESC
        """)

        fee_records = cursor.fetchall()

        if fee_records:
            fee_df = pd.DataFrame(
                fee_records,
                columns=[
                    "Fee ID", "Student Name", "Total Fee",
                    "Paid Amount", "Pending Fee", "Payment Date"
                ]
            )

            st.dataframe(
                fee_df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Fee Payment Status")

            for record in fee_records:
                name = record[1]
                total = float(record[2])
                paid = float(record[3] or 0)
                pending = total - paid

                if total > 0 and pending <= 0:
                    st.success(f"{name} - Fully Paid")

                elif paid > 0:
                    st.warning(
                        f"{name} - Partially Paid | "
                        f"Pending: ₹{pending:,.2f}"
                    )

                else:
                    st.error(
                        f"{name} - Not Paid | "
                        f"Pending: ₹{pending:,.2f}"
                    )

        else:
            st.info("No fee records available.")

    except Exception as error:
        connection.rollback()
        st.error(f"Fee management error: {error}")

    finally:
        if cursor:
            cursor.close()
        connection.close()
