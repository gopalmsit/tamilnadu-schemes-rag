import pickle
import json
import networkx as nx
from pathlib import Path


# 1. PROJECT PATH
project_folder = Path(__file__).resolve().parent.parent

json_path = project_folder / "data" / "schemes.json"


# 2. LOAD SCHEME DATA
with open(json_path, "r", encoding="utf-8") as file:
    schemes = json.load(file)

print(f"Total schemes loaded: {len(schemes)}")


# 3. CREATE KNOWLEDGE GRAPH
graph = nx.DiGraph()


# 4. ADD NODES AND RELATIONSHIPS
for scheme in schemes:

    scheme_name = str(
        scheme.get("scheme_name", "")
    ).strip()

    department = str(
        scheme.get("Concerned Department", "")
    ).strip()

    beneficiaries = str(
        scheme.get("Beneficiaries", "")
    ).strip()

    benefits = str(
        scheme.get("Types of Benefits", "")
    ).strip()

    # Add scheme node
    if scheme_name:

        graph.add_node(
            scheme_name,
            node_type="Scheme"
        )

    # Add department and relationship
    if scheme_name and department:

        graph.add_node(
            department,
            node_type="Department"
        )

        graph.add_edge(
            scheme_name,
            department,
            relationship="BELONGS_TO"
        )

    # Add beneficiary and relationship
    if scheme_name and beneficiaries:

        graph.add_node(
            beneficiaries,
            node_type="Beneficiary"
        )

        graph.add_edge(
            scheme_name,
            beneficiaries,
            relationship="BENEFITS"
        )

    # Add benefit and relationship
    if scheme_name and benefits:

        graph.add_node(
            benefits,
            node_type="Benefit"
        )

        graph.add_edge(
            scheme_name,
            benefits,
            relationship="PROVIDES"
        )


# 5. DISPLAY GRAPH INFORMATION
print("\nKnowledge Graph Created Successfully!")

print("Total Nodes:", graph.number_of_nodes())
print("Total Relationships:", graph.number_of_edges())


# 6. DISPLAY SAMPLE RELATIONSHIPS
print("\nSample Relationships:")

for source, target, data in list(graph.edges(data=True))[:10]:

    print(
        f"{source} --[{data['relationship']}]--> {target}"
    )


# 7. SAVE GRAPH
graph_path = project_folder / "knowledge_graph" / "schemes_graph.pkl"

with open(graph_path, "wb") as file:
    pickle.dump(graph, file)

print("\nKnowledge Graph saved successfully!")
print("Saved location:", graph_path)
