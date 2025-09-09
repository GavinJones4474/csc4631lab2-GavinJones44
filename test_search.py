from main import run_search, uninformed_mazes, informed_mazes, dust_mazes

def test_uninformed():
    for i in uninformed_mazes:
        run_search("BFS", i, 0, False)
        run_search("DFS", i, 0, False)
        run_search("ID", i, 0, False)
        run_search("Uniform", i, 0, False)

def test_informed():
    for i in informed_mazes:
        run_search("AStar", i, 0, False)
        run_search("Greedy", i, 0, False)

def test_dust():
    for i in dust_mazes:
        run_search("AStar", i, 0, False)
        run_search("Greedy", i, 0, False)

def main():
    test_uninformed()
    test_informed()
    test_dust()

if __name__ == '__main__':
    main()