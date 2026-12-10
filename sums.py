import sys
from collections import defaultdict

lines = open(r"C:\Cassie\HighSchoolExam\rows_ac.txt", encoding="utf-8").read().splitlines()
data = []
for ln in lines:
    pid, y, text = ln.split("\t", 2)
    parts = text.split(" ", 1)
    if len(parts) != 2:
        continue
    name, rest = parts
    nums = rest.split()
    if len(nums) != 96:
        continue
    data.append((name, [int(v) for v in nums], pid))

print("valid rows", len(data), "of", len(lines))


def colsum(i):
    return sum(r[1][i] for r in data)


# print sums of first 10 columns and some others
for i in [0, 4, 10, 16, 33, 34, 61, 62, 63, 64]:
    print("col", i, "sum", colsum(i))

hai = [r for r in data if "海湾" in r[0]]
print("haiwan rows", len(hai))
for name, nums, pid in hai:
    print(name, "sum", sum(nums), "col62", nums[62], "col63", nums[63], "page", pid)
