"""Build explicitly fictional naming, literary and ritual prompts."""
import argparse
import json
from itertools import product
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]


def names(language, count, seed):
    if not 1 <= count <= 100:
        raise ValueError("Request between 1 and 100 names")
    if language["syllable"]!="CV":
        raise ValueError("The included generator supports CV syllables")
    syllables=["".join(pair) for pair in product(language["consonants"],language["vowels"])]
    options={a+b for a,b in product(syllables,repeat=2)}
    options-= {entry["word"] for entry in language["lexicon"]}
    if count>len(options):
        raise ValueError("The phoneme inventory cannot provide enough distinct names")
    return random.Random(seed).sample(sorted(options),count)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("kind",choices=["names","ritual","form","governance","dictionary"])
    cli.add_argument("--id")
    cli.add_argument("--count",type=int,default=10)
    cli.add_argument("--seed",type=int,default=0)
    args=cli.parse_args()
    text=json.loads((ROOT/"creation-templates/phase2.json").read_bytes())
    if args.kind=="names":
        result=names(text["language"],args.count,args.seed)
    elif args.kind in {"ritual","form"}:
        collection=text["rituals" if args.kind=="ritual" else "literaryForms"]
        result=[item for item in collection if not args.id or item["id"]==args.id]
        if not result:cli.error("Unknown template")
    else:
        result=text["language"] if args.kind=="dictionary" else text["governance"]
    print(json.dumps({"fictional":True,"result":result},ensure_ascii=False,indent=2))
