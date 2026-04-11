import configparser
from datetime import datetime
import os

from projectFiles.commands.status import branch_get_active
from projectFiles.objects.objectDeclaration import GitCommit, GitTree
from projectFiles.objects.objectManipulation import GitTreeLeaf, object_find, object_write
from projectFiles.staging_area.index_file import GitIndexEntry, index_read
from projectFiles.utilityFunctions import repo_file, repo_find
#


# Before we can create commits we need to read the git's config to get the name of the user, which will be the author and committer
def gitconfig_read():
    xdg_config_home = os.environ["XDG_CONFIG_HOME"] if "XDG_CONFIG_HOME" in os.environ else "~/.config"
    configfiles = [
        os.path.expanduser(os.path.join(xdg_config_home, "git/config")),
        os.path.expanduser("~/.gitconfig")
    ]

    config = configparser.ConfigParser()
    config.read(configfiles)
    return config
# Grab the user name and email from the config, and format it as "Name <email>"
def gitconfig_user_get(config):
    if "user" in config:
        if "name" in config["user"] and "email" in config["user"]:
            return f"{config['user']['name']} <{config['user']['email']}>"
    return None

"""
    We first need to build a tree from the index. This isn’t hard, but notice that while the index is flat (it stores full paths for the whole worktree), 
    a tree is a recursive structure: it lists files, or other trees. To “unflatten” the index into a tree, we’re going to:

    - Build a dictionary (hashmap) of directories. Keys are full paths from worktree root (like assets/sprites/monsters/), 
    values are list of GitIndexEntry — files in the directory. At this point, our dictionary only contains files: directories are only its keys.
    - Traverse this list, going bottom-up, that is, from the deepest directories up to root 
    (depth doesn’t really matter: we just want to see each directory before its parent. To do that, we just sort them by full path length, from longest to shortest — parents are obviously always shorter). 
    As an example, imagine we start at assets/sprites/monsters/
    - At each directory, we build a tree with its contents, say cacodemon.png, imp.png and baron-of-hell.png.
    - We write the new tree to the repository.
    - We then add this tree to this directory’s parent. Meaning that at this point, 
    assets/sprites/ now contains our new tree object’s SHA-1 id under the name monsters.
    - And we iterate over the next directory, let’s say assets/sprites/keys where we find red.png, blue.png and yellow.png, 
    create a tree, store the tree, add the tree’s SHA-1 under the name keys under assets/sprites/, and so on.
"""

"""
    EXAMPLE:
    contents["assets/sprites/monsters"] =
    [ cacodemon.png : GitIndexEntry
    , imp.png : GitIndexEntry
    , baron-of-hell.png : GitIndexEntry ]
    contents["assets/sprites/keys"] =
    [ red.png : GitIndexEntry
    , blue.png : GitIndexEntry
    , yellow.png : GitIndexEntry ]
    contents["assets/sprites/"] =
    [ hero.png : GitIndexEntry ]
    contents["assets/"] = [] # No files in here
    contents[""] = # Root!
    [ README: GitIndexEntry ]
    
    Let's say that assets/sprites/monsters to 426f894781bc3c38f1d26f8fd2c7f38ab8d21763
    
    contents["assets/sprites/"] =
    [ hero.png : GitIndexEntry
    , monsters : Tree 426f894781bc3c38f1d26f8fd2c7f38ab8d21763 ] <- look here
    contents["assets/"] = [] # empty
    contents[""] = # Root!
    [ README: GitIndexEntry ]

"""


def tree_from_index(repo, index):
    contents = dict()
    contents[""] = list()

    # Enumerate entries, and turn them into a dictionary where keys
    # are directories, and values are lists of directory contents.
    for entry in index.entries:
        dirname = os.path.dirname(entry.name)

        # We create all dictonary entries up to root ("").  We need
        # them *all*, because even if a directory holds no files it
        # will contain at least a tree.
        key = dirname
        while key != "":
            if not key in contents:
                contents[key] = list()
            key = os.path.dirname(key)

        # For now, simply store the entry in the list.
        contents[dirname].append(entry)

    # Get keys (= directories) and sort them by length, descending.
    # This means that we'll always encounter a given path before its
    # parent, which is all we need, since for each directory D we'll
    # need to modify its parent P to add D's tree.
    sorted_paths = sorted(contents.keys(), key=len, reverse=True)

    # This variable will store the current tree's SHA-1.  After we're
    # done iterating over our dict, it will contain the hash for the
    # root tree.
    sha = None

    # We go through the sorted list of paths (dict keys)
    for path in sorted_paths:
        # Prepare a new, empty tree object
        tree = GitTree()

        # Add each entry to our new tree, in turn
        for entry in contents[path]:
            # An entry can be a normal GitIndexEntry read from the
            # index, or a tree we've created.
            if isinstance(entry, GitIndexEntry): # Regular entry (a file)

                # We transcode the mode: the entry stores it as integers,
                # we need an octal ASCII representation for the tree.
                leaf_mode = f"{entry.mode_type:02o}{entry.mode_perms:04o}".encode("ascii")
                leaf = GitTreeLeaf(mode = leaf_mode, path=os.path.basename(entry.name), sha=entry.sha)
            else: # Tree.  We've stored it as a pair: (basename, SHA)
                leaf = GitTreeLeaf(mode = b"040000", path=entry[0], sha=entry[1])

            tree.items.append(leaf)

        # Write the new tree object to the store.
        sha = object_write(tree, repo)

        # Add the new tree hash to the current dictionary's parent, as
        # a pair (basename, SHA)
        parent = os.path.dirname(path)
        base = os.path.basename(path) # The name without the path, eg main.go for src/main.go
        contents[parent].append((base, sha))

    return sha


# Create the actuall commit
def commit_create(repo, tree, parent, author, timestamp, message):
# Note: for the timestamp argument, you must provide a datetime object.
    commit = GitCommit() # Create the new commit object.
    commit.kvlm[b"tree"] = tree.encode("ascii")
    if parent:
        commit.kvlm[b"parent"] = parent.encode("ascii")

    # Trim message and add a trailing \n
    message = message.strip() + "\n"
    # Format timezone
    offset = int(timestamp.astimezone().utcoffset().total_seconds())
    hours = offset // 3600
    minutes = (offset % 3600) // 60
    tz = "{}{:02}{:02}".format("+" if offset > 0 else "-", hours, minutes)

    author = author + " " + str(int(timestamp.timestamp())) + " " + tz

    commit.kvlm[b"author"] = author.encode("utf8")
    commit.kvlm[b"committer"] = author.encode("utf8")
    commit.kvlm[None] = message.encode("utf8")

    return object_write(commit, repo)


def cmd_commit(args):
    repo = repo_find()
    index = index_read(repo)
    # Create trees, grab back SHA for the root tree.
    tree = tree_from_index(repo, index)

    # Create the commit object itself
    commit = commit_create(repo,
                           tree,
                           object_find(repo, "HEAD"),
                           gitconfig_user_get(gitconfig_read()),
                           datetime.now(),
                           args.message)

    # Update HEAD so our commit is now the tip of the active branch.
    active_branch = branch_get_active(repo)
    if active_branch: # If we're on a branch, we update refs/heads/BRANCH
        with open(repo_file(repo, os.path.join("refs/heads", active_branch)), "w") as fd:
            fd.write(commit + "\n")
    else: # Otherwise, we update HEAD itself.
        with open(repo_file(repo, "HEAD"), "w") as fd:
            fd.write("\n")