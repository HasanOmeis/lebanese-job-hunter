from src.agent.graph import build_graph           # the function we just wrote

app = build_graph()                               # build and compile the agent (nothing runs yet, 0 requests)
drawing = app.get_graph()                         # get the flowchart's structure

print("Nodes:", list(drawing.nodes))              # every box, including __start__ and __end__
print("Edges:", len(drawing.edges))               # how many arrows
print()                                           # empty line
print(drawing.draw_mermaid())                     # the flowchart as Mermaid text