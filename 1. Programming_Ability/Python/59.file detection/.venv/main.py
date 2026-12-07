# Python file detection 

import os

file_path = r"C:\Users\liwei\OneDrive\桌面\Coding\C\Engineering_Technical_Skills\1. Programming_Ability\Python\59.file detection\.venv\test"

if os.path.exists(file_path):
    print(f"The location '{file_path}' exists")

    if os.path.isfile(file_path):
        print("That is a file")
    elif os.path.isdir(file_path):
        print("That is a directory")
else:
    print("The location doesn't exist")

