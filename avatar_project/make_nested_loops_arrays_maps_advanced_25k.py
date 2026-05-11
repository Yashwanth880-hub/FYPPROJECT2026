# make_nested_loops_arrays_maps_advanced_25k.py
import json, random

OUT = "nested_loops_arrays_maps_25k.jsonl"
SAMPLES = 25000

V = ["a","b","c","x","y","z"]

def nested_arrays():
    var = random.choice(V)
    java = f"""
int[][] {var} = {{ {{1,2}}, {{3,4}} }};
for (int i = 0; i < {var}.length; i++) {{
    for (int j = 0; j < {var}[i].length; j++) {{
        System.out.println({var}[i][j]);
    }}
}}
"""
    py = f"""
{var} = [[1,2],[3,4]]
for i in range(len({var})):
    for j in range(len({var}[i])):
        print({var}[i][j])
"""
    return java, py

def nested_map_list():
    m = random.choice(V)
    java = f"""
HashMap<String,int[]> {m} = new HashMap<>();
{m}.put("A", new int[]{{1,2,3}});
{m}.put("B", new int[]{{4,5}});
for (String k : {m}.keySet()) {{
    int[] arr = {m}.get(k);
    for (int x = 0; x < arr.length; x++) {{
        System.out.println(arr[x]);
    }}
}}
"""
    py = f"""
{m} = {{
    "A": [1,2,3],
    "B": [4,5]
}}
for k in {m}.keys():
    arr = {m}[k]
    for x in range(len(arr)):
        print(arr[x])
"""
    return java, py

G = [nested_arrays, nested_map_list]

with open(OUT,"w") as f:
    for _ in range(SAMPLES):
        java, py = random.choice(G)()
        f.write(json.dumps({
            "source":"translate java to python: "+java,
            "target":py
        })+"\n")

print(f"Generated {SAMPLES} nested loops + arrays + maps samples → {OUT}")
