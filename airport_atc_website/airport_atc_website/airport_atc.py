"""
Airport Runway & Air Traffic Control Simulation
------------------------------------------------
- Priority-based landing queue (min-heap)
- Single runway with availability control
- Flight status tracking: Waiting -> Landing -> Landed -> (Taking Off) -> Departed
- Emergency handling (medical, low fuel, VIP) + automatic low-fuel escalation
- Landing / take-off log
- Tick-based scheduling simulation (1 tick = 1 minute)
"""
import heapq
import itertools
import random
from enum import Enum, IntEnum


class Priority(IntEnum):          # lower number = served first
    MEDICAL = 1
    LOW_FUEL = 2
    VIP = 3
    NORMAL = 4


class Status(Enum):
    WAITING = "Waiting"
    LANDING = "Landing"
    LANDED = "Landed"
    TAKING_OFF = "Taking Off"
    DEPARTED = "Departed"
    DIVERTED = "Diverted (fuel exhausted)"


_seq = itertools.count()


class Flight:
    def __init__(self, flight_id, fuel, priority=Priority.NORMAL, arrival_tick=0):
        self.flight_id = flight_id
        self.fuel = fuel                  # minutes of fuel remaining
        self.priority = priority
        self.arrival_tick = arrival_tick  # tick at which it entered the queue
        self.status = Status.WAITING
        self.turnaround_left = None       # ticks on ground before departure
        self._seq = next(_seq)            # FIFO tie-breaker

    def __lt__(self, other):              # heap ordering
        return (self.priority, self.arrival_tick, self._seq) < \
               (other.priority, other.arrival_tick, other._seq)

    @property
    def is_emergency(self):
        return self.priority != Priority.NORMAL

    def __repr__(self):
        return f"{self.flight_id}[{self.priority.name}, fuel={self.fuel}]"


class Runway:
    """Only one aircraft may occupy the runway at a time."""
    def __init__(self):
        self.occupant = None
        self.busy_for = 0

    @property
    def available(self):
        return self.occupant is None

    def occupy(self, flight, duration):
        if not self.available:
            raise RuntimeError("Runway already in use!")
        self.occupant, self.busy_for = flight, duration

    def tick(self):
        """Advance one tick; return the flight that just cleared, if any."""
        if self.occupant is None:
            return None
        self.busy_for -= 1
        if self.busy_for == 0:
            done, self.occupant = self.occupant, None
            return done
        return None


