"""Cinema runtime scheduler: fit films, trailers and turnarounds into a day."""
from dataclasses import dataclass, field

def to_min(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)

def to_hhmm(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

@dataclass
class Film:
    title: str
    runtime_min: int
    trailers_min: int = 15
    cleaning_min: int = 20

    @property
    def block_min(self):
        return self.runtime_min + self.trailers_min + self.cleaning_min

@dataclass
class Screen:
    name: str
    opens: str = "09:00"
    closes: str = "23:30"
    shows: list = field(default_factory=list)

    def schedule(self, film, earliest="09:00"):
        """Place film at the earliest slot at/after `earliest`; return start or None."""
        start = max(to_min(self.opens), to_min(earliest))
        for s, e, _ in sorted(self.shows):
            if start + film.block_min <= s:
                break
            if start < e:
                start = e
        if start + film.block_min - film.cleaning_min > to_min(self.closes):
            return None
        self.shows.append((start, start + film.block_min, film))
        self.shows.sort()
        return start

    def utilisation(self):
        busy = sum(e - s for s, e, _ in self.shows)
        window = to_min(self.closes) - to_min(self.opens)
        return busy / window * 100 if window else 0.0

    def idle_gaps(self):
        gaps, cursor = [], to_min(self.opens)
        for s, e, _ in self.shows:
            if s > cursor:
                gaps.append((cursor, s))
            cursor = max(cursor, e)
        return gaps

def latest_start(film, closes="23:30"):
    """Latest start so the film itself (not cleaning) ends by closing."""
    return to_hhmm(to_min(closes) - film.runtime_min - film.trailers_min)

def print_screen(screen):
    print(f"\n{screen.name}  ({screen.opens}-{screen.closes}, "
          f"utilisation {screen.utilisation():.1f}%)")
    for s, e, film in screen.shows:
        film_start = s + film.trailers_min
        film_end = film_start + film.runtime_min
        print(f"  {to_hhmm(s)} trailers | {to_hhmm(film_start)}-{to_hhmm(film_end)} "
              f"{film.title} ({film.runtime_min} min) | clean till {to_hhmm(e)}")
    for a, b in screen.idle_gaps():
        print(f"  idle {to_hhmm(a)}-{to_hhmm(b)} ({b - a} min)")

def main():
    epic = Film("Galaxy Heist", 148)
    drama = Film("The Last Reel", 104)
    kids = Film("Paper Boats", 82, trailers_min=10, cleaning_min=15)
    screen1, screen2 = Screen("Screen 1"), Screen("Screen 2")
    for film, when in [(kids, "09:30"), (epic, "12:00"), (epic, "16:00"), (epic, "20:00")]:
        start = screen1.schedule(film, when)
        print(f"{film.title} requested >={when}: "
              + (to_hhmm(start) if start is not None else "no slot"))
    for film, when in [(drama, "10:00"), (drama, "14:00"), (kids, "17:30"), (drama, "20:30")]:
        screen2.schedule(film, when)
    print_screen(screen1)
    print_screen(screen2)
    print(f"\nLatest start for {epic.title}: {latest_start(epic)}")

if __name__ == "__main__":
    main()
