"""
Hostel Room Allocation System
CE-100L | Air University | Section BEEP-B
Topic T09

Run with:  python hostel_allocation.py

Files used (CSV, created automatically if missing):
    rooms.csv     -> room_no, hostel, capacity
    students.csv  -> name, reg_no, room_no   (room_no empty = not allocated)
    allocation_report.csv -> created by menu option 8

Code is split in 3 parts, matching the proposal's work distribution:
    PART 1 - Room data and availability logic      (Rai Muhammad Umer)
    PART 2 - Students, allocation and validation   (Saif ur Rehman)
    PART 3 - CSV storage, reports and the menu     (Ghassan Ali)
"""

import csv
import os

ROOMS_FILE = "rooms.csv"
STUDENTS_FILE = "students.csv"
REPORT_FILE = "allocation_report.csv"

ROOM_FIELDS = ["room_no", "hostel", "capacity"]
STUDENT_FIELDS = ["name", "reg_no", "room_no"]


# =====================================================================
# PART 1 - ROOM DATA STRUCTURE, CAPACITY AND AVAILABILITY LOGIC
# A room is a dictionary: {"room_no": "A-101", "hostel": "Block A", "capacity": "4"}
# Occupancy is NOT stored; it is counted from the students list, so it
# can never go out of sync.
# =====================================================================

def normalize_room_no(text):
    """'  a-101 ' -> 'A-101'"""
    return text.strip().upper()


def find_room(rooms, room_no):
    """Return the room dictionary, or None if it does not exist."""
    room_no = normalize_room_no(room_no)
    for room in rooms:
        if room["room_no"] == room_no:
            return room
    return None


def occupancy(students, room_no):
    """How many students are currently assigned to this room."""
    return sum(1 for s in students if s["room_no"] == room_no)


def available_spaces(room, students):
    return int(room["capacity"]) - occupancy(students, room["room_no"])


def room_status(room, students):
    """Return 'Vacant', 'Partially occupied' or 'Full'."""
    used = occupancy(students, room["room_no"])
    if used == 0:
        return "Vacant"
    if used >= int(room["capacity"]):
        return "Full"
    return "Partially occupied"


def add_room(rooms, room_no, hostel, capacity):
    """Add a new room. Returns (True/False, message)."""
    room_no = normalize_room_no(room_no)
    hostel = hostel.strip()
    if not room_no or not hostel:
        return False, "Room number and hostel/block cannot be empty."
    if not capacity.strip().isdigit() or int(capacity) < 1:
        return False, "Capacity must be a whole number of 1 or more."
    if find_room(rooms, room_no):
        return False, f"Room {room_no} already exists."
    rooms.append({"room_no": room_no, "hostel": hostel, "capacity": str(int(capacity))})
    return True, f"Room {room_no} ({hostel}, capacity {int(capacity)}) added."


# =====================================================================
# PART 2 - STUDENT RECORDS, ALLOCATION AND INPUT VALIDATION
# A student is a dictionary: {"name": "Ali Khan", "reg_no": "2601001", "room_no": "A-101"}
# =====================================================================

def valid_name(name):
    """Letters and spaces only, not empty."""
    cleaned = name.strip()
    return bool(cleaned) and all(ch.isalpha() or ch == " " for ch in cleaned)


def valid_reg_no(reg_no):
    """Registration number = exactly 7 digits (like 2602891)."""
    reg_no = reg_no.strip()
    return reg_no.isdigit() and len(reg_no) == 7


def find_student(students, reg_no):
    reg_no = reg_no.strip()
    for student in students:
        if student["reg_no"] == reg_no:
            return student
    return None


def add_student(students, name, reg_no):
    """Add a student with no room yet. Returns (True/False, message)."""
    name = " ".join(name.split())
    reg_no = reg_no.strip()
    if not valid_name(name):
        return False, "Name is required and must contain letters only."
    if not valid_reg_no(reg_no):
        return False, "Registration number must be exactly 7 digits."
    if find_student(students, reg_no):
        return False, f"A student with registration number {reg_no} already exists."
    students.append({"name": name.title(), "reg_no": reg_no, "room_no": ""})
    return True, f"Student {name.title()} ({reg_no}) added."


def allocate_student(rooms, students, reg_no, room_no):
    """Give a not-yet-allocated student a room. Returns (True/False, message)."""
    if not valid_reg_no(reg_no):
        return False, "Registration number must be exactly 7 digits."
    student = find_student(students, reg_no)
    if student is None:
        return False, f"No student found with registration number {reg_no.strip()}."
    if student["room_no"]:
        return False, (f"{student['name']} is already allocated to room "
                       f"{student['room_no']}. Use 'Change room' instead.")
    room = find_room(rooms, room_no)
    if room is None:
        return False, f"Room {normalize_room_no(room_no)} does not exist."
    if available_spaces(room, students) <= 0:
        return False, f"Room {room['room_no']} is full. Allocation rejected."
    student["room_no"] = room["room_no"]
    left = available_spaces(room, students)
    used = occupancy(students, room["room_no"])
    return True, (f"{student['name']} allocated to room {room['room_no']}. "
                  f"Occupancy: {used}/{room['capacity']} ({left} space(s) left).")


