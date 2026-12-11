# Hostel Room Allocation System (CE-100L, Topic T09)

## 1. What to install
1. Python 3.10 or newer: https://www.python.org/downloads/
   - Windows: tick "Add Python to PATH" in the installer.
2. VS Code (optional): https://code.visualstudio.com/ (or just use IDLE, which comes with Python).
3. Git (for GitHub version control): https://git-scm.com/downloads
No extra packages are needed. The project uses only Python's built-in `csv` and `os`.

## 2. Files
| File | Purpose |
|------|---------|
| hostel_allocation.py | The whole program (3 parts, one per member) |
| rooms.csv | Room data (room_no, hostel, capacity) |
| students.csv | Student data (name, reg_no, room_no) |
| test_hostel.py | Automatic tests |
| allocation_report.csv | Created by menu option 8 |

Put all files in ONE folder.

## 3. Run
Open a terminal in that folder:
    python hostel_allocation.py
Run tests:
    python test_hostel.py

## 4. Demo script for your presentation
1. Option 1 - show rooms and availability.
2. Option 4 - allocate 2601008 to B-201 (succeeds, shows new occupancy).
3. Option 4 - allocate 2601009 to A-101 (rejected: room full).
4. Option 4 - allocate 2601001 again (rejected: already allocated).
5. Option 5 - move a student to another room.
6. Option 7 - room-wise report, Option 8 - export CSV.

## 5. GitHub steps
    git init
    git add .
    git commit -m "Hostel room allocation system"
Create an empty repository on github.com, then:
    git remote add origin <your-repo-url>
    git branch -M main
    git push -u origin main
Each member should commit their own part so the history shows who did what.

## 6. Who owns what (from the proposal)
- Rai Muhammad Umer: PART 1 (rooms, capacity, availability)
- Saif ur Rehman: PART 2 (students, allocation, validation)
- Ghassan Ali: PART 3 (CSV storage, report, menu), tests, documentation
