from datetime import date, datetime, timedelta, timezone

# ---------- State ----------
peg_date = None            # Day 1 of the schedule
dict_participants = {}     # id -> name
dict_events = {}           # day number -> event name (user-entered)
list_yearly_defs = []      # (day, month, name) repeating every year
dict_yearly_events = {}    # day number -> event name (generated from defs)
list_recurring_days = []   # day numbers of the recurring weekday
list_weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ---------- Input helpers ----------
def ask_int(prompt, low=None, high=None):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Invalid input, enter a whole number.")
            continue
        if low is not None and value < low:
            print(f"Must be {low} or more.")
            continue
        if high is not None and value > high:
            print(f"Must be {high} or less.")
            continue
        return value


def ask_yes_no(prompt):
    while True:
        choice = input(prompt).strip().upper()
        if choice in ("Y", "N"):
            return choice == "Y"
        print("Enter Y or N.")


def ask_date(prompt, min_date=None):
    while True:
        raw = input(prompt).strip()
        try:
            d, m, y = map(int, raw.split("/"))
            if y < 100:
                y += 2000
            result = date(y, m, d)
        except ValueError:
            print("Invalid date, use dd/mm/yy e.g. 1/1/26")
            continue
        if min_date is not None and result < min_date:
            print(f"Date must be on or after {min_date.strftime('%d/%m/%y')}.")
            continue
        return result