class ControlTower:
    LOW_FUEL_THRESHOLD = 10     # minutes -> auto-escalate to emergency
    LANDING_TIME = 3
    TAKEOFF_TIME = 2
    TURNAROUND = 5

    def __init__(self):
        self.runway = Runway()
        self.landing_queue = []       # heap of arriving flights
        self.departure_queue = []     # FIFO list of flights ready to leave
        self.on_ground = []           # landed, being serviced
        self.flights = {}
        self.log = []
        self.clock = 0

    # ---------- logging ----------
    def _log(self, msg):
        entry = f"[T+{self.clock:03d}] {msg}"
        self.log.append(entry)
        print(entry)

    # ---------- flight intake ----------
    def request_landing(self, flight):
        flight.arrival_tick = self.clock
        if flight.priority == Priority.NORMAL and flight.fuel <= self.LOW_FUEL_THRESHOLD:
            flight.priority = Priority.LOW_FUEL
        heapq.heappush(self.landing_queue, flight)
        self.flights[flight.flight_id] = flight
        tag = " *** EMERGENCY ***" if flight.is_emergency else ""
        self._log(f"{flight.flight_id} requests landing "
                  f"({flight.priority.name}, fuel={flight.fuel}){tag}")

    def declare_emergency(self, flight_id, kind=Priority.MEDICAL):
        """Upgrade a waiting flight to emergency status."""
        f = self.flights[flight_id]
        if f.status == Status.WAITING and kind < f.priority:
            f.priority = kind
            heapq.heapify(self.landing_queue)     # re-order the queue
            self._log(f"{flight_id} declares {kind.name} emergency -> moved up the queue")

    # ---------- per-tick simulation ----------
    def step(self):
        self.clock += 1

        # 1. fuel burn for circling aircraft + automatic escalation
        for f in list(self.landing_queue):
            f.fuel -= 1
            if f.fuel <= 0:
                self.landing_queue.remove(f)
                heapq.heapify(self.landing_queue)
                f.status = Status.DIVERTED
                self._log(f"{f.flight_id} FUEL EXHAUSTED - diverted to alternate airport")
            elif f.fuel <= self.LOW_FUEL_THRESHOLD and f.priority > Priority.LOW_FUEL:
                f.priority = Priority.LOW_FUEL
                heapq.heapify(self.landing_queue)
                self._log(f"{f.flight_id} fuel critical ({f.fuel} min) -> LOW_FUEL emergency")

        # 2. ground service countdown -> ready for departure
        for f in list(self.on_ground):
            f.turnaround_left -= 1
            if f.turnaround_left <= 0:
                self.on_ground.remove(f)
                self.departure_queue.append(f)
                self._log(f"{f.flight_id} ready for departure")

        # 3. advance runway; update status of whoever finishes
        done = self.runway.tick()
        if done:
            if done.status == Status.LANDING:
                done.status = Status.LANDED
                done.turnaround_left = self.TURNAROUND
                self.on_ground.append(done)
                self._log(f"{done.flight_id} LANDED - runway free")
            elif done.status == Status.TAKING_OFF:
                done.status = Status.DEPARTED
                self._log(f"{done.flight_id} DEPARTED - runway free")

        # 4. assign runway if free: landings (priority order) before departures
        if self.runway.available:
            if self.landing_queue:
                f = heapq.heappop(self.landing_queue)
                f.status = Status.LANDING
                self.runway.occupy(f, self.LANDING_TIME)
                self._log(f"{f.flight_id} cleared to LAND "
                          f"({f.priority.name}, waited {self.clock - f.arrival_tick} min)")
            elif self.departure_queue:
                f = self.departure_queue.pop(0)
                f.status = Status.TAKING_OFF
                self.runway.occupy(f, self.TAKEOFF_TIME)
                self._log(f"{f.flight_id} cleared for TAKE-OFF")

    # ---------- reporting ----------
    def status_board(self):
        print("\n=== FLIGHT STATUS BOARD ===")
        print(f"{'Flight':<8}{'Priority':<10}{'Status':<28}")
        for f in self.flights.values():
            print(f"{f.flight_id:<8}{f.priority.name:<10}{f.status.value:<28}")
        print()

    def run(self, ticks, arrivals=None):
        """arrivals: {tick: [Flight, ...]} scheduled incoming flights."""
        arrivals = arrivals or {}
        for _ in range(ticks):
            for f in arrivals.get(self.clock + 1, []):
                self.clock += 0
                self.step_pre_arrival(f)
            self.step()

    def step_pre_arrival(self, flight):
        # request is stamped with the upcoming tick
        self.clock += 1
        self.request_landing(flight)
        self.clock -= 1


# ---------------- demo ----------------
if __name__ == "__main__":
    random.seed(7)
    tower = ControlTower()

    schedule = {
        1:  [Flight("PK101", fuel=60)],
        2:  [Flight("EK202", fuel=45), Flight("QR303", fuel=50)],
        3:  [Flight("PK404", fuel=40, priority=Priority.MEDICAL)],
        4:  [Flight("VIP1", fuel=55, priority=Priority.VIP)],
        5:  [Flight("TK505", fuel=14)],           # will become LOW_FUEL by itself
        6:  [Flight("SV606", fuel=8)],            # already low fuel on request
        8:  [Flight("BA707", fuel=60)],
    }

    tower.run(40, schedule)
    # Manual emergency example (uncomment to try):
    # tower.declare_emergency("EK202", Priority.MEDICAL)

    tower.status_board()
    print("=== FULL LOG ===")
    print("\n".join(tower.log))
