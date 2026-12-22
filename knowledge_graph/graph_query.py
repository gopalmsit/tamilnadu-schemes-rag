
import pickle
from pathlib import Path


# 1. LOAD KNOWLEDGE GRAPH
project_folder = Path(__file__).resolve().parent.parent

graph_path = project_folder / "knowledge_graph" / "schemes_graph.pkl"

with open(graph_path, "rb") as file:
    graph = pickle.load(file)

print("Knowledge Graph loaded successfully!")
print("Total Nodes:", graph.number_of_nodes())
print("Total Relationships:", graph.number_of_edges())


# 2. FIND SCHEMES BY DEPARTMENT
def find_schemes_by_department(department_name):

    results = []

    for source, target, data in graph.edges(data=True):

        if (
            data.get("relationship") == "BELONGS_TO"
            and target.lower() == department_name.lower()
        ):
            results.append(source)

    return results


# 3. FIND SCHEMES BY BENEFICIARY
def find_schemes_by_beneficiary(beneficiary_name):

    results = []

    for source, target, data in graph.edges(data=True):

        if (
            data.get("relationship") == "BENEFITS"
            and target.lower() == beneficiary_name.lower()
        ):
            results.append(source)

    return results


# 4. FIND BENEFITS OF A SCHEME
def find_scheme_benefits(scheme_name):

    results = []

    for source, target, data in graph.edges(data=True):

        if (
            source.lower() == scheme_name.lower()
            and data.get("relationship") == "PROVIDES"
        ):
            results.append(target)

    return results


# 5. TEST QUERIES
print("\n1. Schemes under Agriculture Department:")

department_results = find_schemes_by_department(
    "Agriculture - Farmers Welfare Department"
)

for scheme in department_results:
    print("-", scheme)


print("\n2. Schemes benefiting Farmers:")

farmer_results = find_schemes_by_beneficiary("Farmers")

for scheme in farmer_results:
    print("-", scheme)


print("\n3. Benefits of Training to Farmers:")

benefits = find_scheme_benefits("Training to Farmers")

for benefit in benefits:
    print("-", benefit)
