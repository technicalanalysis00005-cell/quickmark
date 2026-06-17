# quickmark

A fast CLI tool to bookmark directories and quickly navigate to them. Stop typing long paths — save them once, jump there instantly.

## Features

- **Bookmark any directory** with a short alias
- **Jump to bookmarks** by name
- **List all bookmarks** with full paths
- **Remove bookmarks** you no longer need
- **Fuzzy search** through your bookmarks
- **Import/export** bookmark collections
- Bookmarks stored in `~/.quickmark/bookmarks.json`

## Installation

```bash
# Clone and install
git clone https://github.com/technicalanalysis00005-cell/quickmark.git
cd quickmark
chmod +x quickmark
sudo ln -s "$(pwd)/quickmark" /usr/local/bin/quickmark

# Or just add to PATH
export PATH="$PATH:$(pwd)"
```

## Usage

```bash
# Save current directory as a bookmark
quickmark save myproject

# Save any directory
quickmark save docs /usr/share/doc

# Jump to a bookmark (use with cd)
cd $(quickmark go myproject)
# Or use the shell function (add to .bashrc):
# q() { cd "$(quickmark go "$1")"; }

# List all bookmarks
quickmark list

# Remove a bookmark
quickmark remove myproject

# Search bookmarks
quickmark search project

# Export bookmarks
quickmark export ~/my-bookmarks.json

# Import bookmarks
quickmark import ~/my-bookmarks.json

# Show bookmark path
quickmark show myproject
```

## Shell Integration

Add this to your `~/.bashrc` or `~/.zshrc` for instant navigation:

```bash
# Quick bookmark save
qm() { quickmark save "${1:-$(basename "$PWD")}"; }

# Quick jump
q() { cd "$(quickmark go "$1")"; }

# Quick list
qml() { quickmark list; }
```

Then use:
```bash
qm              # bookmark current dir with its folder name
qm work         # bookmark current dir as "work"
q work          # jump to the "work" bookmark
qml             # list all bookmarks
```

## How It Works

quickmark stores bookmarks as a simple JSON file at `~/.quickmark/bookmarks.json`. Each entry maps an alias to an absolute path. The tool validates that paths exist before saving or jumping.

## License

MIT