def change_room(rooms, students, reg_no, new_room_no):
    """Move an already-allocated student to another room."""
    student = find_student(students, reg_no)
    if student is None:
        return False, f"No student found with registration number {reg_no.strip()}."
    if not student["room_no"]:
        return False, f"{student['name']} has no room yet. Use 'Allocate' first."
    room = find_room(rooms, new_room_no)
    if room is None:
        return False, f"Room {normalize_room_no(new_room_no)} does not exist."
    if room["room_no"] == student["room_no"]:
        return False, f"{student['name']} is already in room {room['room_no']}."
    if available_spaces(room, students) <= 0:
        return False, f"Room {room['room_no']} is full. Change rejected."
    old = student["room_no"]
    student["room_no"] = room["room_no"]
    return True, f"{student['name']} moved from room {old} to room {room['room_no']}."


# =====================================================================
# PART 3 - CSV STORAGE, REPORTS AND MENU
# =====================================================================

def load_csv(filename):
    """Read a CSV file into a list of dictionaries ([] if file is missing)."""
    if not os.path.exists(filename):
        return []
    with open(filename, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_csv(filename, fieldnames, rows):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def save_all(rooms, students):
    save_csv(ROOMS_FILE, ROOM_FIELDS, rooms)
    save_csv(STUDENTS_FILE, STUDENT_FIELDS, students)


def show_rooms(rooms, students):
    print("\n" + "=" * 78)
    print(f"{'Room':<8}{'Hostel/Block':<16}{'Capacity':<10}{'Occupied':<10}{'Available':<11}Status")
    print("-" * 78)
    if not rooms:
        print("No rooms added yet.")
    for room in rooms:
        used = occupancy(students, room["room_no"])
        print(f"{room['room_no']:<8}{room['hostel']:<16}{room['capacity']:<10}"
              f"{used:<10}{available_spaces(room, students):<11}{room_status(room, students)}")
    print("=" * 78)


def show_students(students):
    print("\n" + "=" * 52)
    print(f"{'Reg No':<10}{'Name':<26}Room")
    print("-" * 52)
    if not students:
        print("No students added yet.")
    for s in students:
        print(f"{s['reg_no']:<10}{s['name']:<26}{s['room_no'] or 'Not allocated'}")
    print("=" * 52)


def show_room_wise_report(rooms, students):
    print("\n------------- ROOM-WISE ALLOCATION REPORT -------------")
    for room in rooms:
        used = occupancy(students, room["room_no"])
        print(f"\nRoom {room['room_no']} | {room['hostel']} | "
              f"Capacity {room['capacity']} | Occupied {used} | "
              f"Remaining {available_spaces(room, students)}")
        occupants = [s for s in students if s["room_no"] == room["room_no"]]
        if occupants:
            for s in occupants:
                print(f"    - {s['name']} ({s['reg_no']})")
        else:
            print("    (no occupants)")
    waiting = [s for s in students if not s["room_no"]]
    print(f"\nStudents without a room: {len(waiting)}")
    for s in waiting:
        print(f"    - {s['name']} ({s['reg_no']})")
    print("--------------------------------------------------------")


def export_report(rooms, students):
    """Save the room-wise allocation list to allocation_report.csv."""
    rows = []
    for room in rooms:
        occupants = [s for s in students if s["room_no"] == room["room_no"]]
        rows.append({
            "room_no": room["room_no"],
            "hostel": room["hostel"],
            "capacity": room["capacity"],
            "occupancy": len(occupants),
            "remaining": available_spaces(room, students),
            "status": room_status(room, students),
            "occupants": "; ".join(f"{s['name']} ({s['reg_no']})" for s in occupants),
        })
    fields = ["room_no", "hostel", "capacity", "occupancy", "remaining", "status", "occupants"]
    save_csv(REPORT_FILE, fields, rows)
    return f"Report saved to {REPORT_FILE}"


def print_menu():
    print("\n===== HOSTEL ROOM ALLOCATION SYSTEM =====")
    print("1. View rooms (capacity / occupancy / availability)")
    print("2. Add a room")
    print("3. Add a student")
    print("4. Allocate a student to a room")
    print("5. Change a student's room")
    print("6. View all students")
    print("7. Room-wise report")
    print("8. Export report to CSV file")
    print("0. Exit")


def main():
    rooms = load_csv(ROOMS_FILE)
    students = load_csv(STUDENTS_FILE)
    for s in students:                      # make sure the key exists
        s["room_no"] = (s.get("room_no") or "").strip()

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_rooms(rooms, students)

        elif choice == "2":
            ok, msg = add_room(rooms,
                               input("Room number (e.g. A-101): "),
                               input("Hostel/Block (e.g. Block A): "),
                               input("Capacity: "))
            print(("OK: " if ok else "ERROR: ") + msg)

        elif choice == "3":
            ok, msg = add_student(students,
                                  input("Student name: "),
                                  input("Registration number (7 digits): "))
            print(("OK: " if ok else "ERROR: ") + msg)

        elif choice == "4":
            ok, msg = allocate_student(rooms, students,
                                       input("Student registration number: "),
                                       input("Room number: "))
            print(("OK: " if ok else "ERROR: ") + msg)

        elif choice == "5":
            ok, msg = change_room(rooms, students,
                                  input("Student registration number: "),
                                  input("New room number: "))
            print(("OK: " if ok else "ERROR: ") + msg)

        elif choice == "6":
            show_students(students)

        elif choice == "7":
            show_room_wise_report(rooms, students)

        elif choice == "8":
            print(export_report(rooms, students))

        elif choice == "0":
            save_all(rooms, students)
            print("Data saved. Goodbye!")
            break

        else:
            print("Invalid option. Please enter a number from the menu.")
            continue

        save_all(rooms, students)           # auto-save after every action


if __name__ == "__main__":
    main()
