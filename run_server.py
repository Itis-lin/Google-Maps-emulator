from app import create_app
from src.graph import Graph
from src.dijkstra import dijkstra
from src.astar import astar

graph = Graph.load_pickle("data/map.pkl")
app = create_app(graph, {"astar": astar, "dijkstra": dijkstra})

if __name__ == "__main__":
    print("Server starting on http://127.0.0.1:5000 ...")
    app.run(debug=False)