def ask_day_month(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            d, m = map(int, raw.split("/"))
            date(2024, m, d)  # leap year so 29/2 is accepted
        except ValueError:
            print("Invalid date, use dd/mm e.g. 25/12")
            continue
        return d, m


def input_yearly_defs():
    print('Recurring yearly events (type "Done" to finish)')
    while True:
        name = input("Recurring Event: ").strip()
        if name.lower() == "done":
            break
        if name == "":
            print("Event cannot be empty.")
            continue
        d, m = ask_day_month("Date [dd/mm]: ")
        list_yearly_defs.append((d, m, name))
    print(f"Recurring: {list_yearly_defs}")


# ---------- Date <-> day number ----------
def date_to_day(d):
    return (d - peg_date).days + 1


def day_to_date(n):
    return peg_date + timedelta(days=n - 1)


def set_peg_date():
    global peg_date
    peg_date = ask_date("Peg date (Day 1) [dd/mm/yy]: ")
    print(f"Day 1 = {peg_date.strftime('%a %d/%m/%y')}")


# ---------- Setup ----------
def participant_input():
    n = ask_int("Number of participants: ", 2)
    for i in range(1, n + 1):
        name = input(f"Name {i}: ").strip()
        while name == "":
            print("Name cannot be empty.")
            name = input(f"Name {i}: ").strip()
        dict_participants[i] = name
        print(f"ID - {i}")


def choose_weekday():
    print("Recurring weekday: 0=None, " + ", ".join(f"{i + 1}={n}" for i, n in enumerate(list_weekday_names)))
    choice = ask_int("Weekday: ", 0, 7)
    return None if choice == 0 else choice - 1


def populate_events():
    """Fill dict_events with {day number: event name}. Dates must be on/after the peg date."""
    print('Additional events (type "Done" to finish)')
    while True:
        name = input("Event: ").strip()
        if name.lower() == "done":
            break
        if name == "":
            print("Event cannot be empty.")
            continue
        day = date_to_day(ask_date("Date [dd/mm/yy]: ", peg_date))
        dict_events[day] = dict_events[day] + " & " + name if day in dict_events else name
    print(f"Updated: {dict_events}")


# ---------- Generators ----------
def recurring_generator(days, weekday):
    list_recurring_days.clear()
    if weekday is None:
        return
    start = (weekday - peg_date.weekday()) % 7 + 1
    list_recurring_days.extend(range(start, days + 1, 7))


def populate_yearly_events(days):
    """Expand yearly defs into day numbers across the whole range (29/2 only in leap years)."""
    dict_yearly_events.clear()
    end = day_to_date(days)
    for y in range(peg_date.year, end.year + 1):
        for d, m, name in list_yearly_defs:
            try:
                dt = date(y, m, d)
            except ValueError:
                continue
            if peg_date <= dt <= end:
                day = date_to_day(dt)
                dict_yearly_events[day] = dict_yearly_events[day] + " & " + name if day in dict_yearly_events else name


def merge_events(days, recurring_name):
    merged = {d: recurring_name for d in list_recurring_days}
    for source in (dict_yearly_events, dict_events):
        for d, name in source.items():
            if d > days:
                continue
            merged[d] = name + " & " + merged[d] if d in merged else name
    return dict(sorted(merged.items()))


# ---------- Rotation ----------
def turn_normaliser():
    print("Calibration: input date then ID")
    norm_day = date_to_day(ask_date("Date [dd/mm/yy]: ", peg_date))
    n = len(dict_participants)
    start = ask_int("Participant ID on turn that date: ", 1, n)
    dict_rotated = {i + 1: dict_participants[(start - 1 + i) % n + 1] for i in range(n)}
    return norm_day, dict_rotated


def build_schedule(merged, norm_day, dict_rotated):
    n = len(dict_rotated)
    rows = []
    k = 0
    for d in sorted(merged):
        if d >= norm_day:
            rows.append((d, day_to_date(d), dict_rotated[k % n + 1], merged[d]))
            k += 1
    return rows


def print_schedule(rows):
    print(f"{'Day':<8}{'Date':<16}{'Participant':<14}Event")
    for d, dt, person, text in rows:
        print(f"{d:<8}{dt.strftime('%a %d/%m/%y'):<16}{person:<14}{text}")


# ---------- Export ----------
def _vevent(d, dt, person, text):
    title = f"{person} - {text}".replace(",", "\\,").replace(";", "\\;").strip()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return ["BEGIN:VEVENT", f"UID:cal{d}@calendar-generator", f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{dt.strftime('%Y%m%d')}", f"SUMMARY:{title}", "END:VEVENT"]


def _write_ics(filename, events):
    cal = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//CalendarGenerator//EN"]
    for e in events:
        cal += e
    cal.append("END:VCALENDAR")
    with open(filename, "w", newline="") as f:
        f.write("\r\n".join(cal) + "\r\n")


def export_ics(rows, recurring_name):
    recurring = [_vevent(*r) for r in rows if r[3] == recurring_name]
    special = [_vevent(*r) for r in rows if r[3] != recurring_name]
    if recurring:
        _write_ics("calendar_recurring.ics", recurring)
    _write_ics("calendar_special.ics", special)
    print(f"Saved calendar ics files ({len(rows)} events)")


def participant_sort(rows):
    if not ask_yes_no("Participant Sort (Y/N): "):
        return
    names = [p.lower() for p in dict_participants.values()]
    while True:
        name = input("Participant Name: ").strip()
        if name.lower() in names:
            break
        print("Name not found, try again.")

    mine = [r for r in rows if r[2].lower() == name.lower()]
    if not mine:
        print("No events for this participant.")
        return
    print_schedule(mine)

    if ask_yes_no("Add To Calendar (Y/N): "):
        filename = "".join(c if c.isalnum() or c in " -_" else "_" for c in mine[0][2]).strip() + ".ics"
        _write_ics(filename, [_vevent(*r) for r in mine])
        print(f"Saved {filename} ({len(mine)} events)")


# ---------- Main ----------
try:
    set_peg_date()
    input_yearly_defs()
    populate_events()
    participant_input()
    days = ask_int("Number of days: ", 1)
    weekday = choose_weekday()
    recurring_name = list_weekday_names[weekday] if weekday is not None else None
    recurring_generator(days, weekday)
    populate_yearly_events(days)
    merged = merge_events(days, recurring_name)
    print(merged)
    norm_day, dict_rotated = turn_normaliser()
    rows = build_schedule(merged, norm_day, dict_rotated)
    print_schedule(rows)
    export_ics(rows, recurring_name)
    participant_sort(rows)
except (KeyboardInterrupt, EOFError):
    print("\nProgram ended.")