"""Select exact contact topologies across perimeter-four rectangle aspects."""

from milp_search import candidate_frames
from verify import check, read_circles

# The MILP entry point already adds the repository root to the module path.
from cp_disk_search import main


if __name__ == "__main__":
    main(__doc__, frames=candidate_frames, check=check, read_circles=read_circles)
