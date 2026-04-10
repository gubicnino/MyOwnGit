import os

# Utility functions for computing paths adn creating missing directory structures


# the * before path makes the function except more arguments for path
def repo_path(repo, *path):
    # Compute path under repo's gitdir.
    return os.path.join(repo.gitdir, *path)

def repo_file(repo, *path, mkdir=False):
    """Same as repo_path, but create dirname(*path) if absent.  For
example, repo_file(r, \"refs\", \"remotes\", \"origin\", \"HEAD\") will create
.git/refs/remotes/origin."""

    if repo_dir(repo, *path[:-1], mkdir=mkdir):
        return repo_path(repo, *path)


def repo_dir(repo, *path, mkdir=False):
    # Same as repo_path, but mkdir *path if absent if mkdir.

    path = repo_path(repo, *path)

    if os.path.exists(path):
        if (os.path.isdir(path)):
            return path
        else:
            raise Exception(f"Not a directory {path}")

    if mkdir:
        os.makedirs(path)
        return path
    else:
        return None


# Finding the root of the repository, given a path inside it. This is used by all commands to find the repository they operate on, and to fail if not run inside a repository. The function will return a GitRepository object or raise an exception if no git directory is found.
def repo_find(path=".", required=True):
    path = os.path.realpath(path)

    from projectFiles.repository import GitRepository

    if os.path.isdir(os.path.join(path, ".git")):
        return GitRepository(path)

    # If we haven't returned, recurse in parent, if we're not at the root already.
    parent = os.path.realpath(os.path.join(path, ".."))

    if parent == path:
        # Bottom case
        # os.path.join("/", "..") == "/":
        # If parent==path, then path is root.
        if required:
            raise Exception("No git directory.")
        else:
            return None

    # Recursive case
    return repo_find(parent, required)


