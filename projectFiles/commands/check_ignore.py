from projectFiles.staging_area.gitignore import check_ignore, gitignore_read
from projectFiles.utilityFunctions import repo_find


def cmd_check_ignore(args):
    repo = repo_find()
    rules = gitignore_read(repo)
    for path in args.path:
        if check_ignore(rules, path):
            print(path)
        
