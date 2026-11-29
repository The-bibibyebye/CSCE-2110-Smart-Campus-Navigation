CSCE 2110 Project 2 - Smart Campus Navigation and Facility Analytics

The program loads campus data from four text files. Find facilities, explore
walkways and shortest routes, browse the department tree, and run reports.

BUILD AND RUN ON UNT CELL
From the project root, run:
  g++ -std=c++11 -Wall -Wextra -pedantic -Iinclude src/*.cpp -o campus
  ./campus
  ./campus testdata/validation

The optional argument replaces the default data/ directory. The program loads
buildings.txt, connections.txt, facilities.txt, and departments.txt in that order.
Each load has a summary. Bad records also produce line-numbered warnings.

FINAL MENU
  1. View all facilities
  2. Search facility by ID
  3. Search facility by name
  4. Search facility by category
  5. View campus graph
  6. Display graph counts and degrees
  7. Find reachable buildings (BFS)
  8. Find shortest path (BFS)
  9. Add department
 10. Search department
 11. Display department hierarchy
 12. Preorder traversal
 13. Postorder traversal
 14. Level-order traversal
 15. Department statistics
 16. Facility category report
 17. Graph connectivity report
 18. Exit

Option 0 also exits, as specified in UI-7. Search names accept spaces and
ignore capitalization and outer whitespace. Complete facility name matches
take priority, with a substring search when there is no complete match. This
preserves complete-name behavior from FAC-4 and supports the separate rubric's
partial-search requirement. Category search takes a complete category name.
Menu department additions are held in memory until exit.

MODULES
src/main.cpp        Coordinates file loading and the final menu.
Facility, HashTable Store facilities and look up IDs in custom hash buckets.
                    From h=0, update h=(31*h+ASCII(character)) mod capacity.
                    Default capacity is 11. Separate chains grow as needed.
CampusGraph         Stores buildings and undirected adjacency lists. BFS
                    calculates reachability, shortest paths, and components.
DepartmentTree      Owns a general tree and handles loading, insertion, search,
                    hierarchy, traversals, and department statistics.

include/ has headers, src/ has implementations, and data/ has the instructor
files. testdata/ contains separate test fixtures. tests/ contains the automated
integration runner and a standalone graph driver. Read design_document.txt for
the data structure details and test_results.txt for observed results.

FINAL CELL VERIFICATION
Use your own UNT account. Off campus, connect to UNT's VPN first.
Official guide:
https://engineering.unt.edu/cse/students/resources/centralized-environment-linux-labs-cell-machines.html

1. Transfer the ZIP to your CELL account (SFTP or scp) and extract it.
2. From the extracted project directory, run the g++ command above.
3. Run:
     hostname
     g++ --version
     python3 tests/run_final.py ./campus
     printf '8\nLibrary\nGym\n13\n14\n15\n16\n17\n18\n' | ./campus
4. If Valgrind is installed, also run:
     printf '9\nData Science\nCollege of Engineering\n13\n18\n' | valgrind --leak-check=full --error-exitcode=1 ./campus
5. Record the actual CELL host, compiler version, and results in
   test_results.txt for the final submission. Keep the executable out of Git
   and the ZIP. Rebuild the ZIP after changing any submission file.

DEMO
Group options by module: facilities (1-4, 16), graph (5-8, 17), tree (9-15).
Use Room 101 and Classroom for searches, Library to Gym for the route tie,
and Observatory for an isolated building. Add Data Science under College of
Engineering before demonstrating hierarchy, traversals, and statistics.
Finish with an invalid input followed by a valid option, then Exit.
