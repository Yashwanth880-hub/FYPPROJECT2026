import struct
import example_pb2

def read_one_record(path):
    with open(path, "rb") as f:
        length_bytes = f.read(8)
        (length,) = struct.unpack("<Q", length_bytes)
        f.read(4)
        record = f.read(length)
        return record

record = read_one_record("java_programs_train.tfrecord")

ex = example_pb2.Example()
ex.ParseFromString(record)

print("\n=== FEATURE KEYS FOUND ===")
for key in ex.features.feature.keys():
    print(key)

print("\n=== RAW FEATURE VALUES ===")
for key, feat in ex.features.feature.items():
    try:
        val = feat.bytes_list.value[0]
        print(f"{key}: {val[:200]} ...")
    except:
        print(f"{key}: [non-bytes-list]")
