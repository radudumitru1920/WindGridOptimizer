power_grid = {
    'CNE_Cernavoda': {'Medgidia': 400, 'Constanta': 550, 'Rasova': 250, 'Harsova': 350},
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

START = 'CNE_Cernavoda'
DESTINATION = 'Tulcea'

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
    
    return max_flow

max_flow = edmonds_karp(power_grid, START, DESTINATION)
print(max_flow)    
           
