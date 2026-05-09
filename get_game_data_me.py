import os
import json
import shutil
from subprocess import PIPE, run
import sys

GAME_DIR_PATTERN= "game"
GAME_CODE_EXTENSION= ".go"
GAME_COMPILE_COMMAND = ['go', 'build']

def find_all_game_paths(source_path):
    game_paths = []
    for root, dirs, files in os.walk(source_path):
        for directory in dirs:
            if GAME_DIR_PATTERN in directory.lower():
                path = os.path.join(source_path,directory)
                game_paths.append(path)
        break
    return game_paths

def get_name_from_paths(paths, to_strip):
    new_names =[]
    for path in paths:
        game_dir_name=os.path.basename(path)
        new_dir_name =game_dir_name.replace(to_strip, "")
        new_names.append(new_dir_name)
    return new_names

def copy_and_overwrite(source, dest):
    if os.path.exists(dest):
        shutil.rmtree(dest)
    shutil.copytree(source,dest)

def compile_game_code(path):
    code_file_name = None
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith(GAME_CODE_EXTENSION):
                code_file_name = file
                break

        break

    if code_file_name is None:
        return

    command = GAME_COMPILE_COMMAND + [code_file_name]
    run_command(command, path)


def run_command(command, path):
    cwd = os.getcwd()
    os.chdir(path)

    result = run(command, stdout=PIPE, stdin=PIPE, universal_newlines=True)
    print("compile result", result)

    os.chdir(cwd)

def json_metadata_file(path, game_dirs):
    data = {"gameNames":game_dirs, "NumberOfGames" : len(game_dirs)}
    with open(path, "w") as f:
        json.dump(data,f)


if __name__ =="__main__":

    if len(sys.argv) != 3:
        raise Exception("You must pass a source and target directory - only.")

    source = sys.argv[1]
    target = sys.argv[2]
    
    cwd= os.getcwd()

    source_path = os.path.join(cwd,source)
    target_path = os.path.join(cwd,target)

    if not os.path.exists(source_path):
        raise Exception("Source directory does not exist")
    if not os.path.exists(target_path):
        os.mkdir(target_path)
    
    game_paths = find_all_game_paths(source_path) 

    target_game_dirs = get_name_from_paths(game_paths, "_game")

    for src_path, dest in zip(game_paths, target_game_dirs):
        dest_path = os.path.join(target_path,dest)
        copy_and_overwrite(src_path, dest_path)
        compile_game_code(dest_path)
    
    json_path = os.path.join(target_path, "metadata.json")
    json_metadata_file(json_path, target_game_dirs)
    





    