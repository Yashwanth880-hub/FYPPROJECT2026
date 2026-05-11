# make_oop_mega_dataset_30k.py
import json
import random

OUT = "oop_mega_30k.jsonl"
SAMPLES = 30000

VARS = ["a", "b", "c", "x", "y", "z", "value", "n"]
WORDS = ["Person", "Car", "Student", "Account", "Point", "Box", "Item", "Node"]


def rand_var(): return random.choice(VARS)
def rand_val(): return random.choice(VARS + [str(random.randint(1, 50))])
def rand_name(): return random.choice(WORDS) + str(random.randint(1, 999))


# ---------------------------------------------------------
#  JAVA CLASS GENERATORS
# ---------------------------------------------------------

def make_simple_class():
    name = rand_name()
    field = rand_var()
    return f"""
class {name} {{
    int {field};

    {name}(int {field}) {{
        this.{field} = {field};
    }}

    void show() {{
        System.out.println(this.{field});
    }}
}}
""".strip()


def make_two_field_class():
    name = rand_name()
    x, y = rand_var(), rand_var()
    return f"""
class {name} {{
    int {x};
    int {y};

    {name}(int {x}, int {y}) {{
        this.{x} = {x};
        this.{y} = {y};
    }}

    int sum() {{
        return this.{x} + this.{y};
    }}
}}
""".strip()


def make_getter_setter_class():
    name = rand_name()
    v = rand_var()
    return f"""
class {name} {{
    int {v};

    void set{v}(int {v}) {{
        this.{v} = {v};
    }}

    int get{v}() {{
        return this.{v};
    }}
}}
""".strip()


def make_method_call_class():
    name = rand_name()
    return f"""
class {name} {{
    void greet() {{
        System.out.println("Hello");
    }}

    void callTwice() {{
        greet();
        greet();
    }}
}}
""".strip()


def make_object_usage():
    cname = rand_name()
    obj = cname.lower()
    v = rand_val()
    return f"""
class {cname} {{
    int value;

    {cname}(int value) {{
        this.value = value;
    }}

    void show() {{
        System.out.println(this.value);
    }}
}}

class Test {{
    public static void main(String[] args) {{
        {cname} {obj} = new {cname}({v});
        {obj}.show();
    }}
}}
""".strip()


def make_inheritance_class():
    parent = rand_name()
    child = rand_name()
    return f"""
class {parent} {{
    void baseMethod() {{
        System.out.println("Base");
    }}
}}

class {child} extends {parent} {{
    void childMethod() {{
        System.out.println("Child");
    }}
}}
""".strip()


# ---------------------------------------------------------
#  JAVA → PYTHON CLASS TRANSLATION (SAFE)
# ---------------------------------------------------------

def convert_java_to_python(java):
    java_lines = [l.strip() for l in java.split("\n") if l.strip()]

    classes = []
    current_class = None
    py = []

    for line in java_lines:
        # class start
        if line.startswith("class "):
            cname = line.split()[1]
            cname = cname.replace("{", "")  # clean
            current_class = {"name": cname, "fields": [], "methods": []}
            classes.append(current_class)
            continue

        # field
        if line.startswith("int ") and ";" in line and "=" not in line:
            field = line.replace("int", "").replace(";", "").strip()
            current_class["fields"].append(field)
            continue

        # constructor
        if "(" in line and ")" in line and line.endswith("{") and not line.startswith("void"):
            cname = current_class["name"]
            if line.startswith(cname):
                params = line[line.find("(")+1:line.find(")")]
                params = [p.split()[-1] for p in params.split(",") if p.strip()]
                current_class["constructor"] = params
                continue

        # method
        if line.startswith("void ") or line.startswith("int "):
            if "(" in line and ")" in line and line.endswith("{"):
                parts = line.replace("{", "").split()
                ret = parts[0]
                mname = parts[1][:parts[1].find("(")]
                current_class["methods"].append({"name": mname, "return": ret, "body": []})
                continue

        # inside method body
        if current_class and current_class["methods"]:
            m = current_class["methods"][-1]
            if line == "}":
                continue

            # print
            if "System.out.println" in line:
                arg = line.replace("System.out.println", "").strip("();")
                m["body"].append(f"print({arg})")
                continue

            # return
            if line.startswith("return"):
                val = line.replace("return", "").replace(";", "").strip()
                m["body"].append(f"return {val}")
                continue

            # method call
            if line.endswith(");"):
                call = line.replace(";", "")
                call = call.replace("()", "()")
                if "." in call:
                    m["body"].append(call.replace("this.", "self."))
                continue

    # ---------------------------------------------------
    # Build Python Code
    # ---------------------------------------------------
    py_code = ""

    for cls in classes:
        py_code += f"class {cls['name']}:\n"

        # constructor
        params = cls.get("constructor", [])
        if params:
            py_code += f"    def __init__(self, {', '.join(params)}):\n"
            for p in params:
                py_code += f"        self.{p} = {p}\n"
        else:
            py_code += "    def __init__(self):\n        pass\n"

        # methods
        for m in cls["methods"]:
            py_code += f"\n    def {m['name']}(self):\n"
            if not m["body"]:
                py_code += "        pass\n"
            else:
                for b in m["body"]:
                    py_code += f"        {b}\n"

        py_code += "\n"

    return py_code.strip()


# ---------------------------------------------------------
#  GENERATE
# ---------------------------------------------------------

with open(OUT, "w") as f:
    for _ in range(SAMPLES):

        choice = random.randint(1, 6)

        if choice == 1:
            java = make_simple_class()
        elif choice == 2:
            java = make_two_field_class()
        elif choice == 3:
            java = make_getter_setter_class()
        elif choice == 4:
            java = make_method_call_class()
        elif choice == 5:
            java = make_object_usage()
        else:
            java = make_inheritance_class()

        py = convert_java_to_python(java)

        item = {
            "source": "translate java to python: " + java,
            "target": py
        }
        f.write(json.dumps(item) + "\n")

print(f"Generated {SAMPLES} class/object samples → {OUT}")
