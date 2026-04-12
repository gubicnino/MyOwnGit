# wyag - A Git Implementation in Python

A very simplified version of Git core commands written in Python, based on the [wyag guide](https://wyag.thb.lt/).

## Supported Commands

- **add** - Stage files for commit
- **cat-file** - Display object contents
- **check-ignore** - Check if paths are ignored
- **checkout** - Switch branches or restore files
- **commit** - Record staged changes with a message
- **hash-object** - Compute object hash
- **init** - Initialize a new repository
- **log** - Display commit history as a graph
- **ls-files** - List files in the index
- **ls-tree** - List tree object contents
- **rev-parse** - Resolve references to commit hashes
- **rm** - Remove files from the index
- **show-ref** - Display all branch and tag references
- **status** - Show working tree status
- **tag** - Create, list, or delete tags

## Usage

```bash
wyag <command> [options]
```

For example:
```bash
wyag init             # Initialize a repository
wyag add test.txt     # Stage all files
wyag commit -m "msg"  # Commit staged changes
wyag log              # View commit history
```