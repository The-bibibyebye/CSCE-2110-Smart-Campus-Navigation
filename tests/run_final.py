"""Run the Section 10 integration cases against a compiled campus executable."""
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "campus"
passed = total = 0
FILES = ("buildings", "connections", "facilities", "departments")


def case(description, data, inputs, expected, excluded=()):
    """Check ordered output and record observed text and process status."""
    global passed, total
    total += 1
    run = subprocess.run([str(EXE), data], cwd=ROOT, input=inputs, text=True,
                         capture_output=True, timeout=10)
    observed = []
    position = 0
    for pattern in expected:
        match = re.search(pattern, run.stdout[position:])
        if match is None:
            observed.append(f"MISSING (in order): {pattern}")
        else:
            observed.append(match.group())
            position += match.end()
    unexpected = [p for p in excluded if re.search(p, run.stdout)]
    ok = (all(not x.startswith("MISSING") for x in observed)
          and not unexpected and not run.stderr and run.returncode == 0)
    passed += ok
    print(f"F{total:02}: {description}\nInput: {data}, {inputs.splitlines()!r}")
    print(f"Expected (ordered patterns): {expected!r}")
    if excluded:
        print(f"Expected absent: {excluded!r}")
    print(f"Actual: {observed!r}; exit {run.returncode}")
    if not ok:
        print(run.stdout, run.stderr, f"Unexpected patterns: {unexpected!r}")
    print(f"Result: {'PASS' if ok else 'FAIL'}\n")


def loads(counts):
    """Match each file's loading totals in specification order."""
    return [fr"{f}\.txt: {yes} accepted, {no} rejected" for f, (yes, no)
            in zip(FILES, counts)]


def stats(total, leaves, height, children):
    """Match the four displayed department statistics."""
    return (f"Total departments: {total}\nLeaf departments: {leaves}\n"
            f"Tree height: {height}\nMaximum children: {children}")


