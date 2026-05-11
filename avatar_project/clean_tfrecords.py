import struct
import example_pb2

def read_tfrecord(path):
    with open(path, "rb") as f:
        while True:
            length_bytes = f.read(8)
            if not length_bytes:
                break
            (length,) = struct.unpack("<Q", length_bytes)
            f.read(4)  # skip CRC
            record = f.read(length)
            f.read(4)
            yield record

def extract_code_list(tfrecord_path):
    codes = []
    for rec_bytes in read_tfrecord(tfrecord_path):
        ex = example_pb2.Example()
        try:
            ex.ParseFromString(rec_bytes)
        except:
            continue

        try:
            code = ex.features.feature["code"].bytes_list.value[0].decode("utf-8").strip()
        except:
            continue

        if code:
            codes.append(code)
    return codes

def process(java_file, python_file, out_java, out_python):
    print(f"\nProcessing pair:\n  {java_file}\n  {python_file}")

    java_codes = extract_code_list(java_file)
    python_codes = extract_code_list(python_file)

    min_len = min(len(java_codes), len(python_codes))
    java_codes = java_codes[:min_len]
    python_codes = python_codes[:min_len]

    with open(out_java, "w", encoding="utf-8") as jf:
        jf.write("\n".join(java_codes))
    with open(out_python, "w", encoding="utf-8") as pf:
        pf.write("\n".join(python_codes))

    print(f"Saved {min_len} aligned pairs → {out_java}, {out_python}")

process("java_programs_train.tfrecord", "python_programs_train.tfrecord",
        "java_train_clean.txt", "python_train_clean.txt")

process("java_programs_valid.tfrecord", "python_programs_valid.tfrecord",
        "java_valid_clean.txt", "python_valid_clean.txt")

process("java_programs_test.tfrecord", "python_programs_test.tfrecord",
        "java_test_clean.txt", "python_test_clean.txt")
