import datetime
from dataclasses import dataclass

# Label sizes and positions are percentages of the width of the timeline
LABEL_WIDTH = 30
LANES = 4
MAX_TICKS = 5


@dataclass
class Point:
    post: object
    left: float
    side: str
    lane: int | None = None  # None: too crowded, only the dot is shown

    @property
    def start(self):
        return self.left if self.side == "right" else self.left - LABEL_WIDTH

    @property
    def end(self):
        return self.start + LABEL_WIDTH

    def fits(self, others):
        """True if the label and its line stay clear of the other labels."""
        for other in others:
            if self.start < other.end and other.start < self.end:
                if self.lane == other.lane:
                    return False
            low, high = sorted((self, other), key=lambda point: point.lane)
            if low.lane != high.lane and low.start < high.left < low.end:
                return False
        return True


def month_start(date, months=0):
    index = date.year * 12 + date.month - 1 + months
    return datetime.date(index // 12, index % 12 + 1, 1)


def place_labels(points):
    placed = []
    # The labels point inwards, so work from the outside in
    order = [p for p in points if p.side == "left"]
    order += reversed([p for p in points if p.side == "right"])
    for point in order:
        for point.lane in range(LANES):
            if point.fits(placed):
                placed.append(point)
                break
        else:
            return False
    return True


def build_timeline(posts):
    """Place posts at their true distances in time, or None if there are too few."""
    posts = sorted(posts, key=lambda post: post.post_date)
    if len(posts) < 2:
        return None

    first = month_start(posts[0].post_date)
    last = month_start(posts[-1].post_date, 1)
    days = (last - first).days

    def left(date):
        return round((date - first).days / days * 100, 2)

    points = []
    for post in posts:
        position = left(post.post_date.date())
        side = "right" if position < 50 else "left"
        points.append(Point(post, position, side))

    # When it gets crowded, the oldest posts lose their labels first
    for skipped in range(len(points)):
        if place_labels(points[skipped:]):
            break
        for point in points:
            point.lane = None

    months = (last.year - first.year) * 12 + last.month - first.month
    step = -(-months // MAX_TICKS)
    dates = [month_start(first, n) for n in range(0, months, step)]
    ticks = [
        {
            "date": date,
            "left": left(date),
            "show_year": n == 0 or date.year != dates[n - 1].year,
        }
        for n, date in enumerate(dates)
    ]
    lanes = max(point.lane or 0 for point in points) + 1
    return {"points": points, "ticks": ticks, "lanes": lanes}
