# make_arrays_collections_mega_dataset_30k.py
import json
import random

OUT = "arrays_collections_mega_30k.jsonl"
SAMPLES = 30000

VARS = ["a", "b", "c", "x", "y", "z", "nums", "arr"]
VALUES = ["1", "2", "3", "4", "5", "10", "20"]
STRINGS = ['"hi"', '"ok"', '"done"']


def rand_var(): return random.choice(VARS)
def rand_val(): return random.choice(VALUES)
def rand_string(): return random.choice(STRINGS)


# ------------------------------------
# JAVA → PYTHON HELPERS
# ------------------------------------

def convert_array_declaration(java):
    # Example: int[] arr = {1,2,3};
    inside = java[java.find("{")+1 : java.find("}")]
    vals = inside.split(",")
    vals = [v.strip() for v in vals]
    var = java.split()[1]  # arr
    var = var.replace("[]", "")
    return f"{var} = [{', '.join(vals)}]"


def convert_array_loop(java):
    # Example: for (int i = 0; i < arr.length; i++)
    line = java[java.find("(")+1 : java.find(")")]
    parts = [p.strip() for p in line.split(";")]

    init = parts[0]        # int i = 0
    cond = parts[1]        # i < arr.length
    step = parts[2]        # i++

    var = init.split("=")[0].split()[-1]
    start = init.split("=")[1]
    end = cond.split("<")[1].replace(".length", "").strip()

    return f"for {var} in range({start}, len({end})):"


def convert_enhanced_for(java):
    # Example: for (int x : arr)
    inside = java[java.find("(")+1 : java.find(")")]
    var = inside.split()[1]
    arr = inside.split(":")[1].strip()
    return f"for {var} in {arr}:"


def convert_arraylist(java):
    # Example: ArrayList<Integer> list = new ArrayList<>();
    parts = java.split()
    name = parts[1]
    return f"{name} = []"


def convert_hashmap(java):
    # Example: HashMap<String,Integer> map = new HashMap<>();
    parts = java.split()
    name = parts[1]
    return f"{name} = {{}}"


def convert_put(java):
    # Example: map.put("hi", 10);
    inside = java[java.find("(")+1 : java.find(")")]
    k, v = inside.split(",")
    return f"{java.split('.')[0]}[{k.strip()}] = {v.strip()}"


def convert_get(java):
    # Example: map.get(x)
    inside = java[java.find("(")+1 : java.find(")")]
    map_name = java.split(".")[0]
    return f"{map_name}[{inside.strip()}]"


# ------------------------------------
# SAMPLE GENERATORS
# ------------------------------------

def sample_array_declaration():
    var = rand_var()
    vals = ",".join([rand_val() for _ in range(random.randint(2, 5))])
    java = f"int[] {var} = {{{vals}}};"
    py = convert_array_declaration(java)
    return java, py


def sample_array_loop():
    arr = rand_var()
    java = f"for (int i = 0; i < {arr}.length; i++) {{ System.out.println(i); }}"
    py = f"for i in range(0, len({arr})):\n    print(i)"
    return java, py


def sample_array_sum():
    arr = rand_var()
    java = f"int sum = 0; for (int i = 0; i < {arr}.length; i++) sum += {arr}[i];"
    py = f"sum = 0\nfor i in range(0, len({arr})):\n    sum += {arr}[i]"
    return java, py


def sample_enhanced_for():
    arr = rand_var()
    java = f"for (int x : {arr}) {{ System.out.println(x); }}"
    py = f"for x in {arr}:\n    print(x)"
    return java, py


def sample_arraylist_add():
    name = rand_var()
    val = rand_val()
    java = f"ArrayList<Integer> {name} = new ArrayList<>(); {name}.add({val});"
    py = f"{name} = []\n{name}.append({val})"
    return java, py


def sample_arraylist_remove():
    name = rand_var()
    java = f"ArrayList<Integer> {name} = new ArrayList<>(); {name}.remove(0);"
    py = f"{name} = []\n{name}.pop(0)"
    return java, py


def sample_hashmap_put():
    m = rand_var()
    k = rand_string()
    v = rand_val()
    java = f"HashMap<String,Integer> {m} = new HashMap<>(); {m}.put({k}, {v});"
    py = f"{m} = {{}}\n{m}[{k}] = {v}"
    return java, py


def sample_hashmap_get():
    m = rand_var()
    key = rand_string()
    java = f"{m}.get({key});"
    py = f"{m}[{key}]"
    return java, py


# ------------------------------------
# GENERATE DATASET
# ------------------------------------

generators = [
    sample_array_declaration,
    sample_array_loop,
    sample_array_sum,
    sample_enhanced_for,
    sample_arraylist_add,
    sample_arraylist_remove,
    sample_hashmap_put,
    sample_hashmap_get,
]

with open(OUT, "w") as f:
    for _ in range(SAMPLES):
        java, py = random.choice(generators)()
        item = {
            "source": "translate java to python: " + java,
            "target": py
        }
        f.write(json.dumps(item) + "\n")

print(f"Generated {SAMPLES} arrays/collections samples → {OUT}")