def main():
    exit_text = "Exiting the program."
    case("Sample loads and ordered facility listing", "data", "1\n18\n",
         loads([(7, 0), (6, 0), (10, 0), (7, 0)]) +
         [re.escape(line) for line in
          [" | ".join(line.split("|")) for line in
           (ROOT / "data/facilities.txt").read_text().splitlines()[1:]]] +
         ["Total facilities: 10", exit_text])
    case("Validation, duplicates, references, missing fields and inline #", "testdata/validation", "1\n18\n",
         [r"buildings.txt:4: Duplicate building: alpha", r"buildings.txt:5: Expected one",
          *loads([(2, 2)]), r"connections.txt:2: Duplicate connection",
          r"connections.txt:3: Self-connections", r"connections.txt:4: Unknown building: Missing",
          "connections.txt: 1 accepted, 3 rejected", r"facilities.txt:2: Duplicate facility ID: F001",
          r"facilities.txt:4: Unknown building: Missing", r"facilities.txt:5: Invalid ID",
          r"facilities.txt:6: All facility fields must be nonempty",
          "facilities.txt: 2 accepted, 4 rejected", r"departments.txt:3: Duplicate department",
          r"departments.txt:4: Unknown parent department: Missing",
          r"departments.txt:5: Expected DepartmentName\|ParentName",
          "departments.txt: 2 accepted, 3 rejected", r"F001 \| Room #5 \| Alpha \| Lab",
          r"F002 \| Room #5 \| Beta \| Lab", exit_text])
    case("CRLF, outer whitespace, comments, lowercase ID and short records", "testdata/file-edges",
         "2\nf004\n12\n18\n",
         loads([(2, 0), (1, 1), (1, 1), (2, 1)]) +
         [r"F004 \| Room #5 \| Alpha \| Lab", "Campus -> Child", exit_text])
    missing = "testdata/no-such-directory"
    case("Each missing file reports an error then a zero summary", missing, "18\n",
         [p for f in FILES for p in
          (f"Error: Could not open {missing}/{f}.txt", f"{f}.txt: 0 accepted, 0 rejected")] +
         [exit_text])
    case("Empty files, empty searches, reports and traversals", "testdata/empty",
         "1\n5\n6\n11\n12\n13\n14\n15\n16\n17\n18\n",
         loads([(0, 0)] * 4) + [r"No facilities found.\nTotal facilities: 0",
          "Campus graph is empty", "Total buildings: 0", "Campus graph is empty",
          "Total connections: 0"] + ["No departments are loaded."] * 5 +
         [stats(0, 0, "N/A", 0), "Facilities are not available.\nTotal facilities: 0",
          "Total buildings: 0\nTotal connections: 0\nCampus is empty.\nConnected components: 0",
          exit_text], ["Could not open"])
    case("Valid, normalized, malformed and missing facility IDs", "data",
         "2\nF004\n2\n f004 \n2\n004\n2\n f999 \n18\n",
         [r"F004 \| Computer Lab A \| Science Building \| Computer Lab"] * 2 +
         ["Invalid ID", "Facility not found: F999", exit_text])
    for folder, rejected in [("collision", 0), ("collision-duplicate", 1)]:
        case("Collision and preservation of original IDs", f"testdata/{folder}",
             "2\nF001\n2\nF013\n18\n",
             [fr"2 accepted, {rejected} rejected \| hash capacity: 11 \| entries: 2 \| collisions: 1",
              r"F001 \| ", r"F013 \| ", exit_text])
    case("Name and category matches, misses, and case-insensitive partial names", "data",
         "3\n rOOM 101 \n3\n  computer lab \n3\nNo Such Name\n4\n clASSroom \n4\nNo Such Category\n18\n",
         [r"F005 \| Room 101", r"F007 \| Room 101", "Match count: 2",
          r"F004 \| Computer Lab A", r"F006 \| Computer Lab B", "Match count: 2",
          "Facility not found: no such name\nMatch count: 0",
          r"F005 \| Room 101", r"F007 \| Room 101", r"F009 \| Room 205",
          "Match count: 3", "Facility not found: no such category\nMatch count: 0", exit_text])
    case("Graph display and neighbors, totals and all degrees", "data", "5\n6\n18\n",
         [r"Library: Student Union, Business Building", r"Observatory: \(no connections\)",
          "Total buildings: 7", "Library: 2\nStudent Union: 3\nScience Building: 2\nEngineering Building: 1\nBusiness Building: 2\nGym: 2\nObservatory: 0",
          "Total connections: 6", exit_text])
    case("BFS connected, isolated and unknown start", "data",
         "7\n Library \n7\nObservatory\n7\nMissing Building\n18\n",
         ["Library - Distance: 0\nStudent Union - Distance: 1\nBusiness Building - Distance: 1\nScience Building - Distance: 2\nGym - Distance: 2\nEngineering Building - Distance: 3",
          "Reachable buildings: 6 out of 7", "Observatory - Distance: 0\n\nReachable buildings: 1 out of 7",
          "Building not found: Missing Building", exit_text])
    case("Shortest path normal, tied, zero length, invalid and disconnected", "data",
         "8\nLibrary\nEngineering Building\n8\n library \nGYM\n8\nLibrary\nLibrary\n8\nUnknown Start\nLibrary\n8\nLibrary\nUnknown End\n8\nLibrary\nObservatory\n18\n",
         ["Shortest path:\nLibrary\nStudent Union\nScience Building\nEngineering Building\nNumber of connections: 3",
          "Shortest path:\nLibrary\nStudent Union\nGym\nNumber of connections: 2",
          "Shortest path:\nLibrary\nNumber of connections: 0", "Building not found: Unknown Start",
          "Building not found: Unknown End", "No path found between Library and Observatory", exit_text])
    case("Custom tie follows connection order and reports all highest-degree buildings", "testdata/tie",
         "8\nA\nD\n17\n18\n",
         ["Shortest path:\nA\nC\nD\nNumber of connections: 2", "Total buildings: 4\nTotal connections: 4",
          "Highest degree buildings:\nA: 2\nB: 2\nC: 2\nD: 2", "Isolated buildings:\nNone",
          "Connected components: 1", exit_text])
    case("Root creation skips the parent prompt, traverses and computes height zero", "testdata/empty",
         "9\nTest University\n10\n test university \n11\n12\n13\n14\n15\n18\n",
         ["Department added: Test University", "Name: Test University\nParent: None\nDirect children: 0\nDepth: 0"]
         + ["Enter your choice: Test University\n"] * 4 + [stats(1, 1, 0, 0), exit_text],
         ["Enter parent department:"])
    case("Department searches, indentation, insert and rejection", "data",
         "10\nUniversity\n10\ncomputer science\n10\nMissing Department\n9\nOrphan\nMissing Parent\n9\nCOMPUTER SCIENCE\n9\nData Science\nCollege of Engineering\n11\n15\n18\n",
         ["Name: University\nParent: None\nDirect children: 2\nDepth: 0",
          "Name: Computer Science\nParent: College of Engineering\nDirect children: 0\nDepth: 2",
          "Department not found: Missing Department", "Unknown parent department: Missing Parent",
          "Duplicate department: COMPUTER SCIENCE", "Department added: Data Science",
          "University\n    College of Engineering\n        Computer Science\n        Electrical Engineering\n        Data Science",
          stats(8, 5, 2, 3), exit_text])
    case("Sample preorder, postorder, level order, and statistics", "data", "12\n13\n14\n15\n18\n",
         ["University -> College of Engineering -> Computer Science -> Electrical Engineering -> College of Science -> Mathematics -> Physics",
          "Computer Science -> Electrical Engineering -> College of Engineering -> Mathematics -> Physics -> College of Science -> University",
          "University -> College of Engineering -> College of Science -> Computer Science -> Electrical Engineering -> Mathematics -> Physics",
          stats(7, 4, 2, 2), exit_text])
    case("Category report all sample percentages and total", "data", "16\n18\n",
         [r"Library +2 +20\.0%", r"Tutoring Center +1 +10\.0%", r"Student Services Office +1 +10\.0%",
          r"Computer Lab +2 +20\.0%", r"Classroom +3 +30\.0%", r"Recreation +1 +10\.0%",
          r"Total +10 +100\.0%", exit_text])
    case("Category grouping uses first accepted spelling", "testdata/validation", "16\n18\n",
         [r"Lab +2 +100\.0%", r"Total +2 +100\.0%", exit_text], [r"lab +\d", r"Other +\d"])
    case("Connectivity includes isolated building and both components", "data", "17\n18\n",
         ["Total buildings: 7\nTotal connections: 6", "Highest degree buildings:\nStudent Union: 3",
          "Isolated buildings:\nObservatory", "Connected components: 2", exit_text])
    case("Menu recovery from blank, text, trailing junk, range and blank names", "data",
         "\nabc\n12abc\n99\n3\n \n4\n\n8\n\n8\nLibrary\n\n9\n\n9\nNew Dept\n\n10\n\n7\nStudent Union\n0\n",
         ["Invalid input"] * 3 + ["Invalid choice", "Facility name cannot be blank",
          "Facility category cannot be blank", "Building name cannot be blank",
          "Building name cannot be blank", "Department name cannot be blank",
          "Parent name cannot be blank", "Department name cannot be blank",
          "Student Union - Distance: 0", exit_text])
    case("Repeated edges, invalid roots and exact name priority", "testdata/repeated-records",
         "3\nROOM\n3\nroo\n16\n12\n18\n",
         ["connections.txt:2: Duplicate connection", "connections.txt:3: Duplicate connection",
          "connections.txt: 1 accepted, 2 rejected", "facilities.txt:1: Unknown building: Unknown",
          "departments.txt:1: The first department must have parent NONE",
          "departments.txt:3: Unknown parent department: NONE", "departments.txt: 1 accepted, 2 rejected",
          r"F001 \| Room \| Alpha \| Lab\nMatch count: 1",
          r"F001 \| Room \| Alpha \| Lab\nF002 \| Room Annex \| Beta \| Lab\nMatch count: 2",
          r"Lab +2 +100\.0%", "Enter your choice: Campus", exit_text])
    case("EOF during a prompt exits cleanly", "data", "8\nLibrary\n",
         ["Enter the destination building:"])
    print(f"{passed}/{total} cases passed.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
