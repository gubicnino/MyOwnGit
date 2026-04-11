from projectFiles.objects.objectManipulation import object_find
from projectFiles.utilityFunctions import repo_find


def cmd_rev_parse(args):
    if args.type:
        fmt = args.type.encode()
    else:
        fmt = None

    repo = repo_find()

    print (object_find(repo, args.name, fmt, follow=True))