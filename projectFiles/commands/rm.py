import os

from projectFiles.staging_area.index_file import index_read, index_write
from projectFiles.utilityFunctions import repo_find


def cmd_rm(args):
    repo = repo_find()
    rm(repo, args.path)
    
def rm(repo, paths, delete=True, skip_missing=True):
    # Find and read the index
    index = index_read(repo)

    worktree = repo.worktree + os.sep

    # Make paths absolute
    abspaths = set()
    for path in paths:
        for (root,dirs,files) in os.walk(path, topdown=True):
            if ".git" in dirs:
                dirs.remove(".git")
            for file in files:
                abspath = os.path.abspath(os.path.join(root,file))
                if not (abspath.startswith(worktree) and os.path.isfile(abspath)):
                    raise Exception(f"Not a file, or outside the worktree: {paths}")
                abspaths.add(abspath)

    # The list of entries to *keep*, which we will write back to the
    # index.
    kept_entries = list()
    # The list of removed paths, which we'll use after index update
    # to physically remove the actual paths from the filesystem.
    remove = list()

    # Now iterate over the list of entries, and remove those whose
    # paths we find in abspaths.  Preserve the others in kept_entries.
    for e in index.entries:
        full_path = os.path.join(repo.worktree, e.name)

        if full_path in abspaths:
            remove.append(full_path)
            abspaths.remove(full_path)
        else:
            kept_entries.append(e) # Preserve entry

    # If abspaths is empty, it means some paths weren't in the index.
    if len(abspaths) > 0 and not skip_missing:
        raise Exception(f"Cannot remove paths not in the index: {abspaths}")

    # Physically delete paths from filesystem.
    if delete:
        for path in remove:
            os.unlink(path)

    # Update the list of entries in the index, and write it back.
    index.entries = kept_entries
    index_write(repo, index)