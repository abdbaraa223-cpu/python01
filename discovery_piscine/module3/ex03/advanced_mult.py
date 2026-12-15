
table = 0

while table <= 10:
    i = 0
    line = ""

    while i <= 10:
        line = line + str(table * i) + " "
        i = i + 1

    print("Table of", table, ":", line)
    table = table + 1
