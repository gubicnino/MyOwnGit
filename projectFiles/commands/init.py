from projectFiles.repository import repo_create

def cmd_init(args):
    repo_create(args.path)