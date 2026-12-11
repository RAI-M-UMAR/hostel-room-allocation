"""
Automatic tests. Run with:  python test_hostel.py
Uses in-memory fictional data, so your CSV files are NOT touched.
"""
import unittest
from hostel_allocation import (add_room, add_student, allocate_student,
                               change_room, occupancy, room_status, find_room)


def sample():
    rooms, students = [], []
    add_room(rooms, "A-101", "Block A", "4")
    add_room(rooms, "A-102", "Block A", "2")
    for i, name in enumerate(["Ahmed Raza", "Bilal Khan", "Danish Ali",
                              "Farhan Malik", "Hamza Shah"], start=1):
        add_student(students, name, f"260100{i}")
    for reg in ("2601001", "2601002", "2601003"):      # room A-101 -> 3/4
        allocate_student(rooms, students, reg, "A-101")
    return rooms, students


class HostelTests(unittest.TestCase):

    def test_proposal_example_capacity4_occupancy3(self):
        rooms, students = sample()
        self.assertEqual(occupancy(students, "A-101"), 3)
        ok, _ = allocate_student(rooms, students, "2601004", "A-101")
        self.assertTrue(ok)                                   # 3 -> 4
        self.assertEqual(occupancy(students, "A-101"), 4)
        self.assertEqual(room_status(find_room(rooms, "A-101"), students), "Full")
        ok, msg = allocate_student(rooms, students, "2601005", "A-101")
        self.assertFalse(ok)                                  # full -> rejected
        self.assertIn("full", msg)
        self.assertEqual(occupancy(students, "A-101"), 4)

    def test_duplicate_allocation_rejected(self):
        rooms, students = sample()
        ok, msg = allocate_student(rooms, students, "2601001", "A-102")
        self.assertFalse(ok)
        self.assertIn("already allocated", msg)

    def test_duplicate_student_rejected(self):
        _, students = sample()
        ok, _ = add_student(students, "Someone Else", "2601001")
        self.assertFalse(ok)

    def test_validation(self):
        rooms, students = sample()
        self.assertFalse(add_student(students, "", "2601010")[0])
        self.assertFalse(add_student(students, "Test User", "12AB")[0])
        self.assertFalse(add_room(rooms, "C-1", "Block C", "0")[0])
        self.assertFalse(add_room(rooms, "C-1", "", "3")[0])
        self.assertFalse(allocate_student(rooms, students, "2601004", "Z-999")[0])

    def test_change_room(self):
        rooms, students = sample()
        ok, _ = change_room(rooms, students, "2601001", "A-102")
        self.assertTrue(ok)
        self.assertEqual(occupancy(students, "A-101"), 2)
        self.assertEqual(occupancy(students, "A-102"), 1)
        ok, _ = change_room(rooms, students, "2601004", "A-102")   # has no room
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main(verbosity=2)
