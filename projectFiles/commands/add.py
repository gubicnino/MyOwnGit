"""Staging a file is a three-steps operation:

We begin by removing the existing index entry, if there’s one, without removing the file itself (this is why the rm function we just wrote has those optional arguments).
We then hash the file into a glob object,
create its entry,
And of course, finally write the modified index back."""



import os
from projectFiles.commands.rm import rm
from projectFiles.objects.objectManipulation import object_hash
from projectFiles.staging_area.index_file import GitIndexEntry, index_read, index_write, index_write
from projectFiles.utilityFunctions import repo_find

def cmd_add(args):
    repo = repo_find()
    add(repo, args.path)

def find_clean_paths(paths, worktree):
    clean_paths = set()
    for path in paths:
        for (root,dirs,files) in os.walk(path, topdown=True):
            if ".git" in dirs:
                dirs.remove(".git")
            for file in files:                
                abspath = os.path.abspath(os.path.join(root,file))
                if not (abspath.startswith(worktree) and os.path.isfile(abspath)):
                    raise Exception(f"Not a file, or outside the worktree: {paths}")
                relpath = os.path.relpath(abspath, worktree)
                clean_paths.add((abspath,  relpath))
    return clean_paths

def add(repo, paths, delete=True, skip_missing=False):

    # First remove all paths from the index, if they exist.
    rm (repo, paths, delete=False, skip_missing=True)

    worktree = repo.worktree + os.sep

    # Convert the paths to pairs: (absolute, relative_to_worktree).
    # Also delete them from the index if they're present.
    clean_paths = find_clean_paths(paths, worktree)

    # Find and read the index.  It was modified by rm.  (This isn't
    # optimal, good enough for wyag!)
    #
    # @FIXME, though: we could just move the index through
    # commands instead of reading and writing it over again.
    index = index_read(repo)

    for (abspath, relpath) in clean_paths:
        with open(abspath, "rb") as fd:
            sha = object_hash(fd, b"blob", repo)

            stat = os.stat(abspath)

            ctime_s = int(stat.st_ctime)
            ctime_ns = stat.st_ctime_ns % 10**9
            mtime_s = int(stat.st_mtime)
            mtime_ns = stat.st_mtime_ns % 10**9

            entry = GitIndexEntry(ctime=(ctime_s, ctime_ns), mtime=(mtime_s, mtime_ns), dev=stat.st_dev, ino=stat.st_ino,
                                  mode_type=0b1000, mode_perms=0o644, uid=stat.st_uid, gid=stat.st_gid,
                                  fsize=stat.st_size, sha=sha, flag_assume_valid=False,
                                  flag_stage=False, name=relpath)
            index.entries.append(entry)
            print(f"added: {relpath}")

    # Write the index back
    index_write(repo, index)