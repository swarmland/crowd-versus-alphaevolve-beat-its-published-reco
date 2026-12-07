"""Select exact contact topologies for disks in the unit square."""

from lns_search import FRAME
from verify import check, read_circles

# The LNS entry point already adds the repository root to the module path.
from cp_disk_search import main


def frames(*_):
    return (FRAME,)


if __name__ == "__main__":
    main(__doc__, frames=frames, check=check, read_circles=read_circles)
