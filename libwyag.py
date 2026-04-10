import argparse
import sys
from projectFiles.objects.objectDeclaration import GitCommit, GitObject
from projectFiles.objects.objectManipulation import cmd_cat_file, object_write
# These only work on Unix-like systems, so we catch the exception if we're on Windows
try:
    import grp, pwd
except ModuleNotFoundError:
    pass

# Import from projectFiles package
from projectFiles.commands.log import cmd_log
from projectFiles.repository import GitRepository, repo_default_config, repo_create
from projectFiles.utilityFunctions import repo_path, repo_file, repo_dir, repo_find
from projectFiles.commands.init import cmd_init
from projectFiles.commands.ls_tree import cmd_ls_tree


# We’ll need to handle subcommands (as in git: init, commit, etc.) In argparse slang,
# these are called “subparsers”. At this point we only need to declare that our CLI will use some, 
# and that all invocation will actually require one — you don’t just call git, you call git COMMAND.
argparser = argparse.ArgumentParser(description="The stupidest content tracker")
argsubparsers = argparser.add_subparsers(title="Commands", dest="command")
argsubparsers.required = True

def main(argv=sys.argv[1:]):
    args = argparser.parse_args(argv)
    match args.command:
        case "add"          : cmd_add(args)
        case "cat-file"     : cmd_cat_file(args)
        case "check-ignore" : cmd_check_ignore(args)
        case "checkout"     : cmd_checkout(args)
        case "commit"       : cmd_commit(args)
        case "hash-object"  : cmd_hash_object(args)
        case "init"         : cmd_init(args)
        case "log"          : cmd_log(args)
        case "ls-files"     : cmd_ls_files(args)
        case "ls-tree"      : cmd_ls_tree(args)
        case "rev-parse"    : cmd_rev_parse(args)
        case "rm"           : cmd_rm(args)
        case "show-ref"     : cmd_show_ref(args)
        case "status"       : cmd_status(args)
        case "tag"          : cmd_tag(args)
        case _              : print("Bad command.")


# Init Command

# Subparser to handle the commands argument 
argsp = argsubparsers.add_parser("init", help="Initialize a new, empty repository.")
# In the case of init there is only one optional argument of path with default .
argsp.add_argument("path",
                   metavar="directory",
                   nargs="?",
                   default=".",
                   help="Where to create the repository.")


# cat-file Command


# structure wyag cat-file TYPE OBJECT
argsp = argsubparsers.add_parser("cat-file",
                                 help="Provide content of repository objects")

argsp.add_argument("type",
                   metavar="type",
                   choices=["blob", "commit", "tag", "tree"],
                   help="Specify the type")

argsp.add_argument("object",
                   metavar="object",
                   help="The object to display")


# hash-file Command

# Structure: wyag hash-object [-w] [-t TYPE] FILE
argsp = argsubparsers.add_parser(
    "hash-object",
    help="Compute object ID and optionally creates a blob from a file")

argsp.add_argument("-t",
                   metavar="type",
                   dest="type",
                   choices=["blob", "commit", "tag", "tree"],
                   default="blob",
                   help="Specify the type")

argsp.add_argument("-w",
                   dest="write",
                   action="store_true",
                   help="Actually write the object into the database")

argsp.add_argument("path",
                   help="Read object from <file>")



# log Command

argsp = argsubparsers.add_parser("log", help="Display history of a given commit.")
argsp.add_argument("commit",
                   default="HEAD",
                   nargs="?",
                   help="Commit to start at.")


# ls-tree Command
# git ls-tree [-r] TREE
argsp = argsubparsers.add_parser("ls-tree", help="Pretty-print a tree object.")
argsp.add_argument("-r",
                   dest="recursive",
                   action="store_true",
                   help="Recurse into sub-trees")

argsp.add_argument("tree",
                   help="A tree-ish object.")

# checkout Command

argsp = argsubparsers.add_parser("checkout", help="Checkout a commit inside of a directory.")

argsp.add_argument("commit",
                   help="The commit or tree to checkout.")

argsp.add_argument("path",
                   help="The EMPTY directory to checkout on.")