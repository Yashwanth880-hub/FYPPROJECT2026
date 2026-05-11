import random

COUNT = 300

def gen_while(i):
    return f"""
class W{i} {{
    public static void main(String[] args) {{
        int x = {random.randint(1,5)};
        while (x <= {random.randint(5,10)}) {{
            System.out.println(x);
            x++;
        }}
    }}
}}
"""

def gen_nested(i):
    return f"""
class N{i} {{
    public static void main(String[] args) {{
        int i1 = 1;
        while (i1 <= 3) {{
            int j = 1;
            while (j <= 2) {{
                System.out.println(j);
                j++;
            }}
            i1++;
        }}
    }}
}}
"""

def gen_if(i):
    return f"""
class I{i} {{
    public static void main(String[] args) {{
        int a = {random.randint(1,20)};
        if (a > 10) {{
            System.out.println(1);
        }} else {{
            System.out.println(2);
        }}
    }}
}}
"""

def gen_elif(i):
    return f"""
class E{i} {{
    public static void main(String[] args) {{
        int a = {random.randint(1,100)};
        if (a > 70) {{
            System.out.println(1);
        }} else if (a > 40) {{
            System.out.println(2);
        }} else {{
            System.out.println(3);
        }}
    }}
}}
"""

def gen_array(i):
    return f"""
class A{i} {{
    public static void main(String[] args) {{
        int arr[] = {{1,2,3,4}};
        System.out.println(arr[0]);
    }}
}}
"""

def gen_function(i):
    return f"""
class F{i} {{
    static int add(int a, int b) {{
        return a + b;
    }}
    public static void main(String[] args) {{
        System.out.println(add(2,3));
    }}
}}
"""

def gen_mixed(i):
    return f"""
class M{i} {{
    public static void main(String[] args) {{
        int i1 = 1;
        int sum = 0;
        while (i1 <= 5) {{
            if (i1 % 2 == 0) {{
                sum = sum + i1;
            }}
            i1++;
        }}
        System.out.println(sum);
    }}
}}
"""

with open("dataset_300.txt", "w") as f:
    for i in range(COUNT): f.write(gen_while(i))
    for i in range(COUNT): f.write(gen_nested(i))
    for i in range(COUNT): f.write(gen_if(i))
    for i in range(COUNT): f.write(gen_elif(i))
    for i in range(COUNT): f.write(gen_array(i))
    for i in range(COUNT): f.write(gen_function(i))
    for i in range(COUNT): f.write(gen_mixed(i))

print("Dataset created: dataset_300.txt")
