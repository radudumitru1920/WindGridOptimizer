import numpy as np
import copy
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

wind_grid = {
    'SOURCE': {'Casimcea': 0, 'Harsova': 0, 'Constanta': 0}, 
    'Rasova': {'Ostrov': 200, 'Medgidia': 150},
    'Ostrov': {'Adamclisi': 180, 'Medgidia': 120},
    'Adamclisi': {'Cobadin': 150, 'Negru_Voda': 150},
    'Harsova': {'Macin': 250, 'Casimcea': 200},
    'Macin': {'Isaccea': 220, 'Tulcea': 180},
    'Isaccea': {'Tulcea': 250, 'Macin': 220},
    'Medgidia': {'Constanta': 300, 'Casimcea': 250, 'Cobadin': 200},
    'Cobadin': {'Mangalia': 200, 'Negru_Voda': 150},
    'Casimcea': {'Babadag': 250, 'Tulcea': 300},
    'Constanta': {'Navodari': 350, 'Mangalia': 300, 'Babadag': 250},
    'Navodari': {'Babadag': 300, 'Constanta': 350},
    'Mangalia': {'Negru_Voda': 150, 'Constanta': 150},
    'Negru_Voda': {'Cobadin': 150},
    'Babadag': {'Tulcea': 350, 'Casimcea': 250},
    'Tulcea': {'Isaccea': 250, 'Babadag': 350, 'Casimcea': 300},
}

eolian_capacity = 1200
def eolian_power(speed, temp, capacity):
    if speed < 3 or speed > 25:
        return 0
    elif speed < 12:
        power = capacity * ((speed - 3)/9) ** 2
    else:
        power = capacity

    factor_temp = 1.0 - (temp - 15) * 0.002
    noise = np.random.normal(0, 25)

    return max(0.0, min(capacity, power * factor_temp + noise))

source ={}
def BFS(graph, start, destination, source):
    visited = set([start])
    queue = [start]
    source.clear()

    while queue:
        current = queue.pop(0)

        for node, c in graph[current].items():
            if node not in visited and c > 0:
                visited.add(node)
                source[node] = current

                if node == destination:
                    route = []
                    n = destination
                    while n is not None:
                        route.append(n)
                        n = source.get(n)

                    route.reverse()
                    return route 

                queue.append(node)

#route = BFS(START, DESTINATION, source)
# print(route)

def edmonds_karp(graph, start, destination):
    rezidual = {node : dict(n) for node, n in graph.items()}
    max_flow = 0
    source = {}

    while True:
        route = BFS(rezidual, start,destination, source)
       
        if not route:
            break

        bottleneck = float('inf')

        for i in range(len(route)-1):
            u, v = route[i], route[i+1]
            bottleneck = min(bottleneck, rezidual[u][v])

        for i in range(len(route) - 1):
            u, v = route[i], route[i + 1]
            rezidual[u][v] -= bottleneck
            rezidual[v][u] = rezidual[v].get(u, 0) + bottleneck

        max_flow += bottleneck
    
    return max_flow, rezidual

def find_bottlenecks(graph, rezidual, start):
    visited = set([start])
    queue = [start]

    while queue:
        current = queue.pop(0)
        for node, cap in rezidual[current].items():
            if node not in visited and cap > 0:
                visited.add(node)
                queue.append(node)

    bottlenecks = []
    for u in visited:
        for v, c in graph[u].items():
            if v not in visited and c > 0 and u != start:
                bottlenecks.append((u, v, c))

    return bottlenecks

np.random.seed(42)
n_samples = 500

wind_speed = np.random.uniform(0, 28, n_samples)
temperature = np.random.uniform(-10, 40, n_samples)
hour = np.random.randint(0, 24, n_samples)

production_mw = np.array([eolian_power(speed, temp, eolian_capacity) for speed, temp in zip(wind_speed, temperature)])

x = np.column_stack((wind_speed, temperature, hour))
y = production_mw

x_train, x_test, y_train, y_test = train_test_split(x, y, test_size = 0.2, random_state = 42)

model_ml = RandomForestRegressor(n_estimators = 100, random_state = 42)
model_ml.fit(x_train, y_train)

scenarios = [
    {"name": "Light breeze",         "wind_speed": 5.0,  "temperature": 18, "hour": 14},
    {"name": "Optimal wind",         "wind_speed": 10.5, "temperature": 12, "hour": 18},
    {"name": "Very strong wind",     "wind_speed": 16.0, "temperature": 8,  "hour": 20},
    {"name": "Storm (shutdown)",    "wind_speed": 26.5, "temperature": 4,  "hour": 22},
]

START = 'SOURCE'
DESTINATION = 'Macin'

print(f"\n{'Scenario':<22} {'ML Predicted':>12} {f'Delivered {DESTINATION}':>18} {'Wasted Energy (Curtailment)':>30}")
print("-" * 85)

for s in scenarios:
    predicted_power = model_ml.predict([[s['wind_speed'], s['temperature'], s['hour']]])[0]

    grid_sim = copy.deepcopy(wind_grid)
    grid_sim['SOURCE']['Casimcea'] = predicted_power * 0.5
    grid_sim['SOURCE']['Harsova'] = predicted_power * 0.25
    grid_sim['SOURCE']['Constanta'] = predicted_power * 0.25

    delivered, rezidual = edmonds_karp(grid_sim, START, DESTINATION)
    loss = max(0, predicted_power - delivered)

    print(f"{s['name']:<22} {predicted_power:>9.0f} MW {delivered:>15.0f} MW {loss:>27.0f} MW")


    if loss > 0:
        lines_to_upgrade = find_bottlenecks(grid_sim, rezidual, START)
        n = len(lines_to_upgrade)
        needed = loss / n if n > 0 else 0

        for u, v, c in lines_to_upgrade:
            extra = c + needed
            print(f"   -> Bottleneck (upgrade needed): {u} -> {v} (current capacity: {c} MW; capacity needed: {int(extra)})")


           
