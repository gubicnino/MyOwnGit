import configparser
import os
from projectFiles.utilityFunctions import repo_file, repo_dir
# Basic approach of worktree/.git so the GitRepository object will hold two paths the worktree and gitdir

class GitRepository (object):
    # A git repository
    worktree = None
    gitdir = None
    conf = None

    # Force argument disables all checks
    def __init__ (self, path, force=False):
        self.worktree = path
        self.gitdir = os.path.join(path, ".git")

        if not (force or os.path.isdir(self.gitdir)):
            raise Exception(f"Not a Git repository {path}")
        
        # Read config file in .git/config
        self.conf = configparser.ConfigParser()
        cf = repo_file(self, "config")


        if cf and os.path.exists(cf):
            self.conf.read([cf])
        elif not force:
            raise Exception("Configuration file missing")
        

        if not force:
            vers = int(self.conf.get("core", "repositoryformatversion"))
            if vers != 0:
                raise Exception(f"Unsupported repositoryformatversion: {vers}")
  


"""
- Start with a directory or create it if it doesn't exist
- Create the git directory inside (.git)
- The git directory contains: 
    .git/objects/ : the object store
    .git/refs/ the reference store. It contains two subdirectories, heads and tags.
    .git/HEAD, a reference to the current HEAD 
    .git/config, the repository’s configuration file.
    .git/description, holds a free-form description of this repository’s contents, for humans, and is rarely used.
"""
def repo_create(path):
    # Create a new repository at path.

    repo = GitRepository(path, True)

    # First, we make sure the path either doesn't exist or is an
    # empty dir.

    if os.path.exists(repo.worktree):
        if not os.path.isdir(repo.worktree):
            raise Exception (f"{path} is not a directory!")
        if os.path.exists(repo.gitdir) and os.listdir(repo.gitdir):
            raise Exception (f"{path} is not empty!")
    else:
        os.makedirs(repo.worktree)

    assert repo_dir(repo, "branches", mkdir=True)
    assert repo_dir(repo, "objects", mkdir=True)
    assert repo_dir(repo, "refs", "tags", mkdir=True)
    assert repo_dir(repo, "refs", "heads", mkdir=True)

    # .git/description
    with open(repo_file(repo, "description"), "w") as f:
        f.write("Unnamed repository; edit this file 'description' to name the repository.\n")

    # .git/HEAD
    with open(repo_file(repo, "HEAD"), "w") as f:
        f.write("ref: refs/heads/master\n")

    with open(repo_file(repo, "config"), "w") as f:
        config = repo_default_config()
        config.write(f)

    return repo


"""
Creating the default config file with one section ([core]) and three fields:
    - repositoryformatversion = 0: the version of the gitdir format. 0 means the initial format, 1 the same with extensions. If > 1, git will panic; wyag will only accept 0.
    - filemode = false: disable tracking of file modes (permissions) changes in the work tree.
    - bare = false: indicates that this repository has a worktree. Git supports an optional worktree key which indicates the location of the worktree, if not ..; wyag doesn’t.
"""
def repo_default_config():
    ret = configparser.ConfigParser()

    ret.add_section("core")
    ret.set("core", "repositoryformatversion", "0")
    ret.set("core", "filemode", "false")
    ret.set("core", "bare", "false")

    return ret