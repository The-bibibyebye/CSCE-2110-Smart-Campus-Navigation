// Author: Deepsan Shrestha
// Purpose: Tests the CampusGraph functions.


#include "../include/CampusGraph.h"
#include <iostream>

int main(){

    CampusGraph campus;

    //Add Buildings
    campus.addBuilding("Library");
    campus.addBuilding("Student Union");
    campus.addBuilding("Frisco Campus");
    campus.addBuilding("Discovery Park");

    //Add Connections
    campus.addConnection("Library", "Student Union");
    campus.addConnection("Library", "Frisco Campus");

    //Display Graph
    campus.displayGraph();

    // Test building names
    std::cout << "\nTesting building names:\n";
    std::cout << campus.addBuilding("library") << "\n";
    std::cout << campus.addBuilding("  LIBRARY  ") << "\n";
    std::cout << campus.addBuilding("New Building") << "\n";
    // Empty and whitespace-only building names
    std::cout << campus.addBuilding("") << "\n";
    std::cout << campus.addBuilding("   ") << "\n";
    std::cout << campus.addBuilding("\t\n") << "\n";

    
    std::cout << "\nTesting invalid connections:\n";
    // Connection to a building that doesn't exist
    std::cout << campus.addConnection("Library", "Unknown") << "\n";
    // Connecting a building to itself
    std::cout << campus.addConnection("Library", "Library") << "\n";
    // Duplicate connection
    std::cout << campus.addConnection("Library", "Student Union") << "\n";
    // Duplicate connection in reverse order
    std::cout << campus.addConnection("Student Union", "Library") << "\n";

    //Testing empty graph
    std::cout << "\nTesting empty graph:\n";
    CampusGraph emptyCampus;
    emptyCampus.displayGraph();

    //Testing graph statistics
    std::cout << "\nTesting graph statistics:\n";
    campus.displayStatistics();
    //Testing empty graph statistics
    std::cout << "\nTesting empty graph statistics:\n";
    emptyCampus.displayStatistics();

    //Testing reachable buildings from a given starting building
    std::cout << "\nTesting BFS from Library:\n";
    campus.displayReachable("Library");
    //Testing reachable buildings isolated building
    std::cout << "\nTesting BFS from isolated building:\n";
    campus.displayReachable("Discovery Park");
    //Testing reachable buildings from a building that doesn't exist
    std::cout << "\nTesting BFS from unknown building:\n";
    campus.displayReachable("Unknown Building");


    // Test BFS with longer paths
    std::cout << "\nTesting BFS with longer paths:\n";
    // Add new connections
    campus.addConnection("Student Union", "Discovery Park");
    campus.addConnection("Discovery Park", "New Building");
    // Run BFS again using the updated graph
    campus.displayReachable("Library");

    
    std::cout << "\nTesting case-insensitive BFS:\n";
    campus.displayReachable("  library  ");
    std::cout << "\nTesting BFS on empty graph:\n";
    emptyCampus.displayReachable("Library");


    CampusGraph finalGraph;

    finalGraph.addBuilding("Library");
    finalGraph.addBuilding("Student Union");
    finalGraph.addBuilding("Science Building");
    finalGraph.addBuilding("Engineering Building");
    finalGraph.addBuilding("Business Building");
    finalGraph.addBuilding("Gym");
    finalGraph.addBuilding("Observatory");

    finalGraph.addConnection("Library", "Student Union");
    finalGraph.addConnection("Library", "Business Building");
    finalGraph.addConnection("Student Union", "Science Building");
    finalGraph.addConnection("Student Union", "Gym");
    finalGraph.addConnection("Science Building", "Engineering Building");
    finalGraph.addConnection("Business Building", "Gym");

    // Tests shortest path between non-adjacent buildings
    std::cout << "\nTesting shortest path:\n";
    finalGraph.displayShortestPath("Library", "Engineering Building");

    // Tests two equally short paths
    std::cout << "\nTesting equally short paths:\n";
    finalGraph.displayShortestPath("Library", "Gym");

    // Tests same starting and destination building
    std::cout << "\nTesting same building:\n";
    finalGraph.displayShortestPath("Library", "Library");

    // Tests disconnected buildings
    std::cout << "\nTesting unreachable destination:\n";
    finalGraph.displayShortestPath("Library", "Observatory");

    // Tests unknown starting building
    std::cout << "\nTesting unknown starting building:\n";
    finalGraph.displayShortestPath("Unknown Building", "Library");

    // Tests unknown destination building
    std::cout << "\nTesting unknown destination:\n";
    finalGraph.displayShortestPath("Library", "Unknown Building");

    // Tests case-insensitive names and whitespace
    std::cout << "\nTesting case-insensitive shortest path:\n";
    finalGraph.displayShortestPath(" library ", "GYM");

    // Tests connectivity report using instructor's campus data
    std::cout << "\nTesting connectivity report:\n";
    finalGraph.displayConnectivityReport();

    // Tests connectivity report on an empty graph
    std::cout << "\nTesting empty graph connectivity:\n";
    CampusGraph emptyReportGraph;
    emptyReportGraph.displayConnectivityReport();

    // Tests highest-degree ties and no isolated buildings
    std::cout << "\nTesting highest-degree ties:\n";
    CampusGraph tieGraph;

    tieGraph.addBuilding("Building A");
    tieGraph.addBuilding("Building B");
    tieGraph.addBuilding("Building C");

    tieGraph.addConnection("Building A", "Building B");
    tieGraph.addConnection("Building B", "Building C");
    tieGraph.addConnection("Building C", "Building A");

    tieGraph.displayConnectivityReport();

    // Tests shortest-path tie-breaking using custom data
    std::cout << "\nTesting custom shortest-path ties:\n";

    CampusGraph customGraph;

    customGraph.addBuilding("A");
    customGraph.addBuilding("B");
    customGraph.addBuilding("C");
    customGraph.addBuilding("D");

    customGraph.addConnection("A", "C");
    customGraph.addConnection("A", "B");
    customGraph.addConnection("B", "D");
    customGraph.addConnection("C", "D");

    customGraph.displayShortestPath("A", "D");
    return 0;
}