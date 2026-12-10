import sys

lines = open(r"C:\Cassie\HighSchoolExam\rows_ac.txt", encoding="utf-8").read().splitlines()
target = None
counts = {}
for ln in lines:
    pid, y, text = ln.split("\t", 2)
    parts = text.split(" ", 1)
    if len(parts) != 2:
        continue
    name, rest = parts
    nums = rest.split()
    counts[len(nums)] = counts.get(len(nums), 0) + 1
    if "海湾" in name:
        target = (pid, name, [int(v) for v in nums])

print("length histogram:", counts)
if target:
    pid, name, nums = target
    print("page", pid, "n", len(nums), "sum", sum(nums))
    print("idx60-66:", nums[60:67])
    with open(r"C:\Cassie\HighSchoolExam\cell.txt", "w", encoding="utf-8") as f:
        f.write(name + "\n")
        f.write("sum=%d\n" % sum(nums))
        for i, v in enumerate(nums):
            f.write("%d\t%d\n" % (i, v))
