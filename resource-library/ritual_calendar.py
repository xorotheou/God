"""Generate fictional civil-date calendars with custom years and recurrence."""
import argparse
from datetime import date, timedelta
import json
from pathlib import Path


def positive(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def generate(spec, years):
    if not 1 <= positive(years,"years") <= 250:
        raise ValueError("Request between 1 and 250 years")
    epoch = date.fromisoformat(spec["epoch"])
    start = positive(spec.get("startYear",1),"startYear")
    months = spec["months"]
    names = [month["name"] for month in months]
    if not names or len(set(names)) != len(names) or not all(names):
        raise ValueError("Month names must be distinct and nonempty")
    week = spec["week"]
    if not week or len(set(week)) != len(week) or not all(week):
        raise ValueError("Weekday names must be distinct and nonempty")
    lengths = [positive(m["days"],m["name"]) for m in months]
    leap = spec.get("leap")
    if leap:
        positive(leap["interval"],"interval")
        for key in ("skip","restore"):
            if key in leap:
                positive(leap[key],key)
        target = names.index(leap["month"])
        extra = positive(leap.get("days",1),"leap days")
    festivals = spec.get("festivals",[])
    festival_ids = [f["id"] for f in festivals]
    if len(set(festival_ids)) != len(festival_ids) or not all(festival_ids):
        raise ValueError("Festival IDs must be nonempty and unique")
    for fest in festivals:
        idx = names.index(fest["month"])
        positive(fest.get("every",1),"recurrence interval")
        positive(fest.get("fromYear",start),"first year")
        if "day" in fest:
            limit = lengths[idx] + (extra if leap and idx == target else 0)
            if positive(fest["day"],"festival day") > limit:
                raise ValueError(f"Festival occurs outside month: {fest['id']}")
            if "weekday" in fest or "occurrence" in fest:
                raise ValueError("Use either a day number or a weekday recurrence")
        else:
            week.index(fest["weekday"])
            positive(fest["occurrence"],"weekday occurrence")
    result=[]
    cursor=0
    for year in range(start,start+years):
        duration=list(lengths)
        if leap:
            match = year % leap["interval"] == 0
            skipped = "skip" in leap and year % leap["skip"] == 0
            restored = "restore" in leap and year % leap["restore"] == 0
            if match and (not skipped or restored):
                duration[target] += extra
        for month, days in zip(names,duration,strict=True):
            for fest in festivals:
                first=fest.get("fromYear",start)
                if fest["month"] != month or year < first or (year-first)%fest.get("every",1):
                    continue
                if "day" in fest:
                    day=fest["day"]
                else:
                    day=1 + (week.index(fest["weekday"])-cursor)%len(week) + (fest["occurrence"]-1)*len(week)
                if day <= days:
                    delta=cursor+day-1
                    result.append(dict(id=fest["id"], title=fest["title"], fictional=True, year=year,
                                       era=spec["era"], month=month, day=day,
                                       weekday=week[delta%len(week)], civilDate=(epoch+timedelta(days=delta)).isoformat()))
            cursor += days
    return sorted(result,key=lambda r:(r["civilDate"],r["id"]))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("spec",type=Path)
    cli.add_argument("--years",type=int,default=5)
    options=cli.parse_args()
    print(json.dumps(generate(json.loads(options.spec.read_bytes()),options.years),ensure_ascii=False,indent=2))
